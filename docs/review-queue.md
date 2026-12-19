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

### Modeling choices and trusted assumptions

| Where | Assumption |
|---|---|
| `spec/specs/Cpu.antt` | Memory reads have no side effects (plain 64 KiB, as nestest's automation mode). The NES bus, where reads of device registers change state, is deferred to Phase 2. |
| `spec/specs/Cpu.antt` | The B flag and bit 5 are not CPU state; they will appear only in the byte pushed by PHP, BRK and interrupts. |
| `spec/specs/Cpu.antt` | Cycle counts are per instruction. Bus-cycle order, dummy reads and interrupt sampling are not modeled. |
| `core/src/lib.rt` | Each instruction requires `cycles < 2^63`, since the implementation's counter is a `u64` and the spec's is unbounded. |
| `core/src/lib.rt` | The `Model` of `Cpu` maps each field to the spec field of the same name. It is part of what the contracts mean, so it should be read with the spec. |

## Reviewed

None yet.
