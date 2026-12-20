# APU frame-counter IRQ (queue AF1-AF5): checks, 2026-12-20

Spec: `Bus.antt` (`frame_write`, $4015 bit 6 and clear-on-read), `Timing.antt` (`apu_run`,
`frame_next`, `irq_line`, `with_irq`, `polled_i`, step 7 of `tick`), `Stack.antt` (`irq_entry`). Code:
`core/src/bus.rt`, `core/src/timing.rt`, `core/src/stack.rt`. Builds: `../irq-build1.txt` to
`irq-build5.txt`. Builds 1 to 3 failed (a syntax error, then a `requires` bound on `apu_run` too tight
for `n / 3`). Build 4 proved the first timing; build 5 proved the revised one.

## The timing was fitted to blargg's apu_test, then checked

- The first proposal (flag set on one cycle, delays 3 and 4) passed apu_test 3-irq_flag. It failed
  4-jitter #3 "Frame irq is set too late" and 6-irq_flag_timing #3 "Flag first set too late"
  (`apu_test.txt`).
- 6-irq_flag_timing's source says the flag "is set three times in a row 29831 clocks after writing
  $00 to $4017". Its subtests read at fixed offsets:
  - clear at 29830;
  - set at 29831;
  - cleared at 29832 but set again;
  - cleared at 29833 and not set again.
- The revised model, measured from the start of the write's cycle:
  - the flag is set at counts delay + 29829, + 29830 and + 29831;
  - the delay is 2 when the APU's cycle count is even and 3 when it is odd. The parity mapping was
    the first one tried.
  - It passes 3, 4 and 6 (`apu_test-final.txt`). The opposite parity is the mutant
    `frame-delay-parity-swapped`.
- apu_test 1, 2, 5, 7 and 8 test length counters and the DMC, which are not modelled. They fail as
  before.

## Every ROM whose result changed (`blargg.txt` against `../cnrom/blargg.txt`)

| ROM | before | now | reading |
|---|---|---|---|
| cpu_interrupts_v2 1-cli_latency | failed #3 | **passed** | CLI/SEI/PLP poll-before-change and RTI's immediate effect (AF5) are what it tests |
| cpu_interrupts_v2 5-branch_delays_irq | did not finish (waited for an IRQ) | failed #1, prints its timing table (`5-branch_delays_irq.txt`) | the IRQ now comes; the test then checks IRQ polling around branch cycles, a sub-cycle detail we do not model (page-cross and branch cycles come after the access) |
| instr_misc 04-dummy_reads_apu | failed #2 | stops at unofficial opcode $9C (SHY) at $F28B | its $4015 dummy-read detection now works far enough to reach the unstable opcode we leave out |

Unchanged: cpu_interrupts_v2 2-nmi_and_brk, 3-nmi_and_irq and 4-irq_and_dma all still fail #1. They
measure how NMI, BRK, IRQ and DMA overlap within cycles, which needs the sub-cycle model
(RESULTS.md open items). Every other ROM is the same as before. 31 pass in `blargg.sh` (57 ROMs with
apu_test added to `tools/blargg.sha256`). The screen check `blargg-screen.txt` is unchanged.

## Everything else

- nestest: 8,991/8,991 agree. Dormann: all binary tests, decimal trap as expected.
- `bazel test //core:nes_test` passes.
- The certificates are VALID (`certs.txt`). Maze earliest 1216 and Thwaite earliest 3428, the same as
  before. Their tamper verdicts are identical to `../tg2/replay-checks.txt` (`tamper-nrom.txt`). Dash
  Galaxy is in `tamper-dg.txt`.
- Thwaite against Mesen and Nestopia: identical numbers to TG2 (`thwaite-compare.txt`).
- Dash Galaxy, retimed trace, 24,100 frames: RAM is identical to the previous model's in every frame,
  stack page included.
  - `dg-iflag.txt`: I is set at every instruction boundary of the run (206,402,205 instructions) and
    the IRQ vector is never entered, so the frame IRQ cannot fire there.
  - That corrects the earlier note in `docs/dash-galaxy.md` that the game clears I.
- Mutants: the 25 new ones (9 bus, 15 timing, 1 interrupt entry), one worker, 719 s: **25 of 25
  refused**, 0 accepted (`mutants/`, `mutants-run.txt`). All 274 mutants in `core/mutants-*.txt` were
  checked to still change their file after the code moved. `frame-delay-parity-swapped` is refused by
  the proofs because the spec fixes the parity; the evidence for that choice is apu_test 4 and 6.
- Dash Galaxy tamper (`tamper-dg.txt`): the same verdicts as `../dash-galaxy/cert-checks.txt`. VALID;
  one frame fewer INVALID (earliest 23608); wrong value INVALID; first press cleared VALID (the boot
  mashing, as documented there); half trace, mapper 1 and the PRG bit (SHA and verifier) INVALID.
