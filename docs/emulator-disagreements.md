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

## 5. How other emulators do on the same test ROMs

Measured 2026-12-22, headless, with each core's name and version checked when it loads. The cores are Rattletoads
(main after batch A), Mesen2 2.1.1 (the current Mesen, run by its own `--testRunner` with a Lua script), the libretro
Mesen 0.9.9 (the old Mesen 1 core), Nestopia 2.0.0 (libretro, 42058b8), FCEUmm (libretro, fb919fb), QuickNES (libretro
1.0-WIP 26bb785), jsnes 3.1.0 (the cycle-accurate rewrite of jsnes) and NesHawk (BizHawk 2.4.2, the only BizHawk
version used, run on 15 ROMs only). Every core runs with its default settings; for example, Mesen2's optional "OAM row
corruption" and "OAM decay" are off.

**A note on fairness.** Rattletoads was developed against these blargg ROMs, so its score on them is not independent
evidence. AccuracyCoin was first run on it only after that work, at main 245daa3, so its 114-of-147 baseline from that run is
the fairer figure. Any later AccuracyCoin score comes from work aimed at AccuracyCoin and loses that status, so it is
always shown beside the baseline.

**How each verdict was read.** A letter in each cell gives the method, and the same methods apply to every column,
Rattletoads' included (through `nes_frames`' `prg` mode and its pictures, not the harness's own verdicts):
- **S**, $6000 with signature: the ROM's result block at $6000, with the bytes DE B0 61. The "running" status $80
  must be seen first, then a final status read twice, 30 frames apart; Reset is pressed when the ROM asks for it with $81.
- **N**, nametable text: the result line read from the nametable through the core's PPU memory. For NesHawk this was done
  through BizHawk's Lua and checked against screenshots, because its $6000 was not readable there.
- **F**, screen font match: the picture's 8x8 cells matched against the ROM's own font, for cores that publish neither.
- "not read": none of the three gave a verdict. "not run": the core cannot run the test (jsnes has no Reset button) or
  it was not run (NesHawk).

