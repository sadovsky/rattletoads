# Phase 3 failed attempts

Times are approximate where marked: these attempts came within a few minutes of each other and were
not stamped when they happened. The increment ran from 12:56:53 to about 13:07 UTC.

| # | Time (UTC) | Target | Result | Cause and fix |
|---|---|---|---|---|
| 1 | about 12:59 (not logged) | //core:nes_test | compile error | The test helper still built `Bus` with Phase 2's `ppu: [u8; 8]` and `ppu_status`; now uses `ppu_power_on()` with vblank set. |
| 2 | about 13:00 (not logged) | //core:nes (`register_read`) | open goal `overflow_add` | The palette byte plus the latch's bits 7-6 could exceed 255, since nothing says the `u8` array holds 6-bit entries. The spec now reads the palette byte mod 64; spec comment and review line P15 say "6 bits". The meaning is the same only for reachable states (writes store mod 64; no invariant says entries < 64): review line P-F. Failing build kept in `palette-mod64-failing-build.txt` (reproduced 2026-12-19). |
| 3 | about 13:02 (not logged) | //core:nes_test `ppu_registers` | test failed | My expected $2002 value forgot the latch's bits 4-0 (the $2006 write had set the latch to $3F): $9F, not $80. Test fixed; not a spec defect. |
| 4 | about 13:04 (not logged) | //harness/nes | compile error | `hex` takes a `u32` width; the new widths array was `usize`. |

## Increment 2: system timing (13:15 to about 13:45 UTC; times not logged per attempt)

| # | Target | Result | Cause and fix |
|---|---|---|---|
| 5 | //spec | refused | The generated `base_cycles` list needs `[]` and `◌∷◌` imported. |
| 6 | //core:nes | compile error | Tests and harnesses built `Bus` without the new `dma_pending`/`dma_page`. |
| 7 | //core:nes | compile error | A contract named `get_or`, which no core file imports; added the spec helper `base_of`. |
| 8 | //core:nes | open goals | The two loops (`dots`, `dma_copy`) need invariants (expected); `dot_step` had `u16` overflow goals on `dot + 1`, `scanline + 1`: added the struct invariant `placed` (scanline < 262, dot < 341). |
| 9 | //core:nes | open goals | `dma_copy`'s `returns` and `with_dma` did not close: with a literal count the tactic unrolls `dma_copy 256` and `dots 1539`. Made `dots` and `dma_copy` `unfoldable` and gave `dma_copy` a count parameter. |
| 10 | //core:nes | open goals | With `unfoldable`, the loops' init and preserved goals need the defining equations: 4 lemmas (`unfolding`, `refl`) and 4 one-line answers. |
| 11 | //core:nes | compile error | `refl` not imported. |
| 12 | //core:nes | type error | `dots (n + 1)` is not definitionally `dot_step (dots n)`; stated the lemmas with `suc n`, which `grind_qf` matches against `done + 1`. |
| 13 | //core:nes_test | open goals | A test helper wrote into a `Vec` in a loop and lost its length; the test code now goes in RAM, with only the vectors in ROM. |
| 14 | //core:nes_test | test failed | `vblank_wait` expected the first vblank, but its read landed exactly on the dot before vblank, which suppresses it (the race NESdev describes); the test now checks that case and a phase-shifted one. Not a spec defect. |
| 15 | //core:nes_test | open goals | The new helper's loop lost a bound; it takes a bool instead. |
| 16 | blargg ppu_vbl_nmi 05, 06, 08 | failed | NMI came 2 PPU clocks early against the readme's tables. First tried "the NMI output must be high 3 dots in a row": 05, 06, 08 passed but 07 broke (an NMI enabled near the end of vblank must still fire). Final rule: the NMI output stays low during the first two dots of vblank (T4); all four pass. The $2002 "cancel pending" rule became unnecessary and was removed. Taken from test evidence; flagged in the review queue. |
| 17 | blargg ppu_vbl_nmi 10 | failed #3 | Moved the odd-frame skip decision one dot later (end of the pre-render line, skipping (0, 0)); no change in the output, so reverted to NESdev's literal rule. Left open (T-G). |

