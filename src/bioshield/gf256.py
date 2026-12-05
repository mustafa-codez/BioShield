"""GF(2^8) arithmetic with the AES reduction polynomial x^8 + x^4 + x^3 + x + 1 (0x11B)."""
from itertools import combinations

POLY = 0x11B


def mul(a: int, b: int) -> int:
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        if a & 0x100:
            a ^= POLY
        b >>= 1
    return r


def inv(a: int) -> int:
    if a == 0:
        raise ZeroDivisionError
    r = 1
    for _ in range(254):      # a^254 = a^-1
        r = mul(r, a)
    return r


def det(m: list[list[int]]) -> int:
    """Determinant over GF(2^8) by Gaussian elimination (char 2: no sign changes)."""
    m = [row[:] for row in m]
    n, d = len(m), 1
    for c in range(n):
        p = next((r for r in range(c, n) if m[r][c]), None)
        if p is None:
            return 0
        m[c], m[p] = m[p], m[c]
        d = mul(d, m[c][c])
        iv = inv(m[c][c])
        for r in range(c + 1, n):
            if m[r][c]:
                f = mul(m[r][c], iv)
                m[r] = [x ^ mul(f, y) for x, y in zip(m[r], m[c])]
    return d


def all_minors_nonzero(m: list[list[int]]) -> tuple[bool, dict[int, int]]:
    """True iff EVERY square submatrix is nonsingular (the MDS criterion). Exact, finite check."""
    n = len(m)
    counts: dict[int, int] = {}
    for k in range(1, n + 1):
        for rows in combinations(range(n), k):
            for cols in combinations(range(n), k):
                if det([[m[r][c] for c in cols] for r in rows]) == 0:
                    return False, counts
                counts[k] = counts.get(k, 0) + 1
    return True, counts
