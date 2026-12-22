cd "$(dirname "$0")/../.."; REPO=$PWD; HERE=$REPO/tools/disagree
# start.pads: python3 -I tools/accuracycoin.py pads $OUT/start.pads (Start at frame 60, no skips)
LIB=${LIBRETRO_DIR:?set LIBRETRO_DIR to the libretro cores}; OUT=${OUT_DIR:-$HOME/big/rattletoads/disagree}
JSNES=${JSNES_DIR:?set JSNES_DIR to node_modules/jsnes}; M2=${MESEN2_DIR:?set MESEN2_DIR (x/Mesen, home/)}; SCRATCH=$(mktemp -d)
for c in mesen:Mesen fceumm:FCEUmm quicknes:QuickNES; do
  EXPECT=${c#*:} timeout 1800 python3 -I $HERE/accuracycoin-libretro.py $LIB/${c%%:*}_libretro.so fixtures/accuracycoin/AccuracyCoin.nes $OUT/start.pads 30000 $OUT/${c%%:*}.ram
done
cd $SCRATCH && JSNES_DIR=$JSNES timeout 3600 node $HERE/accuracycoin-jsnes.mjs $REPO/fixtures/accuracycoin/AccuracyCoin.nes $OUT/start.pads 30000 $OUT/jsnes.ram
