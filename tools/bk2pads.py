#!/usr/bin/env python3
"""Reads a BizHawk NES movie (.bk2, a zip with "Input Log.txt") and writes controller 1 as a pads file
(one byte per frame, our bit order: 0 A, 1 B, 2 Select, 3 Start, 4 Up, 5 Down, 6 Left, 7 Right).
Unproved tooling; the movie is untrusted data (run with python3 -I).

    python3 -I tools/bk2pads.py MOVIE.bk2 OUT.pads [OUT2.pads]

Prints one line: frames, the core named in Header.txt, and what the movie uses beyond controller 1
(controller 2 presses, Reset or Power presses after frame 0, opposite directions), so a survey can
skip movies the replay spec cannot express. OUT2.pads, if given, gets controller 2.
"""
import sys
import zipfile

ORDER = {"A": 0, "B": 1, "Select": 2, "Start": 3, "Up": 4, "Down": 5, "Left": 6, "Right": 7}


def main():
    movie, out = sys.argv[1], sys.argv[2]
    out2 = sys.argv[3] if len(sys.argv) > 3 else None
    with zipfile.ZipFile(movie) as z:
        names = z.namelist()
        log = z.read("Input Log.txt").decode("utf-8", "replace").splitlines()
        header = z.read("Header.txt").decode("utf-8", "replace") if "Header.txt" in names else ""
    core = next((l.split(" ", 1)[1] for l in header.splitlines() if l.startswith("Core ")), "?")
    key = next(l for l in log if l.startswith("LogKey:"))[len("LogKey:"):]
    # Groups are separated by "|"; within a group, buttons by "|" too, each group starting with "#".
    groups, cur = [], None
    for tok in key.split("|"):
        if not tok:
            continue
        if tok.startswith("#"):
            cur = []
            groups.append(cur)
            tok = tok[1:]
        cur.append(tok)
    frames = [l for l in log if l.startswith("|") and not l.startswith("LogKey")]
    p1, p2 = bytearray(), bytearray()
    reset_after_0 = power_after_0 = 0
    reset_frames = []
    p2_presses = opposite = 0
    for n, line in enumerate(frames):
        fields = line.strip("|").split("|")
        b1 = b2 = 0
        for g, buttons in enumerate(groups):
            text = fields[g] if g < len(fields) else ""
            for i, name in enumerate(buttons):
                pressed = i < len(text) and text[i] not in ". "
                if not pressed:
                    continue
                if name == "Reset" and n > 0:
                    reset_after_0 += 1
                    reset_frames.append(n)
                elif name == "Power" and n > 0:
                    power_after_0 += 1
                elif name.startswith("P1 ") and name[3:] in ORDER:
                    b1 |= 1 << ORDER[name[3:]]
                elif name.startswith("P2 ") and name[3:] in ORDER:
                    b2 |= 1 << ORDER[name[3:]]
        for b in (b1, b2):
            if (b & 0x30) == 0x30 or (b & 0xC0) == 0xC0:
                opposite += 1
        if b2:
            p2_presses += 1
        p1.append(b1)
        p2.append(b2)
    open(out, "wb").write(bytes(p1))
    if out2:
        open(out2, "wb").write(bytes(p2))
    print(f"frames {len(p1)} core {core} p2_frames {p2_presses} reset {reset_after_0} "
          f"power {power_after_0} opposite {opposite}")
    if reset_frames:
        print("resets " + ",".join(str(f) for f in reset_frames))


main()
