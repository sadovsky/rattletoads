# Mesen2 bus and instruction traces (unproved tooling)

Mesen2 2.1.1 Linux x64 (`Mesen_2.1.1_Linux_x64.zip`, sha256
7a9947575cc198209f743fef83fb2b702b786ea705506bdf3f2aea01ab7c1ce9) is downloaded outside the repository,
into ~/big/rattletoads/tools/mesen2/x/. Its settings live in a separate HOME, with only
`Debug.ScriptWindow.AllowIoOsAccess` turned on so the script can write files. Network access stays off.

    HOME=$M/home PADS=p1.pads OUT=x.mtr FRAMES=N [FROM=K] $M/x/Mesen --testRunner game.nes trace.lua

- `trace.lua` / `trace2.lua` feed a one-byte-per-frame pad file through `emu.setInput` at each input poll.
  They log every read of $2002 and $4015, every write of $2000-$2001 and $4014-$4017, and NMI/IRQ entries.
  Each line is `R|W|N|I frame cycle scanline dot address value pc`. `trace2.lua` starts logging at frame
  FROM.
- `exec.lua` logs every instruction whose cycle count falls in [LO, HI]. FROMF delays attaching the exec
  callback.
- `ourevents.py ROM TRACE` turns `nes_frames ROM N OUT PADS trace FROM` output into the same event lines.
- `evdiff.py A B` prints the first mismatch, comparing CPU cycle, scanline and dot; Mesen's dot is the
  last dot it ran. `execdiff.py MESEN OURS LO HI` does the same per instruction.
- `persist.py OURS.ram MESEN.bin` gives the first frame from which RAM outside the stack page differs
  for 30 frames in a row.

The cycle numbers and PPU positions of the two emulators agree exactly from power-on. For example,
Vice's first `STA $2001` is at cycle 17, dot 54 in both.
