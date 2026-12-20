#!/usr/bin/env bash
# End-screen pass of the TAS survey, after tools/survey-game.sh has run for GAME. Unproved tooling.
#   tools/survey-end.sh GAME CORE
# Appends to results/phase6/survey/GAME/run.txt two endshot lines (tools/endshot.py, last 30 frames):
#   retimed: our run of the retimed trace against CORE with the original movie (its own power-on RAM),
#            shifted by the retime edits: does the movie reach the same last screen on our model?
#   mesen:   our run of the original trace against Mesen with the same trace (frame k against k).
set -euo pipefail
cd "$(dirname "$0")/.."
game=$1; core=$2
fx=fixtures/tas/$game
out=results/phase6/survey/$game
big=$HOME/big/rattletoads/survey
frames=$(stat -c %s "$fx/p1.pads")
n=$((frames + 120))
shift_total=$(awk '$1=="edit"{s+=$3} END{print s+0}' "$fx/retimed.map")
c2=(); o2=(); r2=()
if grep -q 'p2_frames [1-9]' "$out/run.txt"; then
  c2=(--pads2 "$fx/p2.pads"); o2=("$fx/p2.pads"); r2=("$fx/retimed.pads2")
fi
lib=$HOME/code/rob-data/tools/libretro/nes
bazel-bin/harness/frames/nes_frames "$fx/game.nes" $((n + shift_total)) "$big/$game-rtail.bin" "$fx/retimed.pads" tail 30 "${r2[@]}" > /dev/null
echo "retimed $(python3 -I tools/endshot.py "$lib/${core}_libretro.so" "$fx/game.nes" "$fx/p1.pads" $n "$big/$game-rtail.bin" 30 "${c2[@]}")" >> "$out/run.txt"
bazel-bin/harness/frames/nes_frames "$fx/game.nes" $n "$big/$game-otail.bin" "$fx/p1.pads" tail 30 "${o2[@]}" > /dev/null
echo "original $(python3 -I tools/endshot.py "$lib/mesen_libretro.so" "$fx/game.nes" "$fx/p1.pads" $n "$big/$game-otail.bin" 30 "${c2[@]}")" >> "$out/run.txt"
