## How does it compare with other emulators?

The same test ROMs were run on Rattletoads and seven other emulator cores (NesHawk on 15 ROMs only), headless
and with default settings, on 2026-12-22 with Rattletoads at main b955e8f. The results hold for these versions and
default settings only.

A failure means the core differs from the hardware behaviour that test checks. It does not mean games run badly on
it, and several of these cores choose speed over this. For Rattletoads the proofs show that the code meets our spec;
these ROMs are the evidence that the spec matches the hardware, so our failures here are gaps in the spec.

**AccuracyCoin** (147 scored tests of CPU, DMA, APU and PPU behaviour, written for an RP2A03G/RP2C02G console):

| Emulator | Tests passed |
|---|---|
| Nestopia 2.0.0 (libretro) | 147 |
| jsnes 3.1.0 | 135 |
| Mesen2 2.1.1 | 128 |
| **Rattletoads, first run (baseline)** | **114** (8 skipped) |
| Rattletoads now | 123, one of them not counted as fixed (see below) |
| Mesen 0.9.9 (libretro) | 109 |
| QuickNES (libretro) | 85 |
| FCEUmm (libretro) | 84 |

**A note on fairness.** Rattletoads was developed against the blargg ROMs below, so its score on them is not independent
evidence. AccuracyCoin was first run after that work, so its 114 baseline is the fairer figure. Later scores come from
work aimed at AccuracyCoin and are always shown beside it. Of the 9 tests gained since then, 8 are newly defined
unstable opcodes; the ninth passes only through a change in DMC alignment and is still counted as an open gap.

**blargg and other test ROMs, by rule:**

| Rule | ROMs | Rattletoads | Mesen2 2.1.1 | Mesen 0.9.9 (libretro) | Nestopia 2.0.0 | FCEUmm | QuickNES | jsnes 3.1.0 | NesHawk (BizHawk 2.4.2) |
|---|---|---|---|---|---|---|---|---|---|
| Official instructions | 15 | pass (15) | pass (15) | pass (15) | pass (15) | pass (15) | pass (15) | pass (15) | not run |
| Unofficial instructions, unstable ones included | 4 | pass (4) | pass (4) | pass (4) | pass (4) | 1 of 4 | pass (4) | pass (4) | not run |
| Page-crossing wrap | 2 | pass (2) | pass (2) | pass (2) | pass (2) | pass (2) | pass (2) | pass (2) | not run |
| Instruction and branch timing | 5 | pass (5) | pass (5) | pass (5) | pass (5) | pass (5) | pass (5) | pass (5) | not run |
| Dummy reads | 2 | pass (2) | pass (2) | pass (2) | pass (2) | 0 of 1, 1 not read | pass (2) | pass (2) | not run |
| Dummy writes | 2 | pass (2) | pass (2) | pass (2) | pass (2) | 1 of 2 | 1 of 2 | 1 of 2 | not run |
| Code in I/O space, open bus | 2 | pass (2) | pass (2) | pass (2) | pass (2) | 1 of 2 | 0 of 2 | pass (2) | not run |
| Interrupt timing (NMI, IRQ, BRK, DMA) | 5 | pass (5) | pass (5) | pass (5) | pass (5) | 1 of 5 | 1 of 5 | pass (5) | pass (5) |
| CPU state at power-on and Reset | 2 | pass (2) | pass (2) | pass (2) | pass (2) | 1 of 2 | 1 of 2 | not run | not run |
| Vblank flag and NMI timing | 17 | pass (17) | pass (17) | pass (17) | pass (17) | 1 of 17 | 13 of 17 | pass (17) | 10 of 10, 7 not run |
| Sprite 0 hit | 11 | pass (11) | pass (11) | pass (11) | pass (11) | 9 of 11 | pass (11) | pass (11) | not run |
| Sprite overflow (with its hardware bug) | 5 | pass (5) | pass (5) | pass (5) | pass (5) | 3 of 5 | pass (5) | 2 of 5 | not run |
| APU frame counter and length counters | 17 | pass (17) | pass (17) | pass (17) | pass (17) | 7 of 17 | 3 of 6, 11 not read | 14 of 17 | not run |
| APU after Reset | 6 | pass (6) | pass (6) | pass (6) | pass (6) | 4 of 6 | 3 of 6 | not run | not run |
| DMC channel | 2 | pass (2) | pass (2) | pass (2) | pass (2) | pass (2) | pass (2) | pass (2) | not run |
| OAM and DMC DMA | 6 | pass (6) | pass (6) | pass (6) | pass (6) | 2 of 6 | 2 of 6 | pass (6) | not run |
| Two $2007 reads on adjacent cycles | 1 | 0 of 1 | pass (1) | pass (1) | pass (1) | 0 of 1 | 0 of 1 | 0 of 1 | not run |
| MMC3 IRQ counter (rev B) | 10 | pass (10) | pass (10) | pass (10) | pass (10) | 0 of 10 | 8 of 10 | 0 of 10 | not run |
| Other chips: MMC3 rev A, MMC6 (not held against anyone) | 2 | 0 of 2 | 0 of 2 | 0 of 2 | pass (2) | 0 of 2 | 0 of 2 | 0 of 2 | not run |
| **All rows above but the last** | 114 | 113 of 114 | pass (114) | pass (114) | pass (114) | 55 of 113, 1 not read | 78 of 103, 11 not read | 88 of 106, 8 not run | 15 of 15, 99 not run |

Full table with how each verdict was read and the source of each rule: [docs/emulator-disagreements.md](docs/emulator-disagreements.md).
