#!/usr/bin/env python3
"""Renders spec/opcodes.csv (and the stable unofficial opcodes of spec/opcodes-unofficial.csv) as the decode table of spec/specs/Decode.antt, and the opcode match of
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
UNOFFICIAL = ROOT / "spec" / "opcodes-unofficial.csv"
SPEC = ROOT / "spec" / "specs" / "Decode.antt"
IMPL = ROOT / "core" / "src" / "step.rt"

# The mnemonics that the spec defines, and the modes that the CSV names.
SUPPORTED = {"LDA", "LDX", "LDY", "TAX", "TAY", "TXA", "TYA", "TSX", "TXS", "STA", "STX", "STY", "ADC", "SBC", "CMP", "CPX", "CPY", "AND", "ORA", "EOR", "BIT",
             "ASL", "LSR", "ROL", "ROR", "INC", "DEC", "INX", "INY", "DEX", "DEY",
             "CLC", "SEC", "CLI", "SEI", "CLV", "CLD", "SED", "NOP",
             "BPL", "BMI", "BVC", "BVS", "BCC", "BCS", "BNE", "BEQ", "JMP",
             "JSR", "RTS", "PHA", "PLA", "PHP", "PLP", "BRK", "RTI",
             # Unofficial (spec/specs/Unofficial.antt); a NOP with an operand is the spec's IGN.
             "LAX", "SAX", "IGN", "SLO", "RLA", "SRE", "RRA", "DCP", "ISB", "ANC", "ALR", "ARR", "AXS"}
# Instructions without an operand mode whose implementation still reads (or writes) memory.
USES_MEMORY = {"BPL", "BMI", "BVC", "BVS", "BCC", "BCS", "BNE", "BEQ", "JMP", "JSR", "RTS", "PHA", "PLA",
               "PHP", "PLP", "BRK", "RTI"}
# Read instructions: their step applies the read's side effect (`touch`) at the data address; in the
# indexed modes first the extra read on a page cross (`dummy_touch`), then the instruction on memory as
# that left it (review queue D1, D-B).
READS = {"LDA", "LDX", "LDY", "ADC", "SBC", "CMP", "CPX", "CPY", "AND", "ORA", "EOR", "BIT",
         "LAX", "IGN", "ANC", "ALR", "ARR", "AXS"}
ADDRESS = {"imm": "immediate(cpu, memory)", "zp": "zero_page(cpu, memory)", "zpx": "zero_page_x(cpu, memory)",
           "zpy": "zero_page_y(cpu, memory)", "abs": "absolute(cpu, memory)",
           "abx": "absolute_indexed(cpu, memory, cpu.x).0", "aby": "absolute_indexed(cpu, memory, cpu.y).0",
           "izx": "indirect_x(cpu, memory)", "izy": "indirect_y(cpu, memory).0"}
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


def impl_block(table):
    lines = [RBEGIN + " by tools/gen_decode.py from spec/opcodes.csv."]
    for op in range(256):
        entry = table.get(op)
        if entry is None:
            lines.append(f"        0x{op:02X} => return false,")
        else:
            mnemonic, mode = entry
            plain = mode in ("imp", "rel") or mnemonic == "JSR"
            name = mnemonic.lower() + ("" if plain else "_" + mode)
            alone = mode == "acc" or (mode == "imp" and mnemonic not in USES_MEMORY)
            arguments = "cpu" if alone else "cpu, memory"
            if mnemonic in READS and mode in ("abx", "aby", "izy"):
                lines.append(f"        0x{op:02X} => {{ let (first, crossed) = {ADDRESS[mode][:-2]}; if crossed {{ dummy_touch(memory, first, crossed); }} "
                             f"let address = {ADDRESS[mode]}; {name}({arguments}); touch(memory, address); return true; }}")
            elif mnemonic in READS:
                lines.append(f"        0x{op:02X} => {{ let address = {ADDRESS[mode]}; {name}({arguments}); "
                             f"touch(memory, address); return true; }}")
            else:
                lines.append(f"        0x{op:02X} => {{ {name}({arguments}); return true; }}")
    lines.append("        " + REND)
    return "\n".join(lines)


def splice(path, begin, end, block, indent=""):
    return splice_text(path.read_text(), begin, end, block, indent)


def splice_text(text, begin, end, block, indent=""):
    start = text.index(begin)
    stop = text.index(end, start) + len(end)
    line_start = text.rfind("\n", 0, start) + 1
    return text[:line_start] + indent + block.lstrip() + text[stop:]


TIMING = ROOT / "spec" / "specs" / "Timing.antt"
TIMPL = ROOT / "core" / "src" / "timing.rt"
CBEGIN, CEND = "-- BEGIN GENERATED CYCLES", "-- END GENERATED CYCLES"
RCBEGIN, RCEND = "// BEGIN GENERATED CYCLES", "// END GENERATED CYCLES"


def cycles():
    """Base cycle count of each opcode step supports (0 for the rest)."""
    base = [0] * 256
    for row in all_rows():
        if row["mnemonic"] in SUPPORTED:
            base[int(row["opcode"], 16)] = int(row["cycles"])
    return base


def cycles_spec(base):
    lines = [CBEGIN + " by tools/gen_decode.py from spec/opcodes.csv: base cycles, 0 = undefined.",
             "abbrev pub base_cycles : List ℕ",
             "base_cycles = ["]
    for high in range(16):
        sep = "," if high < 15 else ""
        lines.append("  " + ", ".join(str(c) for c in base[16 * high:16 * high + 16]) + sep + f" -- {16 * high:02X}")
    lines += ["  ]", CEND]
    return "\n".join(lines)


def cycles_impl(base):
    lines = [RCBEGIN + " by tools/gen_decode.py from spec/opcodes.csv."]
    for value in sorted(set(base)):
        ops = [op for op in range(256) if base[op] == value]
        if value == 0:
            continue
        lines.append("        " + " | ".join(f"0x{op:02X}" for op in ops) + f" => {value},")
    lines.append("        _ => 0,")
    lines.append("        " + RCEND)
    return "\n".join(lines)


XBEGIN, XEND = "-- BEGIN GENERATED CROSS", "-- END GENERATED CROSS"
RXBEGIN, RXEND = "// BEGIN GENERATED CROSS", "// END GENERATED CROSS"
CROSS_KIND = {"abx": 1, "aby": 2, "izy": 3}


def cross():
    """SC1: the indexed mode (1 abs,X, 2 abs,Y, 3 (zp),Y) of each supported read with a page-cross
    penalty, 0 for the rest."""
    kind = [0] * 256
    for row in all_rows():
        if row["mnemonic"] in SUPPORTED and row["page_cross_penalty"] == "1":
            kind[int(row["opcode"], 16)] = CROSS_KIND[row["mode"]]
    return kind


def cross_spec(kind):
    lines = [XBEGIN + " by tools/gen_decode.py: SC1 page-cross reads, 1 abs,X, 2 abs,Y, 3 (zp),Y, 0 none.",
             "abbrev pub cross_kinds : List ℕ",
             "cross_kinds = ["]
    for high in range(16):
        sep = "," if high < 15 else ""
        lines.append("  " + ", ".join(str(c) for c in kind[16 * high:16 * high + 16]) + sep + f" -- {16 * high:02X}")
    lines += ["  ]", XEND]
    return "\n".join(lines)


def cross_impl(kind):
    lines = [RXBEGIN + " by tools/gen_decode.py."]
    for value in (1, 2, 3):
        ops = [op for op in range(256) if kind[op] == value]
        lines.append("        " + " | ".join(f"0x{op:02X}" for op in ops) + f" => {value},")
    lines.append("        _ => 0,")
    lines.append("        " + RXEND)
    return "\n".join(lines)


def main():
    table = rows()
    base = cycles()
    kind = cross()
    new_timing = splice(TIMING, CBEGIN, CEND, cycles_spec(base))
    new_timing = splice_text(new_timing, XBEGIN, XEND, cross_spec(kind))
    new_timpl = splice(TIMPL, RCBEGIN, RCEND, cycles_impl(base), "        ")
    new_timpl = splice_text(new_timpl, RXBEGIN, RXEND, cross_impl(kind), "        ")
    new_spec = splice(SPEC, BEGIN, END, spec_block(table))
    new_impl = splice(IMPL, RBEGIN, REND, impl_block(table), "        ")
    if "--check" in sys.argv:
        stale = [p.name for p, t in ((SPEC, new_spec), (IMPL, new_impl), (TIMING, new_timing), (TIMPL, new_timpl))
                 if p.read_text() != t]
        if stale:
            print("out of date:", ", ".join(stale))
            sys.exit(1)
        print(f"{len(table)} opcodes decoded, both blocks up to date")
        return
    SPEC.write_text(new_spec)
    IMPL.write_text(new_impl)
    TIMING.write_text(new_timing)
    TIMPL.write_text(new_timpl)
    print(f"{len(table)} opcodes decoded")


main()
