# Review queue

AGENTS.md rule 6: every specification item and every new trusted assumption needs a person's review
before it counts. Nothing below has been reviewed. When an item is reviewed, move it to "Reviewed"
with the reviewer's name and date.

## Awaiting human review

### Specification (`spec/specs/`)

| File | Item | What it claims |
|---|---|---|
| `Cpu.antt` | `Cpu` | The visible CPU state is A, X, Y, S, PC, the flags C Z I D V N, and a cycle count. |
| `Cpu.antt` | `byte_at` | Memory is the 64 KiB address space; an address is taken mod 65536. |
| `Cpu.antt` | `operand` | The k-th byte after the opcode is at PC + k, wrapping at 16 bits. |
| `Cpu.antt` | `zero_of`, `negative_of`, `with_zn` | Z is set iff the result byte is 0; N is its bit 7 (result ≥ 128). |
| `Cpu.antt` | `finish` | After an instruction, PC = (PC + size) mod 65536 and cycles grow by the cycles taken. |
| `Transfer.antt` | `tax`, `tay`, `txa`, `tya`, `tsx` | Copy the register; set Z and N from the copied value; 1 byte, 2 cycles. |
| `Transfer.antt` | `txs` | S = X; no flag changes; 1 byte, 2 cycles. |
| `Modes.antt` | `Mode`, `size` | Nine operand-reading modes: imm, zp, zp,X, zp,Y, abs, abs,X, abs,Y, (zp,X), (zp),Y; sizes 2, 2, 2, 2, 3, 3, 3, 2, 2 bytes. |
| `Modes.antt` | `word`, `pointer_at` | Addresses are little-endian; a page-0 pointer at p takes its high byte from (p + 1) mod 256. |
| `Modes.antt` | `address` | imm reads PC+1; zp,X and zp,Y wrap mod 256; abs,X, abs,Y and (zp),Y add the index mod 65536; (zp,X) indexes the pointer's location mod 256. |
| `Modes.antt` | `crosses` | A page is crossed when the base's low byte plus the index is ≥ 256, for abs,X, abs,Y and (zp),Y only. |
| `Modes.antt` | `read_cycles`, `read_taken` | Read instructions take 2, 3, 4, 4, 4, 4, 4, 6, 5 cycles in the modes above, plus 1 when the page is crossed. |
| `Cpu.antt` | `Machine`, `machine`, `write` | A step changes the CPU and the memory; a write sets the byte at address mod 65536. |
| `Modes.antt` | `write_cycles` | Stores take 3, 4, 4, 4, 5, 5, 6, 6 cycles in zp, zp,X, zp,Y, abs, abs,X, abs,Y, (zp,X), (zp),Y; indexed stores always pay the extra cycle. |
| `Store.antt` | `store`, `sta`, `stx`, `sty` | Write the register to the operand's address, no flags; size and cycles from the mode. |
| `Decode.antt` | `Instruction`, `execute` | The instructions specified so far, and which spec function each runs. |
| `Decode.antt` | `table`, `decode` | Opcode byte → instruction, rendered from `spec/opcodes.csv` by `tools/gen_decode.py` (24 opcodes so far; the rest map to None). The CSV itself was transcribed from the standard 6502 tables and is not yet compared with NESdev or nestest. |
| `Decode.antt` | `step` | One step decodes the byte at PC and executes it; it says nothing (None) for an opcode not yet specified. |
| `Load.antt` | `lda`, `ldx`, `ldy` | Load the operand into the register, set Z and N from it; size and cycles from the mode. Which modes exist is the decoder's (not yet specified). |
| `Arith.antt` | `sum_of`, `add_with_carry`, `adc` | ADC: A = (A + M + C) mod 256; C = sum ≥ 256; Z, N from A; V = operands same sign and result sign differs. No decimal mode. |
| `Arith.antt` | `overflow_of` | Signed overflow of a + m = r, as the sign rule above. |
| `Arith.antt` | `sbc` | SBC is ADC of 255 − M (binary SBC: A − M − (1 − C), C = no borrow). |
| `Compare.antt` | `compare`, `cmp`, `cpx`, `cpy` | C = register ≥ M; Z = register = M; N = bit 7 of (register − M) mod 256; nothing else changes. CPX, CPY: imm, zp, abs. |
| `Logic.antt` | `and`, `ora`, `eor` | A = A AND/OR/XOR M bitwise; Z, N from A. |
| `Logic.antt` | `bit6_of`, `test_bits`, `bit` | BIT (zp, abs): Z = (A AND M = 0), N = bit 7 of M, V = bit 6 of M; A unchanged. |
| `Modify.antt` | `shifted`, `carried`, `shift_a`, `shift_m` | ASL: C = bit 7, v·2 mod 256. LSR: C = bit 0, v/2. ROL: C = bit 7, (2v + C) mod 256. ROR: C = bit 0, v/2 + 128·C. Z, N from the result. Accumulator form: 1 byte, 2 cycles. |
| `Modify.antt` | `modify`, `inc`, `dec`, `inx`, `iny`, `dex`, `dey` | Memory forms write the new byte at the operand address; INC/DEC ±1 mod 256 with Z, N; INX..DEY 1 byte, 2 cycles. |
| `Modes.antt` | `modify_cycles` | Read-modify-write cycles: zp 5, zp,X 6, abs 6, abs,X 7 (always, no page-cross dependence). |
| `Flow.antt` | `clc` … `sed`, `nop` | Set/clear one flag; NOP changes nothing; 1 byte, 2 cycles. |
| `Flow.antt` | `after_branch`, `branch_target`, `other_page`, `branch` | Offset is a signed byte from the address after the branch. Not taken: +2, 2 cycles. Taken: 3 cycles, 4 if the target page differs from that of the address after the branch. |
| `Flow.antt` | `jmp_absolute`, `same_page_next`, `jmp_indirect` | JMP abs 3 cycles; JMP (ind) 5 cycles, high byte read from the pointer's page (page-wrap bug). |
| `Stack.antt` | `push`, `pulled`, `top` | Push writes $0100+S then S−1; pull S+1 then reads $0100+S. |
| `Stack.antt` | `status`, `bit_of`, `with_status` | Pushed P: C Z I D B 1 V N (bit 0..7); B = 1 from PHP/BRK, 0 from NMI/IRQ. PLP/RTI ignore bits 4, 5. |
| `Stack.antt` | `pha`, `php`, `pla`, `plp` | 3, 3, 4, 4 cycles; PLA sets Z, N. |
| `Stack.antt` | `jsr_pushed`, `jsr`, `rts` | JSR pushes PC+2 high then low, 6 cycles; high operand byte read after the pushes (6502 cycle order). RTS pulls low, high, PC = that + 1, 6 cycles. |
| `Stack.antt` | `entered`, `brk`, `rti` | BRK pushes PC+2 and P with B, sets I, PC = word at $FFFE, 7 cycles. RTI pulls P, then PC low, high, no +1, 6 cycles. |
| `Stack.antt` | `nmi`, `irq` | NMI: push PC (high, low) and P with B = 0, set I, PC = word at $FFFA, 7 cycles. IRQ: nothing while I is set, else the same with $FFFE. |
| `Stack.antt` | `reset` | S − 3 with no writes, I set, PC = word at $FFFC, 7 cycles; other registers unchanged. |
| `Cartridge.antt` | `Cartridge`, `Rejection`, `parse` | Accept only: magic "NES" $1A, not NES 2.0, no VS/PlayChoice bits, no trainer, not four-screen, mapper 0, 1 or 2 PRG units, exactly 1 CHR unit, exact file length. Reasons checked in that order; bytes 8-15 ignored. |
| `Cartridge.antt` | `prg_byte`, `chr_byte` | PRG at $8000 + o reads ROM byte 16 + o mod PRG size (16 KiB images mirror); CHR o reads 16 + PRG size + o. |
| `Bus.antt` | `bus_read`, `bus_write` | RAM $0000-$1FFF mod 2048; PPU $2000-$3FFF mod 8; $4016/$4017 controllers; $4018-$5FFF unmapped (0, writes ignored); $6000-$7FFF 8 KiB PRG RAM, always present (decided 2026-12-19 so test ROMs can report there); $8000-$FFFF PRG, writes ignored. |
| `Bus.antt` | `pad_bit`, `bus_touch`, `strobe_write`, `shifted_in` | Strobe high: reads give button A and do not shift; a $4016 write with bit 0 set (or while set) loads both shift registers; reads give 64 + bit 0 and shift right filling with 1s. |
| `Bus.antt` | PPU/APU abstraction | **Marked abstraction:** PPU writes stored per register, $2002 reads `ppu_status` (host-set), other PPU reads 0; APU writes stored, reads 0; $4014 starts no DMA. |
| `Cpu.antt` | `Memory`, `byte_at`, `write`, `touch` on `nes` | Addresses taken mod 65536, then the bus functions above. |
| `System.antt` | `power_on` | A = X = Y = 0, S = $FD, I set, other flags clear, PC = word at $FFFC, cycles = 7. |
| `System.antt` | `run`, `Run`, `counted`, `shifted` | `run n` executes up to n instructions, stopping (and reporting it) at the first opcode `step` rejects; no interrupts are taken between instructions. |

