# Phase 1 build attempts

Each failed `bazel build` of the CPU family, what it said, and what fixed it. Times are UTC.

| # | Time | Target | Result | Cause and fix |
|---|---|---|---|---|
| 1 | 09:28 | //core:nes (transfers) | refused before proving | `antt text of several lines must start below its {` in the Model's `ghost Cpu`. Moved the λ below the brace. |
| 2 | 09:31 | //core:nes | refused in contracts | `Rattle.hardware.specs doesn't export an item Cpu`: the `pub from Cpu use *` in specs/Lib.antt does not carry the record across crates. Imported from `Rattle.hardware.specs.Cpu` and `.Transfer` directly. |
