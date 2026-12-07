#!/usr/bin/env python3
"""Round-trip the compute, load/store, atomic, and wait families.

Source: the 630 G17G and G18G pairs in vectors/. Each pair is Apple's
compiler output for the same Metal source on both chips. A family
passes when every row decodes to its own mnemonic and re-encodes to
the same bytes on both chips. The per-family row count and length
histogram are pinned, because G18G changes lengths for many forms.
"""
import collections
import sys

import matmad

GROUPS = {
    "load-store": ("lddev", "stdev", "rld", "ldimm"),
    "atomic": ("atomicdev",),
    "wait": ("pixwait",),
    "integer": ("iadd32", "iadd64", "imadd32", "imadd64", "icmp",
                "iself16", "iseli16", "iseli32"),
    "shift-bit": ("bit_and", "bit_andc", "bit_xor", "sll", "sllu", "sra",
                  "srl"),
}
# family: (rows, G17G length histogram, G18G length histogram)
EXPECT = {'atomicdev': (5, {10: 5}, {10: 5}), 'bit_and': (27, {4: 1, 10: 26}, {8: 25, 12: 2}), 'bit_andc': (3, {10: 3}, {8: 3}), 'bit_xor': (7, {4: 5, 10: 2}, {8: 7}), 'iadd32': (87, {12: 87}, {4: 12, 6: 21, 8: 51, 12: 3}), 'iadd64': (11, {12: 11}, {10: 10, 12: 1}), 'icmp': (22, {6: 7, 10: 15}, {4: 6, 6: 12, 8: 4}), 'imadd32': (5, {14: 5}, {8: 3, 14: 2}), 'imadd64': (21, {12: 21}, {12: 19, 14: 2}), 'iself16': (4, {10: 4}, {10: 4}), 'iseli16': (22, {10: 21, 14: 1}, {10: 20, 12: 1, 16: 1}), 'iseli32': (8, {6: 1, 10: 7}, {4: 1, 10: 1, 12: 6}), 'lddev': (62, {8: 12, 10: 2, 12: 7, 14: 36, 16: 5}, {10: 21, 16: 41}), 'ldimm': (3, {8: 3}, {6: 2, 10: 1}), 'pixwait': (5, {6: 5}, {6: 5}), 'rld': (31, {4: 28, 8: 3}, {6: 28, 8: 2, 10: 1}), 'sll': (4, {14: 4}, {14: 4}), 'sllu': (3, {14: 3}, {14: 3}), 'sra': (1, {12: 1}, {12: 1}), 'srl': (24, {14: 24}, {14: 24}), 'stdev': (36, {8: 24, 10: 6, 12: 6}, {8: 23, 10: 7, 12: 6})}


def main():
    seen = collections.defaultdict(lambda: [0, collections.Counter(),
                                            collections.Counter()])
    fail = []
    for mnem, src, g17, g18 in matmad.vectors():
        for chip, raw in (("g17g", g17), ("g18g", g18)):
            got = matmad.decode(chip, raw)
            if got is None or got[0] != mnem:
                fail.append(f"{mnem} {src} {chip}: decodes as "
                            f"{got[0] if got else None}")
            elif matmad.encode(chip, got[2], got[1]) != raw:
                fail.append(f"{mnem} {src} {chip}: re-encode differs")
        s = seen[mnem]
        s[0] += 1
        s[1][len(g17)] += 1
        s[2][len(g18)] += 1
    for group, fams in GROUPS.items():
        for fam in fams:
            n, h17, h18 = seen[fam]
            got = (n, dict(sorted(h17.items())), dict(sorted(h18.items())))
            if got != EXPECT[fam]:
                fail.append(f"{group}/{fam}: {got} != {EXPECT[fam]}")
    if fail:
        print(f"FAMILY CHECK FAILED: {len(fail)}")
        for item in fail[:20]:
            print(" -", item)
        return 1
    rows = sum(EXPECT[f][0] for fams in GROUPS.values() for f in fams)
    print(f"FAMILY CHECK OK: {len(EXPECT)} families, {rows} rows "
          f"round-trip on G17G and G18G")
    return 0


if __name__ == "__main__":
    sys.exit(main())
