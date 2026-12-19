# blargg's CPU test ROMs on the proved NES (2026-12-19)

Run with `tools/blargg.sh` (raw output: `blargg.txt`). Each ROM was parsed with the proved iNES
parser, started with `power_on`, run with the proved `run` on the NES bus ($2002 reading $80, the Phase 2
PPU stand-in), and, when it asked for the console Reset button ($6000 = $81), given the proved `reset`
entry about 2 million instructions later. Results come from the ROM's own report at $6000/$6004.
The ROMs come from https://github.com/christopherpow/nes-test-roms (a mirror of blargg's releases); no
licence is stated in their readmes, so they are used locally only and never committed.

**Summary:** 12 passed; 8 stopped at their first unofficial opcode after every official opcode of
their group had been checked without a failure; 13 failed or did not finish, each for want of
hardware that Phase 2 leaves out or abstracts (none points at the CPU spec); 6 rejected by the parser.
No spec defect found.

| ROM | Result | Why |
|---|---|---|
| instr_test-v5 01-basics | **passed** | |
| instr_test-v5 02-implied … 09-ind_y | **official opcodes passed**, then stopped at the first unofficial opcode ($1A, $EB, $04, $14, $0C, $1C, $03, $13) | Each source lists its official opcodes first and its unofficial ones after; each run stopped exactly at the first unofficial entry, and the ROM prints each failing opcode as soon as it is checked: none was printed. 8 + 11 + 21 + 18 + 21 + 24 + 8 + 8 = 119 official opcode tests. |
| instr_test-v5 10-branches, 11-stack, 12-jmp_jsr, 13-rts, 14-rti, 15-brk, 16-special | **passed** | |
| instr_test-v5 official_only | rejected: mapper 1 (MMC1) | Only NROM is supported. |
| instr_misc 01-abs_x_wrap, 02-branch_wrap | **passed** | |
| instr_misc 03-dummy_reads | failed #2 | Needs $2002's read side effect (the PPU abstraction has none) and dummy reads (not modeled, review-queue choice 2). |
| instr_misc 04-dummy_reads_apu | failed #2, lists 32 indexed opcodes | Detects the dummy read of indexed modes through $4015's read side effect: needs the APU and dummy reads, both out of Phase 2's model. |
| instr_timing 1-instr_timing, 2-branch_timing | failed | Times instructions with the APU length counter; the APU is an abstraction. |
| cpu_interrupts_v2 1-4 | failed | Need APU IRQs, NMI from the PPU and DMA; interrupts are not taken between instructions yet. |
| cpu_interrupts_v2 5-branch_delays_irq | did not finish in 50 M instructions | Waits for an IRQ that never comes. |
| cpu_exec_space apu | failed #2 | Executes code in $4000-$40FF and relies on open-bus values there; open bus is not modeled (reads give 0), and code in register space is outside review-queue choice 1. |
| cpu_exec_space ppuio | failed #2 | Needs PPU memory through $2007. |
| cpu_dummy_writes oam, ppumem | failed #2 | Need PPU OAM/VRAM and the RMW double write (not modeled). |
| cpu_reset ram_after_reset, registers | **passed** (one Reset each) | Independent check of the reset entry: S − 3, I set, A/X/Y and RAM kept. |
| cpu_dummy_reads | rejected: mapper 3 (CNROM) | |
| branch_timing_tests 1-3, cpu_timing_test6 | rejected: 0 CHR units (CHR RAM) | CHR RAM is not accepted; these also time against the PPU's NMI. |

Not a negative control: these ROMs were not run against a deliberately broken CPU. The mutants
cover that for the proofs; nestest and Dormann's control (the decimal trap) show the harnesses detect
failures.
