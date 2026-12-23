# Release 1.0 of the proved NTSC core: checklist

Status: 2026-12-22, main 2416173 (batch B step 3). This is the checklist for calling the core "1.0". Every line points to where
the evidence lives. Nothing here adds a claim. Items marked **open** must be closed or stated as a
known gap before the release.


## 0. Where work stands (resume here)

Stopped at a clean point on 2026-12-22 after batch B step 3 (2416173), at the user's request.

- **Results on 2416173:** AccuracyCoin 126 of 147 raw (baseline 245daa3: 114; batch A 123; steps 1-2 124),
  `results/accuracycoin/main-2416173.txt`; blargg 59/59; 43 screen verdicts with pictures byte-identical;
  nestest and Dormann unchanged; 25 of 25 certificates VALID (`results/phase6/batch-b3/`).
- **Next, in order:** batch B step 4 (OS1-OS4 and the rest of OR1: the secondary OAM address and dots
  257-340, dot 0 and the pre-render line), step 5 (the $2004 stress test), step 6 (RT1, the rendering
  delay d, from hardware evidence only, then rerun Battletoads); then batch E (E1, line 0 sprites), batch
  C, batch D; then one full mutant rerun on a single commit.
- **Open points for step 4** (each in docs/review-queue.md and the matrix weak spots):
  - `taken_in` loads a slot only if j < found, while NESdev describes dots 257-320 fetching all eight
    slots from secondary OAM: decide whether loading goes by the slot's secondary OAM contents (one rule
    with E1 if the sources allow). Queue entry before code.
  - The half-copied sprite (OAMADDR carries out of bit 7 mid-copy): marked PROVISIONAL; depends on the
    point above.
  - Rendering switched on after dot 65: the search resumes with the previous line's state; a choice, to be
    settled with OS1's reset dots. Matters more once RT1 lands.
  - The OAM2 address stand-in 4 × found + byte must be removed in step 4.
  - Stale Sprite Shift Regs code 3 waits for RT1; SU1 is not confirmed by that test until it passes.
- **Mutants:** the last full single-commit rerun was 422b02b (684 of 684 refused). Since then each step ran
  only its own lists and the lists for the files it changed. Mutants run only in a copy of the tree, and
  `tools/mutants.sh --check` runs over every list before each push.
- **Work kept off main:** the named profiles (PR1-PR5) are on branch `profiles-wip-2`, approved in design and
  proved in scratch at d6a0348, held until a certificate needs them; the older `profiles-wip` (SC3, RP11b) is
  superseded by it. Both predate the cycle-stepped CPU and would need rebuilding on main.
- **To run it:** `python3 tools/play.py <rom.nes>` (needs pygame; rebuild `//harness/play` first to get the
  current core). ROMs are never committed: put your own under the gitignored `fixtures/`.

## 1. What 1.0 claims

- **The claim.** `bazel build //core:nes` with the pinned Rattle exits 0. Every function in `core/src/`
  meets its contract against `spec/specs/`, with no axioms and no `proved = False` in the core.
- **The machine.** An NTSC NES (2A03 CPU, 2C02 PPU) on the mappers below. It is cycle-stepped from bus
  cycles. The PPU draws dot by dot. The APU covers what the CPU can observe: the frame counter and its
  IRQ, length counters, DMC with DMA, and $4015.
- **Replay certificates.** `verify` (core/src/replay.rt) is proved to compute the spec's replay
  (`Replay.antt`). A VALID certificate says: from the stated power-on state, these inputs reach a state
  where this RAM predicate holds.
- **Not claimed:** that the spec describes the hardware. No human has reviewed the spec yet (section 6).

## 2. Evidence to rerun on the release commit

