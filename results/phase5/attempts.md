# Phase 5 attempts

Times UTC, 2026-12-19.

| # | What | Result | Fix |
|---|---|---|---|
| 1 | `o3 = True` targets, copied from the plain ones with `srcs`/`crate_name` added | refused by Bazel: no attribute `crate_name` | removed both; the rule finds the sources itself |
| 2 | Lemmas `scan-put`, `scan-draw` (induction on fuel and on pixels) | refused: `zero` was a variable pattern, not imported | imported `zero` from `Prim.Native.Nat`; both lemmas then proved first time |
| 3 | `first_in_range` and `first` threaded through `draw`/`put`/`sprite_at`/`sprite_scan` | 2 goals open (every other goal, quantified ones included, proved by the default tactic): the search loop's preservation (no invariant yet) and `put`'s requirement inside `draw` | invariant `render-first_in_range`; answers: a pair whose second part is `λ x.` over `sprite_scan-suc`, and the draw case from `scan-draw` twice plus the `∀ x` requirement at x. Field names found from the compiler's own error (`known.loop-i.invariant.1`, `known.requires.3`) |
| 4 | same, with `grind_qf ()` for the first component | refused: syntax (an empty hint list is not an expression) | `grind_qf (known.loop-i.invariant.0)`; **passes** (17:37) |

## Step 3: dot fast-forward (2026-12-19, 22:13-22:42 UTC; build logs `ff/build1-9.txt`)

1. First build: `quiet`'s contract and the loop's preserved goal were open, and the struct invariant
   failed after a direct `ppu.dot` write. Fix: a `jump` function holds the write, `quiet` gets a bound,
   and the lemmas were written.
2. Missing imports (`||`, `true`, `≤`); the bound `dot + result ≤ 339` was false at dot 340, so it
   became `result ≤ 339 - dot`.
3. The one-dot lemma hit grind's case-split limit. Fix: one lemma per field.
4. The loop and `quiet` answers were probed for field names.
5. `quiet-end-ok` hit the case-split limit. Fix: `quiet_end` unfoldable, one lemma per conjunct.
6. The code goal hit the case-split limit, also with `grind only`. Fix: three `let` equations (the
   code's running end value equals the mirror after each `if`).
7. Proved (build 9).
