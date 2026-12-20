#!/usr/bin/env python3
"""Sync measures for the TAS survey (docs/tas-survey.md). Unproved tooling.

    python3 -I tools/survey-compare.py OURS_ORIG.ram MESEN.bin REF.bin OURS_RETIMED.ram MAP [NATIVE.bin]

OURS_*.ram: `nes_frames … ram` output (2,048 bytes a frame). MESEN.bin, REF.bin: tools/coreram.py
output (2,050 bytes a frame). MAP: tools/retime.py's map (edit lines). RAM outside the stack page is
compared. A frame is "equal" when every such byte is equal; scratch bytes can differ for a frame
because emulators end frames at different points in the game's code, so the measure used is the last
equal frame: a game that has desynced practically never matches exactly again. Prints:
  ours_vs_mesen: equal frames, compared frames, last equal frame (both on the original inputs, frame k
    against frame k);
  retimed_vs_ref: the same for our retimed run against the reference core, with the map's offsets;
  split: the first frame of 60 in a row where 16 or more bytes differ (a lasting desync, where the
    last equal frame can be early only because scratch or random-number bytes never settle);
  native_vs_zero (with NATIVE.bin, the reference core with its own power-on RAM, REF.bin being the same
    core with RAM zeroed): equal frames counting only bytes that differ from their frame-0 value in
    either run (untouched power-on fill is ignored), and the last equal frame. A low value means the
    movie itself depends on the core's power-on RAM.
"""
import sys

import site
sys.path.append(site.getusersitepackages())
import numpy as np


def load(path, width):
    return np.fromfile(path, dtype=np.uint8).reshape(-1, width)[:, :2048]


def measure(a, b, offset):
    keep = np.ones(2048, dtype=bool)
    keep[0x100:0x200] = False
    eq, n, last = 0, 0, None
    counts = {}
    for k in range(3, len(b)):
        m = k + offset(k)
        if not (0 <= m < len(a)):
            continue
        n += 1
        counts[k] = int(((a[m] != b[k]) & keep).sum())
        if counts[k] == 0:
            eq += 1
            last = k
    split = None                # first frame of 60 in a row with 16 or more bytes differing
    for k in sorted(counts):
        if all(counts.get(j, 0) >= 16 for j in range(k, k + 60)):
            split = k
            break
    return eq, n, last, split


def main():
    ours, mesen, ref, ret, mp = sys.argv[1:6]
    o, me, r, t = load(ours, 2048), load(mesen, 2050), load(ref, 2050), load(ret, 2048)
    edits = []
    for line in open(mp):
        w = line.split()
        if w and w[0] == "edit":
            edits.append((int(w[1]), int(w[2].lstrip("+"))))

    def off(k):
        return sum(s for e, s in edits if e <= k)
    print("ours_vs_mesen: equal %d of %d, last equal %s, split %s" % measure(o, me, lambda k: 0))
    print("retimed_vs_ref: equal %d of %d, last equal %s, split %s" % measure(t, r, off))
    print(f"edits {len(edits)}: {' '.join(f'{e}{s:+d}' for e, s in edits)}")
    if len(sys.argv) > 6:
        nat = load(sys.argv[6], 2050)
        eq, n, last = 0, 0, None
        keep = np.ones(2048, dtype=bool)
        keep[0x100:0x200] = False
        for k in range(3, min(len(nat), len(r))):
            touched = ((nat[k] != nat[0]) | (r[k] != r[0])) & keep
            n += 1
            if not ((nat[k] != r[k]) & touched).any():
                eq += 1
                last = k
        print("native_vs_zero: equal %d of %d, last equal %s" % (eq, n, last))


main()
