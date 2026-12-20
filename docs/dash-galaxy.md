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
  - The game clears I and never writes $4017, so on hardware the APU frame IRQ would fire. Its vector
    ($9295) is a bare RTI. Our model has no frame IRQ. Even so, our RAM equals Mesen's outside the stack
    page for the first 3,000 frames.
  - The two divergences below happen with I set, so no IRQ is involved in them.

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

| Edit (QuickNES frame) | Inserted | Cause |
|---|---|---|
| 0 | 1 frame at power-on | Boot timing. v7 presses Start on every other frame from power-on. Our model, like Mesen, starts the game logic one frame later than QuickNES, so without the shift the game sees none of the presses and reaches floor 1 at 896 instead of 547. Ours and Mesen agree here: our RAM equals Mesen's outside the stack page in every one of the first 3,000 frames. |
| 5287 (floor 6) | 1 frame | **DG1.** A level load waits for vblank with `LDA $2002 / BPL` (NMI off). In our model that LDA starts at scanline 240, dot 333, so its read falls one dot before vblank. By T5 it reads the flag clear, the flag is not set that frame, and the load ends a frame later than on Mesen and QuickNES. This is the model limit already logged as TG1: our accesses are at the start of the CPU cycle. |
| 16408 (floor 15) | 1 frame | DG1 again: the same loop, read at (241, 1). |

So the retimed trace is 22,080 frames: the original 22,077 plus 3. Reference frame k maps to our frame:

- k + 1 for k < 5287;
- k + 2 for 5287 ≤ k < 16408;
- k + 3 after that.

Every floor change happens at the mapped frame. Game_Completed becomes 1 at QuickNES frame 23604 and
at our frame 23607.

## Second opinions

These runs are tabulated in `results/phase6/dash-galaxy/sync.md`.

- **Mesen, retimed trace:** completes the game too, with Game_Completed at frame 23605 (ours 23607).
  Every floor change through floor 24 is on the same frame as ours.
- **Mesen, original movie plus only the boot frame:** gets through floor 6 but has a game over on
  floor 11.
- **Nestopia, original movie plus the boot frame:** has a game over on floor 6, exactly as our model
  does. Nestopia shares our outcome of the DG1 race.
- **Nestopia, retimed trace:** follows our route to floor 20, then has a game over there.

So at DG1, our model and Nestopia agree, and Mesen and QuickNES agree.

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
