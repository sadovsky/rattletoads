# Phase 5: optimizations under the same specification

Every step leaves the spec (`spec/specs/`) and every public contract unchanged. `bazel build //core:nes`
passes after each one, so each optimized build is proved against the same theorem as the baseline.

Each step is also checked by running the code:

- **W2 output.** W2 writes 3,000 frames plus RAM. Its SHA-256 must stay `e57c53d8bc06c6a5…`.
- **Screen ROMs.** `tools/blargg-screen.sh` rewrites the 27 tracked screen PNGs; `git status` must show
  them unchanged.
- **Tests.** Unit tests and the replay certificate must still pass.

Workloads (`tools/bench.sh`):

| Workload | What it runs |
|---|---|
| W1 | the replay verifier on the 1,216-frame Maze certificate |
| W2 | 3,000 frames of Maze with rendering on |
| W3 | Dormann's CPU test, flat memory |
| W4 | proof checking: `//core:nes` rebuilt after a comment-only change |

Times are the best of 3 runs on a shared 16-core machine; peak memory is the maximum resident set.

## Where the time went (baseline, measured by varying the workload)

All numbers are for W2 (3,000 frames) built at O3, except the CPU figure, which is W3.

| Run | Time | What it shows |
|---|---|---|
| CPU alone (W3) | 0.22 s for 26.8 M instructions (about 8 ns each) | negligible: about 0.08 ms of NES CPU work per frame |
| ROM patched to keep rendering off | 5.35 s | stepping the PPU dot by dot: about 20 ns a dot, 89,342 dots a frame |
| background only (mask $0A) | 5.49 s | the background costs almost nothing |
| full W2 | 10.06 s | sprites cost about 4.6 s: each pixel scans all 64 OAM entries (about 25 ns a pixel) |

## Step 1: O3 (no code change)

- `o3 = True` targets `nes_frames_o3` and `nes_replay_o3`. Upstream: "an optimized build under the same
  theorem".
- Results: W1 6.89 s → 4.17 s; W2 16.97 s → 10.06 s. Output identical.
- Proof cost: 0 lines.

## Step 2: each pixel's sprite scan starts at the line's first sprite in range

- **The change.** `first_in_range` finds the first OAM entry in range on the line, once per line. Every
  pixel's scan starts there instead of at entry 0. Its contract states, for every x, that the spec's
  scan from entry 0 equals the scan from `first`.
- **The proof.** `draw`, `put`, `sprite_at` and `sprite_scan` take `first` with that fact as a
  `requires`.
  - It needed 2 induction lemmas, the first written in this project: `scan-put` says drawing a pixel
    does not change any scan; `scan-draw` extends that to a whole line drawn so far.
  - Plus 1 loop invariant with a `∀ x` part and 2 answers.
  - 3 refused attempts (`attempts.md`), about 30 handwritten lines.
- **Results.**
  - W2 at O3: 10.06 s → 5.12 s. W2 default: 16.97 s → 8.93 s.
  - W1 at O3: 4.17 s → 1.99 s.
  - W2 output identical; 27 screen PNGs identical; unit tests pass.
- **Limit.** The win depends on the game: a line whose first sprite in range is late in OAM gains
  most, and one with entry 0 in range gains nothing. A per-line list of up to 8 sprites would gain on
  every line but needs proofs about the list's contents; not done.

## Summary (`bench-baseline.txt`, `bench-optimized.txt`; best of 3)

| | W1 replay (1,216 frames) | W2 frames (3,000) | W3 CPU | W4 proof check | Peak memory |
|---|---|---|---|---|---|
| Baseline (Phase 4 code, default build) | 6.89 s | 16.97 s | 0.22 s | 12.84 s | 656 KiB (W1); 187 MB (W2, mostly its own output buffer) |
| Baseline code, O3 (single runs) | 4.17 s | 10.06 s | — | — | — |
| Step 2 code, default build | 3.42 s | 8.85 s | 0.22 s | 12.79 s | same |
| Step 2 code, O3 | **1.97 s** (3.5×; about 617 frames a second, 10× NES speed) | **5.05 s** (3.4×) | 0.22 s | 12.65 s | 516 KiB (W1) |

- **Proof checking.** Time is unchanged within noise (12.8 s against 12.65-12.84 s) after the new
  lemmas.
- **Proof failures on the way.** 4 refused attempts (`attempts.md`), all closed without touching the
  spec.
