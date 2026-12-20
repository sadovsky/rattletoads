import sys
m=[l.split() for l in open(sys.argv[1])]; lo=int(sys.argv[3]); hi=int(sys.argv[4])
o=[l.split() for l in open(sys.argv[2]) if lo <= int(l.split()[6]) <= hi]
# mesen: frame pc a x y cyc sl dot ; ours: frame pc a x y i cyc sl dot bytes s ; mesen cyc = ours cyc + 1 at opcode fetch
i=j=0
prev=None
while i < len(m) and j < len(o):
    mp, oc = m[i][1], o[j][1]
    d = int(m[i][5]) - int(o[j][6])
    if mp != oc or d != 0:
        print('first mismatch: mesen', ' '.join(m[i]), '| ours', ' '.join(o[j]))
        for k in range(max(0,i-8), i+4): print('   mesen', ' '.join(m[k]) if k < len(m) else '')
        for k in range(max(0,j-8), j+4): print('   ours ', ' '.join(o[k]) if k < len(o) else '')
        break
    i+=1; j+=1
else: print('no mismatch', i, j)
