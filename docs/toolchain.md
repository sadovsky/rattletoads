# Toolchain notes (Phase 0)

Findings about upstream Rattle, from reading its documentation at the pinned commit. Nothing below
has been confirmed by running the toolchain yet; each claim cites the upstream file it comes from.
Paths are relative to the upstream repository.

## Pin

| | |
|---|---|
| Repository | https://github.com/anthropics/rattle |
| Commit | `3237c1496bb7566637d2bacf51c67d8c984d4e56` ("Initial release", 2026-12-17), in `RATTLE_COMMIT` |
| License | Apache-2.0, with third-party notices (`LICENSE`, `NOTICE`) |
| Status | Research preview, unmaintained, not security audited (`README.md`) |

## Prerequisites (`rattle/README.md`)

- x86-64 Linux with AVX2. It is the only supported host and target.
- To bootstrap the compiler: rustup (Rust `nightly-2026-08-15` with the `x86_64-unknown-linux-musl`
  target), gcc, Bash 4.4+, coreutils 8.31+, network access, and **32 GiB of memory; four to six hours
  on 12 cores**. There is no prebuilt compiler.
- To build crates: Bazelisk as `bazel` (Bazel 9.3.1), 16 GiB of memory, about 10 GB of disk. The first
  build checks the logic and standard library, about 5 minutes on 12 cores.

## How it works

```mermaid
flowchart LR
    RT["src/*.rt<br/>code + contracts"] --> FE["Front end<br/>(trusted)"]
    FE --> MIR[MIR]
    SP["specs/*.antt"] --> OB[Proof obligations]
    MIR --> OB
    PR["proofs/*.antt"] --> CK["AnTT checker<br/>(trusted)"]
    OB --> CK
    MIR --> BE["Verified backend"]
    BE --> EXE[x86-64 Linux executable]
    CK -->|all goals closed| EXE
```

- **Contracts**: functions carry `requires` and `ensures` clauses written in AnTT over mathematical
  values (a `u8` is a natural number, an array is a list). `#[total]` adds no panic and termination
  (`rattle/docs/GUIDE.md`).
- **Fixed-width arithmetic**: `+`, `-`, `*`, `as`, shifts and indexing have no run-time check; each
  is a proof obligation. Wrapping is explicit through methods such as `wrapping_add`, whose contract
  is `result ≡ (self + other) % 2 ^ bits`. This fits the proposal's rule to represent fixed-width
  arithmetic explicitly.
- **Proof checking**: building a crate verifies it. `bazel build` exiting 0 is the verdict;
  `bazel run //PKG:NAME.dev` is the fast loop and gives no verdict. Proofs cannot contain holes or
  add axioms; a crate may opt into listed axioms in its Bazel file, and a build prints them.
- **Executables**: `rattle_binary` produces a static x86-64 Linux executable through the verified
  backend. `o3 = True` gives an optimized build under the same theorem.
- **External interfaces**: IO goes through system calls that contracts can describe
  (`rattle/tests/programs/cat`). A `main` that uses `println!` must be `#[unconfined]` and can
  promise nothing itself, so contracts go on the functions it calls. Foreign functions are axioms
  and void the end-to-end theorem.

## Consequences for Rattletoads

- The core (CPU, bus, mapper) should be `#[total]` library code with contracts stated against
  `spec/`; ROM loading and trace output are a thin `#[unconfined]` host around it.
- The specification is AnTT: a state record and a step function over `ℕ` and lists. The
  implementation is Rattle over `u8`, `u16` and arrays. They share no code.
- Tactics do no induction and have a step limit per declaration, and very large functions can exceed
  it (`GUIDE.md`, "What is missing"). A 151-way opcode dispatch in one function is a risk; expect to
  split by instruction and addressing mode. To be measured in Phase 0.
- No `include_bytes!`, build scripts or package manager. Opcode tables must be ordinary source.
- Only x86-64 Linux. No graphical host is possible inside the verified part.

## Trusted base for any Rattletoads claim

From `rattle/docs/THREAT_MODEL.md`: the AnTT kernel, elaborator and cache; the Rattle front end
(source to MIR, with known miscompilations); the MIR semantics and program logic definitions; the
standard library's contracts; the x86 and Linux model, which is tested and not proved against real
systems; the build driver, Bazel and the bootstrapped `rattle` executable, which no theorem covers.
A verified program may still abort from stack or heap exhaustion.

To these Rattletoads adds its own: the specification in `spec/` (which is what "correct" means and
must be reviewed by a person), and everything in `host/`.

## Open items

- [ ] Bootstrap the compiler. Not yet run. The development container used so far has 4 cores and
      16 GiB of memory, half of upstream's stated memory requirement, so it may not be able to.
- [ ] Reproduce an upstream verification (`bazel run //tests/programs/cat`).
- [ ] Build `//phase0` and record the checker's output under `results/`.
- [ ] Measure how proof time grows with the size of a dispatch function.
