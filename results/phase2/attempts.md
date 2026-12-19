# Phase 2 failed attempts

| # | Time (UTC) | Target | Result | Cause and fix |
|---|---|---|---|---|
| 1 | 10:34 | //core:nes (cartridge) | refused | The model built a `cart.Cartridge` record whose fields were private to the spec module; marked them `pub`, as `Cpu`'s are. |
| 2 | 10:35 | //core:nes_test | open goal | The test helper `image` gave no length, so indexing it had a bounds goal; added `ensures { length result ≡ size }`. |
| 3 | about 10:45 (not logged) | //core:nes (memory model) | refused | `pull` still indexed memory directly; now `read(memory, 0x100 + S)`. |
| 4 | about 10:47 (not logged) | //core:nes | refused | The tests indexed a raw array; converted to `Memory::Flat` with `read`/`write`. |
| 5 | about 10:48 (not logged) | //core:nes | refused | `Memory` needed `#[derive(Drop)]` for the tests to drop it. |
| — | about 10:50 (not logged) | mutant lists | 6 stale edits, 1 build error | Six mutants edited direct array writes or step arms that changed shape; updated to the new code. A first rerun overlapped a background run of the same tool, which edits sources in place, so its verdicts were discarded and all lists rerun one at a time. |
| 6 | about 11:12 (not logged) | //core:nes (bus) | refused | `Memory::Nes(Bus)` needs `Bus: Drop`; derived it. |
| 7 | about 11:13 (not logged) | //core:nes | refused | `prg_byte`'s parameter `cart` hid the ghost alias `cart` in its contract; renamed to `image`. |
| 8 | about 11:16 (not logged) | //spec:hardware | refused | `suc` and `zero` come from `Prim.Native.Nat`, not the Prelude. |
