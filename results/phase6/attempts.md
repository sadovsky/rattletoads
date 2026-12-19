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
