# IH1: interrupt hijacking (2026-12-20)

Queue entry IH1 (documented hardware, approved by the lead). NESdev "CPU interrupts": an NMI
asserted during the first four ticks of BRK, or of the IRQ sequence, makes it fetch the NMI vector;
the interrupt sequences do not poll for interrupts. Spec: `Timing.antt` (`hijack_cycles`, `hijacks`,
`after_hijack`, `before_access`, `tick`, `irq_vectored`, `with_irq`), `Stack.antt` (`brk_nmi`). Code:
`timing.rt` (`take_nmi`, `hijack_cycles`, `advance_hijack`, `advance_before`, `tick`, `with_irq`),
`stack.rt` (`brk_nmi`, `irq_through`).

- `build.txt`: proved.
- `mutants.txt`: 13 of 13 refused (`core/mutants-ih1.txt` 11, `core/mutants-ih1-stack.txt` 2).
- `blargg.txt`: cpu_interrupts_v2 2-nmi_and_brk and 3-nmi_and_irq now pass, so 1-5 all pass (46 of
  57 pass); nothing else changed.
- `blargg-extra.txt` (mmc3_test, mmc3_test_2, apu_reset), `blargg-screen.txt`, `nestest.txt`,
  `dormann.txt`: unchanged.
- `certs.txt`: all 17 certificates VALID.
