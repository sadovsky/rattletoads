# Bus access log (Phase 3 trace box), 2026-12-19

**What was added.**

- `Bus.antt` has two new fields, `logging` and `log` (review queue BL1, queued before the code). While
  `logging` is set, `bus_touch` and `bus_write` append one entry before their effect:
  ((scanline·341 + dot)·2 + kind)·2^24 + address·256 + value.
- `core/src/bus.rt` implements this with `Vec::push`, whose contract is `self.new ≡ self.old ++ [ value ]`.
- **Proof:** it went through on the first build, with no new proof lines. The other definitions never
  read the new fields, and logging is the identity when it is off.
- **Time:** about 10 min from the spec edit to a proved build (17:58 to about 18:01 UTC), well inside
  the 90-minute box.

**Export.** `bazel-bin/harness/nes/nes_trace ROM STEPS PAD1 STATUS log` prints, after each instruction,
its logged accesses in order: `B R|W ADDR VALUE SCANLINE DOT`. Sample: `maze-trace-head.txt`.

- **Determinism:** two runs of 100,000 instructions on Maze give identical output (sha 7b462865…):
  215,786 lines, 49,936 reads and 4,204 writes.
- **Nothing else changes:** with the `B` lines removed, that output is byte-identical to a run with
  logging off (sha 8dbe221b…).

**What the log is, and what it is not.**

- **It is** every bus event the spec models, in order, each stamped with the PPU position at the access:
  - every data read with its side effect: loads, read-modify-write reads, and the dummy reads of indexed
    accesses (D1-D3);
  - immediate operands, which the spec touches (M3);
  - every write: stores, the read-modify-write double write, stack pushes, NMI/BRK pushes, $4014.
  - The PPU position is where `tick` puts each access: the start of the instruction's last base cycle
    (T-lines).
- **It is not** a full cycle-by-cycle 6502 bus trace:
  - Opcode, operand, pointer and stack-pull reads are not bus events in this model (M1), so they are
    absent.
  - There is no entry for the dummy cycles that the model does not have (e.g. the extra cycles of
    branches and of page crossings, which come after the access).
  - The CPU cycle count is not in the memory model; the PPU position stands in for it.
  - OAM DMA's 256 reads are not logged: DMA copies through the spec's `dma_copy`, not through
    `bus_touch`.
- So the Phase 2 and Phase 3 trace boxes are ticked **with these limits stated**, not as a
  full-fidelity bus trace.

**Comparison with Mesen.** Not possible through the user's core. `mesen_libretro.so` exports only the
26 standard libretro functions (no debugger, trace or memory-access callbacks; checked with `nm -D`),
so its access order cannot be read. Nestopia's and FCEUmm's cores have the same API. Not compared.

**Regression with the log in the spec (logging off):**

- `//core:nes` proved; unit tests pass.
- nestest: 5,004 states agree. Dormann: pass.
- blargg $6000 ROMs: identical results, 22 pass with the same instruction counts.
- The 27 screen-ROM PNGs are byte-identical.
- The Maze certificate is VALID.
- Mutants: see `mutants-parallel.txt`, a full rerun of every list.
