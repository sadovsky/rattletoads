# Results so far (2026-12-19)

This page answers the README's "Measuring Success" table, one row at a time, with the numbers measured
during Phases 0-5. Every number links to the file it comes from.

- **Times** are agent wall clock on 2026-12-19 (UTC).
- **Mutant total.** It comes from the **full** rerun of every list made for this page: see
  [Mutation testing](#mutation-testing).
- **Not counted anywhere:** the time a human will need to review the spec (`docs/review-queue.md`; no
  claim has been reviewed yet), and the lead's and the user's time.

## Summary

- **What is verified.** A cycle-stepped NES (NTSC 2A03 CPU with its 151 documented opcodes, NROM
  cartridges, PPU registers, rendering, vblank/NMI, OAM DMA, controllers) is written in Rattle and
  proved against an AnTT specification. Also proved:
  - a replay verifier;
  - a bus access log.
- **Certificates.** 25 certificates verify. Two more, Championship Pool and Palamedes, were retired on
  2026-12-21, when DMA cycle by cycle came in (cause: `docs/tas-survey.md`, "Retired certificates"). The 25: nine from the goal check of 2026-12-21 (in
  the survey, `docs/tas-survey.md`, "Goal reached on main") and 16 of 2026-12-20:
  - Maze, our own homebrew game: won;
  - Thwaite, a third-party GPL game built from source: level 1 survived;
  - the warp homebrew's planted glitch (G1);
  - 10 of the user's TAS movies (Dash Galaxy, Shockwave, Dudes With Attitude, Fun House, Commando,
    Predator, Barbie, Rocky and Bullwinkle, Wacky Races, The Last Ninja);
  - Jungle Book, the user's debug-code run, which presses the console Reset once (RS1-RS5);
  - Flintstones 2, the user's debug-code run (both controllers), to Scene $039B = 6, the ending;
  - Hollywood Squares, which states two power-on conditions: a RAM image (RP10, QuickNES's pattern) and
    `apu_phase 1` (AP1). The phase bit drives the OAM DMA alignment and the $4017 parity together. The
    claim holds only from that RAM and that phase; from zero RAM or phase 0 it is INVALID.
- **Independent checks the proved code passes:**
  - nestest;
  - Klaus Dormann's functional test (binary part);
  - blargg's test ROMs: 50 of the 59 that report in memory, and 42 of the 43 that report on screen;
  - frame-by-frame agreement with Mesen. Exact at equal frame numbers on six ROMs; on Thwaite, RAM
    outside the stack page agrees in 5,299 of 5,300 frames.
- **What found the spec's defects.** Every spec defect was found by test ROMs, emulator comparison or a
  real game. **No defect in reachable behaviour was found by a proof.**
- **Speed.** Since stage 5.5 (dot-by-dot drawing) an optimised build runs about 120 frames a second of CPU
  time, about 2× real time (2026-12-22, main e7983f3: W2 25.5 s, Battletoads 3,000 frames 24.5 s). The 610
  frames a second (10×) measured in Phase 5 predates stage 5.5.
- **Rendering inside a line (stage 5.5, 2026-12-21).** The PPU now draws dot by dot from its fetch pipeline,
  sprite evaluation and sprite units. The old whole-line `render_line` stays as a reference spec, and a proved
  gate (`core/proofs/QuietLine.antt`) shows the two agree on lines where nothing is written. All verdicts,
  pictures and certificates are as before; the mid-line test ROMs (scanline, full_palette, midscanline) now
  draw correctly. Replay is about 1.45 times slower than before the switch.
- **MMC3 from the real A12 line (stage 5.6, 2026-12-21).** The PPU's address bus is modelled on every dot
  (`spec/specs/Address.antt`): background, garbage and sprite fetches, the two unused nametable fetches, and v
  when not rendering. The MMC3 counter is clocked by rises of bit 12 through NESdev's M2 filter (a rise counts
  after three M2 falls with A12 low). The fixed clock dots and the extra pre-render clock fitted to blargg's
  test (MM1) and the separate $2006/$2007 rule (MM2) are retired: mmc3_test and mmc3_test_2 1-5 pass without
  them. Test-pinned: the address is on the bus one dot before its fetch (on its own dot, 4-scanline_timing
  fails #3). Not distinguished by any test, NESdev's value taken: where M2 falls in the CPU cycle (it follows
  the CPU-cycle-to-dot alignment), the idle address on dot 0 rather than 340, a filter of 3 falls rather than
  4. One proof, `dma-dma_access-returns` (core/proofs/Lib.antt), needs `grind_qf steps 12800000`: the
  cartridge's two new fields made its goal larger than the default step limit; nothing was assumed.

- **AccuracyCoin baseline (2026-12-21, main 245daa3; the core is that of d0badb6).** AccuracyCoin (100thCoin,
  MIT, upstream df7b38b) has 147 scored tests on one NROM cartridge, plus 5 "DRAW" entries that only print
  power-on state. Ours: **114 pass, 25 fail, 8 skipped**. The 8 use opcodes the core leaves undefined (SHA
  $93/$9F, SHS $9B, SHY $9C, SHX $9E, LAS $BB, ANE $8B, LXA $AB); the run marks them skipped in the ROM's own
  menu, because `tick` refuses them. Results are the ROM's own result bytes ($0400-$04FF), and the final
  results screen shows the same "Tests passed: 114 / 147". Runner `tools/accuracycoin.sh`, results
  `results/accuracycoin/main-245daa3.txt`. The failures are the work list for 1.0.

- **Batch A, the eight unstable opcodes (2026-12-22, main b955e8f; UA1-UA6).** SHY, SHX, SHA, SHS, LAS, ANE
  and LXA are now specified and proved (the 12 jam opcodes stay undefined). AccuracyCoin, no skips: **123 of
  147 raw** (24 fail), beside the baseline of 114. Eight of the nine gained are the eight opcode tests (SHA/SHS
  as variant 1). The ninth, "DMA + $2002 Read", passes only because those tests now run first and leave the
  DMC in another alignment: with the old skip list this core's results are byte-identical to the baseline and
  it fails, so it is counted as an open gap until batch D. blargg: 03-immediate, 07-abs_xy, instr_misc 04 and
  instr_timing 1 now run and pass (59 of 59 $6000 verdicts); 43 screen verdicts, nestest, Dormann unchanged;
  25 of 25 certificates VALID; 29 of 29 new mutants refused. LXA's constant $FF is pinned by blargg
  03-immediate; ANE's $FF is a modelling choice no ROM here pins (verification matrix, weak spots). Results
  `results/accuracycoin/main-b955e8f.txt`, `results/phase6/batch-a/`.
