#!/usr/bin/env python3
"""AccuracyCoin on a libretro core: controller 1 from a pads file (our bit order), then the result bytes
$0400-$04FF from the core's system RAM (libretro memory id 2). Prints core name/version; EXPECT=name asserts it.
Unproved tooling.  python3 -I libcoin.py CORE.so ROM PADS FRAMES OUT.ram"""
import ctypes, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import refcompare as rc
class SI(ctypes.Structure):
    _fields_ = [("name", ctypes.c_char_p), ("ver", ctypes.c_char_p), ("ext", ctypes.c_char_p), ("nf", ctypes.c_bool), ("bl", ctypes.c_bool)]
core, rom, pads, n, out = sys.argv[1], sys.argv[2], open(sys.argv[3], 'rb').read(), int(sys.argv[4]), sys.argv[5]
si = SI(); ctypes.CDLL(core).retro_get_system_info(ctypes.byref(si))
name = si.name.decode(); print('core:', name, si.ver.decode())
if os.environ.get('EXPECT') and os.environ['EXPECT'] != name: print('WRONG CORE'); sys.exit(4)
frame = [0]
# libretro joypad ids: B 0, Y 1, Select 2, Start 3, Up 4, Down 5, Left 6, Right 7, A 8
IDS = {8: 0, 0: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7}   # libretro id -> our bit
def state(port, device, index, ident):
    if port != 0 or device != 1 or ident not in IDS: return 0
    p = pads[frame[0]] if frame[0] < len(pads) else 0
    return (p >> IDS[ident]) & 1
orig = rc.STATE_CB
cb = orig(state)
rc.STATE_CB = lambda f: cb
c = rc.Core(core, rom)
for k in range(n):
    frame[0] = k
    c.lib.retro_run()
open(out, 'wb').write(bytes(c.ram[:2048]))
p = c.frame()
if c.pixel_format == 2: p = [(((v >> 11) & 31) * 255 // 31, ((v >> 5) & 63) * 255 // 63, (v & 31) * 255 // 31) if isinstance(v, int) else v for v in p]
elif c.pixel_format == 0: p = [(((v >> 10) & 31) * 255 // 31, ((v >> 5) & 31) * 255 // 31, (v & 31) * 255 // 31) if isinstance(v, int) else v for v in p]
rc.png(out + '.png', p)
print('frames', n)
