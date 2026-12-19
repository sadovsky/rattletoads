# Verification matrix

"Proved" means that a full `bazel build` with the pinned Rattle exited with 0 and its output is
archived under `results/`. Nothing else counts. Last updated 2026-12-19.

| Subsystem | Specification | Implementation | Proof | Tests | Assumptions and deviations |
|---|---|---|---|---|---|
| Toolchain | — | — | Not built | — | See `docs/toolchain.md` |
| Phase 0 probe (`phase0/`) | Written, unchecked | Written, uncompiled | **None** | None | — |
| Opcode table (`spec/opcodes.csv`) | Data only, 151 encodings | — | None | Structural check passes | Transcribed from the standard 6502 tables; not yet compared with NESdev or nestest. BRK is listed as 1 byte, though it skips a padding byte. Branch cycles are the base count: +1 if taken, +1 more across a page. |
| CPU | Not started | Not started | None | None | — |
| Bus, RAM, NROM | Not started | Not started | None | None | — |
| Interrupts | Not started | Not started | None | None | — |
| PPU, APU, input | Not started | Not started | None | None | — |
