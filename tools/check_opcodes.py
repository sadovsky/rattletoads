#!/usr/bin/env python3
"""Sanity checks for spec/opcodes.csv, the table of documented 2A03 opcode encodings.

These checks are structural: they recompute each regular opcode from the 6502's aaabbbcc encoding
pattern and each cycle count from its addressing mode and access kind, and compare with the table.
They catch transcription slips. They are not a proof, and they do not compare against hardware.
"""
import csv
import pathlib
import sys

TABLE = pathlib.Path(__file__).resolve().parent.parent / "spec" / "opcodes.csv"
BYTES = {"imp": 1, "acc": 1, "imm": 2, "zp": 2, "zpx": 2, "zpy": 2, "rel": 2, "izx": 2, "izy": 2,
         "abs": 3, "abx": 3, "aby": 3, "ind": 3}

# cc = 01: accumulator group.
GROUP1 = ["ORA", "AND", "EOR", "ADC", "STA", "LDA", "CMP", "SBC"]
MODES1 = ["izx", "zp", "imm", "abs", "izy", "zpx", "aby", "abx"]
# cc = 10: shifts, STX/LDX, DEC/INC.
GROUP2 = ["ASL", "ROL", "LSR", "ROR", "STX", "LDX", "DEC", "INC"]
MODES2 = {0: "imm", 1: "zp", 2: "acc", 3: "abs", 5: "zpx", 7: "abx"}
Y_INDEXED = {"STX", "LDX"}

READS = {"ADC", "AND", "BIT", "CMP", "CPX", "CPY", "EOR", "LDA", "LDX", "LDY", "ORA", "SBC"}
STORES = {"STA", "STX", "STY"}
MODIFIES = {"ASL", "LSR", "ROL", "ROR", "DEC", "INC"}
READ_CYCLES = {"imm": 2, "zp": 3, "zpx": 4, "zpy": 4, "abs": 4, "abx": 4, "aby": 4, "izx": 6, "izy": 5}
STORE_CYCLES = {"zp": 3, "zpx": 4, "zpy": 4, "abs": 4, "abx": 5, "aby": 5, "izx": 6, "izy": 6}
MODIFY_CYCLES = {"acc": 2, "zp": 5, "zpx": 6, "abs": 6, "abx": 7}
PENALIZED = {"abx", "aby", "izy"}


def main():
    rows = list(csv.DictReader(TABLE.open()))
    errors = []
    by_opcode = {}
    for row in rows:
        opcode = int(row["opcode"], 16)
        if opcode in by_opcode:
            errors.append(f"{row['opcode']}: listed twice")
        by_opcode[opcode] = row
        mn, mode = row["mnemonic"], row["mode"]
        cycles, penalty = int(row["cycles"]), int(row["page_cross_penalty"])
        if int(row["bytes"]) != BYTES[mode]:
            errors.append(f"{row['opcode']} {mn} {mode}: bytes")
        if mn in READS:
            expected = (READ_CYCLES[mode], int(mode in PENALIZED))
        elif mn in STORES:
            expected = (STORE_CYCLES[mode], 0)
        elif mn in MODIFIES:
            expected = (MODIFY_CYCLES[mode], 0)
        else:
            expected = None
        if expected and expected != (cycles, penalty):
            errors.append(f"{row['opcode']} {mn} {mode}: cycles {cycles}+{penalty}, expected {expected}")

    if len(rows) != 151:
        errors.append(f"{len(rows)} rows, expected 151")
    if len({row["mnemonic"] for row in rows}) != 56:
        errors.append("expected 56 mnemonics")

    def expect(opcode, mn, mode):
        row = by_opcode.get(opcode)
        if not row or (row["mnemonic"], row["mode"]) != (mn, mode):
            found = f"{row['mnemonic']} {row['mode']}" if row else "nothing"
            errors.append(f"{opcode:02X}: expected {mn} {mode}, found {found}")

    regular = 0
    for a, mn in enumerate(GROUP1):
        for b, mode in enumerate(MODES1):
            if (mn, mode) != ("STA", "imm"):
                expect(a << 5 | b << 2 | 1, mn, mode)
                regular += 1
    for a, mn in enumerate(GROUP2):
        for b, mode in MODES2.items():
            if mn in Y_INDEXED and mode in ("zpx", "abx"):
                mode = mode[:2] + "y"
            legal = {
                "imm": mn == "LDX",
                "acc": a < 4,
                "abx": mn != "STX",
                "aby": mn == "LDX",
            }.get(mode, True)
            if legal:
                expect(a << 5 | b << 2 | 2, mn, mode)
                regular += 1
    for i, mn in enumerate(["BPL", "BMI", "BVC", "BVS", "BCC", "BCS", "BNE", "BEQ"]):
        expect(i << 5 | 0x10, mn, "rel")
        regular += 1

    for error in errors:
        print("error:", error, file=sys.stderr)
    print(f"{len(rows)} encodings, {regular} recomputed from the encoding pattern, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
