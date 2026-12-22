#!/bin/bash
# $6000 ROMs again with the stricter reader (signature, running status $80 seen, final status twice), ours included;
# the on-screen ROMs for ours by the same font match as QuickNES. One process at a time. Unproved tooling.
cd "$(dirname "$0")/../.."; REPO=$PWD; HERE=$REPO/tools/disagree
LIB=${LIBRETRO_DIR:?set LIBRETRO_DIR to the libretro cores}; OUT=${OUT_DIR:-$HOME/big/rattletoads/disagree}
JSNES=${JSNES_DIR:?set JSNES_DIR to node_modules/jsnes}; M2=${MESEN2_DIR:?set MESEN2_DIR (x/Mesen, home/)}; SCRATCH=$(mktemp -d)
NF=$REPO/bazel-bin/harness/frames/nes_frames
{ awk '{print $1}' results/phase6/rr/blargg.txt; echo sprdma_and_dmc_dma/sprdma_and_dmc_dma.nes; echo sprdma_and_dmc_dma/sprdma_and_dmc_dma_512.nes; head -18 $OUT/list4.txt; } | while read r; do
  o=$(timeout 900 python3 -I $HERE/ourtest.py $NF fixtures/blargg/$r 6000 2>&1 | tail -1)
  m=$(EXPECT=Mesen timeout 300 python3 -I $HERE/libtest.py $LIB/mesen_libretro.so fixtures/blargg/$r 6000 2>&1 | tail -1)
  f=$(EXPECT=FCEUmm timeout 300 python3 -I $HERE/libtest.py $LIB/fceumm_libretro.so fixtures/blargg/$r 6000 2>&1 | tail -1)
  j=$(cd $SCRATCH && JSNES_DIR=$JSNES timeout 300 node $HERE/jsnes-test.mjs $REPO/fixtures/blargg/$r 6000 2>&1 | tail -1)
  printf '%s\tours: %s\tmesen: %s\tfceumm: %s\tjsnes: %s\n' "$r" "$o" "$m" "$f" "$j"
done > $OUT/verdicts6.tsv
awk '{print $2}' tools/blargg-screen.sha256 | grep '\.nes$' | while read r; do
  export ACCEPT= CODES=
  case "$r" in
    blargg_apu_2005*) export CODES=1;;
    */dma_2007_read.nes) export ACCEPT=159A7A8F,5E3DF9C4;;
    */double_2007_read.nes) export ACCEPT=85CFD627,F018C287,440EF923,E52F41A5;;
  esac
  o=$(timeout 1800 python3 -I $HERE/nttest.py ours $NF fixtures/blargg/$r 3000 $OUT/fonts/$(echo $r | tr / _).pkl 2>&1 | tail -1)
  printf '%s\tours: %s\n' "$r" "$o"
done > $OUT/verdicts6s.tsv