| Check | Command | Expected | Last result |
|---|---|---|---|
| Proved build | `bazel build //core/... //harness/... //spec/...` | exit 0 | 2416173 |
| Unit tests | `bazel test //core:nes_test` | all pass | 2416173 |
| nestest | `tools/nestest.sh` | 8,991 of 8,991 states agree | 2416173 |
| Dormann | `tools/dormann.sh` | binary tests pass; the decimal tests do not apply (no BCD) | 2416173 |
| blargg, in memory | `tools/blargg.sh` | 59 of 59 $6000 verdicts as recorded (`results/phase6/batch-b3/blargg.txt`) | 2416173 |
| blargg, on screen | `tools/blargg-screen.sh` | 42 of 43 (double_2007_read fails) | 2416173 |
| MMC3 | mmc3_test and mmc3_test_2 1-5, mmc3_irq_tests | pass (6-MMC3_alt and 6-MMC6 test other chip revisions) | d0badb6 |
| AccuracyCoin | `tools/accuracycoin.sh` | as recorded; always stated beside the 114-of-147 baseline | 2416173: 126 of 147 raw (one of the 12 gained only through alignment, counted as a gap) |
| Certificates | `tools/verify-cert.sh` over `games/*/*.cert`, `homebrew/*/*.cert` | 25 VALID | 2416173 |
| Recheck | `tools/recheck-check.sh` | AnTT alone meets the verifier's claim | d0badb6 |
| Mutants | `tools/mutants-parallel.sh` over `core/mutants*.txt` | every mutant applies and is refused | 422b02b: 684 of 684 refused; later steps' own lists refused (batch A 29; batch B step 3 139, 39 of them new); **open**: full rerun on the release commit |
| Emulator comparison | `docs/emulator-disagreements.md` section 5 | stated per core, not a pass gate | 2026-12-22 |

## 3. Test ROM table

The per-core table (ours, Mesen2 2.1.1, Mesen 0.9.9, Nestopia, FCEUmm, QuickNES, jsnes 3.1.0, NesHawk in
BizHawk 2.4.2) with the evidence class of each cell and the source of each rule is section 5 of
`docs/emulator-disagreements.md`; the readers are in `tools/disagree/` and the outputs in
`results/disagreements/`. The README has the compact version (bde7916).

## 4. Known gaps (stated, not hidden)

- **The 12 jam opcodes stay undefined:** `tick` refuses them and the run stops, as the CPU does. The eight
  unstable opcodes (SHY, SHX, SHA ×2, SHS, LAS, ANE, LXA) are defined since batch A (UA1-UA6), with two
  modelling choices: SHA/SHS variant 1, and ANE's constant $FF, which no ROM here pins.
- **AccuracyCoin failures still open** (`results/accuracycoin/main-2416173.txt`), the work list: batch B
  (sprite evaluation and OAM: 9 tests at batch A, 3 fixed by steps 2-3, 6 left), batch C ($2007/$2006 timing and the address bus: 4), batch D
  (APU and DMA: 9, counting "DMA + $2002 Read"), batch E (Sprites On Scanline 0 against blargg 07), and
  the two left out unless cheap: PPU open-bus decay and OAM corruption.
- **double_2007_read.** Two $2007 reads on adjacent cycles print D84F6815, which is not one of the
  test's four accepted checksums. NESdev says only that such reads "may have unexpected behavior".
- **2C02 corruption faults left out on purpose (RD9).** OAM corruption when rendering is switched off
  mid-line, OAMADDR of 8 or more when rendering starts, $2003 writes on the 2C02G, and palette
  corruption. NESdev: "The exact corruption isn't fully described".
- **MMC3 revisions.** The model is the MMC3 rev B (the common chip). mmc3_test_2 6-MMC3_alt (rev A)
  and mmc3_test 6-MMC6 fail by design.
- **No audio output.** Channel state for the pulse, triangle and noise channels (envelopes, sweeps,
  linear counter, timers, sequencers) is deferred (AU1-AU7). The APU parts the CPU can read are
  modelled.
- **NTSC only.** PAL and Dendy timing are not modelled.
- **Mappers:** NROM (0), MMC1 (1), UxROM (2), CNROM (3), MMC3 (4), AxROM (7), Color Dreams (11),
  Camerica (71), NINA-03/06 (79). The proved iNES parser rejects every other mapper, with the reason.
- **Console Reset only at a frame boundary** (RS1, a stated simplification).
- **Speed.** About 120 frames a second of CPU time on an idle core since dot-by-dot drawing (about 2× real
  time; W2 25.5 s on e7983f3). The front end paces to real time and runs slow when the machine is busy.

## 5. Weak spots

