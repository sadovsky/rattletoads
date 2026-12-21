#!/usr/bin/env bash
# Checks a replay certificate: the SHA-256 of the ROM and of the pads file (here, unproved), then the
# replay itself with the proved verifier (bazel-bin/harness/replay/nes_replay, core/src/replay.rt).
#   tools/verify-cert.sh CERT
# CERT lines: `rom FILE`, `sha256 HEX`, `pads FILE`, `pads_sha256 HEX`, `frames N`, `address HEX`,
# `value HEX`, and optionally `pads2 FILE` and `pads2_sha256 HEX` (controller 2, RP9) and `ram FILE` and
# `ram_sha256 HEX` (stated power-on RAM, 2,048 bytes, RP10: checked by `verify_ram`) and, with `ram`, `apu_phase 0|1` (stated CPU/APU power-on alignment, AP1, superseding RP11: checked by `verify_with`; the phase is the APU's half-cycle bit at the first instruction, which OAM DMA's alignment follows, DA1; absent means 0), and `resets F1,F2,...` (RS1: the console Reset pressed at the start of those frames, before their first instruction; absent means none); `#` starts a comment; FILE paths are relative to CERT's folder. Prints VALID or INVALID.
set -euo pipefail
cert=$1
dir=$(dirname "$cert")
field() { awk -v k="$1" '$1 == k { print $2 }' "$cert"; }
rom=$dir/$(field rom); pads=$dir/$(field pads)
wants=("$(field sha256) $rom" "$(field pads_sha256) $pads")
extra=()
if [ -n "$(field ram)" ]; then
  ram=$dir/$(field ram); wants+=("$(field ram_sha256) $ram"); extra=(ram "$ram")
  echo "stated power-on RAM: $(field ram) sha256 $(field ram_sha256)"
  if [ -n "$(field apu_phase)" ]; then
    case "$(field apu_phase)" in 0|1) ;; *) echo "INVALID: apu_phase must be 0 or 1"; exit 1;; esac
    extra+=("phase$(field apu_phase)"); echo "stated APU phase: $(field apu_phase)"
  fi
elif [ -n "$(field apu_phase)" ]; then
  echo "INVALID: apu_phase needs a ram line (AP1)"; exit 1
fi
if [ -n "$(field dma_parity)" ]; then
  echo "INVALID: dma_parity is no longer a certificate line (RP11 was superseded by AP1: use apu_phase)"; exit 1
fi
if [ -n "$(field pads2)" ]; then
  pads2=$dir/$(field pads2); wants+=("$(field pads2_sha256) $pads2"); extra+=("$pads2")
fi
if [ -n "$(field resets)" ]; then
  case "$(field resets)" in *[!0-9,]*|,*|*,|*,,*) echo "INVALID: resets must be frame numbers separated by commas"; exit 1;; esac
  extra+=(resets "$(field resets)"); echo "console Reset pressed at the start of frames: $(field resets)"
fi
for want in "${wants[@]}"; do
  set -- $want
  got=$(sha256sum "$2" | cut -d' ' -f1)
  if [ "$got" != "$1" ]; then echo "INVALID: SHA-256 of $2 is $got, the certificate says $1"; exit 1; fi
done
cd "$(dirname "$0")/.."
bazel build --jobs="${JOBS:-4}" //harness/replay:nes_replay >/dev/null 2>&1
cd - >/dev/null
exec "$(dirname "$0")/../bazel-bin/harness/replay/nes_replay" "$rom" "$pads" "$(field frames)" "$(field address)" "$(field value)" "${extra[@]}"
