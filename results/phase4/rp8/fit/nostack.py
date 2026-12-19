import sys, subprocess
S='/tmp/claude-1000/s/296416753525/scratchpad/p7'
F,R=61440,2048
line, dot, odd, cut = sys.argv[1:5]
for l in open(S+'/list.txt'):
    name, rom, n = l.split(); n=int(n)
    subprocess.run(['bazel-bin/harness/frames/nes_frames_o3', rom, str(n), S+'/ns.bin', line, dot, odd, cut], capture_output=True)
    d=open(S+'/ns.bin','rb').read()
    out=[name]
    for core in ('mesen','nestopia'):
        ref=open(f'{S}/{name}.{core}.bin','rb').read()
        full=sum(1 for k in range(n) if d[k*(F+R)+F:(k+1)*(F+R)]==ref[k*R:(k+1)*R])
        ns=sum(1 for k in range(n) if d[k*(F+R)+F:k*(F+R)+F+256]+d[k*(F+R)+F+512:(k+1)*(F+R)]==ref[k*R:k*R+256]+ref[k*R+512:(k+1)*R])
        out.append(f'{core} {full}/{n} exact, {ns}/{n} outside $100-$1FF')
    print(' | '.join(out))