These are what "proved" does not settle. The full table is `docs/verification-matrix.md`, "Weak spots"
and "Test-pinned timing rules". In short:
- **Specs that mirror the code:** LC1 and the bus-cycle bodies (tied to a second spec only through
  the flat-memory theorem).
- **Test-pinned timing:**
  - the PPU address one dot before its fetch (RD7);
  - OF1, LC2, LC3, C4, C5;
  - AF2/AF4's offsets;
  - IP1's order within a cycle.
- **Fitted to emulators:** the power-on PPU position and frame boundary (RP8), and the power-on palette
  (TG2b).
- **Test-pinned by AccuracyCoin (batch B):** EV2, EV3, EV4's byte, OW1, SU1 (not yet confirmed), SU2.
- **Choices neither NESdev nor any test settles:** batch B step 3's six points and rendering on after dot 65
  (one of them, the half-copied sprite, provisional), OB1, DA6, DA8, DA9, DMA across a Reset, DM8, DM-a,
  C1/C3/C7/C8, C2's sprite 0 dot, and UA2's SHA/SHS variant and UA5's ANE constant.
- **Unsettled against other emulators** (`docs/emulator-disagreements.md`):
  - NMI when an instruction starts on dot 2 of line 241: NesHawk takes it one instruction later; Mesen2
    agrees with ours.
  - NMI during a taken branch: Mesen2 differs from NESdev; ours follows NESdev.

## 6. Spec items awaiting human review, in review order

This is the order for the user. Changes to the shape of a certificate claim come first, then trusted
assumptions and fitted values, then the hardware rules by subsystem.

1. **Claim shape** (what a VALID certificate means):
   - Replay certificates, RP1-RP5 (`Replay.antt`): start state, frame boundary, per-frame input, the RAM
     predicate.
   - RP7-RP10: the power-on PPU position fitted to the reference cores (RP8), and a power-on RAM image
     stated in the certificate (RP10).
   - SB1-SB4: batch B's power-on start values (in `docs/review-queue.md`).
   - AP1: `apu_phase` as a stated power-on parameter.
   - RS1-RS5: the console Reset in replays (a Reset only at a frame boundary).
   - PR1-PR5: named profiles (approved by the user; built only as far as the queue says).
   - The rechecked verifier claim (`harness/check/specs/Lib.antt`).
2. **Trusted assumptions and modelling choices:** "Modeling choices and trusted assumptions", the Phase 2
   memory model, and the iNES parser's acceptance rules.
3. **Fitted or test-pinned values:** the list in section 5 (RP8, TG2b, RD7, OF1, LC2, LC3, C4, C5,
   AF2/AF4, IP1).
4. **Hardware rules, by subsystem:**
   - CPU: instructions, addressing modes, dummy accesses, interrupts, bus cycles CY1-CY6 and CS1-CS4,
     open bus OB1-OB5, unofficial U1-U9 and UA1-UA6;
   - PPU: registers P1-P16, timing T1-T9, rendering RN1-RN12 and RD1-RD9, RR1-RR5, SO1,
     and batch B's OM1, OW1, SU1-SU2, EV1-EV8, OR1 (OS1-OS4 and RT1 are queued, not built);
   - APU: AF1-AF4, LC1-LC3, DM1-DM8, PW1;
   - DMA: DA1-DA9;
   - Mappers: Cartridge, MMC1, MMC3 (Address.antt, RD7, RD8).

## 7. Small gaps that need no new assumption (to do before 1.0 if cheap)

- PRG RAM at $6000-$7FFF by header: **closed with no change** (2026-12-22). The proved parser accepts only
  iNES 1.0 headers (NES 2.0 is rejected with its reason), and for those NESdev's "iNES" page says byte 8
  "Value 0 infers 8 KB for compatibility"; the only absence flag is byte 10 bit 4, "unofficial, rarely
  used". All 199 iNES files in fixtures/ and homebrew/ have byte 8 = 0 and byte 10 = 0. So PRG RAM always
  present is the documented reading for every header the core accepts. Honouring byte 10 bit 4, or NES 2.0's
  sizes, would be a new rule and stays out of 1.0.

## 8. Out of 1.0 unless the user says otherwise

PAL and Dendy, further mappers, audio output.
