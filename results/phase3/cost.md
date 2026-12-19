# Phase 3 cost per increment

Same columns as `results/phase1/cost.md`. Failed attempts are in `attempts.md`.

| Increment | Wall clock | Build time | Failed attempts | Hand-written proof lines | Mutants refused |
|---|---|---|---|---|---|
| 1. PPU registers and memory: `Ppu.antt`, `ppu.rt`, bus wiring, harnesses updated, blargg rerun | about 10 min to a proved, tested build (12:57 to 13:07 UTC), then about 18 min for the full mutant rerun (13:08 to 13:26, from the log file's time) | 10.5 s incremental `//core:nes` | 4 (1 open goal, answered by a spec clarification; 3 compile or test-expectation errors) | 0 | 16 PPU + 2 bus + 1 cartridge new; all 129 rerun on the final code, refused (`mutants-rerun-ppu.txt`) |
| 2. System timing: `Timing.antt`, `timing.rt` (dots, vblank, NMI, OAM DMA, `tick`), harnesses on `tick`, blargg ppu_vbl_nmi | about 30 min to a proved, tested build with 9 of 10 ppu_vbl_nmi passing (13:15 to 13:45 UTC), then about 26 min for the full mutant rerun (13:45 to 14:12, from the log file's time) | 10.5 s incremental before; `//core:nes` still rebuilds in seconds | 13 (attempts 5-17: 2 refused proofs answered by unfoldable definitions, lemmas and an invariant; 2 blargg-driven model changes, one kept and one reverted; the rest compile or test errors) | 39 (2 loop invariants, 4 lemmas, 4 answers, imports) | 18 timing + 2 bus + 1 PPU new; all 150 rerun on the final code, refused (`mutants-rerun-timing.txt`) |
| 3. Rendering: `Render.antt`, `render.rt` (background, sprites, sprite 0 hit, overflow, scroll updates), frame dumps | about 30 min to a proved, tested build with the first frame (14:16 to about 14:27 UTC for spec, implementation and proof; frames and test by 14:40), mutants 14:28 to 14:39 | 12.7 s incremental (10.5 s before) | 6 (attempts 18-23: 2 refused proofs answered by a split of `dot_step` and the loops' lemmas; the rest syntax, imports, a test helper) | 86 (3 loop invariants, 6 lemmas, 8 answers, imports; 10 earlier lines changed for `dots`' new argument) | 31 rendering + 3 timing new; all 16 lists (184) rerun on the final code, all refused (`mutants-render.txt` 52, `mutants-rerun-render.txt` 132) |
| 4. CHR RAM (R5), 27 screen-reporting blargg ROMs, two spec defects fixed (sprite 0 hit at dot 0; overflow from the evaluation, at its dot) | about 40 min (14:40 to 15:15 UTC) to proved code with 25 of 27 screen ROMs passing, then the full mutant rerun 15:15 to 15:54, 194 of 194 refused (`mutants-rerun-chr.txt`; an earlier rerun was stopped at 15:05 when the overflow defect appeared) | rebuilds of `//core:nes` stay in seconds (not timed separately) | 7 (attempts 24-30: 2 refused proofs answered by splitting `put` and `dot_core`; 2 test expectations; 2 ROM failures from my spec defects, fixed; 1 left as R-C) | +26, −21 (the overflow count loop replaced by the evaluation loop: invariant, 2 lemmas, 3 answers) | 3 cartridge + 2 PPU + 3 rendering + 3 timing new, 6 rewritten for moved code; 194 in all |
| 5. Dummy accesses (D1-D3): indexed extra reads, read-modify-write double write | about 15 min (15:55 to 16:08 UTC) from spec to proved code with instr_misc 03 passing, then the full mutant rerun 16:08 to 16:48, 201 of 201 refused (`mutants-rerun-dummy.txt`) | seconds | 2 (attempts 31-32: the expected open goals; one spec choice, D-B, changed after instr_misc 03 failed) | 0 | 7 new (lib 2, step 2, store 1, modify 2), 1 rewritten; 201 in all |
| 6. Bus access log (BL1), the open trace box | about 10 min from the spec edit to a proved build (17:58 to about 18:01 UTC), plus about 15 min of reference reruns (nestest, Dormann, blargg $6000 and screen ROMs) and the export check | `//core:nes` incremental, seconds | 0 | 0 | full rerun of all 17 lists: 217 of 217 refused (`buslog/mutants/`), 18:03 to 18:44 |

**Mutant rerun time, before and after the lead's cost note (2026-12-19):**

| Kind of rerun | How | Mutants | Wall time |
|---|---|---|---|
| Full, serial (before) | `tools/mutants.sh` per list, one tree | 201 | 40 min (16:08 to 16:48, Phase 3 increment 5) |
| Full, parallel (after) | `tools/mutants-parallel.sh`, 3 workers × 4 jobs, each in its own tree copy, shared disk cache | 217 | 41.5 min (2,492 s, 18:03 to 18:44) |
| Changed files only (after) | the render list alone, for Phase 5 step 2 | 37 | 9 min |

- **Parallel runs gave no speed-up here.** Each mutant build runs two multi-threaded theorem checks
  (about 3 cores each). Three workers drove the shared 16-core machine to a load of 37, so throughput
  stayed at about 5 mutants a minute.
- **What they do give.** Runs never share a tree, so the main tree stays free for builds and
  benchmarks during a rerun. Before, that was forbidden for the whole rerun.
- **The saving comes from rerunning less.** During an increment only the changed files' lists run
  (9 min against 41 min here). The full rerun is kept for phase exits and before any report that states
  a total.
- **Setup cost.** A fresh worker copy costs one cold build (391 s, mostly re-checking Rattle's libraries
  into the disk cache), paid once.
