# For every commit that touches core/: which mutants' edits leave their file unchanged.
import subprocess,re,sys,os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
g=lambda *a:subprocess.run(['git','-C',R,*a],capture_output=True,text=True).stdout
cs=g('log','--reverse','--format=%h %ad','--date=format:%m-%d_%H:%M','--','core').split('\n')[:-1]
cache={}; prev={}
for l in cs:
    c,d=l.split()
    blobs={x.split('\t')[1]:x.split()[2] for x in g('ls-tree','-r',c,'core').split('\n') if x}
    st=set(); n=0
    for f,h in blobs.items():
        if not re.match(r'core/mutants[^/]*\.txt$',f): continue
        t=g('cat-file','blob',h); m=re.search(r'^file: (.*)$',t,re.M)
        if not m: continue
        src=m[1]; sh=blobs.get(src)
        for line in t.split('\n'):
            if not line or line.startswith(('#','file:','target:')): continue
            nm,ed=line.split('|',1); n+=1
            k=(sh,ed)
            if k not in cache:
                s=g('cat-file','blob',sh) if sh else ''
                cache[k]=subprocess.run(['sed',ed],input=s,capture_output=True,text=True).stdout!=s
            if not cache[k]: st.add(os.path.basename(f)[8:-4]+':'+nm)
    if st!=prev.get('st'): print(c,d,n,'mutants; stale:',sorted(st))
    prev['st']=st
print('last',c,n)
