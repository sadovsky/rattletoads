# LC1: APU length counters (2026-12-20)

Queue entry LC1 (documented hardware, approved by the lead). Spec: `Bus.antt` (`length_status`,
`length_load`, `lengths_enable`, `length_reload`, `apu_write`, the $4015 read), `Timing.antt`
(`half_events`, `length_halt`, `length_after`, `lengths_run`, `apu_run`). Code: `bus.rt`, `timing.rt`.

- `build.txt`: proved (`//core/... //harness/... //spec/...`).
- `mutants.txt`: 27 of 27 refused (`core/mutants-lc1-bus.txt` 16, `core/mutants-lc1-timing.txt` 11).
- `blargg.txt`: apu_test 1-len_ctr, 2-len_table, 5-len_timing now pass (all 8 pass); instr_timing
  2-branch_timing passes; 1-instr_timing runs through the official opcodes and stops at $8B (unstable,
  undefined by design). apu_reset (run separately): len_ctrs_enabled and works_immediately now pass;
  4015_cleared and irq_flag_cleared pass; 4017_timing #3 and 4017_written #2 still fail (power-on).
- `blargg-screen.txt`, `nestest.txt`, `dormann.txt`: unchanged from `results/phase6/mmc3b/`.
- `certs.txt`: all 17 certificates VALID (15 games, Maze, Warp).
