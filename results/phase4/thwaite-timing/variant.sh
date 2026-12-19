#!/usr/bin/env bash
# variant.sh A L : in worker tree w0, access A dots into the last cycle, NMI output lag to dot L
set -e
W=~/.cache/rattletoads-mut/w0; R=/home/sadovsky/code/rattletoads
cp $R/spec/specs/Timing.antt $W/spec/specs/Timing.antt; cp $R/core/src/timing.rt $W/core/src/timing.rt
A=$1; L=$2
python3 - "$W" "$A" "$L" <<'PY'
import sys
W,A,L=sys.argv[1],sys.argv[2],sys.argv[3]
p=W+'/spec/specs/Timing.antt'; s=open(p).read()
def rep(a,b):
    global s
    assert a in s, a; s=s.replace(a,b)
rep('&& not (eqb ppu.scanline 241 && ltb ppu.dot 3)', f'&& not (eqb ppu.scanline 241 && ltb ppu.dot {L})')
rep('with_nmi pending (with_dma (machine m.cpu (advance (3 * (m.cpu.cycles - start)) m.memory)))',
    f'with_nmi pending (with_dma (machine m.cpu (advance (3 * (m.cpu.cycles - start) - {A}) m.memory)))')
rep('  (step m.cpu (advance (3 * access_cycles m.cpu m.memory) m.memory))',
    f'  (step m.cpu (advance {A} (advance (3 * access_cycles m.cpu m.memory) m.memory)))')
open(p,'w').write(s)
p=W+'/core/src/timing.rt'; s=open(p).read()
rep('&& !(ppu.scanline == 241 && ppu.dot < 3)', f'&& !(ppu.scanline == 241 && ppu.dot < {L})')
rep('''    let pending = pending_of(memory);
    if !step(cpu, memory) {''', f'''    let pending = pending_of(memory);
    advance(memory, {A});
    if !step(cpu, memory) {{''')
rep('''    advance(memory, 3 * rest);
    with_dma(cpu, memory);''', f'''    advance(memory, 3 * rest - {A});
    with_dma(cpu, memory);''')
open(p,'w').write(s)
PY
cd $W && timeout 590 bazel build --jobs=6 //harness/frames:nes_frames_o3 //harness/blargg:blargg_run 2>&1 | grep -E "^ERROR|error\[|goal|Build" | head -8
