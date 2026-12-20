# R8: MMC1 (iNES mapper 1), 2026-12-20

The queue entry R8 (`docs/review-queue.md`) was proposed before any code (5290815).

- **Spec** (`Cartridge.antt`, `Ppu.antt`):
  - the serial load register, `mmc1_store`, `mmc1_write`;
  - the PRG modes in `prg_index`;
  - CHR 4/8 KiB in `chr_index`;
  - CHR RAM banking in `chr_ram_index`, used by `pattern_byte` and `vram_write`;
  - mirroring through the existing `single`, `page` and `vertical` fields.
- **Code** (`core/src/cartridge.rt`, `core/src/ppu.rt`): proved, with no handwritten proof
  (be3a80c).
- **Unit test:** `core/src/tests.rt` `mmc1`. nes_test passes.
- **Mutants:** 23 of 23 refused (b8e9e72): 21 cartridge and 2 PPU CHR RAM (`mutants/`).
- **Survey and certificates:** see `docs/tas-survey.md`, section "MMC1 and MMC3 survey".
