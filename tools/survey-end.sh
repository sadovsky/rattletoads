#!/usr/bin/env bash
# End-screen pass of the TAS survey, after tools/survey-game.sh has run for GAME. Unproved tooling.
#   tools/survey-end.sh GAME CORE
# Appends "end A vs B" lines to results/phase6/survey/GAME/run.txt (tools/endshot.py, differing pixels
# over the last 30 frames, colours matched per frame): our original and retimed runs, CORE as recorded,
# CORE with zeroed RAM, and Mesen. Frame k is set against frame k; on a still end screen a one-frame
# boot shift does not matter.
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
es() { python3 -I tools/endshot.py "$@"; }
bazel-bin/harness/frames/nes_frames "$fx/game.nes" $((n + shift_total)) "$big/$game-rtail.bin" "$fx/retimed.pads" tail 30 "${r2[@]}" > /dev/null
bazel-bin/harness/frames/nes_frames "$fx/game.nes" $n "$big/$game-otail.bin" "$fx/p1.pads" tail 30 "${o2[@]}" > /dev/null
{
  # The reference core as the movie was made (its own power-on RAM), against our original and retimed runs.
  echo "end ours-original vs $core: $(es "$lib/${core}_libretro.so" "$fx/game.nes" "$fx/p1.pads" $n "$big/$game-otail.bin" 30 "${c2[@]}" --save "$big/$game-native.npy")"
  echo "end ours-retimed vs $core: $(es compare "$big/$game-rtail.bin" "$big/$game-native.npy")"
  # The reference core with zeroed RAM (our spec's power-on): does the movie still reach its end there?
  echo "end $core-zero vs $core: $(es "$lib/${core}_libretro.so" "$fx/game.nes" "$fx/p1.pads" $n "$big/$game-native.npy" 30 "${c2[@]}" --zero-ram --save "$big/$game-zero.npy")"
  echo "end ours-retimed vs $core-zero: $(es compare "$big/$game-rtail.bin" "$big/$game-zero.npy")"
  # Mesen with the original inputs: our original run against it, and it against the reference.
  echo "end ours-original vs mesen: $(es "$lib/mesen_libretro.so" "$fx/game.nes" "$fx/p1.pads" $n "$big/$game-otail.bin" 30 "${c2[@]}" --save "$big/$game-mesen.npy")"
  echo "end mesen vs $core: $(es compare "$big/$game-mesen.npy" "$big/$game-native.npy")"
} >> "$out/run.txt"
