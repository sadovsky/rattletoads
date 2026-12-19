import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit import score
from concurrent.futures import ThreadPoolExecutor
name, rom, n, core = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
pts = [tuple(int(v) for v in p.split(':')) for p in sys.argv[5:]]
with ThreadPoolExecutor(6) as ex:
    r = list(ex.map(lambda p: (p, score(name, rom, n, core, p[0], p[1], p[2], p[3], 'p%d_%d_%d_%d' % p)), pts))
for p, (s, t) in r: print(name, core, 'line,dot,odd,cut', p, s, '/', n)
