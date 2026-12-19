# Phase summary

The cost of each phase, from `results/phaseN/cost.md` and `attempts.md`. Times are wall clock on
2026-12-19 (UTC), taken from the recorded time ranges and commit times. "About" means rounded to the
minute; times not logged when they happened are marked so in the per-phase files.

| Phase | Wall time | Refused attempts | Handwritten proof lines | Mutants (all refused) | Run-time tests | Reference checks |
|---|---|---|---|---|---|---|
| 0. Toolchain | about 5 h 15 min (04:10 to 09:25), of which 4 h 43 min was the compiler bootstrap | not recorded per attempt (`docs/research-log.md`) | 0 | 4 (probe crate, `results/phase0/`) | — | upstream's `cat` rechecked with AnTT alone |
| 1. Verified 2A03 CPU | about 68 min (09:21 to 10:29) | 12 | 62 (bit tricks) | 81 | 11 | nestest: 5,004 states agree; Dormann: all binary tests pass |
| 2. Headless NES, NROM | about 58 min of work (10:33 to 11:44, less a 13-min wait for the lead) | 8 builds, plus 6 stale mutant edits | 13 (one loop invariant) | 30 new, 111 in all | 4 new, 15 in all | nestest on the NES bus: 5,004 agree; blargg: 12 ROMs pass, 119 official-opcode checks pass; trace determinism |
| 3. PPU and timing | about 3 h 51 min (12:57 to 16:48), of which about 2 h 30 min was mutant reruns running in the background | 32 (`results/phase3/attempts.md`) | 39 + 86 + 5 net + 0 = about 130 (loop invariants, defining-equation lemmas for `unfoldable` recursions, answers) | 90 new, 201 in all | 7 new, 22 in all | nestest and Dormann unchanged; blargg: 47 ROMs pass (22 report at $6000, 25 of 27 on screen); three defects in my spec found by the ROMs and fixed |
| 4. Proof of Speedrun (first certificate) | about 21 min (16:55 to 17:16), plus the reference comparison before it (about 25 min, 16:50 to 17:15, mostly a background run) | 5 (`results/phase4/attempts.md`) | 57 (2 loop invariants, 3 lemmas, 4 answers) | 12 new, 213 in all | — (checked by `results/phase4/replay-checks.txt`) | certificate VALID, 7 damaged variants INVALID; Mesen and Nestopia win on the same frame; refcompare: 0 differing pixels on every passing ROM |
| 5. Optimization (2 steps) | about 32 min (17:17 to 17:49) | 4 (`results/phase5/attempts.md`) | about 30 (2 induction lemmas, 1 invariant, 2 answers) | 4 new, 216 in all (1 equivalent one replaced) | — (output identity checks) | W1 6.89 s → 1.97 s, W2 16.97 s → 5.05 s; frames, RAM and 27 screen PNGs byte-identical; proof checking unchanged at about 12.7 s |
| **Total, Phases 1-3** | **about 5 h 57 min** | **52** | **about 205** | **201** | **22** | |

Not counted anywhere: the time the spec will take to review (`docs/review-queue.md`, about 135 claims and choices,
none reviewed yet), and the lead's and the user's time.

What the cheapest and dearest parts were:

- **Cheapest:** opcode families whose spec the default tactic proves (stores, loads, compares,
  branches, stack): 2 to 4 minutes each with no handwritten lines.
- **Dearest:** the Phase 2 memory model change (about 31 minutes: every instruction family and every
  test moved to the new `Memory`, with the mutant lists rerun), and the bit-level carries and overflow
  (all 62 of Phase 1's handwritten lines).
