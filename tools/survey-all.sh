#!/usr/bin/env bash
# Runs tools/survey-game.sh for each line of a survey list (GAME ROM MOVIE CORE; ~ allowed), one at a
# time. Unproved tooling.   tools/survey-all.sh LIST [MAX_EDITS]
cd "$(dirname "$0")/.."
while read -r game rom movie core; do
  case "$game" in \#*|"") continue;; esac
  rom=${rom/#\~/$HOME}; movie=${movie/#\~/$HOME}
  echo "$(date -u +%T) start $game"
  rm -f "fixtures/tas/$game/retimed.pads" "fixtures/tas/$game/retimed.map"
  tools/survey-game.sh "$game" "$rom" "$movie" "$core" "${2:-6}" || echo "$game: exit $?"
  echo "$(date -u +%T) done $game: $(grep -E 'ours_vs_mesen|retimed_vs_ref|^edits' results/phase6/survey/$game/run.txt | tr '\n' ' ')"
done < "$1"
