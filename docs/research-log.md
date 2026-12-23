# Research log

## 2026-12-19 — Phase 0 begins

- Confirmed that upstream Rattle exists and pinned it (`RATTLE_COMMIT`). Read its README, guide,
  threat model, bootstrap documentation and both agent skills. Findings are in `docs/toolchain.md`.
- The Rust nightly that AnTT pins and its musl target install cleanly.
- **The compiler bootstrap has not been run.** Upstream's script deletes all stages on start, so
  `tools/bootstrap-resumable.sh` was written to run the same steps with per-stage markers. It is
  itself untested.
- The development container has 4 cores and 16 GiB; upstream asks for 32 GiB and reports four to six
  hours on 12 cores. Whether the bootstrap fits is unknown.
- Wrote the Phase 0 probe crate (`phase0/`) from upstream's documented syntax. Unchecked.
- Wrote `spec/opcodes.csv` and `tools/check_opcodes.py`. The check recomputes 107 of the 151 opcodes
  from the aaabbbcc encoding pattern and the cycle counts of reads, stores and read-modify-writes
  from their addressing modes. It passes, and it rejects a deliberately wrong row.
- Effort so far: no proofs attempted, so no proof cost to report.

## 2026-12-19 — Compiler bootstrapped, probe crate proved

- Fetched the pinned upstream (`tools/fetch-rattle.sh`, 1.0 GB). Installed Bazelisk v1.25.0 as a user
  binary (`~/.local/bin/bazel`, no sudo; the release publishes no checksum, so its sha256 `fd8fdff4…`
  was only recorded). The AnTT nightly and its musl target installed through rustup.
- Host this time: 16 shared cores, 23 GiB, AVX2, WSL2. Ran `tools/bootstrap-resumable.sh` with
  `JOBS=3 OMP_NUM_THREADS=4 CARGO_BUILD_JOBS=4` and a watchdog that would have stopped it below 2 GiB
  available. It **passed on the first run**: 4 h 43 min wall time, stages 4 and 5 byte for byte equal,
  largest process 7.3 GiB, lowest available memory 12.8 GiB. So upstream's 32 GiB is not needed at this
  parallelism. Stage 1 took 3 h 27 min of it. Numbers in `docs/toolchain.md`, logs in `results/phase0/`.
- `tools/bootstrap-resumable.sh` worked as written. Changed it so that rebuilding a stage drops the
  markers of every later stage (they would otherwise be stale), and documented how to limit its
  parallelism. Its resume path was not exercised, since nothing stopped the run.
- `echo hello | bazel run //tests/programs/cat` in the upstream folder verified and printed `hello`.
- `bazel build //phase0` **exited with 0 on the first attempt**, unchanged from the earlier session:
  the default tactic (`auto`) closes every goal of `add8`, `carry8` and `ram_read`, including the
  bounds goal of the indexed read, with no handwritten proof and no axioms. 302 s from clean, nearly all
  of it checking the standard library.
- Since a pass on the first try can mean weak contracts, broke each body on purpose
  (`tools/phase0-mutants.sh`). All four mutants are refused with open goals, and the checker prints
  counterexamples: dropping the carry in `add8` fails at a = 255, b = 0, carry = true; `> 256` in
  `carry8` fails at the same values; `% 1024` in `ram_read` leaves `returns` open; `% 4096` leaves
  `in_bounds-ram : (address % 4096) < 2048` open. Logs kept as regression artifacts.
- Effort: no proof was written by hand, so the proof cost of the probe is zero lines. The bootstrap is
  a one-time cost of about five hours on this machine.
- Next: the backend recheck with AnTT alone, then the first real specification: the 2A03 register
  state and one instruction family, to measure proof cost on a non-trivial function.

## 2026-12-19 (later) — Backend recheck; first CPU family proved end to end

- **Recheck with AnTT alone.** Upstream's `bootstrap/recheck/recheck.sh` rechecked `cat` and the
  bootstrap backend compiled it: "meets claims/cat.antt", 2 min 49 s, largest process 3.7 GiB. The
  first attempt stopped silently: upstream's `caches.sh` runs `ls -d .../compiler/*logic` under
  `set -e`, and that folder exists only when the compiler was built. `tools/recheck-program.sh` lists
  the caches without that step. Rechecking the compiler itself needs 33 GB by upstream's account and
  was not attempted. Our crates cannot be rechecked yet: recheck needs a program with a claim.
- **Phase 1 started: the load/transfer family.** `spec/` is now the crate `hardware`, with only AnTT
  specs: CPU state and flags, memory reads, the nine operand-reading addressing modes, LDA/LDX/LDY,
  the six transfers, and decode/step from a table rendered from `spec/opcodes.csv`. `core/` is the
  crate `nes`, whose `Cpu` has a `Model` equal to the spec's record, so each contract is literally
  `cpu.new ≡ spec cpu.old memory.now`. 24 opcode functions and a 256-arm `step` are proved, with the
  default tactic and no handwritten proof.
- Three increments, each committed: transfers (about 10 min, 2 failed builds), modes and loads (about
  10 min, 1), decode and step (about 8 min, 3). Every failure was syntax, an import or a missing
  fact, never a wrong spec; each is in `results/phase1/attempts.md`. 24 mutants, all refused.
  `//core:nes_test` runs the compiled step on a five-instruction program.
- The 256-arm dispatch, the main scaling risk named in Phase 0, proved in seconds when each arm ends
  in `return`.
- All spec items are listed in `docs/review-queue.md` and **await human review**. Choices made
  without review: plain memory with no read side effects (the bus is Phase 2), no B flag in the
  state, cycles per instruction only, and a `cycles < 2^63` requirement on the implementation.
- Next: the store family (STA/STX/STY), which needs memory writes in the spec's step, then ADC/SBC
  and compares.

## 2026-12-19 (later still) — All 151 documented opcodes proved; nestest agrees

- **Families, each its own commit:** stores (13 opcodes), ADC/SBC (16), compares and logic (40),
  shifts/rotates/INC/DEC/register steps (32), flag ops/NOP/branches/JMP (18), stack/JSR/RTS/BRK/RTI
  (8). `core::step` is now proved against `spec`'s `step` for all 151 documented opcodes. Each family
  took about 4 to 10 minutes of wall clock and 6 to 7 s per build.
- **First handwritten proofs.** The default tactic does not see through bit tricks. ADC's overflow
  `((A^R)&(M^R)&0x80) != 0`, BIT's `& 0x40`/`& 0x80`, the shift carries and ROL/ROR's OR with the old
  carry needed short proofs in `core/proofs/Lib.antt`, about 60 lines in all. They are built from
  upstream's `test_bit` lemmas: bit 7 of a byte is `leb 128`, and an OR with a bit that is clear is
  addition. The status byte and PLP/RTI avoid bit operations (sums, and `p / 2^k % 2`) and needed
  nothing by hand. Branch offsets, page-cross cycles and JMP (ind)'s page wrap closed by the tactic.
- **Mutants:** 81 in all (76 before the interrupt entries), every one refused, and all rerun on the final code; those that hit a handwritten proof fail in that proof,
  which `tools/mutants.sh` now counts as a refusal.
- **Run-time tests** found two mistakes, both in the tests: the unknown-opcode test used $00, which is
  now BRK, and a PHP test forgot that `reset()` sets I. No spec change.
- **Independent check: nestest.** `harness/nestest/` is an unproved `rattle_binary` that loads
  nestest.nes, starts at $C000 with S=$FD, P=$24, 7 cycles (as nestest.log does), and prints the
  state before every instruction from the proved `step`. `tools/nestest.py` compares it with
  nestest.log. **Result on the first run:** all 5,004 states agree, which covers the log's 5,003
  official instructions, and nestest's own error bytes $02 and $03 are 0. The trace stops at line
  5,004's unofficial NOP $04, which `step` refuses as designed. The log's opcodes agree with
  `spec/opcodes.csv` on mnemonic, size and cycle range for the 149 official opcodes it executes; BRK
  and CLI never run there. No spec defect found. Fixture sources and sha256 are in
  `docs/toolchain.md`; the files are gitignored.
- **What nestest does not check:** BRK, CLI, interrupts, read side effects, and any instruction
  whose results agree on nestest's inputs but not on others. The proof covers the last for every
  input, but only against our spec, which still awaits human review.
- Next: the NMI, IRQ and reset entries (`Stack.entered` already gives the push sequence), then
  decide with the lead whether unofficial opcodes belong in Phase 1.
- **Later:** the NMI, IRQ and reset entries are proved (`core::nmi`, `irq`, `reset`, reusing BRK's
  push sequence), with 5 mutants refused and a run-time test. When the CPU takes them is left to the
  bus work in Phase 2.
- **Correction:** an earlier note and the first report to the lead gave 104 mutants; the count is 81
  (the per-family numbers were added up wrongly). Rerunning every list on the final code found one
  stale mutant: `undefined-claims-known` edited the $00 arm, which is now BRK. It now edits $02 and is
  refused.

## 2026-12-19 — Phase 1 exit

- **Scope decision (lead):** stop at the 151 documented opcodes; PROPOSAL makes undocumented opcodes a
  later milestone. The matrix marks them out of scope, and the nestest run ending at log line 5004
  (the undocumented NOP $04) is the expected boundary.
