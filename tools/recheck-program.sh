#!/bin/bash
# Rechecks an upstream program's proofs with AnTT alone and compiles it with the bootstrap backend
# (upstream's bootstrap/recheck/recheck.sh), after `bazel build` of it in the upstream folder.
#
# Usage: tools/recheck-program.sh NAME PACKAGE, e.g. tools/recheck-program.sh cat tests/programs/cat
# NAME needs a claim in bootstrap/recheck/claims/. The result is third_party/rattle/rattle/build/NAME-rechecked.
#
# It lists the caches itself: upstream's caches.sh stops under `set -e` when no compiler/*logic folder
# exists, which is the case when only a program, not the compiler, was built.

set -euo pipefail
name=$1 package=$2
cd "$(dirname "$(realpath "$0")")/../third_party/rattle/rattle"
bazel build "${BAZEL_OPTIONS[@]:---jobs=12}" "//$package"
# steps.sh sets Cargo's variables for the bootstrap, which must not reach recheck.sh's own Cargo build.
caches=$(
  source bootstrap/steps.sh
  bin=$(realpath bazel-bin)
  ls -d "$bin"/bazel/checked_linux_logic "$bin"/compiler/*logic 2> /dev/null || true
  for crate in $(crates "$package"); do
    own=$bin/${crate%:*}/$(name "$crate")
    for step in contracts theorem $([[ $crate = library/* ]] || echo typing) verdict; do
      [ ! -d "$own.$step.cache" ] || echo "$own.$step.cache"
    done
  done
)
rm -rf "build/recheck-$name-work"
mkdir -p "build/recheck-$name-work"
JOBS=${JOBS:-12} WORK=$PWD/build/recheck-$name-work bootstrap/recheck/recheck.sh "$name" "build/$name-rechecked" $caches
