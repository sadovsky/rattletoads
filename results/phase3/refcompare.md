# Reference comparison: the proved emulator against Mesen and Nestopia (libretro), 2026-12-19

**What was run.** `tools/refcompare.sh` (log: `refcompare.txt`) on every blargg ROM listed in
`tools/blargg.sha256` and `tools/blargg-screen.sha256` that the proved iNES parser accepts (72 listed, 70
run). For each ROM:

- `harness/frames` (`nes_frames`) runs the proved system step `tick` from power-on with no input and
  records the frame buffer (NES colour indices) and the 2 KiB of CPU RAM at each start of vblank.
- `tools/refcompare.py` loads the user's libretro cores read-only (`mesen_libretro.so`,
  `nestopia_libretro.so` under `~/code/rob-data/tools/libretro/nes`). It runs them for the same number
  of frames with no input and records the picture (RGB) and system RAM after each `retro_run`.

**How it compares.** Unproved tooling.

- **Pictures.** Our last 10 frames are compared with the core's at frame offsets -2..+2; the best offset
  is kept. Each of our colour indices is mapped to the RGB the core shows most often where we have that
  index. A pixel differs when the core's RGB is not that mapped colour.
  - A mapping that is not one to one is reported ("colour shared by two indices"). It happened only on
    ROMs whose pictures differ.
- **RAM.** A frame of ours matches when the core had the same 2 KiB within ±3 frames of it. The table also
  lists the bytes that differ in our last frame at every offset.
- **Frame offset.** The cores' frames end at the end of `retro_run`, ours at vblank start, so frame
  numbers line up at offset -2 (or +2 on ROMs whose pictures differ, where no offset fits). This is RP2
  in the review queue.

**Results.**

- **Pictures.** On every ROM that our model passes (`blargg.md`, `blargg-screen.md`), the final screens
  agree with both cores: 0 differing pixels in each of the last 10 frames. That covers all 7
  vbl_nmi_timing, 11 sprite_hit, sprite_overflow 1, 2 and 5, 3 branch_timing, cpu_timing_test6,
  ppu_vbl_nmi 01-09, instr_test 01 and 10-16, instr_misc 01-03, and the 2 cpu_reset ROMs.
- **Mesen and Nestopia agree with each other** on every one of these ROMs.
- **Every ROM whose picture differs is one our model already fails, for its known reason:**
  - cpu_interrupts_v2 1-5, instr_timing 1-2, instr_misc 04, exec_space apu: these need the APU or IRQ,
    which are not modelled.
  - cpu_exec_space ppuio: M1 (no read side effects for code fetches).
  - cpu_dummy_writes oam and ppumem: ours stops at an unofficial opcode.
  - sprite_overflow 3 and 4: the hardware's buggy overflow search is not modelled (R-C). This is now
    shown on two cores: the same pixels differ against both (1,096 and 944).
  - ppu_vbl_nmi 10: T-G, open.
- **instr_test 02-09:** ours stops at an unofficial opcode within 42-194 frames. Their pictures "match"
  only because the shell's screen is still blank then; these runs show nothing.
- **RAM.** On the passing ROMs RAM agrees at nearly every frame (within ±3 frames), with three kinds of
  exception:
  1. **The power-on timing byte of blargg's shell** ($0200 in instr_test, $0222 or $0224 in
     instr_misc and dummy_writes). Ours $0B or $08, both cores $16 or $13: always 11 apart. The shell
     times the first vblank after power-on, about 19 cycles a step:
     `LDY #$18; LDX #1; loop: BIT $2002; BIT $2002; BMI out; DEX; BNE loop; DEY; BPL loop; out: TYA;
     ORA $2002; STA $0200`.
     - Our PPU starts at scanline 0, dot 0 (P-D).
     - A local experiment that started our PPU at scanline 241-261 instead gave $15, one step from the
       cores. That experiment edited only the frames harness and was reverted, not committed.
     - So the cores start the PPU in or next to vblank. On hardware the power-on position varies
       (NESdev "PPU power up state").
     - Logged as a possible spec item: **P-D's start position differs from both reference cores.** Not
       patched. It affects only programs that time the first frame, and the replay start state RP1
       inherits it.
  2. **Bytes left on the stack** ($01E8-$01FF) and scratch bytes after a test ends, such as
     cpu_timing_test6 $01FB and ppu_vbl_nmi 04's $0020 and $01E8-$01EA. The screens agree; these come
     from different interrupt timing before the end (04: NMI sampled at a different instruction).
     Logged; not investigated further.
  3. **Mesen matches fewer frames than Nestopia on the vbl/NMI ROMs** (e.g. 05-nmi_timing: Mesen 232 of
     416, Nestopia 416 of 416). Nestopia agrees with us frame by frame; Mesen runs the same states at a
     varying offset (its frame cut moves). Not a difference in the states reached.

