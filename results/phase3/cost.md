# Phase 3 cost per increment

Same columns as `results/phase1/cost.md`. Failed attempts are in `attempts.md`.

| Increment | Wall clock | Build time | Failed attempts | Hand-written proof lines | Mutants refused |
|---|---|---|---|---|---|
| 1. PPU registers and memory: `Ppu.antt`, `ppu.rt`, bus wiring, harnesses updated, blargg rerun | about 10 min to a proved, tested build (12:57 to 13:07 UTC), then about 23 min for the full mutant rerun (13:08 to 13:31) | 10.5 s incremental `//core:nes` | 4 (1 open goal, answered by a spec clarification; 3 compile or test-expectation errors) | 0 | 16 PPU + 2 bus + 1 cartridge new; all 129 rerun on the final code, refused (`mutants-rerun-ppu.txt`) |
