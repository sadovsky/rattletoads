# Controller 2 in replay traces (queue RP9): checks, 2026-12-20

- Spec: `Replay.antt` `padded`. Trace entry k sets controller 1 = entry mod 256 and controller 2 =
  entry / 256 mod 256.
- Code: `core/src/replay.rt`.
  - `set_pad` and `frame` take 16-bit entries.
  - `verify` keeps its byte trace, so `harness/check` is unchanged.
  - New: `replay_pads2` and `verify_pads2`, with their loop invariant in `core/proofs/Invariants.antt`
    and two answers in `Lib.antt` (copies of `replay`'s).
- Harness:
  - `nes_replay … PADS2` (sixth word);
  - `nes_frames … ram2 PADS2`.
- Builds `../pad2-build1.txt` (missing `◌/◌` import) and `pad2-build2.txt` (proved).
- New run-time test `two_controllers`: `bazel test //core:nes_test` passes (`../pad2-test.txt`).

Unchanged: Maze, Thwaite and Dash Galaxy are VALID (`certs.txt`). The NROM tamper verdicts and
earliest frames are identical (`tamper-nrom.txt`).

Still due: a recheck of `nes_check`. Its claim's text is unchanged, but `valid` now reads controller 2
from entries above 255, which a byte trace never has.