- **Second reference check: Klaus Dormann's 6502 functional test** (GPL-3.0, so redistributable, but
  kept in gitignored fixtures like nestest). The prebuilt image has decimal tests enabled. They come
  last, after test $29: the `sed` at $336D starts them. `harness/binary/` runs the unmodified image
  from $0400 on the proved `step`. 26,764,007 instructions (84 M cycles, 0.2 s) reach $336D with
  test_case = $2A, so tests $01 to $29 all passed in sequence; any failure would have trapped on a
  `bne *`. As a control, running on toward the success trap stops at $3477, the first decimal ADC
  check, as it must on a CPU without BCD. Reassembling with `disable_decimal = 1` would have meant
  running the repository's Windows assembler; not done. The interrupt test needs a feedback I/O port
  for IRQ/NMI and was not run; the entries are covered by proofs, mutants and a direct test instead.
- **Direct tests for what nestest skips:** BRK/RTI (`stack_and_calls`), NMI/IRQ/reset
  (`interrupts_and_reset`), CLI and the other flag ops (`flag_instructions`). 11 run-time tests.
- **Phase 1 totals:** about 68 minutes of wall clock (09:21 to 10:29 UTC); 12 refused or failing
  attempts, none a spec defect; 62 handwritten proof lines; 81 mutants, all refused. PROPOSAL's
  Phase 1 boxes are ticked, each with its caveat; the largest is that the spec was written by the same
  agent as the implementation and is unreviewed.
- Next: Phase 2. First write down the memory-model change (plain 64 KiB to a bus with side effects)
  in the review queue, then build on it while the Phase 1 proofs and the nestest comparison keep
  passing.

## 2026-12-19 — Phase 2 begins: cartridge, then the memory model

- **iNES parsing** (`spec/specs/Cartridge.antt`, `core::parse`): NROM only, with ten explicit
  rejection reasons in a fixed order. The implementation keeps the image as a `Vec<u8>`, and its
  `Cartridge` and `Rejection` types are modeled as the spec's, variant for variant. Proved by the
  default tactic, 9 mutants refused, every rejection tested.
- **Memory model change**, written into the review queue first. `Memory` is now a data type whose
  only variant so far is `flat`, Phase 1's 64 KiB. `byte_at` reads without effects, `write` goes
  through the bus, and `touch` applies a read's side effect at each read instruction's data address
  (the generated `step` arms compute the address, run the instruction, then touch). On flat memory
  touch does nothing, so Phase 1's meaning is unchanged. That was checked, not assumed: all proofs
  pass, all 90 mutants are refused again (six edits updated to the new code shape), nestest still
  agrees on all 5,004 states, and Dormann's binary tests still pass.
- Lesson: `tools/mutants.sh` edits sources in place, so two runs must never overlap. One overlapping
  rerun was discarded and redone sequentially.
- Two mutants that drop or misdirect `touch` are equivalent on flat memory. They are held back until
  the NES bus variant exists, where they must be refused.
- **NES bus** (`spec/specs/Bus.antt`, `core/src/bus.rt`): `Memory` gains the `nes` variant. It has
  2 KiB RAM mirrored to $1FFF, PRG from $8000 with 16 KiB images mirrored, writes to ROM ignored, the
  controller ports with strobe and serial shifting, and PPU and APU registers as marked abstractions
  (stored, no effects; $2002 gives a host-set status). `Cartridge` now carries a size invariant, so
  the implementation's PRG reads are in bounds. Everything, `step` over the bus included, closed with
  the default tactic. 9 bus mutants refused, and the three `touch` mutants held back earlier are now
  refused too. Tests cover the mirrors and a strobe and eight controller reads through the CPU.
  **nestest on the NES bus**, with the ROM loaded by the proved parser: all 5,004 states agree. Flat
  memory still agrees, and Dormann still passes.
- **Power-on and bounded execution** (`spec/specs/System.antt`, `core/src/system.rt`): `power_on`
  gives nestest's starting state from the reset vector. `run n` executes at most n instructions and
  reports an early stop. The first loop in the project needed an invariant (`core/proofs/Invariants.antt`):
  the whole run equals the part done so far followed by the run of what is left, and the cycle
  counter stays below 2^63 for the steps left. To state the second part, `step` now also ensures that
  one instruction adds at most 7 cycles; the tactic proved that over all 151 arms at once. The
  invariant's goals closed by the default tactic. 6 mutants refused.
