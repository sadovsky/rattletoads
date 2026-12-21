# PW1: the APU frame counter at power-on and Reset (2026-12-21)

Queue entry PW1 (documented hardware; amends AF1 and RS-c). NESdev "PPU power up state": it is as if $4017 were
written 10 clocks before the first instruction. Spec: `Replay.antt`. Code: `replay.rt` and the harness mains.

- `build.txt`: proved.
- `mutants.txt`: 9 new (`core/mutants-pw1.txt`) and 2 rewritten ones (`core/mutants-rs-replay.txt`), all refused.
- `blargg-extra.txt`: apu_reset 4017_timing and 4017_written pass; both failed before. All six apu_reset ROMs pass.
- `blargg.txt`, `blargg-screen.txt`, `screen/`, `nestest.txt`, `dormann.txt`: no verdict changed since SO1.
- `certs.txt`: the 27 certificates, all VALID, none reissued.
