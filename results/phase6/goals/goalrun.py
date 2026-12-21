import sys, os, re, subprocess, site
sys.path.append(site.getusersitepackages())
import numpy as np
R='/home/sadovsky/code/rattletoads'; BIG='/home/sadovsky/big/rattletoads/goals'
QN='/home/sadovsky/code/rob-data/tools/libretro/nes/quicknes_libretro.so'
NF=R+'/bazel-bin/harness/frames/nes_frames'
EXTRA=10000
# Movie frames (0-based) that press the console Reset, from tools/bk2pads.py.
RESETS={'jungle-book':[290],'zombie-nation':list(range(4,101,4))}
C={'ghoul-school':lambda r:r[0x45E]==0xD0,'trolls-in-crazyland':lambda r:r[0x76]==0xFF,
'addams-family':lambda r:r[0x45B]==9,'back-to-the-future':lambda r:r[0xD2]==0x11 and r[0xA9]==1,
'barbie':lambda r:r[0x2E]==6,'bartman-radioactive-man':lambda r:r[0x30]==3,
'castle-of-deceit':lambda r:r[0x501]==0x89,'championship-pool':lambda r:r[0xEF]==0x0A,
'commando':lambda r:r[0x701]==0x43,'crystal-mines':lambda r:r[0x2A]==0xFF,
'destination-earthstar':lambda r:r[0x692]==0x80,'dudes-with-attitude':lambda r:r[0x24]==0x0E,
'flintstones-2':lambda r:r[0x39B]==6,'fun-house':lambda r:r[0x3D5]==0x49,
'gi-joe-2':lambda r:r[0x73]==1,'godzilla':lambda r:r[0x158]==1,'hollywood-squares':lambda r:r[0x57]==0xB8,
'immortal':lambda r:r[0x7C6]!=0 and r[0x7C7]==7,'jekyll-hyde':lambda r:r[0x495]!=0,
'jungle-book':lambda r:r[0x35D]==0x0A,'kid-niki':lambda r:r[0xC5]==0x40 and r[0xD3]==6,
'king-neptunes-adventure':lambda r:r[0x501]==0x81,'last-ninja':lambda r:r[0x101]==0x0E,
'linus-spacehead':lambda r:r[0xA3]==0x80,'little-ninja-brothers':lambda r:r[0x1C] in (2,3),
'menace-beach':lambda r:r[0x01]==0x15,'metal-fighter':lambda r:r[0x58C]!=0,
'moon-ranger':lambda r:r[0x501]==0x81,'muppet-adventure':lambda r:r[0x19]==6,
'palamedes':lambda r:r[0x57]==4,'pesterminator':lambda r:r[0x501]==0x0A,
'peter-pan-the-pirates':lambda r:r[0x62A]==0x64,'predator':lambda r:r[0x4B]==0xA4 and r[0x4C]==0xFE,
'raid-2020':lambda r:r[0x501]==0x87,'robo-warrior':lambda r:r[0x4A]==0x1B,
'robodemons':lambda r:r[0x501]==0x88,'rocketeer':lambda r:r[0x618]==0x25,
'rocky-bullwinkle':lambda r:r[0x783]==0xFF,'roger-rabbit-anypercent':lambda r:r[0xD0]==1,
'roger-rabbit-password':lambda r:r[0xD0]==1,'secret-scout':lambda r:r[0x01]==0x58,
'shockwave':lambda r:r[0xB6]==0x33,'star-trek-tng-anypercent':lambda r:r[0x7B4]==5 and r[0x7BA]==1,
'star-trek-tng-borg':lambda r:r[0x7C5]==7,'star-trek-tng-vash':lambda r:r[0x7B4]==5 and r[0x7BA]==1,
'superman-anypercent':lambda r:(r[0xEF]&0x10)!=0 and r[0x5B4]==4 and (r[0xEF]&0x80)==0,
'superman':lambda r:(r[0xEF]&0x10)!=0 and r[0x5B4]==4 and (r[0xEF]&0x80)==0,
'trolls-on-treasure-island':lambda r:r[0x28]==0x0E,'ultimate-league-soccer':lambda r:r[0x29]==0x11,
'vice-project-doom':lambda r:r[0x92]==0x10 and r[0x90]==0x0B,'wacky-races':lambda r:r[0x40B]==8,
'whomp-em':lambda r:r[0x44D]==0 and r[0x409]==2,'wurm':lambda r:r[0x35]==0x0E,
'zombie-nation':lambda r:r[0xCB]==2 and r[0xCC]==5,
}
def first(path, rec, skip, cond):
    if not os.path.exists(path): return None
    a=np.memmap(path,dtype=np.uint8,mode='r')
    n=len(a)//rec
    a=a[:n*rec].reshape(n,rec)
    for f in range(skip,n):
        if cond(a[f]): return f-skip
    return None
slug=sys.argv[1]; cond=C[slug]
fx=R+'/fixtures/tas/'+slug
run=open(R+'/results/phase6/survey/'+slug+'/run.txt').read()
m=re.search(r'movie: frames (\d+) core (\S+) p2_frames (\d+) reset (\d+)',run)
frames,core,p2,resets=int(m.group(1)),m.group(2),int(m.group(3)),int(m.group(4))
N=frames+EXTRA
out={}
def ours(tag,pads,pads2):
    # Both retimed traces insert one frame at frame 0, so their Resets land one frame later (RS1).
    rs=[str(f+(tag=='retimed')) for f in RESETS.get(slug,[])]
    p=f'{BIG}/{slug}-{tag}.ram'
    cmd=[NF,fx+'/game.nes',str(N),p,pads]+(['ram2',pads2] if pads2 else ['ram'])+(['resets',','.join(rs)] if rs else [])
    subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    out[tag]=first(p,2048,1,cond); os.remove(p) if os.path.exists(p) else None
p2a=os.path.exists(fx+'/p2.pads') and p2>0
ours('retimed',fx+'/retimed.pads',fx+'/retimed.pads2' if p2a and os.path.exists(fx+'/retimed.pads2') else None)
ours('orig',fx+'/p1.pads',fx+'/p2.pads' if p2a else None)
if core.lower().startswith('quick'):
    p=f'{BIG}/{slug}-qn.bin'
    cmd=['python3','-I',R+'/tools/coreram.py',QN,fx+'/game.nes',fx+'/p1.pads',str(N),p]+(['--pads2',fx+'/p2.pads'] if p2a else [])+(['--resets',','.join(map(str,RESETS[slug]))] if slug in RESETS else [])
    subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,cwd=R)
    out['qn']=first(p,2050,0,cond); os.remove(p) if os.path.exists(p) else None
else: out['qn']='n/a'
mb='/home/sadovsky/big/rattletoads/survey/'+slug+'-mesen.bin'
out['mesen']=first(mb,2050,0,cond) if os.path.exists(mb) else 'none'
print('\t'.join(map(str,[slug,core,frames,p2,resets,out['qn'],out['mesen'],out['retimed'],out['orig']])),flush=True)
