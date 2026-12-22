#!/usr/bin/env python3
"""Reads a blargg test ROM's own on-screen result from a libretro core that does not publish $6000.
Unproved tooling; the core is loaded read-only.
  python3 -I nttest.py nt  CORE.so ROM FRAMES        nametable text through the core's memory map ($2000 at 0x80002000)
  python3 -I nttest.py ocr CORE.so ROM FRAMES FONT   the final picture matched cell by cell against FONT
  python3 -I nttest.py font CORE.so ROM OUT          save the pattern table ($0000-$1FFF) as FONT (needs nt support)
Each run first prints the core name and version it loaded; EXPECT=name makes a mismatch an error.
The verdict is the last line of text containing 'Passed', 'Failed', 'passed' or 'failed'."""
import ctypes, sys, os, pickle
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import refcompare as rc

class Desc(ctypes.Structure):
    _fields_ = [("flags", ctypes.c_uint64), ("ptr", ctypes.c_void_p), ("offset", ctypes.c_size_t), ("start", ctypes.c_size_t),
                ("select", ctypes.c_size_t), ("disconnect", ctypes.c_size_t), ("len", ctypes.c_size_t), ("addrspace", ctypes.c_char_p)]
class MMap(ctypes.Structure):
    _fields_ = [("descriptors", ctypes.POINTER(Desc)), ("num", ctypes.c_uint)]
class SI(ctypes.Structure):
    _fields_ = [("name", ctypes.c_char_p), ("ver", ctypes.c_char_p), ("ext", ctypes.c_char_p), ("nf", ctypes.c_bool), ("bl", ctypes.c_bool)]
maps = []
orig = rc.ENV_CB
def hooked(f):
    def env(cmd, data):
        if cmd & 0xFFFF == 36 and data:
            m = ctypes.cast(data, ctypes.POINTER(MMap))[0]
            for i in range(m.num):
                d = m.descriptors[i]; maps.append((d.start, d.len, d.ptr, d.offset))
            return True
        return f(cmd, data)
    return orig(env)
rc.ENV_CB = hooked

