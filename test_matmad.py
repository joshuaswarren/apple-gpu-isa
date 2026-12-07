#!/usr/bin/env python3
"""Round-trip and G17G/G18G cross-check for the 8x8 matrix instructions.

Expected values are literals measured from Apple's compiler output.
A change in the tables or the walker that moves one of them fails here.
"""
import sys
from pathlib import Path

import matmad

ROOT = Path(__file__).resolve().parent

# kernel -> [(form, f26, f43)] in program order, identical on both chips
EXPECT = {
    "m6_sgm_bfloat": [("f32matmad8x8", 4, 4)],
    "m6_sgm_float": [("f32matmad8x8", 2, 2)],
    "m6_sgm_half": [("f16matmad8x8", 0, 0)],
    "m6_sgm_half_chain": [("f16matmad8x8", 1, 1), ("f16matmad8x8", 0, 0)],
    "m6_sgm_half_f32acc": [("f32matmad8x8", 1, 1)],
    "m6_sgm_half_mul": [("f16matmad8x8", 0, 0)],
    "m6_sgm_half_noload": [("f16matmad8x8", 0, 0)],
    "m6_sgm_half_single": [("f16matmad8x8", 0, 0)],
}
# Measured field diff G17G -> G18G, per matmad: {field: (g17g, g18g)}.
# f32 forms move the wait from f76 to f69; f16 forms from f75 to f68.
# An empty diff means the bytes are the same on both chips.
F32_WAIT = {69: (0, 1), 76: (1, 0)}
F16_WAIT = {68: (0, 1), 75: (1, 0)}
FIELD_DIFF = {
    ("m6_sgm_bfloat", 0): F32_WAIT,
    ("m6_sgm_float", 0): F32_WAIT,
    ("m6_sgm_half", 0): F16_WAIT,
    ("m6_sgm_half_chain", 0): F16_WAIT,
    ("m6_sgm_half_chain", 1): {},
    ("m6_sgm_half_f32acc", 0): F32_WAIT,
    ("m6_sgm_half_mul", 0): F16_WAIT,
    ("m6_sgm_half_noload", 0): {},
    ("m6_sgm_half_single", 0): F16_WAIT,
}


def program(kernel, chip):
    name = f"probe.m6-simdgroup-matrix-reference.{kernel}.{chip}.bin"
    return (ROOT / "witness" / name).read_bytes()


def matrix_ops(chip, data, fail, where):
    ops = matmad.stream(chip, data)
    if any(op[2] is None for op in ops):
        fail.append(f"{where}: bytes with no form")
    if not ops or ops[-1][2] != "end":
        fail.append(f"{where}: program does not end with end")
    return [op for op in ops if op[2] and "matmad" in op[2]]


def check_witnesses(fail):
    count = 0
    for kernel, want in EXPECT.items():
        pair = {}
        for chip in ("g17g", "g18g"):
            ops = matrix_ops(chip, program(kernel, chip), fail,
                             f"{kernel}.{chip}")
            if [op[2] for op in ops] != [w[0] for w in want]:
                fail.append(f"{kernel}.{chip}: forms {[op[2] for op in ops]}")
                continue
            for (pc, raw, _name, fields, form), (_, f26, f43) in zip(ops, want):
                if matmad.encode(chip, form, fields) != raw:
                    fail.append(f"{kernel}.{chip}@{pc:#x}: re-encode differs")
                if (fields[26], fields[43]) != (f26, f43):
                    fail.append(f"{kernel}.{chip}@{pc:#x}: f26/f43 "
                                f"{fields[26]}/{fields[43]}, want {f26}/{f43}")
                count += 1
            pair[chip] = ops
        if len(pair) != 2:
            continue
        for i, (a, b) in enumerate(zip(pair["g17g"], pair["g18g"])):
            diff = {k: (a[3][k], b[3][k]) for k in range(len(a[3]))
                    if a[3][k] != b[3][k]}
            if diff != FIELD_DIFF[(kernel, i)]:
                fail.append(f"{kernel}#{i}: field diff {diff}, "
                            f"want {FIELD_DIFF[(kernel, i)]}")
            same = not FIELD_DIFF[(kernel, i)]
            if same != (a[1] == b[1]):
                fail.append(f"{kernel}#{i}: byte identity {a[1] == b[1]}, "
                            f"want {same}")
    return count


def check_vectors(fail):
    rows = list(matmad.vectors())
    if len(rows) != 630 or len({(r[2], r[3]) for r in rows}) != 630:
        fail.append(f"vector file has {len(rows)} rows, want 630 distinct")
    matrix = 0
    for mnem, src, g17, g18 in rows:
        for chip, raw in (("g17g", g17), ("g18g", g18)):
            got = matmad.decode(chip, raw)
            if got is None or matmad.encode(chip, got[2], got[1]) != raw:
                fail.append(f"{mnem} {src} {chip}: no round trip")
        if "matmad" in mnem:
            matrix += 1
            if g17 != g18:
                fail.append(f"{src}: vector matmad bytes differ")
    if matrix != 2:
        fail.append(f"{matrix} matmad vectors, want 2")
    return len(rows)


def main():
    fail = []
    n = check_witnesses(fail)
    v = check_vectors(fail)
    if fail:
        print(f"MATMAD CHECK FAILED: {len(fail)}")
        for item in fail[:20]:
            print(" -", item)
        return 1
    print(f"MATMAD CHECK OK: {n} matmads round-trip on 16 witnesses, "
          f"{v} transcode vectors round-trip on both chips")
    return 0


if __name__ == "__main__":
    sys.exit(main())
