#!/usr/bin/env bash
# Checks a replay certificate: the SHA-256 of the ROM and of the pads file (here, unproved), then the
# replay itself with the proved verifier (bazel-bin/harness/replay/nes_replay, core/src/replay.rt).
#   tools/verify-cert.sh CERT
# CERT lines: `rom FILE`, `sha256 HEX`, `pads FILE`, `pads_sha256 HEX`, `frames N`, `address HEX`,
# `value HEX`, and optionally `pads2 FILE` and `pads2_sha256 HEX` (controller 2, RP9) and `ram FILE` and
# `ram_sha256 HEX` (stated power-on RAM, 2,048 bytes, RP10: checked by `verify_ram`) and, with `ram`, `apu_phase 0|1` (stated CPU/APU power-on alignment, AP1, superseding RP11: checked by `verify_with`; phase 1 flips the OAM DMA alignment and the APU's odd cycle together; absent means 0), and `profile documented|mesen-2.1.1` (PR1-PR5: a named profile, checked by `verify_full`; the verdict then reads "VALID under profile X"); `#` starts a comment; FILE paths are relative to CERT's folder. Prints VALID or INVALID.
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
for want in "${wants[@]}"; do
  set -- $want
  got=$(sha256sum "$2" | cut -d' ' -f1)
  if [ "$got" != "$1" ]; then echo "INVALID: SHA-256 of $2 is $got, the certificate says $1"; exit 1; fi
done
profile=$(field profile)
if [ -n "$profile" ]; then
  case "$profile" in documented|mesen-2.1.1) ;; *) echo "INVALID: profile must be documented or mesen-2.1.1 (PR5)"; exit 1;; esac
  echo "stated profile: $profile"
  r=zero; [ -n "$(field ram)" ] && r=$ram
  extra=(full "$r" "phase$(field apu_phase)")
  [ -z "$(field apu_phase)" ] && extra=(full "$r" phase0)
  extra+=("$profile")
  [ -n "$(field pads2)" ] && extra+=("$pads2")
fi
cd "$(dirname "$0")/.."
bazel build --jobs="${JOBS:-4}" //harness/replay:nes_replay >/dev/null 2>&1
cd - >/dev/null
exec "$(dirname "$0")/../bazel-bin/harness/replay/nes_replay" "$rom" "$pads" "$(field frames)" "$(field address)" "$(field value)" "${extra[@]}"
