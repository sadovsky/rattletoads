# MMC3 clocks: MM1, MM2, MM3, 2026-12-20

The queue entries were pushed before the code: MM1 (f356ebc), approved by the lead as test-pinned;
MM2 and MM3 (pushed before this code).

**Change.**
- **MM1 (test-pinned).** The fetch-schedule clock dots changed:
  - 260 becomes 263, for 8x8 sprites at $1000 and for 8x16 sprites;
  - 324 becomes 327, for the background at $1000;
  - with the background at $1000 there is also a clock at (261, 7).
  The scan and the reasons are in the matrix's "Test-pinned timing rules" list and in
  `results/phase6/mmc3/README.md`.
- **MM2.** Outside rendering, a $2006 second write or a $2007 access that changes v's bit 12 from 0 to
  1 clocks the counter. In the spec this is `a12_rise` and `ppu_effect` in Bus.antt. `irq_clock` and
  `next_count` moved from Timing.antt to Cartridge.antt so the bus can use them. The MM2 rise still
  happens while the RS3 reset window is open; that window only ignores the writes. The M2 low-time
  filter is not modelled.
- **MM3.** Mapper 4 accepts 1 PRG unit (16 KiB), which is two 8 KiB banks.

**Proof.** Proved at the first build (`build1.txt`), with no new handwritten lines. The only proof
edit is Lib's import of `irq_clock` from its new place. Mutants are in `mutants.txt`:
- `core/mutants-mm1.txt`: each moved clock back to NESdev's dot or one dot off, the pre-render clock
  removed, at dot 8, or on every line;
- `core/mutants-mm2.txt`: the write side and the read side never clocking, clocking on a fall, on any
  high v, during rendering, for any mapper, on the wrong bit, and with vblank counted as rendering;
- `core/mutants-mm3.txt`: 16 KiB rejected again, 64 banks accepted, 16 KiB allowed for every mapper.

**MMC3 test ROMs** (`blargg-mmc3.txt`; screen captures in `screen/`).

| ROM set | Before | Now |
|---|---|---|
| mmc3_test 1-5 | all fail | all pass |
| mmc3_test 6-MMC6 | fails #2 | fails #3: by design, MMC6 behaviour (revision B is modelled) |
| mmc3_test_2 1-5 | all fail | all pass |
| mmc3_test_2 6-MMC3_alt | fails #2 | fails #2: by design, revision A behaviour |
| mmc3_irq_tests (on screen) | rejected by the parser (16 KiB PRG) | 1 Clocking, 2 Details, 3 A12, 4 Timing and 6 Revision B PASSED; 5 Revision A FAILED #3, by design |

**Other checks.** All certificates (`certs.txt`), the blargg $6000 verdicts, the screen ROMs, nestest
and Dormann: see below.
- All 16 certificates on main VALID (`certs.txt`). blargg $6000 verdicts other than MMC3 and the
  screen ROMs are unchanged from `results/phase6/reset/`. nestest 8,991/8,991; Dormann passes.

**Certificates.**
- **Flintstones 2** (the user's debug run) is certified: Scene $039B = 6 after 456 frames, with both
  controllers (`games/flintstones-2/`, `tamper-flintstones-2.txt`). It is INVALID one frame earlier,
  with pad 2 blank, and with the first press cleared.
- **Little Ninja Brothers** cannot be certified on this model.
  - Ours never takes the title Start ($81 stays 5), so the ENDING password is never typed.
  - Mesen2's own run does the same.
  - Only QuickNES reaches the ending ($1C = 3 at frame 832).
  - The survey's 0 px end-screen match was two black screens at the comparison frame.