## Increment 3: rendering

| # | Target | Result | Cause and fix |
|---|---|---|---|
| 18 | //spec | parse error | `[128, 64, …]`: list brackets need spaces inside (`[ 128, … ]`). |
| 19 | //core:nes | open goals | (expected) `sprite_scan`, `draw`, `in_range_count` loops need invariants; `in_range` overflow on `y + 1` because `oam_byte` did not say its result is below 256 (added to its ensures). `Invariants.antt`/`Lib.antt` still called `dots` without the cartridge. |
| 20 | //core:nes | open goals | `dot_step`'s `returns` did not close with the line drawn inside it (the drawn PPU's fields are opaque behind the unfoldable `draw`). Split into `rendered` and `dot_core`, matching the spec's `dot_core (rendered ppu cart)`; both close with the default tactic. |
| 21 | //core:nes | open goals | `sprite_scan`'s returns and preserved goals need the defining equations: 2 lemmas plus 4 answers instantiating them at fuel `63 - i`; `draw` and `in_range_count` likewise (4 lemmas, 4 answers). |
| 22 | //core:nes | name error | `◌-◌` not imported in `Lib.antt`. |
| 23 | //core:nes_test | open goals | The new CHR test helper wrote into a `Vec` in a loop and lost its length; guarded the writes with `< rom.len()`. |

## Increment 4: CHR RAM and the screen-reporting test ROMs

| # | Target | Result | Cause and fix |
|---|---|---|---|
| 24 | //core:nes | open goal | `put`'s `returns` no longer closed once pattern reads depend on the PPU (CHR RAM); split out `pixel_of` and `hit_of` with the spec's `pixel_index`/`hit_at` in their contracts, plus bounds (`pattern_pixel` < 4, `bg_index` < 16). |
| 25 | //core:nes_test | test failed | `ines_headers` expected CHR units 0 to be rejected; now it expects CHR units 2 rejected and 0 accepted as CHR RAM. |
| 26 | blargg sprite_hit_tests | 9 of 11 failed | **Defect in my spec**: `status_after` set sprite 0 hit whenever `dot == hit_dot`, and `hit_dot = 0` (no hit) matched dot 0 of every visible line. Fixed in the spec (`0 < hit_dot`) and code; regression check in `renders_a_line`; mutant `hit-dot-zero-counts`. All 11 pass. |
| 27 | blargg sprite_overflow_tests 2, 3 | failed #5 | **Defect in my spec**: overflow is set by the evaluation on line s, for the sprites with Y ≤ s < Y + h (drawn on s + 1); I had used the sprites drawn on line s, one line late, and dot 1. |
| 28 | //core:nes | open goals | (expected) The new `ninth` loop needs an invariant and 2 lemmas + 3 answers (as `sprite_scan`); `dot_core` no longer closed with three chained status updates inline; moved them into `status_after` with its own contract. |
| 29 | //core:nes_test | test failed | My `renders_a_line` dot count was one short (the PPU stands at dot 129 after processing dot 128); the model was right. |
| 30 | blargg sprite_overflow_tests 3 | failed #12 | After the fix, checks 2-11 pass; #12 is most likely the unmodeled search bug (R-C). Not patched. |

## Dummy accesses (indexed extra reads, read-modify-write double write)

| # | Target | Result | Cause and fix |
|---|---|---|---|
| 31 | //core:nes | open goals | (expected) after the spec change, the 3 indexed stores, the 24 read-modify-writes and `step` no longer met it. Added `dummy_touch` and the extra `write`; `gen_decode.py` emits the extra read for the 23 indexed reads. All proved by the default tactic, no handwritten lines. |
| 32 | blargg instr_misc 03 | failed #3 (LDA abs,X) | With D-B as first written (value from memory before the extra read), the extra read of $2002 cleared vblank but the real read of its mirror still saw it. Local experiment: run the extra read first, then the instruction on the memory it left; #3-#9 passed, #10 (ROL abs,X) failed for the same reason in read-modify-write; same change there (`modify_at`). Passes. Spec and queue (D-B) committed before the implementation. |
