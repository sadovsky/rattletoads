import sys
sys.path.insert(0, '/home/sadovsky/code/rattletoads/tools')
import refcompare as rc
core, rom, n, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
c = rc.Core(core, rom)
with open(out, 'wb') as f:
    for _ in range(n):
        c.lib.retro_run(); f.write(bytes(c.ram[:2048]))
