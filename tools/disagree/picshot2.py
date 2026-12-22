import sys, pickle, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import refcompare as rc
core, rom, n, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
c = rc.Core(core, rom)
for _ in range(n): c.lib.retro_run()
p = c.frame()
if c.pixel_format == 2: p = [(((v >> 11) & 31) * 255 // 31, ((v >> 5) & 63) * 255 // 63, (v & 31) * 255 // 31) if isinstance(v, int) else v for v in p]
elif c.pixel_format == 0: p = [(((v >> 10) & 31) * 255 // 31, ((v >> 5) & 31) * 255 // 31, (v & 31) * 255 // 31) if isinstance(v, int) else v for v in p]
rc.png(out + '.png', p)
