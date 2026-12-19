# Phase 3 cost per increment

Same columns as `results/phase1/cost.md`. Failed attempts are in `attempts.md`.

| Increment | Wall clock | Build time | Failed attempts | Hand-written proof lines | Mutants refused |
|---|---|---|---|---|---|
| 1. PPU registers and memory: `Ppu.antt`, `ppu.rt`, bus wiring, harnesses updated, blargg rerun | about 10 min to a proved, tested build (12:57 to 13:07 UTC), then about 18 min for the full mutant rerun (13:08 to 13:26, from the log file's time) | 10.5 s incremental `//core:nes` | 4 (1 open goal, answered by a spec clarification; 3 compile or test-expectation errors) | 0 | 16 PPU + 2 bus + 1 cartridge new; all 129 rerun on the final code, refused (`mutants-rerun-ppu.txt`) |
| 2. System timing: `Timing.antt`, `timing.rt` (dots, vblank, NMI, OAM DMA, `tick`), harnesses on `tick`, blargg ppu_vbl_nmi | about 30 min to a proved, tested build with 9 of 10 ppu_vbl_nmi passing (13:15 to 13:45 UTC), then about 26 min for the full mutant rerun (13:45 to 14:12, from the log file's time) | 10.5 s incremental before; `//core:nes` still rebuilds in seconds | 13 (attempts 5-17: 2 refused proofs answered by unfoldable definitions, lemmas and an invariant; 2 blargg-driven model changes, one kept and one reverted; the rest compile or test errors) | 39 (2 loop invariants, 4 lemmas, 4 answers, imports) | 18 timing + 2 bus + 1 PPU new; all 150 rerun on the final code, refused (`mutants-rerun-timing.txt`) |
