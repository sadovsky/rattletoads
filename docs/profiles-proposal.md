# Reference-core profiles: proposal for the user's decision (2026-12-20)

Requested by the lead. Nothing here is built on main. The evidence files are in `results/phase6/profiles/`.

## The question

Tracing our model against Mesen2 found that the reference emulators disagree with each other, and
sometimes with NESdev, on details that decide whether a TAS movie stays in sync.

- **(A) Profiles.** The base spec is documented hardware. On top of it sit named reference-core
  profiles (for example `mesen2`, `quicknes`). Each profile is a listed set of deviations, and a
  certificate names the one it uses.
  - With no profile line, a certificate means the documented hardware.
  - A result under a profile is labelled "valid under profile X".
- **(B) Hardware only.** The spec has parameters only where real consoles vary. A movie that needs
  emulator behaviour is not certifiable.

Under (A), the default is (B)'s spec, so the choice is whether to add the profile layer on top.

## Deviations found so far

- **NESdev:** quotes are from the wiki pages named in each row, fetched 2026-12-20.
- **Mesen2:** the `SourMesen/Mesen2` master branch (archived June 2026).
- **blargg runs:**
  - "Main" is the current main (cee26b7 = 61ca8fa for the core).
  - "Mesen rule" is a scratch tree: profiles-wip for SC3, `sc4-scratch.patch` for SC4, and
    `apu-phase-scratch.patch` for the phase.
  - Each scratch tree was proved before it was run.

