# RP8: power-on PPU position and frame boundary fitted to the reference cores (2026-12-19)

**User decision 2026-12-19: match the reference cores. Fitted to emulators, not derived from
documentation.** Review queue RP8; RP7, the old finding, is kept above it.

**Change.**

| | Before (P-D, RP1/RP2) | After (RP8) |
|---|---|---|
| PPU at power-on | scanline 0, dot 0, even frame, every field zero | scanline 0, **dot 28**, even frame, vblank flag clear, every other field zero |
| Frame boundary (Replay.antt, `nes_frames`) | first instruction boundary with scanline ≥ 241 after one below 241 | the same with **240** |
| CPU | power-on as before; its 7 reset cycles are not on the PPU clock | unchanged (dot 28 absorbs them) |

**How it was fitted** (scripts and tables in `rp8/fit/`; reference RAM dumps are written to a scratch
directory):

1. Each core (Mesen, Nestopia; the user's libretro builds, read-only) ran seven ROMs from power-on. CPU
   RAM was dumped after every `retro_run`: six blargg ROMs (instr_test 01-basics, ppu_vbl_nmi 01 and
   02, sprite_hit 01.basics, instr_misc 01-abs_x_wrap, cpu_timing_test6) and Maze.
2. `nes_frames` gained experiment arguments: start line, dot, odd flag and the frame-cut scanline. A
   grid search compared our RAM with each core's **at the same frame number, every frame from frame 0**.
   - Grid: lines 240-261 and 0, every 4th dot, cut 240/241; then every dot of line 0.

**Result against Mesen.** Only scanline 0 with cut 240 matches exactly.

- Dots 28, 61, 94 and 127 match every frame of all six ROMs that can match. The pattern has a period of
  33 dots (11 CPU cycles), from the shells' wait loops.
- 28 was chosen: it is the smallest, and the closest to Mesen's source.
  - Mesen's `NesPpu::Reset` sets `_scanline = -1; _cycle = 340`, and `NesCpu::Reset` then runs 8 CPU
    cycles with the PPU clocked. The first instruction therefore starts near line 0, dot 26.
  - Our `tick` places an instruction's accesses at its last base cycle, which accounts for the last
    couple of dots.
- Mesen sends its frame at scanline 240, hence the frame cut.
- Exact frames, before → after (`fit/exact-before.txt`, `fit/exact-after.txt`):

| ROM | Mesen before | Mesen after | Nestopia before | Nestopia after |
|---|---|---|---|---|
| 01-basics | 1/150 | **150/150** | 1/150 | 106/150 |
| 01-vbl_basics | 264/350 | **350/350** | 175/350 | 198/350 |
| 02-vbl_set_time | 175/360 | **360/360** | 151/360 | 174/360 |
| sprite_hit 01.basics | 260/300 | **300/300** | 260/300 | 297/300 |
| 01-abs_x_wrap | 1/140 | **140/140** | 1/140 | 138/140 |
| cpu_timing_test6 | 34/600 | 566/600 | 36/600 | 316/600 |
| Maze | 157/300 | **300/300** | 157/300 | **300/300** |

- **cpu_timing_test6.** It still differs from Mesen in 34 of 600 frames: only $0010, plus two stack
  bytes in 2 frames. Every other position is worse. This is an open timing item, not part of RP8.
- **blargg shell byte.** It is now $16, like both cores (was $0B), as part of the exact RAM match.

**Nestopia.** No single line, dot and cut matches it exactly, even allowing a frame shift of ±2
(`fit/shifts.txt`).

- Its differences are mostly in the stack page ($1F2-$1FD), so it ends a frame at another point within
  the line, or takes interrupts at different dots.
- Its source (`NstPpu.cpp`) starts the PPU in a boot/vblank state.
- At equal frame numbers the new state is closer to Nestopia than the old one on every ROM (e.g.
  01-basics 1 → 106 frames).
- Under refcompare's loose measure (each frame may match at any offset within ±3), the old state agreed
  with Nestopia on many ROMs and the new one agrees with Mesen. Nestopia's loose counts fell to Mesen's
  old ones (`rp8/refcompare.txt`).
- Mesen was chosen, as the lead asked when the cores differ. NESdev "PPU power up state" supports it:
  "The PPU comes out of power and reset at the top of the picture".
- RP7's "near vblank" reading was wrong. The 11-step shell difference came from the dot offset and the
  frame cut, not from a start in vblank.
- Hardware varies: the VBL flag is random at power, and the CPU/PPU alignment differs between consoles.
  So this is one emulator's choice.

**Carried through.**

- **Proof.** `ppu_power_on` ensures `result ≡ replay.ppu_start`, and `replay::frame` implements the 240
  cut. `//core:nes` proved on the first build after the edit. The only proof change was the 241 → 240
  literal in the `frame_from-suc-some` lemma, plus a goal-name rename.
- **Unit test `vblank_wait`.** It is a hand-computed race test that counts from dot 0. It now puts the
  PPU at dot 0 itself, with a comment saying why; the power-on dot is fixed by the proved `ensures`.
  Unit tests pass.
- **Mutants (partial rerun, changed files' lists).** replay and ppu, 34 of 34 refused (`rp8/mutants/`).
  - The replay list's patterns now say 240.
  - New: `visible-cut-241`, `power-on-dot-27`, `power-on-dot-0-before-rp8`.
- **Reference tests:**
  - nestest: 5,004 states agree. Dormann: pass.
  - blargg $6000: 22 pass; **no ROM changed result either way**. Instruction counts are about 19,400
    lower, because the shell's first vblank wait ends sooner.
  - All 27 screen-ROM PNGs are byte-identical.
  - refcompare: pictures unchanged; RAM agreement as above (`rp8/refcompare.txt`).
- **Maze certificate.** It stays VALID with the same trace and frame count (1,216). 1,215 is still
  INVALID, and every tamper test gives the same answer as in Phase 4 (`rp8/replay-checks.txt`).

**Certificates issued before this commit** (Maze's first issue, 2119d72) were stated for the old start
state (dot 0) and frame boundary (241). The same certificate file now holds for the new definitions.
That was checked, not assumed.
