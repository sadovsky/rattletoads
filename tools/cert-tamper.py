#!/usr/bin/env python3
"""Runs a certificate and its standard tampered variants through the proved verifier (nes_replay) and
prints each command and its verdict. Unproved tooling; the verdicts come from the proved binary.

    python3 -I tools/cert-tamper.py CERT [--earliest]

Variants: the certificate as given (expect VALID, after the SHA-256 checks of tools/verify-cert.sh);
one frame fewer (INVALID unless the predicate held earlier; --earliest searches for the first frame
count at which it holds, by bisection, and reports it); the wrong value (value + 1); the trace with
its first non-zero pad byte and every later byte of that run of presses cleared; the trace cut at half
its length; with a controller 2 trace (`pads2`), that trace set to all zero; with Reset presses (`resets`), the presses removed, each moved one frame later and earlier, and one extra press added; the header's mapper changed to 5 (MMC5; parse rejects it); one PRG byte changed (the SHA-256
check refuses it, and the verifier is run on it too). Temporary files go to a scratch folder.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "bazel-bin/harness/replay/nes_replay")


def fields(cert):
    out = {}
    for line in open(cert):
        line = line.split("#", 1)[0].split()
        if len(line) == 2:
            out[line[0]] = line[1]
    return out


P2ONLY = []
RS = []         # the ["resets", LIST] words, when the certificate presses Reset (RS1)
PADS2 = []      # extra words for nes_replay: ["ram", image] (RP10) and/or [controller 2 trace] (RP9)


def run(label, rom, pads, frames, address, value, pads2=None, resets_override=None):
    if resets_override is not None:
        extra = [w for w in PADS2 if w not in RS] + (["resets", resets_override] if resets_override else [])
    elif pads2 is None:
        extra = PADS2
    else:
        extra = [w for w in PADS2 if w not in P2ONLY] + [pads2] + RS
    r = subprocess.run([BIN, rom, pads, str(frames), address, value] + extra, capture_output=True, text=True)
    verdict = (r.stdout.strip() or r.stderr.strip()).splitlines()[-1]
    print(f"$ nes_replay {os.path.basename(rom)} {os.path.basename(pads)} {frames} {address} {value}"
          + "".join(f" {os.path.basename(x)}" for x in extra) + (f"   ({label})" if label else ""))
    print(verdict)
    return verdict == "VALID"


def main():
    cert = sys.argv[1]
    f = fields(cert)
    d = os.path.dirname(cert)
    rom, pads = os.path.join(d, f["rom"]), os.path.join(d, f["pads"])
    n, a, v = int(f["frames"]), f["address"], f["value"]
    if "ram" in f:
        PADS2.extend(["ram", os.path.join(d, f["ram"])])
        if "apu_phase" in f:
            PADS2.append("phase" + f["apu_phase"])
    if "pads2" in f:
        PADS2.append(os.path.join(d, f["pads2"]))
        P2ONLY.append(PADS2[-1])
    resets = [int(x) for x in f["resets"].split(",")] if "resets" in f else []
    if resets:
        RS.extend(["resets", f["resets"]])
        PADS2.extend(RS)
        P2ONLY.extend(RS)
    r = subprocess.run([os.path.join(ROOT, "tools/verify-cert.sh"), cert], capture_output=True, text=True)
    print(f"$ tools/verify-cert.sh {os.path.relpath(cert, ROOT)}\n{r.stdout.strip()}\nexit {r.returncode}")
    run("one frame fewer", rom, pads, n - 1, a, v)
    if "--earliest" in sys.argv:
        lo, hi = 0, n                       # predicate false at lo (assumed), true at hi
        while hi - lo > 1:
            mid = (lo + hi) // 2
            ok = subprocess.run([BIN, rom, pads, str(mid), a, v] + PADS2, capture_output=True, text=True).stdout.strip() == "VALID"
            lo, hi = (lo, mid) if ok else (mid, hi)
        print(f"earliest frame count found by bisection (assumes the predicate stays true once true): {hi}")
    run("wrong value", rom, pads, n, a, f"{(int(v, 16) + 1) % 256:02X}")
    tmp = tempfile.mkdtemp(prefix="tamper-", dir=os.environ.get("TMPDIR"))
    data = bytearray(open(pads, "rb").read())
    k = next(i for i, b in enumerate(data) if b)
    j = k
    while j < len(data) and data[j] == data[k]:
        data[j] = 0
        j += 1
    p2 = os.path.join(tmp, "drop.pads"); open(p2, "wb").write(data)
    run(f"first press cleared, frames {k}-{j - 1}", rom, p2, n, a, v)
    if "ram" in f:
        zr = os.path.join(tmp, "zero.ram"); open(zr, "wb").write(bytes(2048))
        par = ["phase" + f["apu_phase"]] if "apu_phase" in f else []
        r = subprocess.run([BIN, rom, pads, str(n), a, v, "ram", zr] + par + P2ONLY, capture_output=True, text=True)
        print(f"$ nes_replay ... ram zero.ram   (power-on RAM all zero instead of the stated image)\n{r.stdout.strip()}")
        other = "phase0" if f.get("apu_phase", "0") == "1" else "phase1"
        r = subprocess.run([BIN, rom, pads, str(n), a, v, "ram", os.path.join(d, f["ram"]), other] + P2ONLY, capture_output=True, text=True)
        print(f"$ nes_replay ... ram {f['ram']} {other}   (the other APU phase, AP1)\n{r.stdout.strip()}")
    if resets:
        run("Reset presses removed", rom, pads, n, a, v, resets_override="")
        moved = ",".join(str(r + 1) for r in resets)
        run(f"each Reset one frame later ({moved})", rom, pads, n, a, v, resets_override=moved)
        early = ",".join(str(r - 1) for r in resets if r > 0)
        run(f"each Reset one frame earlier ({early})", rom, pads, n, a, v, resets_override=early)
        added = ",".join(str(x) for x in sorted(set(resets + [resets[-1] + 30])))
        run(f"an extra Reset 30 frames after the last ({added})", rom, pads, n, a, v, resets_override=added)
    if "pads2" in f:
        z = os.path.join(tmp, "blank2.pads"); open(z, "wb").write(bytes(len(open(os.path.join(d, f["pads2"]), "rb").read())))
        run("controller 2 trace all zero", rom, pads, n, a, v, pads2=z)
    p3 = os.path.join(tmp, "short.pads"); open(p3, "wb").write(open(pads, "rb").read()[: len(data) // 2])
    run(f"trace cut at {len(data) // 2} frames", rom, p3, n, a, v)
    img = bytearray(open(rom, "rb").read())
    m = bytearray(img); m[6] = (m[6] & 0x0F) | 0x50; m[7] = m[7] & 0x0F
    r2 = os.path.join(tmp, "mapper5.nes"); open(r2, "wb").write(m)
    run("header says mapper 5: rejected by parse", r2, pads, n, a, v)
    b = bytearray(img); b[16 + 0x100] ^= 1
    r3 = os.path.join(tmp, os.path.basename(rom)); open(r3, "wb").write(b)
    c3 = os.path.join(tmp, "bit.cert")      # names the changed copy; the ROM is checked first
    with open(c3, "w") as out:
        for line in open(cert):
            w = line.split()
            out.write(f"rom {os.path.basename(rom)}\n" if w and w[0] == "rom" else line)
    r = subprocess.run([os.path.join(ROOT, "tools/verify-cert.sh"), c3], capture_output=True, text=True)
    print(f"$ tools/verify-cert.sh (copy with one PRG bit changed)\n{r.stdout.strip()}\nexit {r.returncode}")
    run("same ROM copy, verifier only", r3, pads, n, a, v)


main()