- **Trace export** (`harness/nes`, unproved glue): loads an iNES image with the proved parser (and
  prints the rejection reason otherwise; Dormann's raw image is refused as "not an iNES file"), powers
  on, and runs a bounded number of instructions on the NES bus. It prints the CPU state per
  instruction, PPU/APU register writes that change the stored value, and the RAM at the end.
  nestest's normal reset path spins on `BIT $2002 / BPL` unless `$2002` gives $80, which shows the
  PPU abstraction's limit. With $80 and A+Start held, 100,000 instructions give byte-identical traces
  on two runs.
- **Phase 2 status:** four of the five PROPOSAL boxes are done. The fifth, traces, is partial: there
  is no full ordered bus-access trace, which belongs with Phase 3's cycle-level bus. Exit criterion:
  nestest, a redistributable NROM test ROM, runs on the NES bus with reproducible state transitions,
  and its automation path matches nestest.log. About 51 minutes so far; 8 refused builds; 13
  handwritten lines.
- **PRG RAM** at $6000-$7FFF (lead's decision, so ROMs that report there can run): spec first, then
  proof, 3 mutants refused, test extended.
- **blargg's CPU test ROMs**, a third independent check (`results/phase2/blargg.md`). 39 ROMs were
  fetched from a mirror; no licence is stated, so they stay local. Results:
  - 12 pass: instr_test 01 and 10-16, instr_misc 01-02, and both cpu_reset ROMs. The cpu_reset ROMs
    pass after one press of the proved reset entry, which checks it independently.
  - instr_test 02-09 pass all 119 of their official-opcode checks before stopping at their first
    unofficial opcode, as designed. This was confirmed from the sources: official entries come first,
    and failures print as they are found.
  - 13 fail or hang for want of the PPU, APU, interrupts, dummy accesses or open bus.
  - 6 are rejected by the parser (MMC1, CNROM, CHR RAM).
  - No spec defect. The first reset attempt pressed the button too soon after the ROM's request, and
    the ROM asked again. Waiting about 2 million instructions, as the ROM's message asks, fixed it.

## 2026-12-19 — Phase 3 increment 1: PPU registers and memory

- The user approved Phase 3. The spec came first: `spec/specs/Ppu.antt` replaces the Phase 2 PPU
  abstraction, and its claims went into the review queue (P1-P16, choices P-A..P-E) before any code.
- `core/src/ppu.rt` is written in the spec's arithmetic (/, %, *), not bit operations. The default
  tactic proved every function with no handwritten lines. One open goal, a palette byte plus latch
  bits that could overflow a u8, was closed by reading the palette mod 64 in the spec. Writes already
  stored entries mod 64, so the meaning did not change.
- Kept passing: the Phase 1/2 proofs, the 15 earlier tests (16 with `ppu_registers`), nestest on flat
  memory and on the bus (5,004 states), Dormann, and all 12 passing blargg ROMs. 129 of 129 mutants
  refused on the final code.
- blargg moved forward: instr_misc 03 and cpu_exec_space_ppuio now pass their $2002/$2007 checks and
  fail later on dummy reads. The cpu_dummy_writes ROMs now get far enough to reach an unofficial
  opcode ($0F), so they are out of scope.
- Until increment 2, the blargg runner sets vblank once every 29,781 CPU cycles as an unproved
  stand-in (review queue P-E).

## 2026-12-19 — Phase 3 increment 2: system timing

- The spec came first again: `Timing.antt` and the review queue T1-T9 and T-A..T-F, all before the
  implementation. The system step `tick` keeps the Phases 1-2 `step` unchanged. It runs the PPU up to
  the instruction's data access, placed after (base cycles − 1) CPU cycles from a table generated
  from `opcodes.csv`. Then it runs the instruction and the rest of its cycles, then OAM DMA, then an
  NMI sampled at the access. This is the smallest change that gives per-bus-cycle placement of PPU
  register accesses. Page-cross and branch cycles come after the access (T-A).
- Proof: every function is proved. `dots` and `dma_copy` had to be `unfoldable`, because the tactic
  unrolled them over concrete counts. Their loops need two invariants, four defining-equation
  lemmas and four one-line answers: 39 handwritten lines. `dot_step`'s counters needed a struct
  invariant (scanline < 262, dot < 341).
- blargg ppu_vbl_nmi: on the first run 6 of 10 passed, including vblank set and clear timing to a
  single PPU clock. 05, 06 and 08 showed the NMI 2 PPU clocks early against the readme's tables. The
  final rule is that the NMI output stays low for the first two dots of vblank. It comes from those
  tables, not from NESdev, and is marked so in the review queue (T4). With it, 9 of 10 pass.
  10-even_odd_timing still fails #3. The odd-frame skip is decided at one dot, and the test shows
  hardware is asymmetric around that dot. Logged as a possible defect (T-G), not patched.
- A compiled test met the $2002 race: a `BIT $2002; BPL` loop whose read landed exactly on the dot
  before vblank missed that frame, as on hardware. The test now checks both phases.
- Kept passing: Phase 1/2 proofs, nestest flat and bus, Dormann, and the 12 earlier blargg ROMs (21
  pass now).

## 2026-12-19 — Phase 3 increment 3: rendering (first frame)

- Spec first: `Render.antt` and review lines RN1-RN12 and choices R-A..R-E, committed before the
  implementation. Each visible line is drawn whole at its dot 1, from v and fine X as they are then.
  The two-tile prefetch shows up as a −2 on coarse X. Background, sprites (8 per line in OAM order,
  8x16, flips, priority), sprite 0 hit at its dot, overflow without the hardware bug, and the scroll
  updates of v while rendering. The frame buffer holds NES colours 0-63.
- Proof: everything is proved. Three new loops (pixels in a line, the OAM scan per pixel, the overflow
  count) need invariants, six defining-equation lemmas and eight answers. With the `dot_step` split
  into `rendered` and `dot_core`, that is 86 handwritten lines. The incremental rebuild of `//core:nes`
  is 12.7 s (10.5 s before), so the per-dot step and rendering loops have not made proof time a
  problem.
- First rendered frames: blargg ROMs print their results on screen. `blargg_run ROM LIMIT FRAME.ppm`
  writes the proved PPU's frame buffer (display palette in the glue). instr_test 01 shows
  "01-basics / Passed"; 10-even_odd_timing shows its failure text. PNGs are in `results/phase3/frames/`.
  The text sits at the bottom of the screen. That fits a console that scrolls up, but I could not
  check it against a reference emulator: none is installed system-wide, and the Python packages
  on this machine are downloaded binaries, which the rules say not to run.
- blargg with rendering on: the same 21 ROMs pass and the rest fail as before
  (`results/phase3/blargg-increment3.txt`).

## 2026-12-19 — Phase 3 increment 4: CHR RAM, screen-reporting test ROMs, two spec defects

- CHR RAM (CHR units 0, 8 KiB held in the PPU) went into the spec and the review queue (R5, R-F)
  before the code. It made 27 more blargg ROMs runnable: vbl_nmi_timing, sprite_hit_tests,
  sprite_overflow_tests, branch_timing_tests, cpu_timing_test6. They report only on screen, so
  `tools/blargg-screen.sh` saves the proved PPU's frame for each and I read the results from the
  frames (contact sheets in `results/phase3/frames/`).
- **Defect 1 (mine, in `Timing.antt`).** Sprite 0 hit was set at dot 0 of every visible line,
  because `hit_dot = 0` meant "no hit" and also matched dot 0. sprite_hit_tests 01 #4 ("should miss
  when background rendering is off") found it. Fixed by requiring 0 < hit_dot; all 11 sprite_hit
  ROMs pass.
- **Defect 2 (mine, in `Render.antt`).** Overflow counted the sprites drawn on line s; hardware sets
  it during the evaluation on line s, which looks for the sprites drawn on s + 1, at a dot that
  depends on how many sprites it has looked at. sprite_overflow 2 #5 (Y = 239) and 3 #5 (too late)
  found it. Fixed from NESdev's evaluation cycle description: the flag is set at dot 129 + 2·(n − 8)
  for the ninth sprite in range at OAM index n. 2 now passes; 3 passes checks 2-11 and fails #12,
  most likely because of the hardware search bug that the model leaves out (R-C), as 4.Obscure does.
  Both defects passed the proof and the mutants: the code matched a wrong spec. Only the test ROMs
  caught them, which is the case for independent checks.
- Results: 25 of 27 screen ROMs pass, including all 7 vbl_nmi_timing (with even_odd_frames, while
  ppu_vbl_nmi 10 still fails #3, T-G) and blargg's 16-second 6502 timing test. With the 21 earlier
  ROMs that report at $6000, that makes 46 blargg ROMs passing.
- Proof: CHR RAM made `put`'s goal too big for the default tactic. Splitting out `pixel_of` and
  `hit_of`, whose contracts name the spec's `pixel_index` and `hit_at`, closed it. The new
  evaluation loop needed an invariant, 2 lemmas and 3 answers.

## 2026-12-19 — Dummy accesses

- Spec first (D1-D3, D-A..D-C): an indexed read (abs,X, abs,Y, (zp),Y) that crosses a page reads the
  uncorrected address first; indexed stores and abs,X read-modify-writes always read first; read-modify-
  writes write the old value back before the new one. Only the memory side changes, so nestest,
  Dormann and every CPU result are as before.
- The first version took the instruction's value from memory before the extra read (D-B, to keep
  proofs unchanged). instr_misc 03 showed that wrong: LDA $20F2,X must see vblank already cleared by
  the extra read of $2002. Changed so that the instruction runs on memory as the extra read left it
  (operand bytes are re-read too, which differs from hardware only for code in register space). With
  it instr_misc 03 passes; the 22 other passing $6000 ROMs and the 25 screen ROMs are unchanged
  (screen contact sheets pixel-identical).
- Proof cost: none beyond the default tactic; 0 handwritten lines.
- Still no ordered bus-access trace: the accesses are now in the right order inside the proved
  `step`, but nothing records them for export. That would need a log in the spec's memory model or a
  trusted instrumented copy; left open.

## 2026-12-19 — Reference cores (Mesen, Nestopia) and Phase 4's first certificate

- Reference comparison (`results/phase3/refcompare.md`):
  - The user's libretro cores ran read-only from a ctypes harness (`tools/refcompare.py`); our frames
    came from `harness/frames`.
  - On every ROM the model passes, the last 10 frames match both cores with 0 differing pixels.
  - Every ROM whose picture differs is one we already fail for a known reason. sprite_overflow 3 and 4
    now differ against both cores by the same pixels, which supports the R-C explanation.
  - New finding: blargg's shell times the first vblank after power-on. Both cores give a value 11 loop
    steps (about 200 cycles) away from ours. Starting our PPU at scanline 241-261 instead of 0 comes
    within one step. So the cores start the PPU near vblank; P-D starts it at line 0. Hardware varies.
    Logged, not patched.
  - Harness notes: Mesen crashes unless `retro_init` comes before the callbacks other than the
    environment. Core option requests are answered "not set" with the value pointer cleared.
- Phase 4:
  - No prebuilt NROM homebrew game with a confirmed permissive licence was found, and no 6502
    assembler is installed. So I wrote one (`tools/asm6502.py`, opcodes from `spec/opcodes.csv`) and a
    tiny MIT maze game (`homebrew/maze`). A BFS finds the winning trace.
  - Spec first: `Replay.antt` (RP1-RP5, queued before use).
  - Then `replay.rt`, proved sound in 5 refused attempts: missing `mod` line, declaration order,
    invariants, `unfolding` lemmas, and one goal over grind's step limit. That last one was closed by
    moving the trace lookup into a function with its own contract (code only).
  - The certificate checks VALID in 7.2 s; damaged variants are INVALID.
  - Process slip: while the mutant run was editing `replay.rt` in place, I built a harness that depends
    on `//core:nes`, which AGENTS.md forbids. The mutant verdicts come from separate builds, but I
    reran the whole list afterwards with nothing else running: 12 of 12 refused. The first run is kept
    as `mutants-replay-first.txt`.

## 2026-12-19 — Phase 5: two optimizations under the same spec

- Profiled without a profiler (none installed) by varying the workload:
  - the CPU alone: 8 ns an instruction;
  - rendering off: 20 ns a PPU dot;
  - background only: almost free;
  - sprites: about half of all time, from scanning 64 OAM entries for every pixel.
- **Step 1, O3:** `o3 = True` builds ("under the same theorem"), 1.7× faster, no proof work.
- **Step 2, sprite scan:** each pixel's scan starts at the line's first sprite in range.
  - The fact "for every x, the scan from 0 equals the scan from `first`" is proved once per line and
    passed down as a `requires`.
  - This needed the project's first induction lemmas: drawing a pixel, or a line so far, leaves every
    scan unchanged. The default tactic proved even the quantified `ensures` and init goals; two answers
    were needed.
  - Another 2×, so the certificate replay is 3.5× faster overall. Output byte-identical.
- The render mutant rerun found one **equivalent mutant**: stopping the search at entry 63 is still
  correct. It was replaced, and recorded as such rather than as a weak contract.
- Proof checking time unchanged at about 12.7 s.

## 2026-12-19 — Bus access log (the open Phase 2/3 trace box), and parallel mutant runs

- Spec first (BL1, queued before code):
  - Two Bus fields: `logging` and `log`. `bus_touch` and `bus_write` append an entry, before their
    effect, while logging is on: PPU position, kind, address, value.
  - With logging off every definition means what it did; with it on, only `log` differs.
- Proved on the first build with no new proof lines, about 10 min against a 90-minute box. The new
  fields are never read by the other definitions.
- The export (`nes_trace … log`) is deterministic. With the log lines removed, its output is identical
  to a run with logging off.
- All reference results are unchanged: nestest, Dormann, 22 blargg $6000 ROMs with the same instruction
  counts, 27 screen PNGs, the Maze certificate.
- Limits, stated where the boxes are ticked: it logs the accesses the model has, not every 6502 cycle
  (no opcode or operand fetches, no DMA reads, no CPU cycle field).
- Mesen's libretro core exposes no trace interface, so the access order was not compared with it.
- Mutant reruns:
  - `tools/mutants-parallel.sh` runs lists in parallel, each worker in its own rsync'd copy of the tree
    with its own Bazel output base and a shared disk cache.
  - A fresh copy builds cold in 391 s, mostly re-checking Rattle's libraries; later copies fill from
    the disk cache.
  - From now on: during an increment, only the changed files' lists are rerun; the full rerun happens
    at each phase exit and before any report with a total.

## 2026-12-19 — RP8: power-on PPU position fitted to Mesen (user decision)

- **Method.** Each core's CPU RAM was dumped after every frame on seven ROMs. Our start line, dot and
  frame cut were then searched so that RAM is equal at the **same frame number from frame 0**.
- **Mesen** fits exactly at scanline 0, dot 28 (or 61, 94, 127: an 11-cycle period), with frames
  ending at scanline 240. It matches every frame of six ROMs, including Maze. Its source agrees (reset
  to line −1 dot 340, then 8 reset cycles with the PPU clocked).
- **Nestopia** fits no single position, even with frame shifts; its differences are mostly in the
  stack page. It is still closer to the new state than to the old one at equal frame numbers.
- **RP7's inference was wrong.** It read the shell byte's offset as a start near vblank; the offset
  came from the dot and the frame cut.
- **NESdev** ("top of the picture") supports Mesen's line 0.
- **Carry-through cost was small.**
  - The proof changed only a literal and a goal name.
  - One unit test (a hand-computed vblank race) counted from dot 0 and was made independent of the
    power-on dot.
  - No blargg ROM changed result; all 27 screen PNGs are identical.
  - Maze's certificate holds unchanged (same trace, same 1,216 frames).

## 2026-12-19 — Third-party certificate: Thwaite

- cc65 V2.19 and pinobatch's Thwaite (GPL-3.0, NROM-256) were built from source. A fresh clone gives
  the same ROM sha256.
- Frame by frame with input over 5,300 frames:
  - Mesen agrees on RAM in 5,299 frames (stack page left out) and on the picture in 5,294.
  - Nestopia agrees on RAM in 5,296.
- **What the game found** (logged TG1-TG3, none changed):
  - **TG1:** an NMI taken one instruction earlier than Mesen at frame 6. No start dot and no
    NMI-lag/access-placement variant fits Thwaite and blargg's NMI tests together: 9 proved variants
    tried, each breaking ppu_vbl_nmi 05, 06 or 08. A model limit (whole dots, accesses at the start of
    the cycle).
  - **TG2:** the power-on palette (zero in our model, a table in Mesen).
  - **TG3:** the frame cut at an instruction boundary.
- **Certificate:** `gameHour` = 1 after 3,428 frames (level 1 survived), from scripted play.
  - Tamper tests as for Maze.
  - Finding: the predicate also holds without firing, so a score predicate is the stronger statement.

## 2026-12-19 — Unofficial opcodes (stable ones)

- **Spec:** `spec/opcodes-unofficial.csv` (85 opcodes) and `spec/specs/Unofficial.antt`, from NESdev
  "CPU unofficial opcodes", "Programming with unofficial opcodes" and the two text references kept in
  fixtures (`6502_cpu.txt`, `undocumented_opcodes.txt`). Queue U1-U9. Honest note: these lines were
  written during the first builds, not before them; nothing else was built on them before they were
  queued.
- **Left undefined:** the 12 JAMs and $8B (XAA), $AB (LXA), $93/$9F (SHA/AHX), $9B (TAS), $9C (SHY),
  $9E (SHX), $BB (LAS): their results depend on analogue effects or the chip, and the documentation
  does not state them firmly. The step stops on them as on any unknown opcode.
- **Implementation:** generated (`tools/gen_unofficial.py`, 61 functions). Proved at the fourth build
  with no new handwritten proof lines.
- **Evidence:**
  - The whole nestest log now agrees: 8,991 of 8,991 states.
  - blargg instr_test 02, 04, 05, 06, 08, 09 and cpu_dummy_writes (oam, ppumem) now pass. 03 and 07
    stop at $AB and $9C.
  - Our MIT ROM `homebrew/unoffcheck` runs ANC, ALR, ARR and AXS over every operand, A and carry:
    the final RAM is identical on Mesen and Nestopia at every offset.
  - Every other check is unchanged: the screen ROMs' 27 frames are byte-identical, and the Maze and
    Thwaite traces are byte-identical.
- **Mutants:** 25 written (21 in `core/mutants-unofficial.txt`, 4 appended to `mutants-step.txt`).
  Not yet run: the worker tree is busy with the full rerun. They will be reported separately.

## 2026-12-19 — Rechecking the replay verifier with AnTT alone

- **Program:** the replay verifier, packaged as a program (`harness/check`, `nes_check`). It reads a
  packed certificate on stdin and exits 0 only if `Replay.valid` holds for those bytes.
  - Spec and claim in `harness/check/specs` and `claim/`; queue RC1, written before its build.
  - Proved at build 13, after 12 failed builds (imports, `replicate` unfolding, reserved word `data`,
    explicit implicits).
- **Guarantee:** the claim record did not match the compiler's `main-guarantee` by `refl` (builds 14
  and 15). Reading the contracts cache showed why: the compiler wraps the record in
  `apart_from_reports` and sets `may_panic = true`. Build 16 proved.
- **Recheck:** `tools/recheck-check.sh` ran upstream's `recheck.sh` on our caches. Result:
  "nes_check-rechecked meets claims/nes_check.antt".
  - Cost: 9 min 1 s wall, 941 s user CPU, peak RSS 3.5 GB (`cat`: 2:49, 3.9 GB).
- **Testing the rechecked binary:** same verdicts as the Bazel build, about 17 times slower.
  - Maze: exit 0 in 104 s (Bazel build 6 s).
  - Maze one frame short: exit 1.
  - Maze with the wrong value: exit 1.
  - Truncated input: exit 2.
  - Thwaite: exit 0 in 427 s (Bazel build 22 s); one frame short: exit 1.
- **Trusted base:** the bootstrapped compiler and Bazel drop out of a `nes_check-rechecked` verdict.
  AnTT, the logic, the x86/Linux model and the claim (with our unreviewed spec) stay. Details in
  `docs/toolchain.md`.

## 2026-12-19 — CNROM (mapper 3) and the palette decision

- **TG2b (user decision):** palette RAM starts as Mesen2's power-on table. Both certificates hold
  unchanged. Thwaite's first frames now match Mesen's picture.
- **CNROM:** spec first (queue R6), proved at the first build.
  - Bus conflicts are modelled as AND, as NESdev states for the original board. iNES 1.0 has no
    submapper to say otherwise.
  - Power-on bank 0 is a modelling choice: NESdev does not state it.
  - blargg's cpu_dummy_reads is a CNROM ROM. Rejected until now, it now runs and passes, with pictures
    identical to Mesen and Nestopia.
  - NROM results are unchanged.

## 2026-12-20 — Certificate for the user's Dash Galaxy TAS

- **Movie on QuickNES:** played through our own ctypes harness, the user's v7 completes the game
  (Game_Completed at frame 23604).
- **Movie on our model and Mesen:** both start one frame later than QuickNES and miss the alternating
  Start presses. One inserted frame at power-on fixes floors 1-6.
- **Divergence at floor 6:** a level load ends one frame later on our model than on Mesen and
  QuickNES.
  - The new `nes_frames … trace` mode showed the cause: the load's vblank-wait `LDA $2002` reads one
    dot before vblank, so by T5 the flag is not set that frame.
  - This is TG1's access-placement limit, logged as DG1.
  - Ruled out: the frame IRQ (I is set during the load), $4015, DMA and NMI.
  - Nestopia shares our outcome; Mesen and QuickNES share theirs.
- **Retiming:** `tools/retime.py` needed 3 edits, each inserting one frame (boot, DG1 twice), to stay in
  sync with QuickNES for all 24,000 frames.
- **Certificate:** Game_Completed = 1 after 23,608 frames, VALID in 169 s.
  - Mesen also completes the game on the retimed trace.
  - What it establishes, and what not, is in `docs/dash-galaxy.md`.

## 2026-12-20 01:30 UTC — in flight

- Dash Galaxy is committed: the certificate, the tamper checks and DG1.
- Now: the per-edit retime report in `docs/dash-galaxy.md`, the README and RESULTS rows, then the APU
  frame-counter IRQ (spec first, queued), then the "sub-cycle timing" open item in RESULTS.md.
- No background jobs. The worker tree is idle; its last run is in `results/phase6/mutants/`.

## 2026-12-20 01:45 UTC — in flight: APU frame-counter IRQ

- Queue AF1-AF5 written before any code.
- Next: the spec in `Bus.antt` and `Timing.antt`, then the code in `bus.rt` and `timing.rt`.
- If this turn is cut off: the uncommitted spec and code edits are this step. Check them with
  `git diff`, and only build on them after `bazel build //core:nes` passes.
- 02:05 UTC: the frame IRQ is proved (`results/phase6/irq-build4.txt`; builds 1-3 failed on syntax and
  a requires bound). Uncommitted until the regression checks pass; their logs go to
  `results/phase6/irq/`.
- 02:30 UTC: apu_test 4 and 6 rejected the first timing. Revised to three set cycles with delays 2/3
  fitted to them; build 5 proved, and apu_test 3, 4 and 6 pass. Next: the full reruns (logs in
  `results/phase6/irq/`), then the commit.
- 03:05 UTC: the reruns are done. blargg changes: cpu_interrupts_v2 1 now passes, 5 fails instead of
  hitting the limit, and instr_misc 04 gets further (it stops at unofficial $9C). apu_test 3, 4 and 6
  pass. All three certificates are VALID with the same earliest frames. The Thwaite comparison is
  unchanged. Dash Galaxy's RAM is identical in all 24,100 frames, because I is never clear there (the
  earlier claim that it was is corrected in `docs/dash-galaxy.md`).
