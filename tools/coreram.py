#!/usr/bin/env python3
"""Runs a libretro NES core with a controller-1 trace and records, per frame, CPU RAM and how many
times the game read the pad. Unproved tooling.

    python3 -I tools/coreram.py CORE.so ROM PADS FRAMES OUT.bin [--zero-ram] [--pads2 FILE]

--pads2 FILE feeds controller 2 the same way (port 1).
--resets F1,F2,... calls the core's retro_reset before running those frames (the movie's Reset presses).
--zero-ram clears the core's 2 KiB of CPU RAM after loading, before the first frame (our spec's power-on
RAM is all zero; QuickNES fills it with its own pattern), to tell power-on RAM effects from timing.

PADS: one byte per frame in our order (bit 0 A, 1 B, 2 Select, 3 Start, 4 Up, 5 Down, 6 Left,
7 Right); frames past its end hold 0. OUT.bin: per frame, 2,048 bytes of RAM then a 2-byte count of
input_state calls for controller 1 (0 = a lag frame: the game did not read the pad).
"""
import ctypes
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refcompare as rc

IDS = {8: 0, 0: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7}


def main():
    core_path, rom, pads_path, n, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
    zero = "--zero-ram" in sys.argv[6:]
    pads2 = b""
    if "--pads2" in sys.argv[6:]:
        pads2 = open(sys.argv[sys.argv.index("--pads2") + 1], "rb").read()
    resets = set()
    if "--resets" in sys.argv[6:]:
        resets = {int(x) for x in sys.argv[sys.argv.index("--resets") + 1].split(",") if x}
    pad2 = [0]
    pads = open(pads_path, "rb").read()
    pad, polls = [0], [0]

    def state(port, device, index, ident):
        if port not in (0, 1) or device != 1 or ident not in IDS:
            return 0
        if port == 1:
            return (pad2[0] >> IDS[ident]) & 1
        polls[0] += 1
        return (pad[0] >> IDS[ident]) & 1
    # Opposite directions (Up+Down, Left+Right) passed through where the core has the option (TAS movies
    # with debug inputs need them; Mesen's libretro core has no such option and always drops them).
    core = rc.Core(core_path, rom, {"quicknes_up_down_allowed": "enabled", "fceumm_up_down_allowed": "enabled"})
    cb = rc.STATE_CB(state)
    core.lib.retro_set_input_state(cb)
    if zero:
        for i in range(2048):
            core.ram[i] = 0
    with open(out, "wb") as f:
        for k in range(n):
            pad[0] = pads[k] if k < len(pads) else 0
            pad2[0] = pads2[k] if k < len(pads2) else 0
            polls[0] = 0
            if k in resets:
                core.lib.retro_reset()
            core.lib.retro_run()
            f.write(bytes(core.ram[:2048]) + struct.pack("<H", min(polls[0], 65535)))


main()
