"""The "Smart attack": frequency analysis against BioShield v1, mode "4".

Port of the attack in the browser demo:
  1. strip the public salt,
  2. estimate key length L (<= 8 bytes) from the index of coincidence per column,
  3. for each key byte, pick the 8-bit value whose decryption maximises English log-likelihood.
Recovers the key one letter at a time, which is possible because v1 has no diffusion.
"""
import math
from . import dna

_F = [8.167, 1.492, 2.782, 4.253, 12.702, 2.228, 2.015, 6.094, 6.966, 0.153, 0.772, 4.025, 2.406,
      6.749, 7.507, 1.929, 0.095, 5.987, 6.327, 9.056, 2.758, 0.978, 2.36, 0.15, 1.974, 0.074]
_LP = [math.log(0.8 * _F[v - 97] / 100 if 97 <= v <= 122 else 0.17 if v == 32
                else 0.03 / 68 if 32 < v < 127 else 1e-5) for v in range(256)]


def _sub(c: int, k: int) -> int:
    """Per-2-bit-lane subtraction mod 4 (the inverse of the v1 key shift)."""
    r = 0
    for sh in (6, 4, 2, 0):
        r |= ((((c >> sh) & 3) - ((k >> sh) & 3)) % 4) << sh
    return r


def _ic(cb: list[int], L: int) -> float:
    tot = w = 0
    for g in range(L):
        col = cb[g::L]
        n = len(col)
        if n < 2:
            continue
        counts: dict[int, int] = {}
        for v in col:
            counts[v] = counts.get(v, 0) + 1
        tot += sum(c * (c - 1) for c in counts.values())
        w += n * (n - 1)
    return tot / w if w else 0.0


def ciphertext_bytes(strand: str) -> list[int]:
    idx = [dna.ALPHABET.index(c) for c in strand]
    salt, body = idx[:4], idx[4:]
    dig = [(q - salt[p % 4]) % 4 for p, q in enumerate(body)]
    return [(dig[i] << 6) | (dig[i + 1] << 4) | (dig[i + 2] << 2) | dig[i + 3]
            for i in range(0, len(dig) - len(dig) % 4, 4)]


def attack(strand: str, max_len: int = 8):
    """Return (key_bytes, recovered_plaintext_bytes, chosen_length, ic_table)."""
    cb = ciphertext_bytes(strand)
    nb = len(cb)
    ics = [(L, _ic(cb, L)) for L in range(1, min(max_len, nb // 2) + 1)]
    pick = next((L for L, v in ics if v >= 0.055), None) or max(ics, key=lambda t: t[1])[0]
    key = [max(range(256), key=lambda kv: sum(_LP[_sub(c, kv)] for c in cb[g::pick])) for g in range(pick)]
    plain = bytes(_sub(c, key[b % pick]) for b, c in enumerate(cb))
    return key, plain, pick, ics
