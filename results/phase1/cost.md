# Phase 1 cost per increment

Wall clock is from starting the increment to its passing build, and includes reading upstream
examples. Build time is `bazel build //core:nes` after the library is cached. Failed attempts are
builds that refused the code; `attempts.md` has each one.

| Increment | Wall clock | Build time | Failed attempts | Hand-written proof lines | Mutants refused |
|---|---|---|---|---|---|
| State, flags, transfers (6 opcodes) | about 10 min (09:21 to 09:31 UTC, alongside the recheck) | 6 s | 2 (syntax, import path) | 0 | 8 of 8 |
| Read addressing modes, LDA LDX LDY (18 opcodes) | about 10 min (09:31 to 09:41 UTC) | 4 s | 1 (`get_or` vs `get_elem?`: switched the default tactic to `with_elements`) | 0 | 11 of 11 |
| Decode table and 256-arm step for the 24 opcodes, run-time test | about 8 min (09:32 to 09:40 UTC) | 7 s (step proved in the 9-action build) | 3 (generator passed an extra argument; `[]` import; test needed the cycle bound) | 0 | 5 of 5 |
| Stores STA STX STY (13 opcodes); step now over CPU and memory | about 7 min (09:46 to 09:53 UTC) | 8 s | 0 | 0 | 7 of 7 |
| ADC, SBC (16 opcodes) | about 4 min (09:53 to 09:57 UTC) | 6 s | 2 (the overflow goal, answered by hand; a missing import) | 14 | 7 of 7 |
| CMP CPX CPY AND ORA EOR BIT (40 opcodes) | about 4 min (09:57 to 09:59 UTC) | 6 s | 1 (BIT's mask goal, answered by hand) | 10 | 10 of 10 |
| ASL LSR ROL ROR INC DEC INX INY DEX DEY (32 opcodes) | about 7 min (10:00 to 10:03 UTC) | 6 s | 2 (6 bit goals answered by hand; a nested tactic call) | 9 | 9 of 9 |
| Flags, NOP, branches, JMP (18 opcodes) | about 7 min (10:04 to 10:07 UTC) | 6 s | 1 (test helper missed the cycle bound) | 7 | 7 of 7 |
| Stack, JSR/RTS, BRK/RTI (8 opcodes; all 151 now in step) | about 7 min (10:07 to 10:11 UTC) | 7 s | 1 (two run-time test expectations wrong: $00 is now BRK; reset sets I) | 12 | 12 of 12 |
| Differential nestest harness and opcodes.csv check | about 10 min (10:11 to 10:13 UTC) | 1 s harness build, under 1 s run | 0 | — | all 5,004 states agree |
| NMI, IRQ, reset entries | about 4 min (10:14 to 10:15 UTC) | 6 s | 0 (test helper renamed to avoid a clash with `reset`) | 3 | 5 of 5 |

The 256-arm `match` proved in seconds with the default tactic once each arm ends in `return`, so the
dispatch-size risk noted in docs/toolchain.md has not appeared at this size.
