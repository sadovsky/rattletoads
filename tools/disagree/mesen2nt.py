#!/usr/bin/env python3
"""Verdict from the nametable snapshots that mesen2test.lua writes in MODE=nt (968 bytes each: frame, 960 tiles).
Same text rule as nttest.py: the verdict is the last "passed"/"failed" line (or the ACCEPT/CODES rules), and it must
read the same in two snapshots in a row. Unproved tooling."""
import os, re, sys
b = open(sys.argv[1], 'rb').read()
ACCEPT = [x for x in os.environ.get('ACCEPT', '').split(',') if x]
CODES = os.environ.get('CODES') == '1'
def decode(rows, shift):
    return [''.join(chr(t + shift) if 32 <= t + shift < 127 else ' ' for t in r) for r in rows]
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
last = None
for i in range(0, len(b) - 967, 968):
    f = int(b[i:i + 8]); t = b[i + 8:i + 968]
    v = verdict([list(t[r * 32:(r + 1) * 32]) for r in range(30)])
    if v and v == last: print('frames %d | %s' % (f, v)); sys.exit()
    last = v
print('frames %d | not read' % (int(b[-968:-960]) if b else 0))
