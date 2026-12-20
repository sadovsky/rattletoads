# IP1: the IRQ line sampled one CPU cycle before the access point (2026-12-20)

Queue entry IP1 (documented hardware, approved by the lead). NESdev "CPU interrupts": what matters
is the state of the interrupt lines at the end of the second-to-last cycle, while a read takes its
data in the last cycle. The model did both at one point (the start of the last cycle), so the IRQ
poll was one cycle late. Spec: `Timing.antt` `before_access`, `at_access`, `tick`. Code: `timing.rt`
`advance_before`, `tick`. The NMI sample is unchanged.

MM1's extra CPU cycle on the MMC3 clock dots had been compensating for this: the clocks are back at
NESdev's dots 260 and 324, and the pre-render clock (still test-pinned) moves from (261, 7) to
(261, 4).

- `build.txt`: proved (`//core/... //harness/... //spec/...`).
- `mutants.txt`: 6 new (`core/mutants-ip1.txt`) and the 9 MMC3-dot mutants rewritten for the new
  dots (`core/mutants-mm1.txt`): 15 of 15 refused.
- `blargg.txt`: cpu_interrupts_v2 4-irq_and_dma and 5-branch_delays_irq now pass (44 pass, 42 before);
  nothing else changed. 2 and 3 still fail: they need interrupt hijacking (IH1).
- `blargg-mmc3.txt`, `screen/`: mmc3_test and mmc3_test_2 1-5 pass (6 fails as before, by design);
  mmc3_irq_tests screens byte-identical to `results/phase6/mmc3b/screen/`.
- `blargg-reset.txt`, `blargg-screen.txt`, `nestest.txt`, `dormann.txt`: unchanged.
- `certs.txt`: all 17 certificates VALID.
