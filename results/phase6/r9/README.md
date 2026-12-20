# R9: MMC3 (iNES mapper 4), 2026-12-20

The queue entry R9 (`docs/review-queue.md`) was proposed before any code: 365da55, wording fixes in
f217381 and 0db3071.

- **Step 1, banking and registers (600cc19).**
  - `Cartridge.antt`: `mmc3_prg`, `mmc3_chr_unit`, `chr_index`, `mmc3_write`, and the MMC3 fields.
  - `core/src/cartridge.rt`: the code is proved.
  - `chr_index` became `unfoldable`, so that the renderer's `bg_index` proof doesn't unroll it.
    Its function has a one-line answer in `core/proofs/Lib.antt`.
- **Step 2, the IRQ counter (ab5d151).**
  - `Timing.antt`: `a12_dot`, `next_count`, `irq_clock` and `clocked`. `advance` now runs `clocked`
    alongside `dots`, and `irq_line` ORs in the cartridge's IRQ flag.
  - `core/src/timing.rt`: `dots_clocked` (MMC3 runs every dot; other mappers keep the fast-forward)
    and `a12_dot`.
  - Proofs: a loop invariant in `Invariants.antt`, and in `Lib.antt` the lemmas `clocked-zero`,
    `clocked-suc` and `clocked-other`, plus three goal answers.
- **Unit test.** `core/src/tests.rt` `mmc3` covers the PRG modes, R6/R7 bits, the 2 KiB banks' ignored
  bit, A12 inversion, mirroring and the IRQ registers. nes_test passes.
- **Mutants:** 27 run, 26 refused, 1 accepted (`mutants/`).
  - The accepted one, `mmc3-prg-64` (MMC3's PRG limit 32 → 64 in `prg_size_ok`), is an equivalent
    mutant, not a weak contract. `pow2_upto` recognises unit counts only up to 32, so
    `pow2_upto 64 u` and `pow2_upto 32 u` are the same predicate.
  - It was replaced by `mmc3-prg-16` (limit 32 → 16), which is refused (`mutants-b/`).
  - So 27 of 27 meaningful mutants are refused.
- **Earlier certificates:** unchanged. Every other mapper takes the old path (`clocked-other`).
