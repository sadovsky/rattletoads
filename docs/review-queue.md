# Review queue

AGENTS.md rule 6: every specification item and every new trusted assumption needs a person's review
before it counts. **Nothing below has been reviewed.** When a line is reviewed, move it to "Reviewed"
with the reviewer's name and date.

How to read it. Each line is one claim in the spec (`spec/specs/*.antt`). **Source** is the hardware
documentation it rests on: [NESdev] = the NESdev wiki page named, [6502] = the standard MOS 6502
instruction tables (as in the 6502.org/obelisk reference). The agent wrote the specs from these
sources; nobody has checked a line against them yet, and that check is what review is. **Evidence**
says what has been run against the claim; none of it replaces review, because the implementation is
proved equal to the spec, so a wrong spec would be implemented faithfully and only a reference test
could catch it:

- **N**: nestest automation mode, 5,004 states, compared with `nestest.log` (Nintendulator), CPU
  registers and cycles per instruction; the opcode table also checked against the log. Run on both
  flat memory and the NES bus.
- **D**: Klaus Dormann's 6502 functional test, all binary-mode sections ($01-$29) passed.
- **B**: blargg's CPU test ROMs on the NES bus (`results/phase2/blargg.md`); the ROM named passed.
- **M**: deliberately broken implementations refused by the proofs (`core/mutants-<file>.txt`). This
  shows the proof constrains the code, not that the spec is right.
- **T**: a compiled unit test in `core/src/tests.rt` (expected values written by the agent from the
  sources).
- **—**: no evidence beyond the proof.

## Awaiting human review

### CPU state and instruction frame

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| C1 | `Cpu.antt` | `Cpu` | Visible CPU state: A, X, Y, S, PC, flags C Z I D V N, and a cycle count. B and bit 5 are not state. | [NESdev] CPU registers; Status flags | N, D, T |
| C2 | `Cpu.antt` | `operand` | The k-th byte after the opcode is at PC + k, wrapping at 16 bits. | [6502] | N, D, M mutants.txt |
| C3 | `Cpu.antt` | `zero_of`, `negative_of`, `with_zn` | Z set iff the result byte is 0; N is its bit 7. | [NESdev] Status flags | N, D, M |
| C4 | `Cpu.antt` | `finish` | After an instruction, PC = (PC + size) mod 65536 and cycles grow by the cycles taken. | [6502] | N, D |
| C5 | `Cpu.antt` | `Machine`, `machine` | A step changes the CPU and the memory together. | — (modeling) | N |

### Memory and the NES bus

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| B1 | `Cpu.antt` | `Memory`, `byte_at` (flat) | Flat memory is 64 KiB; an address is taken mod 65536; reads have no side effects. | nestest automation mode, Dormann (both assume plain RAM) | N, D |
| B2 | `Cpu.antt` | `write` (flat) | A write sets the byte at address mod 65536. | as B1 | N, D, M store |
| B3 | `Cpu.antt` | `byte_at`, `write`, `touch` (nes) | On the NES variant, addresses are taken mod 65536, then the bus functions below. | — (modeling) | N (bus), B |
| B4 | `Bus.antt` | `bus_read`, `bus_write` | $0000-$1FFF: 2 KiB RAM, mirrored every 2048 bytes. | [NESdev] CPU memory map | N (bus), B, T, M bus |
| B5 | `Bus.antt` | `bus_read`, `bus_write` | $2000-$3FFF: the 8 PPU registers, mirrored every 8 bytes. | [NESdev] CPU memory map; PPU registers | T, M bus |
| B6 | `Bus.antt` | `bus_read`, `bus_write` | $4000-$4017: APU and I/O registers; $4016/$4017 controller ports. | [NESdev] CPU memory map; 2A03 | T, M bus |
| B7 | `Bus.antt` | `bus_read`, `bus_write` | $4018-$5FFF: nothing on an NROM board; reads give 0, writes ignored. | [NESdev] NROM (reads are really open bus, see A6) | T |
| B8 | `Bus.antt` | `bus_read`, `bus_write` | $6000-$7FFF: 8 KiB PRG RAM, always present, whatever the header says (decided 2026-12-19 so test ROMs can report there). | [NESdev] NROM ("Family Basic only" PRG RAM); blargg's readme ($6000 reporting) | B (all signed ROMs), T, M bus |
| B9 | `Bus.antt` | `bus_read`, `bus_write` | $8000-$FFFF: PRG ROM; writes ignored. | [NESdev] NROM | N (bus), B, T, M bus |
| B10 | `Bus.antt` | `pad_bit`, `strobe_write` | A $4016 write sets the strobe to bit 0; while the strobe is high, or as it goes high, both shift registers reload from the pads. | [NESdev] Standard controller; Controller reading | T, M bus |
| B11 | `Bus.antt` | `bus_read` ($4016/7) | A port read gives 64 + the low bit of its shift register (64 = open-bus bit 6 from the $40 high address byte). While the strobe is high it gives button A. | [NESdev] Standard controller; Open bus behavior | T, M bus |
| B12 | `Bus.antt` | `bus_touch`, `shifted_in` | A port read with the strobe low shifts that port's register right, filling with 1s (reads after 8 give 1). | [NESdev] Standard controller | T, M bus |
| B13 | `Bus.antt` | APU abstraction | **Marked abstraction:** APU writes stored; reads 0, $4015 included. $4014 starts no DMA (until Phase 3 increment 2). The PPU part of the Phase 2 abstraction is replaced by the P-lines below (2026-12-19). | — | T |
| B14 | `Bus.antt` | `bus_read`, `bus_touch`, `bus_write` ($2000-$3FFF) | PPU register = address mod 8; reads, read side effects and writes are `register_read`, `register_touch`, `register_write`. | [NESdev] CPU memory map; PPU registers | T, M bus, B instr_misc 03 ($2002 mirrored to $3FFA) |

### PPU registers and memory (`Ppu.antt`, Phase 3 increment 1, proposed 2026-12-19)

What it replaces: Phase 2's B13 PPU abstraction (writes stored per register, $2002 read from a value
the host set, other reads 0, no side effects).

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| P1 | `Ppu.antt` | `Ppu` | PPU state seen through the registers: ctrl, mask, status (bits 7-5), oam_addr, 256-byte OAM, v, t (15 bits), x (3 bits), w, the $2007 read buffer, the I/O latch, 2 KiB nametable RAM, 32-byte palette. | [NESdev] PPU registers; PPU scrolling | T |
| P2 | `Ppu.antt` | `coarse_x` … `scroll` | v and t are laid out fine Y (bits 12-14) · nametable (10-11) · coarse Y (5-9) · coarse X (0-4). | [NESdev] PPU scrolling | T, M ppu |
| P3 | `Ppu.antt` | `nametable_index` | $2000-$2FFF hold four 1 KiB tables in 2 KiB; $3000-$3EFF mirror $2000-$2EFF. Vertical mirroring (header byte 6 bit 0) maps table n to n mod 2, horizontal to n / 2. | [NESdev] PPU memory map; Mirroring | T, M ppu |
| P4 | `Ppu.antt` | `palette_index` | Palette: 32 bytes at $3F00, mirrored to $3FFF; $3F10/$14/$18/$1C are $3F00/$04/$08/$0C. Entries are 6 bits. | [NESdev] PPU palettes | T, M ppu |
| P5 | `Ppu.antt` | `vram_read`, `vram_write` | $0000-$1FFF reads CHR ROM, writes do nothing (no CHR RAM accepted). | [NESdev] PPU memory map; NROM | M cartridge (chr) |
| P6 | `Ppu.antt` | `register_write` r=0 | $2000 write: ctrl = value; t's nametable bits = value bits 0-1. | [NESdev] PPU scrolling ("$2000 write") | M ppu |
| P7 | `Ppu.antt` | `register_write` r=1, 3 | $2001: mask = value. $2003: oam_addr = value. | [NESdev] PPU registers | T |
| P8 | `Ppu.antt` | `register_write` r=4 | $2004 write: OAM[oam_addr] = value, then oam_addr + 1 mod 256. | [NESdev] PPU registers (OAMDATA) | T, M ppu |
| P9 | `Ppu.antt` | `register_write` r=5 | $2005 first write: t coarse X = value / 8, x = value mod 8; second: t fine Y = value mod 8, coarse Y = value / 8; each write flips w. | [NESdev] PPU scrolling | M ppu |
| P10 | `Ppu.antt` | `register_write` r=6 | $2006 first write: t = (value mod 64)·256 + t mod 256 (bit 14 cleared); second: t low byte = value, v = t; each write flips w. | [NESdev] PPU scrolling | T, M ppu |
| P11 | `Ppu.antt` | `register_write` r=7, `stepped` | $2007 write: PPU memory at v mod $4000 = value, then v += 32 if ctrl bit 2 else 1 (mod $8000). | [NESdev] PPU registers (PPUDATA) | T, M ppu |
| P12 | `Ppu.antt` | `register_read` r=2 | $2002 read gives status bits 7-5 and the latch's bits 4-0. | [NESdev] PPU registers (PPUSTATUS); Open bus behavior | T, M ppu, B instr_misc 03 passes its $2002-mirroring check |
| P13 | `Ppu.antt` | `register_touch` r=2 | Reading $2002 clears vblank (bit 7) and w. | [NESdev] PPU registers; PPU scrolling | T, M ppu |
| P14 | `Ppu.antt` | `oam_read` | $2004 read gives OAM[oam_addr], with bits 2-4 of attribute bytes (index mod 4 = 2) as 0; no increment. | [NESdev] PPU OAM ("unimplemented bits"); PPU registers | T, M ppu |
| P15 | `Ppu.antt` | `register_read`, `register_touch` r=7 | $2007 read below $3F00 gives the buffer, then the buffer takes the byte at v; at a palette address it gives the palette byte's 6 bits (bits 7-6 from the latch) and the buffer takes the nametable byte at v − $1000. v steps as P11. | [NESdev] PPU registers ("The PPUDATA read buffer") | T, M ppu, B cpu_exec_space_ppuio passes its $2007 check |
| P16 | `Ppu.antt` | latch | A write to any PPU register sets the latch to the value; a read sets it to the value read; write-only registers read as the latch. | [NESdev] Open bus behavior ("PPU open bus") | T, M ppu |

