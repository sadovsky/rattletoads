#!/usr/bin/env bash
# Phase 5 benchmark: the same workloads on whatever the tree builds now. Unproved tooling.
#   tools/bench.sh [RUNS]   (default 3; prints the best wall time and the largest peak RSS of the runs)
#   SUFFIX=_o3 tools/bench.sh   uses the o3 = True builds of the replay and frames programs
# Workloads:
#   W1 replay   tools/verify-cert.sh's verifier on homebrew/maze/maze.cert (1,216 frames, input, rendering)
#   W2 frames   nes_frames on maze.nes, 3,000 frames, no input (rendering on); output hashed so that an
#               optimized build can be checked for identical frames and RAM
#   W3 cpu      Klaus Dormann's functional test on flat memory (CPU only, about 30 million instructions)
#   W4 check    proof checking: `bazel build //core:nes` after a comment-only change to core/src/replay.rt
set -euo pipefail
cd "$(dirname "$0")/.."
runs=${1:-3}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"; sed -i "/^\/\/ bench touch/d" core/src/replay.rt' EXIT
python3 homebrew/maze/build.py >/dev/null
sfx=${SUFFIX:-}
bazel build --jobs="${JOBS:-4}" //harness/replay:nes_replay$sfx //harness/frames:nes_frames$sfx //harness/binary:run_binary >/dev/null 2>&1
measure() {  # name, command...
  local name=$1; shift
  local best="" peak=0 out=""
  for _ in $(seq "$runs"); do
    /usr/bin/time -f "%e %M" -o "$tmp/t" "$@" > "$tmp/out" 2>&1 || true
    read -r t mem < "$tmp/t"
    if [ -z "$best" ] || awk "BEGIN{exit !($t < $best)}"; then best=$t; fi
    [ "$mem" -gt "$peak" ] && peak=$mem
    out=$(head -c 200 "$tmp/out" | tr '\n' ' ')
  done
  printf '%-7s %8ss %8d KiB  %s\n' "$name" "$best" "$peak" "$out"
}
m=homebrew/maze
measure W1 bazel-bin/harness/replay/nes_replay$sfx $m/maze.nes $m/maze.pads 1216 4 1
measure W2 bazel-bin/harness/frames/nes_frames$sfx $m/maze.nes 3000 "$tmp/frames.bin"
echo "W2 output sha256 $(sha256sum "$tmp/frames.bin" | cut -c1-16)"
if [ -s fixtures/dormann/6502_functional_test.bin ]; then
  measure W3 bazel-bin/harness/binary/run_binary fixtures/dormann/6502_functional_test.bin 0400 336D 200000000 0200
fi
for i in $(seq "$runs"); do
  echo "// bench touch $i $RANDOM" >> core/src/replay.rt
  /usr/bin/time -f "%e %M" -o "$tmp/t" bazel build --jobs="${JOBS:-4}" //core:nes >/dev/null 2>&1
  sed -i "/^\/\/ bench touch/d" core/src/replay.rt
  cat "$tmp/t"
done | sort -n | head -1 | awk '{printf "W4      %8ss  (bazel client; the checker runs in the server)\n", $1}'
bazel build --jobs="${JOBS:-4}" //core:nes >/dev/null 2>&1
