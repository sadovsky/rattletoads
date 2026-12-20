#!/usr/bin/env python3
"""Does a movie end on the same screen on our model as on a libretro core? Unproved tooling.

    python3 -I tools/endshot.py CORE.so ROM PADS FRAMES OURS_TAIL.bin K [--pads2 FILE] [--zero-ram]

OURS_TAIL.bin: `nes_frames ROM FRAMES OUT PADS tail K [PADS2]` (picture and RAM of the last K frames).
The core runs FRAMES frames with the same pads; for each of the last K frames the pictures are compared
(the core's picture may be cropped, as QuickNES's 240 x 224; the same centred window of ours is used)
through that frame's own colour map (each of our colour indices maps to the core RGB it most often
meets in that frame, so palettes do not matter), counting pixels that disagree. Prints the smallest
and largest count over the K frames and the count at the last frame; 0 at the end means the run ends
on the same screen. A difference of a few hundred pixels usually means the same screen with a sprite
or a timer moved; tens of thousands mean a different screen.
"""
import os
import sys

import site
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(site.getusersitepackages())
import numpy as np
import refcompare as rc

IDS = {8: 0, 0: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7}
FRAME, RAM = 61440, 2048


def main():
    core_path, rom, pads_path, n, ours, k = sys.argv[1:7]
    n, k = int(n), int(k)
    rest = sys.argv[7:]
    pads = open(pads_path, "rb").read()
    pads2 = open(rest[rest.index("--pads2") + 1], "rb").read() if "--pads2" in rest else b""
    pad = [0, 0]

    def state(port, device, index, ident):
        if port not in (0, 1) or device != 1 or ident not in IDS:
            return 0
        return (pad[port] >> IDS[ident]) & 1
    core = rc.Core(core_path, rom)
    cb = rc.STATE_CB(state)
    core.lib.retro_set_input_state(cb)
    core.lib.retro_set_controller_port_device(0, 1)
    core.lib.retro_set_controller_port_device(1, 1)
    if "--zero-ram" in rest:
        for i in range(2048):
            core.ram[i] = 0
    pics = []
    for f in range(n):
        pad[0] = pads[f] if f < len(pads) else 0
        pad[1] = pads2[f] if f < len(pads2) else 0
        core.lib.retro_run()
        if f >= n - k:
            data, width, height, pitch = core.last
            if core.pixel_format == 2:      # RGB565 (QuickNES), possibly cropped to 240 x 224
                a = np.frombuffer(data, dtype=np.uint16, count=pitch * height // 2).reshape(height, pitch // 2)
                pics.append(a[:height, :width].astype(np.uint32))
            else:
                a = np.frombuffer(data, dtype=np.uint32, count=pitch * height // 4).reshape(height, pitch // 4)
                pics.append(a[:height, :width].copy() & 0xFFFFFF)
    raw = open(ours, "rb").read()
    m = len(raw) // (FRAME + RAM)
    counts = []
    for j in range(min(k, m, len(pics))):
        t = pics[j]
        y0, x0 = (240 - t.shape[0]) // 2, (256 - t.shape[1]) // 2       # the core's crop, centred
        o = np.frombuffer(raw, dtype=np.uint8, count=FRAME, offset=j * (FRAME + RAM)).reshape(240, 256)
        o = o[y0:y0 + t.shape[0], x0:x0 + t.shape[1]]
        key = o.astype(np.uint64) << 32 | t.astype(np.uint64)
        u, c = np.unique(key, return_counts=True)
        best = {}
        for v, cnt in zip(u.tolist(), c.tolist()):
            i = v >> 32
            if cnt > best.get(i, (0, 0))[0]:
                best[i] = (cnt, v & 0xFFFFFFFF)
        lut = np.zeros(256, dtype=np.uint64)
        for i, (cnt, rgb) in best.items():
            lut[i] = rgb
        counts.append(int(np.count_nonzero(lut[o] != t)))
    name = os.path.basename(core_path).split("_")[0]
    print(f"endshot {name}: last {len(counts)} frames, differing pixels min {min(counts)} max {max(counts)} "
          f"at the last frame {counts[-1]}")


main()
