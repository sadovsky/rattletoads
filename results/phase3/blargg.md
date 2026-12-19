# blargg's test ROMs after Phase 3 increment 2 (2026-12-19)

Run with `tools/blargg.sh` (raw output: `blargg.txt`) on the proved system step `tick`: CPU,
PPU registers and timing, NMI, OAM DMA. Same ROM sources and rules as `results/phase2/blargg.md`; the
ten ppu_vbl_nmi singles are new (mapper 0, report through $6000; sums in `tools/blargg.sha256`).

**Summary:** 21 pass (12 from Phase 2, still passing, plus 9 of the 10 ppu_vbl_nmi). One timing test
fails, a possible model defect, logged and not patched. Everything else is unchanged in kind: it
needs dummy accesses, the APU, IRQs, BRK hijacking, unofficial opcodes or another mapper.

| ROM | Result | Why |
|---|---|---|
| instr_test-v5 01, 10-16; instr_misc 01-02; cpu_reset both | **passed** | as in Phase 2 |
| instr_test-v5 02-09 | official opcodes pass, then stop at the first unofficial | as in Phase 2 |
| ppu_vbl_nmi 01-vbl_basics, 02-vbl_set_time, 03-vbl_clear_time, 04-nmi_control, 05-nmi_timing, 06-suppression, 07-nmi_on_timing, 08-nmi_off_timing, 09-even_odd_frames | **passed** | Timing to a single PPU clock. 05, 06 and 08 passed only after the NMI lag (review queue T4), which is taken from these ROMs' own readme tables. |
| ppu_vbl_nmi 10-even_odd_timing | **failed #3** ("Clock is skipped too late, relative to enabling BG"); prints 08 07, expected 08 08 09 07 | **Possible spec defect** (T-G): the odd-frame skip is decided at the single dot (261, 339). On hardware, enabling BG one PPU clock apart gives the same result while disabling does not, which a single-dot check cannot give. Not patched: no documentation found that describes the hardware rule. |
| instr_misc 03-dummy_reads | failed #3 ("LDA abs,x") | Dummy read of indexed modes (T-A, M2); passes its $2002-mirroring check. |
| instr_misc 04-dummy_reads_apu | failed #2 | Dummy reads and $4015 (APU). |
| instr_timing 1, 2 | failed | Time with the APU length counter. |
| cpu_interrupts_v2 1-cli_latency, 3-nmi_and_irq, 4-irq_and_dma, 5-branch_delays_irq | failed / limit | Need APU IRQs (T-F). |
| cpu_interrupts_v2 2-nmi_and_brk | failed | The first rows match the table; the rows where NMI hijacks BRK do not (T-H). |
| cpu_exec_space apu / ppuio | failed #2 / #5 | Open bus in $4000-$40FF; RTS's dummy fetch. |
| cpu_dummy_writes oam, ppumem | stop at unofficial opcode $0F | Out of scope (unofficial opcodes). |
| official_only, cpu_dummy_reads, branch_timing_tests 1-3, cpu_timing_test6 | rejected | MMC1, CNROM, CHR RAM. |
