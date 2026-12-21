import os,subprocess,sys,re
S='SCRATCH/'  # holds gate/, copies of the two files)
sp,rt=A+'spec/specs/Bodies.antt',A+'core/src/bodies.rt'
s0,r0=open(S+'gate/Bodies.antt').read(),open(S+'gate/bodies.rt').read()
def one(s,a,b):
    assert s.count(a)==1,(s.count(a),a); return s.replace(a,b)
M=[
('none',[],[]),
('jsr-no-stack-read',[('wr (wr (rd (rd b (next cpu 1)) (below cpu 0)) (below cpu 0) (next cpu 2 / 256))','wr (wr (rd b (next cpu 1)) (below cpu 0) (next cpu 2 / 256))')],[('    cycle_read(memory, b, below(cpu, 0));\n    cycle_write(memory, b, below(cpu, 0), (back / 256) as u8);','    cycle_write(memory, b, below(cpu, 0), (back / 256) as u8);')]),
('rts-no-increment',[('pc = (back + 1) % 65536','pc = back')],[('cpu.pc = back.wrapping_add(1);','cpu.pc = back;')]),
('eor-as-ora',[('operate r_eor cpu v = with_a cpu (bit_xor cpu.a v)','operate r_eor cpu v = with_a cpu (bit_or cpu.a v)')],[('let r = cpu.a ^ v; with_a','let r = cpu.a | v; with_a')]),
('brk-wrong-vector',[('(pending_of b.memory) 65530 65534','(pending_of b.memory) 65530 65532')],[('        0xFFFE\n','        0xFFFC\n')]),
]
try:
    for n,a,b in M:
        s,r=s0,r0
        for x,y in a: s=one(s,x,y)
        for x,y in b: r=one(r,x,y)
        open(sp,'w').write(s); open(rt,'w').write(r)
        p=subprocess.run([os.path.expanduser('~/.local/bin/bazel'),'build','--jobs=1','//core:nes'],cwd=A,capture_output=True,text=True)
        t=p.stdout+p.stderr
        print(n,'exit',p.returncode,sorted(set(re.findall(r'--> ([\w/.]+:\d+)',t)))[:6],flush=True)
finally:
    open(sp,'w').write(s0); open(rt,'w').write(r0)
