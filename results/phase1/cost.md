# Phase 1 cost per increment

Wall clock is from starting the increment to its passing build, and includes reading upstream
examples. Build time is `bazel build //core:nes` after the library is cached. Failed attempts are
builds that refused the code; `attempts.md` has each one.

| Increment | Wall clock | Build time | Failed attempts | Hand-written proof lines | Mutants refused |
|---|---|---|---|---|---|
| State, flags, transfers (6 opcodes) | about 10 min (09:21 to 09:31 UTC, alongside the recheck) | 6 s | 2 (syntax, import path) | 0 | 8 of 8 |
| Read addressing modes, LDA LDX LDY (18 opcodes) | about 10 min (09:31 to 09:41 UTC) | 4 s | 1 (`get_or` vs `get_elem?`: switched the default tactic to `with_elements`) | 0 | 11 of 11 |
