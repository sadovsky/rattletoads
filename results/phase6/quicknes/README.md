# QuickNES trace hook and the first causes for Godzilla and Kid Niki (unproved tooling)

## The build

- Source: libretro QuickNES_Core at commit 26bb785, the version string in the user's core
  (`QuickNES 1.0-WIP 26bb785`). Cloned into ~/big/rattletoads/tools/quicknes-src and built in a
  copy outside the repository. The user's core stays read-only.
- `trace-hook.patch` adds about 50 lines (QuickNES is GPL-2.0-or-later; the patch is only the hook):
  - `QN_TRACE=FILE` writes event lines in the Mesen script's format (`R|W|N|I frame time scanline
    dot address value pc`) for $2000/$2001/$4014-$4017 writes, $2002/$4015/$4016 reads and NMI/IRQ
    entries, plus an `F frame ppu_frame_length cpu_length` line per frame. `QN_FROM` starts it at a
    frame.
  - `QN_IFROM`/`QN_ITO` add one `X frame pc a x y time scanline dot opcode` line per instruction in
    those frames.
  - QuickNES keeps no PPU dot counter. Time is CPU cycles from the start of QuickNES's frame (its
    frames start at vblank), and scanline/dot are derived as 241 + 3·time/341. The PC column of
    the event lines is 0000; the instruction lines carry it.
- Faithfulness check: on Godzilla with zeroed RAM, the rebuilt core's RAM and pad-read counts equal
  the user's core (the survey's `godzilla-quicknes-zero.bin`) byte for byte over 3,000 frames, and
  over 2,048 frames with the instruction trace on.

## Godzilla (password, QuickNES): first cause

- Godzilla's main loop does not wait for vblank. It works through each frame, and the NMI handler
  (about 116 scanlines long, $C003-$F00F) interrupts it wherever it is. So game logic depends on the
  main thread's cycle position when each NMI arrives.
- NMI times agree. QuickNES's and our NMI entries stay within ±5 cycles of each other over frames
  2,001-2,027, and QuickNES's PPU frame lengths alternate 29,780/29,781 like ours (1,038 and 988 of
  each over the first 2,026 frames).
- The main thread's position does not. The PC interrupted by each NMI differs from frame 2,001 on
  (QuickNES $8071, ours $803C, and so on). Three contributions were measured:
  - QuickNES powers on at the start of vblank: its first $2002 read (cycle 53) returns $80, ours $00.
    The one-frame boot retime aligns the frames, not the cycles.
  - QuickNES's OAM DMA always takes 513 cycles (`cpu_adjust_time(513)`); ours takes 513 or 514 by
    alignment (documented hardware).
  - NMI recognition at instruction boundaries lands up to an instruction apart.
- What it does to the game:
  - Frame 2,026: QuickNES's NMI lands inside the main thread's MMC1 serial write ($C3B1-$C3C9). The
    NMI does its own MMC1 write, and the main thread's write then fails its check at $C3C6 and
    retries.
  - Frame 2,045: the NMI lands inside the controller read loop ($C4A6-$C4B9) at a different bit
    (QuickNES 5 bits left, ours 2).
  - From frame 2,046 the RNG ($0021) and object state differ. This is the survey's 2,045/2,108 split.
- Test of a single rule: our model with OAM DMA fixed at 513 cycles (scratch tree, unproved) splits
  from zeroed QuickNES earlier (2,021 instead of 2,046).

## Kid Niki (QuickNES): first cause

- The README in the TAS repository already names it: the main loop does nothing but `inc RNG`
  ($00) while it waits for the NMI ($825B), so the random byte counts the CPU cycles left over in each
  frame.
- Per-frame RNG steps differ by 1-2 from the first frames (QuickNES 126, 145, 143, 183; ours 127,
  145, 144, 181). One step is one pass of the loop, so the frames differ by a few cycles. The game
  first uses the byte at frame 26.
- With OAM DMA fixed at 513 cycles the RNG still differs from frame 1.

## Verdict

Neither game has a single clean QuickNES rule behind its split. Both need cycle-exact agreement
with QuickNES's whole timing model: its power-on phase, its fixed 513-cycle DMA, its NMI timing
(`frame_length + 2 - extra/2`) and its frame parity, which follows QuickNES's own frame counter and
background bit. That is a pile of approximations, not a small `quicknes` profile. Record both as
"needs re-sync on an accurate core (TAS-side work)".
