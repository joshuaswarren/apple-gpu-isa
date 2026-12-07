# Compute, load/store, atomic, and wait families

Each row in `vectors/agx3d_transcode_vectors.c` is one instruction that
Apple's compiler emitted for the same Metal source on G17G (AGX3C) and
G18G (AGX3D). `test_families.py` checks that every row decodes to its
own mnemonic and re-encodes to the same bytes on both chips, and pins
the table below.

| Group | Family | Rows | G17G lengths (bytes: rows) | G18G lengths (bytes: rows) |
|---|---|---|---|---|
| load-store | `lddev` | 62 | 8: 12, 10: 2, 12: 7, 14: 36, 16: 5 | 10: 21, 16: 41 |
| load-store | `ldimm` | 3 | 8: 3 | 6: 2, 10: 1 |
| load-store | `rld` | 31 | 4: 28, 8: 3 | 6: 28, 8: 2, 10: 1 |
| load-store | `stdev` | 36 | 8: 24, 10: 6, 12: 6 | 8: 23, 10: 7, 12: 6 |
| atomic | `atomicdev` | 5 | 10: 5 | 10: 5 |
| barrier/wait | `pixwait` | 5 | 6: 5 | 6: 5 |
| integer | `iadd32` | 87 | 12: 87 | 4: 12, 6: 21, 8: 51, 12: 3 |
| integer | `iadd64` | 11 | 12: 11 | 10: 10, 12: 1 |
| integer | `icmp` | 22 | 6: 7, 10: 15 | 4: 6, 6: 12, 8: 4 |
| integer | `imadd32` | 5 | 14: 5 | 8: 3, 14: 2 |
| integer | `imadd64` | 21 | 12: 21 | 12: 19, 14: 2 |
| integer | `iself16` | 4 | 10: 4 | 10: 4 |
| integer | `iseli16` | 22 | 10: 21, 14: 1 | 10: 20, 12: 1, 16: 1 |
| integer | `iseli32` | 8 | 6: 1, 10: 7 | 4: 1, 10: 1, 12: 6 |
| shift-bit | `bit_and` | 27 | 4: 1, 10: 26 | 8: 25, 12: 2 |
| shift-bit | `bit_andc` | 3 | 10: 3 | 8: 3 |
| shift-bit | `bit_xor` | 7 | 4: 5, 10: 2 | 8: 7 |
| shift-bit | `sll` | 4 | 14: 4 | 14: 4 |
| shift-bit | `sllu` | 3 | 14: 3 | 14: 3 |
| shift-bit | `sra` | 1 | 12: 1 | 12: 1 |
| shift-bit | `srl` | 24 | 14: 24 | 14: 24 |

The same family often has a different length on the two chips.
`iadd32` is 12 bytes in all 87 G17G rows and 4, 6, 8, or 12 bytes on
G18G. `lddev` is 8 to 16 bytes on G17G and 10 or 16 bytes on G18G.
So an emitter must take the G18G length from the AGX3D table, not
from the G17G form.

## Not covered

The vectors hold no generic `barrier` form. `pixwait` is the only wait
family here. Field meanings stay unnamed.
