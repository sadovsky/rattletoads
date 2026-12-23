<p align="center"><img src="assets/banner.png" alt="Rattletoads: the formally verified NES emulator" width="720"></p>

# Rattletoads

**A formally verified NES emulator written in [Rattle](https://github.com/anthropics/rattle).**

*The emulator is proven. The Turbo Tunnel is still your problem. (Eventually.)*

> [!IMPORTANT]
> **Status: Phases 1-5 done; Phase 6 milestones under way (2026-12-20).** The CPU (151 documented and
> 85 stable unofficial opcodes), the NROM and CNROM bus (with CHR RAM), the PPU registers and memory,
> CPU/PPU timing (dots, vblank, NMI, OAM DMA, the system step), the APU frame-counter IRQ and
> rendering (background, sprites, sprite 0 hit, overflow) are proved against the spec in `spec/`,
> which still **awaits human review**. Independent checks: the whole nestest log (8,991 states) and
> Klaus Dormann's functional test agree; blargg's ROMs pass where the modelled hardware suffices (38
> reporting at $6000, including apu_test's frame-IRQ and DMC tests, 26 more on screen, and 2 of the 5
> DMC DMA screen tests), and the final screens
> match Mesen and Nestopia pixel for pixel. The APU's DMC channel (sample playback, its DMA cycle stealing and IRQ) is proved too (DM1-DM7). Not modeled: the APU's other channels and length counters;
> mappers other than NROM, CNROM, UxROM, AxROM, Color Dreams, NINA-03/06, Camerica, MMC1 and MMC3; PAL; the 20 unstable unofficial opcodes; dummy bus cycles other than
> those of indexed accesses and read-modify-writes; timing within a CPU cycle (TG1, DG1). Since RP8
> and TG2b (user decisions) the power-on state, palette included, matches Mesen's. A replay verifier,
> proved to accept only certificates that the spec's `valid` holds for, and itself rechecked with
> AnTT alone, checks a homebrew maze win (1,216 frames), level 1 of pinobatch's GPL game Thwaite
> (3,428 frames) and the user's Dash Galaxy TAS to the end of the game (23,608 frames, retimed by 3
> inserted frames, `docs/dash-galaxy.md`). A sync survey of the user's 27 movies on these mappers
> (`docs/tas-survey.md`) found 11 that reach the recording emulator's ending on the model; four of
> them now have certificates: Shockwave (unmodified movie), Dudes With Attitude, Fun House (67,333
> frames) and Commando (both controllers). A fifth, Hollywood Squares, is certified from two stated
> power-on conditions: a RAM image (RP10) and the APU clock phase (`apu_phase 1`, AP1, which replaced
> RP11's emulator-named DMA line). One phase bit drives both the OAM DMA alignment and the $4017
> parity, as on hardware (NESdev "DMA"). The certificate claims the win only from that RAM and that
> phase. MMC1 and MMC3 (with its scanline IRQ) followed:
> six more certificates, for Predator, Palamedes, Barbie, Rocky and Bullwinkle, Wacky Races and The
> Last Ninja. The console Reset button can now appear in a certificate (RS1-RS5, proved): the user's
> Jungle Book debug-code run, which presses Reset once, is certified to its Final Screen. MMC3's
> counter is now also clocked from $2006/$2007 (MM2), and blargg's MMC3 tests 1-5 pass. The user's
> Flintstones 2 debug run (both controllers) is certified to its ending. A goal check over the survey
> (2026-12-21, `docs/tas-survey.md`) then certified ten more, from King Neptune's Adventure (17 frames)
> to Championship Pool (17,327); Raid 2020 is on retimed inputs, 4 inserted frames, cause unexplained.
> A retimed certificate verifies the retimed inputs, not the original movie. Two were
> retired on 2026-12-21, Championship Pool and Palamedes: with DMA modelled cycle by cycle, a sample
> fetch lands on a controller read and a button is lost, as on hardware. In all: **25 certificates
> verify** (Hollywood Squares from its stated RAM and APU phase). Glitch
> detection has its first certificate: a planted out-of-range room index in an MIT homebrew,
> `homebrew/warp/`. Proof of glitch absence for its fixed build is still open. So the tagline is still
> the goal, not the current state.
> Measured results against "Measuring Success", with negative results and open items:
> [docs/RESULTS.md](docs/RESULTS.md). See [the verification matrix](docs/verification-matrix.md).

Rattletoads asks whether an AI coding agent can implement, verify and optimize an emulator against an
independently written model of the hardware, and what the proofs cost relative to ordinary
implementation and testing. The full plan is in [docs/PROPOSAL.md](docs/PROPOSAL.md).

## Why?

The world does not need another NES emulator. It might, however, need a better understanding of the economics of software correctness in the age of AI.

Rattletoads is an experiment in AI-assisted formal verification using [Rattle](https://github.com/anthropics/rattle), Anthropic's experimental programming language and verification toolchain.

> Can AI coding agents build a nontrivial, real-time software system and produce machine-checkable evidence of its correctness at a fraction of the historical cost of formal verification?

The emulator is the artifact. **The economics of correctness are the experiment.**

## Why the NES?

The Nintendo Entertainment System occupies an interesting point in the complexity spectrum. It is substantially more complicated than the algorithms typically used to demonstrate formal verification, yet sufficiently constrained to make verification tractable.

- Well-documented hardware semantics.
- A finite, deterministic digital machine model under specified inputs.
- Decades of independent reference implementations.
- Extensive hardware validation ROMs.
- Interacting CPU, PPU, APU, interrupt and memory-mapping subsystems.
- Precise timing requirements.
- Meaningful real-time performance constraints.

An NES emulator is small enough to reason about, but complicated enough that correctness is not trivial. It also has the advantage of being considerably more entertaining than a verified sorting algorithm.

## The Economics of Correctness

AI is rapidly reducing the cost of discovering unintended software behavior. Automated vulnerability discovery, reverse engineering and exploit research are becoming increasingly accessible.

Can the same technology reduce the cost of establishing software correctness?

| Breaking software | Proving software |
|---|---|
| Vulnerability discovery | Formal verification |
| Finding counterexamples | Establishing invariants |
| Exploiting unintended behavior | Establishing intended behavior |
| Automated reverse engineering | Automated proof construction |
| Reducing the cost of attack | Reducing the cost of assurance |

These are complementary applications of AI to software engineering.

Historically, formal verification has been reserved primarily for systems where the consequences of failure justify the substantial investment in specialized expertise, engineering time and mathematical reasoning.

If AI meaningfully changes that cost structure, formal verification could become practical for a much broader class of software. Rattletoads is an attempt to investigate that possibility.

## Research Objectives

Rattletoads aims to explore the use of formally verified emulation as a foundation for reasoning about executable software behavior. The first four objectives are kinds of proof; the last three are about the method and its limits.

### 1. Proof of Correctness

Establish that the emulator faithfully implements an independently defined formal specification of NES hardware.

This includes processor instruction semantics, memory operations, interrupts, timing, and interactions between hardware subsystems. Initial verification targets include:

- Ricoh 2A03 CPU instruction semantics.
- Register, flag and stack behavior.
- Addressing modes and memory operations.
- Interrupt handling.
- Cycle accounting.
- Deterministic execution.

Subsequent work may extend verification to graphics, audio, cartridge mappers and complete system execution.

The objective is to establish machine-checkable guarantees that the emulator behaves as specified, rather than relying exclusively on empirical testing.

### 2. Proof of Completion

Establish that a particular sequence of controller inputs satisfies a formally defined game completion condition.

Given a ROM, initial machine state and controller input sequence, a verifier could establish that execution produces a claimed final state under the specified hardware semantics. This provides a foundation for verified tool-assisted speedruns (TAS), where recorded runs can be accompanied by independently checkable evidence of their validity.

Potential applications include deterministic replay, verification of completion times, and validation against formally specified speedrunning category rules.

Proof of completion establishes validity, not optimality. See [Verified TAS Replay](#verified-tas-replay) below.

### 3. Proof of Glitch Reachability (intentional video game glitch detection)

Establish that a specified glitch, an unintended game state, is reachable by controller input under defined initial conditions and permitted inputs.

This includes reasoning about the kinds of game glitches TAS runs use: wall clips, out-of-range level or table indices, memory corruption, unintended control flow, and arbitrary code execution (ACE).

Rather than relying solely on empirical demonstrations, Rattletoads could provide a foundation for **proof-carrying glitches**: demonstrations of an unintended game state accompanied by machine-checkable evidence.

A formally verified emulator should faithfully reproduce a glitch when that glitch follows from the underlying hardware semantics.

### 4. Proof of Glitch Absence

Establish that a specified class of unintended game states is not reachable by controller input under explicitly defined constraints: the game is glitch-free for that property.

Unlike verifying an existing execution trace, proving glitch absence requires reasoning over a space of possible executions. This may involve invariant construction, symbolic execution, model checking, or other formal verification techniques.

Such proofs must be scoped to specific properties, initial conditions, and admissible inputs. Failure to find a glitch does not constitute proof of glitch absence.

### 5. Evaluate AI-assisted proof construction

Investigate how effectively AI coding agents can:

- Translate hardware documentation into formal specifications.
- Implement software against those specifications.
- Construct machine-checkable proofs.
- Diagnose failed proof obligations.
- Identify specification defects.
- Optimize implementations while preserving correctness guarantees.

A successful proof must be accepted by the verification toolchain, not merely described convincingly by an AI agent.

### 6. Stress-test Rattle

An emulator provides a demanding workload for an experimental verified programming language. It exercises bit-level arithmetic, mutable state, memory-mapped I/O, compositional reasoning, timing-sensitive behavior and performance-critical execution loops.

The limitations encountered during development are themselves valuable research outcomes.

### 7. Investigate the boundaries of formal verification

A perfectly verified NES emulator could faithfully reproduce every bug in Super Mario Bros.

This is not a contradiction. It is precisely what a correct emulator should do.

Formal verification establishes conformance to a specification. It does not establish that the specification itself is correct, complete, secure or desirable.

Running known game glitches inside a verified emulator offers a particularly tangible demonstration of this distinction.

### A unified framework for the four proofs

| Research objective | Central question |
|---|---|
| Proof of correctness | Does the emulator behave as specified? |
| Proof of completion | Can a desired execution outcome be demonstrated? |
| Proof of glitch reachability | Can an unintended game state be reached by controller input? |
| Proof of glitch absence | Can an unintended game state be ruled out? |

The four proof objectives connect formal verification, automated glitch finding, tool-assisted speedrunning, and game reverse engineering through a common foundation: formally specified machine semantics.

They also illustrate an important distinction between verifying an execution environment and verifying the software running within it.

A correct emulator can faithfully execute incorrect software. Indeed, its correctness may be essential to establishing the existence of that incorrect behavior.

### Research scope

Most of these capabilities are research objectives rather than established features of Rattletoads. Where each stands:

- **Correctness:** the CPU, bus, PPU and timing code is proved against the project's specification. No person has reviewed that specification yet; see [the review queue](docs/review-queue.md).
- **Completion:** a first certificate exists. A proved verifier accepts a 1,216-frame winning run of a small homebrew maze game written for this project ([results](results/phase4/replay.md)). A second certificate covers third-party code: pinobatch's GPL game Thwaite, built from source, surviving level 1 after 3,428 frames ([results](results/phase4/thwaite.md)); that run differs from the reference emulators in three logged ways. A third covers a real commercial-game TAS by the project's owner: Dash Galaxy in the Alien Asylum (CNROM), completed after 23,608 frames, for a trace retimed by 3 inserted frames ([details](docs/dash-galaxy.md)). Four more come from a sync survey of the user's movies on the discrete mappers ([survey](docs/tas-survey.md)): Shockwave, Dudes With Attitude, Fun House and Commando reach their endings, three of them after the one-frame boot shift that QuickNES alone takes.
- **Glitch reachability and glitch absence:** not started.

Verified emulation provides a foundation for these investigations, but does not automatically solve reachability, optimality, or glitch absence. Additional proof infrastructure, formal specifications, and verification techniques will be required.

All guarantees remain conditional on the accuracy of the hardware specification, the trusted computing base, and the assumptions of each proof.

**The ultimate objective is not simply to execute software, but to establish what can, must, and cannot happen when it executes.**

## Verified TAS Replay

One potential practical application of Rattletoads is the formal verification of tool-assisted speedruns (TAS).

Traditional TAS validation relies on replaying a recorded sequence of controller inputs through an emulator and observing the resulting behavior. This implicitly places trust in the emulator's implementation, timing accuracy, and handling of hardware-specific behavior.

Rattletoads aims to provide a stronger foundation for TAS validation by formally establishing that emulated execution conforms to an independently defined specification of NES hardware.

Given a ROM, an initial machine state, a sequence of controller inputs, and a formally defined completion condition, a verified execution engine could establish that a particular run produces the claimed result under the specified hardware semantics.

### Proof-Carrying Speedruns

A longer-term research objective is the development of **proof-carrying speedruns**: TAS recordings accompanied by machine-checkable evidence of their execution and validity.

Such evidence could establish:

- The identity of the ROM and its initial execution state.
- Deterministic reproduction of the recorded input sequence.
- The resulting machine state and execution duration.
- Satisfaction of formally defined completion conditions.
- The absence of external state manipulation within the execution model.
- Compliance with explicitly specified speedrunning category rules.

There are two distinct levels of assurance:

1. **Verified replay:** A formally verified emulator independently reproduces a recorded run.
2. **Proof-carrying replay:** A run is accompanied by an independently checkable proof or execution certificate establishing specific properties of that run.

The second requires additional proof infrastructure beyond verification of the emulator itself.

### Correctness Is Not Optimality

Verifying a speedrun does not establish that it is the fastest possible run. Optimality requires a separate proof over the space of admissible input sequences.

Similarly, formal verification does not establish that a hardware specification perfectly captures physical hardware behavior, or that a particular speedrunning category has been correctly formalized.

All verification guarantees remain conditional on the underlying specification, trusted computing base, and execution assumptions.

### Glitches Are Not Verification Failures

A formally verified emulator should faithfully reproduce unintended behavior in the software it executes, including game glitches, memory corruption, and arbitrary code execution.

The objective is not to prevent glitches in games. It is to establish that the emulator correctly reproduces the hardware behavior that makes those glitches possible.

This creates an interesting intersection between automated glitch finding, formal verification, and retro computing: AI can discover unintended behavior in software while simultaneously helping establish the correctness of the environment in which that behavior occurs.

**The game can be broken. The emulator must be correct.**

### Project Scope

Verified TAS replay is a longer-term architectural objective of Rattletoads. Achieving meaningful guarantees requires verification of all execution-relevant subsystems, including CPU semantics, PPU timing, interrupts, cartridge mappers, and controller polling.

A verified CPU core is an important first step, but it is not sufficient to establish full-system TAS correctness.

Ultimately, Rattletoads aims to explore whether speedruns can become more than reproducible recordings: computational artifacts accompanied by formal evidence of their validity.

## But can Rattletoads play Battletoads?

**Short answer: it runs the game (title, intro, the Professor's briefing and level 1), and its picture
matches Mesen's on 2,999 of 3,000 attract-mode frames. No full playthrough has been verified yet.**

*Measured 2026-12-21 on main at 422b02b; the next commit with a core change, d0badb6 (stage 5.6), touches only the MMC3, which Battletoads does not use.*

![Battletoads on Rattletoads: title, briefing, level 1, drawn by the proved core](assets/battletoads-rattletoads.png)

**What was run.** Battletoads (U), sha256 `677330f45a1249d24d003792a4674c93f836be57fd18b57125306efe82f3cda8`,
mapper 7 (AxROM). The ROM is not in this repository and never will be; the harness reads a copy kept
outside it.

**How far it gets today.**

- With no input (attract mode), our picture equals the Mesen libretro core's on 2,999 of 3,000 frames,
  starting from the same power-on RAM (the one differing frame is the very first, by 27 pixels).
- Pressing Start, it goes through the title, the intro, the Professor's briefing, the ship and into level 1
  (Ragnarok's Canyon).

**The one place we and Mesen part.** Battletoads stirs its random number generator in an idle loop until the
vblank NMI arrives. At frame 773 the NMI arrives during a taken branch (`BPL` at $8740). Mesen2 2.1.1 takes the
NMI right after the branch; ours runs one more instruction first, because NESdev's "CPU interrupts" page
says interrupts are "not [polled] before the third CPU cycle on a taken branch", and blargg's
cpu_interrupts_v2 notes "the same occurs for NMI". From there the two emulators stir the generator a
different number of times, so later random choices (which line the Professor says, for example) differ.
This is a documented difference in Mesen2, not a gap in our core.

**What is not shown yet.** No full playthrough has been verified on our core. We tried the two published
TASVideos movies made on Battletoads (U):

- 3124M (FCEUX 2.2.3, warpless, one player) does not stay in step on our core or on Mesen.
- 4267M (BizHawk 2.4.2 NesHawk, warpless, two players) plays through to the last level on BizHawk 2.4.2
  itself, but not on ours, with the same power-on RAM as BizHawk (we checked BizHawk's source for it). The
  first difference is at frame 155: an instruction starts on dot 2 of the vblank line, and NesHawk enters
  the NMI one instruction later than ours. Mesen2 2.1.1 does what ours does in that situation. Our two
  approximations of NesHawk's timing did not reproduce its run, so the full set of differences between
  NesHawk and our model is not known. NesHawk, Mesen2 and our core all pass blargg's vblank/NMI and
  interrupt test ROMs, which do not decide this case, so it is unsettled rather than a fault in any of
  them.

**Playing it yourself.** `harness/play` is a small front end: it runs the proved core's `frame` once per
frame and hands each picture to a viewer window (`tools/play.py`, using pygame). It is unproved I/O glue and
no check uses it. It has no sound, and you need your own ROM. On Linux, or on Windows under WSL with WSLg:

```
pip install --user pygame
bazel build //harness/play:nes_play
python3 tools/play.py path/to/game.nes
```

Keys: arrows for the D-pad, X for A, Z for B, Enter for Start, Right Shift or Tab for Select, R for the
console's Reset, P to pause, Esc to quit (`--scale N` sets the window size). Opposite directions cannot be
held together, as on a real pad. It paces itself to the NES's 60.0988 frames a second and never skips frames
to catch up, so its speed depends on the machine's load: on this shared machine it ran Battletoads at 42 to
60 frames a second, so slightly slow at times. A scripted run of 2,800 frames through the viewer gave a
last picture identical, pixel for pixel, to the replay harness's.

## How does it compare with other emulators?

The same test ROMs were run on Rattletoads and seven other emulator cores (NesHawk on 15 ROMs only), headless
and with default settings, on 2026-12-22 with Rattletoads at main b955e8f. The results hold for these versions and
default settings only.

A failure means the core differs from the hardware behaviour that test checks. It does not mean games run badly on
it, and several of these cores choose speed over this. For Rattletoads the proofs show that the code meets our spec;
these ROMs are the evidence that the spec matches the hardware, so our failures here are gaps in the spec.

**AccuracyCoin** (147 scored tests of CPU, DMA, APU and PPU behaviour, written for an RP2A03G/RP2C02G console):

| Emulator | Tests passed |
|---|---|
| Nestopia 2.0.0 (libretro) | 147 |
| jsnes 3.1.0 | 135 |
| Mesen2 2.1.1 | 128 |
| **Rattletoads, first run (baseline)** | **114** (8 skipped) |
| Rattletoads now | 123, one of them not counted as fixed (see below) |
| Mesen 0.9.9 (libretro) | 109 |
| QuickNES (libretro) | 85 |
| FCEUmm (libretro) | 84 |

**A note on fairness.** Rattletoads was developed against the blargg ROMs below, so its score on them is not independent
evidence. AccuracyCoin was first run after that work, so its 114 baseline is the fairer figure. Later scores come from
work aimed at AccuracyCoin and are always shown beside it. Of the 9 tests gained since then, 8 are newly defined
unstable opcodes; the ninth passes only through a change in DMC alignment and is still counted as an open gap.

**blargg and other test ROMs, by rule:**

| Rule | ROMs | Rattletoads | Mesen2 2.1.1 | Mesen 0.9.9 (libretro) | Nestopia 2.0.0 | FCEUmm | QuickNES | jsnes 3.1.0 | NesHawk (BizHawk 2.4.2) |
|---|---|---|---|---|---|---|---|---|---|
| Official instructions | 15 | pass (15) | pass (15) | pass (15) | pass (15) | pass (15) | pass (15) | pass (15) | not run |
| Unofficial instructions, unstable ones included | 4 | pass (4) | pass (4) | pass (4) | pass (4) | 1 of 4 | pass (4) | pass (4) | not run |
| Page-crossing wrap | 2 | pass (2) | pass (2) | pass (2) | pass (2) | pass (2) | pass (2) | pass (2) | not run |
| Instruction and branch timing | 5 | pass (5) | pass (5) | pass (5) | pass (5) | pass (5) | pass (5) | pass (5) | not run |
| Dummy reads | 2 | pass (2) | pass (2) | pass (2) | pass (2) | 0 of 1, 1 not read | pass (2) | pass (2) | not run |
| Dummy writes | 2 | pass (2) | pass (2) | pass (2) | pass (2) | 1 of 2 | 1 of 2 | 1 of 2 | not run |
| Code in I/O space, open bus | 2 | pass (2) | pass (2) | pass (2) | pass (2) | 1 of 2 | 0 of 2 | pass (2) | not run |
| Interrupt timing (NMI, IRQ, BRK, DMA) | 5 | pass (5) | pass (5) | pass (5) | pass (5) | 1 of 5 | 1 of 5 | pass (5) | pass (5) |
| CPU state at power-on and Reset | 2 | pass (2) | pass (2) | pass (2) | pass (2) | 1 of 2 | 1 of 2 | not run | not run |
| Vblank flag and NMI timing | 17 | pass (17) | pass (17) | pass (17) | pass (17) | 1 of 17 | 13 of 17 | pass (17) | 10 of 10, 7 not run |
| Sprite 0 hit | 11 | pass (11) | pass (11) | pass (11) | pass (11) | 9 of 11 | pass (11) | pass (11) | not run |
| Sprite overflow (with its hardware bug) | 5 | pass (5) | pass (5) | pass (5) | pass (5) | 3 of 5 | pass (5) | 2 of 5 | not run |
| APU frame counter and length counters | 17 | pass (17) | pass (17) | pass (17) | pass (17) | 7 of 17 | 3 of 6, 11 not read | 14 of 17 | not run |
| APU after Reset | 6 | pass (6) | pass (6) | pass (6) | pass (6) | 4 of 6 | 3 of 6 | not run | not run |
| DMC channel | 2 | pass (2) | pass (2) | pass (2) | pass (2) | pass (2) | pass (2) | pass (2) | not run |
| OAM and DMC DMA | 6 | pass (6) | pass (6) | pass (6) | pass (6) | 2 of 6 | 2 of 6 | pass (6) | not run |
| Two $2007 reads on adjacent cycles | 1 | 0 of 1 | pass (1) | pass (1) | pass (1) | 0 of 1 | 0 of 1 | 0 of 1 | not run |
| MMC3 IRQ counter (rev B) | 10 | pass (10) | pass (10) | pass (10) | pass (10) | 0 of 10 | 8 of 10 | 0 of 10 | not run |
| Other chips: MMC3 rev A, MMC6 (not held against anyone) | 2 | 0 of 2 | 0 of 2 | 0 of 2 | pass (2) | 0 of 2 | 0 of 2 | 0 of 2 | not run |
| **All rows above but the last** | 114 | 113 of 114 | pass (114) | pass (114) | pass (114) | 55 of 113, 1 not read | 78 of 103, 11 not read | 88 of 106, 8 not run | 15 of 15, 99 not run |

Full table with how each verdict was read and the source of each rule: [docs/emulator-disagreements.md](docs/emulator-disagreements.md).

## Measuring Success

The project will evaluate more than whether games successfully execute.

| Metric | Research question |
|---|---|
| Proof coverage | How much specified behavior has been formally verified? |
| Agent execution time | How much automated effort is required? |
| Inference cost | What is the computational cost of producing correctness guarantees? |
| Human intervention | Where does automated reasoning require human expertise? |
| Specification defects | How frequently are failures attributable to the specification rather than the implementation? |
| Performance | Can verified code satisfy real-time emulation requirements? |
| Proof maintenance | How expensive is it to preserve correctness as the implementation evolves? |
| Trusted computing base | What assumptions remain outside the verified system? |

Where practical, results will be compared against conventional implementation and testing approaches.

Negative results, failed proofs and limitations will be documented alongside successful verification.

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
    P0["Phase 0<br/>Toolchain<br/><b>done</b>"] --> P1["Phase 1<br/>Verified 2A03 CPU<br/><b>done</b>"]
    P1 --> P2["Phase 2<br/>Headless NES, NROM<br/><b>done</b> (bus trace deferred)"]
    P2 --> P3["Phase 3<br/>PPU and timing<br/><b>at exit</b>"]
    P3 --> P4["Phase 4<br/>Proof of Speedrun<br/><b>first certificate</b>"]
    P4 --> P5["Phase 5<br/>Optimization<br/><b>2 steps, 3.5×</b>"]
```

| Phase | State |
|---|---|
| 0. Toolchain feasibility | **Done** (all six boxes). Compiler bootstrapped (4 h 43 min, largest process 7.3 GiB, on 16 shared cores). Probe crate **proved** by `bazel build //phase0`; broken variants are refused. Upstream's `cat` rechecked with AnTT alone. Our replay verifier as a program (`harness/check`) rechecked with AnTT alone too (2026-12-19, 9 min, 3.5 GB; `tools/recheck-check.sh`). Not done: rechecking the compiler itself (needs 33 GB, this machine has 23 GiB), and the bootstrap script's resume path (never exercised). |
| 1. Verified 2A03 CPU | All 151 documented opcodes, with decode and step: **proved** (a few short handwritten proofs for bit tricks), 81 mutants refused (all rerun on the final code), run-time tests pass. Differential checks: nestest.log, all 5,004 states agree; Dormann functional test, all binary tests pass (decimal tests do not apply). Unofficial opcodes: the 85 stable ones were added later (Phase 6 list, 2026-12-19): proved, the whole nestest log (8,991 states) agrees, blargg instr_test 02/04/05/06/08/09 and cpu_dummy_writes pass; the 20 unstable or jamming ones stay undefined (queue U1-U9). 68 min wall clock, 62 handwritten proof lines. NMI, IRQ and reset entries proved too. Spec awaiting human review. |
| 2. Headless NES, NROM | iNES parsing with explicit rejection, the memory model change (flat or NES bus, read side effects by `touch`), the NROM bus with RAM mirroring and controllers, PPU/APU marked abstractions, PRG RAM at $6000, power-on and bounded `run`: **proved**, 30 new mutants refused (111 in all). nestest agrees on the NES bus (ROM via the proved parser); traces are reproducible. blargg's CPU test ROMs: 12 pass, and instr_test's official-opcode checks all pass; the rest need the PPU, APU, interrupts or other mappers (`results/phase2/blargg.md`). A full ordered bus-access trace is deferred to Phase 3's cycle-level bus. Costs per phase: `docs/phase-summary.md`. |
| 3. PPU and timing | PPU registers, VRAM/palette/OAM, CHR RAM; dots, vblank, NMI (edge and the 2-dot lag), odd-frame skip, OAM DMA, the system step `tick` (each instruction's data access on its cycle); rendering to a 256x240 frame buffer; the dummy reads of indexed accesses and the read-modify-write double write: **proved**, 201 mutants refused in all (rerun on the final code). blargg: 22 ROMs that report at $6000 pass (with instr_misc 03-dummy_reads), and 25 of 27 that report on screen (results read from the proved frames). Open: sprite_overflow 3 #12 and 4 #2 (unmodeled hardware search bug); ppu_vbl_nmi 10 (odd-frame skip) fixed later by OF1 (`results/phase6/oddframe/`). Two defects in my own spec found by these ROMs and fixed. Bus access log (BL1): every modelled data read and write, in order, with the PPU position, **proved** and exported by `nes_trace … log`. It is not a per-cycle 6502 trace: there are no opcode, operand or stack-pull fetches. Mesen's libretro core has no trace interface to compare with. Full mutant rerun with it: 217 of 217 refused. `results/phase3/`. |
| 4. Proof of Speedrun | `spec/specs/Replay.antt` says what a certificate means (`valid rom pads n address value`: the image parses, `boot` runs n frames of controller input on `tick`, a RAM byte holds a value; RP1-RP5 await review). `verify` (`core/src/replay.rt`) is **proved** sound against it: it accepts only when `valid` holds. 12 mutants refused. First certificate: `homebrew/maze/maze.cert`, a 1,216-frame win of Maze (MIT, written here, because no prebuilt permissive NROM game could be confirmed), VALID in 7.2 s. Damaged traces, the wrong value, a changed ROM and a short trace are all INVALID. Mesen and Nestopia reach the win on the same frame. The start state has zero RAM; since RP8 (user decision) the PPU starts at line 0, dot 28 and frames end at scanline 240, fitted so that RAM equals Mesen's frame by frame (`results/phase4/power-on-fit.md`); Maze's certificate holds unchanged. Second certificate: Thwaite (GPL-3.0, built from source with cc65 by `games/thwaite/build.sh`) survives level 1 after 3,428 frames; against Mesen with the same input, RAM outside the stack page agrees in 5,299 of 5,300 frames; three findings logged (TG1 NMI timing, a model limit; TG2 power-on palette; TG3 frame-cut granularity). `results/phase4/`. |
| 5. Optimization | Same spec, same contracts, proved after each step. Profiled by varying the workload: the CPU is negligible (about 8 ns an instruction). Per-pixel sprite scans and dot-by-dot PPU stepping take the time. Step 1: `o3 = True` builds, 1.7× faster, 0 proof lines. Step 2: each pixel's sprite scan starts at the line's first sprite in range. That took 2 induction lemmas, a `∀ x` invariant and about 30 proof lines, and gave a further 2×. The certificate replays in 1.97 s instead of 6.89 s (3.5×, about 10× NES speed). Frames, RAM and the 27 screen PNGs are byte-identical; proof checking still takes about 12.7 s; render mutants rerun (one equivalent mutant found and replaced). Step 3: the dot fast-forward jumps over PPU dots that only move the dot on. It needed no spec change, took 86 proof lines and gave about 15% more: the certificate replays in 1.70 s, with output byte-identical. Jumps are short while rendering, because v changes every 8 dots. `results/phase5/`. |
| 6. Later milestones (2026-12-19/20) | **Unofficial opcodes:** the 85 stable ones proved; the whole nestest log agrees (8,991 states); blargg $6000 passes 22 → 30; the 20 unstable or jamming ones stay undefined (U1-U9). **CNROM (mapper 3):** CHR bank select with AND bus conflicts, proved (R6); blargg's cpu_dummy_reads passes. **Power-on palette** = Mesen2's table (TG2b, user decision). **Recheck:** the replay verifier as a program (`harness/check`) rechecked with AnTT alone and rebuilt by the bootstrap backend (9 min, 3.5 GB), so the bootstrapped compiler drops out of the trusted base for its verdicts. **Certificate for the user's Dash Galaxy TAS** (CNROM, 23,608 frames, retimed by 3 inserted frames; finding DG1, the same sub-cycle limit as TG1): `docs/dash-galaxy.md`. **APU frame-counter IRQ** (AF1-AF5): proved; blargg apu_test 3/4/6 and cli_latency pass; certificates unchanged (`results/phase6/irq/`). **Discrete mappers** UxROM, AxROM, Color Dreams, NINA-03/06 and Camerica (R7) and **controller 2 in traces** (RP9): proved. **TAS sync survey** (27 movies; 11 sync; `docs/tas-survey.md`) and four new certificates (Shockwave, Dudes With Attitude, Fun House, Commando). Mutants: 324, all refused (`docs/RESULTS.md`). `results/phase6/`. |

## What is here

| Path | Contents | Checked by |
|---|---|---|
| `RATTLE_COMMIT` | The pinned upstream Rattle commit | — |
| `docs/toolchain.md` | Phase 0 findings: prerequisites, how proofs and builds work, trusted base, limits | Reading upstream's docs |
| `docs/release-1.0.md` | **Start here:** where work stands, what is next, and the 1.0 checklist | — |
| `docs/verification-matrix.md` | Per-subsystem status of spec, implementation, proof and tests | — |
| `docs/research-log.md` | Dated log of what was done and found | — |
| `spec/opcodes.csv` | The 151 documented 2A03 opcode encodings, with sizes and cycle counts | `tools/check_opcodes.py` (structural only) |
| `spec/specs/` | The independent CPU spec in AnTT (crate `hardware`): state, addressing modes, every documented instruction, decode and step | Type-checked by the build; **awaiting human review** (`docs/review-queue.md`) |
| `core/` | The CPU implementation (crate `nes`), whose contracts are the spec's steps | `bazel build //core:nes` (proved), `bazel test //core:nes_test`, `tools/mutants.sh core/mutants.txt` |
| `core/proofs/` | The handwritten proofs (bit tricks: ADC's overflow, BIT's masks, shift carries) | `bazel build //core:nes` |
| `harness/binary/` | Unproved I/O harness that runs a raw 64 KiB image (Dormann's functional test) on the proved `tick` | `tools/dormann.sh` (fixture not committed) |
| `harness/nes/` | Unproved trace exporter: an iNES ROM on the proved parser, `power_on` and `tick` over the NES bus | Run by hand; `results/phase2/trace-determinism.txt` |
| `harness/blargg/` | Unproved runner for test ROMs that report through $6000 (blargg's), on the proved parser, `power_on`, `run` and `reset` | `tools/blargg.sh` (fixtures not committed; sums in `tools/blargg.sha256`) |
| `harness/nestest/` | Unproved I/O harness that runs nestest.nes on the proved `tick` and prints a trace | `tools/nestest.sh` (compares with nestest.log; fixtures not committed) |
| `results/phase1/` | Failed attempts, cost per increment, mutant refusals, the nestest comparison | — |
| `results/phase2/` | Failed attempts, cost per increment, mutant refusals, nestest on the bus, trace determinism, blargg results | — |
| `docs/phase-summary.md` | Cost per phase: wall time, refused attempts, handwritten lines, mutants, tests | — |
| `docs/RESULTS.md` | The "Measuring Success" metrics answered with measured numbers; negative results and open items | — |
| `games/dash-galaxy/` | Certificate for the user's Dash Galaxy TAS (CNROM; ROM not committed, sha256-checked): the retimed trace, its edit map and the certificate; `docs/dash-galaxy.md` says what it establishes | `tools/verify-cert.sh games/dash-galaxy/dash-galaxy.cert` |
| `games/shockwave/`, `games/dudes-with-attitude/`, `games/fun-house/`, `games/commando/` | Certificates for four of the user's TAS movies from the survey (ROMs not committed, sha256-checked): the retimed traces, their edit maps and the certificates; `docs/tas-survey.md` | `tools/verify-cert.sh games/fun-house/fun-house.cert` |
| `games/thwaite/` | Build script (pinned cc65 and Thwaite sources; ROM not committed), input trace and certificate for a third-party game | `tools/verify-cert.sh games/thwaite/thwaite.cert` |
| `tools/gamecompare.py` | Unproved: frame-by-frame RAM and picture comparison of the proved replay with a libretro core, with input | `results/phase4/thwaite-compare.txt` |
| `phase0/` | Probe crate: 8-bit add with carry, and a mirrored RAM read | `bazel build //phase0` (proved), `tools/phase0-mutants.sh` |
| `harness/frames/` | Unproved dump of the proved frame buffer and RAM at each frame boundary (scanline 240, RP8); with a pads file it runs the proved `boot`/`frame` | `tools/refcompare.sh` (with the user's libretro cores, read-only) |
| `harness/replay/` | Unproved CLI around the proved replay verifier `verify` | `tools/verify-cert.sh CERT` |
| `harness/play/` | Unproved front end: the proved `frame` once per frame, pictures to the pygame viewer | `python3 tools/play.py ROM` (see "Playing it yourself") |
| `homebrew/maze/` | Maze, a tiny MIT NROM game written for Phase 4, its winning trace and certificate | `python3 homebrew/maze/build.py` rebuilds it; `tools/verify-cert.sh homebrew/maze/maze.cert` |
| `results/phase3/`, `results/phase4/`, `results/phase5/` | Attempts, costs, mutant refusals, blargg and reference-core comparisons, replay checks | — |
| `results/phase0/` | Logs of the bootstrap, the probe's build, the refused mutants and the recheck | — |
| `tools/` | Fetch, bootstrap and recheck scripts for the pinned Rattle, mutant checks, the decode generator and the opcode checker | — |

## Reproducing

You need x86-64 Linux with AVX2, rustup, gcc and Bazelisk installed as `bazel`. Upstream says that
bootstrapping the compiler takes four to six hours on 12 cores with 32 GiB of memory; here it took
4 h 43 min with at most 3 parallel jobs, and no process used more than 7.3 GiB.

```sh
tools/fetch-rattle.sh                               # clone the pinned Rattle to third_party/rattle
(cd third_party/rattle/antt && rustup target add x86_64-unknown-linux-musl)
JOBS=3 OMP_NUM_THREADS=4 tools/bootstrap-resumable.sh third_party/rattle  # build the compiler; rerun after a stop
bazel build //phase0                                # verify the probe crate
tools/phase0-mutants.sh                             # check that broken variants are refused
bazel build //core:nes && bazel test //core:nes_test  # prove and run the CPU so far
for f in core/mutants*.txt; do tools/mutants.sh "$f"; done  # broken variants must be refused
tools/nestest.sh                                    # nestest.nes vs nestest.log (downloads both, checks sha256)
tools/dormann.sh                                    # Klaus Dormann's functional test, binary part
tools/blargg.sh                                     # blargg's CPU test ROMs (downloads them, checks sha256)
bazel-bin/harness/nes/nes_trace ROM 1000            # trace an NROM image on the NES bus
tools/recheck-program.sh cat tests/programs/cat     # upstream's cat, rechecked with AnTT alone
python3 tools/check_opcodes.py && python3 tools/gen_decode.py --check  # need no Rattle
tools/blargg-screen.sh                              # blargg ROMs that report on screen (read from the proved frames)
CORES=DIR tools/refcompare.sh                       # compare with libretro cores (Mesen, Nestopia) in DIR
python3 homebrew/maze/build.py                      # rebuild Maze and its trace (needs only Python)
tools/verify-cert.sh homebrew/maze/maze.cert        # check the replay certificate with the proved verifier
tools/bench.sh; SUFFIX=_o3 tools/bench.sh           # Phase 5 benchmark (default and O3 builds)
```

## What This Project Is Not

Rattletoads is not intended to be the fastest, most compatible or most feature-complete NES emulator.

It is also not an assertion that formal verification eliminates all software vulnerabilities, that AI-generated specifications are inherently trustworthy, or that successful compilation constitutes proof of correctness.

Verification claims will be limited to explicitly established properties and their documented assumptions.

## Limits of the claim

Formal verification establishes properties relative to a specification, a proof system and trusted
assumptions. It does not establish fidelity to physical hardware, correctness of the specification,
security of host adapters or absence of toolchain defects. Rattle is an unaudited research preview
with [known holes](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md);
`docs/toolchain.md` lists what a Rattletoads proof would and would not trust.

No commercial ROMs are distributed here. Rattletoads is not affiliated with any game or its owners.

## The Bigger Picture

The interesting question is not whether AI can write an NES emulator. It can.

The interesting question is whether AI can write an NES emulator, prove that it behaves as specified, optimize it without invalidating those proofs, and do all of this at an economically meaningful cost.

If it can, the implications extend considerably beyond retro gaming.

**AI is making software cheaper to write and cheaper to break. Can it also make software cheaper to prove correct?**

That's what Rattletoads is here to find out.

## License

MIT. See [LICENSE](LICENSE). Rattle itself is Apache-2.0 and is not vendored.
