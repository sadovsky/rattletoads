# RR1-RR5: PPU registers during rendering (2026-12-21)

Queue entries RR1-RR5 (documented hardware, NESdev "PPU registers", "PPU scrolling", "PPU sprite evaluation"):
$2007 steps v in X and Y together, $2004 writes only move OAMADDR, OAMADDR is 0 on dots 257-320, palette reads
follow the grayscale bit, and $2004 reads $FF on dots 1-64.

**No test ROM or certificate here checks these rules.** The checks below show only that nothing else changed.

- `build.txt`: `//core/... //harness/... //spec/...` proved on main's tree.
- `mutants.txt`: 16 new (`core/mutants-rr.txt`, `core/mutants-rr-timing.txt`) and `scroll-when-off`, all refused.
- `mutants-repaired.txt`: the 9 older mutants whose edits no longer applied, rewritten and refused.
- `blargg.txt` (57), `blargg-extra.txt`, `blargg-screen.txt` (27; the pictures in `results/phase3/frames/screen/` came
  out unchanged), `nestest.txt`, `dormann.txt`: no verdict changed since PW1.
- `certs.txt`: the 27 certificates, all VALID.

The mutants, `blargg.txt`, `blargg-extra.txt` and `certs.txt` were run in a scratch tree with these sources; its `blargg_run` and
`nes_replay` are byte for byte the ones built on main.
