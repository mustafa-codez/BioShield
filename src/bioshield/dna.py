"""DNA representation layer.

A deterministic, public, interoperable mapping of bytes <-> {A,C,G,T}
(2 bits per base, 4 bases per byte, big-endian within the byte).
It provides NO confidentiality. Security must never depend on this mapping.
"""
from .errors import FormatError

ALPHABET = "ACGT"                      # A=00 C=01 G=10 T=11
_REV = {c: i for i, c in enumerate(ALPHABET)}
_ENC = [ALPHABET[(b >> 6) & 3] + ALPHABET[(b >> 4) & 3] + ALPHABET[(b >> 2) & 3] + ALPHABET[b & 3]
        for b in range(256)]


def encode(data: bytes) -> str:
    """bytes -> DNA string (4 bases per byte)."""
    return "".join(_ENC[b] for b in data)


def decode(strand: str) -> bytes:
    """DNA string -> bytes. Rejects any character outside A/C/G/T and bad lengths."""
    if len(strand) % 4:
        raise FormatError("strand length must be a multiple of 4")
    try:
        q = [_REV[c] for c in strand]
    except KeyError:
        raise FormatError("invalid character in strand") from None
    return bytes((q[i] << 6) | (q[i + 1] << 4) | (q[i + 2] << 2) | q[i + 3]
                 for i in range(0, len(q), 4))


def codons(strand: str) -> str:
    """Display helper: group bases in threes."""
    return " ".join(strand[i:i + 3] for i in range(0, len(strand), 3))


def gc_content(strand: str) -> float:
    return sum(c in "CG" for c in strand) / len(strand) if strand else 0.0
