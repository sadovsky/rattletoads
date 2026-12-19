# Phase 5 attempts

Times UTC, 2026-12-19.

| # | What | Result | Fix |
|---|---|---|---|
| 1 | `o3 = True` targets, copied from the plain ones with `srcs`/`crate_name` added | refused by Bazel: no attribute `crate_name` | removed both; the rule finds the sources itself |
| 2 | Lemmas `scan-put`, `scan-draw` (induction on fuel and on pixels) | refused: `zero` was a variable pattern, not imported | imported `zero` from `Prim.Native.Nat`; both lemmas then proved first time |
| 3 | `first_in_range` and `first` threaded through `draw`/`put`/`sprite_at`/`sprite_scan` | 2 goals open (every other goal, quantified ones included, proved by the default tactic): the search loop's preservation (no invariant yet) and `put`'s requirement inside `draw` | invariant `render-first_in_range`; answers: a pair whose second part is `λ x.` over `sprite_scan-suc`, and the draw case from `scan-draw` twice plus the `∀ x` requirement at x. Field names found from the compiler's own error (`known.loop-i.invariant.1`, `known.requires.3`) |
| 4 | same, with `grind_qf ()` for the first component | refused: syntax (an empty hint list is not an expression) | `grind_qf (known.loop-i.invariant.0)`; **passes** (17:37) |
