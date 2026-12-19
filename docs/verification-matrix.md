# Verification matrix

"Proved" means that a full `bazel build` with the pinned Rattle exited with 0 and its output is
archived under `results/`. Nothing else counts. Last updated 2026-12-19 (second entry).

| Subsystem | Specification | Implementation | Proof | Tests | Assumptions and deviations |
|---|---|---|---|---|---|
| Toolchain | — | — | Compiler bootstrapped 2026-12-19; stages 4 and 5 equal (`results/phase0/bootstrap.txt`). Upstream `cat` example verifies, and its recheck with AnTT alone passes (`results/phase0/recheck-cat.txt`). | — | The bootstrapped `rattle` and AnTT are trusted for our crates (no theorem covers them); our code has no recheck yet (it needs a program with a claim). The compiler's own recheck needs 33 GB and was not attempted. See `docs/toolchain.md`. |
| Phase 0 probe (`phase0/`) | `phase0/specs/Lib.antt` (sum and carry over ℕ) | `add8`, `carry8`, `ram_read` | **Proved** 2026-12-19: `bazel build //phase0` exit 0, default tactic only, no axioms (`results/phase0/phase0-build.log`) | 4 mutants, all refused (`tools/phase0-mutants.sh`, `results/phase0/mutant-*.log`) | The spec is a probe, written by the same agent as the code, and not reviewed by a person. No run-time test of the compiled code. |
| Opcode table (`spec/opcodes.csv`) | Data only, 151 encodings | — | None | Structural check passes | Transcribed from the standard 6502 tables; not yet compared with NESdev or nestest. BRK is listed as 1 byte, though it skips a padding byte. Branch cycles are the base count: +1 if taken, +1 more across a page. |
| CPU: state, flags, transfers (TAX TAY TXA TYA TSX TXS) | `spec/specs/Cpu.antt`, `Transfer.antt`, **awaiting human review** | `core/src/lib.rt` | **Proved** 2026-12-19 (`bazel build //core:nes`, default tactic, no axioms) | 8 mutants refused (`core/mutants.txt`, `results/phase1/mutants/`) |
| CPU: read addressing modes, LDA (8 modes) LDX (5) LDY (5) | `spec/specs/Modes.antt`, `Load.antt`, **awaiting human review** | `core/src/lib.rt`, one function per opcode | **Proved** 2026-12-19 per opcode function; no decoder yet | 11 more mutants refused (wrap, endianness, page cross, cycles, sizes, registers) | Plain memory, no bus effects; `cycles < 2^63` required. See `docs/review-queue.md`. |
| CPU: decode and step for the 24 opcodes above | `spec/specs/Decode.antt` (table from `spec/opcodes.csv`), **awaiting human review** | `core/src/step.rt`, a 256-arm match | **Proved** 2026-12-19: for each opcode the step equals the spec's; unknown opcodes return false and change nothing | 5 dispatch mutants refused (`core/mutants-step.txt`); run-time test `//core:nes_test` passes (2 tests) | Undefined opcodes are not yet specified; see review queue |
| CPU: stores STA (7 modes) STX (3) STY (3) | `spec/specs/Store.antt`, `write`, `write_cycles`, **awaiting human review** | `core/src/store.rt` | **Proved** 2026-12-19, in step (37 opcodes decoded) | 6 store mutants + 1 step mutant refused; run-time test `stores` passes | Dummy reads of indexed stores not modeled |
| CPU: ADC, SBC (8 modes each), binary only | `spec/specs/Arith.antt`, **awaiting human review** | `core/src/arith.rt`; V by the bit trick | **Proved** 2026-12-19; one handwritten proof (`core/proofs/Lib.antt`, 14 lines: bit 7 of a byte, then the trick equals the sign rule) | 7 mutants refused (2 by the handwritten proof); run-time test `adds_and_subtracts` (6 cases) | D flag has no effect (2A03) |
| CPU: other instructions | Not started | Not started | None | None | — |
| Bus, RAM, NROM | Not started | Not started | None | None | — |
| Interrupts | Not started | Not started | None | None | — |
| PPU, APU, input | Not started | Not started | None | None | — |
