#!/usr/bin/env python3
"""Renders spec/opcodes.csv (and the stable unofficial opcodes of spec/opcodes-unofficial.csv) as the decode table of spec/specs/Decode.antt, and the opcode match of
core/src/perform.rt, for the mnemonics that the spec defines so far.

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
UNOFFICIAL = ROOT / "spec" / "opcodes-unofficial.csv"
SPEC = ROOT / "spec" / "specs" / "Decode.antt"
IMPL = ROOT / "core" / "src" / "perform.rt"

# The mnemonics that the spec defines, and the modes that the CSV names.
SUPPORTED = {"LDA", "LDX", "LDY", "TAX", "TAY", "TXA", "TYA", "TSX", "TXS", "STA", "STX", "STY", "ADC", "SBC", "CMP", "CPX", "CPY", "AND", "ORA", "EOR", "BIT",
             "ASL", "LSR", "ROL", "ROR", "INC", "DEC", "INX", "INY", "DEX", "DEY",
             "CLC", "SEC", "CLI", "SEI", "CLV", "CLD", "SED", "NOP",
             "BPL", "BMI", "BVC", "BVS", "BCC", "BCS", "BNE", "BEQ", "JMP",
             "JSR", "RTS", "PHA", "PLA", "PHP", "PLP", "BRK", "RTI",
             # Unofficial (spec/specs/Unofficial.antt); a NOP with an operand is the spec's IGN.
             "LAX", "SAX", "IGN", "SLO", "RLA", "SRE", "RRA", "DCP", "ISB", "ANC", "ALR", "ARR", "AXS",
             # The unstable ones (UA1-UA6).
             "SHY", "SHX", "SHA", "SHS", "LAS", "ANE", "LXA"}
# How each kind of instruction calls its bus-cycle body (core/src/bodies.rt).
READS = {"LDA", "LDX", "LDY", "ADC", "SBC", "CMP", "CPX", "CPY", "AND", "ORA", "EOR", "BIT",
         "LAX", "IGN", "ANC", "ALR", "ARR", "AXS", "LAS", "ANE", "LXA"}
MODIFIES = {"ASL", "LSR", "ROL", "ROR", "INC", "DEC", "SLO", "RLA", "SRE", "RRA", "DCP", "ISB"}
STORES = {"STA": "cpu.a", "STX": "cpu.x", "STY": "cpu.y", "SAX": "cpu.a & cpu.x"}
UNSTABLE = {"SHY": "cpu.y", "SHX": "cpu.x", "SHA": "cpu.a & cpu.x"}
BRANCHES = {"BPL": "!cpu.n", "BMI": "cpu.n", "BVC": "!cpu.v", "BVS": "cpu.v", "BCC": "!cpu.c", "BCS": "cpu.c",
            "BNE": "!cpu.z", "BEQ": "cpu.z"}
OWN = {"JSR": "jsr_body", "RTS": "rts_body", "PLA": "pla_body", "PLP": "plp_body", "BRK": "brk_body", "RTI": "rti_body"}
PUSHES = {"PHA": "cpu.a", "PHP": "status(cpu, true)"}
RUST_MODES = {"imm": "Immediate", "zp": "ZeroPage", "zpx": "ZeroPageX", "zpy": "ZeroPageY", "abs": "Absolute",
              "abx": "AbsoluteX", "aby": "AbsoluteY", "izx": "IndirectX", "izy": "IndirectY"}
# Instructions that the spec names by mnemonic and mode, since their modes are not operand fetches.
BY_MODE = {"JMP"}
MODES = {"imm": "immediate", "zp": "zero_page", "zpx": "zero_page_x", "zpy": "zero_page_y",
         "abs": "absolute", "abx": "absolute_x", "aby": "absolute_y", "izx": "indirect_x",
         "izy": "indirect_y"}
BEGIN, END = "-- BEGIN GENERATED", "-- END GENERATED"
RBEGIN, REND = "// BEGIN GENERATED", "// END GENERATED"


def all_rows():
    """Both tables' rows; an unofficial NOP with an operand is renamed IGN."""
    for path in (TABLE, UNOFFICIAL):
        for row in csv.DictReader(path.open()):
            if row["mnemonic"] == "NOP" and row["mode"] != "imp":
                row = dict(row, mnemonic="IGN")
            yield row


def rows():
    table = {}
    for row in all_rows():
        if row["mnemonic"] in SUPPORTED:
            op = int(row["opcode"], 16)
            assert op not in table, f"{op:02X} listed twice"
            table[op] = (row["mnemonic"], row["mode"])
    return table


def spec_entry(entry):
    if entry is None:
        return "None"
    mnemonic, mode = entry
    if mnemonic in BY_MODE:
        return f"Some {mnemonic}_{mode.upper()}"
    if mode in ("imp", "rel") or mnemonic == "JSR":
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


def impl_call(mnemonic, mode):
    """The Rattle statement for one opcode."""
    if mnemonic == "JMP":
        return "jmp_body(cpu, memory, b);" if mode == "abs" else "jmp_ind_body(cpu, memory, b);"
    if mnemonic in OWN:
        return f"{OWN[mnemonic]}(cpu, memory, b);"
    if mnemonic in PUSHES:
        return f"let v = {PUSHES[mnemonic]}; push_body(cpu, memory, b, v);"
    if mnemonic in BRANCHES:
        return f"let taken = {BRANCHES[mnemonic]}; branch_body(cpu, memory, b, taken);"
    if mode == "acc":
        return f"implied_body(cpu, memory, b, ImpliedOp::{mnemonic.capitalize()}A);"
    if mode == "imp":
        return f"implied_body(cpu, memory, b, ImpliedOp::{mnemonic.capitalize()});"
    if mnemonic in UNSTABLE:
        return f"let v = {UNSTABLE[mnemonic]}; unstable_body(cpu, memory, b, v, Mode::{RUST_MODES[mode]});"
    if mnemonic == "SHS":
        return f"shs_body(cpu, memory, b, Mode::{RUST_MODES[mode]});"
    if mnemonic in STORES:
        return f"let v = {STORES[mnemonic]}; store_body(cpu, memory, b, v, Mode::{RUST_MODES[mode]});"
    kind, op = ("modify", "ModifyOp") if mnemonic in MODIFIES else ("read", "ReadOp")
    assert mnemonic in READS | MODIFIES, mnemonic
    return f"{kind}_body(cpu, memory, b, {op}::{mnemonic.capitalize()}, Mode::{RUST_MODES[mode]});"


def impl_block(table):
    lines = [RBEGIN + " by tools/gen_decode.py from spec/opcodes.csv."]
    for op in range(256):
        entry = table.get(op)
        lines.append(f"        0x{op:02X} => return false," if entry is None else f"        0x{op:02X} => {{ {impl_call(*entry)} true }}")
    lines.append("        " + REND)
    return "\n".join(lines)


def splice(path, begin, end, block, indent=""):
    return splice_text(path.read_text(), begin, end, block, indent)


def splice_text(text, begin, end, block, indent=""):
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
