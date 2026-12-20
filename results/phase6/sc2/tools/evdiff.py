import sys
def load(p):
    ev = []
    for l in open(p):
        w = l.split()
        if w[0] == 'F': continue
        ev.append((w[0], int(w[1]), int(w[2]), int(w[3]) % 262, int(w[4]), w[5], w[6], w[7] if len(w) > 7 else ''))
    return ev
m, o = load(sys.argv[1]), load(sys.argv[2])
off = None
for i, (x, y) in enumerate(zip(m, o)):
    same = x[0] == y[0] and x[5] == y[5] and x[7] == y[7]
    if same and (x[2], x[3], x[4]) == (y[2], y[3], y[4]) and (x[6] == y[6] or '??' in (x[6], y[6])):
        continue
    print('first difference at event', i)
    for j in range(max(0, i - 6), min(len(m), len(o), i + 6)):
        print(('>> ' if j == i else '   '), 'mesen', ' '.join(map(str, m[j])), ' | ours', ' '.join(map(str, o[j])))
    break
else:
    print('no difference in', min(len(m), len(o)), 'events')
