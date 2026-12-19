#!/usr/bin/env bash
# evalvar.sh A L : build variant, run ppu_vbl_nmi + a few timing ROMs, then the Mesen fit
S=/tmp/claude-1000/s/296416753525/scratchpad/p7; W=~/.cache/rattletoads-mut/w0; F=/home/sadovsky/code/rattletoads/fixtures/blargg
A=$1; L=$2; out=$S/var-a$A-l$L.txt
$S/variant.sh $A $L > $out 2>&1
mkdir -p $S/bin-a$A-l$L; cp -L $W/bazel-bin/harness/frames/nes_frames_o3 $S/bin-a$A-l$L/
for r in $F/ppu_vbl_nmi/rom_singles/*.nes $F/instr_timing/rom_singles/*.nes $F/cpu_interrupts_v2/rom_singles/2-nmi_and_brk.nes; do
  echo "$(basename $r) $($W/bazel-bin/harness/blargg/blargg_run $r 50000000 | head -1 | sed -E 's/ after [0-9]+ instructions//')" >> $out
done
BIN=$S/bin-a$A-l$L/nes_frames_o3 CORES=mesen python3 -I $S/sets.py 0 0 131 240 >> $out 2>&1
python3 -I - $out <<'PY' >> $out
import sys, re, ast
sets=[]
for l in open(sys.argv[1]):
    m=re.match(r'mesen (\S+) best (\d+) / (\d+) perfect dots: (\[.*\])', l)
    if m: sets.append((m.group(1), set(ast.literal_eval(m.group(4))), m.group(2)+'/'+m.group(3)))
print('common perfect dots (all but cpu_timing_test):', sorted(set.intersection(*[s for n,s,b in sets if n!='cpu_timing_test'])))
print('cpu_timing_test best', [b for n,s,b in sets if n=='cpu_timing_test'])
PY
echo DONE >> $out
