#!/usr/bin/env python3
"""Writes the docs section (full table: evidence classes, sources, method) and the README section (compact).
Reads cells.json (assemble2.py) and the AccuracyCoin per-page table. Unproved tooling."""
import json, os, re, sys
D = os.environ.get('OUT_DIR', os.path.expanduser('~/big/rattletoads/disagree')) + '/'
v = json.load(open(D + 'cells.json'))
exec(open(D + 'rowsdef.py').read())
CORES = ['ours', 'mesen2', 'mesen1', 'nestopia', 'fceumm', 'quicknes', 'jsnes', 'neshawk']
HEAD = ['Rattletoads', 'Mesen2 2.1.1', 'Mesen 0.9.9 (libretro)', 'Nestopia 2.0.0', 'FCEUmm', 'QuickNES', 'jsnes 3.1.0', 'NesHawk (BizHawk 2.4.2)']
SRC = {
 'Official instructions': 'NESdev "Instruction reference"; blargg instr_test-v5',
 'Unofficial instructions, unstable ones included': 'NESdev "CPU unofficial opcodes", "Programming with unofficial opcodes"; instr_test-v5 03, 07, instr_misc 04, instr_timing 1',
 'Page-crossing wrap': 'NESdev "CPU addressing modes"; instr_misc 01, 02',
 'Instruction and branch timing': 'NESdev "Cycle counting", 6502_cpu.txt; instr_timing 2, branch_timing_tests, cpu_timing_test6',
 'Dummy reads': '6502_cpu.txt (per-cycle tables); instr_misc 03, cpu_dummy_reads',
 'Dummy writes': '6502_cpu.txt (per-cycle tables); cpu_dummy_writes',
 'Code in I/O space, open bus': 'NESdev "Open bus behavior"; cpu_exec_space',
 'Interrupt timing (NMI, IRQ, BRK, DMA)': 'NESdev "CPU interrupts"; cpu_interrupts_v2',
 'CPU state at power-on and Reset': 'NESdev "CPU power up state"; cpu_reset',
 'Vblank flag and NMI timing': 'NESdev "PPU frame timing", "NMI"; ppu_vbl_nmi, vbl_nmi_timing',
 'Sprite 0 hit': 'NESdev "PPU OAM" (sprite 0 hits), "PPU rendering"; sprite_hit_tests_2005.10.05',
 'Sprite overflow (with its hardware bug)': 'NESdev "PPU sprite evaluation"; sprite_overflow_tests',
 'APU frame counter and length counters': 'NESdev "APU Frame Counter", "APU Length Counter"; apu_test 1-6, blargg_apu_2005.07.30',
 'APU after Reset': 'NESdev "CPU power up state" (APU at Reset); apu_reset',
 'DMC channel': 'NESdev "APU DMC"; apu_test 7, 8',
 'OAM and DMC DMA': 'NESdev "DMA"; sprdma_and_dmc_dma, dmc_dma_during_read4',
 'Two $2007 reads on adjacent cycles': 'NESdev "DMA" (DMC DMA during a $2007 read); dmc_dma_during_read4 double_2007_read',
 'MMC3 IRQ counter (rev B)': 'NESdev "MMC3" (IRQ counter, revision B); mmc3_test, mmc3_test_2 1-5',
 'Other chips: MMC3 rev A, MMC6 (not held against anyone)': 'NESdev "MMC3" (revision A, MMC6); 6-MMC3_alt, 6-MMC6',
}
def cell(rs, c, letters):
    vs = [v[r][c] for r in rs]
    n = len(vs); p = sum(x == 'pass' for x, _ in vs)
    nr = sum(x.startswith('not') for x, _ in vs)
    ks = ''.join(sorted(set(k for x, k in vs if k))) if letters else ''
    if sum(x.startswith('stops') for x, _ in vs) == n: return 'stops'
    if nr == n: return 'not run' if all(x == 'not run' for x, _ in vs) else 'not read'
    s = ('pass (%d)' % p) if p == n and nr == 0 else '%d of %d' % (p, n - nr)
    nread = sum(x == 'not read' for x, _ in vs); nrun = sum(x == 'not run' for x, _ in vs)
    if nread: s += ', %d not read' % nread
    if nrun: s += ', %d not run' % nrun
    return (s + ' ' + ks).strip()
def table(letters, sources):
    out = '| Rule | ROMs | ' + ' | '.join(HEAD) + (' | Source (NESdev; test set) |' if sources else ' |') + '\n'
    out += '|' + '---|' * (len(HEAD) + 2 + bool(sources)) + '\n'
    for name, rs in ROWS:
        out += '| %s | %d | %s |%s\n' % (name, len(rs), ' | '.join(cell(rs, c, letters) for c in CORES), (' %s |' % SRC[name]) if sources else '')
    tot = [r for name, rs in ROWS[:-1] for r in rs]
    out += '| **All rows above but the last** | %d | %s |%s\n' % (len(tot), ' | '.join(cell(tot, c, letters) for c in CORES), ' |' if sources else '')
    return out
ac = ''.join(l for l in open(D + 'pages.md') if not l.startswith('<!--'))
ac = ac.replace('| ours |', '| Rattletoads |')
open(D + 'docs-section.md', 'w').write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs-template.md')).read().replace('@RULETABLE@', table(True, True).strip()).replace('@ACPAGES@', ac.strip()))
open(D + 'readme-section.md', 'w').write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'readme-template.md')).read().replace('@RULETABLE@', table(False, False).strip()))
print('written')
