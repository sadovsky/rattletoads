# SC2 (OAM DMA parity) and RP11 (stated DMA alignment), 2026-12-20

The queue entries SC2 and RP11 in `docs/review-queue.md` were written before the code. RP11 changes
the claim shape and awaits human review.

**Finding.** Mesen2 and our replay were traced on Vice: Project Doom with `tools/` here. The two
agree to the CPU cycle and PPU dot from power-on until the first OAM DMA, the $4014 write in frame 6
at Mesen cycle 176,330. After it every event of ours is one cycle early: our DMA took 513 cycles,
Mesen's 514. The rule before SC2 (T-D) added the extra cycle when the cycle count after the write was
odd; Mesen adds it when it is even.

**SC2.** `dma_cycles` = 513 + (cycles + 1) mod 2.
- Proved at the first build (`build1.txt`); `//core:nes_test` passes (`test.txt`; its DMA test now
  expects 513).
- blargg $6000 and screen results, nestest and Dormann are unchanged (`blargg*.txt`, `nestest.txt`,
  `dormann.txt`).
- Certificates (`certs.txt`): all VALID except Hollywood Squares, which became INVALID (see RP11).
- Mutants: 74 refused (`mutants/`). The 61 of `core/mutants-timing.txt` include the two DMA mutants,
  rewritten for the new line; the 13 of `core/mutants-sc1.txt` include `sc2-dma-old-parity`.

**Effect against Mesen** (RAM outside the stack page; a split is 30 frames in a row):
- Vice: no split (it was at frame 10).
- Little Ninja Brothers: 277 → 2,349. Addams: 346 → 624. Peter Pan: 51 → 266. G.I. Joe 2: 210 → 309.
- Dash Galaxy with v7 plus one frame now matches Mesen frame for frame: game over on floor 11 at
  8,070. Before SC2 it matched Nestopia.
- Hollywood Squares with zero RAM matches Mesen for the whole movie; before SC2 it split at 2,735.

**RP11.**
- A new Bus field `dma_alt` (false at power-on) picks QuickNES's parity, the rule before SC2.
- `valid_with ram alt` is defined, and `verify_with` is proved to imply it (proved at the first build,
  `build2.txt`).
- A certificate may state `dma_parity quicknes`. `tools/verify-cert.sh` prints the stated RAM and
  alignment, and `tools/cert-tamper.py` adds a variant with the other alignment.
- Hollywood Squares was re-certified with `dma_parity quicknes`: VALID at 3,281 frames (earliest).
  Zero RAM and the Mesen alignment are both INVALID (`results/phase6/certs/hollywood-squares-checks.txt`).
- All 15 certificates are VALID (`certs2.txt`) and `nes_test` passes (`test2.txt`).
- Mutants: 35 refused (`mutants2/`): the 20 of `mutants-replay.txt` with two RP11 mutants, and the 15
  of `mutants-sc1.txt` with two RP11 mutants.
