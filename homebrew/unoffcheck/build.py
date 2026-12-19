#!/usr/bin/env python3
"""Builds homebrew/unoffcheck/unoffcheck.nes (NROM-128, CHR all zero). Unproved tooling.

    python3 homebrew/unoffcheck/build.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
prg = os.path.join(HERE, "unoffcheck.prg")
subprocess.run([sys.executable, os.path.join(ROOT, "tools", "asm6502.py"), os.path.join(HERE, "unoffcheck.s"), prg],
               check=True)
code = open(prg, "rb").read()
os.remove(prg)
assert len(code) == 16384, len(code)
header = b"NES\x1a" + bytes([1, 1, 0, 0]) + bytes(8)
open(os.path.join(HERE, "unoffcheck.nes"), "wb").write(header + code + bytes(8192))
