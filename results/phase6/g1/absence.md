# G1: proof of glitch absence for warp-fixed.nes, assessment (2026-12-20)

**Goal (queue G1).** `glitch_free warp-fixed.nes $0010 4`: for every controller trace and every
frame count n, the room index after n frames from `boot` is below 4. This is a statement over all
inputs, so a replay certificate can't express it.

**Status: not proved. It is out of reach with the current tools.** No claim of glitch absence is made.
The reachability half is done: `homebrew/warp/warp.cert` is VALID for the planted build, and the
fixed build refuses the same trace (`results/phase6/g1/`).

## Why it is out of reach now

A proof needs an inductive invariant I over the whole spec machine: I holds at `boot`, I is kept by
`frame p` for every pad value p, and I implies `level` < 4. For this game, I has to say all of these:

1. **Where the CPU can be.** The PC is at one of the program's instruction boundaries (133
   addresses).
2. **What the stack holds.** S has one of a few depths, and the bytes it holds are valid return
   addresses: from `jsr read_pad` and `jsr walk` in the main loop, and the PC and P pushed when an
   NMI interrupts any main-loop instruction.
3. **Which values can occur.** `level` < 4 and `won` ∈ {0, 1}. Through the clear loop and
   `vbl1`/`vbl2`, every RAM byte and register that the loop has set holds its value.
4. **What the NMI may do.** NMIs come at any instruction boundary; their timing depends on the PPU
   dot counter, which runs freely.

Each obligation "I(m) implies I(frame p m)" crosses up to about 30,000 CPU cycles of the spec's
interleaved CPU, PPU and APU stepping. Two things block it:

- **Proof by evaluation.** The spec's `frame` would have to be unfolded symbolically against a ROM
  given as a 24,592-element list. Our proofs so far are of Rust code against the spec (Rattle's
  automation). Nothing yet in `core/proofs/` reasons about the spec machine running a particular
  program, and AnTT has no reflection-style evaluator for that.
- **Step-level reasoning.** Proving the invariant one instruction step at a time (`tick`) instead of
  per frame avoids the 30,000-cycle unfolding. But it needs the invariant to also bound the PPU's
  position, so as to know when the NMI line rises. It also needs a lemma that the PPU and APU parts
  of the bus never write CPU RAM except through OAM DMA, which reads RAM and does not write it. Both
  are true by reading the spec, but neither is proved.

There is also no finite-state shortcut. `Bus.frame_count`, `Cpu.cycles` and the PPU's frame
counter grow without bound, so no two reachable machines are equal. Closing the reachable set
"up to the counters" would need a proved lemma that `frame` commutes with shifting them; it does
not hold literally, because `apu_odd` and the odd-frame dot skip depend on parity.

## What would make it reachable (a proposal, not started)

1. **A CPU-only abstraction lemma.** For a ROM whose code reads only RAM, ROM, $2002, $4016, and
   writes only RAM, $2000-$2007, $4014 and $4016: every spec run is matched by a run of a CPU-only
   model, in which any instruction boundary may take an NMI and any read of $2002/$4016 returns any
   byte. Proving that lemma is a one-time cost; after it, glitch absence is a property of a small
   nondeterministic 6502 program.
2. **A proved checker in Rattle for the CPU-only model.** It would be an abstract interpreter over
   (PC, S, stack contents, RAM interval facts), with `ensures result → glitch_free rom a bound`,
   proved the way the core is proved. It would then decide the property for warp-fixed.nes (and for
   later homebrews) by running.
3. **Evidence until then, labelled as evidence.** A bounded exhaustive search over all 256 pad
   values per frame, on the proved `frame`. It would need machine snapshots, which the harness
   lacks: Memory, Bus and Ppu derive only Drop.

Effort estimate: step 1 is the bulk, probably several days. It is the same kind of work as the
replay soundness proofs, but over the whole bus. Step 2 is two to four days. Step 3 is about a day.
