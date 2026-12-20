# Phase 6 list (lead, 2026-12-19): costs

Times are UTC, wall clock, on the shared 16-core machine (other sessions loaded it to 20-34).

| Step | Start | Verified | Wall | Builds (failed) | Notes |
|---|---|---|---|---|---|
| Unofficial opcodes (85 stable) | 22:45 | 22:58 | 13 min to the first proved build, about 20 min with nestest, blargg and the cross-check | 4 (3) | failures: module not listed in `spec/specs/Lib.antt`; local copies of the shift and overflow helpers had no proofs (the originals' were in Lib.antt), so the originals were made `pub` and reused. 0 new handwritten proof lines. Generated: 61 functions (`tools/gen_unofficial.py`), the decode table and timing. |
| Verifier claim (`harness/check`) | 23:05 | 23:12 (proved with its Guarantee) | 7 min | 16 (14) | see `attempts.md` |
| Verifier recheck with AnTT alone | 23:13 | 23:22 | 9 min 1 s (941 s user CPU, peak 3.5 GB) | 1 (0) | `results/phase6/recheck-nes_check.txt`; testing the rechecked binary took about 25 min more (it is 17-20 times slower) |
| TG2b palette | 23:20 | 23:33 | 13 min including certificate checks | 3 (2) | missing `◌∷◌` import, twice |
| CNROM (R6) | 23:35 | 23:37 | 2 min to the first proved build | 1 (0) | |
| APU frame IRQ (AF1-AF5) | 01:45 | 02:30 (revised timing proved) | about 45 min to the proved revised build; about 1 h 30 min more for reruns (blargg, apu_test, certificates, Thwaite, a full Dash Galaxy trace) and 719 s of mutants | 5 (3) | builds 1-3: syntax, a `requires` bound too tight for `n / 3`; build 4 proved a timing that apu_test 4 and 6 then rejected; build 5 proved the revised one. 0 new handwritten proof lines. |
| R7 discrete mappers (2, 7, 11, 79, 71) | 02:50 | 03:15 | about 25 min to the first proved build, then the checks (blargg, certificates, Thwaite, Dash Galaxy) | 5 (4) | missing `◌-◌` import; the parse invariant needed helper `ensures`; `16 + prg_index` overflow needed a bound; `∧` is not AnTT (`×`). 0 new handwritten proof lines. 29 mutants (26 mapper, 3 pad 2) and 7 rewritten: 135 refused (2,735 s + 166 s). |
| RP9 controller 2 | 03:25 | 03:45 | about 20 min | 4 (3) | missing `◌/◌` import; the test's second `frame` call needed a cycle bound; the frames harness had a u8/u16 mismatch. |
| TAS sync survey (27 movies) | 03:00 | 06:10 | about 3 h, mostly background runs (the 67k-frame Fun House: about 20 min a pass on our model) | 0 | tooling: bk2 reader, retime anchor mode, zeroed-RAM reference, controller 2, opposite directions, end-screen comparison. Four certificates made and tamper-checked. |
| Full mutant rerun of the 295 | 02:38 | 04:33 | 6,915 s (274 mutants; 21 left out by mistake, run later) | 0 | |
| RP10 stated power-on RAM | 06:40 | 06:55 | about 15 min to the proved build and glue, about 30 min with the certificate and its checks | 3 (0) | proved on the first build; 0 new handwritten proof lines; 2 mutants refused (126 s) |
