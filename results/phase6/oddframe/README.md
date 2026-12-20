# Odd-frame skip (OF1, replaces T-G), 2026-12-20

The queue entry OF1 (`docs/review-queue.md`) was pushed before the code (b4e09b1, written under the
name T-G2 and renamed because TG2/TG2b already name the palette entries).

**Change.**
- The PPU gets two fields: `late`, meaning a $2001 write landed at (261, 339), the dot that decides the
  odd-frame skip, and `was_on`, the rendering bits before that write.
- The skip at that dot goes by `was_on` when `late` is set. `dot_core` clears `late` at that dot.
- In words: a $2001 write landing on the skip dot counts for the skip one dot later.

**How D=1 was chosen.** `scratch-delay-scan.txt` is from a scratch tree, not this repo. It records
each delay D, meaning the number of dots for which a $2001 write is not yet seen by the skip:
- D=0 (the old rule) fails ppu_vbl_nmi 10 with #3.
- D=1 passes all ten ppu_vbl_nmi tests.
- D=2, 3 and 4 fail 10 with #2.

Mesen2 shows "08 08 09 07 Passed" on test 10.

**Proof.** Proved at the first build (`build1.txt`); `build2.txt` is after the comment rename.
- No handwritten proof lines were added.
- `//core:nes_test` passes (`test.txt`).
- 10 mutants refused, 0 accepted (`mutants/`). The lists are `core/mutants-of1.txt` and
  `core/mutants-of1-ppu.txt`. The logs say tg2 where the run used the old name, renamed afterwards.

**Checks.**
- blargg $6000 (`blargg.txt`): ppu_vbl_nmi 10-even_odd_timing now passes (it failed #3). Nothing else
  changed.
- Screen ROMs: unchanged.
- nestest: 8,991/8,991. Dormann: passes.
- All 15 certificates VALID (`certs.txt`); Hollywood Squares stays provisional (RP11).

**Peter Pan.** Its early split from Mesen2 had been put down to this skip. In fact the DMC already
moved it, from 51 to 266 (main at 7af22b3), and OF1 does not change the first 1,000 frames. The next
difference, at frame 264 ($0027), has not been traced.