- In flight: the partial mutant run (25 new mutants, `results/phase6/irq/mutants-run.txt`) and the
  Dash Galaxy tamper run (`results/phase6/irq/tamper-dg.txt`).
- 03:50 UTC: the frame IRQ is committed (467a733) and the sub-cycle entry is in RESULTS (92a3e7c). The
  25 new mutants were all refused, and the Dash Galaxy tamper verdicts are unchanged. Nothing is in
  flight. Next: a full rerun of all 295 mutants at the next phase-style exit. Item 4 stays on hold.
- 02:37 UTC: in flight: full rerun of all 295 mutants at 0361430, one worker (`results/results-md/full3/`). Next: README rows, then the UxROM/AxROM/11/79/71 queue entries.
- 02:48 UTC: R7 mappers proved (build 5, `results/phase6/map-build*.txt`) and unit test discrete_mappers passes; uncommitted until the regression reruns pass (`results/phase6/mappers/`). The full mutant run is still in flight.
- 03:31 UTC: survey tooling committed. In flight: controller-1 survey (`results/phase6/survey/run-p1.log`) and the full mutant rerun. Next: queue pad 2 for Replay (12 of the movies press controller 2 for their debug codes).
- 03:50 UTC: RP9 (pad 2) proved and committed. The survey now retimes against QuickNES with zeroed RAM (QuickNES fills RAM with a pattern, so games that don't clear it never match exactly); restarted in `results/phase6/survey/run-p1.log`. Due: the nes_check recheck.

2026-12-20 04:10 UTC (rattletoads): in flight. (1) Full mutant rerun (results/results-md/full3/, worker w0); 6 lists done, all refused. (2) Survey list-p1 (run-p1.log), then list-p2 is queued by a scratch waiter script (run-p2.log). After both finish: tools/survey-end.sh GAME CORE for every game (end-screen lines in each run.txt), then docs/tas-survey.md. Findings so far: shockwave syncs unmodified to its ending; Crystal Mines ends the same on ours and Mesen but not on QuickNES (QuickNES-specific); Hollywood Squares needs QuickNES's power-on RAM (with zeroed RAM it desyncs on QuickNES too).

2026-12-20 04:20 UTC (rattletoads): wording (user decision via the lead). Objectives 3 and 4 are now
"proof of glitch reachability" (intentional video game glitch detection) and "proof of glitch
absence"; README objectives 3-4, the unified-framework table, Research scope and the glitches section
use game-glitch words (glitch, unintended game state, reachable by controller input, glitch-free).
Same meaning; a rename, not a scope change. The earlier "item 4" in this log is this objective; it is
approved to resume after the survey write-up: an MIT homebrew with a planted glitch, a RAM predicate
for the glitched state, a replay certificate reaching it, then one glitch-absence property (or a
write-up of why it is out of reach). Also approved: the sub-cycle timing model.
06:22 (rattletoads): R8 MMC1 queued (spec next). BTTF survey run in background (results/phase6/survey/run-p3.log, final.log).
06:27 (rattletoads): R8 MMC1 pushed (be3a80c); mutants running (results/phase6/r8/mutants), MMC1 survey running (run-mmc1.log, list-mmc1.txt).
07:53 (rattletoads): G1 reachability certificate VALID (7db5bb2); glitch absence for warp-fixed assessed as out of reach now, plan written (results/phase6/g1/absence.md); MMC1 survey on superman-anypercent; Barbie cert tamper checks running.
09:17 (rattletoads): MMC1 and MMC3 surveyed (docs/tas-survey.md section); certificates Predator, Palamedes, Barbie, Rocky and Bullwinkle, Wacky Races; G.I. Joe 2 still running; next: goal bytes for Shingen, Motor City, Terminator, Last Ninja, then fidelity (the 14 D movies).
09:31 (rattletoads): SC1 code proved (build3 exit 0), uncommitted; checks running in background (results/phase6/sc1/: blargg, screen, nestest, dormann, certs).
10:06 (rattletoads): SC1 committed (proved, 12 mutants refused, checks unchanged); D-game splits unmoved. Next: what differs at the D games' first splits (interrupt entry timing).
10:15 (rattletoads): nes_check AnTT recheck running at 2e8f032 -> results/phase6/sc1/recheck-nes_check.txt; Nestopia (zeroed RAM) differs from both ours and Mesen by frame 3-25 in the D games, so it is no tie-breaker without retiming.
10:18 (rattletoads): nes_check recheck at 2e8f032 (MMC1, MMC3, RP10, SC1 included) passed: 'nes_check-rechecked meets claims/nes_check.antt', 2:53 wall.
10:49 (rattletoads): SC2 (DMA parity) proved + nes_test pass, uncommitted; checks and mutants running (results/phase6/sc2/). Hollywood Squares cert expected INVALID (reissue needed).
12:08 (rattletoads): SC2 + RP11 committed (proved first build; 109 mutants refused; 15 certificates VALID, Hollywood Squares reissued with dma_parity quicknes). Next: SC3 (Mesen's taken-branch NMI poll) queue entry, then RP12 (input visible from scanline 241).

13:25 UTC (rattletoads): handover. The lead stopped the previous agent's session; a new agent took over at cee26b7. RP11 marked provisional (shape declined by the lead: emulator-named, DMA-only, can disagree with the $4017 parity from the same APU clock phase), so the headline is 14 certificates + 1 provisional (Hollywood Squares). SC3, RP11b, RP12 and SC4 held pending the user's decision on reference-core profiles; their code is on the local branch profiles-wip (never pushed) and in scratch result files under ~/big/rattletoads. Next: docs/profiles-proposal.md with arbitration evidence (Mesen2 source, blargg cpu_interrupts_v2 / ppu_vbl_nmi / sprite-hit under both rules, NESdev text).
14:00 UTC (rattletoads): docs/profiles-proposal.md written (lead's item 2), evidence in results/phase6/profiles/. Arbitration: SC3 (Mesen's branch NMI poll) and SC4 (clear dot 0) change no blargg result or screen. NESdev and blargg's cpu_interrupts_v2 readme ("The same occurs for NMI") label SC3 emulator-specific. SC4 is undetermined (NESdev says dot 1). One APU phase bit flipping DMA parity and the $4017 delay together passes every blargg ROM and makes Hollywood Squares VALID (scratch), so RP11's need is a hardware power-on parameter. End screens: Little Ninja Brothers, Flintstones 2 and The Immortal end on QuickNES's screen on main (certificate candidates). Godzilla and Kid Niki reach the ending only with the Mesen rules. Next: item 3 (DMC), queue entry first.
14:42 UTC (rattletoads): DMC (DM1-DM7) proved at build 4. 51 mutants refused. apu_test 7 and 8 now pass, and every other blargg result, nestest, Dormann and all 15 certificates are unchanged. The Immortal now matches Mesen2 for its whole movie (it split at 200) and ends on Mesen's screen, not QuickNES's. Muppet Adventure re-measure running. results/phase6/dmc/.
15:00 UTC (rattletoads): OF1 queue entry (odd-frame skip ignores a $2001 write landing on the skip dot; scratch scan: D=1 is the only delay passing all ten ppu_vbl_nmi tests). Code next, after the scratch regression run.
15:45 UTC (rattletoads): queue item T-G2 renamed OF1 (TG2/TG2b already name the palette entries; my checks had overwritten committed results/phase6/tg2 files, restored from git). OF1 proved at build 1; results in results/phase6/oddframe/.
15:48 UTC (rattletoads): OF1 proved at build 1; 10 mutants refused; ppu_vbl_nmi 10 passes (all ten); everything else unchanged, all 15 certificates VALID. Peter Pan's early split was the DMC's (51 -> 266 at 7af22b3); OF1 leaves its first 1,000 frames unchanged. Next: owed items (mmc3 tests, Reset queue entry, full mutant rerun, nes_check recheck).
15:49 UTC (rattletoads): blargg MMC3 tests run (results/phase6/mmc3/). mmc3_irq_tests rejected by the parser (16 KiB PRG, by design). mmc3_test/mmc3_test_2: all fail; 1, 2, 3 and 5 by design (no A12 clocks from $2006/$2007, R9 M3-b), 6 is revision A/MMC6. 4-scanline_timing #2 is not explained yet.
15:51 UTC (rattletoads): queue RS1-RS5 (console Reset in replays). It changes the certificate claim, so I am waiting for the lead's reply before any code. The full mutant rerun on b6ca5b9 is running with one worker.
15:58 UTC (rattletoads): MMC3 4-scanline_timing traced in a scratch tree. Clocks at dots 263/327 plus (261, 7) with the background at $1000 pass all 13 subtests; MMC3 certificates stay VALID. Queue MM1 written; waiting for the lead's reply.
16:03 UTC (rattletoads): Peter Pan's first bus difference from Mesen2 (frame 58, a controller read at scanline 240) is RP12's input-poll convention, not a model defect. Added to profiles-proposal.md.
16:10 UTC (rattletoads): Muppet Adventure's lasting split (frame 18,171) is not RP12 (it strobes the pads at scanline 3 and in vblank). It is not traced: Mesen2's --testRunner exits 255 after about 100 s, before frame 18,160 (44 s reaches frame 5,000). It needs a save-state start or a longer runner; parked.
16:11 UTC (rattletoads): the lead's approvals arrived (apu_phase, named profiles (user decision, option A), Reset, MM1, A12 clocks from $2006/$2007, LNB/Flintstones 2 certificates). Queue AP1 written (supersedes RP11). Code waits for the full mutant rerun on b6ca5b9 to finish.
17:15 UTC (rattletoads): correction: Godzilla (dam12) does not reach its goal (planet $158 = 1) on Mesen2 itself, so 'matches Mesen RAM to the end' did not mean valid under the profile. Against QuickNES (retimed) it splits near frame 2,000 under every flag tried. Untraced QuickNES difference; reported to the lead.
17:34 UTC (rattletoads): Superman any% also fails on Mesen2 itself (chapter $5B4 stays 0; QuickNES reaches 4). The mesen-2.1.1 profile would certify none of our movies. Godzilla's first game-state difference from QuickNES is $18C at frame 1,759. Asked the lead whether to land the profile code or trace QuickNES first.
17:58 UTC (rattletoads): the times on the 14:00-17:34 lines above were corrected to the commit times. They had been written as estimates and ran up to four hours fast; the same fix was made in the queue headers for RS, MM1, PR, AP1 and RS4b.
18:45 UTC (rattletoads): AP1 on main: apu_phase 0|1 replaces RP11's dma_parity line. Proved; 4 mutants refused; all checks unchanged; Hollywood Squares VALID with apu_phase 1, so 15 certificates verify and none is provisional. Next: Reset (RS1-RS5, proved in scratch) with the Jungle Book certificate; Zombie Nation and the profile code are waiting on the lead.
19:47 UTC (rattletoads): Reset (RS1-RS5, RS1b, RS4b) on main: proved; 25 mutants refused; blargg cpu_reset 2/2 and apu_reset 4015_cleared and irq_flag_cleared pass; other checks and the 15 certificates unchanged; Jungle Book certified (16 certificates). Zombie Nation does not sync (the $2002 vblank race in its reset loop depends on where a press lands inside a frame): left to the lead. Next: rerun the stale mutants from the full rerun, then MM1 and the $2006 A12 clocks.
20:25 UTC (rattletoads): MM1 (test-pinned dots 263/327 plus the (261,7) pre-render clock), MM2 ($2006/$2007 A12 rises outside rendering) and MM3 (16 KiB MMC3 PRG) on main. Proved at the first build; 21 mutants refused (one equivalent mutant replaced). blargg mmc3_test and mmc3_test_2 1-5 now pass, and mmc3_irq_tests pass except revision A. Flintstones 2 certified (17 certificates). Little Ninja Brothers is not certifiable: ours and Mesen never take the title Start. Full mutant rerun finished: 454/454 refused.
20:29 UTC (rattletoads): nes_check rechecked with AnTT alone at 94b0d6a (Reset, AP1, MM1-MM3 in): meets its claim, 3:35, 3.3 GB (results/phase6/recheck-nes_check-head.txt). Godzilla against QuickNES: $18C's frame-1,759 difference is the same values one frame apart (sampling within the frame). The first lasting differences are the sprite buffer $027D-$0283 at about 2,046 and Rng_Value $0020 at 2,051. QuickNES's life drain from 2,333 (Godzilla hit) never happens on ours. Tracing it needs instruction-level output from QuickNES; on hold until the lead decides on profiles.
20:30 UTC (rattletoads): endings check for the profile candidates. Vice (debug, 19 frames): on ours (main) and on Mesen2, Scene $92 stops at $15 and the ending is never reached; QuickNES reaches the credits ($11) at 1,810. Robin Hood, Punisher and G.I. Joe 2 end on screens different from QuickNES's while matching Mesen, so like Godzilla, Superman and Vice, Mesen2 does not play them through. No current movie is certifiable under mesen-2.1.1.
21:09 UTC (rattletoads): QuickNES traced from source (libretro QuickNES_Core 26bb785, the user's core's version, rebuilt with an event and instruction trace hook; RAM equals the user's core byte for byte). Godzilla: the main loop runs asynchronously to the NMI, so game logic depends on the main thread's cycle position at each NMI. NMI times agree within ±5 cycles, but the interrupted PC differs from frame 2,001 (QuickNES powers on in vblank, fixed 513-cycle OAM DMA, instruction-boundary NMI). At 2,026 the NMI lands inside an MMC1 serial write and at 2,045 inside the controller read, and from 2,046 the RNG differs. Kid Niki: an inc-RNG idle loop counts leftover cycles, and the counts differ by 1-2 per frame from the start. A 513-cycle-DMA scratch variant makes Godzilla worse (split 2,021). No clean single rule, so both are recorded as "needs re-sync on an accurate core (TAS-side work)" (results/phase6/quicknes/). NesHawk-made movies: Bartman, Back to the Future and Roger Rabbit any% each first leave Mesen on the SC3 case (NMI during a taken branch: frames 6, 8 and 30). With SC3 on in scratch, Roger Rabbit any% equals Mesen to the end (Mesen doesn't reach GameWon either), and Bartman (711) and Back to the Future (507) then need APU length counters ($4015 read-modify-write): LC1 queued, not started. Profiles PR1-PR5 status line added (off main until a certificate needs one; code saved on local branch profiles-wip-2). Next: the goal-reached table (running).
21:46 UTC (rattletoads): LC1 (APU length counters) on main: proved; 27 mutants refused; apu_test 1/2/5 and apu_reset len_ctrs_enabled/works_immediately now pass, instr_timing 2 passes; everything else and the 17 certificates unchanged (results/phase6/lc1/). SC3 evidence: NesHawk delays NMI after a taken branch like NESdev and blargg's note; only Mesen2 does not, so SC3 stays a Mesen2-only flag (lead). cpu_interrupts_v2 2-5: our IRQ sample is a cycle late (IP1) and hijacking is missing (IH1); both approved. Next: IP1 with MMC3 back to dots 260/324, then IH1, then the goal table.
22:33 UTC (rattletoads): IP1 on main: the IRQ line is sampled one CPU cycle before the access point (NESdev: end of the second-to-last cycle); cpu_interrupts_v2 4 and 5 pass; MMC3 back at NESdev's dots 260/324, pre-render (261, 4) stays test-pinned; 15 mutants refused; 17 certificates VALID (results/phase6/ip1/). Next: IH1 (hijacking, prototype in scratch), then the goal table.
23:28 UTC (rattletoads): IH1 on main: interrupt hijacking (BRK and the IRQ sequence take $FFFA when an NMI is pending after cycle 4; BRK does not poll at its end); cpu_interrupts_v2 1-5 all pass; 13 mutants refused; 17 certificates VALID (results/phase6/ih1/). Goal table restarted on the IH1 binary. Next: goal table, survey corrections, item-4 report.
2026-12-21 07:27 UTC (rattletoads): goal table (docs/tas-survey.md, results/phase6/goals/): of 63 surveyed movies 54 have a labelled goal byte; 24 reach it on main (22 QuickNES-made, 2 NesHawk-made), 30 do not (26 and 4). Ten more certificates VALID, endings checked by eye: 27 in all, 22 of the 24 certified. Bartman and Back to the Future miss their goals on main and in scratch with SC3+LC1+IP1+IH1 (Mesen misses Bartman's too). Lost about 7 hours to a wait loop that matched its own command line. Next: tamper checks of the ten; Trolls in Crazyland (PAL movie on the NTSC model) waits for the lead.
2026-12-21 07:44 UTC (rattletoads): correction to the goal table: 23 of 54, not 24. G.I. Joe 2's byte fires falsely; main is on the mission map at its movie's end. Resets are now replayed by goalrun.py: Jungle Book reaches its goal at 3,325 (as certified), Zombie Nation does not (19 or 20 of 25 Resets counted). The ten new certificates' goal bytes hold at no earlier frame.
2026-12-21 07:47 UTC (rattletoads): user redirect via the lead: build up the proved core; certificate-making stops, the 27 stay as a regression check. Retimed certificates are now said to verify the retimed inputs, not the original movies. Next: ranked list of core gaps to the lead, then SO1 (sprite overflow's diagonal search).
2026-12-21 08:37 UTC (rattletoads): SO1 on main: after eight sprites the overflow search reads OAM diagonally (NESdev "PPU sprite evaluation"). Proved; 7 new and 4 existing mutants refused; sprite_overflow_tests 1-5 pass (3 and 4 failed before); 46 of 57 blargg and 27 certificates unchanged. PW1 (frame counter at power-on and Reset) proved in scratch, port next. Item 5 (rest of the APU) deferred by the lead: the CPU cannot read that state. Design for one step per CPU cycle in docs/cycle-step-design.md, awaiting the lead's reply.
2026-12-21 09:21 UTC (rattletoads): PW1 on main: at power-on and Reset the APU frame counter starts as if $4017 had been written 10 CPU cycles before the first instruction (NESdev). Proved; 9 new and 2 rewritten mutants refused; all six apu_reset ROMs pass (4017_timing and 4017_written failed before); 57 + 27 blargg verdicts, nestest and Dormann unchanged; 27 certificates VALID. Mutant runner: an edit that does not apply, or of which one command does nothing, exits 3 and is counted apart. The flat-memory gate for the cycle bodies is proved in scratch. Next: RR1-RR5, then stages 0 and 1 of the cycle step.
2026-12-21 09:30 UTC (rattletoads): RR1-RR5 on main: PPU registers during rendering (NESdev). Proved; 16 mutants refused; every earlier check and the 27 certificates unchanged; no test ROM checks these rules. 9 stale mutants rewritten and refused: all 582 apply, each refused when last run. Next: stages 0 and 1 of the cycle step (proved in scratch, with the flat-memory gate).
2026-12-21 10:13 UTC (rattletoads): stages 0 and 1 of the cycle step on main (CY1-CY6): every instruction, BRK and the interrupt entries as bus cycles, unused by tick. Proved, and equal to the old step on flat memory for all 256 opcodes; 39 new mutants and the 83 of the restated rules refused; the replay binary is unchanged. Next: the scratch report on the switch (CS1-CS4) to the lead; no switch before the reply.
2026-12-21 10:51 UTC (rattletoads): the switch (CS1-CS4) on main: `tick` runs instructions as bus cycles; the old step's code is removed and `execute` stays as a reference spec for the flat-memory theorem. Proved. blargg cpu_exec_space ppuio now passes (47 of 57); all other verdicts, 27 pictures, nestest, Dormann and the 27 certificates unchanged on main's own binary. 78 new mutants refused, 138 for removed code retired; 561 on main, all apply. nes_check rechecked with AnTT alone (6 min 11 s, 3.0 GB). Next: the full mutant rerun on this commit, then stage 3 (open bus, OB1-OB5, approved).
2026-12-21 12:01 UTC (rattletoads): open bus (OB1-OB5) on main: undriven addresses, $4015 bit 5 and the NES-001 controller ports' bits 7-5 read the last byte on the CPU's data bus. Proved with no handwritten proof; 12 new and 3 rewritten mutants refused; blargg cpu_exec_space apu now passes (48 of 57); everything else and the 27 certificates unchanged. No ROM here settles whether writes set the byte. 573 mutants on main, all apply. Running: the full mutant rerun of ea625fb (561). Next: the stage 4 queue entry (DMA by cycle), which waits for the lead's reply before any code.
2026-12-21 12:03 UTC (rattletoads): stage 4 (DMA by cycle) queue entry DA1-DA9 written, no code; it waits for the lead's reply. Running: the full mutant rerun of ea625fb, and a scratch run with OAM DMA's length taken from the APU phase alone (DA1).
2026-12-21 13:07 UTC (rattletoads): GE1 on main: grayscale and the three emphasis bits reach the picture (NESdev "PPU registers"); a frame entry is colour + 64 x emphasis. Proved; 4 new and 2 rewritten mutants refused; no ROM here checks it; every blargg verdict, 27 pictures, nestest, Dormann and the 27 certificates unchanged. 576 mutants on main, all apply. In scratch: DA1, LC2/LC3 (blargg's 2005 APU ROMs 11 of 11, main 9) and DMA by cycle (proved; report to the lead before main). Next: DA1.
2026-12-21 14:10 UTC (rattletoads): DA1 on main: OAM DMA's alignment follows the APU's half-cycle bit; `dma_alt` is gone, so the start state has one alignment bit (claim-shape change, for human review). Proved; 10 mutants refused; every check and the 27 certificates unchanged. 573 mutants on main, all apply. In scratch: LC2/LC3 (running its full checks); DMA by cycle (4b: 25 of 27 certificates VALID, Championship Pool and Palamedes lose a button bit to the DMC's documented read conflict, decision after 4c); 4c (DA8) proved. Next: LC2/LC3 on main.
2026-12-21 14:20 UTC (rattletoads): full mutant rerun of ea625fb finished (3 h 10 min, one worker): 560 of 561 refused by a proof, none accepted. dmc-bus-status-missing had not compiled since LC1, so it had tested nothing; rewritten, and refused at ea625fb and with LC2/LC3.
2026-12-21 14:32 UTC (rattletoads): LC2 and LC3 on main (test-pinned, from the readme of blargg's 2005 APU tests): a half-frame clock in the cycle of a length-counter write comes before the write. Proved with no handwritten proof; 10 new and 4 rewritten mutants refused; blargg_apu_2005.07.30, now in the regular set, 11 of 11 (9 before); every other check and the 27 certificates unchanged. 583 mutants on main, all apply. Next: the scratch report on 4b and 4c (DMA by cycle and the 2A03 registers during DMA) to the lead; DM8 (DMC timer on every second cycle) queued.
2026-12-21 15:54 UTC (rattletoads): DMA cycle by cycle (4b: DA2-DA7) and the 2A03's registers during DMA (4c: DA8) on main. Proved; 161 mutants in the 12 lists they touch refused on this code, 620 on main, all apply. dma_2007_read, dma_4016_read and both sprdma_and_dmc_dma ROMs pass (all failed before; 7 ROMs added to the regular lists); double_2007_read still fails (open gap). Championship Pool and Palamedes retired by the lead's decision: a DMC fetch lands on a controller read, under either apu_phase; the other 25 certificates VALID. nes_frames' trace now stops at 100 MB. In scratch, proved: DM8 (the DMC timer's half, approved) and DA9 (the aborted DMA). Next: DM8, then DA9.
2026-12-21 15:56 UTC (rattletoads): DM8 on main: the DMC timer's clocks end a get cycle for either apu_phase (an inference from NESdev's DMA and APU DMC pages; the start value stays unspecified). Proved; 5 mutants refused; 625 on main, all apply; 25 certificates VALID; blargg binary unchanged. Next: DA9 (proved in scratch, full checks running).
2026-12-21 16:19 UTC (rattletoads): DA9 on main: the aborted DMA of an RP2A03 from before the 1990 change (NESdev "DMA", "Bugs"); the later chips' unexpected DMA is left out. Proved with no handwritten lines; 12 mutants refused; NESdev's two examples are unit tests; no test ROM here checks it; every other check and the 25 certificates unchanged. 637 mutants on main, all apply. DMA by cycle (stage 4) is finished. Next: stage 5, rendering dot by dot, with MM4 (MMC3's A12 filter): queue entry first.
2026-12-21 16:20 UTC (rattletoads): stage 5 (rendering inside a line, RD1-RD9) proposed in docs/review-queue.md; waits for the lead's review. Nothing built.
2026-12-21 16:34 UTC (rattletoads): stage 5.1 on main, used by nothing: the background fetch latches (RD1), with the first lemmas of the gate against render_line. Proved; 13 mutants refused; replay, blargg and frames binaries byte-identical. 650 mutants on main, all apply. scanline.nes (writes inside a line) shows errors in all three areas on main: a target for 5.5. Next: 5.2, shift registers and priming.
2026-12-21 16:44 UTC (rattletoads): stage 5.2 on main, used by nothing: the background shift registers (RD2) and the background half of priming, proved. 9 mutants and 4 joint faults refused; binaries byte-identical. 659 mutants on main, all apply. Next: 5.3, background pixels: 256 dots from primed registers give bg_index for every x.
2026-12-21 16:55 UTC (rattletoads): stage 5.3 on main, used by nothing: the background pixel (RD3) and the idle colour (RD4). The gate's background half is proved: from primed registers the pipeline gives render_line's bg_index at every x. 9 mutants and 3 joint faults refused; binaries byte-identical. 668 mutants on main, all apply. Next: 5.4, sprite evaluation and units: the first eight in range on line s - 1 are the sprites sprite_scan uses on line s.
2026-12-21 17:24 UTC (rattletoads): stage 5.4, first half, on main, used by nothing: sprite evaluation dot by dot (RD5). Gate proved: it leaves the sprites render_line finds on the next line, and overflow rises at the same dot. 13 mutants and 5 joint faults refused; binaries byte-identical. 681 mutants on main, all apply. sprite_hit_tests_2005 accept the hit at x + 1 to x + 4. Next: sprite units (RD6), then the address bus (RD7).
2026-12-21 17:44 UTC (rattletoads): stage 5.4, second half, on main, used by nothing: sprite units, mixer and hit (RD6). Gate proved: they give render_line's sprite result at every x, and none on line 0. 22 mutants and 7 joint faults refused; binaries byte-identical. 703 mutants on main, all apply. Hit at x + 2 in scratch: 25 of 25 certificates VALID. Next: address bus (RD7), then the switch in scratch (5.5).
2026-12-21 18:21 UTC (rattletoads): stage 5.5, the switch, IN SCRATCH ONLY (~/.cache/rattletoads-scratch/sw): lines drawn dot by dot from the pipeline (Drawing.antt, drawing.rt), all of //core, //harness and //spec proved, 32 unit tests. With an unproved first version: 25 of 25 certificates VALID, 59 blargg verdicts and 43 pictures as on main, and the scanline, full_palette and midscanline ROMs now draw correctly. Replay about 1.45 times main's time; nes_check 4:05, 3.0 GB. Numbers in results/phase6/pipeline/switch-scratch.txt. Next: tie the PPU's own dots to the gate's lemmas (Line and Priming over Timing.dots), rerun every check on the proved build, the remaining variants (C2-C8), the Mesen comparison, mutants; then ask the lead before main.
2026-12-21 18:35 UTC (rattletoads): stage 5.5 in scratch: the gate is proved over the PPU's own dots (core/proofs/QuietLine.antt) for lines 1 to 239. quiet-line: after a visible line with rendering on, OAMADDR 0 and nothing written, the first n dots of the next line leave the picture of render_line's draw and its hit dot + 1; quiet-next carries the property on; line-overflow gives the overflow dot. 3 faults made in spec and code together refused. Left: line 0 from the pre-render line, the status flags on their dots, a line with rendering off; then the rerun on the proved build (running: 59 blargg verdicts same so far), mutants, variants C2-C8, Mesen. Backup: ~/big/rattletoads/stage55-sw-gate.tgz.
2026-12-21 21:05 UTC (rattletoads): stage 5.5 complete in scratch (p3), not on main: gate proved for all visible lines incl. line 0, the hit and overflow flags and rendering off; render_line kept as spec reference only, its code and 47 mutants retired; 139 drawing mutants each refused when last run; 59/59 verdicts, 43/43 pictures, 25/25 certificates as main; nes_check AnTT-alone 3:18, 3.6 GB. Variants: C4 (000, 001) and C5 pinned by tests; C3, C7, C8, C4 for 005/006 unsettled; Mesen does not settle them (results/phase6/pipeline/switch-scratch.txt). Next: the lead's go for main.
2026-12-22 02:48 UTC (rattletoads): stage 5.6 on main: MMC3 clocked by the real A12 line through the M2 filter (Address.antt, RD7, RD8 = MM4); MM1 (fixed dots and the test-pinned pre-render clock) and MM2 retired; mmc3_test(_2) 1-5 pass without them. Rerun on main's binary: 59/59 verdicts, 43/43 pictures, mmc3_irq 6/6, 25/25 certificates, nestest, Dormann, 32 tests; 22 a12 mutants refused; nes_check rechecked (6:01, 3.5 GB). Test-pinned: address one dot before its fetch. Unsettled, NESdev's value taken: M2 position (follows the CPU-to-dot alignment), idle address dot 0 vs 340, filter 3 vs 4. Battletoads (U): 4267M plays through on BizHawk 2.4.2 NesHawk; ours first differs at frame 155 (NesHawk enters the NMI one instruction later); two approximations of NesHawk's timing did not reproduce its run, so the full set of differences is not known; no core change. Next: NesHawk test-ROM verification, mutant rerun total, README drafts.
2026-12-22 03:36 UTC (rattletoads): NesHawk check: a first BizHawk 2.4.2 batch had run QuickNES (BizHawk's default NES core), not NesHawk, and its seven ppu_vbl_nmi/cpu_interrupts_v2 failures were QuickNES's; with NesHawk set all 15 singles pass. The driver now asserts the core used. Frame-155 case (NMI after an instruction whose first cycle starts on dot 2 of line 241): Mesen2 2.1.1 agrees with ours (94 of 95 cases in Battletoads attract mode), NesHawk 2.4.2 takes it one instruction later; unsettled (docs/emulator-disagreements.md).
2026-12-22 06:20 UTC (rattletoads): AccuracyCoin added as a regular check (tools/accuracycoin.sh, ROM gitignored, sha256 and upstream commit recorded). Baseline on 245daa3: 114 pass, 25 fail, 8 skipped (undefined opcodes) of 147 scored tests. Next: batch A (the 8 unstable opcodes), queue entry first.
2026-12-22 14:41 UTC (rattletoads): batch A merged (b955e8f): the eight unstable opcodes, spec first and proved; checks rerun on main's own binary agree with scratch (AccuracyCoin 123 of 147 raw beside the 114 baseline, "DMA + $2002 Read" counted as an open gap; blargg 59/59, 43 screen, nestest, Dormann, 25 certificates, 29 of 29 new mutants refused). LXA $FF pinned by blargg 03-immediate, ANE $FF a modelling choice. Mutant rerun on 422b02b: 684 of 684 refused. Next: batch B (sprite evaluation and OAM), queue entry first.
2026-12-22 14:44 UTC (rattletoads): emulator comparison, docs part: section 5 of docs/emulator-disagreements.md, 114 test ROMs by rule with sources and an evidence class per cell (S, N, F), 8 cores including Mesen2 2.1.1 (headless testRunner, Lua); AccuracyCoin per page with our baseline beside the post-batch-A run; fairness note. Readers and builders in tools/disagree/, outputs in results/disagreements/. README part waits for the lead.
2026-12-22 14:47 UTC (rattletoads): front end landed (harness/play, tools/play.py; unproved I/O glue, no check uses it). Headless test on main: 2,800 Battletoads frames through the viewer, last picture identical to nes_frames; 60 fps at this load. README launch notes; matrix row.
2026-12-22 14:49 UTC (rattletoads): RESULTS speed corrected: about 120 frames a second of CPU time since stage 5.5 (W2 25.5 s on e7983f3), not the Phase 5 figure of 610.
2026-12-22 14:50 UTC (rattletoads): docs/release-1.0.md, the checklist for calling the core 1.0 (evidence per check with its last commit, known gaps including the AccuracyCoin work list, weak spots, review order).
2026-12-22 14:51 UTC (rattletoads): README section 'How does it compare with other emulators?' (approved with the lead's edits): AccuracyCoin totals per core with our 114 baseline beside the current 123, the rule table, fairness note, what a failure means, date and commit.
2026-12-22 15:06 UTC (rattletoads): batch B queue entry (OM1, EV1-EV8, OS1-OS4, OR1, OW1, SU1-SU2, RT1, start values SB1-SB4) and batch E (E1, replaces C5), approved by the lead with changes, before code. accuracycoin.py: Misaligned OAM2 codes mapped to the ROM's numbering (checked in the asm).
2026-12-22 (rattletoads, scratch, not on main): batch B step 1, OM1 and OW1, spec first and proved: bits 2-4 of an attribute byte are dropped on the store ($2004 and OAM DMA), not on the read; a $2004 write while rendering sets OAMADDR = (OAMADDR + 4) AND $FC (replaces RR2's increment). 15 new mutants and the rewritten `oam-attribute-unmasked` refused. AccuracyCoin, blargg (59 and 43 screen, pictures byte-identical), nestest, Dormann unchanged; 25 certificates VALID. No visible change yet: Address $2004 code A is reached only after steps 3-4.
2026-12-22 (rattletoads, scratch, not on main): batch B step 2, SU1 and SU2 (start value SB4), spec first and proved: the sprite units' counters count in F-blank on dots 1-256 of visible lines, each unit is counting or halted, dot 339 sets them counting only with rendering on; halted at power-on, unchanged at Reset. The gate now starts each line from the units dot 339 left (counting). 22 new mutants refused. AccuracyCoin 124 of 147: Stale BG Shift Registers passes, Stale Sprite Shift Regs moves from code 2 to code 3 (traced: needs the $2001 delay, RT1). blargg 59 and 43 screen (pictures byte-identical), nestest, Dormann unchanged; 25 certificates VALID.
2026-12-22 19:05 UTC (rattletoads): batch B steps 1-2 on main (3afcef4, 8daf68b); rerun on main's binary equals scratch: AccuracyCoin 124 of 147 raw (Stale BG passes; Stale Sprite code 2 to 3, waits for RT1), blargg/screen/nestest/Dormann unchanged, 25 certificates VALID. Stale mutant patterns fixed: mutants-units (4, broken by step 2's pub fn slot_address; rerun 22 of 22 refused) and mutants-pipeline (5, stale since d0badb6's pub fns; rerun running).
2026-12-22 20:40 UTC (rattletoads): mutants-pipeline: 5 patterns stale since d0badb6 (stage 5.6 made tile_address, attribute_address, pattern_address pub) fixed; 31 of 31 refused. No published total counted them (the last full rerun, 422b02b, predates d0badb6). From now on mutant runs only in a copy of the tree, and --check over every list before each push. Stale Sprite Shift Regs code 3 attributed to the $2001 delay (RT1) in the queue; SU1 not confirmed by it yet.
2026-12-22 (rattletoads, scratch, not on main): batch B step 3, EV1-EV8 and OR1 for dots 65-256 (start value SB3), spec first and proved: the evaluation walks OAM with OAMADDR itself (a misaligned start reads tile, attribute and X as Y; AccuracyCoin's (+4) AND $FC, X compare and no-carry diagonal from OAMADDR's m), reads on after the overflow flag and after all 64 objects, reads secondary OAM on even dots once writes are disabled, and $2004 on dots 65-256 returns that OAM buffer; OAMADDR is left where the evaluation stopped if rendering goes off mid-line (EV8). The gate's statements (`evaluated-line`, `chosen-line`, `overflow-line`, the line gate) re-proved unchanged for OAMADDR 0 at dot 65. 139 mutants run (39 new), all refused. AccuracyCoin 126 of 147: Arbitrary Sprite zero and Misaligned OAM behavior pass, Address $2004 behavior moves from code 8 to 9. blargg 59 and 43 screen (pictures byte-identical), nestest, Dormann unchanged; all 25 certificates VALID.
2026-12-22 01:40 UTC (rattletoads): batch B step 3 on main (2416173); main's binary equals scratch: AccuracyCoin 126 of 147 raw, blargg/screen/nestest/Dormann unchanged, 25 certificates VALID. Stopped here at the user's request; resume note in docs/release-1.0.md section 0.
