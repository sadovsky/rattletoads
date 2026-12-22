#!/usr/bin/env python3
"""AccuracyCoin passes per page and core, from each core's result RAM ($0000-$07FF) or our runner's text output.
Run from the repository root; RAM files in AC_DIR (default ~/big/rattletoads/accuracycoin). Unproved tooling."""
import subprocess, collections, re, os
W = os.environ.get('AC_DIR', os.path.expanduser('~/big/rattletoads/accuracycoin')) + '/'
def txt(f): return subprocess.run(['python3', '-I', 'tools/accuracycoin.py', 'read', W + f], capture_output=True, text=True).stdout.splitlines()
cores = [('Rattletoads baseline (245daa3)', open('results/accuracycoin/main-245daa3.txt').read().splitlines()),
         ('Rattletoads after batch A (b955e8f)', open('results/accuracycoin/main-b955e8f.txt').read().splitlines()),
         ('Mesen2 2.1.1', txt('mesen2.ram')), ('Mesen 0.9.9', txt('mesen.ram')), ('Nestopia', txt('nestopia.ram')),
         ('FCEUmm', txt('fceumm.ram')), ('QuickNES', txt('quicknes.ram')), ('jsnes 3.1.0', txt('jsnes.ram'))]
tab = collections.OrderedDict(); tot = {}
for name, out in cores:
    tot[name] = [l for l in out if l.startswith('frames')][0]
    for l in out:
        w = l.split()
        if len(w) < 4 or 'DRAW' in l or l.startswith('frames') or not w[0].isdigit(): continue
        d = tab.setdefault(w[1], {}).setdefault(name, [0, 0]); d[0] += bool(re.search(r'\s{2}pass\b', l)); d[1] += 1
for name, _ in cores: print('<!--', name, tot[name], '-->')
print('| AccuracyCoin page | tests | ' + ' | '.join(n for n, _ in cores) + ' |'); print('|' + '---|' * (len(cores) + 2))
for p, d in tab.items():
    print('| %s | %d | ' % (p, d['Nestopia'][1]) + ' | '.join(str(d[c][0]) for c, _ in cores) + ' |')
print('| **All** | 147 | ' + ' | '.join(str(sum(tab[p][c][0] for p in tab)) for c, _ in cores) + ' |')
