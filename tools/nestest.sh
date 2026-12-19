#!/usr/bin/env bash
# Runs the nestest differential check: builds the harness, runs nestest.nes from $C000 with the proved
# nes::step, on flat 64 KiB memory and on the NES bus (ROM loaded by the proved iNES parser), and
# compares each trace with nestest.log and spec/opcodes.csv (tools/nestest.py).
# Fixtures (not committed) go in fixtures/nestest/; docs/toolchain.md gives their source and sha256.
set -euo pipefail
cd "$(dirname "$0")/.."
dir=fixtures/nestest
mkdir -p "$dir"
for f in nestest.nes nestest.log; do
  [ -s "$dir/$f" ] || curl -sSfL --max-time 60 -o "$dir/$f" "https://www.qmtpro.com/~nes/misc/$f"
done
sha256sum -c --quiet <<SUMS
f67d55fd6b3cf0bad1cc85f1df0d739c65b53e79cecb7fea8f77ec0eadab0004  $dir/nestest.nes
627c8e180b1a924dfa705c5dc6958fad7ab75a62de556173caf880ccc1337540  $dir/nestest.log
SUMS
bazel build --jobs="${JOBS:-4}" //harness/nestest:nestest_trace
trace=$(mktemp)
trap 'rm -f "$trace"' EXIT
status=0
for memory in flat nes; do
  echo "== $memory memory"
  bazel-bin/harness/nestest/nestest_trace "$dir/nestest.nes" 10000 "$memory" > "$trace"
  python3 -I tools/nestest.py "$trace" "$dir/nestest.log" || status=1
done
exit $status
