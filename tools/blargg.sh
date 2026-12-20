#!/usr/bin/env bash
# Runs blargg's CPU (and, since the frame IRQ, apu_test) ROMs that report through $6000 (no licence stated; fetched into the gitignored
# fixtures/, never committed) on the NES bus with the proved parser, power_on, run and reset.
# instr_test-v5 singles test official opcodes first, then unofficial ones; `step` refuses unofficial
# opcodes, so those ROMs stop there. Each ROM's result is classified in results/phase2/blargg.md.
# docs/toolchain.md has the source; tools/blargg.sha256 the sums.
set -euo pipefail
cd "$(dirname "$0")/.."
dir=fixtures/blargg
base=https://raw.githubusercontent.com/christopherpow/nes-test-roms/master
roms=$(awk '{print $2}' tools/blargg.sha256)
for r in $roms; do
  mkdir -p "$dir/$(dirname "$r")"
  [ -s "$dir/$r" ] || curl -sSfL --max-time 60 -o "$dir/$r" "$base/$r"
done
(cd "$dir" && sha256sum -c --quiet "$OLDPWD/tools/blargg.sha256")
bazel build --jobs="${JOBS:-4}" //harness/blargg:blargg_run
for r in $roms; do
  printf '%-52s ' "$r"
  bazel-bin/harness/blargg/blargg_run "$dir/$r" 50000000 | head -1
done
