#!/bin/bash
# Checks that the Phase 0 contracts have teeth: each mutant breaks one body of phase0/src/lib.rt, and
# `bazel build //phase0` must refuse every one. The refusals of 2026-12-19 are in results/phase0/mutant-*.log.
#
# Usage: tools/phase0-mutants.sh [bazel options], e.g. --jobs=4 --local_resources=cpu=4
# It restores phase0/src/lib.rt on exit. Exit status 0 means every mutant was refused, 3 that an edit did not apply.

set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
source=phase0/src/lib.rt
saved=$(mktemp)
cp "$source" "$saved"
trap 'cp "$saved" "$source"; rm -f "$saved"' EXIT

mutants=(
  'add8|s/a.wrapping_add(b).wrapping_add(c)$/a.wrapping_add(b)/'
  'carry8|s/c > 255$/c > 256/'
  'ram-wrong|s/ram\[(address % 2048) as usize\]/ram[(address % 1024) as usize]/'
  'ram-oob|s/ram\[(address % 2048) as usize\]/ram[(address % 4096) as usize]/'
)

failed=0
for mutant in "${mutants[@]}"; do
  name=${mutant%%|*} edit=${mutant#*|}
  cp "$saved" "$source"
  sed -i "$edit" "$source"
  if cmp -s "$saved" "$source"; then echo "$name: DID NOT APPLY (the edit leaves $source unchanged)"; failed=3; continue; fi
  if output=$(bazel build "$@" //phase0 2>&1); then
    echo "$name: ACCEPTED, so a contract is too weak"; [ $failed = 3 ] || failed=1
  elif grep -q "has goals that its tactic doesn't prove" <<< "$output"; then
    echo "$name: refused with open goals"
  else
    echo "$name: the build failed for another reason"; echo "$output" | tail -20; [ $failed = 3 ] || failed=1
  fi
done
exit $failed
