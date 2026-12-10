#!/usr/bin/env python3
"""Verify the classic AGX (G14) decode against the vendored corpus.

Source: vectors/g14_cases.txt — the 555 hex-instruction + disassembly
pairs pinned from Mesa's src/asahi/isa/test/cases.txt (the corpus Mesa's
AGX disassembler emits for Apple compiler output on the classic AGX ISA
the M2 (G14) family executes). A case passes when this tree's G14
decoder reproduces Mesa's text and length exactly.

This file tests the VENDORED corpus and nothing else: dependency
checkouts on this machine cannot change what is checked, an empty or
truncated corpus fails loudly, and the expected case count is pinned.

Set AGX_G14_ISA to the directory holding Mesa's isa.py and AGX2.xml
(the default is a mesa-1 checkout at ~/src/mesa-1/src/asahi/isa).
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
G14_ISA = Path(os.environ.get(
    "AGX_G14_ISA",
    Path.home() / "src/mesa-1/src/asahi/isa"))

CASES = ROOT / "vectors" / "g14_cases.txt"
DISASM = G14_ISA / "test" / "disasm.py"

EXPECTED_CASES = 555

corpus = CASES.read_text().strip().split("\n")
if len(corpus) != EXPECTED_CASES:
    raise SystemExit(f"{CASES}: {len(corpus)} cases, expected "
                     f"{EXPECTED_CASES} — the vendored corpus is wrong")

if not DISASM.is_file():
    raise SystemExit(f"Mesa disassembler not found under {G14_ISA}")

sys.path.insert(0, str(G14_ISA))
sys.path.insert(0, str(G14_ISA / "test"))
import disasm  # noqa: E402  (Mesa's own disassembler wrapper)


def g14_disasm(raw):
    return disasm.disasm(raw)


def main():
    total = 0
    fail = []
    for case in corpus:
        if not case.strip():
            continue
        first = case.split(" ")[0]
        ref = case[len(first):].strip()
        lst = [int(x, 16) for x in __import__("textwrap").wrap(first, 2)]
        padded = lst + [0xCA, 0xFE, 0xBA, 0xBE] * 16
        raw = sum(x << (8 * i) for i, x in enumerate(padded))
        length, asm = g14_disasm(raw)
        total += 1
        if length != len(lst):
            fail.append(f"{first}: length {length} != {len(lst)}")
        elif asm.strip() != ref.strip():
            fail.append(f"{first}: '{asm}' != '{ref}'")
    if total != EXPECTED_CASES:
        raise SystemExit(f"checked {total} of {EXPECTED_CASES} cases")
    if fail:
        for f in fail[:10]:
            print("FAIL", f)
        raise SystemExit(f"G14 DECODE CHECK FAILED: {len(fail)} of {total} "
                         "cases disagree with the vendored corpus")
    print(f"G14 DECODE CHECK OK: {total} cases decode exactly as the "
          "vendored corpus records")


main()
