# Third-party game certificate: Thwaite (2026-12-19)

**The game.** Thwaite is a missile-defence game by Damian Yerrick (pinobatch), licensed GPL-3.0.

- Source: https://github.com/pinobatch/thwaite-nes, commit 00e36745188bc165990f60eed6b093c3ce6ad0e3.
- Built locally by `games/thwaite/build.sh`, which uses ca65/ld65 from cc65 V2.19 (commit 555282497c3e,
  zlib licence), also built from source into the gitignored `fixtures/src/`.
- ROM: 40,976 bytes, sha256 `ee51cd9562f28195ba015d9857c6c4fc9bf67cdfb213e95f655e586b92195173`. It is
  not committed. A fresh clone and build gave the same bytes.
- Header: mapper 0, 2×16 KiB PRG, 8 KiB CHR ROM; the proved parser accepts it.
- Hardware it needs:
  - **Used:** NMI, OAM DMA, sprite 0, pads.
  - **Disabled by the game:** the APU frame IRQ and the DMC IRQ (`$4017`/`$4010` writes at reset).
  - **Polled:** a Super NES mouse; with none attached the title uses the pad.
  - **Sound:** writes go to the stored APU registers only.

**Cross-check against the reference cores** (`thwaite-compare.txt`, `tools/gamecompare.py`).

- Setup: both sides got the same input trace, byte k held in frame k, over 5,300 frames: title,
  cutscene, level 1, level 2, game over. Our side is the proved `boot` and `frame`. Each frame compares
  CPU RAM exactly, and pictures through one colour map voted by frames.
- **Mesen:**
  - RAM is equal in 5,299 of 5,300 frames, leaving out the stack page $01F0-$01FF; the only other
    differing frame is 170.
  - The picture is equal in 5,294 frames. The rest are frames 0-4 (TG2) and frame 170 (TG3).
  - With the stack page included, RAM is equal in 5,097 frames; the only difference is $01F5 (TG1).
- **Nestopia:** RAM is equal in 5,296 of 5,300 (stack page left out) and the picture in 5,295.
- Findings, each logged in the review queue and none changed:
  - **TG1, NMI one instruction early.** At frame 6 our NMI interrupts the code one instruction before
    Mesen's does, leaving a different return address on the stack. No integer start dot and no
    lag/access-placement variant fits Thwaite and blargg's NMI tests together (`thwaite-timing/`):
    every variant that fits Thwaite breaks blargg ppu_vbl_nmi 05, 06 or 08. It is a model limit, kept.
  - **TG2, power-on palette.** Palette RAM is zero at power-on in our model, while Mesen uses a table,
    so frames 0-4 show a different backdrop. Picture only.
  - **TG3, frame-cut granularity.** Our frame ends at an instruction boundary, Mesen's at an exact dot.
    At frame 170 one loop counter and a 5-row band of the picture differ; the next frame agrees again.

**Certificate** (`games/thwaite/thwaite.cert`).

- Predicate: `gameHour` ($03DE, from the build's `thwaite.dbg`) = 1 after 3,428 frames. It is first
  true at that frame: 3,427 is INVALID.
- What it means: the first level (6:00) ended with houses standing, and the clock moved to 7:00.
- Input:
  - Start at frames 10-13 (title);
  - then A on two frames of every eight until frame 1,495. This advances the cutscene text, then fires
    at the crosshair's starting point.
  - Found by scripted play on our proved replay; not optimised.
- The same RAM byte is 1 in Mesen and Nestopia at the same frame: RAM agrees there.
- Checks (`thwaite-checks.txt`):
  - VALID at 3,428 and 4,000 frames; INVALID at 3,427 and with value 2.
  - Score 65 ($03DA = $41) holds after 3,128 frames, not 3,127.
  - No Start at the title: INVALID, even at 6,000 frames.
  - Mapper-1 header: rejected by `parse`.
  - One flipped ROM bit: the SHA-256 check refuses it.
- **Limit of the predicate.** A trace cut at frame 200, after which nobody fires, is still VALID at
  6,000 frames, because the first level can be survived without shooting. So the certificate shows
  "level 1 survived", not good play. A score predicate is stronger: 65 needs the houses kept.

**What this certificate establishes.** Under the reviewed spec, running this ROM from `boot` on `tick`
with this trace reaches `gameHour` = 1. The ROM bytes and the trace are fixed by their SHA-256 values.

- It does not establish that Mesen or hardware behaves the same. That is the cross-check above: close,
  with TG1-TG3 found.
- RP1/RP8 apply as for Maze: zero RAM, and a power-on state fitted to Mesen.