mode, core, rom = sys.argv[1], sys.argv[2], sys.argv[3]
if mode == 'ours':
    # Our core: `core` is nes_frames; its pictures (NES colour numbers) every 30 frames, read by the same font match.
    import subprocess, tempfile
    print('core: ours', os.path.realpath(core))
    class Ours:
        def __init__(self):
            self.k = 0; self.resets = []; self.cache = None
            self.lib = self
        def retro_run(self): self.k += 1
        def retro_reset(self): self.resets.append(self.k + 1); self.cache = None
        def frame(self):
            if self.cache is None or self.k > self.cache[0]:
                n = max(self.k, 600) if self.cache is None else self.k + 600
                d = tempfile.mkdtemp(dir=os.path.expanduser('~/big/rattletoads/disagree'))
                pads = os.path.join(d, 'p'); open(pads, 'wb').close(); out = os.path.join(d, 'o')
                cmd = [core, rom, str(n), out, pads] + (['resets', ','.join(map(str, self.resets))] if self.resets else [])
                subprocess.run(cmd, stdout=subprocess.DEVNULL, check=True)
                b = open(out, 'rb').read(); os.remove(out); os.remove(pads); os.rmdir(d)
                F = 61440 + 2048
                self.cache = (len(b) // F, b)
            n, b = self.cache
            f = min(self.k, n) - 1
            return list(b[f * (61440 + 2048): f * (61440 + 2048) + 61440])
    c = Ours()
else:
    lib = ctypes.CDLL(core); si = SI(); lib.retro_get_system_info(ctypes.byref(si))
    name = si.name.decode(); print('core:', name, si.ver.decode())
    if os.environ.get('EXPECT') and os.environ['EXPECT'] != name:
        print('WRONG CORE'); sys.exit(4)
    c = rc.Core(core, rom)

def ppu(addr, n):
    for start, ln, ptr, off in maps:
        if ptr and start <= 0x80000000 + addr and 0x80000000 + addr + n <= start + ln:
            return ctypes.string_at(ptr + off + 0x80000000 + addr - start, n)
    return None

def decode(rows, shift):
    # blargg's shells put character c at tile c (older ROMs) or at tile c - 32 (newer ones)
    return [''.join(chr(t + shift) if 32 <= t + shift < 127 else ' ' for t in r) for r in rows]

import re
ACCEPT = [x for x in os.environ.get('ACCEPT', '').split(',') if x]   # checksums a CRC-printing test accepts
CODES = os.environ.get('CODES') == '1'                                  # 2005 APU tests: "$01" passes, "$nn" is failure nn

def verdict(rows):
    for shift in (0, 32):
        lines = decode(rows, shift)
        hits = [l for l in lines if 'passed' in l.lower() or 'failed' in l.lower()]
        if hits: return hits[-1].strip()
        if ACCEPT:
            crcs = [m for l in lines for m in re.findall(r'\b[0-9A-F]{8}\b', l)]
            if crcs: return ('Passed (prints %s, accepted)' if crcs[-1] in ACCEPT else 'Failed (prints %s, accepts ' + '/'.join(ACCEPT) + ')') % crcs[-1]
        if CODES:
            codes = [m.group(1) for l in lines for m in [re.match(r'^\s*\$([0-9A-F]{2})\s*$', l)] if m]
            if codes: return 'Passed ($01)' if codes[-1] == '01' else 'Failed (code $%s)' % codes[-1]
    return None

if mode == 'font':
    for _ in range(int(os.environ.get('FONT_FRAMES', '600'))): c.lib.retro_run()
    pickle.dump(b''.join(ppu(a, 0x400) for a in range(0, 0x2000, 0x400)), open(sys.argv[4], 'wb')); print('saved'); sys.exit()

n = int(sys.argv[4])
if mode == 'nt':
    def text():
        t = ppu(0x2000, 0x3C0)
        if t is None: return None
        return [list(t[r * 32:(r + 1) * 32]) for r in range(30)]
else:
    pat = pickle.load(open(sys.argv[5], 'rb'))
    glyph = {}
    for half in (0, 0x1000):
        for t in range(256):
            b = pat[half + t * 16: half + t * 16 + 16]
            g = tuple(tuple(1 if ((b[y] | b[y + 8]) >> (7 - x)) & 1 else 0 for x in range(8)) for y in range(8))
            if any(any(r) for r in g):
                glyph.setdefault(g, t)
    align = None
    def text():
        global align
        p = c.frame(); bg = max(set(p), key=p.count)
        bits = [[0 if p[y * 256 + x] == bg else 1 for x in range(256)] for y in range(240)]
        def read(dx, dy):
            out = []; hit = 0
            for r in range((240 - dy) // 8):
                s = []
                for col in range((256 - dx) // 8):
                    g = tuple(tuple(bits[dy + r * 8 + y][dx + col * 8 + x] for x in range(8)) for y in range(8))
                    t = glyph.get(g)
                    if t is not None: hit += 1
                    s.append(t if t is not None else (0 if not any(any(q) for q in g) else -1))
                out.append(s)
            return out, hit
        if align is None:
            best = max(((read(dx, dy)[1], dx, dy) for dy in range(8) for dx in range(8)))
            if best[0] < 2: return None
            align = best[1:]
        return read(*align)[0]

k = 0; last = None; same = 0; reset_done = False; seen_prompt = 0; resets = 0
while k < n:
    for _ in range(30): c.lib.retro_run()
    k += 30
    lines = text()
    v = verdict(lines) if lines else None
    prompt = bool(lines) and any('press reset' in l.lower() for l in decode(lines, 0) + decode(lines, 32))
    if prompt and not seen_prompt: seen_prompt = k
    if seen_prompt and not v and resets < 5 and (not prompt or k - seen_prompt >= 120):   # "Press reset AFTER this message disappears"
        c.lib.retro_reset(); reset_done = True; resets += 1; seen_prompt = 0   # a test may ask again
    if v and v == last:
        same += 1
        if same >= 2: break
    else:
        same = 0
    last = v
if os.environ.get('DUMP') and lines: print('\n'.join(l.rstrip() for l in decode(lines, int(os.environ['DUMP'])) if l.strip()))
print('frames %d%s | %s' % (k, ' (after %d Reset%s)' % (resets, 's' if resets > 1 else '') if reset_done else '', last if last else 'not read'))
