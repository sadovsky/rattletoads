#!/usr/bin/env bash
# AccuracyCoin (100thCoin, MIT licence; upstream commit df7b38b3cdd68c6af34c898960e18c58094d6a39) on the proved core.
# The ROM, its source and README are fetched into the gitignored fixtures/accuracycoin/ and checked against
# tools/accuracycoin.sha256; nothing of it is committed. The run presses B on the tests that use opcodes the core
# leaves undefined (SKIP, page:row; `tick` refuses those opcodes and the run would stop), then Start, which runs
# every test and draws the results table. 30,000 frames, no RAM poke; the results are the ROM's own result bytes.
#   tools/accuracycoin.sh [OUT]      (default results/accuracycoin/latest.txt)
set -euo pipefail
cd "$(dirname "$0")/.."
dir=fixtures/accuracycoin
commit=df7b38b3cdd68c6af34c898960e18c58094d6a39
mkdir -p "$dir"
for f in AccuracyCoin.nes AccuracyCoin.asm README.md LICENSE; do
  [ -s "$dir/$f" ] || curl -sSfL -A 'Mozilla/5.0' --max-time 60 -o "$dir/$f" "https://raw.githubusercontent.com/100thCoin/AccuracyCoin/$commit/$f"
done
(cd "$dir" && sha256sum -c --quiet "$OLDPWD/tools/accuracycoin.sha256")
SKIP=${SKIP-"9:0 9:1 9:2 9:3 9:4 9:5 10:4 10:5"}   # SHA $93 $9F, SHS $9B, SHY $9C, SHX $9E, LAS $BB; ANE $8B, LXA $AB
work=$(mktemp -d)
python3 -I tools/accuracycoin.py pads "$work/run.pads" $SKIP
bazel build --jobs="${JOBS:-4}" //harness/frames:nes_frames_o3 >/dev/null
out=${1:-results/accuracycoin/latest.txt}
{
  echo "# AccuracyCoin on the proved core, $(git rev-parse --short HEAD), $(date -u '+%Y-%m-%d %H:%M UTC')"
  echo "# skipped by the run (undefined opcodes): $SKIP"
  bazel-bin/harness/frames/nes_frames_o3 "$dir/AccuracyCoin.nes" 30000 "$work/ram.bin" "$work/run.pads" ram
  python3 -I tools/accuracycoin.py read "$work/ram.bin"
} > "$out"
rm -r "$work"
tail -1 "$out"