| # | Behaviour | NESdev | Mesen2 (file, function) | QuickNES (from movies) | blargg under both rules | Label |
|---|---|---|---|---|---|---|
| 1 | NMI poll in a taken branch on the same page (SC3) | "CPU interrupts": polled "before the second CPU cycle (the operand fetch), but not before the third CPU cycle on a taken branch". blargg's `cpu_interrupts_v2` readme (test 5): "The same occurs for NMI, though that's not tested here." | `Core/NES/NesCpu.h` `BranchRelative`: cancels only a newly asserted IRQ (`if(_runIrq && !_prevRunIrq) _runIrq = false;`). NMI is polled at the end of cycle 2 | Follows NESdev: Fun House stays in sync only without SC3 | `cpu_interrupts_v2` 1 passes, 2-5 fail #1, `ppu_vbl_nmi` 01-09 pass, 10 fails #3: the same under both. Every screen ROM gives an identical final picture (`blargg-sc3.txt`, `screens-sc3-vs-main.txt`). Test 5 tests IRQ only | **Emulator-specific** (Mesen2). NESdev and blargg's hardware note say NMI is delayed too, and so does BizHawk's NesHawk (`MOS 6502X/Execute.cs`: `RelBranch_Stage3` sets `branch_irq_hack` unless an interrupt is already pending, and `interrupt_pending` includes `NMI`). Lead decision 2026-12-20: stays out of the default, Mesen2-only flag |
| 2 | Sprite 0 hit and overflow clear dot (SC4) | "PPU registers": "automatically cleared on dot 1 of the prerender scanline"; sprite 0: "stays set until dot 1 of the prerender scanline"; overflow: "cleared at the start of the prerender scanline" (looser wording). "PPU OAM": "cleared to 0 at dot 1 of the pre-render line" | `Core/NES/NesPpu.cpp` `ProcessScanlineFirstCycle`: clears `SpriteOverflow` and `Sprite0Hit` at scanline −1, cycle 0. `VerticalBlank` is cleared in `ProcessScanlineImpl` at cycle 1 | Not traced | Same results under both: `ppu_vbl_nmi` as in row 1, `sprite_hit_tests` 11/11, `sprite_overflow` 3/5 (3 and 4 fail for R-C), `vbl_nmi_timing` final pictures byte-identical (`blargg-sc4.txt`, `screens-sc4-vs-main.txt`). `sprite_hit 09` resolves only to "12 or so PPU clocks" | **Undetermined.** NESdev text says dot 1 (looser for overflow). No test ROM here can tell one dot apart |
| 3 | When a movie frame's buttons reach the pad (RP12) | "Standard controller": while the strobe is 1 "the shift registers ... are continuously reloaded from the button states". The hardware has no "input frame" | `Core/Shared/SettingTypes.h` `InputScanline = 241`. The poll is in `NesPpu.cpp` `ProcessScanlineFirstCycle` | Not traced | Not testable by ROM | **Emulator-specific replay convention.** Hardware cannot settle it, because a trace's frame-to-time mapping is a convention |
| 4 | OAM DMA alignment (SC2 on main, RP11) | "DMA": "At power-on, whether the first CPU cycle is get or put is random"; "the CPU and APU randomly power into either of 2 alignments". Nothing about reset. "PPU OAM": "513 CPU cycles (+1 on odd CPU cycles)". The DMA page itself warns that "even and odd CPU cycles" is "not accurate" | `Core/NES/NesCpu.cpp` `ProcessPendingDma`: `getCycle = (_state.CycleCount & 0x01) == 0`. The alignment is fixed unless `RandomizeCpuPpuAlignment` (default false) | The other parity: Hollywood Squares needs it | **One phase bit for both DMA and the $4017 delay** (scratch: `apu_odd` and `dma_alt` start flipped together): every blargg $6000 result is unchanged, apu_test 3/4/6 included (`blargg-apu-phase.txt`). Hollywood Squares, from QuickNES's RAM image, is **VALID** under that single bit | **Hardware-supported variation.** It is a power-on parameter of the whole APU clock phase, not of DMA alone. Whether it can change at reset is **undetermined** (NESdev is silent; Mesen resets the cycle count) |
| 5 | Power-on RAM (RP10) | "CPU power up state": RAM has "an unreliable state on power-up and is unchanged after a reset" | `SettingTypes.h` `RamPowerOnState = RamState::Random`. Filled in `EmuSettings::InitializeRam` | A fixed pattern (2,044 bytes of $FF) | n/a | **Hardware-supported variation** (a stated image) |
| 6 | Odd-frame dot skip (T-G) | Pinned by `ppu_vbl_nmi 10` | — | — | Ours fails #3 | **Our defect.** A documented-hardware fix (lead's item 4), not a profile item |
| 7 | DMC DMA cycle stealing | Documented | Modelled | — | apu_test 7/8 fail (DMC not modelled) | **Missing hardware** (lead's item 3) |

Two items already on main are fitted to Mesen. Both fall inside the range of real hardware:
- **RP8:** PPU start dot 28. The CPU/PPU alignment varies between consoles, and blargg's shells pin
  dot 28 for our whole-dot model (TG1).
- **TG2b:** the power-on palette table. Mesen's table "matches blargg's old palette test rom".

Under (B), both would be restated as power-on parameters with these values as defaults.

## Which movies each option would certify

Our model on original inputs is compared with Mesen2 (libretro): RAM outside the stack page, and the
frame where 30 differing frames in a row begin (`splits-vs-mesen.txt`).

"Reaches its ending" is judged by the last 30 frames against the recording core's screen
(`tools/survey-end.sh`, `results/phase6/survey/<game>/run.txt`). It is 0 px when the screens are
identical. Hundreds of pixels usually means a moved sprite. Tens of thousands means a different screen.

| Movie (core) | Needs | Mesen2 ends on the recording core's screen? | Under (A) | Under (B) |
|---|---|---|---|---|
| The other 13 certificates (all but Fun House and Hollywood Squares) | main as is | (n/a) | valid (default) | valid |
| Fun House (QuickNES) | main. SC3 breaks it | **No**: 9,840 px, and room $03D5 is $FF, not $49 | valid by default and under `quicknes`; **not** under `mesen2` | valid |
| Hollywood Squares (QuickNES) | RAM image + other DMA parity | **No** (3,108 px) | valid under `quicknes` (RP11 as it stands) | **valid** with two hardware parameters: RAM image + APU phase bit (scratch, row 4) |
| Godzilla (QuickNES) | SC2+SC3+RP12 | **Yes** (125 px) | valid under `mesen2` (matches Mesen RAM to the end) | no |
| Godzilla, **correction 2026-12-20** | - | - | **Not valid under `mesen-2.1.1`.** Our RAM matches Mesen2 to the end, but Mesen2 itself does not play the movie through: planet `$158` stays 0 (QuickNES: 1 at frame 23,957), and Godzilla's life `$18C` is 0 by frame 20,000. Against QuickNES (one-frame boot shift) every flag tried splits near frame 2,000, so the QuickNES difference is not traced yet. Lesson: a match with a core's RAM says nothing about the goal unless that core reaches it. | - |
| Superman any%, **correction 2026-12-20** | - | - | **Not valid under `mesen-2.1.1`.** On QuickNES the chapter `$5B4` reaches 4 and `$EF` ends $0A; on Mesen2 (and on us under the profile, 73,123 of 74,658 frames equal to Mesen) the chapter stays 0. These QuickNES-made movies do not play through on Mesen2, so matching Mesen says nothing about their goals. | - |
| Kid Niki (QuickNES) | SC2+SC3+RP12+SC4 | **Probably** (0 px at times, 2,943 px at the last frame: an animated ending) | valid under `mesen2` | no |
| Superman any% (QuickNES) | SC2+SC3 | **Probably** (952-1,480 px; not checked by eye) | valid under `mesen2` | no |
| Little Ninja Brothers (QuickNES) | SC2+SC3 for RAM; the end screen already matches on main | **Yes** (0 px) | valid under `mesen2` | **candidate**: on main the retimed run ends on QuickNES's screen (0 px) despite the RAM split. Needs a goal byte and a verifier run |
| Little Ninja Brothers, **correction 2026-12-20** | - | - | **Not a candidate.** Ours (on main) and Mesen2 never take the title Start ($81 stays 5) and never type ENDING; only QuickNES reaches the ending ($1C = 3 at 832). The 0 px end-screen match was two black screens at the comparison frame. | - |
| Flintstones 2 (QuickNES) | the end screen already matches on main | **Yes** (0 px) | candidate | **candidate**: ours, Mesen and QuickNES end on the same screen (0 px). The RAM split at 216 is untraced |
| The Immortal (QuickNES) | DMC still missing | **No** (9,719 px) | candidate | **candidate**: the retimed run ends on QuickNES's screen (0-38 px), but may move once DMC is modelled |
| Robin Hood (QuickNES) | SC2+SC3+RP12 | **No** (a different still screen, 25,795 px) | matches Mesen to the end; ending **not known** | no |
| Punisher (QuickNES) | SC2+SC3 | **No** (2,181 px) | matches Mesen; ending not known | no |
| G.I. Joe 2 (QuickNES) | SC2+SC3 | **No** (26,528-39,085 px) | matches Mesen; ending not known | no |
| Vice: Project Doom (QuickNES) | SC2 (on main) | **No** (6,104-6,327 px; 19-frame debug movie) | ending not known | ending not known |
| Vice, **checked 2026-12-20** | - | - | **Ending not reached on Mesen2 or ours.** Scene $92 goes to $15 at frame 5 on both and stays; the Down presses on frames 8-18 never register. QuickNES steps to $10 (the ending text) and reaches $11 (the credits) at 1,810. | - |
| Addams (FCEUmm), Bartman | untraced split (624; 1,715) | Addams yes (0 px against FCEUmm) | not yet | not yet |
| Peter Pan, Muppet Adventure | T-G fix / DMC first | No (30,912 px; 8,350 px) | after fixes | after fixes |
| Peter Pan (update 2026-12-20, main at f356ebc, after DMC and OF1) | RP12 | RAM matches Mesen2 to frame 265 (was 51; the DMC moved it, OF1 did not). The first bus difference is at frame 58, scanline 240, dot about 250: the game reads controller 1 between scanlines 240 and 241, so ours holds pad byte 58 ($08) and Mesen2 still holds byte 57 ($01) (`InputScanline = 241`). Its remaining split is RP12's convention, not a defect. | depends on RP12 | depends on RP12 |
| Muppet Adventure (update 2026-12-20) | ? | after the DMC, median 5 bytes a frame differ (was 21); lasting split at 18,171; not traced | - | - |

**Goal reached on main (2026-12-21).** The question that matters for a certificate, from the goal table in
`docs/tas-survey.md` (main, documented behaviour, no profile):

| Movie | Goal reached on main |
|---|---|
| Fun House | yes, certified |
| Hollywood Squares | surveyed movie no; v3-full movie yes, certified with its RAM image and APU phase |
| Flintstones 2 | yes, certified |
| Godzilla | no |
| Superman any% | no |
| Kid Niki | no |
| Little Ninja Brothers | no |
| The Immortal | no: the byte is never set, so the "candidate" entry above is wrong |
| G.I. Joe 2 | no (its goal byte fires falsely; still on the mission map at the end) |
| Vice: Project Doom | no |
| Addams Family | no |
| Bartman | no, also not with SC3 in scratch |
| Peter Pan | no |
| Muppet Adventure | no |
| Robin Hood, Punisher | not testable: no labelled goal byte |

The exp3/rp12/sc4 RAM runs behind the "Needs" column are the previous agent's scratch runs. Their
configuration comes from the queue entries, and the current agent has not rerun them.

The "Mesen2 ends on..." column was measured today on main's harness. Mesen ran with the libretro
core's default settings.

## Trusted base and proof cost

- **(B).** The spec stays NESdev plus the power-on parameters real consoles have:
  - the RAM image (RP10);
  - the APU phase bit, which would replace RP11 as one hardware-justified bit for DMA and $4017;
  - the CPU/PPU alignment and the palette, now fixed by RP8 and TG2b.

  What the trusted base adds: these parameters and the claim "documented hardware". Cost so far:
  each parameter proved at the first build (about 15 min of code), with 2-4 mutants each. RP11 to an
  APU-phase bit is a one-line spec change, plus reissuing Hollywood Squares.

- **(A).** (B), plus a profile type and one guarded clause for each deviation (rows 1-3 for `mesen2`;
  rows 4-5 as parameters).
  - Each clause needs human review, and the certificate states the profile.
  - The verifier's soundness theorem and the `nes_check` recheck would take the profile as a
    parameter (about 3 min of AnTT recheck).
  - Proof cost per rule is small (SC3: second build; SC2/RP11: first build). Each rule adds about 2-4
    mutants, and each profile multiplies the certificate checks.
  - New trusted assumption: that a profile's list is right and complete for its emulator. No proof
    can show that; traces can only test it.
  - `mesen2` is close to enumerated: rows 1-4, with the eight D movies above matching Mesen RAM to
    the end.
  - `quicknes` is **not** enumerable yet. Seven class-Q movies (`docs/tas-survey.md`) end where ours
    and Mesen end, not where QuickNES ends, for causes not traced.

- **Either way:** rows 6-7 are hardware work that both options need.

## Observations for the decision (not a recommendation)

- Hollywood Squares no longer needs an emulator-named rule. QuickNES's behaviour there is the other
  value of a single hardware APU phase bit, consistent with $4017.
- Under (A), Fun House shows the cost of the profile layer: one movie can be valid by default and
  under `quicknes`, and invalid under `mesen2`.
- The Mesen-only gains are Godzilla, Kid Niki, probably Superman any%, and the RAM-level sync of
  Robin Hood, Punisher and G.I. Joe 2, whose endings on Mesen are not the recording core's.
