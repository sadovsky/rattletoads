#!/usr/bin/env bash
# One game of the TAS sync survey (docs/tas-survey.md). Unproved tooling.
#   tools/survey-game.sh GAME ROM MOVIE.bk2 CORE [MAX_EDITS]
# ROM is read where it is and copied only to the gitignored fixtures/tas/GAME/ (never committed).
# CORE: quicknes, mesen, nestopia or fceumm (read-only libretro cores in ~/code/rob-data). Also runs
# Mesen and ours on the original inputs (tools/survey-compare.py: last frame of exact agreement). Writes
# results/phase6/survey/GAME/: run.txt (movie facts, the reference run, retime.py's breaks and shifts),
# and the retimed trace and its map in fixtures/tas/GAME/ (they hold the movie's inputs, so they stay
# out of git; the map's edit lines are copied into run.txt). The reference RAM goes to ~/big.
set -euo pipefail
cd "$(dirname "$0")/.."
game=$1; rom=$2; movie=$3; core=$4; max=${5:-6}
fx=fixtures/tas/$game
out=results/phase6/survey/$game
big=$HOME/big/rattletoads/survey
mkdir -p "$fx" "$out" "$big"
cp -n "$rom" "$fx/game.nes"
{
  echo "# $game: $(date -u +%FT%TZ)"
  echo "rom $(basename "$rom") sha256 $(sha256sum "$fx/game.nes" | cut -c1-64) size $(stat -c %s "$fx/game.nes")"
  echo "movie $movie"
  echo "movie: $(python3 -I tools/bk2pads.py "$movie" "$fx/p1.pads" "$fx/p2.pads")"
} > "$out/run.txt"
frames=$(stat -c %s "$fx/p1.pads")
# Controller 2 (RP9) when the movie presses it: fed to the cores, to retime.py and to our replays.
c2=(); o2=(ram); r2=(ram)
if grep -q 'p2_frames [1-9]' "$out/run.txt"; then
  c2=(--pads2 "$fx/p2.pads"); o2=(ram2 "$fx/p2.pads"); r2=(ram2 "$fx/retimed.pads2")
fi
so=$HOME/code/rob-data/tools/libretro/nes/${core}_libretro.so
python3 -I tools/coreram.py "$so" "$fx/game.nes" "$fx/p1.pads" $((frames + 120)) "$big/$game-$core.bin" "${c2[@]}"
# The same core with CPU RAM zeroed before frame 0, the spec's power-on RAM: the retime reference.
python3 -I tools/coreram.py "$so" "$fx/game.nes" "$fx/p1.pads" $((frames + 120)) "$big/$game-$core-zero.bin" --zero-ram "${c2[@]}"
echo "reference: $core (and $core with zeroed RAM, the retime reference), $((frames + 120)) frames (movie + 120)" >> "$out/run.txt"
python3 -I tools/retime.py "$fx/game.nes" "$fx/p1.pads" "$big/$game-$core-zero.bin" "$fx/retimed.pads" \
  "$fx/retimed.map" --max-edits "$max" --window 30 "${c2[@]}" >> "$out/run.txt" 2>&1 || echo "retime exit $?" >> "$out/run.txt"
rm -f "$fx/retimed.map.log"
# Mesen and ours on the original inputs, and ours on the retimed trace.
python3 -I tools/coreram.py "$HOME/code/rob-data/tools/libretro/nes/mesen_libretro.so" "$fx/game.nes" \
  "$fx/p1.pads" $((frames + 120)) "$big/$game-mesen.bin" "${c2[@]}"
bazel-bin/harness/frames/nes_frames "$fx/game.nes" $((frames + 120)) "$big/$game-ours.ram" "$fx/p1.pads" "${o2[@]}" > /dev/null
bazel-bin/harness/frames/nes_frames "$fx/game.nes" $((frames + 130)) "$big/$game-retimed.ram" "$fx/retimed.pads" "${r2[@]}" > /dev/null
python3 -I tools/survey-compare.py "$big/$game-ours.ram" "$big/$game-mesen.bin" "$big/$game-$core-zero.bin" \
  "$big/$game-retimed.ram" "$fx/retimed.map" "$big/$game-$core.bin" >> "$out/run.txt"
