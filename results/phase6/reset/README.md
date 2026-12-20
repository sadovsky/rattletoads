# Console Reset in replays (RS1-RS5, RS1b, RS4b), 2026-12-20

The queue entries were pushed before the code: RS1-RS5 (994cdf1), approved by the lead; then
RS4b and RS1b (e89c128).

**Change.**
- **RS1, certificates.** A certificate may carry `resets F1,F2,...`: Reset is pressed at the start of
  those frames, before their first instruction. In the spec it is bit 16 of a trace entry
  (`reset_if`, `frame`). With no line, nothing changes, so every existing certificate means exactly
  what it did.
- **The reset itself** (`console_reset`): the CPU's reset entry (S - 3, I set, PC from $FFFC, 7
  cycles), with the rest of the console running 21 dots.
  - The PPU is reset as on the front-loading NES-001 (RS3). $2000 and $2001 become 0. The w toggle,
    t, x and the read buffer are cleared. Odd frame: no. Writes to $2000, $2001, $2005 and $2006 are
    ignored until (261, 1), via the new field `resetting`.
  - The APU (RS4, RS4b): $4015 = 0, the DMC level keeps bit 0, the frame IRQ flag is cleared, and the
    frame counter restarts as if the stored $4017 value were written.
  - RAM, the cartridge (RS5) and the APU phase are kept.
- **Choices, not documented behaviour.**
  - RS-a: the PPU dot position is unchanged.
  - RS-b: the DMC IRQ flag is cleared.
  - RS-c: the $4017 rewrite happens at the reset, not 10 clocks before code starts.
  - RS1: the press lands at the frame boundary. Where inside a frame a real press lands is not
    modelled.
- **MMC1:** a real MMC1 is not reset by the console button either; the cartridge connector has no
  reset line. RS5 keeps every mapper's registers.
- **RS1b:** in a frame that starts with Reset, the frame-end check reads the scanline after the reset.

**Proof.** `build1.txt`.
- No new handwritten proof lines.
- Two code arrangements were needed: `dot_core` updates `late` and `resetting` after the scroll update,
  and `frame` is split into `frame_at` after `reset_if`.
- 25 mutants refused (`mutants.txt`). The lists are `core/mutants-rs-replay.txt` (17),
  `core/mutants-rs-ppu.txt` (5) and `core/mutants-rs-timing.txt` (3).

**blargg reset ROMs** (`blargg-reset.txt`). The runner now presses the proved `console_reset` when a
ROM asks for Reset.
- cpu_reset: registers and ram_after_reset pass (they passed before with the CPU-only reset).
- apu_reset 4015_cleared passes.
- apu_reset irq_flag_cleared passes. It failed #3 before RS4b.
- apu_reset len_ctrs_enabled fails #3 ("length counters enabled at reset"): the length counters are
  not modelled.
- apu_reset 4017_timing (#3), 4017_written (#2) and works_immediately (#2) fail before any reset is
  pressed. These are power-on APU state, outside RS.
- The ROMs come from the same public test-ROM repository as the other blargg ROMs. Their sums are in
  `sha256.txt`.

**Other checks.** blargg $6000 verdicts, the screen ROMs, nestest, Dormann, and every existing
certificate are unchanged, except that cpu_reset/ram_after_reset still passes 8,500 instructions later (the fuller reset) (`certs.txt`, `blargg.txt`, `blargg-screen.txt`, `nestest.txt`,
`dormann.txt`).

**Jungle Book** (the user's debug-code run, one Reset at movie frame 290) is certified in
`games/jungle-book/`.
- Retimed +1 frame, so the Reset is at frame 291 and the claim is Level $035D = 10 (the Final Screen)
  after 3,325 frames.
- QuickNES (libretro, zeroed RAM, `retro_reset` before frame 290) reaches the same value at its frame
  3,323. Our RAM equals it on 3,582 of 3,599 frames.
- `tamper-jungle-book.txt`: every variant is INVALID, including the Reset removed, moved one frame
  later or earlier, and an extra press added.

**Zombie Nation** (25 resets, 4 frames apart, debug route) does not sync under RS1. Reset_Count $010F
ends at 19 instead of 25.
- Traced: the reset handler (0f:fd2a) waits for 3 vblanks by polling $2002 (FD3B/FD3E). After our reset
  at frame 5, the poll in frame 6 reads $2002 exactly at (241, 1). That is the documented race where
  the read returns the flag clear and suppresses it, so the vblank is missed and the wait runs a frame
  long. The next reset then comes before Boot counts.
- QuickNES does not model the race.
- Turning off the RS3 write-ignore window changes nothing.
- Whether this run works depends on where inside a frame each press lands, which RS1 does not model.
  Left to the lead.

**Tools.** `tools/bk2pads.py` prints a movie's reset frames. `tools/coreram.py --resets` calls the
core's `retro_reset` before those frames; the survey's QuickNES references never pressed Reset before.
