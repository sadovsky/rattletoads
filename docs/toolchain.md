# Toolchain notes (Phase 0)

Findings about upstream Rattle at the pinned commit. Claims from reading cite the upstream file they
come from (paths relative to the upstream repository). Claims from running the toolchain are under
"Measured" and point to `results/phase0/`.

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

## Measured (2026-12-19)

Host: x86-64 WSL2, 16 cores shared with other long jobs (load 2 to 6 during the runs), 23 GiB of
memory, AVX2. Bazelisk v1.25.0 installed as `~/.local/bin/bazel`, which fetched Bazel 9.3.1. Rust
`nightly-2026-08-15` with the musl target, from `third_party/rattle/antt/rust-toolchain.toml`.

- **The bootstrap fits in far less than 32 GiB.** `tools/bootstrap-resumable.sh` ran in one go, with
  `JOBS=3 OMP_NUM_THREADS=4 CARGO_BUILD_JOBS=4` to share the machine, in **4 h 43 min** of wall time
  (40,144 s user). Stages 4 and 5 were byte for byte equal. `build/rattle` has sha256
  `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0`. Largest resident set of any one process
  (`/usr/bin/time -v`): 7.3 GiB; lowest available memory on the machine, sampled every 30 s: 12.8 GiB;
  no swapping. `results/phase0/bootstrap.txt`, `bootstrap-memory.log`.
- Time by stage: 0 (Cargo builds AnTT) 21 min; 1 (AnTT runs the reference compiler: 509 syntax
  batches, a sequential naming pass over 76 crates of about 45 min, 2679 MIR batches, then code
  generation) 3 h 27 min; 2 (with a 14 min Cargo build of the image) 39 min; 3 9 min; 4 5 min; 5 3 min.
  Stage 1 used only 1 to 3 cores most of the time, so more jobs would shorten mostly the MIR step.
- Stage 1 reports 11 functions that it does not compile (float rounding, `mul_add`, `sqrt`,
  `to_u128` and two interpreter float functions). Upstream expects this note.
- `nproc` obeys `OMP_NUM_THREADS`, which is how stages 2 to 5 were limited. The image build runs Cargo
  under `env -i`, so it uses every core regardless.
- **Building crates.** `bazel build //phase0` from a clean output base checks the logic, the standard
  library and the probe in 302 s (70 actions) with `--jobs=4 --local_resources=cpu=4`. The compiler's
  theorem step passes `--threads 12` whatever Bazel is told. A rebuild after editing only the probe
  takes about 2 s.
- **Upstream example reproduced.** `echo hello | bazel run //tests/programs/cat` in the upstream
  folder verified and printed `hello` (327 s, `results/phase0/upstream-cat.log`).
- **Recheck with AnTT alone.** `tools/recheck-program.sh cat tests/programs/cat` (upstream's
  `recheck.sh` after building `cat`) rechecked the claim, the backend's proof and the MIR, then
  compiled `cat` with the bootstrap backend: "build/cat-rechecked meets claims/cat.antt", and it
  copies its input. 2 min 49 s, 12 jobs, largest process 3.7 GiB. Upstream's `caches.sh` stops
  under `set -e` when no `compiler/*logic` folder exists (only a program was built); the script here
  lists the caches itself. For a program rechecked this way the bootstrapped `rattle` is no longer
  trusted for its proofs or code, but the reference front end and AnTT still are.
- Disk: `third_party/rattle` sources 1.0 GB; `rattle/build` 7.4 GB (4.6 GB of it stage 1's work and
  AnTT cache, needed only to resume or rebuild); Bazel output base for this repository 7.0 GB, plus a
  2.5 GB shared repository cache. All on the Linux disk and outside git.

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

## Rechecked verifier (`harness/check`, 2026-12-19)

`nes_check` reads one input on stdin: frames (u32 LE), address (u16 LE), value (u8), trace length t
(u32 LE), then t trace bytes, then the iNES image. It exits 0 when the certificate is valid, 1 when it
is not, and 2 when the input is malformed. It is proved like the core, and its claim
(`harness/check/claim/nes_check.antt`, the same record as `proofs/Guarantee.antt` `its_claim`) says:

- **while running:** its only system calls are reads of stdin (`specs.Reading`);
- **at exit:** if the status is 0, then stdin was read to its end (the last call was a read that
  returned 0 bytes), and the bytes read satisfy `Replay.valid` (`specs.Accepted`): the image parses,
  and after `frames` frames of the trace from `boot`, RAM[address] = value;