### Modeling choices and trusted assumptions

| Where | Assumption |
|---|---|
| `spec/specs/Cpu.antt` | Memory reads have no side effects (plain 64 KiB, as nestest's automation mode). The NES bus, where reads of device registers change state, is deferred to Phase 2. |
| `spec/specs/Cpu.antt` | The B flag and bit 5 are not CPU state; they will appear only in the byte pushed by PHP, BRK and interrupts. |
| `spec/specs/Cpu.antt` | Cycle counts are per instruction. Bus-cycle order, dummy reads and interrupt sampling are not modeled. |
| `core/src/lib.rt` | Each instruction requires `cycles < 2^63`, since the implementation's counter is a `u64` and the spec's is unbounded. |
| `core/src/lib.rt` | The `Model` of `Cpu` maps each field to the spec field of the same name. It is part of what the contracts mean, so it should be read with the spec. |
| `spec/specs/Modify.antt` | Read-modify-write instructions write once (the new byte). The 6502 first writes the old byte back; with plain memory the final state is the same. Revisit with memory-mapped registers, where the extra write is visible. |
| `spec/specs/Arith.antt` | The D flag is stored but has no effect: the 2A03 has no decimal mode. |
| `spec/specs/Bus.antt` | Power-on RAM contents and open-bus values are not specified: harnesses start RAM at 0, and unmapped reads give 0 (controller ports 64 + bit). Real RAM powers up with unpredictable contents. |
| `spec/specs/Stack.antt` | The entries are separate functions; when the CPU takes them (interrupt lines, sampling on the last cycle, NMI edge detection, BRK/NMI hijacking) is not modeled yet. |

### Phase 2 memory model (proposed 2026-12-19, before it is built on)

**What it replaces.** In Phase 1 the CPU spec's memory is a plain `List ℕ` of 65,536 bytes: `byte_at`
reads it with no side effects and `write` sets one byte. That is exact for nestest's automation mode
and Dormann's test, and wrong for the NES, where RAM is 2 KiB mirrored four times, ROM ignores writes,
and some reads change state (the controller ports shift on each read).

**What it becomes.** `Cpu.antt` gets `data Memory = flat (List ℕ) | nes Bus`, and every instruction
spec takes a `Memory` where it took a `List ℕ`:

- `byte_at memory a` becomes a read **without** side effects: the flat list, or the NES address map.
- `write memory a v` becomes a bus write: the flat list, or RAM (mirrored), a register, or nothing for
  ROM.
- New: `touch memory a` applies a read's side effect. Instructions apply it once, at their data
  access: the effective address of every read mode (LDA, ADC, CMP, BIT, ... and the read half of
  read-modify-write). It is a no-op on `flat` memory and on every NES address but the controller ports.
- The `flat` variant keeps Phase 1's meaning exactly, so its proofs, nestest and Dormann still apply to
  it. The NES variant is a second machine, the one Phase 2 builds.

**Choices in it that need review:**

1. Side effects come only from the instruction's data access. Opcode, operand, pointer and stack reads
   are taken to have none; that is wrong only for code or pointers in register space.
2. Each instruction touches its data address once, after the address is computed, and before its
   write. Dummy reads and the RMW dummy write are not modeled (they are Phase 3's cycle-level bus).
3. Immediate mode "touches" PC + 1, which is ROM or RAM in practice, so it has no effect.
4. PPU and APU registers are marked abstractions in Phase 2: writes are stored, reads return a value
   that the host supplies or 0, with no side effects. They become real in Phase 3.

## Reviewed

None yet.
