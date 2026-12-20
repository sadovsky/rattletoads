#!/usr/bin/env python3
"""Retimes a controller trace made on another emulator so that the same inputs reach the game on the
same game-logic frames under our model. Unproved tooling: it only builds a trace; the certificate's
verdict comes from the proved verifier.

    python3 -I tools/retime.py ROM PADS REF.bin OUT_PADS OUT_MAP [--ignore HEX ...] [--until K]

PADS: the original trace, one byte per frame (our bit order). REF.bin: the reference emulator's RAM
per frame with the original trace (tools/coreram.py output, 2,050 bytes a frame). The tool runs our
proved replay (`nes_frames ROM N OUT PADS ram`) on the trace with the edits so far, maps reference
frame k to our frame k + offset(k), and finds the first reference frame at which the RAM differs
(outside the stack page and the --ignore addresses) for 3 frames in a row. It then looks for the shift
s in +1, -1, +2, -2, +3, -3 for which our frames k + offset + s .. agree with the reference's
k .. k + 7 (at least 6 of the 8, the last 3 among them; first on the run it has, then, if none does, by replaying each candidate edit, which matters
when inputs come right after the break), and edits the trace there: s > 0 inserts s copies of the previous input before reference frame k (our
game took s more frames, during which it does not use the pad, or the copy keeps what it sees
unchanged); s < 0 drops the inputs of reference frames k - |s| .. k - 1. It reruns, and checks that
frame k now agrees before going on. It stops when the reference's frames up to --until (default: all)
agree, when no shift fixes a break (it reports that break and stops), or after --max-edits edits.

OUT_MAP lists every edit and, per edit, the frames around it, so a reader can map frames between the
original movie and the retimed trace: `edit REF_FRAME +s|-s`, then `offset` lines.
"""
import argparse
import os
import subprocess
import sys

import site
sys.path.append(site.getusersitepackages())     # numpy lives there; -I leaves it out
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "bazel-bin/harness/frames/nes_frames")
TMP = os.environ.get("TMPDIR", "/tmp")


def build(pads, edits, total=0):
    """edits: sorted list of (ref_frame, s). Returns the trace and offset per reference frame, for
    max(len(pads), total) reference frames (input 0 past the end of PADS, as a replay gives)."""
    pads = bytes(pads) + bytes(max(0, total - len(pads)))
    out, offset = bytearray(), []
    e = dict(edits)
    off = 0
    drop = set()
    for k, s in edits:
        if s < 0:
            drop.update(range(k + s, k))
    for k in range(len(pads)):
        s = e.get(k, 0)
        if s > 0:
            prev = pads[k - 1] if k > 0 else 0
            out += bytes([prev]) * s
            off += s
        if k in drop:
            off -= 1
            offset.append(None)
            continue
        offset.append(off)
        out.append(pads[k])
    return bytes(out), offset


PADS2 = None      # controller 2's original trace (--pads2), edited with the same edits as PADS


