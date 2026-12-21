# Ten certificates from the goal check (2026-12-21)

- `certs.txt`: all ten VALID (`tools/verify-cert.sh`), on main at 57e9b17's code.
- `goal-byte-first.txt` (script `goal-byte-first.py`): the goal byte holds after no earlier frame of
  each replay, by scanning the RAM after every frame. This is unproved tooling; the certificate itself
  claims only the byte at its frame count.
- The ending pictures were rendered from the model and checked by eye.
- `*-tamper.txt` (`tools/cert-tamper.py --earliest`): every variant is INVALID except these.
  - The changed-PRG-bit copy, when given to the verifier alone, can stay VALID: the replay never uses
    that bit. `verify-cert.sh` refuses the copy by its SHA-256.
  - Destination Earthstar with controller 1 cut at half length: controller 1 only presses Start, at
    frame 547, so the cut removes no press. With controller 2 blanked it is INVALID.
- Championship Pool: every variant INVALID except the unused PRG bit, earliest frame 17,327.
