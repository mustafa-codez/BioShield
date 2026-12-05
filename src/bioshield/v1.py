"""BioShield v1 / "Cyber Edition" -- faithful port of the legacy demo (index.html).

KEPT AS AN ATTACK BASELINE. NOT SECURE. Do not use for real data.

Algorithm (matches the browser demo exactly):
  * UTF-8 bytes -> 4 bases per byte, symbols A,C,G,T = 0,1,2,3.
  * Key stream: mode "1" -> one shift (c mod 4) per key byte;
                mode "4" -> four shifts (the four 2-bit groups) per key byte.
  * Output base i = (plain_i + key_shift[i mod len] + salt[i mod 4]) mod 4.
  * Four random salt bases (8 bits) are prepended in the clear.
"""
import secrets
from . import dna


def key_shifts(key: str, mode: str = "4") -> list[int]:
    kb = key.encode("utf-8")
    if mode == "1":
        return [c % 4 for c in kb]
    if mode == "4":
        return [s for c in kb for s in ((c >> 6) & 3, (c >> 4) & 3, (c >> 2) & 3, c & 3)]
    raise ValueError("mode must be '1' or '4'")


def encrypt(plaintext: str, key: str, mode: str = "4", salt: list[int] | None = None) -> str:
    salt = salt if salt is not None else [secrets.randbelow(4) for _ in range(4)]
    ks = key_shifts(key, mode)
    out = [dna.ALPHABET[q] for q in salt]
    pos = 0
    for byte in plaintext.encode("utf-8"):
        for sh in (6, 4, 2, 0):
            q = (byte >> sh) & 3
            k = ks[pos % len(ks)] if ks else 0
            out.append(dna.ALPHABET[(q + k + salt[pos % 4]) % 4])
            pos += 1
    return "".join(out)


def decrypt(strand: str, key: str, mode: str = "4") -> str:
    idx = [dna.ALPHABET.index(c) for c in strand]
    salt, body = idx[:4], idx[4:]
    ks = key_shifts(key, mode)
    plain = [(q - (ks[p % len(ks)] if ks else 0) - salt[p % 4]) % 4 for p, q in enumerate(body)]
    data = bytes((plain[i] << 6) | (plain[i + 1] << 4) | (plain[i + 2] << 2) | plain[i + 3]
                 for i in range(0, len(plain), 4))
    return data.decode("utf-8", errors="replace")      # NOTE: wrong key still "decodes" silently
