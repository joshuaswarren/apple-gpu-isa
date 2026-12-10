# apple-gpu-isa

Tools and tests for the Apple GPU AGX3 instruction encodings.
Every claim here comes from an encoder table or from Apple's own
compiler output. Field meanings that no source states stay unnamed.

Encodings:

| Encoding | Chips |
|---|---|
| AGX3C | G17G, G17S, G17C, G17D (M5 family) |
| AGX3D | G18G (M6) |
| classic AGX | G14 (M2 family) |

## 8x8 matrix instructions

`docs/matmad8x8.md` documents `f16matmad8x8` and `f32matmad8x8` on G17G
and G18G. `test_matmad.py` round-trips 18 matmads from 16 Apple compiler
programs and 630 G17G and G18G instruction pairs.

```sh
python3 test_matmad.py
```

## Instruction families

`docs/families.md` lists 21 compute, load/store, atomic, and wait families. `test_families.py` round-trips their 391 rows on both chips.

## Classic AGX (G14)

`docs/g14.md` documents the M2 family's classic AGX generation and
`test_g14.py` verifies 555 instruction cases byte-exactly against
Mesa's pinned disassembly corpus.

```sh
python3 test_g14.py
```
