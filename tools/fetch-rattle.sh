#!/bin/bash
# Clones upstream Rattle at the commit in RATTLE_COMMIT into third_party/rattle (about 1 GB).
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
commit=$(cat RATTLE_COMMIT)
if [ ! -e third_party/rattle/.git ]; then
  mkdir -p third_party
  git init --quiet third_party/rattle
  git -C third_party/rattle remote add origin https://github.com/anthropics/rattle
fi
GIT_LFS_SKIP_SMUDGE=1 git -C third_party/rattle fetch --depth 1 origin "$commit"
git -C third_party/rattle checkout --quiet FETCH_HEAD
git -C third_party/rattle rev-parse HEAD