| Rule | ROMs | Rattletoads (after batch A) | Mesen2 2.1.1 | Mesen 0.9.9 (libretro) | Nestopia 2.0.0 | FCEUmm | QuickNES | jsnes 3.1.0 | NesHawk (BizHawk 2.4.2) | Source (NESdev; test set) |
|---|---|---|---|---|---|---|---|---|---|---|
| Official instructions | 15 | pass (15) S | pass (15) S | pass (15) S | pass (15) N | pass (15) S | pass (15) F | pass (15) S | not run | NESdev "Instruction reference"; blargg instr_test-v5 |
| Unofficial instructions, unstable ones included | 4 | pass (4) S | pass (4) S | pass (4) S | pass (4) N | 1 of 4 S | pass (4) F | pass (4) S | not run | NESdev "CPU unofficial opcodes", "Programming with unofficial opcodes"; instr_test-v5 03, 07, instr_misc 04, instr_timing 1 |
| Page-crossing wrap | 2 | pass (2) S | pass (2) S | pass (2) S | pass (2) N | pass (2) S | pass (2) F | pass (2) S | not run | NESdev "CPU addressing modes"; instr_misc 01, 02 |
| Instruction and branch timing | 5 | pass (5) FS | pass (5) NS | pass (5) FS | pass (5) N | pass (5) FS | pass (5) F | pass (5) NS | not run | NESdev "Cycle counting", 6502_cpu.txt; instr_timing 2, branch_timing_tests, cpu_timing_test6 |
| Dummy reads | 2 | pass (2) FS | pass (2) NS | pass (2) FS | pass (2) N | 0 of 1, 1 not read/run S | pass (2) F | pass (2) NS | not run | 6502_cpu.txt (per-cycle tables); instr_misc 03, cpu_dummy_reads |
| Dummy writes | 2 | pass (2) S | pass (2) S | pass (2) S | pass (2) N | 1 of 2 S | 1 of 2 F | 1 of 2 S | not run | 6502_cpu.txt (per-cycle tables); cpu_dummy_writes |
| Code in I/O space, open bus | 2 | pass (2) S | pass (2) S | pass (2) S | pass (2) N | 1 of 2 S | 0 of 2 F | pass (2) S | not run | NESdev "Open bus behavior"; cpu_exec_space |
| Interrupt timing (NMI, IRQ, BRK, DMA) | 5 | pass (5) S | pass (5) S | pass (5) S | pass (5) N | 1 of 5 S | 1 of 5 F | pass (5) S | pass (5) N | NESdev "CPU interrupts"; cpu_interrupts_v2 |
| CPU state at power-on and Reset | 2 | pass (2) S | pass (2) S | pass (2) S | pass (2) N | 1 of 2 S | 1 of 2 F | not run | not run | NESdev "CPU power up state"; cpu_reset |
| Vblank flag and NMI timing | 17 | pass (17) FS | pass (17) NS | pass (17) FS | pass (17) N | 1 of 17 FS | 13 of 17 F | pass (17) NS | 10 of 10, 7 not run N | NESdev "PPU frame timing", "NMI"; ppu_vbl_nmi, vbl_nmi_timing |
| Sprite 0 hit | 11 | pass (11) F | pass (11) N | pass (11) F | pass (11) N | 9 of 11 F | pass (11) F | pass (11) N | not run | NESdev "PPU OAM" (sprite 0 hits), "PPU rendering"; sprite_hit_tests_2005.10.05 |
| Sprite overflow (with its hardware bug) | 5 | pass (5) F | pass (5) N | pass (5) F | pass (5) N | 3 of 5 F | pass (5) F | 2 of 5 N | not run | NESdev "PPU sprite evaluation"; sprite_overflow_tests |
| APU frame counter and length counters | 17 | pass (17) FS | pass (17) NS | pass (17) FS | pass (17) N | 7 of 17 FS | 3 of 6, 11 not read/run F | 14 of 17 NS | not run | NESdev "APU Frame Counter", "APU Length Counter"; apu_test 1-6, blargg_apu_2005.07.30 |
| APU after Reset | 6 | pass (6) S | pass (6) S | pass (6) S | pass (6) N | 4 of 6 S | 3 of 6 F | not run | not run | NESdev "CPU power up state" (APU at Reset); apu_reset |
| DMC channel | 2 | pass (2) S | pass (2) S | pass (2) S | pass (2) N | pass (2) S | pass (2) F | pass (2) S | not run | NESdev "APU DMC"; apu_test 7, 8 |
| OAM and DMC DMA | 6 | pass (6) FS | pass (6) NS | pass (6) FS | pass (6) N | 2 of 6 FS | 2 of 6 F | pass (6) NS | not run | NESdev "DMA"; sprdma_and_dmc_dma, dmc_dma_during_read4 |
| Two $2007 reads on adjacent cycles | 1 | 0 of 1 F | pass (1) N | pass (1) F | pass (1) N | 0 of 1 F | 0 of 1 F | 0 of 1 N | not run | NESdev "DMA" (DMC DMA during a $2007 read); dmc_dma_during_read4 double_2007_read |
| MMC3 IRQ counter (rev B) | 10 | pass (10) S | pass (10) N | pass (10) F | pass (10) N | 0 of 10 S | 8 of 10 F | 0 of 10 S | not run | NESdev "MMC3" (IRQ counter, revision B); mmc3_test, mmc3_test_2 1-5 |
| Other chips: MMC3 rev A, MMC6 (not held against anyone) | 2 | 0 of 2 S | 0 of 2 N | 0 of 2 F | pass (2) N | 0 of 2 S | 0 of 2 F | 0 of 2 S | not run | NESdev "MMC3" (revision A, MMC6); 6-MMC3_alt, 6-MMC6 |
| **All rows above but the last** | 114 | 113 of 114 FS | pass (114) NS | pass (114) FS | pass (114) N | 55 of 113, 1 not read/run FS | 78 of 103, 11 not read/run F | 88 of 106, 8 not run NS | 15 of 15, 99 not run N | |

Notes:
- Mesen2's Lua `emu.read` sees the MMC3's PRG RAM as switched off, so $6000 reads as open bus ($60) on those ROMs.
  Their Mesen2 results are read from the nametable instead.
- FCEUmm and jsnes fail all ten MMC3 rev B ROMs. Their screens show each test's own failure text, for example
  "Should decrement when A12 is toggled via PPUADDR / Failed #3" for 1-clocking and "Counter isn't working when reloaded
  with 255 / Failed #2" for 2-details, so the tests did run.
