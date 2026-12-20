# RP10: power-on RAM as a stated certificate parameter (2026-12-20)

Queue entry RP10 (`docs/review-queue.md`), proposed before code (74060ba).

- **Spec** (`spec/specs/Replay.antt`): `bus_start_ram`, `boot_ram`, `checked_ram` and `valid_ram ram rom
  trace n address value`, which is `valid` with CPU RAM at power-on given. `valid` is unchanged, so
  every earlier certificate means the same.
- **Code** (`core/src/replay.rt`): `boot_ram` and `verify_ram`, proved sound against `valid_ram` on the
  first build. 0 new handwritten proof lines; `verify_ram` reuses `replay_pads2`.
- **Glue (unproved):**
  - `nes_replay ROM PADS N ADDR VALUE ram RAMFILE [PADS2]`.
  - `nes_frames … ramimg FILE`.
  - `tools/verify-cert.sh` and `tools/cert-tamper.py` read `ram` and `ram_sha256` lines.
- **Mutants:** `boot-ram-ignored`, `verify-ram-zero-boot`: 2 of 2 refused (`mutants/`).
- **Unchanged:** nes_test passes; Maze, Thwaite, Shockwave, Dudes With Attitude and Commando are still
  VALID. `verify` is untouched, so `harness/check`'s rechecked claim is unchanged.
- **Certificate** (`games/hollywood-squares/`): the user's Hollywood Squares v3-full TAS (3,280 frames,
  BizHawk QuickNes) with the one-frame boot shift, from libretro QuickNES's power-on RAM.
  - The image is `quicknes-power-on.ram`: 2,044 bytes $FF and four with one bit clear, dumped from the
    core at load.
  - The car is won (money `$0056/$0057` = 47,260, so `$0057` = `$B8`) at frame 3,281, the earliest.
    VALID.
  - Every tampered variant is INVALID, including the same certificate with all-zero power-on RAM.
    That shows the movie really depends on the stated image.
  - Against QuickNES with its own RAM, our RAM is equal in every frame from 3,039 to 3,680 (end of the
    run); 61 frames between 260 and 3,038 differ for a frame or two and agree again.
