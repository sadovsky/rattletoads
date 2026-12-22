#!/usr/bin/env python3
"""Runs a blargg test ROM on a libretro NES core with no input and reads its result from $6000-$60FF
(status byte, the DE B0 61 signature, then the text), through the memory map the core registers
(environment command 36, SET_MEMORY_MAPS). Unproved tooling; the core is loaded read-only.
    python3 -I libtest.py CORE.so ROM FRAMES [key=value ...]   (core options)
Prints: status, signature, last line of the text."""
import ctypes, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import refcompare as rc

class Desc(ctypes.Structure):
    _fields_ = [("flags", ctypes.c_uint64), ("ptr", ctypes.c_void_p), ("offset", ctypes.c_size_t), ("start", ctypes.c_size_t),
                ("select", ctypes.c_size_t), ("disconnect", ctypes.c_size_t), ("len", ctypes.c_size_t), ("addrspace", ctypes.c_char_p)]
class MMap(ctypes.Structure):
    _fields_ = [("descriptors", ctypes.POINTER(Desc)), ("num", ctypes.c_uint)]

maps = []
orig = rc.ENV_CB
def hooked(f):
    def env(cmd, data):
        if cmd & 0xFFFF == 36 and data:
            m = ctypes.cast(data, ctypes.POINTER(MMap))[0]
            for i in range(m.num):
                d = m.descriptors[i]; maps.append((d.start, d.len, d.ptr, d.offset, d.select))
            return True
        return f(cmd, data)
    return orig(env)
rc.ENV_CB = hooked
core, rom, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
class SI(ctypes.Structure):
    _fields_ = [("name", ctypes.c_char_p), ("ver", ctypes.c_char_p), ("ext", ctypes.c_char_p), ("nf", ctypes.c_bool), ("bl", ctypes.c_bool)]
_si = SI(); ctypes.CDLL(core).retro_get_system_info(ctypes.byref(_si))
print('core:', _si.name.decode(), _si.ver.decode())
import os
if os.environ.get('EXPECT') and os.environ['EXPECT'] != _si.name.decode():
    print('WRONG CORE'); sys.exit(4)
opts = dict(a.split('=', 1) for a in sys.argv[4:])
c = rc.Core(core, rom, opts)
w = None
done = 0
reset_done = False
resets = 0; last_reset = -1000
seen80 = False
for k in range(n):
    c.lib.retro_run()
    if w is None:
        ws = [m for m in maps if m[2] and m[0] <= 0x6000 < m[0] + max(m[1], 1)]
        if ws: w = ws[0]
    if w:
        h = ctypes.string_at(w[2] + w[3] + (0x6000 - w[0]), 4)
        if h == bytes([0x80, 0xDE, 0xB0, 0x61]): seen80 = True     # running: a real result must follow this
    if w and k % 30 == 29:
        b = ctypes.string_at(w[2] + w[3] + (0x6000 - w[0]), 256)
        if b[1:4] == bytes([0xDE, 0xB0, 0x61]) and b[0] == 0x81 and k - last_reset >= 60 and resets < 5:
            c.lib.retro_reset(); reset_done = True; resets += 1; last_reset = k   # the test asks for the console Reset button
        if b[1:4] == bytes([0xDE, 0xB0, 0x61]) and b[0] < 0x80 and seen80:
            done += 1
            if done == 2: break
if not w:
    print('no $6000 in memory map'); sys.exit(2)
b = ctypes.string_at(w[2] + w[3] + (0x6000 - w[0]), 256)
if b[1:4] != bytes([0xDE, 0xB0, 0x61]):
    print('no result (signature %s)' % b[1:4].hex()); sys.exit(3)
if not seen80 or b[0] >= 0x80 or done < 2:
    print('no result (status %02X, running status $80 %s, final status seen %d times)' % (b[0], 'seen' if seen80 else 'never seen', done)); sys.exit(3)
txt = b[4:].split(b'\0')[0].decode('latin1').strip().split('\n')
print('status %02X frames %d%s | %s' % (b[0], k + 1, ' (after %d Reset%s)' % (resets, 's' if resets > 1 else '') if reset_done else '', txt[-1] if txt else ''))
