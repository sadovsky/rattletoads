# Phase 1 build attempts

Each failed `bazel build` of the CPU family, what it said, and what fixed it. Times are UTC.

| # | Time | Target | Result | Cause and fix |
|---|---|---|---|---|
| 1 | 09:28 | //core:nes (transfers) | refused before proving | `antt text of several lines must start below its {` in the Model's `ghost Cpu`. Moved the λ below the brace. |
| 2 | 09:29 | //core:nes | refused in contracts | `Rattle.hardware.specs doesn't export an item Cpu`: the `pub from Cpu use *` in specs/Lib.antt does not carry the record across crates. Imported from `Rattle.hardware.specs.Cpu` and `.Transfer` directly. |
| 3 | 09:37 | //core:nes (memory reads) | open goal, and a scope error | `read`: `byte_at` is `get_or`, the index gives `get_elem?`; the default tactic `auto` lacks the bridge. Switched to `with_elements`, as the skill's table says. `immediate` cited a `memory` it did not take; gave every mode function both parameters. |
| 4 | 09:35 | //core:nes (step) | refused before proving | The generated match passed `memory` to the transfers, which take only `cpu`. Fixed the generator. |
| 5 | 09:36 | //spec:hardware (decode table) | refused | `[]` and `∷` not imported for the list literal. Added them to the import. |
| 6 | 09:38 | //core:nes_test | open goal | The test must prove `step`'s `cycles < 2^63` before each call. Gave `reset` the ensures `result.cycles ≡ 0` and `check` the ensures `condition ≡ true`, so each check carries the cycle count to the next call. |
| 7 | 09:55 | //core:nes (ADC/SBC) | one open goal | `arith-overflow-returns`: the bit trick for V against the spec's sign rule, expected. Everything else closed by the tactic. Wrote a proof (bit 7 of a byte is `leb 128`, then `bit_and-two-pow`, `test_bit-bit_and`, `test_bit-bit_xor`). |
| 8 | 09:55 | //core:nes | refused | `bit_and`, `bit_xor` not imported into the proof. |
| 9 | 10:03 | //core:nes (shifts) | 6 open goals | Carries by masks (bit 7, bit 0) and ROL/ROR's OR with the carry, expected. Wrote lemmas `mask0`, `or1`, `or128` and six answers. |
| 10 | 10:05 | //core:nes | refused | A tactic call inside another tactic's list; bound it with a typed `let`. ROL and ROR's carry goals were not in the compiler's suggestion list but exist; answered them too. |
| 11 | 10:08 | //core:nes_test | refused | The new test helper `at` called step without showing `cycles < 2^63`; added `check(cpu.cycles < 100)`. |
| 12 | 10:10 | //core:nes_test | 2 tests failed at run time | Both test expectations wrong, not the spec: `stops_at_an_unknown_opcode` used $00, now BRK (changed to $02); `stack_and_calls` expected PHP to push $31 but `reset()` sets I, so $35. |
