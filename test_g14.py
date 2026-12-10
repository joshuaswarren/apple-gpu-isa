#!/usr/bin/env python3
"""Round-trip the classic AGX (G14) disassembly corpus.

Source: Mesa's pinned 555-case corpus (src/asahi/isa/test/cases.txt,
src/asahi/isa/test/disasm.py) — hex instruction bytes paired with the
text the Mesa AGX disassembler emits for them, on the classic AGX ISA
that the M2 (G14) family executes. A case passes when this tree's G14
decoder reproduces Mesa's text and length exactly.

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

CASES = G14_ISA / "test" / "cases.txt"
DISASM = G14_ISA / "test" / "disasm.py"

if not CASES.is_file() or not DISASM.is_file():
    raise SystemExit(f"G14 corpus not found under {G14_ISA} "
                     f"(mesa-1 src/asahi/isa)")

sys.path.insert(0, str(G14_ISA))
sys.path.insert(0, str(G14_ISA / "test"))
import disasm  # noqa: E402  (Mesa's own disassembler wrapper)


def g14_disasm(raw):
    return disasm.disasm(raw)


def main():
    total = 0
    fail = []
    for case in CASES.read_text().strip().split("\n"):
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
    if fail:
        for f in fail[:10]:
            print("FAIL", f)
        raise SystemExit(f"G14 CHECK FAILED: {len(fail)} of {total} cases "
                         "disagree with Mesa's corpus")
    print(f"G14 CHECK OK: {total} cases decode exactly as Mesa's "
          "AGX disassembler emits for the same bytes")


main()
