#!/usr/bin/env bash
# Klaus Dormann's 6502 functional test (GPL-3.0; not committed) on the proved nes::tick.
# The prebuilt image is assembled with decimal mode enabled. The 2A03 has no decimal mode, so the run
# stops at $336D, the `sed` that starts the decimal ADC/SBC tests, after test $29's sequence check:
# reaching it with test_case ($0200) = $2A means every binary test passed. A failure traps (`bne *`).
# Running on to the success trap at $3469 must instead trap at $3477, the first decimal ADC check.
set -euo pipefail
cd "$(dirname "$0")/.."
dir=fixtures/dormann
base=https://raw.githubusercontent.com/Klaus2m5/6502_65C02_functional_tests/master
mkdir -p "$dir"
[ -s "$dir/6502_functional_test.bin" ] || curl -sSfL --max-time 60 -o "$dir/6502_functional_test.bin" "$base/bin_files/6502_functional_test.bin"
sha256sum -c --quiet <<SUMS
fa12bfc761e6f9057e4cc01a665a7b800ff01ae91f598af1e39a1201d01953fd  $dir/6502_functional_test.bin
SUMS
bazel build --jobs="${JOBS:-4}" //harness/binary:run_binary
run=bazel-bin/harness/binary/run_binary
binary=$($run "$dir/6502_functional_test.bin" 0400 336D 200000000 0200)
decimal=$($run "$dir/6502_functional_test.bin" 0400 3469 200000000 0200)
echo "binary tests:  $binary"
echo "decimal tests: $decimal"
ok=0
[[ $binary == "reached pc=336D "*" watch=2A" ]] && echo "PASS: all binary tests (test_case \$2A at the decimal tests)" || { echo "FAIL: binary tests"; ok=1; }
[[ $decimal == "trap pc=3477 "* ]] && echo "PASS: decimal ADC traps at \$3477, as expected without BCD" || { echo "FAIL: unexpected decimal-test result"; ok=1; }
exit $ok
