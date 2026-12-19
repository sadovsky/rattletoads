# Phase 2 failed attempts

| # | Time (UTC) | Target | Result | Cause and fix |
|---|---|---|---|---|
| 1 | 10:40 | //core:nes (cartridge) | refused | The model built a `cart.Cartridge` record whose fields were private to the spec module; marked them `pub`, as `Cpu`'s are. |
| 2 | 10:43 | //core:nes_test | open goal | The test helper `image` gave no length, so indexing it had a bounds goal; added `ensures { length result ≡ size }`. |
