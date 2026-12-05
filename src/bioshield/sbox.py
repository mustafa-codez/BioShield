"""S-box generation and measurement for the substitution gate."""
import random
import numpy as np
from . import gf256


def aes_sbox() -> list[int]:
    def affine(b):
        r = 0
        for i in range(8):
            bit = ((b >> i) ^ (b >> ((i + 4) % 8)) ^ (b >> ((i + 5) % 8)) ^ (b >> ((i + 6) % 8))
                   ^ (b >> ((i + 7) % 8)) ^ (0x63 >> i)) & 1
            r |= bit << i
        return r
    return [affine(gf256.inv(x) if x else 0) for x in range(256)]


def keyed_sbox(seed: int) -> list[int]:
    """Fisher-Yates shuffle. random.Random.randrange uses rejection sampling (unbiased).
    Seeded for REPRODUCIBLE EXPERIMENTS only; a deployed keyed S-box would draw from a CSPRNG/KDF."""
    rng = random.Random(seed)
    s = list(range(256))
    for i in range(255, 0, -1):
        j = rng.randrange(i + 1)
        s[i], s[j] = s[j], s[i]
    return s


def is_bijective(s) -> bool:
    return sorted(s) == list(range(len(s)))


def differential_uniformity(s) -> int:
    n = len(s)
    best = 0
    arr = np.array(s)
    for dx in range(1, n):
        dy = arr ^ arr[np.arange(n) ^ dx]
        best = max(best, int(np.bincount(dy, minlength=n).max()))
    return best


_POP = np.array([bin(i).count("1") & 1 for i in range(256)], dtype=np.int64)


def _hadamard(n: int) -> np.ndarray:
    h = np.array([[1]], dtype=np.int64)
    while h.shape[0] < n:
        h = np.block([[h, h], [h, -h]])
    return h


def nonlinearity(s) -> int:
    """Nonlinearity of an 8-bit S-box: min over non-zero output masks b of NL(b.S(x)),
    NL(f) = (256 - max|Walsh(f)|) / 2."""
    n = len(s)
    arr = np.array(s)
    masks = np.arange(1, n)
    f = 1 - 2 * _POP[(masks[:, None] & arr[None, :])]          # (255, 256) of +-1
    w = np.abs(f @ _hadamard(n)).max()
    return int((n - w) // 2)


def algebraic_degree(s) -> int:
    """Max algebraic degree over the output coordinate functions, via the ANF (Moebius transform)."""
    n = len(s)
    bits = int(np.log2(n))
    deg = 0
    for o in range(bits):
        f = np.array([(v >> o) & 1 for v in s], dtype=np.uint8)
        a = f.copy()
        h = 1
        while h < n:
            for i in range(0, n, h * 2):
                a[i + h:i + 2 * h] ^= a[i:i + h]
            h *= 2
        for m in np.nonzero(a)[0]:
            deg = max(deg, bin(int(m)).count("1"))
    return deg


def is_affine(s) -> bool:
    """S is affine over GF(2) iff S(x)^S(y)^S(x^y)^S(0)==0 for all x,y."""
    n = len(s)
    s0 = s[0]
    return all(s[x] ^ s[y] ^ s[x ^ y] ^ s0 == 0 for x in range(n) for y in range(n))