- **Batch B step 3 (2026-12-22, main 2416173; EV1-EV8, OR1 for dots 65-256, SB3).** Sprite evaluation walks
  OAM with OAMADDR (misaligned starts, X compare, the diagonal bug from OAMADDR's m), $2004 reads the OAM
  buffer on dots 65-256, OAMADDR stays where evaluation stopped (EV8). AccuracyCoin 126 of 147 raw
  (baseline 114): Arbitrary Sprite zero and Misaligned OAM behavior pass; Address $2004 behavior moves from
  code 8 to 9 (step 4). blargg 59/59, 43 screen verdicts and pictures, nestest, Dormann unchanged; 25 of 25
  certificates VALID (EV8 moved none); 139 mutants refused (39 new). `results/phase6/batch-b3/`.
- **Batch B steps 1-2 (2026-12-22, main 8daf68b; OM1, OW1, SU1-SU2, SB4).** OAM attribute bits 2-4 are not
  stored; a $2004 write while rendering moves OAMADDR by (+4) AND $FC; sprite counters keep counting in forced
  blank and units are set counting at dot 339 only with rendering on. AccuracyCoin 124 of 147 raw (baseline
  114): Stale BG Shift Registers now passes; Stale Sprite Shift Regs moves from code 2 to code 3, which waits
  for the rendering delay (RT1). blargg 59/59, 43 screen verdicts and pictures, nestest, Dormann unchanged; 25
  of 25 certificates VALID; 37 new mutants refused. Results `results/accuracycoin/main-8daf68b.txt`,
  `results/phase6/batch-b12/`.
- **Mutant rerun on 422b02b (2026-12-22):** 684 of 684 mutants applied, all refused, 52 lists, one worker
  (41,322 s). `results/phase6/mutants-422b02b/`.

## Proof coverage

**What is proved.** `bazel build //core:nes` exits 0 only if every function in `core/src/` meets its
contract against `spec/specs/`: 272 `#[total]` functions. The proved contracts:

| Area | Spec | Implementation | Status |
|---|---|---|---|
| CPU: 151 documented opcodes, addressing modes, flags, stack, BRK/NMI/IRQ/reset | `Cpu`, `Decode`, `Modes`, `Load`, `Store`, `Transfer`, `Arith`, `Logic`, `Compare`, `Modify`, `Flow`, `Stack` | `step.rt` and the family files | proved (Phase 1) |
| Dummy accesses: indexed extra reads, read-modify-write double write | `Modes`, `Store`, `Modify` (D1-D3) | same | proved (Phase 3) |
| iNES parser and NROM mapping (CHR ROM or 8 KiB CHR RAM) | `Cartridge` (R1-R5) | `cartridge.rt` | proved (Phase 2/3) |
| Bus: RAM mirrors, PPU/APU/controller registers, PRG RAM, access log | `Bus` (B-lines, BL1) | `bus.rt` | proved (Phase 2/3) |
| PPU registers, VRAM, palette, scrolling | `Ppu` (P-lines) | `ppu.rt` | proved (Phase 3) |
| Rendering: background, sprites, sprite 0 hit, overflow | `Render` | `render.rt` | proved (Phase 3) |
| System step: dots, vblank, NMI, odd frames, OAM DMA | `Timing` (T-lines) | `timing.rt` | proved (Phase 3) |
| APU frame-counter IRQ: 4/5-step sequence, $4017 inhibit and restart, $4015 bit 6 and clear-on-read, IRQ poll (CLI/SEI/PLP delay) | `Timing`, `Bus`, `Stack` (AF1-AF5) | `timing.rt`, `bus.rt`, `stack.rt` | proved (Phase 6); timing fitted to blargg apu_test 4 and 6 |
| Replay certificates | `Replay` (RP1-RP8) | `replay.rt` (`verify`: result true → spec `valid`) | proved (Phase 4) |

**What is glue (not proved).** These are marked `#[unconfined]`:

- the six harness `main` functions (`harness/*/src/main.rt`, 797 lines), which handle file and
  argument I/O and print traces;
- the certificate file format and its SHA-256 check (`tools/verify-cert.sh`).

**What is out of scope.** These are not modelled:

- audio synthesis and the APU's envelopes, sweeps and linear counter (the frame IRQ, the DMC and the
  length counters, LC1, are modelled);
