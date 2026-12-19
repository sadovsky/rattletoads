#!/usr/bin/env python3
"""A small two-pass 6502 assembler for the homebrew test game. Unproved tooling.

    python3 tools/asm6502.py SOURCE.s OUT.bin [--listing OUT.lst]

Opcodes come from spec/opcodes.csv (the 151 documented ones), so the assembler cannot emit an
instruction the spec does not define. Syntax, one statement per line, `;` starts a comment:

    NAME = expr              constant
    label:                   label (may share a line with a statement)
    .org expr                set the address (the output starts at the first .org)
    .byte expr, ...          bytes;  .word expr, ...  little-endian words
    .fill count, value       repeated byte
    LDA #expr | expr | expr,x | expr,y | (expr),y | (expr,x) | (expr) | a

Expressions are Python expressions over constants and labels, with $hex, %binary, <expr (low byte)
and >expr (high byte). An operand below $100 whose value is known in the first pass uses the zero-page
form when the instruction has one; otherwise the absolute form. Output: the bytes from the first
.org to the end, with gaps filled with $FF.
"""
import argparse
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OPS = {}
with open(os.path.join(HERE, "..", "spec", "opcodes.csv")) as f:
    for row in csv.DictReader(f):
        OPS[(row["mnemonic"], row["mode"])] = int(row["opcode"], 16)
SIZE = {"imp": 1, "acc": 1, "imm": 2, "zp": 2, "zpx": 2, "zpy": 2, "izx": 2, "izy": 2, "rel": 2,
        "abs": 3, "abx": 3, "aby": 3, "ind": 3}
BRANCHES = {m for (m, mode) in OPS if mode == "rel"}


def number(text):
    text = re.sub(r"\$([0-9A-Fa-f]+)", lambda m: str(int(m.group(1), 16)), text)
    text = re.sub(r"%([01]+)", lambda m: str(int(m.group(1), 2)), text)
    return text


def evaluate(expr, symbols, strict):
    expr = expr.strip()
    if expr.startswith("<"):
        v = evaluate(expr[1:], symbols, strict)
        return None if v is None else v & 0xFF
    if expr.startswith(">"):
        v = evaluate(expr[1:], symbols, strict)
        return None if v is None else (v >> 8) & 0xFF
    try:
        return int(eval(number(expr), {"__builtins__": {}}, dict(symbols)))
    except NameError:
        if strict:
            raise
        return None


def split_operand(operand):
    """(mode family, expression) for an operand string."""
    o = operand.strip()
    if o == "" or o.lower() == "a":
        return "none", None
    if o.startswith("#"):
        return "imm", o[1:]
    m = re.fullmatch(r"\((.*)\)\s*,\s*[yY]", o)
    if m:
        return "izy", m.group(1)
    m = re.fullmatch(r"\((.*)\s*,\s*[xX]\s*\)", o)
    if m:
        return "izx", m.group(1)
    m = re.fullmatch(r"\((.*)\)", o)
    if m:
        return "ind", m.group(1)
    m = re.fullmatch(r"(.*)\s*,\s*([xXyY])", o)
    if m:
        return "idx" + m.group(2).lower(), m.group(1)
    return "addr", o


def choose(mnemonic, family, value):
    has = lambda mode: (mnemonic, mode) in OPS
    if family == "none":
        return "acc" if has("acc") else "imp"
    if family in ("imm", "izy", "izx", "ind"):
        return family
    if mnemonic in BRANCHES:
        return "rel"
    small = value is not None and 0 <= value < 256
    if family == "addr":
        return "zp" if small and has("zp") else "abs"
    if family == "idxx":
        return "zpx" if small and has("zpx") else "abx"
    return "zpy" if small and has("zpy") else "aby"


def assemble(lines):
    symbols, sizes = {}, {}
    for strict in (False, True):
        pc, start, out = None, None, {}
        for number_, raw in enumerate(lines, 1):
            line = raw.split(";", 1)[0].rstrip()
            m = re.match(r"\s*([A-Za-z_][A-Za-z0-9_]*):", line)
            if m:
                symbols[m.group(1)] = pc
                line = line[m.end():]
            line = line.strip()
            if not line:
                continue
            m = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)", line)
            if m:
                symbols[m.group(1)] = evaluate(m.group(2), symbols, strict)
                continue
            word, _, rest = line.partition(" ")
            word = word.lower()
            try:
                if word == ".org":
                    pc = evaluate(rest, symbols, True)
                    start = pc if start is None else start
                elif word in (".byte", ".word"):
                    for e in rest.split(","):
                        v = evaluate(e, symbols, strict) or 0
                        if word == ".byte":
                            out[pc] = v & 0xFF
                            pc += 1
                        else:
                            out[pc], out[pc + 1] = v & 0xFF, (v >> 8) & 0xFF
                            pc += 2
                elif word == ".fill":
                    count, value = (evaluate(e, symbols, True) for e in rest.split(","))
                    for _ in range(count):
                        out[pc] = value & 0xFF
                        pc += 1
                else:
                    mnemonic = word.upper()
                    family, expr = split_operand(rest)
                    value = evaluate(expr, symbols, strict) if expr is not None else None
                    mode = sizes.get(number_) if strict else None
                    if mode is None:
                        mode = choose(mnemonic, family, value)
                        sizes[number_] = mode
                    if (mnemonic, mode) not in OPS:
                        raise ValueError("%s has no %s mode" % (mnemonic, mode))
                    out[pc] = OPS[(mnemonic, mode)]
                    v = value or 0
                    if mode == "rel":
                        offset = v - (pc + 2)
                        if strict and not -128 <= offset <= 127:
                            raise ValueError("branch out of range")
                        out[pc + 1] = offset & 0xFF
                    elif SIZE[mode] == 2:
                        if strict and not 0 <= v < 256:
                            raise ValueError("operand %d does not fit a byte" % v)
                        out[pc + 1] = v & 0xFF
                    elif SIZE[mode] == 3:
                        out[pc + 1], out[pc + 2] = v & 0xFF, (v >> 8) & 0xFF
                    pc += SIZE[mode]
            except Exception as e:
                raise SystemExit("line %d: %s: %s" % (number_, raw.strip(), e))
    end = max(out) + 1
    return start, bytes(out.get(a, 0xFF) for a in range(start, end)), symbols


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("source")
    ap.add_argument("out")
    ap.add_argument("--symbols", help="write NAME = $VALUE lines")
    a = ap.parse_args()
    start, data, symbols = assemble(open(a.source).read().splitlines())
    open(a.out, "wb").write(data)
    if a.symbols:
        with open(a.symbols, "w") as f:
            for k, v in sorted(symbols.items(), key=lambda kv: (kv[1] is None, kv[1] or 0)):
                f.write("%s = $%04X\n" % (k, v or 0))
    print("%d bytes from $%04X" % (len(data), start))


if __name__ == "__main__":
    sys.exit(main())
