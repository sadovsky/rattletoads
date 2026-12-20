# DMC channel (DM1-DM7), 2026-12-20

Queue entries DM1-DM7 (`docs/review-queue.md`) were written and pushed before the code (d72de41).

**Proof.**
- New spec: `spec/specs/Dmc.antt`. New code: `core/src/dmc.rt`. Changed: `Bus.antt` (with an
  `apu_write` helper), `Timing.antt` (`dmc_run` in `advance`, `with_dmc`, and the IRQ line) and
  `Replay.antt` (`bus_start` gets `dmc_start`).
- Proved at the fourth build (`dmc-build*.txt`):
  - build 1: the loop answers were missing, and `bus_write` was too wide for the tactic;
  - build 2: `bus_write` was still too wide, so the spec's APU writes moved into `apu_write`, with
    the same meaning;
  - build 3: the code stored $4015 before reading $4012/$4013, so the reads came from the updated list.
- 2 handwritten proof lines (the `dmc_cycles` loop) and 2 unfolding lemmas.
- `//core:nes_test` passes (`dmc-test.txt`).

**Mutants.** 51 refused, 0 accepted (`mutants/`, 1,109 s with one worker). The lists are
`core/mutants-dmc.txt` (35), `core/mutants-dmc-timing.txt` (10) and `core/mutants-dmc-bus.txt` (6).

**blargg ROMs.**
- $6000 ROMs (`blargg.txt`): apu_test 7-dmc_basics and 8-dmc_rates now pass (both failed #2 before).
  The other 55 are unchanged.
- Screen-only ROMs (`blargg-screen.txt`): unchanged.
- DMC ROMs (`dmc-roms.txt`, pictures in `screens/`, final screens against Mesen2 in
  `dmc-roms-vs-mesen.txt`):

  | ROM | Result | Same as Mesen2 | Note |
  |---|---|---|---|
  | dmc_dma_during_read4/dma_2007_write | Passed | yes | |
  | dmc_dma_during_read4/read_write_2007 | Passed | yes | |
  | dmc_dma_during_read4/dma_2007_read | CRC printed, no "Passed" | no (221 px) | fails by design: DMA extra reads not modelled (DM7) |
  | dmc_dma_during_read4/double_2007_read | CRC printed, no "Passed" | no (395 px) | fails by design (DM7) |
  | dmc_dma_during_read4/dma_4016_read | Failed | no (647 px) | fails by design (DM7) |
  | sprdma_and_dmc_dma (and _512) | Failed #1; table of 527/528 | no (1,521 px) | fails by design: a fetch due during OAM DMA waits and costs 3/4, not 2 (DM5) |
  | dmc_tests buffer_retained, latency, status, status_irq | green screen | yes (0 px) | the same picture as before the DMC, so these show no on-screen verdict: no evidence either way |

**Other checks.**
- nestest: 8,991/8,991. Dormann: unchanged.
- All 15 certificates VALID (`certs.txt`), Hollywood Squares still provisional (RP11). No movie that
  is certified uses the DMC in a way that moves it.

**Against Mesen2** (RAM outside the stack page, original inputs; `split.py` in `../profiles/`):
- The Immortal: no split over its 5,791 frames. Before, it split at 200.
- Its end screen now equals Mesen's (0 px) and no longer QuickNES's (9,719 px; `survey/immortal/run.txt`).
- Muppet Adventure: see below.
- Muppet Adventure (83,468 frames):
  - RAM outside the stack page now differs from Mesen in a median of 5 bytes a frame (21 before) and
    at most 27 in the first 18,000 frames (198 before).
  - From frame 41 the only steady difference is $000D, which looks like a spin-loop counter: a few
    cycles a frame apart.
  - The lasting split (16+ bytes for 60 frames) moves only from 18,094 to 18,171, so a second cause
    remains there. It has not been traced.
