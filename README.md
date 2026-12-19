<p align="center"><img src="assets/banner.png" alt="Rattletoads: the formally verified NES emulator" width="720"></p>

# Rattletoads

**A formally verified NES emulator written in [Rattle](https://github.com/anthropics/rattle).**

*The emulator is proven. The Turbo Tunnel is still your problem.*

> [!IMPORTANT]
> **Status: Phase 0, toolchain feasibility. Nothing is proved yet.** The Rattle compiler has not been
> built for this repository, so no file here has been compiled or proof-checked. The tagline is the
> goal, not the current state. See [the verification matrix](docs/verification-matrix.md).

Rattletoads asks whether an AI coding agent can implement, verify and optimize an emulator against an
independently written model of the hardware, and what the proofs cost relative to ordinary
implementation and testing. The full plan is in [docs/PROPOSAL.md](docs/PROPOSAL.md).

## How it fits together

```mermaid
flowchart TD
    S["spec/ — independent hardware specification (AnTT)"] --> P[Machine-checked proofs]
    I["core/ — emulator implementation (Rattle)"] --> P
    P --> B[Native x86-64 Linux executable]
    R[ROM and controller trace] --> B
    B --> T[Execution trace and final state]
    T --> D[Differential test harness]
    E[Independent reference emulator] --> D
```

Proofs show that the implementation matches the specification. Tests against a reference emulator
and test ROMs look for mistakes in the specification itself. Neither replaces the other.

## Roadmap

```mermaid
flowchart LR
    P0["Phase 0<br/>Toolchain<br/><b>in progress</b>"] --> P1["Phase 1<br/>Verified 2A03 CPU"]
    P1 --> P2["Phase 2<br/>Headless NES, NROM"]
    P2 --> P3["Phase 3<br/>PPU and timing"]
    P3 --> P4["Phase 4<br/>Proof of Speedrun"]
    P4 --> P5["Phase 5<br/>Optimization"]
```

| Phase | State |
|---|---|
| 0. Toolchain feasibility | Upstream pinned and read. Compiler bootstrap **not yet run**. Probe crate written, **unchecked**. |
| 1–5 | Not started, apart from the table of documented opcodes in `spec/opcodes.csv`. |

## What is here

| Path | Contents | Checked by |
|---|---|---|
| `RATTLE_COMMIT` | The pinned upstream Rattle commit | — |
| `docs/toolchain.md` | Phase 0 findings: prerequisites, how proofs and builds work, trusted base, limits | Reading upstream's docs |
| `docs/verification-matrix.md` | Per-subsystem status of spec, implementation, proof and tests | — |
| `docs/research-log.md` | Dated log of what was done and found | — |
| `spec/opcodes.csv` | The 151 documented 2A03 opcode encodings, with sizes and cycle counts | `tools/check_opcodes.py` (structural only) |
| `phase0/` | Probe crate: 8-bit add with carry, and a mirrored RAM read | **Nothing yet** |
| `tools/` | Fetch and bootstrap scripts for the pinned Rattle, and the opcode checker | — |

## Reproducing

You need x86-64 Linux with AVX2, rustup, gcc and Bazelisk installed as `bazel`. Upstream says that
bootstrapping the compiler takes four to six hours on 12 cores with 32 GiB of memory.

```sh
tools/fetch-rattle.sh                               # clone the pinned Rattle to third_party/rattle
(cd third_party/rattle/antt && rustup target add x86_64-unknown-linux-musl)
tools/bootstrap-resumable.sh third_party/rattle     # build the compiler; can be rerun after a stop
bazel build //phase0                                # verify the probe crate (not yet known to pass)
python3 tools/check_opcodes.py                      # needs no Rattle
```

## Limits of the claim

Formal verification establishes properties relative to a specification, a proof system and trusted
assumptions. It does not establish fidelity to physical hardware, correctness of the specification,
security of host adapters or absence of toolchain defects. Rattle is an unaudited research preview
with [known holes](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md);
`docs/toolchain.md` lists what a Rattletoads proof would and would not trust.

No commercial ROMs are distributed here. Rattletoads is not affiliated with any game or its owners.

## License

MIT. See [LICENSE](LICENSE). Rattle itself is Apache-2.0 and is not vendored.
