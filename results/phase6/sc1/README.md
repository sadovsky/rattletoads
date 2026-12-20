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

## Experiment: Mesen's NMI poll in taken branches (not adopted)

In most class-D games the first difference from Mesen is a return address on the stack that is 2 or 3
bytes off: the NMI lands one instruction apart. Mesen polls NMI one cycle later than NESdev in a
taken branch on the same page, which could explain that. A scratch tree outside the repository
(spec and code changed together, proved) sampled taken same-page branches after 2 cycles, as Mesen
does.

Result: the stack differences stayed, some with the sign flipped. Punisher's $01F4 went from $62/$65
to $65/$62. No game's first split moved earlier than its old frame in a useful way:
- Little Ninja Brothers 258 → 261; Superman 118 → 129;
- Bartman 830 → 798; Godzilla 1018 → 998; Robin Hood 1655 → 1635;
- the rest unchanged.

So the NMI difference against Mesen is not only this rule. Finding its cause needs an
instruction-level trace from Mesen, which the libretro core does not give us. The spec keeps NESdev's
rule.
