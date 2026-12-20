import site, sys; sys.path.append(site.getusersitepackages())
import sys, numpy as np
def load(p,w): return np.fromfile(p,dtype=np.uint8).reshape(-1,w)[:,:2048]
ours=load(sys.argv[1],2048); mes=load(sys.argv[2],2050)
n=min(len(ours),len(mes)); o=ours[:n].copy(); m=mes[:n].copy()
o[:,0x100:0x200]=0; m[:,0x100:0x200]=0
diff=(o!=m).any(axis=1)
eq=np.where(~diff)[0]; last=int(eq[-1]) if len(eq) else None
split=None; run=0
for i,d in enumerate(diff):
    run=run+1 if d else 0
    if run==30: split=i-29; break
print(f"frames {n} equal {int((~diff).sum())} last_equal {last} split30 {split}")
