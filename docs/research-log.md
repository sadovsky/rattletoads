# Research log

## 2026-12-19 — Phase 0 begins

- Confirmed that upstream Rattle exists and pinned it (`RATTLE_COMMIT`). Read its README, guide,
  threat model, bootstrap documentation and both agent skills. Findings are in `docs/toolchain.md`.
- The Rust nightly that AnTT pins and its musl target install cleanly.
- **The compiler bootstrap has not been run.** Upstream's script deletes all stages on start, so
  `tools/bootstrap-resumable.sh` was written to run the same steps with per-stage markers. It is
  itself untested.
- The development container has 4 cores and 16 GiB; upstream asks for 32 GiB and reports four to six
  hours on 12 cores. Whether the bootstrap fits is unknown.
- Wrote the Phase 0 probe crate (`phase0/`) from upstream's documented syntax. Unchecked.
- Wrote `spec/opcodes.csv` and `tools/check_opcodes.py`. The check recomputes 107 of the 151 opcodes
  from the aaabbbcc encoding pattern and the cycle counts of reads, stores and read-modify-writes
  from their addressing modes. It passes, and it rejects a deliberately wrong row.
- Effort so far: no proofs attempted, so no proof cost to report.

## 2026-12-19 — Compiler bootstrapped, probe crate proved

- Fetched the pinned upstream (`tools/fetch-rattle.sh`, 1.0 GB). Installed Bazelisk v1.25.0 as a user
  binary (`~/.local/bin/bazel`, no sudo; the release publishes no checksum, so its sha256 `fd8fdff4…`
  was only recorded). The AnTT nightly and its musl target installed through rustup.
- Host this time: 16 shared cores, 23 GiB, AVX2, WSL2. Ran `tools/bootstrap-resumable.sh` with
  `JOBS=3 OMP_NUM_THREADS=4 CARGO_BUILD_JOBS=4` and a watchdog that would have stopped it below 2 GiB
  available. It **passed on the first run**: 4 h 43 min wall time, stages 4 and 5 byte for byte equal,
  largest process 7.3 GiB, lowest available memory 12.8 GiB. So upstream's 32 GiB is not needed at this
  parallelism. Stage 1 took 3 h 27 min of it. Numbers in `docs/toolchain.md`, logs in `results/phase0/`.
- `tools/bootstrap-resumable.sh` worked as written. Changed it so that rebuilding a stage drops the
  markers of every later stage (they would otherwise be stale), and documented how to limit its
  parallelism. Its resume path was not exercised, since nothing stopped the run.
- `echo hello | bazel run //tests/programs/cat` in the upstream folder verified and printed `hello`.
- `bazel build //phase0` **exited with 0 on the first attempt**, unchanged from the earlier session:
  the default tactic (`auto`) closes every goal of `add8`, `carry8` and `ram_read`, including the
  bounds goal of the indexed read, with no handwritten proof and no axioms. 302 s from clean, nearly all
  of it checking the standard library.
- Since a pass on the first try can mean weak contracts, broke each body on purpose
  (`tools/phase0-mutants.sh`). All four mutants are refused with open goals, and the checker prints
  counterexamples: dropping the carry in `add8` fails at a = 255, b = 0, carry = true; `> 256` in
  `carry8` fails at the same values; `% 1024` in `ram_read` leaves `returns` open; `% 4096` leaves
  `in_bounds-ram : (address % 4096) < 2048` open. Logs kept as regression artifacts.
- Effort: no proof was written by hand, so the proof cost of the probe is zero lines. The bootstrap is
  a one-time cost of about five hours on this machine.
- Next: the backend recheck with AnTT alone, then the first real specification: the 2A03 register
  state and one instruction family, to measure proof cost on a non-trivial function.
