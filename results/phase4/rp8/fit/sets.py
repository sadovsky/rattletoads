import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit import score
from concurrent.futures import ThreadPoolExecutor
line, lo, hi, cut = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
roms = [l.split() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'list.txt'))]
for core in ('mesen', 'nestopia'):
    for name, rom, n in roms:
        n = int(n)
        with ThreadPoolExecutor(6) as ex:
            r = list(ex.map(lambda d: (d, score(name, rom, n, core, line, d, 0, cut, f'{core}{name}{d}')), range(lo, hi)))
        perfect = [d for d, (s, t) in r if s == n]
        best = max(s for d, (s, t) in r)
        print(core, name, 'best', best, '/', n, 'perfect dots:', perfect, flush=True)
