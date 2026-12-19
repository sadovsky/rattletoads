#!/usr/bin/env python3
"""Renders spec/opcodes.csv as the decode table of spec/specs/Decode.antt, and the opcode match of
core/src/step.rt, for the mnemonics that the spec defines so far.

  python3 tools/gen_decode.py          # rewrites both generated blocks
  python3 tools/gen_decode.py --check  # exits 1 if either differs from the table

The spec's table is data taken from opcodes.csv; the implementation's match is checked against it by
the proof, not by this script.
"""
import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TABLE = ROOT / "spec" / "opcodes.csv"
SPEC = ROOT / "spec" / "specs" / "Decode.antt"
IMPL = ROOT / "core" / "src" / "step.rt"

# The mnemonics that the spec defines, and the modes that the CSV names.
SUPPORTED = {"LDA", "LDX", "LDY", "TAX", "TAY", "TXA", "TYA", "TSX", "TXS", "STA", "STX", "STY", "ADC", "SBC", "CMP", "CPX", "CPY", "AND", "ORA", "EOR", "BIT",
             "ASL", "LSR", "ROL", "ROR", "INC", "DEC", "INX", "INY", "DEX", "DEY"}
MODES = {"imm": "immediate", "zp": "zero_page", "zpx": "zero_page_x", "zpy": "zero_page_y",
         "abs": "absolute", "abx": "absolute_x", "aby": "absolute_y", "izx": "indirect_x",
         "izy": "indirect_y"}
BEGIN, END = "-- BEGIN GENERATED", "-- END GENERATED"
RBEGIN, REND = "// BEGIN GENERATED", "// END GENERATED"


def rows():
    table = {}
    for row in csv.DictReader(TABLE.open()):
        if row["mnemonic"] in SUPPORTED:
            table[int(row["opcode"], 16)] = (row["mnemonic"], row["mode"])
    return table


def spec_entry(entry):
    if entry is None:
        return "None"
    mnemonic, mode = entry
    if mode == "imp":
        return f"Some {mnemonic}"
    if mode == "acc":
        return f"Some {mnemonic}_A"
    return f"Some ({mnemonic} {MODES[mode]})"


def spec_block(table):
    lines = [BEGIN + " by tools/gen_decode.py from spec/opcodes.csv. Row k holds opcodes 16k to 16k+15.",
             "abbrev pub table : List (Option Instruction)",
             "table = ["]
    for high in range(16):
        entries = [spec_entry(table.get(16 * high + low)) for low in range(16)]
        sep = "," if high < 15 else ""
        lines.append(f"  {', '.join(entries)}{sep} -- {16 * high:02X}")
    lines += ["  ]", END]
    return "\n".join(lines)


def impl_block(table):
    lines = [RBEGIN + " by tools/gen_decode.py from spec/opcodes.csv."]
    for op in range(256):
        entry = table.get(op)
        if entry is None:
            lines.append(f"        0x{op:02X} => return false,")
        else:
            mnemonic, mode = entry
            name = mnemonic.lower() + ("" if mode == "imp" else "_" + mode)
            arguments = "cpu" if mode in ("imp", "acc") else "cpu, memory"
            lines.append(f"        0x{op:02X} => {{ {name}({arguments}); return true; }}")
    lines.append("        " + REND)
    return "\n".join(lines)


def splice(path, begin, end, block, indent=""):
    text = path.read_text()
    start = text.index(begin)
    stop = text.index(end, start) + len(end)
    line_start = text.rfind("\n", 0, start) + 1
    return text[:line_start] + indent + block.lstrip() + text[stop:]


def main():
    table = rows()
    new_spec = splice(SPEC, BEGIN, END, spec_block(table))
    new_impl = splice(IMPL, RBEGIN, REND, impl_block(table), "        ")
    if "--check" in sys.argv:
        stale = [p.name for p, t in ((SPEC, new_spec), (IMPL, new_impl)) if p.read_text() != t]
        if stale:
            print("out of date:", ", ".join(stale))
            sys.exit(1)
        print(f"{len(table)} opcodes decoded, both blocks up to date")
        return
    SPEC.write_text(new_spec)
    IMPL.write_text(new_impl)
    print(f"{len(table)} opcodes decoded")


main()
