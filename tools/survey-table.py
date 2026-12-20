#!/usr/bin/env python3
"""Summary rows for docs/tas-survey.md from results/phase6/survey/*/run.txt. Unproved tooling.

    python3 -I tools/survey-table.py [GAME ...]

For each game: mapper, movie frames, recording core, controller 2 used, retime edits, the sync
measures (tools/survey-compare.py) and the end-screen checks (tools/survey-end.sh: differing pixels at
the last of the 30 compared frames; 0 = same screen). Uses the last value of each line in run.txt.
"""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "phase6", "survey")


def mapper(game):
    p = os.path.join(ROOT, "..", "..", "..", "fixtures", "tas", game, "game.nes")
    try:
        h = open(p, "rb").read(16)
        return (h[6] >> 4) | (h[7] & 0xF0)
    except OSError:
        return "?"


def row(game):
    t = open(os.path.join(ROOT, game, "run.txt")).read()
    last = lambda pat: (re.findall(pat, t) or [None])[-1]
    mv = re.search(r"movie: frames (\d+) core (\S+) p2_frames (\d+)", t)
    ends = {}
    for k, v in re.findall(r"^end (.+?): endshot .*? at the last frame (\d+)$", t, re.M):
        ends[re.sub(r"(quicknes|mesen|fceumm|nestopia)", lambda m: m.group(1), k)] = int(v)
    om = last(r"ours_vs_mesen: equal \d+ of \d+, last equal (\S+?)(?:, split (\S+))?\n")
    rr = last(r"retimed_vs_ref: equal \d+ of \d+, last equal (\S+?)(?:, split (\S+))?\n")
    nz = last(r"native_vs_zero: equal \d+ of \d+, last equal (\S+)")
    ed = last(r"edits (\d+): (.*)")
    return dict(game=game, mapper=mapper(game), frames=mv.group(1) if mv else "?", core=mv.group(2) if mv else "?",
                p2=(mv.group(3) != "0") if mv else False, om=om, rr=rr, nz=nz, edits=ed, ends=ends)


def main():
    games = sys.argv[1:] or sorted(d for d in os.listdir(ROOT) if os.path.isfile(os.path.join(ROOT, d, "run.txt")))
    for g in games:
        r = row(g)
        e = r["ends"]
        print(f"{g}\tm{r['mapper']}\t{r['frames']}\t{r['core']}\tp2={int(r['p2'])}\tedits={r['edits'][0] if r['edits'] else '?'}:{(r['edits'][1].strip() if r['edits'] else '')}"
              f"\tours~mesen last/split={r['om']}\tretimed~ref={r['rr']}\tnative~zero={r['nz']}\tends={e}")


main()
