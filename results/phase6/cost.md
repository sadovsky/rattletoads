# Phase 6 list (lead, 2026-12-19): costs

Times are UTC, wall clock, on the shared 16-core machine (other sessions loaded it to 20-34).

| Step | Start | Verified | Wall | Builds (failed) | Notes |
|---|---|---|---|---|---|
| Unofficial opcodes (85 stable) | 22:45 | 22:58 | 13 min to the first proved build, about 20 min with nestest, blargg and the cross-check | 4 (3) | failures: module not listed in `spec/specs/Lib.antt`; local copies of the shift and overflow helpers had no proofs (the originals' were in Lib.antt), so the originals were made `pub` and reused. 0 new handwritten proof lines. Generated: 61 functions (`tools/gen_unofficial.py`), the decode table and timing. |
| Verifier claim (`harness/check`) | 23:05 | 23:12 (proved with its Guarantee) | 7 min | 16 (14) | see `attempts.md` |
| Verifier recheck with AnTT alone | 23:13 | 23:22 | 9 min 1 s (941 s user CPU, peak 3.5 GB) | 1 (0) | `results/phase6/recheck-nes_check.txt`; testing the rechecked binary took about 25 min more (it is 17-20 times slower) |
| TG2b palette | 23:20 | 23:33 | 13 min including certificate checks | 3 (2) | missing `◌∷◌` import, twice |
| CNROM (R6) | 23:35 | 23:37 | 2 min to the first proved build | 1 (0) | |