- FCEUmm's cpu_dummy_reads is "not read": its screen text decodes one tile off, and a shifted decode is not counted.
  QuickNES's eleven 2005 APU cells are "not read" because nothing on its screen matches the ROM's font.
- Rattletoads fails double_2007_read: it prints a checksum the ROM does not accept.
- The last row is chips other than the MMC3 revision B that the core models. Only Nestopia passes those.

### AccuracyCoin

AccuracyCoin (100thCoin, upstream df7b38b, MIT) is a single NROM cartridge with 147 scored tests of CPU, DMA, APU and PPU
behaviour, written for an NTSC console with an RP2A03G CPU and RP2C02G PPU. Each core ran all tests from the menu, and
the results were read from the ROM's own result bytes ($0400-$04FF). Each count agrees with that core's own final
results screen.

Rattletoads has two columns. The first is the baseline, **114 of 147** (25 fail, 8 skipped, main 245daa3): the first run,
before any work aimed at AccuracyCoin. The second is after batch A, the eight unstable opcodes: 123 of 147 raw. Of the nine
tests gained, eight are the unstable opcodes. The ninth, "DMA + $2002 Read", passes only because those tests now run first
and change the DMC's alignment; it is counted as an open gap until batch D.

| AccuracyCoin page | tests | Rattletoads baseline (245daa3) | Rattletoads after batch A (b955e8f) | Mesen2 2.1.1 | Mesen 0.9.9 | Nestopia | FCEUmm | QuickNES | jsnes 3.1.0 |
|---|---|---|---|---|---|---|---|---|---|
| CPUBehavior | 9 | 9 | 9 | 9 | 8 | 9 | 7 | 6 | 9 |
| CPUInstructions | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 | 6 |
| UnofficialOps_SLO | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |
| UnofficialOps_RLA | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |
| UnofficialOps_SRE | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |
| UnofficialOps_RRA | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |
| UnofficialOps__AX | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 | 10 |
| UnofficialOps_DCP | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |
| UnofficialOps_ISC | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |
| UnofficialOps_SH_ | 6 | 0 | 6 | 6 | 1 | 6 | 1 | 0 | 6 |
| UnofficialOps_Immediates | 8 | 6 | 8 | 8 | 7 | 8 | 8 | 7 | 8 |
| CPUInterrupts | 3 | 3 | 3 | 2 | 2 | 3 | 0 | 0 | 3 |
| DMATests | 10 | 6 | 7 | 9 | 4 | 10 | 0 | 0 | 10 |
| APUTiming | 9 | 5 | 5 | 9 | 6 | 9 | 3 | 3 | 9 |
| CPUBehavior2 | 8 | 7 | 7 | 4 | 3 | 8 | 0 | 0 | 5 |
| PPUBehavior | 5 | 4 | 4 | 5 | 5 | 5 | 3 | 3 | 4 |
| PPUTiming | 7 | 7 | 7 | 7 | 7 | 7 | 1 | 5 | 7 |
| SpriteZeroHits | 8 | 4 | 4 | 6 | 3 | 8 | 1 | 2 | 7 |
| PPUMisc | 7 | 4 | 4 | 4 | 4 | 7 | 2 | 0 | 5 |
| AdvancedBGEval | 5 | 1 | 1 | 1 | 1 | 5 | 0 | 1 | 3 |
| AdvancedSpriteEval | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 1 |
| **All** | 147 | 114 | 123 | 128 | 109 | 147 | 84 | 85 | 135 |

What this says about Rattletoads: its remaining failures are its work list (docs/review-queue.md, batches B to E). For each
of them at least one open-source core passes the test; that core is only a cross-check, and the rules themselves come from NESdev and
the test sources.

Method and tools: `tools/accuracycoin.sh` and `.py` (ours); `tools/disagree/` (the readers for the other cores, the table
builder); results in `results/disagreements/`.

## Output

One table per rule, the cores as columns, each cell pass, fail or "differs" (when no test pins it),
the source cited in the last column, in `results/disagreements/` with the tools under `tools/disagree/`
(`assemble2.py` builds `test-roms.tsv` and the tables from the `verdicts*.tsv` files; `make_section.py` writes
section 5).
Unproved tooling, like `refcompare.py`.
