def g(prefix, names=None, exclude=()):
    return [r for r in sorted(v) if r.startswith(prefix) and (names is None or any(r.endswith(n) for n in names)) and not any(r.endswith(e) for e in exclude)]
ROWS = [
  ('Official instructions', g('instr_test-v5/', exclude=('03-immediate.nes', '07-abs_xy.nes'))),
  ('Unofficial instructions, unstable ones included', g('instr_test-v5/rom_singles/', ['03-immediate.nes', '07-abs_xy.nes']) + g('instr_misc/', ['04-dummy_reads_apu.nes']) + g('instr_timing/', ['1-instr_timing.nes'])),
  ('Page-crossing wrap', g('instr_misc/', ['01-abs_x_wrap.nes', '02-branch_wrap.nes'])),
  ('Instruction and branch timing', g('instr_timing/', ['2-branch_timing.nes']) + g('branch_timing_tests/') + g('cpu_timing_test6/')),
  ('Dummy reads', g('instr_misc/', ['03-dummy_reads.nes']) + g('cpu_dummy_reads/')),
  ('Dummy writes', g('cpu_dummy_writes/')),
  ('Code in I/O space, open bus', g('cpu_exec_space/')),
  ('Interrupt timing (NMI, IRQ, BRK, DMA)', g('cpu_interrupts_v2/')),
  ('CPU state at power-on and Reset', g('cpu_reset/')),
  ('Vblank flag and NMI timing', g('ppu_vbl_nmi/') + g('vbl_nmi_timing/')),
  ('Sprite 0 hit', g('sprite_hit_tests')),
  ('Sprite overflow (with its hardware bug)', g('sprite_overflow_tests/')),
  ('APU frame counter and length counters', g('apu_test/', exclude=('7-dmc_basics.nes', '8-dmc_rates.nes')) + g('blargg_apu_2005')),
  ('APU after Reset', g('apu_reset/')),
  ('DMC channel', g('apu_test/', ['7-dmc_basics.nes', '8-dmc_rates.nes'])),
  ('OAM and DMC DMA', g('sprdma_and_dmc_dma/') + g('dmc_dma_during_read4/', exclude=('double_2007_read.nes',))),
  ('Two $2007 reads on adjacent cycles', g('dmc_dma_during_read4/', ['double_2007_read.nes'])),
  ('MMC3 IRQ counter (rev B)', g('mmc3_test', exclude=('6-MMC3_alt.nes', '6-MMC6.nes'))),
  ('Other chips: MMC3 rev A, MMC6 (not held against anyone)', g('mmc3_test', ['6-MMC3_alt.nes', '6-MMC6.nes'])),
]
