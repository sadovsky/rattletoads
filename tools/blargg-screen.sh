#!/usr/bin/env bash
# Runs blargg's 2005 PPU and APU test ROMs that report only on screen (and by beeps): blargg_apu_2005.07.30, dmc_dma_during_read4, vbl_nmi_timing,
# sprite_hit_tests_2005.10.05, sprite_overflow_tests, branch_timing_tests, cpu_timing_test6. All are NROM
# with 8 KiB CHR RAM (CHR units 0).
# No licence stated; fetched into the gitignored fixtures/, never committed; sums in
# tools/blargg-screen.sha256. Each ROM runs for LIMIT instructions (default 30 million, about 50 s of
# NES time; each readme's tests take a few seconds) on the proved system step, then the proved PPU's
# frame is written to results/phase3/frames/screen/ as PPM and PNG for reading the result text.
set -euo pipefail
cd "$(dirname "$0")/.."
dir=fixtures/blargg
base=https://raw.githubusercontent.com/christopherpow/nes-test-roms/master
out=results/phase3/frames/screen
roms=$(awk '{print $2}' tools/blargg-screen.sha256)
for r in $roms; do
  mkdir -p "$dir/$(dirname "$r")"
  [ -s "$dir/$r" ] || curl -sSfL --max-time 60 -o "$dir/$r" "$base/$r"
done
(cd "$dir" && sha256sum -c --quiet "$OLDPWD/tools/blargg-screen.sha256")
bazel build --jobs="${JOBS:-4}" //harness/blargg:blargg_run
mkdir -p "$out"
for r in $roms; do
  case $r in *.nes) ;; *) continue ;; esac
  name=$(echo "${r%.nes}" | tr '/' '_')
  printf '%-52s ' "$r"
  bazel-bin/harness/blargg/blargg_run "$dir/$r" "${LIMIT:-30000000}" "$out/$name.ppm" | head -1
done
python3 -I tools/ppm2png.py "$out"/*.ppm
rm -f "$out"/*.ppm
