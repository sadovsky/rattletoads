# SC1: page-cross and far-branch cycles before the access (sub-cycle timing, step 1), 2026-12-20

Queue entry SC1 in `docs/review-queue.md` was written before the code (it replaces choice T-A).

- **Spec** (`spec/specs/Timing.antt`): `access_cycles` = base − 1, plus 1 when an indexed read with a
  page-cross penalty crosses (`cross_kinds`, generated from the CSVs' `page_cross_penalty` column by
  `tools/gen_decode.py`), plus 2 for a taken branch to another page (`far_branch`).
- **Code** (`core/src/timing.rt`): `cross_kind` (generated match) and `access_cycles`, used by `tick`.
  `branch_target` in `flow.rt` became `pub`.
- **Proof:** third build, `build3.txt`. Build 1 failed on `eqb` applied to Bools. Build 2 failed on a
  `result ≤ 9` bound the prover could not see; the bound became 258. 0 handwritten proof lines.
- **Mutants:** 12 of 12 refused (`core/mutants-sc1.txt`, `mutants/`, 306 s).
- **Checks:**
  - `blargg.txt` and `blargg-screen.txt` match the last run (`results/phase6/mappers/`). The one
    difference is instr_test official_only, which now passes because of MMC1 (R8), not SC1.
  - `nestest.txt` and `dormann.txt` pass.
  - `certs.txt`: all 15 certificates are VALID.
- **Effect on the games:**
  - Thwaite against Mesen is unchanged: RAM is equal in 5,299 of 5,300 frames outside the stack page,
    and $01F5 still differs (TG1).
  - Dash Galaxy on v7 plus one frame still ends on floor 6 at frame 7,211 (DG1 is an absolute
    `LDA $2002`, not touched here).
  - 14 class-D survey games, first 3,000 frames: RAM changed in Vice, Little Ninja Brothers and
    Flintstones 2, but no game's first split from Mesen moved. So SC1 is a step toward NESdev's
    timing, not the cause of those splits.
- **Side finding:** Mesen2's branch code delays only the IRQ poll on a taken branch (`BranchRelative`,
  "Fixes branch_delays_irq test"). It polls NMI at the end of the branch's second cycle, where NESdev
  says interrupts are polled before the operand fetch. That is one place where matching Mesen
  exactly would mean leaving NESdev.
