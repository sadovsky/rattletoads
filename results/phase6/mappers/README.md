# Discrete mappers (queue R7): checks, 2026-12-20

Mappers 2 (UxROM), 7 (AxROM), 11 (Color Dreams), 79 (NINA-03/06) and 71 (Camerica).
- Spec: `Cartridge.antt` (`mapper_ok`, `prg_size_ok`, `chr_size_ok`, `prg_index`, `wrap`, `cart_write`,
  `cart_low_write`), `Ppu.antt` (single-screen `nametable_index`), `Bus.antt` ($4000-$5FFF writes go
  to `cart_low_write`).
- Code: `core/src/cartridge.rt`, `ppu.rt`, `bus.rt`.
- Builds `../map-build1.txt` to `map-build5.txt`. 1 failed on a missing `◌-◌` import. 3 and 4 failed:
  - the invariant needed the size checks' bounds as contracts;
  - the CHR-units clause was scoped to CNROM, because CHR-RAM mappers other than NROM now exist;
  - the `16 + prg_index` overflow needed a bound;
  - `∧` is not AnTT syntax (`×` is).
- Build 5 proved.
- New run-time test `discrete_mappers` (every mapper's banking, bus conflicts, NINA's A8 decode and
  Camerica's $C000 decode, size rejections): `bazel test //core:nes_test` passes.

Unchanged:
- nestest: 8,991/8,991. Dormann passes.
- blargg at $6000: the same as `../irq/blargg.txt`, plus apu_test, now in the standard list, with the
  same results as `../irq/apu_test-final.txt`. The screen check is the same.
- Certificates: Maze, Thwaite and Dash Galaxy are VALID (`certs.txt`). The NROM tamper verdicts and
  earliest frames are identical (`tamper-nrom.txt`).
- Thwaite: 5,300 frames of picture and RAM are byte-identical to the frame-IRQ build.
- Dash Galaxy: RAM is byte-identical in all 24,100 frames of the retimed trace.

Mutants: 26 (22 cartridge, 2 PPU, 2 bus) run after the full rerun of the 295 finishes. They are
recorded with that run.
