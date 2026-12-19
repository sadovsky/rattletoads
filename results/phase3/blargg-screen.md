# blargg ROMs that report on screen (Phase 3 increment 4)

These ROMs need CHR RAM (CHR units 0), accepted since R5. They report only on screen and by beeps, so
`tools/blargg-screen.sh` runs each for 30 million instructions (about 50 s of NES time) on the proved system step and saves
the proved PPU's frame; results were read from the frames (`frames/screen/`, contact sheets
`frames/screen-sheet-1.png`, `-2.png`). Failure codes per each ROM's readme.

| ROM | Result | Meaning / classification |
|---|---|---|
| branch_timing_tests 1-3 | passed | — |
| cpu_timing_test6 (official instructions only) | passed | — |
| sprite_hit_tests_2005.10.05 01-11 | passed (all 11) | First run: 01 failed #4, 02 #3, 05-11 #2. Cause: a defect in my spec (`status_after` set sprite 0 hit at dot 0 of every visible line, since hit_dot 0 meant "none"); fixed, see attempts 24. |
| sprite_overflow_tests 1.Basics, 2.Details, 5.Emulator | passed | 2 first failed #5 ("should be set when sprite Y coordinates are 239"): a defect in my spec, overflow counted the sprites drawn on line s instead of those the evaluation on s finds (NESdev "PPU sprite evaluation"); fixed (RN11), attempts 27. |
| sprite_overflow_tests 3.Timing | failed #12 "set too late when 9th sprite # is way after 8th" | First failed #5 (set too late on the first scanline; same defect). With the fix (flag at dot 129 + 2·(n − 8)), checks 2-11 pass: clear time, first and last scanline, horizontal positions, last sprites. #12 is most likely the hardware's buggy search after the eighth sprite, which can find a (false) ninth sooner; not modeled (R-C). Not confirmed: the test's source is not in the fixtures. Not patched. |
| sprite_overflow_tests 4.Obscure | failed #2 | The hardware's buggy overflow search; not modeled (R-C). Out of scope. |
| vbl_nmi_timing 1-7 | passed (all 7) | Includes 3.even_odd_frames (cf. T-G: ppu_vbl_nmi 10 still fails #3). |

Totals on the final code: **25 of 27 passed**; 2 failed (sprite_overflow 3 #12, 4 #2, both attributed to
the unmodeled overflow bug, R-C). Two defects in my own spec were found and fixed on the way (sprite 0 hit
at dot 0, overflow a line late).
