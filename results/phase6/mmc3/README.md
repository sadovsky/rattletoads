# blargg MMC3 tests (owed item), 2026-12-20, main at 15e1c28

ROMs: christopherpow/nes-test-roms `mmc3_test`, `mmc3_test_2/rom_singles` and `mmc3_irq_tests`. They
are copied only into the gitignored `fixtures/blargg/`; their sha256 sums are in `sha256.txt`. The runs
are in `blargg-mmc3.txt` and the failure messages in `messages.txt`.

**mmc3_irq_tests: all 6 rejected by the iNES parser, by design.**
- These older builds have 16 KiB of PRG ROM (1 unit) and CHR RAM.
- R9 accepts MMC3 only with 2-32 PRG units, and the parser rejects every other layout explicitly.

**mmc3_test and mmc3_test_2: all 12 fail.**

| Test | First failure (mmc3_test_2) | Why |
|---|---|---|
| 1-clocking | #3 "Should decrement when A12 is toggled via PPUADDR" | by design: R9 choice M3-b clocks the counter only at the fetch schedule's A12 rises. A12 rises from $2006/$2007 accesses are stated as not modelled. |
| 2-details | #2 "Counter isn't working when reloaded with 255" | the test clocks the counter through PPUADDR, so this is the same cause (M3-b) |
| 3-A12_clocking | #4 "Should be clocked when A12 changes to 1 via PPUADDR write" | by design (M3-b) |
| 4-scanline_timing | #2 "Scanline 0 IRQ should occur later when $2000=$08" | **not by design, as far as I can tell:** the clock dots 260 and 324 are modelled. Not yet traced. A likely cause is the pre-render line's clock or the CPU-side IRQ timing. |
| 5-MMC3 | #2 "Should reload and set IRQ every clock when reload is 0" | its clocks are driven through PPUADDR (M3-b) |
| 6-MMC3_alt / 6-MMC6 | #2 | the alternate (revision A / MMC6) behaviour, where IRQ is not set when reloading to 0 after reaching 0 naturally. R9 models revision B. Also clocked through PPUADDR. |

The games we certify never clock the counter through PPUADDR. Modelling that would mean A12 rises
from every PPU address the CPU sets. It would be a new hardware item, needing a queue entry first. It
is not planned unless you or the lead ask for it.
