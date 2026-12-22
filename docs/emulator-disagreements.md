# Where NES emulators disagree, and which one is wrong: design note

Status: design accepted 2026-12-21 (lead); the per-core test-ROM table is being built. Requested by the
user through the lead.

## 1. Inputs and cores

**Inputs.** A ROM plus inputs:
- the blargg and other test ROMs in `fixtures/blargg` and `~/big/rattletoads/dl/stage5-roms`
  (no input);
- the survey movies (`docs/tas-survey.md`);
- Battletoads (U) with the published TASVideos movies 3124M (FCEUX) and 4267M (BizHawk NesHawk).

ROMs and movies stay read-only, are copied only into `fixtures/`, and appear in reports only by sha256.

**Cores that run headless here:**

| Core | How | What we can read | Power-on RAM and alignment |
|---|---|---|---|
| Ours (proved) | `harness/frames` (`nes_frames`: picture and RAM per frame, `trace` mode per instruction), `harness/nes` bus log | everything; the spec says why | RAM zero or a stated image (RP10); alignment fixed by the spec (RP8, AP1) |
| Mesen2 2.1.1 (standalone) | `--testRunner` with Lua (`~/big/rattletoads/tools/mesen2`) | RAM, CPU/PPU position at events, memory and exec callbacks | RAM option in its settings; alignment its own |
| Mesen (libretro core) | `tools/refcompare.py`, `tools/gamecompare.py` | RAM and picture per frame | `mesen_ramstate` option (all 0s default, all 1s, random) |
| QuickNES (libretro, plus our source build with a trace hook) | the same Python tools; `results/phase6/quicknes/trace-hook.patch` | RAM, picture; events and instructions with the hook | RAM zero (survey pattern available); powers on in vblank |
| Nestopia (libretro) | the same Python tools | RAM and picture | its own defaults |
| FCEUmm (libretro) | the same Python tools | RAM and picture | its own defaults |
| jsnes 3.1.0 under node v22 | checked 2026-12-21: installed in its own directory, `--ignore-scripts`, Battletoads runs 120 frames | RAM (`cpu.mem`), picture through its frame callback | its own |
| NesHawk in BizHawk 2.4.2 (Windows side, run from WSL) | `~/big/rattletoads/tools/biz/bizram.py`: plays a .bk2 in BizHawk's movie player or a ROM alone, Lua for output; asserts the NES core actually used | RAM per frame, exec callbacks, registers, the nametables | movie's own settings; with no pattern set, RAM is $FF where address bit 2 is set (NES.Core.cs `HardReset`) |

**NesHawk.** An earlier version of this note said NesHawk cannot run here; it can (BizHawk 2.4.2, 2.3.1,
2.8 and 2.11.1 are installed on the Windows side). Only 2.4.2 is used, and only with the lead's go: each
run opens a window on the user's screen. No more BizHawk launches without asking. Results below are
for NesHawk in BizHawk 2.4.2 only. FCEUX is not installed; FCEUmm is its libretro relative, not the
same core.

**A correction, kept as a lesson.** A first set of BizHawk runs reported seven ppu_vbl_nmi and
cpu_interrupts_v2 failures for "NesHawk". Those runs used BizHawk 2.4.2's default NES core, QuickNES
(the config BizHawk wrote back says `"NES": "QuickNes"`). With NesHawk set, all 15 singles pass
(screenshots in `~/big/rattletoads/biz/2.4.2/`). The driver now reads the core back from the config
BizHawk writes on exit (or the movie header) and stops if it is not the one asked for.

## 2. Method

1. Run every core on the same ROM and inputs. Give each the same power-on RAM where it lets us set it
   (ours by RP10, Mesen by `mesen_ramstate`, the others where they have an option), and say for each
   core what it uses when it does not.
2. Compare frame by frame: RAM (with the known snapshot-timing bytes noted, not hidden) and the picture
   through one colour map per core (as `gamecompare.py` does). Report the first frame from which a
   difference lasts, not the first single-frame blip.
3. At that frame, find the first differing event: bus events (register reads and writes, NMI and IRQ
   entries) from the cores that expose them (ours, Mesen2 Lua, QuickNES hook), then the first differing
   instruction where an instruction trace exists.
