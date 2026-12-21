#!/usr/bin/env python3
# Checks that every command of a mutant's sed edit does something. Used by tools/mutants.sh.
#   tools/mutant-commands.py SOURCE EDIT
# It takes each `s` or `d` of the edit out in turn: if the result on SOURCE is the same without it, that
# command matches nothing (or changes nothing), so the mutant is not the one that was written. Prints the
# idle commands and exits 1 if there are any; 2 if the edit uses sed commands it does not know.
import re, subprocess, sys

def commands(e):
    """The spans of the s and d commands in the edit, without their addresses."""
    out, i, depth = [], 0, 0
    def closing(i, d):
        while e[i] != d:
            i += 2 if e[i] == '\\' else 1
        return i
    while i < len(e):
        c = e[i]
        if c in ' ;\n':
            i += 1
        elif c == '}':
            depth -= 1; i += 1
        elif c == '{':
            depth += 1; i += 1
        elif c == '/':                                   # an address
            i = closing(i + 1, '/') + 1
            if e[i:i + 1] == ',': i += 1
        elif c.isdigit() or c == '$':
            i = re.compile(r'[0-9]+|\$').match(e, i).end()
            if e[i:i + 1] == ',': i += 1
        elif c == 'd':
            out.append((i, i + 1)); i += 1
        elif c == 's':
            d = e[i + 1]; j = closing(closing(i + 2, d) + 1, d) + 1
            j = re.compile(r'[gIp0-9]*').match(e, j).end()
            out.append((i, j)); i = j
        else:
            raise ValueError(f'unknown sed command at {e[i:]!r}')
    if depth: raise ValueError('unbalanced braces')
    return out

def run(edit, text):
    return subprocess.run(['sed', edit], input=text, capture_output=True, check=True).stdout

source, edit = sys.argv[1:]
text = open(source, 'rb').read()
try:
    spans = commands(edit)
except (ValueError, IndexError) as x:
    print(f'cannot check the edit: {x}'); sys.exit(2)
full = run(edit, text)
# `s/^//` keeps the command's place (sed wants one after an address) and changes nothing.
idle = [edit[a:b] for a, b in spans if run(edit[:a] + 's/^//' + edit[b:], text) == full]
for c in idle: print(f'this command does nothing: {c}')
sys.exit(1 if idle or not spans else 0)
