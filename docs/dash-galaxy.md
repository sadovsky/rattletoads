# Certificate for a real TAS: Dash Galaxy in the Alien Asylum (2026-12-20)

**What is certified.** Under our proved model, the retimed controller trace
`games/dash-galaxy/v7-retimed.pads` brings Dash Galaxy in the Alien Asylum (NES, CNROM) from power-on
to the end of the game, where the game's own flag Game_Completed ($056F) is 1.

**Inputs.** The run is the user's any% TAS v7: controller 1 only, 22,077 frames to the last input,
56 frames faster than TASVideos 4254M. It was made and verified in BizHawk on the QuickNes core.

**ROM.** The ROM is commercial and not in this repository. It is checked by SHA-256:
`aefed6e4d3ee8eea1787fcbd83db78a49792a6a7d55a16e4f3f2666e231446d8`, 65,552 bytes. Its header says
mapper 3 (CNROM), 32 KiB PRG, 32 KiB CHR, vertical mirroring. Place the dump at
`fixtures/dash-galaxy/dash.nes`, then run:

    tools/verify-cert.sh games/dash-galaxy/dash-galaxy.cert

## What was needed

- **CNROM (mapper 3).** A spec extension, queued as R6 before the code. See `docs/review-queue.md`.
  - The game switches CHR banks with `LDA $931D,X / STA $931D,X` over the table 00 01 02 03. The value
    written always equals the ROM byte there, so the modelled AND bus conflict never changes it.
- **Nothing from the APU.**
  - The sound engine reads $4015 only inside `AND $4015 / STA $4015` and `ORA $4015 / STA $4015`. The
    value goes back to $4015 and never into RAM or a branch.
  - The game never writes $4017, so the APU frame flag is raised every 29,830 cycles. But I is set at
    every instruction boundary of the run: all 206,402,205 instructions of frames 0-24,099 of the
    retimed trace (`results/phase6/irq/dg-iflag.txt`, from `nes_frames … trace 0`). So no IRQ is ever
    taken; the IRQ vector ($9295) is a bare RTI in any case.
  - **Correction (2026-12-20):** an earlier version of this page said "the game clears I". The full
    trace shows that it does not.
  - Since the frame IRQ was modelled (queue AF1-AF5), the run's RAM is identical to the earlier
    model's in all 24,100 frames, stack page included, and the certificate is still VALID.

## How the trace relates to the published movie

The reference is QuickNES, the movie's own core. RAM was compared frame by frame using our proved
replay (`tools/coreram.py`, `nes_frames … ram`). Our frame k + offset was compared with QuickNES's
frame k, leaving out:

- the stack page;
- the zero-page bytes $8E, $90-$98 and $A2. These are short-lived values that sometimes differ by one
  while the game is otherwise in sync, a timing effect of the same kind as TG1.

The unmodified movie desyncs on our model from the title screen on. Three edits, each inserting one
frame, put it in sync for all 24,000 reference frames. Each insertion is a copy of the previous
frame's input, at a point where the game is not reading the pad:

| Edit | Reference (QuickNES) frame | Our frame | Wait loop PC | `LDA $2002` starts → read at | Cause |
|---|---|---|---|---|---|
| +1 | 0 (power-on) | 0 | — | — | Boot timing, not the race. v7 presses Start on every other frame from power-on. Our model, like Mesen, starts the game logic one frame later than QuickNES, so without the shift the game sees none of the presses and reaches floor 1 at 896 instead of 547. Our RAM equals Mesen's outside the stack page in all of the first 3,000 frames. |
| +1 | 5287 (floor 6, level load) | 5288 | $93F6 (`LDA $2002 / BPL`, NMI off, I set) | scanline 240, dot 333 → (241, 1) | **DG1:** the read is one dot before vblank; by T5 it reads clear and the flag is not set this frame. The loop polls a whole frame more (4,254 polls in our frame 5288). Trace: `results/phase6/dash-galaxy/dg1-trace-5288.txt`. |
| +1 | 16408 (floor 15, level load) | 16410 | $93F6 | 240/333 → (241, 1) | DG1, the same race (`dg1-trace-16410.txt`). |

No frame was dropped. On a console whose CPU/PPU alignment puts that read one dot later, the load
ends on the original frame, as on Mesen and QuickNES, and the original timing applies there. On one
whose alignment matches our model, the load takes the extra frame. DG1 is the same model limit as TG1:
our accesses are at the start of the CPU cycle, on whole dots. No access-placement change was tried
for this game.

So the retimed trace is 22,080 frames: the original 22,077 plus 3. Reference frame k maps to our frame:

- k + 1 for k < 5287;
- k + 2 for 5287 ≤ k < 16408;
- k + 3 after that.

Every floor change happens at the mapped frame. Game_Completed becomes 1 at QuickNES frame 23604 and
at our frame 23607.

## Where each emulator's run ends

This is what "syncs" means here. RAM per frame for each run is in `results/phase6/dash-galaxy/sync.md`.

| Emulator | Original movie (QuickNes's own trace) | Original + 1 frame at power-on | Retimed trace (3 inserted frames) |
|---|---|---|---|
| QuickNES (the movie's core) | **completes** (Game_Completed at frame 23604) | — | — (the reference for retiming) |
| Mesen | game over on floor 1 (misses the boot presses) | game over on floor 11 (frame 8070) | **completes** (frame 23605) |
| Nestopia | — | game over on floor 6 (frame 7211), like ours (DG1) | game over on floor 20 (frame 15822) |
| Rattletoads (proved) | game over on floor 1 (as Mesen, RAM identical for 3,000 frames) | game over on floor 6 (frame 7211, DG1) | **completes** (frame 23607): the certificate |

At DG1, our model and Nestopia agree, and Mesen and QuickNES agree; on hardware the CPU/PPU alignment
decides it.

## Checks

These are recorded in `results/phase6/dash-galaxy/cert-checks.txt` and `cert-checks-extra.txt`.

- **VALID:** the certificate as given, in 169 s with 12 MB. The earliest frame count at which it holds
  is 23,608.
- **INVALID:**
  - one frame fewer;
  - the wrong value;
  - the trace cut at half;
  - the header changed to mapper 1;
  - one PRG bit changed (both the SHA-256 check and the verifier itself refuse it);
  - the original v7 movie unretimed;
  - the trace with only the power-on edit.
- **Still VALID:** clearing the first Start press. The game takes any of the alternating presses at
  boot, so losing one doesn't matter.

## What the certificate establishes and what it does not

**Established:** valid completion under our model, from our start state (zero RAM, the Mesen-fitted
power-on PPU state and palette), for this input trace. The proved verifier accepts it only if the
spec's `valid` holds.

**Not established:**

- that the original 22,077-frame movie completes under our model (it does not without the three
  inserted frames);
- that it syncs on real hardware. Hardware RAM is not zero at power-on, and the CPU/PPU alignment
  varies, which decides DG1's race;
- optimality;
- that our model matches QuickNES or Mesen in general.

The frame count is 23,608 frames of replay, from power-on to the frame on which the flag is set. It
is not the movie's time to the last input.
