#!/usr/bin/env python3
"""Packs a certificate into the stdin format of harness/check (`nes_check`, rechecked with AnTT alone):
frames u32 LE, address u16 LE, value u8, trace length u32 LE, the trace, then the iNES image. Unproved.

    python3 -I tools/pack-cert.py ROM PADS FRAMES ADDRESS_HEX VALUE_HEX OUT
    nes_check-rechecked < OUT; echo $?      # 0 valid, 1 not valid, 2 malformed input
"""
import struct
import sys

rom, pads, frames, addr, value, out = sys.argv[1:7]
p = open(pads, "rb").read()
r = open(rom, "rb").read()
open(out, "wb").write(struct.pack("<IHBI", int(frames), int(addr, 16), int(value, 16), len(p)) + p + r)
