import sys, subprocess, os, itertools
from concurrent.futures import ThreadPoolExecutor
S = os.path.dirname(os.path.abspath(__file__))
BIN = '/home/sadovsky/code/rattletoads/bazel-bin/harness/frames/nes_frames_o3'
F, R = 61440, 2048
def ours(rom, n, line, dot, odd, cut, tag):
    out = f'{S}/o-{tag}.bin'
    subprocess.run([BIN, rom, str(n), out, str(line), str(dot), str(odd), str(cut)], capture_output=True)
    d = open(out, 'rb').read(); os.remove(out)
    return [d[k*(F+R)+F:(k+1)*(F+R)] for k in range(len(d)//(F+R))]
def score(name, rom, n, core, line, dot, odd, cut, tag):
    ref = open(f'{S}/{name}.{core}.bin', 'rb').read()
    o = ours(rom, n, line, dot, odd, cut, tag)
    return sum(1 for k in range(min(len(o), n)) if o[k] == ref[k*R:(k+1)*R]), len(o)
if __name__ == '__main__':
    name, rom, n, core = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    lines = [int(x) for x in sys.argv[5].split(',')]
    dots = range(int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8]))
    odds = [int(x) for x in sys.argv[9].split(',')]
    cuts = [int(x) for x in sys.argv[10].split(',')]
    grid = list(itertools.product(lines, dots, odds, cuts))
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda g: (score(name, rom, n, core, *g, f'{g[0]}-{g[1]}-{g[2]}-{g[3]}'), g), grid))
    res.sort(key=lambda r: -r[0][0])
    for (s, tot), g in res[:15]:
        print(s, '/', tot, 'line dot odd cut =', g)
