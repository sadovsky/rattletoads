#!/bin/bash
# Checks that contracts have teeth: each line of a mutants file breaks one place in a source file, and
# `bazel build TARGET` must refuse every mutant with open goals.
#
# Usage: tools/mutants.sh MUTANTS-FILE [bazel options]
# The mutants file starts with `file: PATH` and `target: LABEL`, then has lines `NAME|SED-EXPRESSION`
# (blank lines and lines starting with # are skipped). The source is restored on exit. Exit status 0
# means every mutant was refused; the build output of each is saved beside the mutants file, in
# NAME.log under a folder named after it, when MUTANT_LOGS is set to that folder.

set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
list=$1
shift
source=$(sed -n 's/^file: //p' "$list")
target=$(sed -n 's/^target: //p' "$list")
saved=$(mktemp)
cp "$source" "$saved"
trap 'cp "$saved" "$source"; rm -f "$saved"' EXIT

failed=0
while IFS= read -r line; do
  case $line in ''|'#'*|file:*|target:*) continue ;; esac
  name=${line%%|*} edit=${line#*|}
  cp "$saved" "$source"
  sed -i "$edit" "$source"
  if cmp -s "$saved" "$source"; then echo "$name: the edit no longer applies"; failed=1; continue; fi
  if output=$(bazel build "$@" "$target" 2>&1); then
    echo "$name: ACCEPTED, so a contract is too weak"; failed=1
  elif grep -q "has goals that its tactic doesn't prove" <<< "$output"; then
    echo "$name: refused with open goals"
  elif grep -q "Checking the theorem of .* failed" <<< "$output"; then
    echo "$name: refused by a handwritten proof"
  else
    echo "$name: the build failed for another reason"; echo "$output" | tail -20; failed=1
  fi
  if [ "${MUTANT_LOGS:-}" ]; then
    mkdir -p "$MUTANT_LOGS"
    grep -vE '^\[[0-9,]+ / [0-9,]+\]|^(Loading|Analyzing|Computing)|^$' <<< "$output" | sed "s|$PWD/|./|g" > "$MUTANT_LOGS/$name.log"
  fi
done < "$list"
exit $failed
