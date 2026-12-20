# Phase 6: failed attempts and fixes

## Unofficial opcodes
1. build1: `Unofficial` not a module of the spec crate. Fix: `pub mod Unofficial` in `spec/specs/Lib.antt`.
2. build2: `unofficial-adc_value` unproved: a local copy of the ADC helper. Fix: make `arith.rt`'s
   `add_with_carry` and `overflow` `pub` and call them.
3. build3: `unofficial-adc_overflow`, the same cause. Same fix; also `modify.rt`'s shift helpers.
4. build4: proved.
- The bounds of `step`, `tick`, `run` and the `Invariants.antt` measure grew from 7 to 8 cycles an
  instruction (izx/izy read-modify-writes take 8). Spec queue lines U1-U9 were written during these
  first builds, not before them (stated in the queue).

## Verifier claim (`harness/check`)
Builds 1-12 failed on: missing operator imports; `unfolding native.List.replicate` needed for the
buffer; the `Both` record's fields (`plain`, `io`); goals left once `proofs/` exists (answered with
`grind`); `data` is a reserved word; `inl`/`inr` imports; holes in `bytes_in 0 _` (fixed with a lemma
with explicit implicit arguments). Build 13 proved. Builds 14-15: the `its_claim` record did not match
`main-guarantee` by `refl`; read from the contracts cache: the compiler wraps the claim in
`apart_from_reports` and sets `may_panic = true`. Build 16 proved.

## APU frame IRQ (AF1-AF5), 2026-12-20

- Build 1: a parenthesis error in `apu_run` (`apu_odd`). Build 2: the spec checked.
- Build 3: `advance` passes `n / 3` to `apu_run`, whose `requires { m < 2 ^ 62 }` does not hold for
  every u64 n; relaxed to 2 ^ 63. Build 4 proved.
- Build 4's timing (flag on one cycle at delay + 29829, delays 3/4) is a refused attempt. blargg
  apu_test 4-jitter #3 and 6-irq_flag_timing #3 said "set too late" (`results/phase6/irq/apu_test.txt`).
  Revised to three set cycles with delays 2/3, fitted to those tests; build 5 proved.
- A wrong earlier note: `docs/dash-galaxy.md` said the game clears I. The full trace shows I set
  at every instruction boundary; corrected.

## TAS survey (2026-12-20)

- The first retime used QuickNES with its own power-on RAM (a pattern fill). Exact RAM matches were
  impossible, so the reference became QuickNES with RAM zeroed, as in our spec.
- Crystal Mines showed three retime bugs:
  - candidate shifts were judged on the unedited run;
  - a transient scratch byte failed the strict check;
  - the boot edit landed at frame 3 instead of 0.
  All were fixed (window mode, candidates replayed).
- `survey-game.sh` was edited while a run used it, which broke Dudes With Attitude's run (exit 127). It
  was rerun.
- Trolls looked like a desync at the movie's Up+Down press. The reference cores were dropping opposite
  directions; `quicknes_up_down_allowed` fixed QuickNES. Mesen's libretro core cannot pass them.
- `retime.py` cut trailing frames by controller 1 only, so Destination Earthstar's retimed trace lost
  controller 2 after frame 547. Fixed and rerun.
- The full mutant rerun omitted `core/mutants.txt`, and `mutants-parallel.sh`'s total counted its own
  lines. The list was run separately and the count fixed.

## MMC1, MMC3, glitch detection (2026-12-20)

- R8's first build failed because `wrap` was used before its declaration. Two goals followed: a u8
  overflow in `2 * chr_units` (the code now computes in `usize`) and the count bound for
  `mmc1_write` (moved into the cartridge's struct invariant).
- R9: the renderer's `bg_index` proof failed once `chr_index` grew the MMC3 branch. The definition
  became `unfoldable`, and its function got a one-line answer. A spec list literal also needed
  `replicate`.
- One MMC3 mutant was accepted, `mmc3-prg-64`. It turned out to be equivalent (`pow2_upto` stops at
  32) and was replaced by `mmc3-prg-16`, which is refused.
- `cert-tamper.py`'s "mapper 1 header" variant became VALID on an MMC1 game once mapper 1 was
  accepted. The variant now uses mapper 5.
- Zombie Nation and The Jungle Book "synced" in the survey only because neither the cores nor our
  replay apply the movie's console Resets. They are set aside, not counted.
- Glitch absence for the Warp homebrew's fixed build was not proved. The reasons are in
  `results/phase6/g1/absence.md`.