Choices in it that need review:

| # | Choice | Reason |
|---|---|---|
| P-A | The latch does not decay (real hardware loses it after about 600 ms). | Decay needs a time base; ppu_open_bus tests will fail on this. |
| P-B | Register accesses during rendering behave as outside it ($2004 reads, $2007 increments during rendering not modeled). | Rendering is increment 3. |
| P-C | Palette reads ignore the grayscale bit of $2001. | Rarely relevant; noted. |
| P-D | Power-up PPU state is all zero except the dot, 28 (RP8, user decision 2026-12-19: fitted to Mesen; before it was dot 0) (real: vblank often set, other registers unspecified). | Determinism; harnesses start from it. |
| P-E | Until increment 2 nothing sets vblank. The blargg runner sets vblank once per 29,781 CPU cycles as an unproved stand-in (`harness/blargg`). | Lets the Phase 2 ROMs run until the real timing lands. |
| P-F | **Spec edit made after a failed proof goal (AGENTS.md rule 3), awaiting human review.** Before (78ba725): a $2007 read at a palette address returned `vram_read ppu cart a + latch / 64 * 64`. Now (since 276b5c1): `vram_read ppu cart a % 64 + latch / 64 * 64`. The goal that failed was the `u8` overflow `vram_read.result + (latch / 64) * 64 < 2^8` in `register_read` (`results/phase3/palette-mod64-failing-build.txt`, reproduced 2026-12-19 by reverting the spec line and the code line). **The meaning is unchanged only for reachable states, not for all states.** Neither the spec's `Ppu` record nor the implementation's struct says palette entries are below 64 (they are `List ℕ` / `[u8; 32]`; the struct invariant `placed` covers scanline, dot, v, t and x only). They stay below 64 in every state reached from `ppu_power_on` (all zero) through the proved operations: the only write to `palette` is `vram_write`, which stores `value % 64`. For an arbitrary unreachable state with an entry ≥ 64, the old spec gave a value ≥ 256 (not a byte), and the new one drops bits 7-6 of the entry. Tests that set palette entries directly use values below 64. Rendering's `colour` reads `% 64` the same way; that was in the spec from the start, not added after a failure. A stated invariant (entries < 64) on the record would make the two equivalent everywhere; not added, since that would be a further spec change. | Keeps the register byte-valued without a new invariant; the reachable-state argument is above. |

### System timing (`Timing.antt`, Phase 3 increment 2, proposed 2026-12-19)

What it replaces: Phase 2's `run` stepped bare instructions with no PPU time and no interrupts
(System.antt, E5); the blargg runner's once-a-frame vblank stand-in (P-E). `run` stays for flat memory.

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| T1 | `Timing.antt` | `dot_step` | A frame is 262 scanlines of 341 dots (0-340); the position wraps 340 → next line, 261 → 0. | [NESdev] PPU frame timing; PPU rendering | M timing (frame-263-lines), T, B ppu_vbl_nmi 01 |
| T2 | `Timing.antt` | `status_after` | Vblank is set at dot 1 of scanline 241; vblank, sprite 0 hit and overflow are cleared at dot 1 of scanline 261. | [NESdev] PPU frame timing; PPU registers | M timing, T vblank_wait, B ppu_vbl_nmi 02, 03 (to one PPU clock) |
| T3 | `Timing.antt` | `dot_step`, `skip_now` (odd) | With rendering on (mask bit 3 or 4) an odd frame skips dot 340 of scanline 261 (339 → (0, 0)); the parity flips at each new frame. | [NESdev] PPU frame timing ("odd frames") | M timing, B ppu_vbl_nmi 09 passes; **10-even_odd_timing fails #3** ("clock skipped too late relative to enabling BG"): possible defect, open (see T-G) |
| T4 | `Timing.antt` | `nmi_output`, `dot_step` (NMI) | The NMI output is vblank AND ctrl bit 7, recomputed every dot, **except that it stays low during the first two dots of vblank ((241, 1) and (241, 2))**; a rising edge makes an NMI pending. So setting ctrl bit 7 later in vblank raises one at the next dot, and a $2002 read or NMI disable within the two dots prevents it. | [NESdev] NMI; PPU registers. **The two-dot lag is from blargg's ppu_vbl_nmi readme tables (05, 06, 08), measured on hardware, not from a NESdev statement** | M timing (nmi-no-lag, nmi-level-not-edge), T nmi_each_frame, B ppu_vbl_nmi 04-08 pass |
| T5 | `Ppu.antt` | `register_touch` r=2, `before_vblank` | A $2002 read when the next dot is (241, 1) reads vblank clear and stops it being set this frame (so no NMI). (A read in the next two dots reads it set and, by T4, prevents the NMI.) | [NESdev] PPU frame timing ("reading $2002 near vblank") | M timing (suppress-ignored), M ppu (suppress-on-any-read), T vblank_wait, B ppu_vbl_nmi 02, 06 pass |
| T6 | `Timing.antt` | `tick`, `access_cycles` | The instruction's data access happens after (base cycles − 1) CPU cycles, i.e. 3·that dots; base cycles from `spec/opcodes.csv`. | [6502] cycle tables (data access on the last cycle) | M timing (access-at-last-cycle-end, brk-6-cycles), B ppu_vbl_nmi 02-08 |
| T7 | `Timing.antt` | `tick` (NMI) | An NMI pending when the access point is reached is taken after the instruction (7 cycles, the `nmi` entry); one raised later is taken after the next instruction. | [NESdev] CPU interrupts ("polled before the last cycle") | M timing (nmi-sampled-late, nmi-not-cleared), T nmi_each_frame, B ppu_vbl_nmi 05 |
| T8 | `Timing.antt` | `finished` | After the instruction the PPU runs 3 dots per remaining cycle (3 dots per CPU cycle, NTSC). | [NESdev] Cycle reference chart | M timing (two-dots-per-cycle), T |
| T9 | `Bus.antt`, `Timing.antt` | `bus_write` $4014, `with_dma`, `dma_copy` | A $4014 write requests OAM DMA from page value·256; after the instruction the 256 bytes go to OAM from oam_addr on (wrapping), taking 513 cycles, 514 if the cycle count is then odd. | [NESdev] PPU OAM ("OAM DMA"), DMA | M timing, M bus, T oam_dma |

Choices in it that need review:

