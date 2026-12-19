#!/usr/bin/env bash
# Compares the proved emulator with reference libretro cores (Mesen, cross-checked with Nestopia) on
# every blargg ROM that the proved parser accepts: pictures of the last 10 frames as NES colour indices,
# and RAM at every frame (tools/refcompare.py). The cores are the user's own, loaded read-only from
# CORES (default ~/code/rob-data/tools/libretro/nes); nothing is written there. Unproved tooling.
# Frames per ROM: enough for its test to finish (from results/phase3/blargg-dummy.txt), at most 3000;
# the screen-reporting ROMs get 1500 (25 s of NES time). RAM is compared with $200 left out when that
# is the only byte that differs in the last frame (blargg's shell keeps a power-on timing count there;
# see results/phase3/refcompare.md).
set -euo pipefail
cd "$(dirname "$0")/.."
cores=${CORES:-$HOME/code/rob-data/tools/libretro/nes}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
bazel build --jobs="${JOBS:-4}" //harness/frames:nes_frames >/dev/null 2>&1
frames_for() {
  local r=$1 n
  n=$(grep -F "$r " results/phase3/blargg-dummy.txt | sed -n 's/.* after \([0-9]*\) instructions.*/\1/p')
  if [ -n "$n" ]; then echo $(( n * 4 / 29781 + 120 > 3000 ? 3000 : n * 4 / 29781 + 120 )); else echo 1500; fi
}
for r in $(awk '{print $2}' tools/blargg.sha256 tools/blargg-screen.sha256 | grep '\.nes$' | sort -u); do
  rom=fixtures/blargg/$r
  n=$(frames_for "$r")
  if ! bazel-bin/harness/frames/nes_frames "$rom" "$n" "$tmp/ours.bin" > "$tmp/ours.txt" 2>&1; then
    echo "== $r: not run ($(cat "$tmp/ours.txt"))"; continue
  fi
  echo "== $r ($n frames; ours: $(cat "$tmp/ours.txt"))"
  for c in mesen nestopia; do
    out=$(python3 -I tools/refcompare.py "$cores/${c}_libretro.so" "$rom" "$n" "$tmp/ours.bin" 2>&1 | tail -2) || true
    if grep -q 'every offset: \$200=[0-9A-F/]*$' <<< "$out"; then
      out=$(python3 -I tools/refcompare.py "$cores/${c}_libretro.so" "$rom" "$n" "$tmp/ours.bin" --ignore 200 2>&1 | tail -2) || true
    fi
    echo "$c: $out" | sed '2s/^/    /'
  done
done