- statuses 1 and 2 claim nothing (rejecting is always safe); it may panic (`may_panic = true`, the
  compiler's choice for `main`), and a panic is not exit 0.

`tools/pack-cert.py` packs a certificate into that input. `tools/recheck-check.sh` (after `bazel build`) runs upstream's `bootstrap/recheck/recheck.sh` with our
caches. AnTT alone rechecks the claim from source, the logic, the x86 model, the backend's proof and
the program's MIR; then the bootstrap backend compiles that MIR. Measured: 9 min 1 s wall, 941 s user
CPU, peak 3.5 GB, with `KERNEL` at its default (AnTT's own kernel only, not `both`). The rechecked
binary gives the same verdicts as the Bazel build on every test input, but about 17 times slower (its
backend does not optimise): Maze 104 s against 6 s, Thwaite 427 s against 22 s (`results/phase6/recheck-binary-tests.txt`).

**What this removes from the trusted base, for a verdict of `nes_check-rechecked`:** the bootstrapped
`rattle` executable, its front end, its code generator and the Bazel build. The proofs of the core
(`//core:nes`), the spec crate and the library crates come in as caches and are rechecked by AnTT.

**What stays trusted:** AnTT and `antt-core` (and the toolchain that built them); the logic's
definitions, the model of x86-64 and Linux, and the statement of the backend's theorem; the claim and
the specs it cites (our `spec/` and `harness/check/specs`, unreviewed); upstream's recheck scripts and
`assemble.sh`; and below them the OS and CPU (upstream `bootstrap/recheck/README.md`, "What is
trusted"). For a certificate file as well: `tools/verify-cert.sh`'s SHA-256 checks and its packing of
the input, which are outside the claim. Not done: `KERNEL=both` (it adds AnTT's proved kernel), and
running the recheck in a sandbox or a fresh checkout (upstream's advice against a hostile compiler).

## Test fixtures (downloaded, not committed)

`fixtures/` is gitignored. Downloads are untrusted data: the harness only reads the ROM's bytes, and
`tools/nestest.py` only parses the log (`python3 -I`).

| File | Source | sha256 |
|---|---|---|
| `fixtures/nestest/nestest.nes` | https://www.qmtpro.com/~nes/misc/nestest.nes (Kevin Horton's nestest) | `f67d55fd6b3cf0bad1cc85f1df0d739c65b53e79cecb7fea8f77ec0eadab0004` |
| `fixtures/nestest/nestest.log` | https://www.qmtpro.com/~nes/misc/nestest.log | `627c8e180b1a924dfa705c5dc6958fad7ab75a62de556173caf880ccc1337540` |
| `fixtures/nestest/nestest.txt` | https://www.qmtpro.com/~nes/misc/nestest.txt (the ROM's documentation) | `8291241ba9a0885b9a604a4685101a1473e22b3aa070bc828e3b8c342d7f71fb` |
| `fixtures/dormann/6502_functional_test.bin` | https://raw.githubusercontent.com/Klaus2m5/6502_65C02_functional_tests/master/bin_files/6502_functional_test.bin (Klaus Dormann, GPL-3.0; prebuilt with decimal tests enabled) | `fa12bfc761e6f9057e4cc01a665a7b800ff01ae91f598af1e39a1201d01953fd` |
| `fixtures/dormann/6502_functional_test.lst` | same repository, `bin_files/` (assembler listing, used to find $336D and the traps) | `a85bf71692a7087182f3a574830e74d420d166032f37d385e34940e7bb8d49e3` |
| `fixtures/dormann/6502_functional_test.a65`, `license.txt`, `readme.txt` | same repository, top level | `f2665bd0…1265`, `8ceb4b9e…b903`, `da962b0a…07c3` |
| `fixtures/blargg/…` (47 ROMs: instr_test-v5, instr_misc, instr_timing, cpu_interrupts_v2, cpu_exec_space, cpu_dummy_reads, cpu_dummy_writes, cpu_reset, branch_timing_tests, cpu_timing_test6, apu_test; plus apu_test/source 3-irq_flag.s, 4-jitter.s, 6-irq_flag_timing.s, read only) | https://github.com/christopherpow/nes-test-roms (mirror of blargg's test ROMs; no licence stated, used locally only) | `tools/blargg.sha256` |

The Dormann image was used as published. Reassembling it with `disable_decimal = 1` would need the
repository's as65 (a Windows executable); running a downloaded executable was avoided, and stopping
at the start of the decimal tests gives the same coverage.

Downloaded 2026-12-19. `tools/nestest.sh` fetches the first two if missing and checks the sums.

## Open items

- [x] Bootstrap the compiler (2026-12-19, 4 h 43 min, largest process 7.3 GiB).
- [x] Reproduce an upstream verification (`bazel run //tests/programs/cat`).
- [x] Build `//phase0` and record the checker's output under `results/phase0/`.
- [x] Recheck a program's proofs with AnTT alone (`bootstrap/recheck/README.md`): upstream's `cat`
      rechecked and rebuilt by the bootstrap backend, 2026-12-19 (`results/phase0/recheck-cat.txt`).
- [ ] Recheck the compiler itself (`verified`). Upstream gives 33 GB for the last step (41 GB with
      `KERNEL=both`), more than this machine's 23 GiB, so it was not attempted.
- [x] Recheck Rattletoads' own code (2026-12-19): the replay verifier as a program, `harness/check`
      (`nes_check`), with its claim in `harness/check/claim/`. `tools/recheck-check.sh` copies the
      claim into upstream's `claims/` and runs `recheck.sh` on our caches: "nes_check-rechecked meets
      claims/nes_check.antt", 9 min 1 s wall, 3.5 GB peak (`results/phase6/recheck-nes_check.txt`).
      See "Rechecked verifier" below.
- [ ] Measure how proof time grows with the size of a dispatch function.
