import sys, numpy as np
a = np.fromfile(sys.argv[1], np.uint8); a = a[:len(a)//2048*2048].reshape(-1, 2048).copy()
m = np.fromfile(sys.argv[2], np.uint8).reshape(-1, 2050)[:, :2048].copy()
n = min(len(a), len(m)); a = a[:n]; m = m[:n]; a[:, 0x100:0x200] = 0; m[:, 0x100:0x200] = 0
ign = [int(x, 16) for x in sys.argv[3:]]
for i in ign: a[:, i] = 0; m[:, i] = 0
d = (a != m).any(1)
run = 30
for t in range(n - run):
    if d[t:t + run].all():
        x = np.where(a[t] != m[t])[0]
        print('persistent from', t, ' '.join('%04X:%02X/%02X' % (i, a[t][i], m[t][i]) for i in x[:8])); break
else: print('no persistent split in', n)
print('frames differing:', int(d.sum()), 'of', n)
