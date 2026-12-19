# Phase 3 failed attempts

Times are approximate where marked: these attempts came within a few minutes of each other and were
not stamped when they happened. The increment ran from 12:56:53 to about 13:07 UTC.

| # | Time (UTC) | Target | Result | Cause and fix |
|---|---|---|---|---|
| 1 | about 12:59 (not logged) | //core:nes_test | compile error | The test helper still built `Bus` with Phase 2's `ppu: [u8; 8]` and `ppu_status`; now uses `ppu_power_on()` with vblank set. |
| 2 | about 13:00 (not logged) | //core:nes (`register_read`) | open goal `overflow_add` | The palette byte plus the latch's bits 7-6 could exceed 255, since nothing says the `u8` array holds 6-bit entries. The spec now reads the palette byte mod 64 (writes already store mod 64, so the meaning is the same); spec comment and review line P15 say "6 bits". |
| 3 | about 13:02 (not logged) | //core:nes_test `ppu_registers` | test failed | My expected $2002 value forgot the latch's bits 4-0 (the $2006 write had set the latch to $3F): $9F, not $80. Test fixed; not a spec defect. |
| 4 | about 13:04 (not logged) | //harness/nes | compile error | `hex` takes a `u32` width; the new widths array was `usize`. |
