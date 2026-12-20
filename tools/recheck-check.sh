#!/bin/bash
# Rechecks harness/check (`nes_check`, the replay verifier as a proved program) with AnTT alone and has
# the bootstrap backend compile it (upstream's bootstrap/recheck/recheck.sh), after `bazel build` here.
# The claim (harness/check/claim/) is copied into the upstream tree's claims folder, since recheck.sh
# reads it from there; the caches are this workspace's. Output: third_party/rattle/rattle/build/nes_check-rechecked.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
here=$PWD
bazel build --jobs="${JOBS:-4}" //harness/check:nes_check
up=third_party/rattle/rattle
cp harness/check/claim/nes_check.{antt,crates,same} "$up/bootstrap/recheck/claims/"
bin=$(realpath bazel-bin)
lib=$bin/external/rattle+/library
caches=("$bin/external/rattle+/bazel/checked_linux_logic")
for c in core os access global alloc heap std; do caches+=("$lib/$c/$c.contracts.cache" "$lib/$c/$c.theorem.cache"); done
caches+=("$bin/spec/hardware.contracts.cache" "$bin/spec/hardware.theorem.cache" "$bin/spec/hardware.typing.cache")
caches+=("$bin/core/nes.contracts.cache" "$bin/core/nes.theorem.cache" "$bin/core/nes.typing.cache")
caches+=("$bin/harness/check/nes_check.theorem.cache" "$bin/harness/check/nes_check.verdict.cache")
cd "$up"
rm -rf build/recheck-nes_check-work
mkdir -p build/recheck-nes_check-work
JOBS=${JOBS:-4} WORK=$PWD/build/recheck-nes_check-work bootstrap/recheck/recheck.sh nes_check build/nes_check-rechecked "${caches[@]}"
