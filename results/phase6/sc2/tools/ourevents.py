# Converts nes_frames trace output into the same event lines as trace.lua (R/W of PPU/APU regs, N).
import sys, csv
rom, tr = sys.argv[1], sys.argv[2]
d = open(rom, 'rb').read(); prg = d[16:16 + 16384 * d[4]]
nmi = prg[-6] | prg[-5] << 8; irq = prg[-2] | prg[-1] << 8
ops = {}
for f in ('/home/sadovsky/code/rattletoads/spec/opcodes.csv', '/home/sadovsky/code/rattletoads/spec/opcodes-unofficial.csv'):
    for r in csv.DictReader(open(f)):
        ops[int(r['opcode'], 16)] = (r['mnemonic'], r['mode'], int(r['cycles']))
WR = {'STA', 'STX', 'STY', 'SAX'}
RMW = {'ASL', 'LSR', 'ROL', 'ROR', 'INC', 'DEC', 'SLO', 'RLA', 'SRE', 'RRA', 'DCP', 'ISB'}
WATCH_R = {0x2002, 0x4015}; WATCH_W = {0x2000, 0x2001, 0x4014, 0x4015, 0x4016, 0x4017}
prev = None; lastframe = -1
for line in open(tr):
    w = line.split()
    k, pc, a, x, y = int(w[0]), int(w[1], 16), int(w[2], 16), int(w[3], 16), int(w[4], 16)
    cyc, sl, dot = int(w[6]), int(w[7]), int(w[8]); b = bytes.fromhex(w[9])
    if k != lastframe:
        if lastframe >= 0: print('F', lastframe, cyc, sl, dot)
        lastframe = k
    if prev is not None and pc in (nmi, irq) and prev[1] != pc and ops.get(prev[9][0], ('',))[0] not in ('JMP', 'JSR', 'RTS', 'RTI'):
        print('N' if pc == nmi else 'I', k, cyc - 6, sl, dot, '0000 00 %04X' % pc)
    op = ops.get(b[0])
    if op:
        mn, mode, base = op
        addr = None
        if mode == 'abs': addr = b[1] | b[2] << 8
        elif mode == 'abx': addr = ((b[1] | b[2] << 8) + x) & 0xFFFF
        elif mode == 'aby': addr = ((b[1] | b[2] << 8) + y) & 0xFFFF
        if addr is not None and mn not in ('JMP', 'JSR'):
            acc = base - 1
            cross = mode in ('abx', 'aby') and (b[1] + (x if mode == 'abx' else y)) >= 256
            if cross and mn not in WR and mn not in RMW: acc += 1
            p = sl * 341 + dot + 3 * acc - 1; s2, d2 = divmod(p, 341)
            if mn in WR or mn in RMW:
                if addr in WATCH_W:
                    v = {'STA': a, 'STX': x, 'STY': y, 'SAX': a & x}.get(mn, 0)
                    print('W', k, cyc + acc + 1, s2 % 262, d2, '%04X %02X %04X' % (addr, v, pc + 3))
            elif addr in WATCH_R:
                print('R', k, cyc + acc + 1, s2 % 262, d2, '%04X ?? %04X' % (addr, pc + 3))
    prev = (k, pc, a, x, y, None, cyc, sl, dot, b)