- mappers other than 0, 1 (MMC1), 2, 3, 4 (MMC3), 7, 11, 71 and 79;
- where inside a frame a console Reset press lands (a certificate's Reset is at the frame boundary, RS1);
- the 20 unstable or jamming unofficial opcodes (12 JAMs, $8B, $AB, $93, $9B, $9C, $9E, $9F, $BB): undefined, the step stops on them;
- DMA inside an instruction, and rendering inside a line (stages 4 and 5 of `docs/cycle-step-design.md`).

**Proved, but awaiting review.** Every spec line is a claim waiting for review
(`docs/verification-matrix.md` lists each area's status and evidence). A proof shows only that the
code meets *these* claims.

## Agent execution time

From `docs/phase-summary.md` and `results/phaseN/cost.md`.

| Phase | Wall time | Of which |
|---|---|---|
| 0. Toolchain | about 5 h 15 min | 4 h 43 min compiler bootstrap |
| 1. CPU | about 68 min | |
| 2. Headless NES, NROM | about 58 min | |
| 3. PPU and timing | about 3 h 51 min | about 2 h 30 min mutant reruns (background) |
| 3 (later). Bus access log | about 25 min | 10 min to a proved build |
| 4. Replay certificates, Maze | about 21 min, plus about 25 min reference comparison | |
| 4 (later). RP8 power-on fit | about 29 min | |
| 4 (later). Thwaite certificate | about 36 min | about 15 min timing experiments (TG1) |
| 5. Optimisation | about 32 min, plus re-measurement | |
| Mutant reruns after the cost note | 41.5 min per full rerun; 7-9 min per partial rerun | |

- **Total for Phases 1-5 including the later steps:** about 9 h. With Phase 0, about 14 h.
- **Mutant reruns:**
  - Full reruns are the largest recurring cost: about 41 minutes each, 220 mutants at about
    5 a minute on the shared machine. Parallel worker trees did not speed them up (CPU-bound).
  - Rerunning only the changed files' lists during an increment did: 7-9 minutes
    (`results/phase3/cost.md`).

## Refused attempts

Builds the compiler refused, or runs that failed, each recorded with its fix:

| Phase | Refused or failed | File |
|---|---|---|
| 1 | 12 | `results/phase1/attempts.md` |
| 2 | 8, plus 6 stale mutant edits | `results/phase2/attempts.md` |
| 3 | 32 | `results/phase3/attempts.md` |
| 4 | 5 (Maze), 1 (RP8 unit test), 4 (Thwaite: input and tooling slips) | `results/phase4/attempts.md`, `results/phase4/cost.md` |
| 5 | 4 | `results/phase5/attempts.md` |

- **Most common fix for refused proofs:** an `unfoldable` definition with an unfolding lemma, a loop
  invariant, or a split of a large function.
- **Never used:** no proof was ever weakened, and no `requires` was strengthened to get a pass. There
  are no axioms, postulates or unproved markers in the repository; a search for `axiom`, `postulate`
  and `unproved` finds none.

## Size: handwritten proof lines against spec and implementation

Counted 2026-12-19 without blank and comment lines, after the dot fast-forward.

| What | Lines |
|---|---|
| Specification (`spec/specs/*.antt`) | 1,100 (1,740 with comments); 38 of them generated from `spec/opcodes.csv` |
| Implementation (`core/src/*.rt`) | 4,070, of which 682 are run-time tests and 263 generated (opcode dispatch, cycle table) |
| Contract and ghost lines inside the implementation (`requires`, `ensures`, `invariant`, `decreases`, `ghost`) | 623 |
| Handwritten proofs (`core/proofs/*.antt`) | 356: `Lib.antt` 282 (lemmas and answers), `Invariants.antt` 74 (loop invariants) |
| Harness glue (`harness/*/src/*.rt`) | 797 |
| Tooling (`tools/*.py`, `tools/*.sh`) | 1,122 |

So the handwritten proof is about 9% of the implementation, or about 24% counting the contracts written
inline. Most of it is:

- bit-level carry and overflow lemmas (Phase 1: 62 lines);
- defining-equation lemmas and loop invariants for the PPU's recursions (Phase 3: about 130);
- the replay loop (57);
- the dot fast-forward (86).

## Mutation testing

Each mutant is a deliberately wrong edit to the implementation (`core/mutants*.txt`); it counts only if
`bazel build //core:nes` refuses it.

- **Mutants whose edit did not apply** (audit of 2026-12-21, `results/phase6/mutants-audit/`): an edit that
  leaves the file unchanged tests nothing. `mutants.sh` never counted one as refused (it said so on the
  mutant's line and exited 1), so no recorded number of refusals is too high. Two things were wrong:
  - `mutants-parallel.sh`'s total line left them out ("444 refused, 0 accepted" for 454 mutants). Affected
    runs: the full rerun at b6ca5b9 (10), the R7 rerun at 8f72845 (7) and the SC2 rerun (1).
  - The total given here after that rerun, "528 of 528", added up refusals from when each mutant was
    written. Nine had since stopped applying, so on main's code the coverage was overstated by 9 (all since rewritten and refused, `results/phase6/rr/mutants-repaired.txt`):
    `rp11-boot-with-alt-ignored`, `rp11-verify-with-boot-ram` (since AP1), `mmc3-prg-16`,
    `a12-dot-324-as-260` (since MM1-MM3), `ip1-two-cycles-early`, `ip1-one-dot-off`, `irq-entry-cycles`,
    `ip1-irq-at-access`, `ip1-nmi-early` (since IH1; of the last two, one command of two still matched). It also left out AP1's 4 and Reset's 25.
  - Now an edit that does not apply is reported as DID NOT APPLY, counted apart, and makes the exit status
    3; `mutants.sh --check` tries a list's edits without building, and the parallel runner does that
    first and stops if any fails. An edit of several commands applies only if each of them does something
    (`tools/mutant-commands.py`); no recorded refusal came from an edit that failed this.
- **Main now: 703 mutants, and all 703 apply**, each refused when it was last run (not all on the
  current code: only a full rerun shows that; the latest, below, was at ea625fb). The switch to bus
  cycles (CS1-CS4) retired the 138 aimed at the old step's code, which is gone, and added 78 for the
  code that replaced it (13 for `tick`, 59 for what each instruction computes, 6 more).
- **Latest full rerun, on a single commit** (2026-12-21, all 40 lists at ea625fb, one worker): **560 of 561
  refused by a proof, none accepted, all applied.** The other, `dmc-bus-status-missing`, did not compile (its edit
  left a syntax error since LC1 reshaped the line), so nothing had tested it since. Rewritten, it is refused at
  ea625fb and on the current code (`results/phase6/mutants-full2/`). The mutants added since are not in this figure; each was refused when added.
- **Earlier full rerun** (2026-12-20, all 24 lists at b6ca5b9, one worker): 444 of 454 refused; 10 edits
  did not apply. Those were rewritten and refused at a8ba615 (`results/phase6/mutants-full/`). Added since,
  each refused when added: AP1 4, Reset 25, MMC3 (MM1-MM3) 21, length counters (LC1) 27, IRQ sample point
  (IP1) 6, interrupt hijacking (IH1) 13, sprite overflow search (SO1) 7, frame
  counter start (PW1) 9, PPU registers while rendering (RR1-RR5) 16, bus-cycle
  bodies (CY) 39. Results are in the folders of
  those names in `results/phase6/`.
- **Full rerun (earlier)** of every list at commit 98c454a (all 17 lists, one worker, `--jobs=4`,
  22:43 to 00:09 UTC, 5,133 s): **231 of 231 refused**, 0 accepted
  (`results/results-md/full2/mutants-parallel.txt`, per-list logs beside it). The earlier full rerun
  (220 of 220, 3 workers, 2,471 s) is in `results/results-md/mutants-parallel.txt`.
- **Added since:** 25 for the unofficial opcodes, 3 for the power-on palette, 11 for CNROM (and the
  `brk-6-cycles` pattern updated to the regenerated table). Partial rerun of the six changed lists
  (unofficial, step, ppu, cartridge, bus, timing; one worker, 3,680 s, ending 01:13 UTC 2026-12-20):
  **133 of 133 refused** (`results/phase6/mutants/`).
- **Frame IRQ (AF1-AF5):** 25 more (9 bus, 15 timing, 1 interrupt entry). Partial run of just those (one
  worker, 719 s, 2026-12-20 02:16 UTC): **25 of 25 refused** (`results/phase6/irq/mutants/`). Every
  older mutant was checked to still change its file. That made 295.
- **Full rerun of the 295 (2026-12-20, one worker, `--jobs=4`):**
  - 13 lists at commit 0361430: **274 of 274 refused**, 0 accepted, 6,915 s
    (`results/results-md/full3/`).
  - The run left out `core/mutants.txt` (21, the Phase 1 CPU list), and its printed total (291) counted
    the script's own "worker … refused" lines. The script now counts only `mutants.sh` lines.
- **R7 mappers and RP9 pad 2:** 26 mapper mutants (22 cartridge, 2 PPU, 2 bus) and 3 pad-2 mutants.
  - Seven older mutants no longer applied to the rewritten parser and `set_pad`, so they were rewritten
    to the new code with the same intent: `accepts-prg-3`, `accepts-chr-2`, `cnrom-rejected`,
    `cnrom-accepts-chr-3`, `cnrom-on-nrom`, `accepts-mapper-4` (was `cnrom-accepts-mapper-2`; mapper 2
    is now legal) and `pad1-from-high-byte` (was `pad-sets-pad2`).
  - At commit 8f72845, `core/mutants.txt` plus the cartridge, ppu, bus and replay lists: **128 of 128
    refused** (2,735 s, `results/phase6/mutants-r7/`), then the 7 rewritten ones **7 of 7 refused**
    (`results/phase6/mutants-r7b/`).
- **Now 324 mutants, every one refused.**
  - 135 were run on the current sources (`mutants.txt`, cartridge, ppu, bus, replay).
  - The other 189 were run at 0361430, whose files (timing, render, unofficial, step, stack, modify,
    store, flow, arith, system, logic, interrupts, compare) are unchanged since. The specs they are
    checked against did change (Bus, Cartridge, Ppu, Replay), so the next full rerun counts them again.
- **Equivalent mutants:** one, `first-stops-at-63` (Phase 5), was documented and replaced by one that
  changes behaviour.
- **Probe crate:** Phase 0 adds 4 mutants on it (`results/phase0/`).

## Independent evidence

| Check | Result | File |
|---|---|---|
| nestest (CPU state before each instruction) | the whole log: 8,991 of 8,991 states agree, flat and NES memory (5,004 official, then the unofficial part); size and cycles agree for 149 official and 76 unofficial opcodes | `results/phase6/unofficial/nestest.txt` (official part before: `results/phase4/rp8/nestest-dormann.txt`) |
| Klaus Dormann 6502 functional test | all binary-mode tests pass; decimal mode traps as expected (no BCD on the 2A03) | same |
| blargg ROMs that report at $6000 | 50 of 59 pass (48 of 57 before the two sprdma_and_dmc_dma ROMs were added; 30 after the unofficial opcodes; since then the DMC, length counters, IP1 and IH1 added apu_test 1, 2, 5, 7, 8, instr_timing 2, cpu_interrupts_v2 2-5 and others). Four stop at an unstable opcode left undefined (instr_test 03 at $AB, 07 and instr_misc 04 at $9C, instr_timing 1 at $8B); five report on screen instead (listed below); every other one passes | `results/phase6/ob/blargg.txt` |
| blargg ROMs that report on screen | 42 of 43 pass (double_2007_read fails); the first 27 all pass (25 before SO1); plus cpu_dummy_reads (CNROM), passes since CNROM, pictures identical to Mesen and Nestopia | `results/phase3/blargg-screen.md`, `results/phase6/cnrom/cpu_dummy_reads.txt` |
| blargg: known failures | instr_misc 04 stops at $9C (cpu_exec_space ppuio passes since the switch to bus cycles and apu since open bus; apu_reset 4017_timing and 4017_written since PW1) | `results/phase6/ih1/`, `results/phase3/blargg-screen.md` |
| Mesen, frame by frame from frame 0, at equal frame numbers (after RP8) | RAM exact in every frame on 01-basics, ppu_vbl_nmi 01/02, sprite_hit 01, instr_misc 01, Maze; cpu_timing_test 566/600 | `results/phase4/power-on-fit.md` |
| Mesen and Nestopia, every blargg ROM (refcompare) | pictures identical on every passing ROM | `results/phase4/rp8/refcompare.txt` |
| Mesen, Thwaite with input, 5,300 frames | RAM (outside the stack page) equal in 5,299, pictures in 5,294 | `results/phase4/thwaite-compare.txt` |
| Unofficial ANC/ALR/ARR/AXS over every operand, A and carry (our MIT ROM `homebrew/unoffcheck`) | final RAM identical on Mesen and Nestopia at every offset | `results/phase6/unofficial/unoffcheck-*.txt` |
| Dash Galaxy (the user's any% TAS, CNROM), retimed by 3 inserted frames | Game_Completed after 23,608 frames: VALID in 169 s; Mesen also completes the game on the retimed trace (2 frames earlier); finding DG1 ($2002 race, TG1 class) | `docs/dash-galaxy.md`, `results/phase6/dash-galaxy/` |
| Unofficial opcodes, CNROM, recheck | 85 stable opcodes proved (nestest 8,991/8,991); CNROM proved, cpu_dummy_reads passes; `nes_check` rechecked with AnTT alone in 9 min, 3.5 GB | `results/phase6/` |
| APU frame IRQ (AF1-AF5) | apu_test 3-irq_flag, 4-jitter, 6-irq_flag_timing pass; cpu_interrupts_v2 1-cli_latency now passes; certificates, Thwaite comparison and Dash Galaxy RAM unchanged (I is never clear in Dash Galaxy) | `results/phase6/irq/README.md` |
| Discrete mappers 2, 7, 11, 79, 71 (R7) and controller 2 in traces (RP9) | proved; unit tests `discrete_mappers`, `two_controllers`; blargg, the three earlier certificates, the Thwaite comparison and Dash Galaxy's RAM unchanged | `results/phase6/mappers/`, `results/phase6/pad2/` |
| TAS sync survey, 27 movies on the discrete mappers | 11 sync to the recording core's end screen (9 after QuickNES's one-frame boot shift); 7 QuickNES-specific (ours ends where Mesen ends); 3 need the core's power-on RAM; 3 timing inside an instruction; 2 parked; 4 PAL skipped; no spec defect | `docs/tas-survey.md`, `results/phase6/survey/` |
| Stated power-on RAM (RP10) | `valid_ram` and `verify_ram` proved; Hollywood Squares (the user's v3-full TAS, 3,281 frames, car won) VALID from QuickNES's power-on RAM image and INVALID from zero RAM; 2 mutants refused | `results/phase6/rp10/` |
| MMC1 (R8) and MMC3 (R9) | Proved, MMC3's scanline IRQ included (clocked at the fetch schedule's A12 rise); 23 + 27 mutants refused (one equivalent MMC3 mutant replaced); a survey of 36 movies: 12 in sync to the end | `results/phase6/r8/`, `results/phase6/r9/`, `docs/tas-survey.md` |
| Certificates on MMC1 and MMC3 | Predator (4,721 frames), Palamedes (20,001), Barbie (44,128, inputs unmodified), Rocky and Bullwinkle (1,863, two controllers), Wacky Races (5,437), The Last Ninja (2,008, inputs unmodified): VALID, earliest frame; tampered variants INVALID (one expected exception) | `games/*/`, `results/phase6/certs/` |
| SC1 sub-cycle timing, step 1 | Indexed reads take their page-cross cycle before the access, and taken branches to another page poll interrupts after 3 cycles (NESdev). Proved, 12 mutants refused, every earlier check and certificate unchanged; no class-D survey game's first split from Mesen moved | `results/phase6/sc1/` |
| SC2 OAM DMA parity and RP11 stated alignment | SC2 (514 cycles when the count after the $4014 write is even; found by a Mesen2 bus trace, consistent with the $4017 parity): proved, 109 mutants refused, blargg/nestest/Dormann unchanged, Vice no longer splits from Mesen. RP11 (`dma_parity quicknes` certificate line) was superseded by AP1 (`apu_phase 0|1`, one power-on bit driving DMA alignment and the $4017 parity): proved, 4 mutants refused, all checks unchanged, Hollywood Squares VALID with `apu_phase 1` and INVALID with phase 0 (`results/phase6/apuphase/`) | `results/phase6/sc2/README.md` |
| APU DMC channel (DM1-DM7) | Proved, 51 mutants refused; blargg apu_test 7-dmc_basics and 8-dmc_rates now pass; everything else unchanged (nestest, Dormann, blargg, 15 certificates); The Immortal matches Mesen2 RAM over its whole movie (split at 200 before); dmc_dma_during_read4 (extra reads) and sprdma_and_dmc_dma (2-cycle DMA inside OAM DMA) fail by design | `results/phase6/dmc/` |
| APU phase (AP1, supersedes RP11) | Proved, 4 mutants refused; checks unchanged; Hollywood Squares VALID with `apu_phase 1` and no longer provisional | `results/phase6/apuphase/` |
| Console Reset (RS1-RS5, RS1b, RS4b) | Proved, 25 mutants refused; blargg cpu_reset both pass, apu_reset 4015_cleared and irq_flag_cleared pass (len_ctrs_enabled fails: no length counters; three power-on tests fail before any reset); other checks and certificates unchanged; Jungle Book certified (Reset at frame 291, Level $035D = 10); Zombie Nation does not sync: its 4-frame reset loop hits the $2002 vblank race at (241,1), which depends on where a press lands inside a frame | `results/phase6/reset/` |
| APU length counters (LC1) | Proved, 27 mutants refused; blargg apu_test 1-len_ctr, 2-len_table and 5-len_timing now pass (all 8 apu_test pass), apu_reset len_ctrs_enabled and works_immediately pass, instr_timing 2-branch_timing passes and 1-instr_timing runs through the official opcodes to $8B (unstable, undefined); screen ROMs, nestest, Dormann and all 17 certificates unchanged | `results/phase6/lc1/` |
| Sprite overflow's diagonal search (SO1) | Proved, 7 mutants refused; blargg sprite_overflow_tests 3.Timing and 4.Obscure now pass, so all 27 ROMs that report on screen pass; everything else and the 27 certificates unchanged | `results/phase6/so1/` |
| Frame counter at power-on and Reset (PW1) | Proved, 9 new and 2 rewritten mutants refused; blargg apu_reset 4017_timing and 4017_written now pass, so all six apu_reset ROMs pass; everything else and the 27 certificates unchanged | `results/phase6/pw1/` |
| PPU registers during rendering (RR1-RR5) | Proved, 16 mutants refused; every earlier check and the 27 certificates unchanged. No test ROM here checks these rules | `results/phase6/rr/` |
| Instructions as bus cycles, stages 0 and 1 (CY1-CY6) | Proved, 39 mutants refused; on flat memory equal to the old step for all 256 opcodes, cycle counts included. `tick` does not use them yet: the replay binary is unchanged | `results/phase6/cy1/` |
| The aborted DMA (DA9), on an RP2A03 from before the 1990 change | Proved, 12 mutants refused; NESdev's two aborted-DMA examples pass as unit tests. No test ROM here checks it. Every ROM verdict and on-screen picture, nestest, Dormann and the 25 certificates unchanged | `results/phase6/da9/` |
| The DMC timer's half of the APU cycle (DM8) | Proved, 5 mutants refused. **An inference from two NESdev pages, not a quoted rule.** Only the start state for `apu_phase 1` changes (for human review); Hollywood Squares, the one such certificate, and the other 24 are VALID. The blargg binary is byte-identical, so every ROM verdict stands | `results/phase6/dm8/` |
| DMA cycle by cycle (DA2-DA7) and the 2A03's registers during DMA (DA8) | Proved; 47 and 22 mutants refused. **Four more ROMs pass:** dma_2007_read, dma_4016_read, sprdma_and_dmc_dma and its _512 version. double_2007_read still fails, as before. Every other blargg verdict, the earlier on-screen pictures, nestest and Dormann unchanged. **Two certificates became INVALID and are retired:** Championship Pool and Palamedes; the other 25 are VALID | `results/phase6/dma/` |
| Length counter writes in a half-frame clock's own cycle (LC2, LC3; test-pinned) | Proved, 10 new and 4 rewritten mutants refused. blargg_apu_2005.07.30, new to the regular set: all 11 pass, 10.len_halt_timing and 11.len_reload_timing failed before, and each fails again without its own rule. Every other verdict, the 27 earlier on-screen pictures, nestest, Dormann and the 27 certificates unchanged | `results/phase6/lc2/` |
| One power-on alignment for the APU and DMA (DA1) | Proved, 10 mutants refused. **The certificate claim changes shape, for human review:** the start state has one alignment bit where it had two that could disagree. `apu_phase 0/1` means what it did. Every blargg verdict, the 27 on-screen pictures, nestest, Dormann and the 27 certificates unchanged | `results/phase6/da1/` |
| Grayscale and emphasis on the picture (GE1) | Proved; 4 new and 2 rewritten mutants refused. The frame buffer's entries now carry the colour and the three emphasis bits. No test ROM here checks them; every blargg verdict, the 27 on-screen pictures, nestest, Dormann and the 27 certificates unchanged | `results/phase6/ge/` |
| CPU open bus, stage 3 (OB1-OB5) | Proved, 12 new and 3 rewritten mutants refused; blargg cpu_exec_space apu now passes (48 of the 57 $6000 ROMs); every other verdict, the 27 on-screen pictures, nestest, Dormann and the 27 certificates unchanged | `results/phase6/ob/` |
| The switch to bus cycles, stage 2 (CS1-CS4) | Proved; the old step's code removed (about 3,200 lines). blargg cpu_exec_space ppuio now passes (47 of the 57 $6000 ROMs); every other verdict, the 27 on-screen pictures, nestest, Dormann and the 27 certificates unchanged. 78 new mutants refused. `nes_check` rechecked with AnTT alone: 6 min 11 s at 2 jobs, largest process 3.0 GB | `results/phase6/cs1/` |
| Interrupt hijacking (IH1) | Proved, 13 mutants refused; blargg cpu_interrupts_v2 2-nmi_and_brk and 3-nmi_and_irq now pass (1-5 all pass; 46 of the $6000 ROMs pass); everything else and all 17 certificates unchanged | `results/phase6/ih1/` |
| IRQ sample point (IP1) | Proved, 15 mutants refused (6 IP1, 9 MMC3 dots rewritten for NESdev's 260/324 and the pre-render (261, 4)); blargg cpu_interrupts_v2 4-irq_and_dma and 5-branch_delays_irq now pass (44 of the $6000 ROMs pass); mmc3_test and mmc3_test_2 1-5 and mmc3_irq_tests unchanged (same screens); nestest, Dormann, screen ROMs and all 17 certificates unchanged | `results/phase6/ip1/` |
| MMC3 clocks (MM1 test-pinned dots, MM2 $2006/$2007 A12 rises, MM3 16 KiB PRG) | Proved, 21 mutants refused (one equivalent mutant replaced); blargg mmc3_test and mmc3_test_2 1-5 pass (all failed); mmc3_irq_tests now parse and pass on screen except revision A (by design); other checks and certificates unchanged; Flintstones 2 certified. Little Ninja Brothers is **not** certifiable: ours and Mesen2 never take the title Start ($81 stays 5), only QuickNES reaches the ENDING password; the earlier "end screen matches" note was two black screens | `results/phase6/mmc3b/` |
| Odd-frame skip (OF1, replaces T-G) | Proved, 10 mutants refused; blargg ppu_vbl_nmi 10-even_odd_timing now passes (all ten ppu_vbl_nmi pass); nothing else changed (nestest, Dormann, blargg, 15 certificates); Peter Pan's early split turned out to be the DMC's, not the skip's | `results/phase6/oddframe/` |
| Glitch detection (G1) | Warp homebrew (MIT) with a planted out-of-range room index: the glitch-reachability certificate is VALID at 20 frames (earliest), and the fixed build refuses it. Proof of glitch absence for the fixed build: not proved (out of reach with the current tools; plan written) | `homebrew/warp/`, `results/phase6/g1/` |
| Goal check and ten more certificates (2026-12-21) | 23 of the 54 surveyed movies with a labelled goal byte reach the goal on main; 22 are certified. New: Championship Pool (17,327 frames), Destination Earthstar (6,626), Superman password (3,514), Trolls on Treasure Island (655), Rocketeer (1,540), Secret Scout (189), Raid 2020 (110; retimed inputs, 4 inserted frames, cause unexplained), Castle of Deceit (58), Robodemons (57), King Neptune's Adventure (17). **A retimed certificate verifies the retimed inputs, not the original movie.** Of the user's movies, only Shockwave, Last Ninja, Barbie, Flintstones 2, Rocketeer, Trolls on Treasure Island and Secret Scout are certified with their original inputs | `results/phase6/goals/`, `results/phase6/certs-goal/` |
| Certificates from the survey | Shockwave (160 frames, unmodified movie), Dudes With Attitude (1,268), Fun House (67,333), Commando (8,622, two controllers): VALID; tampered variants INVALID, except clearing Fun House's first press (frames 0-1, which the game does not read) | `games/*/`, `results/phase6/certs/` |
| Certificates | Maze VALID (1,216 frames), Thwaite VALID (3,428 frames); every tampered variant INVALID | `results/phase4/rp8/replay-checks.txt`, `results/phase4/thwaite-checks.txt` |

## Specification defects

**By test ROMs** (each fixed, with its queue line and the failing output kept):

| Defect | Found by | Fix |
|---|---|---|
| NMI raised at the vblank flag's dot; hardware's NMI follows two dots later (T-lines) | blargg ppu_vbl_nmi 05, 06, 08 | two-dot lag (Phase 3 increment 2) |
| Sprite 0 hit set at dot 0 of every visible line | blargg sprite_hit_tests | hit at the pixel's dot (Phase 3 increment 4) |
| Sprite overflow counted from the sprites drawn, not from evaluation | blargg sprite_overflow_tests | overflow from the evaluation, at its dot (Phase 3 increment 4) |
| Dummy read ordered after the operand fetch (D-B) | blargg instr_misc 03 | value read after the extra read (Phase 3 increment 5) |

**By the reference emulators and a third-party game.**

- **RP7 → RP8, start state.** The power-on PPU position and the frame boundary were fitted to Mesen
  (user decision). RP7's first reading ("near vblank") was wrong.
- **Found by Thwaite, logged and not changed:**
  - **TG1.** An NMI one instruction early: a limit of the whole-dot model. 9 variants were tried and
    proved, and each breaks blargg tests that pass now.
  - **TG2.** The power-on palette. It stays as it is: changing it is the user's call (lead, 2026-12-19).
  - **TG3.** Frame-cut granularity.

**By proofs: none in reachable behaviour.** One failed proof goal (P-F) showed that the spec's `$2007`
palette read could exceed a byte, but only in states the system can never reach. The fix reads the
entry mod 64; it is queued as a rule-3 change with its failing build output kept. Both Phase 3 defects
above **passed the proofs and the mutants**: the code matched a wrong spec. Only the ROMs caught them.

**Failures attributable to the spec rather than the implementation:**

- Every behavioural failure found after a proved build was a spec defect or a model limit: 4 fixed
  plus RP8 and TG1-TG3.
- No failure was an implementation bug that contradicted the spec. The proof rules those out.

## Human intervention

Decisions made by the user or the lead (the agent's own choices are marked "agent decision, awaiting
review" in the queue):

- **Scope:**
  - documented opcodes only (Phase 1);
  - PRG RAM at $6000-$7FFF so test ROMs can report there (Phase 2);
  - sprite overflow without the hardware bug (R-C);
  - T-G left as is.
- **Approvals:** the user approved Phase 3.
- **Tools allowed:** the user's libretro cores, read-only, for reference comparison.
- **Ordering and time boxes:**
  - reference comparison first;
  - the bus trace time-boxed to about 90 minutes;
  - the third-party certificate via cc65 and a GPL NROM game.
- **Working rules:**
  - "keep going" (stop only for user decisions, resources or real blockers);
  - commit and push as you go;
  - the mutant rerun policy (partial during increments, full at exits).
- **Power-on state:** RP7 was first left as logged, then **user decision 2026-12-19:** match the
  reference cores' power-on (RP8).
- **Pending:** the spec review itself (about 140 claims and choices).

## Performance

`tools/bench.sh`; `results/phase5/optimizations.md`, `bench-buslog.txt`.

| Workload | Before Phase 5 | Optimised build (O3), with the bus log in the spec |
|---|---|---|
| W1: Maze certificate check (1,216 frames) | 6.89 s | 1.95 s; 1.70 s with the dot fast-forward |
| W2: 3,000 frames of a blargg ROM, frames written | 16.97 s (177 frames/s) | 4.91 s (611 frames/s) |
| W4: proof check of `//core:nes` | 12.8 s | 12.9-14.0 s (depends on machine load) |

- **Real time** is 60 frames a second. In Phase 5 the proved emulator ran about 10× faster than real time;
  since stage 5.5 (dot-by-dot drawing, 2026-12-21) it is about 2× (W2: 25.5 s of CPU time, 118 frames a
  second, on main e7983f3, 2026-12-22, load about 6 on 16 cores).
- **Speed-ups:**
  - O3 code generation under the same theorem;
  - a proved change to the sprite scan, which starts from the line's first sprite in range;
  - the dot fast-forward (step 3): about 15% more, 86 proof lines, no spec change
    (`results/phase5/optimizations.md`).
- **Logging off costs nothing measurable.**
- **Dot-by-dot drawing (stage 5.5)** costs about 1.45× on replay: Rocketeer 11.2 s against 7.8 s, Maze 10.0 s against
  6.9 s (debug builds, machine shared), below the 3× at which a proved whole-line shortcut was to be proposed.

## Proof maintenance

What carrying changes through the proofs cost:

| Change | Cost |
|---|---|
| Phase 2 memory model (flat memory → NES bus with side effects), every instruction family and test moved | about 31 min; the dearest change |
| Phase 3 rendering's new argument to `dots` | 10 earlier proof lines changed |
| CHR RAM and overflow evaluation (Phase 3 increment 4) | +26 −21 proof lines |
| Dummy accesses (D1-D3) | 0 proof lines, about 15 min, full mutant rerun |
| Bus access log (BL1) | 0 proof lines, first build |
| RP8 start state and frame boundary | 1 literal and 1 goal name; one hand-computed unit test adjusted |
| Phase 5 sprite scan optimisation | about 30 proof lines (2 induction lemmas) |
| Phase 5 dot fast-forward | 86 proof lines, 29 min, 9 builds (3 hit grind's case-split limit) |

Mutant reruns after each change cost more than the proofs. A full rerun takes about 41 minutes; partial
reruns of the changed files' lists take 7-9 minutes.

## Trusted computing base

What must be right for a proof or a certificate to mean what it says:

- **The specification** (`spec/specs/`): about 140 claims, none reviewed yet. Two kinds are known to be
  approximations:
  - fitted choices: RP8, the NMI lag;
  - simplifications listed in the queue and in the matrix's weak spots.
- **Rattle and its AnTT checker** at commit `3237c149` (research preview, not audited), bootstrapped
  locally (stages 4 and 5 byte-equal), plus Bazel. For the rechecked verifier `nes_check-rechecked`
  (`harness/check`, `tools/recheck-check.sh`), the bootstrapped compiler, its front end and Bazel drop
  out: AnTT alone rechecks the claim, the caches, the backend's proof and the MIR, and what stays is
  AnTT, the logic, the x86-64 and Linux model and the claim (`docs/toolchain.md`, "Rechecked verifier").
- **Generated tables.** `tools/gen_decode.py` turns `spec/opcodes.csv` into the decode and cycle
  tables, which become part of the spec.
- **Unproved glue:**
  - the harness `main` functions (file I/O, argument parsing);
  - `tools/verify-cert.sh` (SHA-256 check, certificate parsing);
  - `sha256sum`.
- **Not trusted for proofs.** Used only as evidence:
  - the Python tools (refcompare, gamecompare, the mutant scripts);
  - the reference cores;
  - the test ROMs.
- **Hardware documentation:** NESdev wiki pages, cited per claim.
- **Below everything:** the OS and the CPU running the checker and the compiled code.

## Inference cost

**Not measured by the agent.** The agent cannot read its own token usage or price. The one figure seen
was a delegated web-reading subagent's report: about 161,000 tokens to read the Mesen, Nestopia and
NESdev pages for RP8.

## Comparison with conventional approaches

Not run as a controlled experiment. Two indications:

- The reference cores are conventionally tested emulators. On the comparable checks, the proved code
  agrees with Mesen frame by frame.
- The ROM-found defects show what a proof adds and what it does not:
  - Adds: the code cannot drift from the spec.
  - Does not add: the spec itself is right only as far as the tests and reviews reach.

## Negative results and open items

- **Defects that passed proofs and mutants.** Two Phase 3 spec defects passed both: proofs do not find
  wrong specs.
- **TG1, a model limit.** The whole-dot model with accesses at the start of the cycle cannot match
  Mesen's in-cycle timing on both blargg's NMI tests and Thwaite.
- **Sub-cycle timing (TG1 and DG1, one cause; not built).**
  - **The cause.** The model runs the PPU in whole dots, three per CPU cycle. Every bus access happens
    at the start of the instruction's last base cycle; interrupts are polled at that point too. Within
    a cycle, where the read happens and where the NMI and IRQ are polled is not represented.
  - **TG1** (Thwaite's NMI one instruction early against Mesen) and **DG1** (Dash Galaxy's
    `LDA $2002` at $93F6 reading at 241/1, the race dot) are both decided inside one CPU cycle.
    - Nestopia agrees with us at DG1; Mesen and QuickNES go the other way.
    - The power-on CPU/PPU alignment decides it on hardware.
    - blargg's cpu_interrupts_v2 2-5 and ppu_vbl_nmi 10 fail for the same reason.
  - **What a master-clock model needs in the spec.** It would work like Mesen, which runs the PPU to
    the access point inside each CPU cycle.
    1. A master clock (NTSC: CPU cycle = 12 master clocks, PPU dot = 4), with the CPU/PPU phase at
       power-on as an explicit parameter. A certificate would name it or quantify over it, and RP8's
       fitted start dot would become that choice.
    2. Each instruction as its sequence of bus cycles: opcode and operand fetches, dummy reads, the
       writes, and page-cross and branch cycles in their real places. Today the extra cycles come
       after the access. These are the per-addressing-mode cycle tables of the 6502 documentation,
       which could be generated from a CSV like today's `spec/opcodes.csv`.
    3. Each read and write at a stated master-clock offset in its cycle. The $2002 race and the NMI
       rise would follow from those offsets instead of today's fitted two-dot NMI lag (T-lines).
    4. Interrupt polling at the end of each instruction's second-to-last cycle. OAM DMA would get its
       halt and alignment cycles.
  - **What it needs in the proofs.**
    - `tick` becomes a loop over bus cycles with the PPU and APU caught up before each access.
    - Each opcode's implementation must be shown to issue its spec's access sequence. The existing
      per-opcode results (registers, flags, memory) could be kept if the spec defines `step` as the
      fold of its cycles and a lemma relates the two.
    - New mutants for access offsets and cycle order.
  - **Estimated cost.**
    - 1 to 2 days of agent time: spec about 4-6 h, code and proofs about 8-12 h (Phase 1's whole CPU
      took 68 min and Phase 3's PPU and timing 3 h 51 min, but this touches all 236 defined opcodes and
      every proof about `tick`).
    - Then the full reruns: mutants, blargg, the Mesen and Nestopia comparisons, the three
      certificates, and a new retime of Dash Galaxy, whose DG1 edits may change or disappear.
    - Replay would be slower; my estimate is 1.5-3×, from the per-access PPU catch-up.
    - The human review grows by a rewrite of the T-section.
    - It would not remove the dependence on hardware alignment. It would make that dependence an
      explicit, reviewable parameter instead of a fitted constant.
- **cpu_timing_test6** differs from Mesen in 34 of 600 frames ($0010). Unexplained.
- **Nestopia fits no single power-on position.**
- **blargg failures:** listed in [Independent evidence](#independent-evidence). The causes are T-G,
  T-H, sub-cycle interrupt timing, the APU length counter and DMC, open bus, and the sprite overflow timing and its hardware bug.
- **The bus log is not a per-cycle trace.** It has no opcode or operand fetches and no DMA reads, and
  it cannot be compared with Mesen (no trace interface in its libretro core).
- **Parallel mutant workers** gave no speed-up on the shared machine.
- **The Thwaite predicate** (level 1 survived) holds even without firing; a score predicate is stronger.
- **Power-on state** is fitted to one emulator (RP8). Hardware varies: palette and alignment.
- **The dot fast-forward gave only about 15%**, because jumps stay short while rendering.
- **Not attempted yet:** audio. Unofficial opcodes: the 85 stable ones are done (2026-12-19); the 20 unstable ones stay undefined.
- **The spec review has not started.** Every "proved" above means "proved against an unreviewed spec".
