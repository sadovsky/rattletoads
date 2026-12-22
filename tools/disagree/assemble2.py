#!/usr/bin/env python3
"""Per-core test-ROM table with an evidence class per cell. Unproved tooling.

Evidence classes: S = $6000 with signature (DE B0 61, status $80 seen first, then a final status read twice),
N = nametable text, F = screen font match (the picture's 8x8 cells matched against the ROM's own font),
and "not read" when none of these gave a verdict. Every column, ours included, comes from these readers;
no cell is "picture equals another core's"."""
import re, os, sys
D = os.environ.get('OUT_DIR', os.path.expanduser('~/big/rattletoads/disagree')) + '/'
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..') + '/'
CORES = ['ours', 'mesen2', 'mesen1', 'nestopia', 'fceumm', 'quicknes', 'jsnes', 'neshawk']
v = {}                                    # rom -> core -> (verdict, class)

def verdict(t):
    low = t.lower()
    if 'wrong core' in low: return 'WRONG CORE'
    if 'no result' in low or 'not read' in low: return None
    m = re.search(r'status ([0-9a-f]{2})', low)
    if m:
        s = int(m.group(1), 16)
        if s == 0: return 'pass'
        if s < 0x80: return 'fail #%d' % s
    t = t.split('|')[-1]
    if 'passed' in t.lower(): return 'pass'
    if 'failed' in t.lower():
        m = re.search(r'#\s*(\d+)', t); return 'fail #' + m.group(1) if m else 'fail'
    return None

def put(rom, core, cell, klass, override=True):
    x = verdict(cell)
    if x is None:
        v.setdefault(rom, {}).setdefault(core, ('not read', ''))
        return
    if override or v.get(rom, {}).get(core, ('not read',))[0] == 'not read':
        v.setdefault(rom, {})[core] = (x, klass)

def rows(fn):
    for line in open(D + fn):
        parts = line.rstrip('\n').split('\t')
        yield parts[0], [(p.split(': ', 1)[0], p.split(': ', 1)[1] if ': ' in p else '') for p in parts[1:]]

# Screen-only readers first (older runs): Nestopia by nametable, QuickNES / Mesen 1 / FCEUmm by font match, jsnes's
# nametable fallback. Their $6000 parts are not used: the strict $6000 reader below replaces them.
SCREEN = {'nestopia': 'N', 'quicknes': 'F', 'mesen': 'F', 'fceumm': 'F'}
for fn in ['verdicts4a.tsv', 'verdicts5.tsv', 'verdicts3.tsv', 'verdicts5m.tsv']:
    for rom, cells in rows(fn):
        for core, cell in cells:
            name = 'mesen1' if core == 'mesen' else core
            if core == 'jsnes':
                if 'screen:' in cell: put(rom, 'jsnes', cell.split('screen:', 1)[1], 'N')
                continue
            if 'status' in cell.split('/ screen:')[0] and core in ('mesen', 'fceumm'):
                cell = cell.split('/ screen:', 1)[1] if '/ screen:' in cell else 'no result'
            elif '/ screen:' in cell:
                cell = cell.split('/ screen:', 1)[1]
            put(rom, name, cell, SCREEN[core])
# The strict $6000 reader, run 2026-12-21/22 (ours through nes_frames' prg mode, Mesen 1, FCEUmm, jsnes).
for rom, cells in rows('verdicts6.tsv'):
    for core, cell in cells:
        name = 'mesen1' if core == 'mesen' else core
        if core == 'jsnes' and 'screen:' in cell: put(rom, 'jsnes', cell.split('screen:', 1)[1], 'N', override=False)
        elif 'status' in cell and 'no result' not in cell: put(rom, name, cell, 'S')
        else: put(rom, name, 'no result', '', override=False)
for rom, cells in rows('verdicts6s.tsv'):            # ours, on-screen ROMs, font match
    for core, cell in cells: put(rom, 'ours', cell, 'F')
for rom, cells in rows('verdicts7.tsv'):             # Mesen2 2.1.1, $6000 through Lua
    for core, cell in cells: put(rom, 'mesen2', cell, 'S')
