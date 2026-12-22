#!/usr/bin/env python3
"""Reads a blargg test ROM's $6000 result from our core, by the same rule as libtest.py: the signature
DE B0 61 at $6001-$6003, status $80 (running) seen first, then a final status below $80 seen twice 30
frames apart; status $81 asks for the console Reset (pressed at the start of the next frame, rerun from
power-on with the Reset list, as the replay step takes Resets only at frame boundaries, RS1).
Uses `nes_frames ROM N OUT PADS prg [resets ...]` (no input). Unproved tooling.
    python3 -I ourtest.py NES_FRAMES ROM [MAXFRAMES]"""
import subprocess, sys, os, tempfile
exe, rom = sys.argv[1], sys.argv[2]
top = int(sys.argv[3]) if len(sys.argv) > 3 else 6000
print('core: ours', os.path.realpath(exe))
work = tempfile.mkdtemp(dir=os.path.expanduser('~/big/rattletoads/disagree'))
pads = os.path.join(work, 'none.pads'); open(pads, 'wb').close()
out = os.path.join(work, 'prg.bin')
resets = []
def run(n):
    cmd = [exe, rom, str(n), out, pads, 'prg'] + (['resets', ','.join(map(str, resets))] if resets else [])
    global stopped
    p = subprocess.run(cmd, stdout=subprocess.PIPE, text=True, check=True)
    stopped = 'stopped' in p.stdout
    b = open(out, 'rb').read()
    return [b[k * 256:(k + 1) * 256] for k in range(len(b) // 256)]
verdict = None
stopped = False
for n in (600, 3000, top):
    if n > top: continue
    while True:
        blocks = run(n)
        seen80 = False; done = 0; again = False; last_reset = resets[-1] if resets else -1000
        for k, b in enumerate(blocks):
            if b[1:4] != bytes([0xDE, 0xB0, 0x61]): continue
            if b[0] == 0x80: seen80 = True
            if b[0] == 0x81 and k % 30 == 29 and k - last_reset >= 60 and k > (resets[-1] if resets else -1) and len(resets) < 5:
                resets.append(k + 1); again = True; break
            if seen80 and b[0] < 0x80 and k % 30 == 29:
                done += 1
                if done == 2: verdict = (k + 1, b); break
        if not again: break
    if verdict or stopped: break
os.remove(out); os.remove(pads); os.rmdir(work)
if not verdict:
    print('no result' + (' (the core stopped: no frame boundary or an undefined opcode)' if stopped else '')); sys.exit(3)
k, b = verdict
txt = b[4:].split(b'\0')[0].decode('latin1').strip().split('\n')
r = ' (after %d Reset%s)' % (len(resets), 's' if len(resets) > 1 else '') if resets else ''
print('status %02X frames %d%s | %s' % (b[0], k, r, txt[-1] if txt else ''))
