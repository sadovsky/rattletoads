# Evidence for docs/profiles-proposal.md (2026-12-20)

Scratch trees (outside the repo, `~/.cache/rattletoads-scratch/`), each proved by `bazel build //core:nes` before use:
- `sc3`: local branch profiles-wip (SC3 + RP11b, never pushed); diff against main in `sc3-profiles-wip.patch`.
- `sc4`: main + `sc4-scratch.patch` (sprite 0 hit and overflow cleared at (261, 0), vblank at (261, 1)).
- `apu`: main + `apu-phase-scratch.patch` (one APU phase bit: `apu_odd` and `dma_alt` start flipped together; the blargg harness hard-wired to the flipped phase).

Files:
- `blargg-sc3.txt`, `blargg-sc4.txt`: cpu_interrupts_v2, ppu_vbl_nmi (and timing ROMs for SC3); identical to main (`results/phase6/sc2/blargg.txt`, same core as main).
- `blargg-apu-phase.txt`: all 57 $6000 ROMs with the flipped phase; verdicts identical to main (one instruction count differs, 3-nmi_and_irq, still failed #1).
- `screens-sc3-vs-main.txt`, `screens-sc4-vs-main.txt`: final PPU frames of the screen-only ROMs, byte-compared with main's.
- Hollywood Squares in the `apu` tree: `tools/verify-cert.sh games/hollywood-squares/hollywood-squares.cert` printed VALID (its `dma_parity quicknes` there flips both DMA and $4017 phase).
- `splits-vs-mesen.txt` (`split.py`): RAM against Mesen2 per configuration; header says which runs are whose.
- End screens: `tools/survey-end.sh GAME quicknes` run today for vice-project-doom, flintstones-2, little-ninja-brothers, punisher, immortal, gi-joe-2 (lines appended to `results/phase6/survey/<game>/run.txt`).
- NESdev and Mesen2 quotes are cited in the proposal; blargg readmes (cpu_interrupts_v2, sprite_hit_tests_2005.10.05, sprite_overflow_tests, apu_reset, apu_test) were read from christopherpow/nes-test-roms.
