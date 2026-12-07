# f16matmad8x8 and f32matmad8x8 on G17G and G18G

Apple's Metal compiler emits `f16matmad8x8` and `f32matmad8x8` for
`simdgroup_half8x8`, `simdgroup_float8x8`, and `simdgroup_bfloat8x8`
multiply-accumulate on both `applegpu_g17g` (AGX3C) and `applegpu_g18g`
(AGX3D). Both forms are 14 bytes on both chips.

`test_matmad.py` checks every number on this page.

## Same field vector, different wait slot

Each G17G and G18G pair compiled from the same function has the same
field vector, except the scoreboard wait slot.

| Form | G17G wait field | G18G wait field |
|---|---|---|
| `f16matmad8x8` | `f75` = 1 | `f68` = 1 |
| `f32matmad8x8` | `f76` = 1 | `f69` = 1 |

In the bytes, G17G sets bit 3 of byte 0 (`0x2f`). G18G clears it
(`0x27`) and sets bit 2 of byte 1. A matmad with no wait has the same
bytes on both chips. Two witnesses show this: the no-load function,
and the second matmad of a chain.

## Input-type fields

`f26` and `f43` hold the same value in every witness matmad, and the
value is the same on both chips.

| Function | Form | f26, f43 |
|---|---|---|
| float | `f32matmad8x8` | 2 |
| bfloat to float | `f32matmad8x8` | 4 |
| half to float | `f32matmad8x8` | 1 |
| half | `f16matmad8x8` | 0 |
| half, first of a chain | `f16matmad8x8` | 1 |
| half, second of a chain | `f16matmad8x8` | 0 |

The tables do not name these fields. The value for the first matmad
of the half chain is 1, not 0. This page does not explain why.

## Round trip

- 16 witness programs (8 functions, 2 chips) tile with no unknown bytes
  and end with `end`.
- 18 of 18 matmads re-encode to the same bytes through the table
  encoder.
- 630 of 630 distinct G17G and G18G instruction pairs from the
  transcode vectors decode and re-encode to the same bytes on both
  chips. Two of them are matmads. Both have the same bytes on both
  chips.

## Not covered

The fGeMM forms have no witness. Metal 4 tensor ops do not compile
offline. No silicon run is part of this check.

## Run

```sh
AGX3_TABLES=/path/to/mesa-1/src/asahi/compiler/agx3_compose python3 test_matmad.py
```

The tables must be the files from mesa-1 commit
`88842f3cae95c92c10000c6957d9065d94f0d05e`. `matmad.py` checks their
SHA-256 before it loads them.
