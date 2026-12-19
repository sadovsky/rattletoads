# Phase 4 attempts (replay verifier)

Times UTC, 2026-12-19. Every attempt is a `bazel build` whose output was read; nothing was weakened.

| # | What | Result | Fix |
|---|---|---|---|
| 1 | `//spec:hardware` with the new `Replay.antt` | refused: "no `mod` line names this file" | `pub mod Replay` in `spec/specs/Lib.antt` |
| 2 | same | refused: `padded` used above its declaration | moved `padded` above `with_pad` (order only) |
| 3 | `//core:nes` with `core/src/replay.rt` (`boot`, `frame`, `replay`, `verify`) | refused: every goal of `frame` and `replay` open (no loop invariants yet) | invariants `replay-frame` (loop-fuel) and `replay-replay` (loop-k) in `core/proofs/Invariants.antt` |
| 4 | same | 4 goals open: the frame's return and preservation, the replay's preservation and return | `unfolding` lemmas `frame_from-suc-some`, `replay-zero`, `replay-suc-some` and 4 answers in `core/proofs/Lib.antt` |
| 5 | same | 1 goal open: `replay-replay-loop-k-preserved` stopped at grind_qf's 4,000,000-step limit | code only: the trace lookup moved into `pad_at` with the contract `result ≡ get_or trace k 0`. Spec and invariant unchanged |
| 6 | same | **passes**, all proved (17:12) | — |