| # | Choice | Reason |
|---|---|---|
| T-A | Page-cross and taken-branch cycles are counted after the data access, so an indexed read of a PPU register that crosses a page is timed one cycle early. | Keeps the cycle table a plain lookup; such reads are rare. |
| T-B | Read-modify-write instructions access at their last cycle (their read is really 2 cycles earlier; the double write is not modeled). | Phase 2 choice A4; revisit if a test needs it. |
| T-C | The CPU/PPU alignment is fixed: an access happens on a dot boundary 3·k dots after power-on, and the PPU starts at (0, 0) of an even frame at power-on. Real consoles start in one of several alignments. | Determinism; blargg says some tests fail on some alignments. |
| T-D | The cycle parity for DMA is the parity of the CPU's cycle count (7 at power-on). | Which parity a console has is also an alignment. |
| T-E | DMA reads go through the side-effect-free bus read (reading registers by DMA has no effect); DMA does not delay a pending NMI. | Simplicity; DMC DMA and the APU are out of scope. |
| T-F | No IRQ source exists (no APU frame counter, no mapper IRQ). | Out of scope unless a test needs it; cpu_interrupts_v2 3-4 and 1-cli_latency need APU IRQs. |
| T-G | The odd-frame skip is decided by the rendering bits at the single dot (261, 339). blargg's ppu_vbl_nmi 10 shows hardware differs near that dot (enabling BG one PPU clock apart gives the same result on hardware, disabling does not); moving the check one dot later did not change the result. Left open: no documentation found that says what the hardware does. NESdev (checked 2026-12-19) gives the skip's place, (339, 261) → (0, 0), but not which sample of the rendering bits decides it; PPUMASK says "Toggling rendering takes effect approximately 3-4 dots after the write" (not modeled: vague, and a uniform delay cannot give the enable/disable asymmetry the test shows; vbl_nmi_timing 3.even_odd_frames passes without it). Open. | Possible spec defect, logged in `results/phase3/blargg.md`. |
| T-H | NMI does not hijack BRK or IRQ vectoring (an NMI during BRK's cycles waits for the next instruction boundary). | cpu_interrupts_v2 2-nmi_and_brk matches its table until the hijack rows. |
| T-I | The Reset button resets the CPU only; the PPU's reset ($2000/$2001 cleared, writes ignored for a frame) is not modeled. | The cpu_reset ROMs pass without it. |
| T-J | **Spec edits made after failed goals (AGENTS.md rule 3), awaiting human review.** (1) `dots` and `dma_copy` went from `abbrev` to `unfoldable` (attempt 9: with literal counts the tactic unrolled `dots 1539` and `dma_copy 256` and the goals did not close). `unfoldable` only stops tactics from unrolling; the defining equations are unchanged and are restated as lemmas proved by `refl` (`core/proofs/Lib.antt`), so the meaning is the same for all states. (2) `base_of opcode = get_or base_cycles opcode 0` was added and `access_cycles` uses it (attempt 7: a contract cannot name `get_or`); a definition by abbreviation, the same for all inputs. The ROM-driven NMI-lag change in the same diff is T4. | Neither edit changes what any definition denotes. |

### Rendering (`Render.antt`, Phase 3 increment 3, proposed 2026-12-19)

What it adds: the frame buffer and the rendering-time behaviour of v, sprite 0 hit and overflow (no
earlier spec had them). `dot_step` now takes the cartridge (for CHR) and draws each visible line.

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| RN1 | `Render.antt` | `bg_column`, `bg_table`, `bg_tile` | Background pixel x of a line uses tile column (v's coarse X − 2 + (x + fine X) / 8), wrapping into the horizontally adjacent nametable, coarse Y and fine Y of v, nametable byte at $2000 + table·$400 + coarse Y·32 + column. | [NESdev] PPU scrolling; PPU rendering (two tiles prefetched) | test `renders_a_line` (v two tiles ahead shows column 0 at x = 0); blargg text frames in `results/phase3/frames/` (look right to me, not compared with a reference) |
| RN2 | `Render.antt` | `bg_attribute` | Attribute byte at $23C0 + table·$400 + (coarse Y / 4)·8 + column / 4; its 2-bit field selected by bit 1 of coarse Y (shift 4) and bit 1 of the column (shift 2). | [NESdev] PPU attribute tables | blargg text frames only (all attribute 0); no direct test |
| RN3 | `Render.antt` | `pattern_pixel`, `bg_pixel` | A pattern row's pixel k is bit 7 − k of the low plane byte plus 2 × that bit of the high plane (8 bytes later); background tiles come from the table in ctrl bit 4, row = fine Y. | [NESdev] PPU pattern tables | `renders_a_line` (tile 1 low plane, tile 2 high plane); blargg text frames |
| RN4 | `Render.antt` | `bg_index`, `sprite_at` | mask bit 3 shows background, bit 4 sprites; bits 1 and 2 show them in the leftmost 8 pixels. | [NESdev] PPUMASK | `renders_a_line` (left column shown with bits 1-2 set); clipping itself only by mutants |
| RN5 | `Render.antt` | `in_range`, `sprite_row`, `height` | Sprite i (OAM bytes 4i..4i+3: Y, tile, attributes, X) is on line s when Y + 1 ≤ s < Y + 1 + height (8, or 16 with ctrl bit 5); attribute bit 7 flips it vertically. | [NESdev] PPU OAM | `renders_a_line` (Y = 0 sprites absent on line 0, present on line 1) |
| RN6 | `Render.antt` | `sprite_address` | 8x8 sprites use the pattern table in ctrl bit 3; 8x16 sprites take the table from tile bit 0 and tiles (tile & $FE), (tile & $FE) + 1 for the top and bottom halves. | [NESdev] PPU OAM ("byte 1") | mutants only (`sprite-table-bit-ignored`, `tall-sprites-ignored` refused); no test |
| RN7 | `Render.antt` | `sprite_pixel`, `sprite_found` | Sprite pixels cover X..X+7; attribute bit 6 flips horizontally; palette = 4 + attribute bits 0-1 (index 16 + 4·palette + pixel); attribute bit 5 puts it behind the background. | [NESdev] PPU OAM | `renders_a_line` (palette 4 index 18, behind-background sprite) |
| RN8 | `Render.antt` | `sprite_scan`, `pixel_index` | Only the first 8 sprites in range (OAM order) are drawn; the lowest-numbered opaque sprite pixel wins, then a behind-background sprite shows only where the background is transparent. | [NESdev] PPU sprite priority; PPU sprite evaluation | `renders_a_line` (ninth sprite not drawn; behind sprite shows over transparent background) |
| RN9 | `Render.antt` | `colour` | A pixel's colour is the palette byte of its index; index 0 (transparent everywhere) is the backdrop $3F00. | [NESdev] PPU palettes | `renders_a_line` (backdrop $3F00 where nothing is opaque) |
| RN10 | `Render.antt`, `Timing.antt` | `hit_at`, `put`, `status_after` | Sprite 0 hit: set at dot x + 1 of the first x where sprite 0's opaque pixel meets an opaque background pixel, x ≠ 255; cleared at (261, 1). | [NESdev] PPUSTATUS ("Sprite 0 hit") | `renders_a_line` (hit dot 13 for first overlap at x = 12; status bit 6 set at dot 13, not 12); blargg sprite_hit_tests 01-11 all pass. **Corrected 2026-12-19**: the first version also set the flag at dot 0 of every visible line (hit_dot 0 = none matched dot 0); found by sprite_hit_tests 01 #4, fixed by requiring 0 < hit_dot |
| RN11 | `Render.antt`, `Timing.antt` | `evaluated`, `ninth`, `overflow_dot`, `with_overflow` | **Changed 2026-12-19, awaiting human review.** Sprite overflow comes from the evaluation on line s (0-239), which finds the sprites with Y ≤ s < Y + height (drawn on s + 1); in-range sprites take 8 dots from dot 65, others 2; the flag is set at dot 129 + 2·(n − 8) when the ninth in range is found at OAM index n (rendering on). First version (more than 8 sprites drawn on line s, set at dot 1) was a defect, found by blargg sprite_overflow_tests 2 #5 and 3 #5. | [NESdev] PPU sprite evaluation (cycles 65-256, odd reads / even writes, steps 1-3); PPUSTATUS | blargg sprite_overflow_tests (`results/phase3/blargg-screen.md`); `renders_a_line` |
| RN12 | `Render.antt` | `increment_x`, `increment_y`, `copy_x`, `copy_y`, `scrolled` | With rendering on, on lines 0-239 and 261: coarse X increments at dots 8, 16, …, 256, 328, 336 (wrapping into the next nametable); Y increments at dot 256 (fine Y, then coarse Y, 29 → 0 with a vertical nametable switch, 31 → 0 without); dot 257 copies t's horizontal bits to v; dots 280-304 of line 261 copy t's vertical bits. | [NESdev] PPU scrolling | `renders_a_line` (coarse X increments at dot 8); the rest by mutants only; no test ROM yet |

Choices in it that need review:

| # | Choice | Reason |
|---|---|---|
| R-A | Each visible line is drawn whole at its dot 1, from v and fine X as they are then: scroll or register changes in the middle of a line take effect only from the next line. | Line-at-a-time keeps each loop small; mid-line effects are rare in NROM games. |
| R-B | The frame buffer holds palette bytes (NES colours 0-63); grayscale and emphasis bits (mask 0, 5-7) are not applied; with rendering off the line is the backdrop colour (not the colour at v when v points into the palette). | Simplicity; the host can apply grayscale/emphasis later. |
| R-C | Sprite overflow has no hardware bug: after the eighth sprite found, Y is read from byte 0 of each later sprite (hardware reads a diagonal of bytes), so the flag is set exactly when a ninth sprite is in range. | The lead's instruction: model the bug only if it is modeled; it is not. |
| R-D | Sprite evaluation reads OAM as it is at the line's dot 1 (no OAM corruption, no OAMADDR effects during rendering). | Rendering-time OAM quirks are not modeled. |
| R-E | No sprites on line 0 follows from the Y + 1 rule; the pre-render line does no sprite work. | As hardware. |
| R-F | CHR RAM power-on contents are zero (hardware: unspecified). | Deterministic runs; test ROMs load CHR before use. |

### Bus access log (`Bus.antt`, Phase 3 trace box, proposed 2026-12-19 17:58 UTC, before code was built on it)

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| BL1 | `Bus.antt`, `Replay.antt` | `logging`, `log`, `entry`, `logged`; `bus_touch` = `touch_effect` after `logged`, `bus_write` = `write_effect` after `logged` | Agent decision, awaiting review. Two new Bus fields. While `logging` is set, every touch and every write appends ((scanline·341 + dot)·2 + kind)·2^24 + address·256 + value to `log`, before its effect (value: the byte read, before the side effect, or the byte written). **With `logging` clear every definition means exactly what it did** (`logged` is the identity, `touch_effect` and `write_effect` are the old bodies, renamed); with it set, only `log` differs. Replay's start state has `logging = false`, `log = []`. What the log is **not**: a full cycle-by-cycle bus trace. Opcode, operand, pointer and stack-pull reads are not bus events in this model (M1) and are absent, and only the PPU position stamps an entry (the CPU cycle count is not in the memory model). | NESdev "CPU memory map" (the accesses), Timing.antt (the PPU position at each access) | — |

### Replay certificates (`Replay.antt`, Phase 4, proposed 2026-12-19, before it was built on)

What it adds: what a replay certificate means. `valid rom trace n address value` is true when `parse`
accepts the image, the machine from `boot` runs n frames of the trace on `tick`, and CPU RAM at
`address` holds `value` afterwards. No earlier spec is changed.

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| RP1 | `Replay.antt` | `boot`, `bus_start`, `ppu_start` | Agent decision, awaiting review. The start state is power-on (System.antt) with CPU RAM, PRG RAM, APU registers and the whole PPU zero (P-D), pads released. Real RAM is not zero at power-on, so a certificate holds for this start state only; a game that reads uninitialised RAM may behave differently on hardware. | Harness convention since Phase 2; NESdev "CPU power up state" (RAM contents unreliable) | the harnesses `nes_frames`, `blargg` start the same way |
| RP2 | `Replay.antt` | `frame`, `frame_from` | Agent decision, awaiting review. A frame boundary is the first instruction boundary with PPU scanline ≥ 241 after one with scanline < 241 (vblank start, rounded to an instruction). Frame 0 runs from power-on. This is how `nes_frames` cuts frames; reference emulators cut at a different point in the frame (libretro cores at the end of their `retro_run`), so frame numbers can differ by about one from theirs. | NESdev "PPU frame timing" | refcompare: our frames line up with Mesen/Nestopia at offset -2..-1 (`results/phase3/refcompare.md`) |
| RP3 | `Replay.antt` | `with_pad`, `replay` | Agent decision, awaiting review. Trace byte k is `pad1` (bit 0 A … 7 Right, the order the shift register reports) for the whole of frame k, set at the frame boundary; bytes past the end are 0; controller 2 stays released. Real input changes whenever the player presses; a movie format (e.g. BizHawk's) also changes input once per frame, at a point set by the emulator. | NESdev "Standard controller" | homebrew/maze trace wins on Mesen and Nestopia (frame 1215) |
| RP4 | `Replay.antt` | `frame_fuel` | A frame that does not reach a boundary within 30,000 instructions makes the certificate invalid. Never reached on a running NES: a frame is 29,781 CPU cycles and an instruction at least 2; NMI and DMA only add cycles. Makes the definition total; it can only reject, never accept, a trace. | NESdev "Cycle reference chart" | — |
| RP5 | `Replay.antt` | `holds`, `valid` | The completion predicate is one CPU RAM byte (address mod 2048) equal to a value, read without side effects. The ROM's identity is its bytes; the SHA-256 written in a certificate file is checked by the unproved CLI glue, outside the proof. | — | — |
| RP6 | `homebrew/maze`, `tools/asm6502.py` | the demonstration game | Agent decision, awaiting review. No prebuilt NROM homebrew game with a confirmed permissive licence was found (Shiru's games state none; pinobatch's are GPL, source only), so a tiny game was written here under the repository's MIT licence. Its ROM is rebuilt by `build.py` and not committed (the "no test ROMs in git" rule read strictly); the certificate pins its SHA-256. A certificate for a third-party game is still to do. | `results/phase4/replay.md` | — |
| RP7 | `Ppu.antt` P-D, `Replay.antt` RP1 | power-on PPU position | **Superseded by RP8 (2026-12-19).** Old text kept: Both reference cores start the PPU in or next to vblank. P-D starts it at scanline 0, dot 0. blargg's shell, which times the first vblank, stores a value 11 loop steps (about 200 cycles) from both cores (ours $0B, cores $16). Starting our PPU at scanline 241-261 gives $15. (The "near vblank" reading was wrong; see RP8.) | `results/phase3/refcompare.md` | local experiment in the frames harness, reverted |
| RP8 | `Replay.antt` `ppu_start`, `frame_from` (P-D, RP1, RP2) | power-on PPU position and frame boundary | **User decision 2026-12-19: match the reference cores. Fitted to emulators, not derived from documentation. Awaiting human review.** Before: the PPU starts at scanline 0, dot 0, and a frame ends at the first instruction boundary with scanline ≥ 241 after one below 241. After: the PPU starts at scanline 0, **dot 28** (even frame, vblank flag clear, every other field still zero), and a frame ends at the first boundary with scanline ≥ **240** after one below 240. The 7 power-on CPU cycles stay off the PPU clock; dot 28 stands for them and for where `tick` places an instruction's accesses. Evidence: over every frame from frame 0, CPU RAM equals Mesen's at the same frame number on 01-basics (150 frames), 01-vbl_basics (350), 02-vbl_set_time (360), sprite_hit 01.basics (300), 01-abs_x_wrap (140) and Maze (300); before, it matched only within ±3 frames. The blargg shell's power-on byte is now $16 like the cores (was $0B). Dots 61, 94 and 127 fit equally (a period of 11 CPU cycles); 28 is the smallest, and is close to Mesen's source (PPU reset to line −1 dot 340, then 8 reset CPU cycles with the PPU clocked, ending near line 0 dot 26). Mesen ends a frame at scanline 240 (its `SendFrame`), which is why the boundary moves. Nestopia matches no single position (best 132/150 on 01-basics; its differences are mostly in the stack page, so its frame ends elsewhere within the line); recorded, not fitted. NESdev "PPU power up state": "The PPU comes out of power and reset at the top of the picture", which supports Mesen's line 0, not a start near vblank. The VBL flag is random at power on hardware, and the CPU/PPU alignment varies between consoles, so this is one emulator's choice, not hardware truth. cpu_timing_test still differs from Mesen in 34 of 600 frames (only $0010 and two stack bytes): an open timing item, not caused by this change. All states, not only reachable ones: it changes the start state and the frame cut, so every certificate issued before this change used the old start state and frame boundary. | Mesen2 `NesPpu.cpp` `Reset` (`_scanline = -1; _cycle = 340`), `NesCpu.cpp` (8 reset cycles); NESdev "PPU power up state" | `results/phase4/power-on-fit.md`, fit scripts and per-ROM tables |
| RP9 | `Replay.antt` | `padded` | **Controller 2 (proposed 2026-12-20 05:00 UTC, before code).** Trace entry k gives both pads for frame k: controller 1 = entry mod 256, controller 2 = entry / 256 mod 256 (same bit order; `Bus.pad2`, read through $4017 as `Bus.antt` already models). An entry below 256 leaves controller 2 released, so every existing trace and certificate means exactly what it meant before. Reason: 11 of the user's TAS movies in the survey (`docs/tas-survey.md`) enter debug codes on controller 2 (allowed in the debug-code category). In code, `verify` keeps its byte trace (so `harness/check`'s claim is unchanged in form; it is rechecked again after this change) and `verify_pads2` takes 16-bit entries. | Bus.antt `pad2`; the survey movies | — |
| RP10 | `Replay.antt` | `bus_start_ram`, `boot_ram`, `valid_ram` | **Power-on RAM as a stated parameter (proposed 2026-12-20 06:40 UTC, before code).** `valid_ram ram rom trace n address value` is `valid` with CPU RAM at power-on given by the list `ram` (byte i at $0000 + i; a certificate file names a 2,048-byte image and its SHA-256, checked by the CLI glue). Everything else in the start state is RP1/RP8/TG2b's. `valid` itself is unchanged and keeps zero RAM, so every existing certificate means exactly what it meant. Reason: the survey (`docs/tas-survey.md`, class P) found movies that need the recording emulator's power-on RAM (Hollywood Squares seeds its random numbers from uncleared RAM; with zero RAM even QuickNES misses the ending). Hardware RAM at power-on is unreliable (NESdev "CPU power up state"), so no single image is right; the certificate states which one it assumes (for QuickNES movies, the fixed pattern QuickNES writes at load, dumped from the core and committed as data). PRG RAM, the PPU and palette stay as before. A certificate with a stated image is a claim about that start state only, said so in its file. In code, `verify_ram` takes the image as `[u8; 2048]` and a 16-bit trace; `verify` and `verify_pads2` are unchanged (so `harness/check`'s rechecked claim, about `verify`, is unchanged). | NESdev "CPU power up state" (RAM contents unreliable); the survey's class P | — |

### APU frame-counter IRQ (`Bus.antt`, `Timing.antt`; proposed 2026-12-20 01:45 UTC, before code)

Lead's request after the Dash Galaxy analysis (the game never writes $4017; it was also thought to
clear I, but the full trace showed I set at every instruction boundary, so the IRQ never fires there). Only the frame
counter's interrupt is modelled; length counters, envelopes, sweeps, the DMC and audio stay out.
Sources: NESdev "APU Frame Counter", "APU" ($4015), "IRQ", "CPU interrupts", "CPU power up state".

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| AF1 | `Bus.antt` | `frame_count`, `frame_delay`, `frame_irq` | The bus holds the frame counter: CPU cycles counted since power-on or the last $4017 write (`frame_count`), that write's delay (`frame_delay`, 0 at power-on) and the frame interrupt flag (`frame_irq`, clear at power-on). Mode and inhibit are bits 7 and 6 of the stored $4017 value (0 at power-on: 4-step mode, IRQ enabled; NESdev "CPU power up state": $4017 = $00, "frame IRQ enabled"). Choice: the sequence starts at power-on (count 0), which NESdev does not state. | NESdev "CPU power up state" | — |
| AF2 | `Timing.antt` | `advance`, `apu_run`, `frame_next` | For each CPU cycle (3 PPU dots, everywhere `advance` runs dots: before the access, after it, in OAM DMA, in an interrupt entry) the count grows by 1; it counts from the start of the $4017 write's cycle. In 4-step mode with inhibit clear the flag is set when the count reaches t, t + 1 and t + 2, t = delay + 29829, and again every 29830 cycles ("the interrupt flag is set every 29830 CPU cycles"; NESdev's table asserts it on three consecutive cycles, APU 14914 GET and PUT and 0). In 5-step mode it is never set. **Revised 02:30 UTC, before commit:** the first proposal set the flag on the middle cycle only and with delays 3/4; blargg's apu_test 6-irq_flag_timing (flag first set 29831 clocks after the write, last set 29833) and 4-jitter rejected it ("Flag first set too late", "Frame irq is set too late"), so the three set cycles are modelled and the delays fitted (AF4). | NESdev "APU Frame Counter"; blargg apu_test 4, 6 | `results/phase6/irq/apu_test.txt` (first proposal), `apu_test-final.txt` |
| AF3 | `Bus.antt` | `bus_read`, `touch_effect` at $4015 | A read of $4015 gives 64 when the flag is set, else 0 (bits 0-4 are length-counter and DMC status, 0 because none is modelled, as before; bit 7, DMC IRQ, 0; bit 5, open bus, 0 as for other unmapped bits here). Its side effect clears the flag. **Simplification:** "If an interrupt flag was set at the same moment of the read, it will read back as 1 but it will not be cleared" is not modelled separately: a set at the access count happens before the read (and is cleared by it); with the three set cycles this is what apu_test 6's subtests 4 and 5 accept. | NESdev "APU" (status) | — |
| AF4 | `Bus.antt` | `write_effect` at $4017 | A write of $4017 stores the value (as before), clears the flag if bit 6 (inhibit) is set, and restarts the sequence: count 0 and delay 2 when the APU's cycle count (`apu_odd`, cycles run since power-on) is even, 3 when odd. NESdev: the effects come "3 CPU cycles after the write cycle" during an APU cycle and 4 between (the same one-cycle difference; our count starts at the write's own cycle, hence 2/3). **Fitted, not stated:** which parity takes the longer delay and the absolute offset come from blargg's apu_test 4-jitter and 6-irq_flag_timing, which pass with this choice; the opposite parity is a mutant those tests must refuse. Whether a write with inhibit clear clears the flag is not stated; here it does not. | NESdev "APU Frame Counter" | — |
| AF5 | `Timing.antt` | `tick`, `with_irq` | The IRQ line is the frame flag (level-sensitive). It is sampled where NMI is (end of the instruction's second-to-last cycle, step 2). After the instruction (and DMA), if no NMI is taken, the line was asserted at the sample, and the I flag allows it, the CPU takes the IRQ (`Stack.antt` `irq`: push PC and P with B clear, I set, vector $FFFE, 7 cycles). The I flag used is the one before the instruction for CLI, SEI and PLP ("they change the I flag after polling for interrupts") and the one after it otherwise (RTI: "affects IRQ inhibition immediately"). NMI has priority; a still-asserted IRQ is taken after the next instruction. | NESdev "IRQ", "CPU interrupts" | — |

### Rechecked verifier claim (`harness/check/specs/Lib.antt`; proposed 2026-12-19 23:05 UTC, before it was built on)

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| RC1 | `harness/check/specs/Lib.antt` | `Reading`, `Exits`, `Accepted`, `Ended`, the input layout | What the program `nes_check` claims of its system calls: every call is a read of standard input (`always`), and exit status 0 only when the last call was a read that gave 0 (input ended) and all bytes read decode (frames: bytes 0-3, address: 4-5, value: 6, trace length t: 7-10, trace: next t bytes, image: the rest; little-endian; missing bytes read as 0) to a certificate that `Replay.valid` accepts. Nothing is claimed for other statuses. | — (definition; the layout is ours) | — |

### Third-party game (Thwaite) findings, 2026-12-19: not spec changes

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| TG1 | `Timing.antt` T-lines (access placement, two-dot NMI lag), RP8 | NMI and `$2002` read alignment within a cycle | **Finding, model limit, not changed.** With RP8's start (dot 28), Thwaite takes its frame-6 NMI one instruction earlier than Mesen: return address $C350 against $C353. The only RAM effect is a stale stack byte ($01F5, 203 of 5,300 frames). Thwaite fits Mesen exactly at start dots 29-34 (period 21 = its `BIT $2002` loop); blargg's shells pin dot 28. No integer start dot fits both. Tried in a scratch tree, each proved: NMI lag 2, 4 and 5; the access placed 1 or 2 dots into its cycle with lags 1-3; DMA parity flipped. Every variant that fits Thwaite breaks blargg ppu_vbl_nmi 05, 06 or 08, which pass now, and NESdev gives no sub-cycle placement to settle it. So the whole-dot model with accesses at the start of the cycle cannot match Mesen's in-cycle read and NMI-poll times on both. The current model is kept. | NESdev "NMI", "PPU frame timing" | `results/phase4/thwaite.md`, `results/phase4/thwaite-timing/` |
| TG2 | `Ppu.antt` P-D, `Replay.antt` `ppu_start` | power-on palette RAM | **Superseded by TG2b (user decision 2026-12-19).** Old text: **Finding, not changed.** P-D makes palette RAM zero. Mesen fills it with a power-on table, so while Thwaite has not yet written the palette (frames 0-4), Mesen's screen is green (entry 0 = $09) and ours is colour $00. Picture only, no RAM effect. NESdev: palette contents at power-up are unspecified. Changing it would change every certificate's start state, which is the user's call. | NESdev "PPU power up state" | `results/phase4/thwaite-compare.txt` (frames 0-4) |
| TG2b | `Replay.antt` `ppu_start` (P-D, RP1); `core/src/ppu.rt` `ppu_power_on` | power-on palette RAM | **User decision 2026-12-19: match the reference cores. Fitted to an emulator; hardware leaves it unspecified. Awaiting human review.** Written 23:20 UTC, before the code. Before: the 32 palette bytes are 0 at power-on. After: they are Mesen2's power-on table, in order $09 $01 $00 $01 $00 $02 $02 $0D $08 $10 $08 $24 $00 $00 $04 $2C $09 $01 $34 $03 $00 $04 $00 $14 $08 $3A $00 $02 $00 $20 $2C $08 (Mesen2 `Core/NES/NesPpu.cpp`, constructor, `paletteRamBootValues`, copied when RAM power-on state is not "random"; its comment: "matches blargg's old palette test rom"; `Reset` does not reload it). NESdev "PPU power up state": "The contents of the palette are unspecified at power on and unchanged at reset" (no values given). Every other field of P-D is unchanged. All states, not only reachable ones: it changes the start state, so every certificate is reissued; certificates before this change used a zero palette. The palette only feeds the picture and $2007 reads of $3F00-$3FFF, so a game that never reads the palette back keeps the same RAM. | Mesen2 `NesPpu.cpp`; NESdev "PPU power up state" | proved at the third build (`results/phase6/tg2-build*.txt`; two failures were a missing `◌∷◌` import); 3 mutants in `core/mutants-ppu.txt`; Maze and Thwaite certificates valid at the same frame counts and earliest frames (1216, 3428), tamper variants as before (`results/phase6/tg2/replay-checks.txt`); blargg $6000 results unchanged; Thwaite against Mesen: pictures now equal in 5,298 of 5,300 frames (5,294 before; frames 1-4 now match, frame 0 differs in 256 pixels, one line), RAM unchanged (`results/phase6/tg2/thwaite-compare.txt`) |
| TG3 | `Replay.antt` frame boundary | frame cut granularity | **Finding, not changed.** A frame ends at the first instruction boundary at or after scanline 240. Mesen ends it at the exact dot. At frame 170 of the Thwaite trace, one loop counter ($0001) is one step ahead of Mesen and rows 145-149 of the picture differ (632 pixels). The next frame agrees again. Inherent in an instruction-step model. | — | `results/phase4/thwaite-compare.txt` |
| DG1 | `Timing.antt` T5, `tick` access placement (TG1) | $2002 read race at vblank, Dash Galaxy loads | **Finding, not changed (2026-12-20).** Dash Galaxy waits for vblank during level loads (NMI off, I set) with `LDA $2002 / BPL` at $93F6. With the v7 inputs (one frame added at power-on), at our frames 5288 and 16410 that `LDA` starts at scanline 240, dot 333, so its read (fourth cycle) is at (241, 1): by T5 (NESdev "PPU frame timing": a read one PPU clock before vblank reads it clear and the flag is not set that frame) it reads 0 and the flag stays clear, and the loop waits a whole frame more (4,254 more polls). Mesen and QuickNES, which make the read later in the CPU cycle, read the flag set and finish the load a frame earlier. Same cause as TG1: our accesses are at the start of the CPU cycle in whole dots, and no placement fitted Thwaite and blargg's NMI tests together. Ruled out by the trace: the APU frame IRQ (I is set through the load, so no IRQ can be taken), $4015 (no read in the load), OAM DMA and NMI timing (NMI is disabled in the load). On hardware the CPU/PPU alignment varies per power-on, so either outcome can happen on a console. Consequence: the certificate's trace is retimed by one inserted frame at each such load (`docs/dash-galaxy.md`). | NESdev "PPU frame timing"; our trace `nes_frames … trace` | `results/phase6/dash-galaxy/` |

### Unofficial opcodes (`Unofficial.antt`, `Decode.antt`, `spec/opcodes-unofficial.csv`; written 2026-12-19 22:45-22:55 UTC)

Order of work, stated plainly: these lines were written while the first builds ran, not before. Nothing
was committed before them, and the proof, nestest and blargg results below came after. Sources:
[W1] NESdev wiki "CPU unofficial opcodes"; [W2] NESdev wiki "Programming with unofficial opcodes";
[64doc] nesdev.org 6502_cpu.txt (West and Mäkelä), whose per-mode cycle tables were read locally
(sha256 f6dec27c…); [T] nesdev.org undocumented_opcodes.txt (Offenga, 1997). Evidence key as above,
plus **U**: `homebrew/unoffcheck` (ours) compared with Mesen and Nestopia, all 20 checksum bytes
equal in the final RAM (`results/phase6/unofficial/unoffcheck-*.txt`).

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| U1 | `opcodes-unofficial.csv` | 85 rows | Encodings, sizes, base cycles and page-cross penalties of the opcodes below: 6 implied NOPs, 5 immediate NOPs ($80 $82 $89 $C2 $E2), NOP zp ×3, zp,X ×6, abs ×1, abs,X ×6 (+1 on a page cross); LAX ×6; SAX ×4; SBC $EB; ANC ×2, ALR, ARR, AXS; SLO RLA SRE RRA DCP ISB × 7 modes each (zp 5, zp,X 6, abs 6, abs,X 7, abs,Y 7, (zp,X) 8, (zp),Y 8, no page-cross dependence). | [T] table; [W2]; [64doc] opcode map | N (the 76 unofficial opcodes nestest runs: mnemonic, size, cycles all agree) |
| U2 | `Unofficial.antt` | `lax` | LAX = a read instruction (frame, page-cross cycle and read side effects as LDA) that loads A and X with the byte; N, Z from it. | [W2] "LDA then TAX"; [64doc] read-instruction tables list LAX | N, B 04-09 |
| U3 | `Unofficial.antt` | `ign` | A NOP with an operand = a read instruction whose value is dropped: the read (and the page-cross extra read of abs,X) happens, no register or flag changes. | [W2] IGN "Reads from memory at the specified address and ignores the value. Affects no register nor flags"; [64doc] read tables list NOP | N, B 03-07 |
| U4 | `Unofficial.antt` | `sax` | SAX = a store (as STA) of A AND X; no flags. [T] says N,Z; [W2] says "As with STA and STX, no flags are affected", which the spec follows. | [W2]; [64doc] write tables list SAX | N (P agrees after every SAX), B 04, 06, 08 |
| U5 | `Unofficial.antt` | `slo`, `rla`, `sre`, `rra`, `dcp`, `isb` | Read-modify-write in the official frame (`modify`: extra read in the indexed modes, read side effect, old byte written back, then the new byte), in all 7 modes; then: SLO = ASL then ORA (C from the shift), RLA = ROL then AND, SRE = LSR then EOR, RRA = ROR then ADC with the carry ROR shifted out, DCP = DEC then CMP with A (N, Z, C as CMP), ISB = INC then SBC. | [W2] ("Equivalent to DEC value then CMP value" etc.); [64doc] RMW tables for abs,X, abs,Y and (zp),Y list these six and show the double write | N, B 04-09, cpu_dummy_writes (both now pass) |
| U6 | `Unofficial.antt` | `anc`, `alr`, `arr`, `axs` | ANC = AND, then C = bit 7. ALR = AND, then LSR A. ARR = AND, then ROR A (old C into bit 7), C = bit 6 and V = bit 6 XOR bit 5 of the result, N and Z from it. AXS: X = ((A AND X) − byte) mod 256, N and Z from it, C = (A AND X) ≥ byte (no borrow, as CMP), V unchanged. | [W1]/[W2]; ARR's C and V in [W2], [T] and [64doc] agree; AXS "without borrow, and updates NZC" [W2], "does not affect the V flag" [64doc] | U (every A, operand and C; X = A XOR $A5). Not in nestest; blargg 03 stops at $AB before reporting. |
| U7 | `Decode.antt` | `table` | $EB decodes to the official SBC immediate. | [T] "The same as the legal opcode $E9"; [64doc] | N |
| U8 | `Decode.antt` | `table` (None entries) | Left undefined (`step` says nothing; the runner stops): the 12 jam opcodes, and ANE $8B, LXA $AB, SHA $93 $9F, SHX $9E, SHY $9C, TAS $9B, LAS $BB. The sources call $8B and $AB unpredictable ([W2]: "depends on analog effects"; [64doc] marks that part "not accurate ... a fairy tale"), give the SHx family a value that a DMC DMA can change ([W2]), and give LAS and TAS a formula only in [T] and the fairy-tale part of [64doc]. | as stated | B 03 stops at $AB, B 07 at $9C |
| U9 | `core/src/step.rt`, `timing.rt`, `system.rt` (implementation contracts, not spec) | `step` bound | An instruction now takes up to 8 cycles (RMW in (zp,X) and (zp),Y), so `step`'s proved bound became `cycles ≤ old + 8` (was 7), `tick`'s `≤ old + 529` (was 528), `run`'s requires `cycles + 8·limit < 2^63` (was 7), and `finish` accepts `taken < 9`. | follows from U1 | proved |

### Cartridge (iNES)

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| R1 | `Cartridge.antt` | `parse` | Rejects, checked in this order: shorter than 16 bytes; magic not "NES" $1A; NES 2.0 (byte 7 bits 2-3 = 2); VS/PlayChoice bits; trainer; four-screen; mapper ≠ 0; PRG units not 1 or 2; CHR units ≠ 1; file length ≠ 16 + 16384·PRG + 8192. | [NESdev] iNES; NROM | T (every reason), M cartridge, B (MMC1, CNROM, CHR RAM rejected), N (nestest accepted) |
| R2 | `Cartridge.antt` | `parse` | Header bytes 8-15 are ignored; mirroring from byte 6 bit 0, battery from bit 1. | [NESdev] iNES | T |
| R3 | `Cartridge.antt` | `prg_byte` | CPU $8000 + o reads ROM byte 16 + (o mod PRG size), so 16 KiB images mirror at $C000. | [NESdev] NROM | N (bus, 16 KiB image), B (32 KiB images), T, M cartridge |
| R4 | `Cartridge.antt` | `chr_byte` | CHR offset o reads ROM byte 16 + PRG size + o. | [NESdev] iNES | T |
| R5 | `Cartridge.antt`, `Ppu.antt` | `parse`, `pattern_byte`, `vram_read`, `vram_write` | **Changed 2026-12-19 (Phase 3 increment 4), awaiting human review.** CHR units = 0 is accepted (the file then has no CHR data; length 16 + 16384·PRG) and means 8 KiB of CHR RAM at PPU $0000-$1FFF, held in the PPU, zero at power-on, read and written through $2007 and read by rendering. Replaces R1's "CHR units ≠ 1" rejection by "CHR units not 0 or 1", and P5's "writes do nothing" for CHR RAM carts. | [NESdev] iNES ("Size of CHR ROM in 8 KB units (value 0 means the board uses CHR RAM)"); NROM ("Most emulators support CHR RAM" on NROM though no licensed board had it); PPU memory map || test `chr_ram` ($2007 write and buffered read back), `ines_headers`; 27 blargg ROMs that need CHR RAM now run (`results/phase3/blargg-screen.md`) |
| R6 | `Cartridge.antt`, `Bus.antt` | `Cartridge` (`mapper`, `chr_units`, `chr_bank`), `parse`, `chr_byte`, `cart_write`, `write_effect` | **CNROM (iNES mapper 3), proposed 2026-12-19 23:35 UTC, before code; user decision (certificate for the user's Dash Galaxy TAS, a CNROM game). Awaiting human review.** Before: mapper ≠ 0 is rejected (R1); CHR offset o reads ROM byte 16 + PRG size + o (R4); CPU writes to $8000-$FFFF do nothing. After: (1) `parse` also accepts mapper 3 with PRG units 1 or 2 and CHR units 1, 2 or 4 (CHR ROM only; 0 and 3 are rejected with `chr_size`); mapper 0 rules unchanged. (2) The cartridge holds `mapper`, `chr_units` (header byte 5) and a CHR bank register `chr_bank`, 0 at power-on. (3) CHR offset o reads ROM byte 16 + PRG size + 8192·chr_bank + o (for mapper 0, chr_bank stays 0, so R4 is unchanged). (4) On mapper 3, a CPU write of v to any address a in $8000-$FFFF sets chr_bank = (v AND prg_byte(a − $8000)) mod chr_units; on mapper 0 the write does nothing, as before. The AND is the bus conflict: NESdev CNROM: "The original CNROM board is always subject to AND-type bus conflicts: the effective value is the value being written bitwise-AND'd with the PRG-ROM content at the address being written to"; iNES 1.0 headers carry no submapper, so the original board's behaviour is modelled (submapper 1, "no bus conflicts", is not represented). Bits: NESdev's register diagram puts CHR A13-A14 in data bits 0-1; with fewer than 4 banks the unused high line is not connected, which `mod chr_units` expresses for 1, 2, 4. Power-on bank 0 is a modelling choice: NESdev's CNROM page does not state it, and "PPU power up state" says CHR bank values are unspecified in almost all mappers; Mesen and QuickNES start at bank 0. A program whose bank writes always match the ROM byte (the usual bus-conflict table) behaves the same with and without conflicts; the Dash Galaxy check reports whether it does (it does: its bank writes use `LDA $931D,X / STA $931D,X` on the table 00 01 02 03, so v AND ROM = v). All states: changes the cartridge record and the write map; NROM behaviour (every existing certificate, test and mutant) is unchanged because chr_bank is 0 and writes to ROM are ignored for mapper 0. | NESdev "CNROM", "Bus conflict", "INES", "PPU power up state" | proved at the first build (`results/phase6/cnrom-build1.txt`); unit test `cnrom` (bank select, AND conflict, modulo, rejections, NROM unchanged); 11 mutants (`mutants-cartridge.txt`, `mutants-bus.txt`, `cnrom-*`); blargg's CNROM ROM `cpu_dummy_reads` now runs and prints Passed, last 10 frames identical to Mesen and Nestopia (`results/phase6/cnrom/cpu_dummy_reads.txt`); every other blargg result and both certificates unchanged (`results/phase6/cnrom/`) |
| R7 | `Cartridge.antt`, `Bus.antt`, `Ppu.antt` | `prg_bank`, `single`, `page`, `prg_index`, `cart_write`, `cart_low_write`, `nametable_index` | **Discrete mappers (proposed 2026-12-20 04:10 UTC, before code).** Sources: NESdev "UxROM" (oldid 24147), "AxROM" (24152), "Color Dreams" (24575), "NINA-003-006" (22985), "INES Mapper 071" (21755). iNES 1.0 only (NES 2.0 and so submappers stay rejected). Register value at power-on is not stated on any of these pages: **choice**, all registers 0 (bank 0, one-screen page 0). Accepted sizes (PRG units of 16 KiB / CHR units of 8 KiB): 2 UxROM PRG 2, 4, 8, 16 / CHR RAM; 7 AxROM PRG 2, 4, 8, 16 / CHR RAM; 11 Color Dreams PRG 2, 4, 8 / CHR 1, 2, 4, 8, 16; 79 NINA-03/06 PRG 2, 4 / CHR 1, 2, 4, 8; 71 Camerica PRG 2, 4, 8, 16 / CHR RAM. **UxROM (2):** $8000-$BFFF 16 KiB bank `prg_bank`, $C000-$FFFF fixed to the last bank; a write to $8000-$FFFF sets `prg_bank` = (v AND the ROM byte) mod PRG units. Bus conflicts: "The original UxROM boards used by Nintendo were subject to bus conflicts"; iNES (submapper 0) "behavior unknown": **choice, AND-type**, as for CNROM. All 8 bits are used (the emulator convention, "treat this as a full 8-bit bank select register"), reduced mod the bank count. **AxROM (7):** one 32 KiB bank at $8000 = (v mod 8) mod (PRG units / 2); bit 4 selects the 1 KiB CIRAM page used for all four nametables (single-screen mirroring; the header's mirroring bit is ignored). Which value selects which page is not stated: **choice**, 0 = the first KiB. Bus conflicts: submapper 0 "emulators shouldn't emulate bus conflicts": **none**. **Color Dreams (11):** w = v AND the ROM byte ("All commercially-released games are subject to bus conflicts"); 32 KiB PRG bank = (w mod 4) mod (PRG units / 2); 8 KiB CHR bank = (w / 16) mod CHR units; bits 2-3 (lockout defeat) ignored ("not necessary for emulator implementation"). **NINA-03/06 (79):** register at addresses matching 010x xxx1 xxxx xxxx, i.e. $4000-$5FFF with A8 set ($41xx, $43xx, ... $5Fxx); 32 KiB PRG bank = (v / 8 mod 2) mod (PRG units / 2), CHR bank = (v mod 8) mod CHR units; no bus conflicts (not in ROM space). Writes to $8000-$FFFF do nothing (FCEUX's extra CNROM switch is an emulator quirk, not modelled). **Camerica (71):** $8000-$BFFF 16 KiB bank, $C000-$FFFF fixed to the last; a write to $C000-$FFFF sets the bank = v mod PRG units (bits 3-0 on the BF9093; fewer bank lines on smaller boards, the same as mod for the sizes accepted); no bus conflicts ("Subject to bus conflicts: No"). Fire Hawk's one-screen register at $8000-$9FFF is **not modelled** (it needs submapper 1; other games write $00 to $8000, which must not change mirroring). Reads of $4020-$5FFF still give 0 (open bus not modelled). | NESdev pages above | — |

### Dummy accesses (`Modes.antt`, `Decode.antt`, `Store.antt`, `Modify.antt`; proposed 2026-12-19, Phase 3)

What it changes: the memory side of every read instruction, every store and every read-modify-write
on the NES bus (flat memory has no side effects, so nestest/Dormann semantics are unchanged). The CPU
side (registers, flags, cycles) is unchanged. Needed for instr_misc 03-dummy_reads and for a correct
bus-access order with PPU registers and controllers.

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| D1 | `Modes.antt`, `Decode.antt` | `dummy_address`, `read_touch` | A read in abs,X, abs,Y or (zp),Y that crosses a page first reads at the uncorrected address (right address − $100), then at the right one. | [NESdev] CPU addressing modes / 6502_cpu.txt cycle tables ("read from effective address, high byte invalid; fix the high byte"); instr_misc readme | — |
| D2 | `Store.antt` | `store`, `dummied` | A store in abs,X, abs,Y or (zp),Y always reads first: at right address − $100 when indexing carried, else at the right address. | [NESdev] 6502_cpu.txt ("read from effective address" before the write, page boundary fixed or not) | — |
| D3 | `Modify.antt` | `modify` | A read-modify-write (ASL, LSR, ROL, ROR, INC, DEC) reads the byte (abs,X first doing the extra read as D2), writes the old value back, then writes the new one. | [NESdev] 6502_cpu.txt (read-modify-write: "write the value back to effective address, and do the operation on it; write the new value"); CPU unofficial / "Visual6502" double write | — |

Choices in it that need review:

| # | Choice | Reason |
|---|---|---|
| D-A | The extra read and the real access happen at the same PPU time (the instruction's data access point, T-A), not one CPU cycle (3 dots) apart; likewise the two writes of a read-modify-write. | Keeps the per-instruction system step; only ordering, not spacing, is modeled. |
| D-B | **Changed 2026-12-19.** The instruction reads its operand bytes, pointer and value from memory as the extra read left it (`before_read`, `dummied` then `modify_at`). Hardware fetches the operand bytes and pointer before the extra read; the two differ only for code or pointers in register space (out of scope, D-C). The first version took everything from memory before the extra read; instr_misc 03 failed #3 (LDA abs,X) and #10 (ROL abs,X) with it, since there the extra read of $2002 must clear vblank before the real read of its mirror. | Value after the extra read is what hardware does (D1, D3); re-reading operands keeps each instruction's proof unchanged. |
| D-C | Other dummy accesses are not modeled: (zp,X)'s read of the unindexed zero-page address, zp,X / zp,Y's read before indexing, implied and stack instructions' reads of the next byte or the stack, branch and JMP dummy fetches. | On NROM those reads hit RAM or ROM, which have no read side effects, except code running from I/O space (cpu_exec_space), out of scope. |

### Addressing modes

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| A1 | `Modes.antt` | `Mode`, `size` | Nine operand modes: imm, zp, zp,X, zp,Y, abs, abs,X, abs,Y, (zp,X), (zp),Y; sizes 2, 2, 2, 2, 3, 3, 3, 2, 2. | [6502] | N, D |
| A2 | `Modes.antt` | `word`, `pointer_at` | Addresses are little-endian; a page-0 pointer at p takes its high byte from (p + 1) mod 256. | [6502]; [NESdev] CPU addressing modes | N, D, M mutants.txt |
| A3 | `Modes.antt` | `address` | zp,X and zp,Y wrap mod 256; abs,X, abs,Y and (zp),Y add the index mod 65536; (zp,X) indexes the pointer location mod 256. | [NESdev] CPU addressing modes | N, D, B instr_misc 01-abs_x_wrap, M mutants.txt |
| A4 | `Modes.antt` | `crosses` | A page is crossed when the base's low byte + index ≥ 256 (abs,X, abs,Y, (zp),Y only). | [6502] | N (cycles), M mutants.txt |
| A5 | `Modes.antt` | `read_cycles`, `read_taken` | Reads take 2, 3, 4, 4, 4, 4, 4, 6, 5 cycles in the modes above, +1 on a page cross. | [6502] | N (cycles), M mutants.txt |
| A6 | `Modes.antt` | `write_cycles` | Stores take 3, 4, 4, 4, 5, 5, 6, 6 cycles (zp … (zp),Y); indexed stores always pay the extra cycle. | [6502] | N (cycles), M store |
| A7 | `Modes.antt` | `modify_cycles` | Read-modify-write: zp 5, zp,X 6, abs 6, abs,X 7, no page-cross dependence. | [6502] | N (cycles), M modify |

### Instructions

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| I1 | `Load.antt` | `lda`, `ldx`, `ldy` | Load the operand into the register; Z, N from it. | [6502] | N, D, B 03-09 official, T, M mutants.txt |
| I2 | `Store.antt` | `sta`, `stx`, `sty` | Write the register to the operand address; no flags. | [6502] | N, D, B 04-09 official, T, M store |
| I3 | `Transfer.antt` | `tax`, `tay`, `txa`, `tya`, `tsx` | Copy the register; Z, N from the value; 1 byte, 2 cycles. | [6502] | N, D, B 02, T, M mutants.txt |
| I4 | `Transfer.antt` | `txs` | S = X; no flags; 1 byte, 2 cycles. | [6502] | N, D, B 02, M mutants.txt |
| I5 | `Arith.antt` | `adc`, `sum_of`, `add_with_carry` | A = (A + M + C) mod 256; C = sum ≥ 256; Z, N from A. | [6502] | N, D, B 03-09 official, T, M arith |
| I6 | `Arith.antt` | `overflow_of` | V set when both operands have the same sign and the result's sign differs. | [6502]; [NESdev] Status flags | N, D, T, M arith |
| I7 | `Arith.antt` | `sbc` | SBC is ADC of 255 − M (A − M − (1 − C); C = no borrow). | [6502] | N, D, B 03-09 official, T, M arith |
| I8 | `Arith.antt` | decimal | The D flag is stored but never used: the 2A03 has no decimal mode. | [NESdev] CPU ("decimal mode disabled") | N, D (control: decimal check traps), B 02 (SED/CLD) |
| I9 | `Compare.antt` | `cmp`, `cpx`, `cpy` | C = register ≥ M; Z = register = M; N = bit 7 of (register − M) mod 256; nothing else changes. CPX, CPY: imm, zp, abs only. | [6502] | N, D, B 03-09 official, T, M compare |
| I10 | `Logic.antt` | `and`, `ora`, `eor` | A = A AND/OR/XOR M; Z, N from A. | [6502] | N, D, B 03-09 official, T, M logic |
| I11 | `Logic.antt` | `bit` | BIT (zp, abs): Z = (A AND M = 0); N = M bit 7; V = M bit 6; A unchanged. | [6502] | N, D, B 04, 06, T, M logic |
| I12 | `Modify.antt` | `asl`, `lsr` | ASL: C = bit 7, result 2v mod 256. LSR: C = bit 0, result v/2. Z, N from the result. | [6502] | N, D, B 02, 04-07, T, M modify |
| I13 | `Modify.antt` | `rol`, `ror` | ROL: C = bit 7, (2v + C) mod 256. ROR: C = bit 0, v/2 + 128·C. Z, N from the result. | [6502] | N, D, B 02, 04-07, T, M modify |
| I14 | `Modify.antt` | `shift_a` | Accumulator forms: 1 byte, 2 cycles. | [6502] | N, B 02 |
| I15 | `Modify.antt` | `modify`, `inc`, `dec` | Memory forms write the new byte once at the operand address (see choice 2 below); INC/DEC ±1 mod 256; Z, N. | [6502] | N, D, B 04-07, T, M modify |
| I16 | `Modify.antt` | `inx`, `iny`, `dex`, `dey` | ±1 mod 256; Z, N; 1 byte, 2 cycles. | [6502] | N, D, B 02, T, M modify |
| I17 | `Flow.antt` | `clc` … `sed`, `nop` | Set or clear one flag; NOP changes nothing; 1 byte, 2 cycles. | [6502] | N (all but CLI, which nestest never runs), D, B 02, T, M flow |
| I18 | `Flow.antt` | `branch_target`, `after_branch` | Branch offset is a signed byte added to the address after the branch, mod 65536. | [6502] | N, D, B 10-branches, instr_misc 02-branch_wrap, T, M flow |
| I19 | `Flow.antt` | `branch`, `other_page` | Not taken: 2 cycles. Taken: 3, or 4 if the target is on another page than the address after the branch. | [6502] | N (cycles), M flow |
| I20 | `Flow.antt` | `jmp_absolute` | JMP abs: PC = operand word; 3 cycles. | [6502] | N, D, B 12-jmp_jsr, T, M flow |
| I21 | `Flow.antt` | `jmp_indirect`, `same_page_next` | JMP (ind): 5 cycles; the pointer's high byte is read from the same page (page-wrap bug at $xxFF). | [NESdev] CPU (JMP indirect bug); [6502] | N, B 12-jmp_jsr, T, M flow |
| I22 | `Stack.antt` | `push`, `pulled`, `top` | Push writes $0100 + S, then S − 1; pull does S + 1, then reads $0100 + S (mod 256 on S). | [NESdev] Stack | N, D, B 11-stack, T, M stack |
| I23 | `Stack.antt` | `status` | Pushed P is C Z I D B 1 V N (bits 0-7); B = 1 from PHP and BRK, 0 from NMI and IRQ. | [NESdev] Status flags ("The B flag") | N, D, B 11, 15-brk, T, M stack |
| I24 | `Stack.antt` | `with_status` | PLP and RTI ignore bits 4 and 5. | [NESdev] Status flags | N, D, B 11, 14-rti, T, M stack |
| I25 | `Stack.antt` | `pha`, `php`, `pla`, `plp` | 3, 3, 4, 4 cycles; PLA sets Z, N. | [6502] | N, D, B 11-stack, T, M stack |
| I26 | `Stack.antt` | `jsr` | JSR pushes PC + 2, high then low; 6 cycles; the operand's high byte is read after the pushes. | [6502] cycle tables | N, D, B 12-jmp_jsr, T, M stack |
| I27 | `Stack.antt` | `rts` | RTS pulls low, then high; PC = that + 1; 6 cycles. | [6502] | N, D, B 13-rts, T, M stack |
| I28 | `Stack.antt` | `brk` | BRK pushes PC + 2 and P with B, sets I, PC = word at $FFFE; 7 cycles. | [NESdev] CPU interrupts | B 15-brk, T, M stack (nestest does not run BRK) |
| I29 | `Stack.antt` | `rti` | RTI pulls P, then PC low, high (no + 1); 6 cycles. | [6502] | N, D, B 14-rti, T, M stack |

### Interrupts, reset, power-on, running

| # | File | Item | Claim | Source | Evidence |
|---|---|---|---|---|---|
| E1 | `Stack.antt` | `nmi` | NMI: push PC (high, low) and P with B = 0; set I; PC = word at $FFFA; 7 cycles. | [NESdev] CPU interrupts | T, M interrupts |
| E2 | `Stack.antt` | `irq` | IRQ: nothing while I is set; otherwise as NMI with $FFFE. | [NESdev] CPU interrupts | T, M interrupts |
| E3 | `Stack.antt` | `reset` | Reset: S − 3 with no writes; I set; PC = word at $FFFC; 7 cycles; A, X, Y and other flags unchanged. | [NESdev] CPU power up state ("After reset") | B cpu_reset registers + ram_after_reset, T, M interrupts |
| E4 | `System.antt` | `power_on` | Power-on: A = X = Y = 0, S = $FD, I set, other flags clear, PC = word at $FFFC, cycles = 7. | [NESdev] CPU power up state | B (all ROMs start through it), T, M system |
| E5 | `System.antt` | `run`, `Run`, `counted`, `shifted` | `run n` executes up to n instructions, stopping (and reporting it) at the first opcode `step` rejects; no interrupts are taken between instructions. | — (definition) | T, M system, determinism check |
| E6 | `Decode.antt` | `table`, `decode` | Opcode → instruction for the 151 documented opcodes, rendered from `spec/opcodes.csv` by `tools/gen_decode.py`; the other 105 map to None. **Changed 2026-12-19 (U1-U8):** the 85 stable unofficial opcodes of `spec/opcodes-unofficial.csv` are added; 20 map to None. | [6502]; [NESdev] CPU unofficial opcodes (for which are documented) | N (CSV agrees with the log on the 149 it runs), D, B 02-09 (official entries all pass), M step |
| E7 | `Decode.antt` | `step`, `execute` | A step decodes the byte at PC and runs its spec function; read instructions then `touch` their data address; it says nothing (None) for the 105 undocumented opcodes. | — (definition) | N, D, B, M step |

### Modeling choices and trusted assumptions

| # | Where | Assumption | Evidence or reason |
|---|---|---|---|
| A1 | `Cpu.antt` | Cycle counts are per instruction; bus-cycle order, dummy reads and interrupt sampling are not modeled. | B instr_misc 03-04, cpu_dummy_writes fail for this reason (expected) |
| A2 | `core/src/lib.rt` | Each instruction requires `cycles < 2^63`: the implementation's counter is a `u64`, the spec's is unbounded. | ~3,000 years of NES time |
| A3 | `core/src/*.rt` | The `Model` impls (Cpu, Memory, Bus, Cartridge, Rejection) map each field to the spec field of the same name; they are part of what the contracts mean. | — |
| A4 | `Modify.antt` | RMW instructions write once (the new byte); the 6502 first writes the old byte back. Same final state on RAM; visible on registers. | B cpu_dummy_writes fail for this reason (expected) |
| A5 | `Stack.antt` | Interrupt and reset entries are separate functions; when the CPU takes them (lines, last-cycle sampling, NMI edges, BRK/NMI hijacking) is not modeled. | B cpu_interrupts_v2 fail for this reason (expected) |
| A6 | `Bus.antt` | Power-on RAM and open-bus values are unspecified: harnesses start RAM at 0, unmapped reads give 0 (controller ports 64 + bit). Real RAM powers up unpredictable; real open bus repeats the last bus value. | B cpu_exec_space apu fails for this reason (expected) |
| A7 | `Decode.antt` | The 105 undocumented opcodes are out of scope (PROPOSAL: later milestones); `step` refuses them. **Superseded 2026-12-19 by U1-U8:** 85 are now specified; the 20 of U8 stay out. | nestest stops at line 5004 as expected; B 02-09 stop at their first unofficial opcode |

### Phase 2 memory model (proposed 2026-12-19, before it was built on)

**What it replaced.** In Phase 1 the CPU spec's memory was a plain `List ℕ` of 65,536 bytes: `byte_at`
read it with no side effects and `write` set one byte. That is exact for nestest's automation mode
and Dormann's test, and wrong for the NES, where RAM is 2 KiB mirrored four times, ROM ignores writes,
and some reads change state (the controller ports shift on each read).

**What it became.** `Cpu.antt` has `data Memory = flat (List ℕ) | nes Bus`, and every instruction
spec takes a `Memory` where it took a `List ℕ`:

- `byte_at memory a` is a read **without** side effects: the flat list, or the NES address map.
- `write memory a v` is a bus write: the flat list, or RAM (mirrored), PRG RAM, a register, or nothing
  for ROM.
- `touch memory a` applies a read's side effect. Instructions apply it once, at their data access: the
  effective address of every read mode (LDA, ADC, CMP, BIT, …, and the read half of read-modify-
  write). It is a no-op on `flat` memory and on every NES address except the controller ports.
- The `flat` variant keeps Phase 1's meaning exactly, so its proofs, nestest and Dormann still apply.

**Choices in it that need review:**

| # | Choice | Evidence or reason |
|---|---|---|
| M1 | Side effects come only from the instruction's data access; opcode, operand, pointer and stack reads have none. Wrong only for code or pointers in register space. | B cpu_exec_space fails for this reason (expected) |
| M2 | Each instruction touches its data address once, after the address is computed and before its write. Dummy reads and the RMW dummy write are not modeled (Phase 3's cycle-level bus). | M bus (touch mutants refused on the bus) |
| M3 | Immediate mode "touches" PC + 1, which is ROM or RAM in practice, so it has no effect. | — |
| M4 | PPU and APU registers are marked abstractions in Phase 2 (B13). They become real in Phase 3. | B: PPU/APU-dependent ROMs fail (expected) |

## Reviewed

None yet.
