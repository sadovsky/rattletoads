# One step per CPU cycle: design (item 7)

Written 2026-12-21 for the lead's decision. Nothing here is on main. What was tried is a scratch prototype,
kept in `results/phase6/cycle-proto/`; the rest is a plan and says so.

## Summary

- Describe each instruction as a list of bus cycles, one line per row of the cycle tables in NESdev's
  `6502_cpu.txt`. Each cycle does one read or write, then runs the PPU 3 dots and the APU 1 cycle.
- Keep the point in the cycle where an access happens as it is now, so the timing the test ROMs pin stays put.
- Build the new instruction bodies beside the old ones, proved but unused, and switch `tick` in one commit.
  Every commit before the switch leaves the emulator's behaviour unchanged.
- Then, each as its own step: open bus, DMA by cycle, and rendering inside a line.
- Five decisions are needed; they are at the end.

## How the step works today

An instruction is one function from memory to memory. `tick` runs the console up to one access point (the start
of the instruction's last cycle), does everything there, then runs the rest. Hence:

- D-A: a dummy access and the real one, or the two writes of a read-modify-write, happen at the same moment.
- D-C and M1: the other dummy fetches do not exist, and fetches have no side effects.
- `base_cycles`, `cross_kinds`, `far_branch` and `access_cycles` exist only to find the access point. IP1 and IH1
  each needed special cases to split the time before it.

## The cycle

`Beat` is the console between two CPU cycles, plus the last interrupt poll. One cycle is:

1. Sample the IRQ line, if this cycle polls.
2. Do the access: a read (value, then side effect) or a write.
3. Run 3 dots and 1 APU cycle, and count the cycle.
4. Sample the NMI edge, if this cycle polls.

An access in cycle n therefore happens after 3(n-1) dots. That is where `tick` puts the data access of an
instruction of n cycles now, and where IP1 and T-A put the IRQ and NMI samples. The final cycle does not poll,
and a branch marks its own polled cycles (SC1), so polling is visible in each body instead of being computed.

LDA abs,X, as an example: read PC; read PC+1 (low); read PC+2 (high); if low + X carried, read the address less
$100; read the address, unpolled.

**Not chosen: a state machine with a micro-instruction counter in the CPU state.** It could stop inside an
instruction, but nothing we claim needs that (a console Reset lands on a frame boundary, RS1). It would add state
to every invariant and replace each instruction's single claim with one claim per phase.

### What happens to the current rules

| Rule | After the change |
|---|---|
| D-A, D-C, M1 | Gone: every fetch and dummy access is a bus event in its own cycle |
| D-B | Gone: operands are read in the cycle that fetches them |
| `access_cycles`, `cross_kinds`, `far_branch` | Gone. `base_cycles` stays as a check of the counted cycles against `opcodes.csv` |
| IP1 (IRQ sampled one cycle before the access) | Kept, as step 1 of the cycle |
| IH1 (hijack) | A BRK or IRQ entry picks its vector by the NMI state after its fourth cycle, inside the body |
| T-E, SC2, DM5 (DMA) | Unchanged at the switch; replaced in stage 4 |

## The existing instruction proofs

- **Kept:** arithmetic, logic, compare, shift and flag rules. They need to be restated on the operand's value
  instead of on (mode, CPU, memory), a refactor that changes no behaviour.
- **Replaced:** the per-opcode functions that combine an addressing mode with an operation. The nine CPU source
  files now hold about 260 functions. By mode and kind (read, write, read-modify-write, stack, branch, jump,
  implied, interrupt entry) I expect about 35 cycle bodies, with the operation passed in.
- **Turned into a cross-check:** on flat memory, dots and side effects do nothing, so the new body should equal the
  old `step` for each opcode. I plan to state and prove that before the switch. It ties the new bodies to specs
  that already have evidence from nestest and Dormann. **Not tried yet**; if it proves expensive I will report it.

## Items 3 and 4 on top

**Item 3, open bus and dummy fetches.** Dummy fetches come with the switch. Open bus is then one new `Bus` field,
the last byte on the CPU data bus, set by each cycle and returned where nothing drives the bus; $4016/$4017 return
its top three bits (NESdev "Open bus behavior"). $4015 needs its own reading of the page before the queue entry.
Targets: cpu_exec_space apu (#2) and ppuio (#5).

**Item 4, rendering inside a line.** This is PPU state and does not depend on how the CPU step is written: the PPU
already runs dot by dot. What it gains from the switch is that every register access lands on its own dot. New
state: the background fetch latches and shift registers, the coarse X and Y increments at their documented dots,
secondary OAM, and the eight sprite units (NESdev "PPU rendering", "PPU sprite evaluation"). `render_line` goes.
Two consequences:

- With real pattern fetch addresses, MMC3 can be clocked from A12 itself with its low-time filter. That may remove
  the test-pinned pre-render clock (MM1) and the missing filter (MM2).
- The fast-forward over quiet dots no longer covers visible lines, so replay will be slower. Not measured. If it is
  too slow, a proved whole-line shortcut for lines with no register access is the remedy.

## Cost

**Measured on the prototype** (four cycle primitives, and the bodies of LDA abs,X, ASL abs, JSR and the branch):

- All of it is proved. The primitives needed one unfolding line each; the four bodies needed no hand proof.
  LDA abs,X failed until its spec wrote the unfixed address the way `dummy_address` does.
- The two theorem checks of `//core:nes` (library and tests) took 20.0 s and 22.6 s with the prototype in. A build
  from a cold cache took about 5 minutes with other jobs running.
- Advancing every cycle separately cost no measurable time: 9.8 s against 10.4 s for The Rocketeer, 31.4 s against
  32.6 s for The Jungle Book. This was the present step with its advances split, not the new bodies.

**Known from before:** `nes_check` rechecked by AnTT alone takes 3 min 35 s and 3.3 GB (commit 94b0d6a).

**Expected, not measured:** stage 1 roughly doubles the instruction proofs until the switch removes the old ones. I
will recheck `nes_check` at the end of stages 2 and 5 and report if it passes 10 minutes or 8 GB. The largest risk
is stage 5: a pipeline that carries state from dot to dot is harder to prove than one function per line.

## Stages

Each commit builds fully proved. "Gate" is what must hold before the push.

| Stage | Change | Behaviour | Gate |
|---|---|---|---|
| 0 | Restate operations on values | None | Full build, nestest, Dormann, mutants of the moved rules |
| 1 | `Cycle.antt`, `cycle.rt`: primitives, then bodies one kind at a time, unused by `tick` | None | Full build, mutants for each kind, the flat-memory theorem |
| 2 | `tick` uses the new bodies; the old step goes | Dummy fetches; accesses spread over their cycles | First on an unproved scratch copy: all blargg ROMs and the 27 certificates, reported to you. Then the same on main |
| 3 | Open bus | Reads of undriven addresses | As stage 2 |
| 4 | DMA by cycle: halts only on read cycles, get and put cycles, repeated reads, DMC and OAM DMA overlapping | DMA lengths and side effects | As stage 2; NESdev "DMA" |
| 5 | Rendering inside a line, in steps: state and fetches, scroll increments, background pixels, sprites, then MMC3 from A12 | Mid-line effects | As stage 2, plus the ROMs that report on screen |

Every stage from 2 on gets its own queue entry first. If a certificate stops verifying, I stop and report before
reissuing it. A scratch run comes before each switch, so you see the effect before it reaches main.

## Risks

- **Certificates.** The 27 movies were made on emulators with their own timing. Stages 2, 4 and 5 can each move
  some of them, even when the change follows the hardware more closely.
- **Order inside a cycle.** NESdev does not say where in a CPU cycle, in dots, our access point falls; it is
  pinned by blargg's tests. The IRQ sample is placed before the access of its cycle. That matters only when that
  access itself changes the line, which cannot happen today because only the last access is modelled.
- **DMA rules now in force come from Mesen2 (SC2) or are simplified (DM5).** Stage 4 replaces them with NESdev's, and
  must say what becomes of `dma_alt`, which certificates can state.

## Decisions needed

1. The instruction as a list of cycles, rather than a state machine with a micro-instruction counter?
2. One switch commit (stage 2), rather than moving instructions one kind at a time inside `tick`? I recommend one:
   a mixed step would need both timing rules at once.
3. If stage 2 or later moves a certificate: is it retired, or reissued after your review of the cause?
4. Stage 4 changes DMA rules that certificates depend on. Go ahead under its own queue entry, or ask again then?
5. Stage order: 3 (open bus) before 5 (rendering) as listed, or rendering first?
