# RattleNES

**A formally verified NES emulator, from 6502 semantics to native machine code.**

RattleNES is an experimental emulator built using [Anthropic Rattle](https://github.com/anthropics/rattle). Its goal is to demonstrate whether AI-assisted development can make machine-checked correctness practical for a nontrivial, historically well-understood hardware system.

## Research question

Can an AI coding agent implement, verify, and optimize an emulator while preserving an independently specified model of the original hardware? What is the cost of producing proofs relative to conventional implementation and testing?

## Scope

Start with the Ricoh 2A03 CPU used in the NTSC NES, not a generic decimal-capable 6502. Build a headless, deterministic core before attempting graphics, audio, or commercial game compatibility. The first release targets documented instructions and mapper 0 (NROM). Undocumented opcodes, PAL timing, additional mappers, and analog audio behavior are later milestones.

## Architecture

```mermaid
flowchart TD
    S[Independent hardware specification] --> P[Machine-checked proofs]
    I[Rattle emulator implementation] --> P
    P --> B[Native executable]
    R[ROM and controller trace] --> B
    B --> T[Execution trace and final state]
    T --> D[Differential test harness]
    E[Independent reference emulator] --> D
```

Keep the specification separate from the implementation. Use the actual specification and proof mechanisms supported by the pinned Rattle release; inspect its examples before choosing syntax or proof tactics. Do not assume arbitrary Rust code or external libraries are verifiable.

### Machine state

- CPU: A, X, Y, SP, PC, status flags, interrupt state and cycle counter.
- Bus: internal RAM, cartridge mapping, device registers and observable read/write events.
- PPU: registers, VRAM, OAM, scanline/dot counters and interrupt generation.
- APU: channel state, frame sequencer and interrupt state; initially abstracted.
- Input: controller latch, shift registers and deterministic input schedule.

Represent fixed-width arithmetic explicitly. Model device reads as state transitions, not pure memory lookups, because reads may have side effects.

## Proof obligations

Define an independent transition relation `SpecStep(s, input)` and implementation `ImplStep(s, input)`. For each supported instruction, prove that valid initial states yield equivalent architectural state and, where modeled, equivalent bus events and cycle counts.

| Property | Acceptance criterion |
|---|---|
| Instruction semantics | All 151 documented opcode encodings satisfy the independent specification |
| Arithmetic | Correct wrapping, carry, overflow, zero and negative flags; decimal adjustment disabled on 2A03 |
| Addressing | Correct zero-page wrapping, indexed page crossing and indirect JMP behavior |
| Stack and interrupts | Correct stack wrapping, status encoding, vectors and modeled interrupt sequencing |
| Memory safety | No out-of-bounds access for any accepted input within the verified core |
| Cartridge mapping | NROM-128 and NROM-256 address translation matches specification |
| Timing | Instruction cycle counts match the model, including conditional penalties |
| Determinism | Identical initial state and input schedule produce identical traces under the modeled environment |
| Optimization | Optimized transitions refine the same independent specification |

Instruction-level timing is not equivalent to cycle-accurate bus behavior. DMA, dummy accesses, interrupt sampling and PPU interactions require separate specifications and proofs.

## Implementation roadmap

### Phase 0 — Toolchain feasibility

- [x] Pin the upstream Rattle commit and document license and prerequisites. (`RATTLE_COMMIT`,
      `docs/toolchain.md`: Apache-2.0, prerequisites. Bazelisk's sha256 was recorded only, since its
      release publishes none.)
- [x] Build or bootstrap the toolchain in a supported environment. (4 h 43 min on WSL2, 23 GiB,
      stages 4 and 5 byte-identical; `results/phase0/`. The resume path of
      `tools/bootstrap-resumable.sh` was never exercised: nothing stopped the run.)
- [x] Run upstream examples and reproduce a successful verification. (`bazel run
      //tests/programs/cat`; `cat` also rechecked with AnTT alone and rebuilt by the bootstrap
      backend. Rechecking the compiler itself needs 33 GB, more than this machine's 23 GiB: not done.)
- [x] Verify a small fixed-width arithmetic function and a bounded memory operation. (`phase0/`:
      8-bit add with carry and a mirrored RAM read, proved with no handwritten proof; 4 broken
      variants refused, `results/phase0/mutant-*.log`.)
- [x] Establish how proof checking, executable generation and external interfaces work.
      (`docs/toolchain.md`, "How it works"; used since in the proved `//core:nes` library and the
      unproved `#[unconfined]` harness binaries that read ROMs and print traces.)
- [x] Record unsupported features and trusted components. (`docs/toolchain.md`, "Consequences" and
      "Trusted base". Our own crates cannot yet be rechecked with AnTT alone: that needs a binary with
      a claim; open item there.)

Exit criterion: reproducible compilation and proof checking of a small native executable. If the toolchain cannot support the intended state representation, document the limitation before expanding scope.

### Phase 1 — Verified CPU

- [x] Define independent CPU state and instruction semantics. (`spec/`; written by the same agent as
      the implementation, so its independence rests on the human review it still awaits.)
- [x] Implement fetch, decode, addressing modes and execution.
- [x] Begin with LDA, STA, ADC, SBC, branches and stack operations.
- [x] Expand to every documented opcode encoding. (151; undocumented opcodes are a later milestone.)
- [x] Prove instruction-level equivalence and modeled cycle accounting. (Per-instruction cycles.)
- [x] Add reset, NMI and IRQ behavior. (The entry sequences; when the CPU takes them is Phase 2–3.)
- [x] Run nestest and suitable 6502 functional tests, accounting for NES-specific differences.
      (nestest: all 5,004 states agree up to the first undocumented opcode. Klaus Dormann's
      functional test: every binary test passes; its decimal tests do not apply to the 2A03.)

Exit criterion: all documented encodings verified against the specification, with reference trace comparisons passing for supported behavior.

### Phase 2 — Headless NES

- [x] Parse iNES cartridge headers with explicit rejection of unsupported formats. (Proved; NROM only.)
- [x] Implement NROM mapping, RAM mirroring and controller registers. (Proved; no PRG RAM.)
- [x] Introduce explicit PPU/APU abstractions and mark their assumptions. (`spec/specs/Bus.antt`,
      review queue.)
- [x] Implement deterministic execution with bounded step counts. (`run`, proved.)
- [x] Export register, memory and bus traces for comparison. (`harness/nes` exports CPU state per
      instruction, PPU/APU register changes and RAM. Since Phase 3, with `log` it also exports the
      proved bus access log, BL1: every data read and every write in order, with its PPU position.
      Opcode, operand and stack-pull fetches are not bus events in the model, so they are absent;
      `results/phase3/buslog/buslog.md`.)

Exit criterion: execute a small redistributable NROM test ROM with reproducible state transitions. Do not claim full NES compatibility.

### Phase 3 — Video and system timing

- [x] Model PPU register side effects, VRAM mirroring and OAM. (Proved; `Ppu.antt`, `ppu.rt`; CHR RAM
      on NROM too.)
- [x] Implement background and sprite rendering. (Proved; `Render.antt`, `render.rt`; a line at a
      time, overflow without the hardware search bug.)
- [x] Model CPU/PPU synchronization, NMI timing and OAM DMA. (Proved; `Timing.antt`, `timing.rt`;
      each instruction's data access placed at its last base cycle.)
- [x] Add cycle-level bus traces and targeted timing tests. (Targeted timing tests: many blargg
      PPU/timing ROMs pass. Bus trace: the proved access log, BL1. Each modelled access is stamped with
      the PPU position at which `tick` places it. It is not a full per-cycle 6502 trace: there are no
      opcode, operand or pointer fetches, no OAM DMA reads and no CPU cycle field. Could not be
      compared with Mesen: its libretro core exposes no trace. `results/phase3/buslog/buslog.md`.)
- [x] Expose frame buffers through a minimal host interface. (Unproved glue: `blargg_run ROM LIMIT
      FRAME.ppm` writes the proved frame buffer; no window or input loop.)

Exit criterion: render a redistributable test ROM and pass selected PPU/timing tests. Report verified and unverified subsystems separately.

### Phase 4 — Proof of Speedrun

Create a deterministic replay verifier accepting a ROM hash, initial state, controller input trace, frame count and completion predicate. Verify that the supplied trace reaches the claimed state under the modeled hardware semantics. Use a simple homebrew game for the first demonstration.

A replay certificate establishes validity under the chosen model and predicate; it does not establish optimality, human authorship or compliance with every speedrunning category rule.

### Phase 5 — AI-assisted optimization

Ask coding agents to optimize dispatch, memory access and rendering while preserving the same specification. Benchmark baseline and optimized executables with identical workloads and report proof-checking time, runtime, memory use and proof failures.

## Proposed repository layout

```text
rattlenes/
  README.md
  AGENTS.md
  docs/           # hardware model, assumptions, research notes
  spec/           # independent formal specifications
  core/           # Rattle implementation
  proofs/         # proof artifacts where supported
  host/           # unverified I/O and presentation adapters
  tests/          # unit, differential and integration tests
  fixtures/       # redistributable ROMs and expected traces
  tools/          # bootstrap, trace comparison, benchmarks
  results/        # verification coverage and measurements
```

This layout is conceptual; adapt file extensions and build organization to upstream Rattle conventions.

## Testing and evidence

Use independent references, including [NESdev Wiki](https://www.nesdev.org/wiki/Nesdev_Wiki), documented processor behavior, nestest, and appropriately licensed hardware test ROMs. Compare against a pinned reference emulator such as Mesen 2. Tests complement proofs by detecting specification errors and modeling omissions; they do not replace proofs.

Maintain a verification matrix per subsystem: specification status, implementation status, proof status, assumptions, test coverage and known deviations. Archive toolchain commit, build commands, proof-checker output and benchmark configuration. Never count an admitted, skipped or assumed theorem as a completed proof.

## Agent development rules

1. Read the pinned Rattle documentation and examples before generating implementation code.
2. Work in small, independently checkable increments; begin with Phase 0.
3. Keep specifications independent of implementation details. Never weaken a specification merely to make a proof pass.
4. Do not invent language syntax, proof output, benchmark results or successful builds.
5. Preserve failing tests and proof counterexamples as regression artifacts.
6. Require explicit review of specification changes and new trusted assumptions.
7. Keep host I/O outside the verified core unless its behavior can be modeled and verified.
8. Do not distribute copyrighted commercial ROMs; use redistributable fixtures or locally supplied ROMs.
9. Update the verification matrix and research log after each milestone.

## Definition of done for v0.1

A reproducibly built native executable implements the documented 2A03 CPU instruction set, with machine-checked instruction-level correctness against an independent specification, passing differential tests for supported behavior. The repository includes proof evidence, explicit assumptions, known limitations and reproducible instructions. Graphics and audio are not required for v0.1.

## Research deliverables

- Public source repository and reproducible verification workflow.
- Proof coverage report and trusted computing base inventory.
- Comparative measurements of implementation, verification and optimization effort.
- A deterministic replay demonstration, followed by a graphical emulator if feasible.
- Technical article: **I Asked AI to Write an NES Emulator. Then I Made It Prove It Was Correct.**

## Limits of the claim

Formal verification establishes properties relative to a specification, proof system and trusted assumptions. It does not automatically establish fidelity to physical hardware, correctness of the specification, security of host adapters, or absence of toolchain defects. Rattle is experimental; validate its current capabilities and limitations directly against the pinned upstream repository before making claims about end-to-end machine-code guarantees.
