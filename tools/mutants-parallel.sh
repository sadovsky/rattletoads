#!/usr/bin/env bash
# Runs several mutant lists at once, each worker in its own copy of the working tree, so no two runs
# ever edit the same sources. Unproved tooling.
#   tools/mutants-parallel.sh OUTDIR LIST... [-- bazel options]     (PAR workers, default 3)
# Each worker tree is ~/.cache/rattletoads-mut/wK: an rsync of this working tree (uncommitted edits
# included; no .git, bazel-*, fixtures or results), third_party linked back to ours, its own Bazel
# output base and the shared disk cache ~/.cache/rattletoads-mut/disk. The lists are dealt to the
# workers largest first (by mutant count); each worker runs tools/mutants.sh on its lists one after the
# other. OUTDIR gets LIST-NAME.txt (mutants.sh's output) and, per mutant, NAME.log under
# OUTDIR/logs/LIST-NAME/.
# The edits are all tried first: if one does not apply, nothing is built and the exit status is 3.
# Exit status 0 only if every list's run exits 0 (every mutant refused). The worker trees are checked
# afterwards to hold exactly the sources they were given (checksums of core/, spec/, harness/ and
# tools/ taken when each tree was copied; mutants.sh restores each file it edits).
set -euo pipefail
cd "$(dirname "$0")/.."
here=$PWD
out=$(realpath -m "$1"); shift
lists=(); while [ $# -gt 0 ] && [ "$1" != "--" ]; do lists+=("$(realpath "$1")"); shift; done
[ "${1:-}" = "--" ] && shift
par=${PAR:-3}
base=$HOME/.cache/rattletoads-mut
mkdir -p "$out/logs" "$base/disk"
sync_tree() {
  local w=$1
  mkdir -p "$w"
  rsync -a --delete --exclude=/.git --exclude='/bazel-*' --exclude=/third_party --exclude=/fixtures \
    --exclude=/results --exclude=/.bazelrc --exclude='/*.log' "$here/" "$w/"
  ln -sfn "$here/third_party" "$w/third_party"
  printf 'startup --output_base=%s\nbuild --disk_cache=%s\n' "$w.ob" "$base/disk" > "$w/.bazelrc"
  (cd "$w" && find core spec harness tools -type f | sort | xargs sha256sum) > "$w.sums"
}
# Deal the lists, largest first, to the worker with the fewest mutants so far.
declare -a load share
for ((k = 0; k < par; k++)); do load[k]=0; share[k]=""; done
while read -r n f; do
  best=0; for ((k = 1; k < par; k++)); do [ "${load[k]}" -lt "${load[best]}" ] && best=$k; done
  load[best]=$(( load[best] + n )); share[best]+="$f "
done < <(for f in "${lists[@]}"; do echo "$(grep -c '|' "$f") $f"; done | sort -rn)
# Tried in a copy, since the check edits the sources in place.
sync_tree "$base/w0"
stale=0
for f in "${lists[@]}"; do (cd "$base/w0" && tools/mutants.sh --check "${f#"$here"/}") || stale=1; done
if [ "$stale" = 1 ]; then echo "some edits DID NOT APPLY (above): nothing was run"; exit 3; fi
start=$(date +%s)
pids=()
for ((k = 0; k < par; k++)); do
  [ -z "${share[k]}" ] && continue
  w=$base/w$k
  sync_tree "$w"
  (
    cd "$w"
    status=0
    for f in ${share[k]}; do
      rel=${f#"$here"/}
      name=$(basename "$f" .txt)
      mkdir -p "$out/logs/$name"
      MUTANT_LOGS="$out/logs/$name" tools/mutants.sh "$rel" "$@" > "$out/$name.txt" 2>&1 || status=1
      echo "worker $k: $name done ($(grep -c ': refused' "$out/$name.txt") refused, $(grep -c ': DID NOT APPLY' "$out/$name.txt") did not apply) at $(date -u +%T)"
    done
    bazel shutdown >/dev/null 2>&1 || true
    exit $status
  ) &
  pids+=($!)
done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
for ((k = 0; k < par; k++)); do
  [ -z "${share[k]}" ] && continue
  if ! (cd "$base/w$k" && find core spec harness tools -type f | sort | xargs sha256sum | cmp -s - "$base/w$k.sums"); then
    echo "warning: worker tree w$k differs from ours after the run"; fail=1
  fi
done
# Count mutants.sh's lines only (not this script's own "worker ... refused" lines, if its output is in OUTDIR).
lists=$(ls "$out"/*.txt | grep -v '/mutants-parallel.txt$')
echo "all lists: $(cat $lists | grep -c ': refused') refused, $(cat $lists | grep -c ACCEPTED) accepted, $(cat $lists | grep -c ': DID NOT APPLY') did not apply, $(cat $lists | grep -c ': the build failed') failed otherwise, $(( $(date +%s) - start )) s with $par workers"
exit $fail
