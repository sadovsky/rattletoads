#!/bin/bash
# Mesen2 2.1.1 column: the same $6000 ROMs as run6, read by tools/mesen2test.lua (same rule as libtest.py). Unproved tooling.
cd "$(dirname "$0")/../.."; REPO=$PWD; HERE=$REPO/tools/disagree
LIB=${LIBRETRO_DIR:?set LIBRETRO_DIR to the libretro cores}; OUT=${OUT_DIR:-$HOME/big/rattletoads/disagree}
JSNES=${JSNES_DIR:?set JSNES_DIR to node_modules/jsnes}; M2=${MESEN2_DIR:?set MESEN2_DIR (x/Mesen, home/)}; SCRATCH=$(mktemp -d)
{ awk '{print $1}' results/phase6/rr/blargg.txt; echo sprdma_and_dmc_dma/sprdma_and_dmc_dma.nes; echo sprdma_and_dmc_dma/sprdma_and_dmc_dma_512.nes; head -18 $OUT/list4.txt; } | while read r; do
  rm -f $O; HOME=$M2/home MODE=blargg OUT=$O FRAMES=6000 timeout 900 $M2/x/Mesen --testRunner --timeout=850 $REPO/fixtures/blargg/$r $HERE/mesen2test.lua >/dev/null 2>&1
  printf '%s\tmesen2: %s\n' "$r" "$(cat $O 2>/dev/null || echo 'no result (runner ended without output)')"
done > $OUT/verdicts7.tsv
