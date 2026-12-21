# Where NES emulators disagree, and which one is wrong: design note

Status: design, 2026-12-21. Requested by the user through the lead; queued after stage 5.6 and the
Battletoads test drive. Nothing heavy runs for it yet.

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

**NesHawk (BizHawk) cannot run on this machine:** BizHawk needs .NET and a desktop; it is not
installed, and the movies made on it are replayed only by the other cores. FCEUX itself is not
installed either; FCEUmm is its libretro relative, not the same core.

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
| MMC3 IRQ clock (A12 filter) | fixed dots (main); real A12 with the filter (stage 5.6, scratch) | real A12 | — | NESdev "MMC3"; blargg mmc3_test(_2) | per test ROM table |
| Sprite 0 hit dot | x + 2 (stage 5.5) | — | — | NESdev "PPU rendering": "the image starts at cycle 2" | tests do not distinguish x + 2 to x + 4 |

The **test ROM verdict table per core** (pass/fail per ROM for ours, Mesen, QuickNES, Nestopia,
FCEUmm, jsnes) comes first in the report: it is the cheapest evidence and pins most rules.

## Output

One table per rule, the cores as columns, each cell pass, fail or "differs" (when no test pins it),
the source cited in the last column, in `results/disagreements/` with the tool under `tools/`.
Unproved tooling, like `refcompare.py`.
