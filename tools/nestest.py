#!/usr/bin/env python3
"""Compares a nestest_trace run with all of nestest.log, and spec/opcodes.csv and
spec/opcodes-unofficial.csv with the log's opcodes.

  python3 -I tools/nestest.py TRACE LOG [--csv spec/opcodes.csv]

TRACE is the output of //harness/nestest:nestest_trace: one `PC A X Y P SP CYC` line before each
instruction, then a `STOP ...` line. LOG is nestest.log (untrusted download; only parsed). Exits 1 on
any mismatch. Every mismatch is a possible spec defect: record it, don't patch the spec to fit.
"""
import csv
import pathlib
import re
import sys

LINE = re.compile(r"^([0-9A-F]{4})  ((?:[0-9A-F]{2} ){1,3}) *([* ])([A-Z]{3}).*"
                  r"A:([0-9A-F]{2}) X:([0-9A-F]{2}) Y:([0-9A-F]{2}) P:([0-9A-F]{2}) SP:([0-9A-F]{2}).*CYC:(\d+)")
FIELDS = ("PC", "A", "X", "Y", "P", "SP", "CYC")


def parse_log(path):
    rows = []
    for n, text in enumerate(path.read_text().splitlines(), 1):
        m = LINE.match(text)
        if not m:
            sys.exit(f"{path}:{n}: unrecognized line")
        pc, raw, star, mnemonic, a, x, y, p, sp, cyc = m.groups()
        rows.append({"PC": pc, "A": a, "X": x, "Y": y, "P": p, "SP": sp, "CYC": cyc,
                     "bytes": raw.split(), "official": star == " ", "mnemonic": mnemonic, "line": n})
    return rows


def parse_trace(path):
    rows, stop = [], None
    for text in path.read_text().splitlines():
        if text.startswith("STOP"):
            stop = text
            break
        rows.append(dict(zip(FIELDS, text.split())))
    return rows, stop


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    csv_path = pathlib.Path(sys.argv[sys.argv.index("--csv") + 1]) if "--csv" in sys.argv else \
        pathlib.Path(__file__).resolve().parent.parent / "spec" / "opcodes.csv"
    if "--csv" in sys.argv:
        args.remove(str(csv_path))
    trace, stop = parse_trace(pathlib.Path(args[0]))
    log = parse_log(pathlib.Path(args[1]))
    official = next((i for i, r in enumerate(log) if not r["official"]), len(log))
    bad = 0

    print(f"log: {len(log)} instructions, the first {official} official (first unofficial: "
          f"line {log[official]['line']}, opcode {log[official]['bytes'][0]} {log[official]['mnemonic']})"
          if official < len(log) else f"log: {len(log)} instructions, all official")
    print(f"trace: {len(trace)} instructions, {stop}")

    for i, (t, l) in enumerate(zip(trace, log)):
        diff = [f"{f} {t[f]} != {l[f]}" for f in FIELDS if t[f] != l[f]]
        if diff:
            bad += 1
            if bad <= 20:
                print(f"MISMATCH before instruction {i + 1} (log line {l['line']}, previous opcode "
                      f"{log[i - 1]['bytes'][0] if i else '-'} {log[i - 1]['mnemonic'] if i else ''}): "
                      + ", ".join(diff))
    compared = min(len(trace), len(log))
    if len(trace) < len(log):
        bad += 1
        print(f"MISMATCH trace stopped after {len(trace)} instructions, before the log's {len(log)} "
              f"({stop})")
    print(f"state compared before each of {compared} instructions: "
          f"{'all agree' if bad == 0 else f'{bad} mismatches'}")

    # opcodes.csv against the opcodes the log executes.
    table = {int(r["opcode"], 16): r for r in csv.DictReader(csv_path.open())}
    unofficial_path = csv_path.parent / "opcodes-unofficial.csv"
    unofficial = {int(r["opcode"], 16): r for r in csv.DictReader(unofficial_path.open())}
    seen = {}
    for i, r in enumerate(log):
        op = int(r["bytes"][0], 16)
        took = int(log[i + 1]["CYC"]) - int(r["CYC"]) if i + 1 < len(log) else None
        seen.setdefault(op, (r, set()))[1].add(took)
    table_bad = 0
    for op, (r, took) in sorted(seen.items()):
        took.discard(None)
        row = table.get(op)
        if not r["official"]:
            if row:
                table_bad += 1
                print(f"CSV {op:02X}: log marks it unofficial ({r['mnemonic']}), CSV lists {row['mnemonic']}")
                continue
            row = unofficial.get(op)
            if not row:
                table_bad += 1
                print(f"CSV {op:02X}: unofficial {r['mnemonic']} in the log, missing from opcodes-unofficial.csv")
                continue
        if not row:
            table_bad += 1
            print(f"CSV {op:02X}: official {r['mnemonic']} in the log, missing from CSV")
            continue
        problems = []
        if row["mnemonic"] != r["mnemonic"]:
            problems.append(f"mnemonic {row['mnemonic']} != {r['mnemonic']}")
        if int(row["bytes"]) != len(r["bytes"]):
            problems.append(f"bytes {row['bytes']} != {len(r['bytes'])}")
        base = int(row["cycles"])
        most = base + int(row["page_cross_penalty"]) + (2 if row["mode"] == "rel" else 0)
        odd = sorted(t for t in took if not base <= t <= most)
        if odd:
            problems.append(f"cycles {sorted(took)} outside {base}..{most}")
        if problems:
            table_bad += 1
            print(f"CSV {op:02X} {row['mnemonic']}: " + "; ".join(problems))
    official_ops = sum(1 for r, _ in seen.values() if r["official"])
    print(f"opcodes.csv and opcodes-unofficial.csv: {official_ops} official and {len(seen) - official_ops} "
          f"unofficial opcodes in the log checked "
          f"(mnemonic, size, cycles in range): {'all agree' if table_bad == 0 else f'{table_bad} disagree'}")
    sys.exit(1 if bad or table_bad else 0)


main()
