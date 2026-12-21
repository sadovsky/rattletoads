# Mutants whose edit did not apply (2026-12-21)

`stale-by-commit.txt`: for each commit that touches `core/` where the set changed, the mutants whose edit leaves its
file unchanged at that commit, or has a command that does nothing there. Made by `python3 -I stale.py`, which only runs sed, on the committed files; it builds
nothing.
