#!/usr/bin/env python3
"""Frame-by-frame comparison of our proved replay with a libretro core, with controller input.

    python3 -I tools/gamecompare.py CORE.so ROM PADS FRAMES OURS.bin [--report N] [--ignore LO-HI ...]

OURS.bin comes from `bazel-bin/harness/frames/nes_frames ROM FRAMES OURS.bin PADS` (the proved `boot`
and `frame`: controller 1 holds PADS byte k in frame k). The core gets the same byte on every poll
of frame k (bit 0 A, 1 B, 2 Select, 3 Start, 4 Up, 5 Down, 6 Left, 7 Right). For each frame k the
script compares CPU RAM exactly, and the picture through one fixed map from our NES colour index to
the core's RGB (for each index, the RGB that is its most common partner in the most frames, so a
few frames with a different power-on palette do not decide the map). `--ignore 1F0-1FF` leaves
those RAM addresses (hex) out of the RAM comparison and says so. It
prints the counts, the first differing frames and the addresses that differ most. Unproved tooling.
"""
import argparse
import ctypes
import os
import sys
from collections import Counter

import site
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(site.getusersitepackages())     # numpy lives there; -I leaves it out
import numpy as np
import refcompare as rc

FRAME, RAM = 61440, 2048
# libretro joypad ids for our bits 0..7 (A, B, Select, Start, Up, Down, Left, Right)
IDS = {8: 0, 0: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7}


def core_frames(core_path, rom, pads, n):
    pad = [0]
    def state(port, device, index, ident):
        if port != 0 or device != 1 or ident not in IDS:
            return 0
        return (pad[0] >> IDS[ident]) & 1
    core = rc.Core(core_path, rom)
    cb = rc.STATE_CB(state)
    core.lib.retro_set_input_state(cb)
    core.lib.retro_set_controller_port_device(0, 1)
    pics, rams = [], []
    for k in range(n):
        pad[0] = pads[k] if k < len(pads) else 0
        core.lib.retro_run()
        data, width, height, pitch = core.last
        if core.pixel_format != 1:
            raise SystemExit("only XRGB8888 cores are handled")
        a = np.frombuffer(data, dtype=np.uint32, count=pitch * height // 4).reshape(height, pitch // 4)[:240, :256]
        pics.append(a.copy() & 0xFFFFFF)
        rams.append(bytes(core.ram[:RAM]))
    return pics, rams


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("core"); ap.add_argument("rom"); ap.add_argument("pads"); ap.add_argument("frames", type=int)
    ap.add_argument("ours"); ap.add_argument("--report", type=int, default=8)
    ap.add_argument("--ignore", action="append", default=[])
    a = ap.parse_args()
    pads = open(a.pads, "rb").read()
    raw = open(a.ours, "rb").read()
    n = min(a.frames, len(raw) // (FRAME + RAM))
    ours_pic = [np.frombuffer(raw, dtype=np.uint8, count=FRAME, offset=k * (FRAME + RAM)).reshape(240, 256) for k in range(n)]
    ours_ram = [raw[k * (FRAME + RAM) + FRAME:(k + 1) * (FRAME + RAM)] for k in range(n)]
    pics, rams = core_frames(a.core, a.rom, pads, n)
    keep = np.ones(RAM, dtype=bool)
    for r in a.ignore:
        lo, hi = (int(x, 16) for x in r.split("-"))
        keep[lo:hi + 1] = False
    idx = np.flatnonzero(keep)
    for k in range(n):
        o, t = np.frombuffer(ours_ram[k], dtype=np.uint8), np.frombuffer(rams[k], dtype=np.uint8)
        ours_ram[k], rams[k] = o[idx].tobytes(), t[idx].tobytes()
    # one global colour map: each frame votes, for each of our indices, for its most common RGB
    votes = {}
    for k in range(n):
        key = ours_pic[k].astype(np.uint64) << 32 | pics[k].astype(np.uint64)
        u, c = np.unique(key, return_counts=True)
        top = {}
        for v, m in zip(u.tolist(), c.tolist()):
            i = v >> 32
            if m > top.get(i, (0, 0))[0]:
                top[i] = (m, v & 0xFFFFFFFF)
        for i, (m, rgb) in top.items():
            votes.setdefault(i, Counter())[rgb] += 1
    colour = {i: c.most_common(1)[0][0] for i, c in votes.items()}
    lut = np.zeros(256, dtype=np.uint32)
    for i, rgb in colour.items():
        lut[i] = rgb
    ram_ok = pic_ok = 0
    ram_bad, pic_bad, addr = [], [], Counter()
    for k in range(n):
        if ours_ram[k] == rams[k]:
            ram_ok += 1
        else:
            ram_bad.append(k)
            addr.update(int(idx[i]) for i in range(len(idx)) if ours_ram[k][i] != rams[k][i])
        d = int(np.count_nonzero(lut[ours_pic[k]] != pics[k]))
        if d == 0:
            pic_ok += 1
        else:
            pic_bad.append((k, d))
    name = os.path.basename(a.core).split("_")[0]
    print(f"{name}: {n} frames; RAM equal in {ram_ok}{' (ignoring ' + ', '.join(a.ignore) + ')' if a.ignore else ''}, picture equal in {pic_ok}")
    if ram_bad:
        print(f"  RAM differs first at frames {ram_bad[:a.report]}; addresses most often: "
              + " ".join(f"${x:03X}:{m}" for x, m in addr.most_common(10)))
    if pic_bad:
        print(f"  picture differs first at {[f'{k}({d} px)' for k, d in pic_bad[:a.report]]}")
    return 0 if not ram_bad and not pic_bad else 1


if __name__ == "__main__":
    sys.exit(main())
