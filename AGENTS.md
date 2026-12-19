# Working in this repository

Rattletoads is an NES emulator in Rattle, a Rust-like language whose contracts and proofs are written
in AnTT. Neither is Rust, Lean or Agda. Before writing any `.rt` or `.antt` file, read
`third_party/rattle/skills/rattle/SKILL.md` and `third_party/rattle/skills/antt/SKILL.md` from the
pinned upstream checkout (`tools/fetch-rattle.sh`), and `docs/toolchain.md` here.

## Rules

1. Read the pinned Rattle documentation and examples before generating code. Copy names from the
   compiler's output; never guess them.
2. Work in small, independently checkable increments. Phase 0 comes first.
3. Keep `spec/` independent of the implementation. Never weaken a specification, strengthen a
   `requires`, or add `proved = False`, `unproved` or `axioms` to make a proof pass.
4. Do not invent language syntax, proof output, benchmark results or successful builds. Code that no
   build has checked says so in its header and in `docs/verification-matrix.md`.
5. Keep failing tests and proof counterexamples as regression artifacts.
6. Specification changes and new trusted assumptions need explicit human review.
7. Host I/O stays outside the verified core unless it is modeled and verified.
8. No copyrighted commercial ROMs. Use redistributable fixtures or locally supplied files.
9. After each milestone, update `docs/verification-matrix.md` and `docs/research-log.md`.
10. Never count an admitted, skipped or assumed theorem as a proof.

## Layout

`spec/` specifications, `core/` implementation, `host/` unverified adapters, `tests/` and `fixtures/`
for differential testing, `tools/` scripts, `results/` measurements, `docs/` notes. Each Rattle crate
keeps `src/`, `specs/` and `proofs/` as upstream's guide describes.
