#!/usr/bin/env bash
# Checks a replay certificate: the SHA-256 of the ROM and of the pads file (here, unproved), then the
# replay itself with the proved verifier (bazel-bin/harness/replay/nes_replay, core/src/replay.rt).
#   tools/verify-cert.sh CERT
# CERT lines: `rom FILE`, `sha256 HEX`, `pads FILE`, `pads_sha256 HEX`, `frames N`, `address HEX`,
# `value HEX`, and optionally `pads2 FILE` and `pads2_sha256 HEX` (controller 2, RP9) and `ram FILE` and
# `ram_sha256 HEX` (stated power-on RAM, 2,048 bytes, RP10: checked by `verify_ram`) and `timing quicknes|mesen` (stated timing profile, RP11/RP11b: checked by `verify_with`, with an all-zero RAM image if there is no `ram` line; absent means mesen); `#` starts a comment; FILE paths are relative to CERT's folder. Prints VALID or INVALID.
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
elif [ -n "$(field timing)" ]; then
  zero=$(mktemp); trap 'rm -f "$zero"' EXIT; head -c 2048 /dev/zero > "$zero"; extra=(ram "$zero")
  echo "power-on RAM: all zero (no ram line)"
fi
if [ -n "$(field timing)" ]; then
  case "$(field timing)" in quicknes|mesen) ;; *) echo "INVALID: timing must be quicknes or mesen"; exit 1;; esac
  extra+=("$(field timing)"); echo "stated timing profile: $(field timing)"
fi
if [ -n "$(field dma_parity)" ]; then echo "INVALID: dma_parity was replaced by timing (RP11b)"; exit 1; fi
if [ -n "$(field pads2)" ]; then
  pads2=$dir/$(field pads2); wants+=("$(field pads2_sha256) $pads2"); extra+=("$pads2")
fi
for want in "${wants[@]}"; do
  set -- $want
  got=$(sha256sum "$2" | cut -d' ' -f1)
  if [ "$got" != "$1" ]; then echo "INVALID: SHA-256 of $2 is $got, the certificate says $1"; exit 1; fi
done
cd "$(dirname "$0")/.."
bazel build --jobs="${JOBS:-4}" //harness/replay:nes_replay >/dev/null 2>&1
cd - >/dev/null
"$(dirname "$0")/../bazel-bin/harness/replay/nes_replay" "$rom" "$pads" "$(field frames)" "$(field address)" "$(field value)" "${extra[@]}"
