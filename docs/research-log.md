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
