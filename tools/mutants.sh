#!/bin/bash
# Run it in a copy of the tree (e.g. ~/.cache/rattletoads-mut), never in a tree you commit from: it edits
# sources in place, and an interrupted run leaves a mutant behind.
# Checks that contracts have teeth: each line of a mutants file breaks one place in a source file, and
# `bazel build TARGET` must refuse every mutant with open goals.
#
# Usage: tools/mutants.sh [--check] MUTANTS-FILE [bazel options]
# The mutants file starts with `file: PATH` and `target: LABEL`, then has lines `NAME|SED-EXPRESSION`
# (blank lines and lines starting with # are skipped). The source is restored on exit. The build output
# of each is saved as NAME.log in the folder MUTANT_LOGS, when that is set.
# --check only tries the edits, without building.
#
# An edit that sed rejects, that leaves the file unchanged, or of which any one command does nothing
# (tools/mutant-commands.py) is not the mutant that was written: it is reported as
# DID NOT APPLY and never counted as refused. The last line counts every outcome.
# Exit status: 0 every mutant refused (with --check: every edit applies); 3 at least one edit did not
# apply; 1 otherwise (a mutant was accepted, or a build failed for another reason).

set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
check=; if [ "$1" = --check ]; then check=1; shift; fi
list=$1
shift
source=$(sed -n 's/^file: //p' "$list")
target=$(sed -n 's/^target: //p' "$list")
saved=$(mktemp)
cp "$source" "$saved"
trap 'cp "$saved" "$source"; rm -f "$saved"' EXIT

refused=0 accepted=0 stale=0 other=0 applied=0
while IFS= read -r line; do
  case $line in ''|'#'*|file:*|target:*) continue ;; esac
  name=${line%%|*} edit=${line#*|}
  cp "$saved" "$source"
  if ! sed -i "$edit" "$source"; then
    echo "$name: DID NOT APPLY (sed rejects the edit)"; stale=$((stale + 1)); continue
  fi
  if cmp -s "$saved" "$source"; then
    echo "$name: DID NOT APPLY (the edit leaves $source unchanged)"; stale=$((stale + 1)); continue
  fi
  if ! idle=$(python3 -I tools/mutant-commands.py "$saved" "$edit"); then
    echo "$name: DID NOT APPLY ($idle)"; stale=$((stale + 1)); continue
  fi
  applied=$((applied + 1))
  [ "$check" ] && continue
  if output=$(bazel build "$@" "$target" 2>&1); then
    echo "$name: ACCEPTED, so a contract is too weak"; accepted=$((accepted + 1))
  elif grep -q "has goals that its tactic doesn't prove" <<< "$output"; then
    echo "$name: refused with open goals"; refused=$((refused + 1))
  elif grep -q "Checking the theorem of .* failed" <<< "$output"; then
    echo "$name: refused by a handwritten proof"; refused=$((refused + 1))
  else
    echo "$name: the build failed for another reason"; echo "$output" | tail -20; other=$((other + 1))
  fi
  if [ "${MUTANT_LOGS:-}" ]; then
    mkdir -p "$MUTANT_LOGS"
    grep -vE '^\[[0-9,]+ / [0-9,]+\]|^(Loading|Analyzing|Computing)|^$' <<< "$output" | sed "s|$PWD/|./|g" > "$MUTANT_LOGS/$name.log"
  fi
done < "$list"
total=$((applied + stale))
if [ "$check" ]; then
  echo "$list: $total mutants, $applied apply, $stale DID NOT APPLY"
else
  echo "$list: $total mutants, $refused refused, $accepted accepted, $stale DID NOT APPLY, $other failed otherwise"
fi
if [ "$total" = 0 ]; then echo "$list: no mutants found"; exit 1; fi
if [ "$stale" -gt 0 ]; then exit 3; fi
if [ $((accepted + other)) -gt 0 ]; then exit 1; fi
