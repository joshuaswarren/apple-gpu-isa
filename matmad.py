#!/usr/bin/env python3
"""Decode, re-encode, and compare AGX3 matrix instructions.

The decoder and encoder are the table walker from joshuaswarren/mesa-1.
Set AGX3_TABLES to its agx3_compose directory. The default is a
mesa-1 checkout at ~/src/mesa-1. The tables must match these hashes.
"""
import hashlib
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TABLES = Path(os.environ.get(
    "AGX3_TABLES",
    Path.home() / "src/mesa-1/src/asahi/compiler/agx3_compose"))
PINNED_COMMIT = "88842f3cae95c92c10000c6957d9065d94f0d05e"
SHA256 = {'agx3c_tables.c': '06124aedac4bdebf1164210b4bf85b6406023ccfc8f320a6b297e777be8ab134', 'agx3d_tables.c': 'd8267c0f0d0467fefd9e4a878997f622ad899cbf5f51279bd39cb16f80639b43', 'agx3_table.py': '92f07eb8bbc60656f7a015277043e6b70e2d814f4a133fbb64fc4e84ee1a84c1'}
SIZES = (2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24)
ISA_FILE = {"g17g": "agx3c_tables.c", "g18g": "agx3d_tables.c"}


def check_tables():
    for name, want in SHA256.items():
        got = hashlib.sha256((TABLES / name).read_bytes()).hexdigest()
        if got != want:
            raise SystemExit(f"{name} sha256 {got} != pinned {want} "
                             f"(mesa-1 {PINNED_COMMIT})")


check_tables()
sys.path.insert(0, str(TABLES))
import agx3_table  # noqa: E402

_T = {isa: agx3_table.load(str(TABLES / f)) for isa, f in ISA_FILE.items()}
_D = {isa: agx3_table.Decoder(t) for isa, t in _T.items()}
_C = {isa: agx3_table.Composer(t) for isa, t in _T.items()}


def decode(isa, raw):
    """(form name, field vector) or None.  The table walker only accepts
    a form whose composer gives back the same bytes."""
    got = _D[isa].decode(raw)
    if got is None:
        return None
    form, fields = got
    return _T[isa]["forms"][form][0], list(fields), form


def encode(isa, form, fields):
    return _C[isa].compose(form, fields)


def stream(isa, data):
    """Tile a program by the smallest size that decodes.  None = no form."""
    out, pc = [], 0
    while pc < len(data):
        for size in SIZES:
            if pc + size > len(data):
                break
            got = decode(isa, data[pc:pc + size])
            if got:
                out.append((pc, data[pc:pc + size], *got))
                pc += size
                break
        else:
            out.append((pc, data[pc:pc + 2], None, None, None))
            pc += 2
    return out


VECTOR = re.compile(r'\s*\{"([^"]+)", "([^"]+)", (\w+), (\d+), (\d+), '
                    r'\{([^}]*)\}, \{([^}]*)\}\}')


def vectors():
    text = (ROOT / "vectors" / "agx3d_transcode_vectors.c").read_text()
    for line in text.splitlines():
        m = VECTOR.match(line)
        if not m:
            continue
        mnem, src, _ign, n17, n18, b17, b18 = m.groups()
        g17 = bytes(int(x, 16) for x in b17.split(","))[:int(n17)]
        g18 = bytes(int(x, 16) for x in b18.split(","))[:int(n18)]
        yield mnem, src, g17, g18
