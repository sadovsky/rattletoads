# Full mutant rerun, 2026-12-20

All 24 mutant lists were rerun on main at b6ca5b9 with one worker (`tools/mutants-parallel.sh`,
PAR=1; `run.log`, per-list results in `mutants-*.txt`).

**Result:** 444 refused, 0 accepted, in 13,880 s. 10 mutants were skipped because their edit no longer
applied: the code had moved on since the lists were written.

**Stale edits fixed.** Each of the 10 was rewritten to break the same thing in the current code, then
rerun on main at a8ba615 (`stale-rerun.txt`):
- cartridge: chr-at-prg, cnrom-bank-ignored, cnrom-bank-unit-4k, axrom-not-single, mmc1-rejected.
  accepts-mapper-4 became accepts-mapper-5, since mapper 4 is now supported.
- timing: skip-at-338 became skip-ignores-odd, because OF1 replaced the line it edited.
  access-at-last-cycle-end was also fixed.
- ppu: chr-ram-write-ignored, chr-ram-not-read (CHR RAM is now indexed through `chr_ram_index`).

All 10 are refused. So every mutant in every list is refused: 454 of 454.