def run(rom, trace, frames, edits=()):
    p = os.path.join(TMP, f"retime-{os.getpid()}.pads")
    o = os.path.join(TMP, f"retime-{os.getpid()}.ram")
    open(p, "wb").write(trace)
    cmd = [BIN, rom, str(frames), o, p, "ram"]
    if PADS2 is not None:
        p2 = os.path.join(TMP, f"retime-{os.getpid()}.pads2")
        open(p2, "wb").write(build(PADS2, sorted(edits), len(trace))[0][:len(trace)])
        cmd = [BIN, rom, str(frames), o, p, "ram2", p2]
    subprocess.run(cmd, check=True, capture_output=True)
    return np.fromfile(o, dtype=np.uint8).reshape(-1, 2048)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom"); ap.add_argument("pads"); ap.add_argument("ref")
    ap.add_argument("out_pads"); ap.add_argument("out_map")
    ap.add_argument("--ignore", nargs="*", default=[])
    ap.add_argument("--until", type=int, default=None)
    ap.add_argument("--start", default=None, help="a map file to resume from (its edit lines)")
    ap.add_argument("--pads2", default=None, help="controller 2 trace (edited along with PADS)")
    ap.add_argument("--window", type=int, default=None,
                    help="anchor mode: a break is W reference frames with no exactly equal frame, placed "
                         "after the last equal one; a shift is kept if, replayed, each third of the next W "
                         "frames has an equal frame")
    ap.add_argument("--max-edits", type=int, default=None,
                    help="stop (and report the break) once this many edits are made")
    a = ap.parse_args()
    pads = open(a.pads, "rb").read()
    global PADS2
    if a.pads2:
        PADS2 = open(a.pads2, "rb").read()
    ref = np.fromfile(a.ref, dtype=np.uint8).reshape(-1, 2050)[:, :2048]
    until = min(a.until or len(ref), len(ref))
    keep = np.ones(2048, dtype=bool)
    keep[0x100:0x200] = False
    for h in a.ignore:
        keep[int(h, 16)] = False
    edits = []
    if a.start:
        for line in open(a.start):
            w = line.split()
            if w and w[0] == "edit":
                edits.append((int(w[1]), int(w[2].lstrip("+"))))
    log = open(a.out_map + ".log", "a")
    checked = 3                 # reference frames 0-2: power-on RAM, before the game clears it
    while True:
        trace, offset = build(pads, sorted(edits), until)
        n = until + max(o for o in offset[:until] if o is not None) + 10
        ours = run(a.rom, trace, n, edits)

        def same(k, s=0):
            if offset[k] is None:
                return True
            m = k + offset[k] + s
            return 0 <= m < len(ours) and bool((ours[m][keep] == ref[k][keep]).all())
        brk = None
        if a.window:
            W = a.window
            last_eq = checked - 1
            for k in range(checked, until):
                if same(k):
                    last_eq = k
                elif k - last_eq >= W:
                    brk = last_eq + 1
                    break
        else:
            for k in range(checked, until - 3):
                if not same(k) and not same(k + 1) and not same(k + 2):
                    brk = k
                    break
        if brk is None:
            print(f"in sync up to reference frame {until} with {len(edits)} edits", flush=True)
            break
        fixed = None
        if a.window:
            W = a.window
            for s_ in (1, -1, 2, -2, 3, -3):
                t2, o2 = build(pads, sorted(edits + [(0 if brk <= 3 else brk, s_)]), until)
                hi = min(brk + W, until)
                top = hi + max(o for o in o2[:hi] if o is not None) + 10
                run2 = run(a.rom, t2[:top], top, edits + [(0 if brk <= 3 else brk, s_)])
                ok = [o2[j] is not None and 0 <= j + o2[j] < len(run2)
                      and bool((run2[j + o2[j]][keep] == ref[j][keep]).all()) for j in range(brk, hi)]
                thirds = [ok[i * len(ok) // 3:(i + 1) * len(ok) // 3] for i in range(3)]
                if all(any(t) for t in thirds if t):
                    fixed = s_
                    break
            msg = f"break at reference frame {brk} (our frame {brk + (offset[brk] or 0)}): shift {fixed}"
            print(msg, flush=True)
            log.write(msg + "\n"); log.flush()
            if fixed is None:
                print("no shift fixes it", flush=True)
                break
            edits.append((0 if brk <= 3 else brk, fixed))
            checked = max(3, brk)
            if a.max_edits is not None and len(edits) >= a.max_edits:
                print(f"stopped at {len(edits)} edits (--max-edits)", flush=True)
                break
            continue
        def agrees(ok):
            # 8 frames from the break: at least 6 agree, the last 3 among them (a scratch byte can
            # differ in a single frame, because the two emulators end frames at different points).
            return sum(ok) >= min(6, len(ok)) and all(ok[-3:])
        for s in (1, -1, 2, -2, 3, -3):
            if agrees([same(j, s) for j in range(brk, min(brk + 8, until))]):
                fixed = s
                break
        if fixed is None:
            # The shift test above uses the run without the edit, so inputs after the break are still
            # misaligned in it; when inputs come right after the break, replay each candidate edit.
            for s in (1, -1, 2, -2, 3, -3):
                t2, o2 = build(pads, sorted(edits + [(brk, s)]), until)
                hi = min(brk + 8, until)
                run2 = run(a.rom, t2[:hi + max(o for o in o2[:hi] if o is not None) + 10],
                           hi + max(o for o in o2[:hi] if o is not None) + 10, edits + [(brk, s)])
                if agrees([o2[j] is None or (0 <= j + o2[j] < len(run2)
                           and bool((run2[j + o2[j]][keep] == ref[j][keep]).all())) for j in range(brk, hi)]):
                    fixed = s
                    break
        msg = f"break at reference frame {brk} (our frame {brk + (offset[brk] or 0)}): shift {fixed}"
        print(msg, flush=True)
        log.write(msg + "\n"); log.flush()
        if fixed is None:
            d = np.nonzero((ours[brk + offset[brk]] != ref[brk]) & keep)[0]
            print("no shift fixes it; differing addresses:", [hex(x) for x in d[:16]], flush=True)
            break
        # A break at the first checked frame is the boot timing: the edit goes before frame 0.
        edits.append((0 if brk <= 3 else brk, fixed))
        checked = max(3, brk - 2)
        if a.max_edits is not None and len(edits) >= a.max_edits:
            print(f"stopped at {len(edits)} edits (--max-edits)", flush=True)
            break
    trace, offset = build(pads, sorted(edits))
    trace2 = build(PADS2, sorted(edits), len(trace))[0] if PADS2 is not None else b""
    # Trailing frames with no button on either controller are dropped (controller 2 may press after
    # controller 1's last press, so both decide the length).
    keep_n = max(len(trace.rstrip(b"\0")), len(trace2.rstrip(b"\0")))
    trace = trace[:keep_n]
    open(a.out_pads, "wb").write(trace)
    if PADS2 is not None:
        open(a.out_pads + "2", "wb").write(trace2[:keep_n].ljust(keep_n, b"\0"))
    with open(a.out_map, "w") as f:
        f.write(f"# retimed trace for our model; reference frames {until}; original {len(pads)} frames, "
                f"retimed {len(trace)}\n# edit REF_FRAME SHIFT: +s inserts s copies of the previous input "
                f"before reference frame REF_FRAME; -s drops the inputs of the s frames before it\n")
        for k, s in sorted(edits):
            f.write(f"edit {k} {s:+d}\n")
    print(f"wrote {a.out_pads} ({len(trace)} frames) and {a.out_map}", flush=True)


main()