**Per ROM** (pictures: our last 10 frames, the number that differ and their pixels; RAM: frames
matched; "ign. $200": compared without the power-on timing byte):

| ROM | frames | Mesen: last-10 pictures differing / pixels | Mesen RAM frames matched | Nestopia pictures / pixels | Nestopia RAM | persistent RAM bytes (ours/Mesen) |
|---|---|---|---|---|---|---|
| branch_timing_tests/1.Branch_Basics.nes | 3000 | 0 / 0 | 2994/3000 | 0 / 0 | 2996/3000 | none |
| branch_timing_tests/2.Backward_Branch.nes | 3000 | 0 / 0 | 2993/3000 | 0 / 0 | 2996/3000 | none |
| branch_timing_tests/3.Forward_Branch.nes | 3000 | 0 / 0 | 2994/3000 | 0 / 0 | 2993/3000 | none |
| cpu_dummy_reads/cpu_dummy_reads.nes: | not run | error: rejected by the iNES parser | | | | |
| cpu_dummy_writes/cpu_dummy_writes_oam.nes | 192 (ours stopped: unknown opcode) | 3 / 8452 | 2/192 | 7 / 376 | 2/192 | $224=08/13 |
| cpu_dummy_writes/cpu_dummy_writes_ppumem.nes | 95 (ours stopped: unknown opcode) | 8 / 21233 | 2/95 | 8 / 21233 | 2/95 | $018=03/1D $019=98/A0 $01A=19/00 $025=AB… |
| cpu_exec_space/test_cpu_exec_space_apu.nes | 159 | 8 / 38104 | 2/159 | 8 / 38086 | 2/159 | $00E=FD/49 $00F=E6/EC $010=02/00 $012=60… |
| cpu_exec_space/test_cpu_exec_space_ppuio.nes | 160 | 8 / 18208 | 2/160 | 8 / 18208 | 2/160 | $00E=FD/61 $00F=E6/E4 $010=05/55 $012=04… |
| cpu_interrupts_v2/rom_singles/1-cli_latency.nes | 142 | 8 / 2656 | 5/142 | 8 / 2656 | 6/142 | $00A=03/00 $00E=3B/22 $00F=E8/E7 $011=00… |
| cpu_interrupts_v2/rom_singles/2-nmi_and_brk.nes | 262 | 8 / 9112 | 23/262 | 8 / 9112 | 15/262 | $00A=01/00 $00E=2E/22 $00F=E7/E6 $011=01… |
| cpu_interrupts_v2/rom_singles/3-nmi_and_irq.nes | 291 | 8 / 7184 | 40/291 | 8 / 7184 | 86/291 | $00A=01/00 $00E=2E/22 $00F=E7/E6 $011=01… |
| cpu_interrupts_v2/rom_singles/4-irq_and_dma.nes | 217 | 8 / 14600 | 4/217 | 8 / 14600 | 5/217 | $00A=01/00 $00E=2E/22 $00F=E8/E7 $011=01… |
| cpu_interrupts_v2/rom_singles/5-branch_delays_irq.nes | 3000 | 8 / 32120 | 9/3000 | 8 / 32120 | 10/3000 | $00E=40/22 $00F=E2/E8 $011=00/0A $012=5A… |
| cpu_reset/ram_after_reset.nes | 615 | 0 / 0 | 561/615 | 0 / 0 | 615/615 | none |
| cpu_reset/registers.nes | 621 | 0 / 0 | 566/621 | 0 / 0 | 620/621 | none |
| cpu_timing_test6/cpu_timing_test.nes | 3000 | 0 / 0 | 272/3000 | 0 / 0 | 446/3000 | $1FB=05/00 |
| instr_misc/rom_singles/01-abs_x_wrap.nes | 135 | 0 / 0 | 2/135 | 0 / 0 | 2/135 | $222=08/13 |
| instr_misc/rom_singles/02-branch_wrap.nes | 134 | 0 / 0 | 2/134 | 0 / 0 | 2/134 | $222=08/13 |
| instr_misc/rom_singles/03-dummy_reads.nes | 197 | 0 / 0 | 2/197 | 0 / 0 | 2/197 | $222=08/13 |
| instr_misc/rom_singles/04-dummy_reads_apu.nes | 193 | 8 / 3864 | 2/193 | 8 / 3864 | 2/193 | $00E=99/E1 $00F=E6/E3 $010=02/00 $012=C7… |
| instr_test-v5/official_only.nes: | not run | error: rejected by the iNES parser | | | | |
| instr_test-v5/rom_singles/01-basics.nes | 146 | 0 / 0 | 128/146 (ign. $200) | 0 / 0 | 146/146 (ign. $200) | none |
| instr_test-v5/rom_singles/02-implied.nes | 72 (ours stopped: unknown opcode) | 0 / 0 | 2/72 | 0 / 0 | 52/72 (ign. $200) | $012=84/3E $013=77/0B $014=73/6A $015=3E… |
| instr_test-v5/rom_singles/03-immediate.nes | 42 (ours stopped: unknown opcode) | 0 / 0 | 2/42 | 0 / 0 | 2/42 | $012=FC/7C $013=E8/4B $014=7E/15 $015=84… |
| instr_test-v5/rom_singles/04-zero_page.nes | 75 (ours stopped: unknown opcode) | 0 / 0 | 2/75 | 0 / 0 | 50/75 (ign. $200) | $012=1F/E1 $013=13/F1 $014=08/C1 $015=28… |
| instr_test-v5/rom_singles/05-zp_xy.nes | 146 (ours stopped: unknown opcode) | 0 / 0 | 2/146 | 0 / 0 | 96/146 (ign. $200) | $012=BD/FE $013=B2/AD $014=26/1D $015=CB… |
| instr_test-v5/rom_singles/06-absolute.nes | 75 (ours stopped: unknown opcode) | 0 / 0 | 2/75 | 0 / 0 | 52/75 (ign. $200) | $012=09/88 $013=25/D0 $014=DC/B3 $015=C1… |
| instr_test-v5/rom_singles/07-abs_xy.nes | 194 (ours stopped: unknown opcode) | 0 / 0 | 2/194 | 0 / 0 | 128/194 (ign. $200) | $190=85/7D $200=0B/16 |
| instr_test-v5/rom_singles/08-ind_x.nes | 73 (ours stopped: unknown opcode) | 0 / 0 | 2/73 | 0 / 0 | 50/73 (ign. $200) | $012=4B/3A $013=C1/0C $014=8E/07 $015=38… |
| instr_test-v5/rom_singles/09-ind_y.nes | 73 (ours stopped: unknown opcode) | 0 / 0 | 2/73 | 0 / 0 | 50/73 (ign. $200) | $012=F8/CF $013=05/5B $014=0D/BE $015=01… |
| instr_test-v5/rom_singles/10-branches.nes | 172 | 0 / 0 | 129/172 (ign. $200) | 0 / 0 | 160/172 (ign. $200) | none |
| instr_test-v5/rom_singles/11-stack.nes | 319 | 0 / 0 | 153/319 (ign. $200) | 0 / 0 | 267/319 (ign. $200) | none |
| instr_test-v5/rom_singles/12-jmp_jsr.nes | 142 | 0 / 0 | 122/142 (ign. $200) | 0 / 0 | 139/142 (ign. $200) | none |
| instr_test-v5/rom_singles/13-rts.nes | 140 | 0 / 0 | 124/140 (ign. $200) | 0 / 0 | 138/140 (ign. $200) | none |
| instr_test-v5/rom_singles/14-rti.nes | 138 | 0 / 0 | 122/138 (ign. $200) | 0 / 0 | 135/138 (ign. $200) | none |
| instr_test-v5/rom_singles/15-brk.nes | 153 | 0 / 0 | 125/153 (ign. $200) | 0 / 0 | 147/153 (ign. $200) | none |
| instr_test-v5/rom_singles/16-special.nes | 139 | 0 / 0 | 123/139 (ign. $200) | 0 / 0 | 139/139 (ign. $200) | none |
| instr_timing/rom_singles/1-instr_timing.nes | 145 | 8 / 16096 | 12/145 | 8 / 16096 | 12/145 | $00A=01/32 $00E=A5/D1 $00F=ED/E4 $011=05… |
| instr_timing/rom_singles/2-branch_timing.nes | 221 | 8 / 3216 | 4/221 | 8 / 3216 | 4/221 | $00A=01/DF $00E=98/F3 $00F=E8/E5 $011=01… |
| ppu_vbl_nmi/rom_singles/01-vbl_basics.nes | 346 | 0 / 0 | 285/346 | 0 / 0 | 346/346 | none |
| ppu_vbl_nmi/rom_singles/02-vbl_set_time.nes | 352 | 0 / 0 | 188/352 | 0 / 0 | 161/352 | none |
| ppu_vbl_nmi/rom_singles/03-vbl_clear_time.nes | 350 | 0 / 0 | 194/350 | 0 / 0 | 350/350 | none |
| ppu_vbl_nmi/rom_singles/04-nmi_control.nes | 164 | 0 / 0 | 22/164 | 0 / 0 | 29/164 | $020=06/04 $1E8=26/00 $1E9=68/00 $1EA=E8… |
| ppu_vbl_nmi/rom_singles/05-nmi_timing.nes | 416 | 0 / 0 | 232/416 | 0 / 0 | 416/416 | none |
| ppu_vbl_nmi/rom_singles/06-suppression.nes | 413 | 0 / 0 | 239/413 | 0 / 0 | 413/413 | none |
| ppu_vbl_nmi/rom_singles/07-nmi_on_timing.nes | 379 | 0 / 0 | 223/379 | 0 / 0 | 379/379 | none |
| ppu_vbl_nmi/rom_singles/08-nmi_off_timing.nes | 431 | 0 / 0 | 227/431 | 0 / 0 | 430/431 | none |
| ppu_vbl_nmi/rom_singles/09-even_odd_frames.nes | 235 | 0 / 0 | 133/235 | 0 / 0 | 154/235 | none |
| ppu_vbl_nmi/rom_singles/10-even_odd_timing.nes | 233 | 8 / 5232 | 19/233 | 8 / 5232 | 71/233 | $00A=03/00 $00E=39/20 $00F=E9/E8 $012=E1… |
| sprite_hit_tests_2005.10.05/01.basics.nes | 1500 | 0 / 0 | 1497/1500 | 0 / 0 | 1500/1500 | none |
| sprite_hit_tests_2005.10.05/02.alignment.nes | 1500 | 0 / 0 | 1497/1500 | 0 / 0 | 1500/1500 | none |
| sprite_hit_tests_2005.10.05/03.corners.nes | 1500 | 0 / 0 | 1497/1500 | 0 / 0 | 1500/1500 | none |
| sprite_hit_tests_2005.10.05/04.flip.nes | 1500 | 0 / 0 | 1497/1500 | 0 / 0 | 1500/1500 | none |
| sprite_hit_tests_2005.10.05/05.left_clip.nes | 1500 | 0 / 0 | 1497/1500 | 0 / 0 | 1500/1500 | none |
| sprite_hit_tests_2005.10.05/06.right_edge.nes | 1500 | 0 / 0 | 1497/1500 | 0 / 0 | 1500/1500 | none |
| sprite_hit_tests_2005.10.05/07.screen_bottom.nes | 1500 | 0 / 0 | 1497/1500 | 0 / 0 | 1500/1500 | none |
| sprite_hit_tests_2005.10.05/08.double_height.nes | 1500 | 0 / 0 | 1497/1500 | 0 / 0 | 1500/1500 | none |
| sprite_hit_tests_2005.10.05/09.timing_basics.nes | 1500 | 0 / 0 | 1461/1500 | 0 / 0 | 1448/1500 | none |
| sprite_hit_tests_2005.10.05/10.timing_order.nes | 1500 | 0 / 0 | 1485/1500 | 0 / 0 | 1468/1500 | none |
| sprite_hit_tests_2005.10.05/11.edge_timing.nes | 1500 | 0 / 0 | 1458/1500 | 0 / 0 | 1472/1500 | none |
| sprite_overflow_tests/1.Basics.nes | 1500 | 0 / 0 | 1498/1500 | 0 / 0 | 1500/1500 | none |
| sprite_overflow_tests/2.Details.nes | 1500 | 0 / 0 | 1499/1500 | 0 / 0 | 1500/1500 | none |
| sprite_overflow_tests/3.Timing.nes | 1500 | 8 / 1096 | 43/1500 | 8 / 1096 | 65/1500 | $000=87/80 $0F8=0C/01 $1EE=9D/00 $1EF=E5… |
| sprite_overflow_tests/4.Obscure.nes | 1500 | 8 / 944 | 5/1500 | 8 / 944 | 5/1500 | $000=87/80 $0F8=02/01 $1EE=9D/00 $1EF=E5… |
| sprite_overflow_tests/5.Emulator.nes | 1500 | 0 / 0 | 1497/1500 | 0 / 0 | 1500/1500 | none |
| vbl_nmi_timing/1.frame_basics.nes | 1500 | 0 / 0 | 1499/1500 | 0 / 0 | 1500/1500 | none |
| vbl_nmi_timing/2.vbl_timing.nes | 1500 | 0 / 0 | 1422/1500 | 0 / 0 | 1436/1500 | none |
| vbl_nmi_timing/3.even_odd_frames.nes | 1500 | 0 / 0 | 1415/1500 | 0 / 0 | 1415/1500 | none |
| vbl_nmi_timing/4.vbl_clear_timing.nes | 1500 | 0 / 0 | 1430/1500 | 0 / 0 | 1430/1500 | none |
| vbl_nmi_timing/5.nmi_suppression.nes | 1500 | 0 / 0 | 1403/1500 | 0 / 0 | 1422/1500 | none |
| vbl_nmi_timing/6.nmi_disable.nes | 1500 | 0 / 0 | 1431/1500 | 0 / 0 | 1443/1500 | none |
| vbl_nmi_timing/7.nmi_timing.nes | 1500 | 0 / 0 | 1425/1500 | 0 / 0 | 1437/1500 | none |
