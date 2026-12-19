#!/bin/bash
# Builds the pinned upstream Rattle compiler, like upstream's rattle/bootstrap.sh, but resumably.
#
# Upstream's script deletes every stage when it starts, so a run that is interrupted (for example by a
# job time limit) starts over. This driver runs the same steps from upstream's bootstrap/steps.sh in the
# same order, and marks each finished stage with a `.done` file so that a later run goes on from there.
# Stage 1 also resumes inside itself, since upstream's stage0.sh keeps its work folder.
#
# Usage: tools/bootstrap-resumable.sh /path/to/anthropics/rattle
#
# Parallelism: stage 1 runs $JOBS antt processes (upstream picks one per 4.3 GiB available, up to nproc;
# each may take 4 GiB or more). Stages 2 to 5 run up to `nproc` compiler processes, and GNU nproc obeys
# OMP_NUM_THREADS, so on a shared machine run for example
#   JOBS=3 OMP_NUM_THREADS=4 CARGO_BUILD_JOBS=4 tools/bootstrap-resumable.sh third_party/rattle
#
# The result is /path/to/anthropics/rattle/rattle/build/rattle. As upstream says, no theorem covers it.

set -euo pipefail

root=$(realpath "${1:?usage: $0 /path/to/anthropics/rattle}")
pinned=$(cat "$(dirname "$(realpath "$0")")/../RATTLE_COMMIT")
actual=$(git -C "$root" rev-parse HEAD)
[ "$actual" = "$pinned" ] || { echo "error: $root is at $actual, but RATTLE_COMMIT pins $pinned" >&2; exit 1; }

cd "$root/rattle"
source bootstrap/steps.sh

mkdir -p build/stage{1..5}
export ANTT_CACHE_DIR=$PWD/build/stage1/antt-cache

finished() { [ -e "build/stage$1/.done" ]; }
finish() { touch "build/stage$1/.done"; echo "Stage $1 finished at $(date -u +%FT%TZ)"; }
# A stage that is built again makes every later one stale.
invalidate_after() { local later; for ((later = $1 + 1; later <= 5; later++)); do rm -f "build/stage$later/.done"; done; }
restart() { finished "$1" || { invalidate_after "$1"; rm -rf "build/stage$1"; mkdir -p "build/stage$1"; }; }

echo "Stage 0 ($(date -u +%FT%TZ))"
build_antt
generate_sources
bootstrap/mounts/generate.sh

echo "Stage 1"
if ! finished 1; then
  invalidate_after 1
  compile_with_antt build/stage1/bootstrap
  finish 1
fi

echo "Stage 2"
restart 2
if ! finished 2; then
  compile_with_prover build/stage1/bootstrap build/stage2
  build_image
  link build/stage1/bootstrap build/stage2 rattle --image $image
  finish 2
else
  build_image
fi

echo "Stage 3"
restart 3
if ! finished 3; then
  optimize build/stage2/rattle build/stage3
  link build/stage2/rattle build/stage3 rattle --image $image
  finish 3
fi

for stage in 4 5; do
  echo "Stage $stage"
  restart $stage
  if ! finished $stage; then
    optimize build/stage$((stage - 1))/rattle build/stage$stage -O3 --profile compiler/cli/rattle/profile.txt
    link build/stage$((stage - 1))/rattle build/stage$stage rattle --image $image
    finish $stage
  fi
done

diff --recursive --brief --exclude=.done build/stage4 build/stage5
install build/stage5/rattle build/rattle
echo "Stages 4 and 5 are equal. The compiler is build/rattle, and no theorem covers it."
sha256sum build/rattle
