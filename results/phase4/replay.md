# Phase 4: proof of speedrun — the first replay certificate

**Certificate.** `homebrew/maze/maze.cert`: Maze (`homebrew/maze/maze.nes`, SHA-256 71f1ea64…1e1f59) is
won, RAM $0004 = 1, after 1,216 frames from power-on with controller 1 from `maze.pads` (1,216 bytes).

    $ tools/verify-cert.sh homebrew/maze/maze.cert
    VALID                     (7.2 s)

**What VALID means.**

- `verify` (`core/src/replay.rt`) is proved to accept only when the spec's
  `valid rom pads 1216 4 1` is true (`spec/specs/Replay.antt`, awaiting review as RP1-RP5).
- `valid` means: `parse` accepts the image, the machine started from `boot` runs 1,216 frames of the
  trace on the proved system step `tick`, and CPU RAM $0004 is 1 afterwards.

**What VALID does not mean:**

- It holds under the model only (CPU, PPU timing and rendering as specified; no APU or IRQ).
- It holds for the start state RP1 only: zero RAM, and the PPU at line 0 (refcompare showed both
  reference cores start the PPU near vblank).
- It does not show that the run is optimal, that a person played it, or that it meets a category's
  rules (PROPOSAL, Phase 4).

**Trusted, outside the proof.**

- The CLI glue (`harness/replay`), which reads the files and the four numbers.
- `tools/verify-cert.sh`, which checks the two SHA-256 sums with `sha256sum`.
- The Rattle toolchain and the specs themselves.

**The game.**

- Maze was written for this project because no prebuilt NROM homebrew game with a stated permissive
  licence could be confirmed:
  - Shiru's games state no licence.
  - pinobatch's are GPL and ship source only, and no 6502 assembler is installed here.
- It is MIT like the rest of the repository: `homebrew/maze/maze.s`, built by `homebrew/maze/build.py`
  with `tools/asm6502.py`.
  - The assembler takes its opcodes from `spec/opcodes.csv`, so the game uses only instructions the
    spec defines.
- Play: a square moves one pixel per frame through a generated maze. Reaching the goal sets `won`.
- The trace is a shortest path found by breadth-first search over pixel positions with the game's
  collision rule, after 12 idle frames.

**Checks** (`replay-checks.txt`):

| Case | Verdict |
|---|---|
| certificate as written | VALID |
| 1,215 frames (one short) | INVALID; the goal is reached in frame 1,216 |
| 1,216 frames, 1,400 frames (the flag stays set) | VALID |
| value 2 in place of 1 | INVALID |
| the move at frame 600 removed (rest of the trace one frame earlier), at 1,216, 1,400, 3,000 frames | INVALID |
| trace cut at 700 frames, 3,000 frames | INVALID |
| header changed to mapper 1 | INVALID (rejected by `parse`) |
| one ROM bit changed | INVALID (SHA-256 mismatch, before the replay) |

**Cross-check on the reference cores (unproved).**

- Mesen and Nestopia, fed the same trace one byte per `retro_run`, both set RAM $0004 = 1 first in
  their frame 1,216 (index 1215).
- Their final positions (220, 200) and the NMI counter (1,273) agree with each other.

**Mutants.** `core/mutants-replay.txt`, 12 variants of `replay.rt`; all refused (`mutants-replay.txt`).
They cover:

- the frame boundary (240, no visibility check, flipped start);
- the pad (not set, set on pad 2, 1 past the end, pad 2 pressed at boot);
- the predicate (RAM mask, value ignored);
- the replay (a skipped frame, fuel 30,001, the scanline of flat memory).

## Start state changed by RP8 (2026-12-19)

Certificates checked before the RP8 commit used the old start state (PPU at scanline 0, dot 0) and
frame boundary (scanline 241). Since RP8 the PPU starts at dot 28 and frames end at scanline 240, to
match Mesen frame by frame (user decision; `power-on-fit.md`). Maze's certificate was rechecked under
the new definitions: VALID, still first true at frame 1,216, and all tamper tests unchanged
(`rp8/replay-checks.txt`).

## Start-state change, 2026-12-19 23:20 UTC: power-on palette (TG2b)

User decision: the 32 palette bytes at power-on are Mesen2's table (`paletteRamBootValues`) instead of
zero (review queue TG2b; hardware leaves them unspecified). Every certificate in this folder was issued
with a zero palette. Both were rechecked on the new start state: Maze VALID at 1,216 frames, Thwaite
VALID at 3,428, the same earliest frame counts, every tampered variant as before
(`results/phase6/tg2/replay-checks.txt`). Neither game reads the palette back, so RAM is unchanged.