if os.path.exists(D + 'verdicts8.tsv'):
    for rom, cells in rows('verdicts8.tsv'):         # Mesen2 2.1.1, nametable through Lua
        for core, cell in cells: put(rom, 'mesen2', cell, 'N', override=False)
EXTRA = [tuple(x) for x in __import__('json').load(open(D + 'ours-extra.json'))] if os.path.exists(D + 'ours-extra.json') else []
# By hand (2026-12-21), reader that presses Reset when the prompt goes away: Nestopia nametable, QuickNES font.
for rom, c, x, k in [('cpu_reset/ram_after_reset.nes', 'nestopia', 'pass', 'N'), ('cpu_reset/registers.nes', 'nestopia', 'pass', 'N'),
                     ('cpu_reset/ram_after_reset.nes', 'quicknes', 'pass', 'F'), ('cpu_reset/registers.nes', 'quicknes', 'fail #3', 'F'),
                     ('apu_reset/4017_written.nes', 'nestopia', 'pass', 'N'), ('apu_reset/4017_written.nes', 'quicknes', 'fail #2', 'F'),
                     ('cpu_dummy_reads/cpu_dummy_reads.nes', 'ours', 'pass', 'F'), ('cpu_dummy_reads/cpu_dummy_reads.nes', 'mesen1', 'pass', 'F')] + EXTRA:
    v[rom][c] = (x, k)
for rom in v:
    if rom.startswith(('cpu_reset/', 'apu_reset/')): v[rom]['jsnes'] = ('not run', '')   # jsnes has no Reset button
    for c in CORES: v[rom].setdefault(c, ('not run', ''))
    nh = rom.startswith(('ppu_vbl_nmi/rom_singles/', 'cpu_interrupts_v2/rom_singles/'))
    v[rom]['neshawk'] = ('pass', 'N') if nh else ('not run', '')     # BizHawk 2.4.2: $6000 not readable there; nametable text, checked on screenshots
for rom in v:                                        # ours stops at the 8 unstable opcodes (core stops)
    if v[rom]['ours'][0] == 'not read' and rom.split('/')[-1] in ('03-immediate.nes', '07-abs_xy.nes', '04-dummy_reads_apu.nes', '1-instr_timing.nes'):
        v[rom]['ours'] = ('stops (unstable opcode)', '')

with open(D + 'test-roms.tsv', 'w') as f:
    f.write('rom\t' + '\t'.join(CORES) + '\n')
    for rom in sorted(v):
        f.write(rom + '\t' + '\t'.join((x + (' [%s]' % k if k else '')) for x, k in (v[rom][c] for c in CORES)) + '\n')

exec(open(D + 'rowsdef.py').read())
import json
open(D + 'cells.json', 'w').write(json.dumps({r: v[r] for r in v}))                 # ROWS, shared with assemble.py
used = set(r for _, rs in ROWS for r in rs)
missing = [r for r in v if r not in used]
if missing: print('UNGROUPED', missing, file=sys.stderr)
def cell(rs, c):
    vs = [v[r][c] for r in rs]
    n = len(vs); p = sum(x == 'pass' for x, _ in vs)
    nr = sum(x.startswith('not') for x, _ in vs)
    ks = ''.join(sorted(set(k for x, k in vs if k)))
    if nr == n: return 'not run' if all(x == 'not run' for x, _ in vs) else 'not read'
    st = sum(x.startswith('stops') for x, _ in vs)
    if st == n: return 'stops (unstable opcodes)'
    s = ('pass (%d)' % p) if p == n and nr == 0 else '%d of %d' % (p, n - nr)
    if nr: s += ', %d not read/run' % nr
    return s + ' ' + ks
with open(D + 'table2.md', 'w') as f:
    f.write('| Rule | ROMs | ' + ' | '.join(CORES) + ' |\n|' + '---|' * (len(CORES) + 2) + '\n')
    for name, rs in ROWS:
        f.write('| %s | %d | %s |\n' % (name, len(rs), ' | '.join(cell(rs, c) for c in CORES)))
    tot = [r for name, rs in ROWS[:-1] for r in rs]
    f.write('| **All rows above but the last** | %d | %s |\n' % (len(tot), ' | '.join(cell(tot, c) for c in CORES)))
print(open(D + 'table2.md').read())
