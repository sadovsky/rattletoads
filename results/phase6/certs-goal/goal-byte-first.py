# For each certificate: replay the stated inputs and report every earlier frame count at which the goal byte already holds.
import sys,subprocess,site,os,re
sys.path.append(site.getusersitepackages())
import numpy as np
R='/home/sadovsky/code/rattletoads/'; B='/home/sadovsky/big/rattletoads/ends/'
for g in sys.argv[1:]:
    d=R+'games/'+g+'/'; f=dict(l.split(None,1) for l in open(d+g+'.cert') if not l.startswith('#')); f={k:v.strip() for k,v in f.items()}
    n=int(f['frames']); o=B+g+'-u.ram'
    cmd=['/tmp/claude-1000/s/766537731381/scratchpad/nes_frames-ih1',d+f['rom'],str(n),o,d+f['pads']]+(['ram2',d+f['pads2']] if 'pads2' in f else ['ram'])
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
    a=np.fromfile(o,np.uint8).reshape(-1,2048); v=a[:,int(f['address'],16)]; w=int(f['value'],16)
    h=np.nonzero(v==w)[0]+1
    print(f"{g}: records {len(a)}, ${f['address']}=${f['value']} holds at frame counts {h.tolist()[:8]}; before the certificate's {n}: {int((h<n).sum())}; value one frame earlier ${v[-2]:02X}",flush=True); os.remove(o)
