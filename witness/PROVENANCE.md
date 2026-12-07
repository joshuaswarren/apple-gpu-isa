# Witness provenance

The 16 programs are Apple's Metal compiler output for the same eight
compute functions on `applegpu_g17g` and `applegpu_g18g`. They come from
joshuaswarren/mesa-1 commit `465f8d6ae93d2ad6f53ea141eddd7ddf16e8cb52`.
That commit records toolchain 27.2.47.0 (metal 32023.922).

`vectors/agx3d_transcode_vectors.c` comes from mesa-1 commit
`05b8b54a299265202abb309eb5c0e295214aa119`. It holds 630 G17G and G18G
instruction pairs that Apple compiled from the same Metal source.

Both files are MIT licensed upstream.

| File | SHA-256 |
|---|---|
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_bfloat.g17g.bin` | `50c9d7ca04914b7695ac2c43546e269284a1ef3bc63c7b6b5058d2b4c6d8b972` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_bfloat.g18g.bin` | `87a63fef7663ac5783fabf263fce0d25a1f69f9932031421be6b1cced3a44311` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_float.g17g.bin` | `a10c08a765578cf95633e36c0dffc6f899491021af2f82bb5538238ec9bc8c6c` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_float.g18g.bin` | `929ec3e4c7c5304bce2063687676310ddca032719965cb3b1fb0cc198dd3d44d` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_half.g17g.bin` | `7ce981256a30f0c185881fb354d3fad6451110667eee9fb51f8b697490f2c67a` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_half.g18g.bin` | `36f627837745922ae7cf0278059daf45d8e350a00d99e8a9eceb27805325afcd` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_half_chain.g17g.bin` | `05758090597abe1de9ac9a629804f9e57f6bd022fecb4bdd884fda14a6e33a4e` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_half_chain.g18g.bin` | `19d3a830fedf278b9ebf33dc9e716541f1e2272d03f72cc65763e1cd4fbfc945` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_half_f32acc.g17g.bin` | `ef64463a26a51736d56517557f299443dbfcafb534a66d0689e73defee5b655b` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_half_f32acc.g18g.bin` | `7dffb9ed2eab7a320d3aa8827ad6120b1179d8a412eba1687f770bc32803e1ce` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_half_mul.g17g.bin` | `94f7caeba2ffaf61ba0ddcf85fe9510fc1877a6de9f5b3d2d15e1998081f7849` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_half_mul.g18g.bin` | `e9dbb1ecf0dfcb1c2d0076eb4910401e52407361e27976461dd4b96db9d35324` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_half_noload.g17g.bin` | `78524fcfa70fc486606bc228fd0d34370342dfe1a09484d036048b06caa27802` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_half_noload.g18g.bin` | `56053f5c6701ab92c0493ca3959442716b2808273e279e7696ace1f47dcd0b08` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_half_single.g17g.bin` | `4ed1eaa47a1d23ed1ab61818fab2b9d560424c80c03243810d982779ec5ce293` |
| `witness/probe.m6-simdgroup-matrix-reference.m6_sgm_half_single.g18g.bin` | `364e7a3167534e14ed05b4f1ba6f5efb14347b9c05e80dbda1b4c770d46d8723` |
