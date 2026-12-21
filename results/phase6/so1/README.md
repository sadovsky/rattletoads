# SO1: sprite overflow's diagonal search (2026-12-21)

Queue entry SO1 (documented hardware; replaces choice R-C). NESdev "PPU sprite evaluation", steps 3a and
3b: once eight sprites are found, each miss increments both the sprite and the byte that is compared as
Y. Spec: `Render.antt` (`evaluated`, `next_byte`, `ninth`). Code: `render.rt` (`evaluated`, `ninth`).

- `build.txt`: proved, on the first build.
- `mutants.txt`: 7 new (`core/mutants-so1.txt`) and the 4 existing overflow mutants, all refused.
- `screen/`: blargg sprite_overflow_tests 1-5 all say PASSED. 3.Timing (#12) and 4.Obscure (#2) failed
  before. Of the 27 screens kept in `results/phase3/frames/screen/`, only those two changed.
- `blargg.txt`: 46 of 57, no verdict changed. `blargg-extra.txt`, `nestest.txt`, `dormann.txt`: unchanged.
- `certs.txt`: the 27 certificates, all VALID.