4. Name the hardware rule involved (for example "OAM DMA length by alignment", "NMI after a taken
   branch", "MMC3 A12 filter"), with the dot or cycle where the cores part.

## 3. Verdicts and evidence classes

Each disagreement gets one verdict, with its class written out:
- **"X is wrong"** only when NESdev text or a hardware-verified test ROM pins the rule. The note cites
  the page and quotes it, or names the ROM and the subtest.
- **"unsettled"** when neither does. Both behaviours are listed with what each core does.
- **Never** "wrong because it differs from ours". Our proved core is a participant: what it can add is
  a spec line to cite and the review-queue entry behind it, not authority. Where our spec is itself a
  test-pinned or chosen rule (the matrix's weak spots), the verdict says so.

## 4. Seed: what is already known

| Rule | Ours | Mesen2 / Mesen | QuickNES | Source | Verdict |
|---|---|---|---|---|---|
| DMC DMA reading a controller port (the extra read) | modelled (DA8, NES-001) | modelled | not modelled | NESdev "DMA"; blargg dmc_dma_during_read4 | QuickNES wrong (test ROM) |
| OAM DMA length | 513 or 514 by alignment | 513/514 | always 513 | NESdev "DMA"; blargg sprdma_and_dmc_dma | QuickNES wrong (NESdev) |
| When an NMI is taken | at the poll of the second-to-last cycle (CS1) | same | at instruction boundaries | NESdev "CPU interrupts" | QuickNES wrong (NESdev; cpu_interrupts_v2) |
| Power-on PPU position | (0, 28), fitted to reference cores (RP8) | its own | powers on in vblank | NESdev "PPU power up state": not specified | unsettled |
| NMI after a taken branch (no poll before the third cycle) | NESdev's rule (SC3 stays out) | Mesen2 polls there | — | NESdev "CPU interrupts"; blargg cpu_interrupts_v2 5 readme | Mesen2 differs from NESdev; NesHawk agrees with NESdev (by its source) |
| NMI when an instruction's first cycle starts on dot 2 of line 241 (our numbering), NMI enabled | NMI taken after that instruction | Mesen2 2.1.1: the same as ours (94 of 95 such NMIs in Battletoads' first 780 attract frames enter on the same CPU cycle as ours) | — | NesHawk (BizHawk 2.4.2): one instruction later (Battletoads 4267M, frame 155, `DEX` at $873F: NesHawk runs the next `BPL` first). NESdev gives the vblank flag at dot 1 and the φ2 edge detector, but "CPU-PPU Clock Alignment" allows a change to be seen "1 PPU tick earlier or later" | unsettled; all three pass ppu_vbl_nmi and cpu_interrupts_v2 |
| MMC3 IRQ clock (A12 filter) | real A12 with the filter (stage 5.6) | real A12 | — | NESdev "MMC3"; blargg mmc3_test(_2) | per test ROM table |
| Sprite 0 hit dot | x + 2 (stage 5.5) | — | — | NESdev "PPU rendering": "the image starts at cycle 2" | tests do not distinguish x + 2 to x + 4 |

**Worked example: Battletoads (U).** Two places where emulators part on this game:
- *Frame 773, ours and Mesen2 2.1.1* (attract mode, same power-on RAM): the NMI arrives during a taken
  `BPL` in the game's idle loop. Mesen2 takes it right after the branch; ours runs one more instruction,
  as NESdev "CPU interrupts" has it ("not before the third CPU cycle on a taken branch"; blargg's
  cpu_interrupts_v2 readme: "The same occurs for NMI"). Verdict: Mesen2 differs from NESdev.
- *Frame 155, ours and NesHawk* (movie 4267M, NesHawk's power-on RAM, APU phase 1): NesHawk enters the NMI
  one instruction later than ours (row above). Our two approximations of NesHawk's timing (PPU one dot
  later; NMI line from dot 5) did not reproduce its run; the second also fails ppu_vbl_nmi 05, 06, 08 and
  cpu_interrupts_v2 3. So the full set of differences between NesHawk and our model is not known.
  Verdict: unsettled.
- *Why the test ROMs do not decide frame 155.* The closest subtest is ppu_vbl_nmi 05-nmi_timing ("Prints
  which instruction NMI occurred after. Test is run one PPU clock later each line."). It first
  synchronises to the vblank flag with $2002 reads, so its ten lines are offsets from the moment a $2002
  read first sees the flag, not from dot 1 itself. It pins the NMI relative to that read; an emulator
  whose $2002 reads and NMI both sit differently in the CPU cycle by the same amount passes it. NesHawk
  and ours both pass, and where each puts the CPU's access inside the cycle differs (NesHawk runs a CPU
  cycle after every third PPU dot; ours accesses at the start of the cycle after the PPU catches up).

The **test ROM verdict table per core** (pass/fail per ROM for ours, Mesen, QuickNES, Nestopia,
FCEUmm, jsnes) comes first in the report: it is the cheapest evidence and pins most rules.

## Output

One table per rule, the cores as columns, each cell pass, fail or "differs" (when no test pins it),
the source cited in the last column, in `results/disagreements/` with the tool under `tools/`.
Unproved tooling, like `refcompare.py`.
