# Phase 2 cost per increment

Same columns as `results/phase1/cost.md`. Failed attempts are in `attempts.md`.

| Increment | Wall clock | Build time | Failed attempts | Hand-written proof lines | Mutants refused |
|---|---|---|---|---|---|
| iNES parsing with explicit rejection (NROM) | about 2 min (10:33 to 10:35 UTC) | 7 s | 2 (spec record fields not `pub`; test helper lacked a length `ensures`) | 0 | 9 of 9 |
| Memory model: `Memory = flat` with `touch`; all writes through the bus | about 31 min (10:36 to 11:07 UTC) | 9 s | 3 builds, plus 6 stale mutants | 0 | 90 of 90 rerun |
| NES bus (NROM): RAM mirroring, PPU/APU register abstractions, controllers, PRG mirroring; Cartridge size invariant | about 6 min (11:08 to 11:14 UTC) | 8 s | 2 (`Bus` needed `Drop`; parameter `cart` shadowed the spec alias) | 0 | 9 bus + 3 touch mutants refused |
| Power-on and bounded run (`run` proved with a loop invariant); `step` gains a 7-cycle bound | about 3 min (11:14 to 11:17 UTC) | 8 s | 1 (`suc`/`zero` imported from the wrong module) | 13 (the loop invariant) | 6 of 6 |
