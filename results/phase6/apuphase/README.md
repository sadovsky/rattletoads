# APU phase (AP1, supersedes RP11), 2026-12-20

The queue entry AP1 (`docs/review-queue.md`, a74fdfa) was pushed before the code, and the lead
approved it.

**Change.**
- RP11's emulator-named certificate line `dma_parity quicknes|mesen` is gone. verify-cert now rejects
  it with a message.
- In its place is a hardware-named power-on parameter, `apu_phase 0|1`. The CPU and APU power into one
  of two clock alignments (NESdev "DMA"), and one bit drives both things that depend on it:
  - the OAM DMA alignment (`dma_alt`);
  - the APU's odd cycle (`apu_odd`), which sets the $4017 write delay.
- In the spec, `bus_start_with ram phase cart` sets both fields from `phase`. In the code, `boot_with`
  does the same.
- Phase 0 is the old default, so certificates without the line mean what they did.
- `apu_phase` may be stated only together with a `ram` line, as before.

**Proof.** Proved at the first build (`build.txt`), with no handwritten proof lines. 4 mutants of
`boot_with` were refused (`core/mutants-ap1.txt`, `mutants.txt`):
- the phase ignored;
- the phase drives only the DMA;
- the phase drives only the APU;
- the phase inverted.

**Checks.**
- All 15 certificates VALID (`certs.txt`).
- blargg $6000 verdicts and the screen ROMs are unchanged from `results/phase6/oddframe/`.
- nestest 8,991/8,991; Dormann passes.

**Hollywood Squares** is reissued with `apu_phase 1` and is no longer provisional. `tamper.txt` shows
it INVALID in each of these cases:
- zero RAM;
- phase 0;
- the trace cut short;
- a mapper-5 header;
- one PRG bit changed.

**Open.** Whether the console Reset changes the phase is undetermined: NESdev says nothing. With Reset
(RS1), the phase is kept across a reset, as a stated choice.
