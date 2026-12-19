import sys, subprocess
S='/tmp/claude-1000/s/296416753525/scratchpad/p7'
F,R=61440,2048
line, dot, odd, cut, core = sys.argv[1:6]
for l in open(S+'/list.txt'):
    name, rom, n = l.split(); n=int(n)
    subprocess.run(['bazel-bin/harness/frames/nes_frames_o3', rom, str(n), S+'/sh.bin', line, dot, odd, cut], capture_output=True)
    d=open(S+'/sh.bin','rb').read(); ref=open(f'{S}/{name}.{core}.bin','rb').read()
    res=[]
    for s in (-2,-1,0,1,2):
        ks=[k for k in range(n) if 0<=k+s<n]
        res.append(f'{s:+d}:{sum(1 for k in ks if d[k*(F+R)+F:(k+1)*(F+R)]==ref[(k+s)*R:(k+s+1)*R])}/{len(ks)}')
    print(f'{name:16s}', ' '.join(res))
