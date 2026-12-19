# Phase 5 cost

| Step | Wall time | Build time | Failed attempts | Proof lines | Mutants |
|---|---|---|---|---|---|
| Benchmark and profile by workload variation (`tools/bench.sh`) | about 12 min (17:17 to 17:29 UTC) | — | 1 script bug (a variable name clash, fixed before any result was kept) | 0 | — |
| Step 1: O3 targets | about 3 min (17:29 to 17:32) | O3 binaries build in seconds | 1 | 0 | — |
| Step 2: sprite scan from the line's first sprite in range | about 8 min to a proved build (17:32 to 17:40), then checks (tests, 27 screen ROMs at about 3 min) and the render mutant rerun (17:40 to 17:49) | `//core:nes` incremental 12.7 s, unchanged | 3 | about 30 (2 induction lemmas, 1 invariant, 2 answers) | 4 new, 37 rerun; 1 equivalent mutant replaced |
| Step 3: dot fast-forward (`quiet`, `jump`) | about 29 min (22:13 to 22:42 UTC) to proved, checked and benchmarked code | `//core:nes` incremental about 12 s per try; 9 tries | 8 builds refused (3 grind case-split limits, 2 import rounds, 1 false bound, 2 open goals before answers) | 86 | 11 new timing mutants; timing list rerun, 35 of 35 refused (partial) |
