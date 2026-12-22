#!/usr/bin/env python3
"""AccuracyCoin (100thCoin, MIT; https://github.com/100thCoin/AccuracyCoin) on the proved core. Unproved tooling.

    python3 -I tools/accuracycoin.py pads OUT [PAGE:ROW ...]   controller input: mark these tests skipped (B), then Start
    python3 -I tools/accuracycoin.py read RAM.bin              the result of every test, from the last frame's RAM

The test list (pages, names, result addresses) is parsed from the ROM's own source,
fixtures/accuracycoin/AccuracyCoin.asm ("TestPages:"). Each test stores one byte in $0400-$04FF (a few in
page 3): bit 0 set is PASS (bits 2-7 then name an accepted variant), otherwise FAIL with error code
byte >> 2 (TEST_Fail: `ErrorCode << 2 | 2`); $FF is skipped, $00 not run. The meaning of each code is
taken from the ROM's README. Page 15 holds the five "DRAW" entries, which print information and are not
scored; the all-tests mode leaves them out.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'fixtures', 'accuracycoin', 'AccuracyCoin.asm')
README = os.path.join(HERE, '..', 'fixtures', 'accuracycoin', 'README.md')
A, B, SELECT, START, UP, DOWN, LEFT, RIGHT = 1, 2, 4, 8, 16, 32, 64, 128

def pages():
    lines = open(SRC, encoding='latin1').read().split('\n')
    addr = {}
    for l in lines:
        m = re.match(r'^(result_\w+)\s*=\s*\$([0-9A-Fa-f]+)', l)
        if m: addr[m.group(1)] = int(m.group(2), 16)
    out, cur, started = [], None, False
    for l in lines:
        s = l.strip()
        if s.startswith('TestPages:'): started = True; continue
        if not started: continue
        m = re.match(r'^Suite_(\w+):', s)
        if m: cur = {'suite': m.group(1), 'tests': []}; out.append(cur); continue
        if cur is None: continue
        m = re.match(r'^(table|tblf\d)\s+(.*)$', s)
        if m:
            parts = [p.strip() for p in re.split(r',(?=(?:[^"]*"[^"]*")*[^"]*$)', m.group(2))]
            k = parts.index('$FF')
            name = ''.join(p.strip('"') if p.startswith('"') else ' ' + p.replace('str_', '') for p in parts[:k])
            cur['tests'].append((re.sub(r'\s+', ' ', name).strip(), addr.get(parts[k + 1])))
        elif s.startswith('.byte $FF') and cur['tests']:
            cur = None
    return [p for p in out if p['tests']]

def codes():
    text = open(README, encoding='utf-8').read()
    sec = {}
    for m in re.finditer(r'^### (.+?)\n(.*?)(?=^#)', text, re.S | re.M):
        d = {}
        for c, t in re.findall(r'^\s*([0-9A-Z]):\s*(.+)$', m.group(2), re.M):
            c = int(c) if c.isdigit() else ord(c) - 55
            d[c] = (d[c] + ' / ' + t.strip()) if c in d else t.strip()
        sec.setdefault(m.group(1).strip().lower(), d)
    # Misaligned OAM2 Address: the ROM's test 2 ("Verify OAMDATA is readable", AccuracyCoin.asm) has no README line,
    # so the ROM's codes 3 and 4 are the README's 2 and 3.
    m2 = sec.get('misaligned oam2 address')
    if m2: sec['misaligned oam2 address'] = {1: m2.get(1, ''), 2: 'OAMDATA ($2004) should be readable (ROM test 2; not in the README).', 3: m2.get(2, ''), 4: m2.get(3, '')}
    # The menu shortens some names ("Stale Sprite Shift Regs" for the README's "... Registers").
    for k in list(sec):
        if k.endswith(' registers'): sec.setdefault(k[:-len('isters')] + 's', sec[k])
    return sec

def make_pads(out, skips, total=30000):
    seq = [0] * 60
    def press(b, hold=2, gap=6):
        seq.extend([b] * hold + [0] * gap)
    page = 0
    for p, r in sorted(skips):
        while page < p: press(RIGHT, gap=10); page += 1
        for _ in range(r + 1): press(DOWN)
        press(B)
        for _ in range(r + 1): press(UP)
    press(START)
    seq.extend([0] * (total - len(seq)))
    open(out, 'wb').write(bytes(seq[:total]))

def read(path):
    b = open(path, 'rb').read()
    f = len(b) // 2048 - 1
    ram = b[f * 2048:(f + 1) * 2048]
    sec = codes()
    rows, tally = [], {'pass': 0, 'fail': 0, 'skipped': 0, 'not run': 0}
    for i, p in enumerate(pages()):
        for name, a in p['tests']:
            if p['suite'] == 'PowerOnState':
                rows.append((i, p['suite'], name, 'DRAW (not scored)', '')); continue
            v = ram[a]
            if v == 0xFF: res, why = 'skipped', ''
            elif v == 0: res, why = 'not run', ''
            elif v & 1:
                res = 'pass' + (' (variant %s)' % (v >> 2 if v >> 2 < 10 else chr(55 + (v >> 2))) if v >> 2 else '')
                why = sec.get(name.lower(), {}).get(v >> 2, '') if v >> 2 else ''
            else:
                c = v >> 2
                res, why = 'FAIL %s' % (c if c < 10 else chr(55 + c)), sec.get(name.lower(), {}).get(c, '(code not in README)')
            tally[res.split(' ')[0].lower() if not res.startswith('not') else 'not run'] += 1
            rows.append((i, p['suite'], name, res, why))
    return rows, tally, f + 1

if __name__ == '__main__':
    if sys.argv[1] == 'pads':
        make_pads(sys.argv[2], [tuple(map(int, s.split(':'))) for s in sys.argv[3:]])
    elif sys.argv[1] == 'read':
        rows, tally, frames = read(sys.argv[2])
        for i, suite, name, res, why in rows:
            print('%-2d %-24s %-28s %-14s %s' % (i, suite[:24], name[:28], res, why[:160]))
        print('frames %d; scored tests %d: pass %d, fail %d, skipped %d, not run %d' % (
            frames, sum(tally.values()), tally['pass'], tally['fail'], tally['skipped'], tally['not run']))
