## How other emulators do on the same test ROMs

Measured 2026-12-22, headless, with each core's name and version checked when it loads. The cores are Rattletoads
(main after batch A), Mesen2 2.1.1 (the current Mesen, run by its own `--testRunner` with a Lua script), the libretro
Mesen 0.9.9 (the old Mesen 1 core), Nestopia 2.0.0 (libretro, 42058b8), FCEUmm (libretro, fb919fb), QuickNES (libretro
1.0-WIP 26bb785), jsnes 3.1.0 (the cycle-accurate rewrite of jsnes) and NesHawk (BizHawk 2.4.2, the only BizHawk
version used, run on 15 ROMs only). Every core runs with its default settings; for example, Mesen2's optional "OAM row
corruption" and "OAM decay" are off.

**A note on fairness.** Rattletoads was developed against these blargg ROMs, so its score on them is not independent
evidence. AccuracyCoin was first run on it only after that work, at main 245daa3, so its 114-of-147 baseline from that run is
the fairer figure. Any later AccuracyCoin score comes from work aimed at AccuracyCoin and loses that status, so it is
always shown beside the baseline.

**How each verdict was read.** A letter in each cell gives the method, and the same methods apply to every column,
Rattletoads' included (through `nes_frames`' `prg` mode and its pictures, not the harness's own verdicts):
- **S**, $6000 with signature: the ROM's result block at $6000, with the bytes DE B0 61. The "running" status $80
  must be seen first, then a final status read twice, 30 frames apart; Reset is pressed when the ROM asks for it with $81.
- **N**, nametable text: the result line read from the nametable through the core's PPU memory. For NesHawk this was done
  through BizHawk's Lua and checked against screenshots, because its $6000 was not readable there.
- **F**, screen font match: the picture's 8x8 cells matched against the ROM's own font, for cores that publish neither.
- "not read": none of the three gave a verdict. "not run": the core cannot run the test (jsnes has no Reset button) or
  it was not run (NesHawk).

@RULETABLE@

Notes:
- Mesen2's Lua `emu.read` sees the MMC3's PRG RAM as switched off, so $6000 reads as open bus ($60) on those ROMs.
  Their Mesen2 results are read from the nametable instead.
- FCEUmm and jsnes fail all ten MMC3 rev B ROMs. Their screens show each test's own failure text, for example
  "Should decrement when A12 is toggled via PPUADDR / Failed #3" for 1-clocking and "Counter isn't working when reloaded
  with 255 / Failed #2" for 2-details, so the tests did run.
- FCEUmm's cpu_dummy_reads is "not read": its screen text decodes one tile off, and a shifted decode is not counted.
  QuickNES's eleven 2005 APU cells are "not read" because nothing on its screen matches the ROM's font.
- Rattletoads fails double_2007_read: it prints a checksum the ROM does not accept.
- The last row is chips other than the MMC3 revision B that the core models. Only Nestopia passes those.

### AccuracyCoin

AccuracyCoin (100thCoin, upstream df7b38b, MIT) is a single NROM cartridge with 147 scored tests of CPU, DMA, APU and PPU
behaviour, written for an NTSC console with an RP2A03G CPU and RP2C02G PPU. Each core ran all tests from the menu, and
the results were read from the ROM's own result bytes ($0400-$04FF). Each count agrees with that core's own final
results screen.

Rattletoads has two columns. The first is the baseline, **114 of 147** (25 fail, 8 skipped, main 245daa3): the first run,
before any work aimed at AccuracyCoin. The second is after batch A, the eight unstable opcodes: 123 of 147 raw. Of the nine
tests gained, eight are the unstable opcodes. The ninth, "DMA + $2002 Read", passes only because those tests now run first
and change the DMC's alignment; it is counted as an open gap until batch D.

@ACPAGES@

What this says about Rattletoads: its remaining failures are its work list (docs/review-queue.md, batches B to E). For each
of them at least one open-source core passes the test; that core is only a cross-check, and the rules themselves come from NESdev and
the test sources.

Method and tools: `tools/accuracycoin.sh` and `.py` (ours); `tools/disagree/` (the readers for the other cores, the table
builder); results in `results/disagreements/`.
