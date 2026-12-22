#!/bin/bash
# Mesen2 2.1.1 by nametable text: the 12 MMC3 ROMs (Mesen2 keeps MMC3 PRG RAM off, so $6000 stays open bus),
# the 5 ROMs that never write $6000, and the 43 on-screen ROMs. Unproved tooling.
cd "$(dirname "$0")/../.."; REPO=$PWD; HERE=$REPO/tools/disagree
LIB=${LIBRETRO_DIR:?set LIBRETRO_DIR to the libretro cores}; OUT=${OUT_DIR:-$HOME/big/rattletoads/disagree}
JSNES=${JSNES_DIR:?set JSNES_DIR to node_modules/jsnes}; M2=${MESEN2_DIR:?set MESEN2_DIR (x/Mesen, home/)}; SCRATCH=$(mktemp -d)
{ grep 'no result' $OUT/verdicts7.tsv | cut -f1; awk '{print $2}' tools/blargg-screen.sha256 | grep '\.nes$'; } | while read r; do
  export ACCEPT= CODES=
  case "$r" in
    blargg_apu_2005*) export CODES=1;;
    */dma_2007_read.nes) export ACCEPT=159A7A8F,5E3DF9C4;;
    */double_2007_read.nes) export ACCEPT=85CFD627,F018C287,440EF923,E52F41A5;;
  esac
  rm -f $O; HOME=$M2/home MODE=nt OUT=$O FRAMES=3000 timeout 900 $M2/x/Mesen --testRunner --timeout=850 $REPO/fixtures/blargg/$r $HERE/mesen2test.lua >/dev/null 2>&1
  printf '%s\tmesen2: %s\n' "$r" "$(python3 -I $HERE/mesen2nt.py $O 2>&1 | tail -1)"
done > $OUT/verdicts8.tsv
