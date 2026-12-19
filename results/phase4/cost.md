# Phase 4 cost

| Step | Wall time | Build time | Failed attempts | Proof lines | Mutants |
|---|---|---|---|---|---|
| Homebrew game (search for a licensed ROM, then `tools/asm6502.py`, `homebrew/maze`), checked on Mesen and Nestopia | about 10 min (16:55 to 17:05 UTC), including a web search that found no prebuilt permissive NROM game | — | 0 | 0 | — |
| `Replay.antt`, queued (RP1-RP5), `replay.rt` proved, `nes_replay`, certificate and checks | about 11 min (17:05 to 17:16 UTC) | `//core:nes` incremental about 15 s; 1,216-frame replay 7.2 s (about 170 frames a second) | 5 (attempts 1-5) | 57 (2 invariants, 22 lines; 3 lemmas and 4 answers, 35 lines) | 12 (`core/mutants-replay.txt`) |
| RP8: power-on position and frame boundary fitted to Mesen (user decision), spec, code, proof, mutants, reference reruns, certificate recheck | about 29 min (18:51 to 19:20 UTC), mostly grid fits (about 10 min of CPU-bound searches) and reference reruns (blargg-screen and refcompare in the background) | `//core:nes` incremental, under 1 min | 1: the `vblank_wait` unit test failed on its dot-0 arithmetic (fixed in the test, see power-on-fit.md); 1 tooling slip: the bit-flip check first used paths verify-cert does not resolve, redone | 0 new (a literal and a goal name changed) | partial rerun replay + ppu lists, 34 of 34 refused in 7 min (3 new mutants) |
