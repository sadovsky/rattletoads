#!/usr/bin/env bash
# Builds Thwaite (Damian Yerrick "pinobatch", GPL-3.0, an NROM-256 game for the NES) from its source at
# a pinned commit, with cc65's ca65/ld65 (zlib licence) also built from source at a pinned tag, and puts
# the ROM next to this script as thwaite.nes (gitignored; the certificate pins its SHA-256). Nothing
# downloaded is committed. Needs git, make, gcc, python3 with Pillow (Thwaite's build tools use it).
set -euo pipefail
cd "$(dirname "$0")"
here=$PWD
src=$here/../../fixtures/src
mkdir -p "$src"
CC65_URL=https://github.com/cc65/cc65.git;          CC65_COMMIT=555282497c3ecf8b313d87d5973093af19c35bd5   # tag V2.19
THWAITE_URL=https://github.com/pinobatch/thwaite-nes.git; THWAITE_COMMIT=00e36745188bc165990f60eed6b093c3ce6ad0e3
fetch() {   # fetch DIR URL COMMIT: a clean checkout of exactly that commit
  local dir=$1 url=$2 commit=$3
  if [ ! -d "$dir/.git" ]; then git clone -q "$url" "$dir"; fi
  git -C "$dir" fetch -q --depth 1 origin "$commit" 2>/dev/null || git -C "$dir" fetch -q origin
  git -C "$dir" checkout -q --detach "$commit"
  git -C "$dir" clean -qfdx
}
fetch "$src/cc65" "$CC65_URL" "$CC65_COMMIT"
make -C "$src/cc65" -j4 bin >/dev/null
fetch "$src/thwaite-nes" "$THWAITE_URL" "$THWAITE_COMMIT"
PATH=$src/cc65/bin:$PATH make -C "$src/thwaite-nes" thwaite.nes >/dev/null
cp "$src/thwaite-nes/thwaite.nes" "$here/thwaite.nes"
sha256sum "$here/thwaite.nes"
