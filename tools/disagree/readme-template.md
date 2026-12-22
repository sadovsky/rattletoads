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

@RULETABLE@

Full table with how each verdict was read and the source of each rule: [docs/emulator-disagreements.md](docs/emulator-disagreements.md).