- **Mutants.**
  - The whole render list was rerun on the new code: 36 of 37 refused (`mutants-render.txt`).
  - The one accepted, `first-stops-at-63`, is an *equivalent* mutant. Stopping the search at 63 when
    entries 0-62 are out of range is still a correct starting point, so no contract could refuse it.
  - It was replaced by `first-starts-at-1`, refused (`mutants-render-replacement.txt`).

## Not done, and what it would take

- **Dot stepping** is now most of the run time: about 1.7 ms of NES frame time, at about 20 ns a dot.
  - Jumping over "quiet" dots, where only the dot counter changes, needs two lemmas: `dots` over a sum,
    and a closed form for `dot_core` on a quiet dot.
  - With rendering on, quiet runs are short on visible lines (v changes every 8 dots). A simple version
    would only cover lines 240-260, about 8% of dots, so it was not attempted.
- **A per-line list of up to 8 sprites** would help lines whose first sprite in range is early in OAM.
  It needs proofs about the list's contents.

## With the bus access log in the spec (BL1, logging off; `bench-buslog.txt`)

The log was added after the Phase 5 steps, so this baseline is the final one.

| Build | W1 | W2 | W3 | W4 |
|---|---|---|---|---|
| default | 3.43 s | 8.58 s | 0.22 s | 13.98 s |
| O3 | 1.95 s | 4.91 s | 0.22 s | 12.93 s |

The log costs nothing measurable when it is off (one flag test per access), and the W2 output is
identical. With logging on, the log grows by one 8-byte entry per access; it is meant for tracing, not
for replays.

## Step 3: the dot fast-forward (2026-12-19, 22:13 to 22:42 UTC)

**What it does.** `dots` used to run `dot_step` once per PPU dot. Now `quiet` first computes how many
of the next dots do nothing but move the dot on, and `jump` moves the dot past all of them at once.

A dot counts as quiet when all of these hold:
- it is dot 3 or later and before dot 339;
- it is not the line's sprite 0 hit dot or overflow dot;
- on a rendering line, it is not a scroll-update dot. That means no multiple of 8 in the stretch, and
  no jumps at all from dot 256 on;
- the NMI line already equals the NMI output.

**No spec change.** `dots` keeps its contract, `ppu.new ≡ timing.dots n ppu.old image.now`. Proving
that the jump stays equal to the spec took these proof pieces:
- `quiet_ok`, the condition for a quiet stretch;
- one-dot lemmas, field by field: `rendered`, `status_after`, `scrolled`/`v_after`, `nmi_output`,
  `dot_core`, `dot_step`;
- `quiet-moved`, the `quiet-dots` induction and `dots-add`;
- `quiet_end`, an unfoldable mirror of the code, with one lemma per conjunct of `quiet_ok`;
- the code's goal itself. It is answered by chaining three equations with `let`: the code's running
  end value equals the mirror at each step.

Cost: 86 proof lines, 44 code lines (without blank and doc lines). 9 builds; the failures are in
`ff/build1-8.txt`:
- grind's case-split limit hit three times. Each was fixed by splitting into lemmas, making
  `quiet_end` opaque, or naming the steps with `let`.
- 2 rounds of missing imports;
- 1 false bound (`dot + 0 ≤ 339` fails at dot 340), fixed by writing the bound as `result ≤ 339 - dot`.

**Checks.**
- Outputs are byte-identical to the code before the step:
  - Thwaite with input, 5,300 frames (pictures and RAM);
  - Maze, 3,000 frames (W2);
  - cpu_timing_test, 600 frames.
- Both certificates are VALID.
- nestest and Dormann pass.
- The blargg $6000 results are identical down to the instruction counts, and the 27 screen PNGs are
  identical.
- Unit tests pass.
- The timing mutant list was rerun (partial: the changed file only): 35 of 35 refused, including 11 new
  mutants that break each quiet condition or the jump (`ff/mutants/`).

**Speed** (`bench-fastforward.txt`; before and after measured on the same idle machine, the "before"
binary built from the previous commit in a scratch tree):

| Workload (O3) | Before | After |
|---|---|---|
| W1: Maze certificate, 1,216 frames | 1.95 s | 1.70 s |
| W2: 3,000 frames written | about 5.2 s | about 4.3 s |
| W4: proof check | 12.9 s | 13.0 s |

- About 15% faster. The gain is small because games render with the background on: on visible lines v
  changes every 8 dots, so a jump covers at most 7 dots, and the line drawing at dot 1 is unchanged.
- Whole lines are skipped only in vblank and with rendering off.
- The W2 sha changed from the Phase 5 baseline (`e57c53d8…` → `1927c436…`) because of RP8 (frame
  boundary at 240), not because of this step. The pre-step code gives the same `1927c436…`.
