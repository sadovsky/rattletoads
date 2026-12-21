# Instructions as bus cycles, stages 0 and 1 (CY1-CY6, 2026-12-21)

Queue entries CY1-CY6; design in `docs/cycle-step-design.md`. `tick` does not use the bodies yet.

- `build.txt`: `//core/... //harness/... //spec/...` proved. `nes_replay` and `blargg_run` are byte for byte the ones
  of RR1-RR5, so the blargg ROMs and the 27 certificates were not rerun.
- `nestest.txt`, `dormann.txt`: pass (on the old step, which is what runs).
- `mutants-stage0.txt`: the 83 mutants of the restated rules' files, all refused; six (ANC, ALR, ARR, AXS) were pointed
  at the functions the code moved to.
- `mutants-stage1.txt`: 39 new (`core/mutants-cycle.txt`, `-bodies.txt`, `-perform.txt`), all refused.
- **Gate** (`core/proofs/Flat.antt`): `opcode-flat` for all 256 opcodes, `irq-flat`, `nmi-flat`. On flat memory only: it does
  not show the order of accesses, their side effects or the polls.
- `gate-faults.txt`: four faults put into a body's spec and code together, so that the code still proves; each is
  refused, by the gate alone (`gate-faults.py` is the script, with its paths taken out).
