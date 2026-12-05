"""4x4 MDS matrix over GF(2^8): the AES MixColumns circulant [2 3 1 1]. Branch number 5 (optimal)."""
import random
from . import gf256

M = [[2, 3, 1, 1], [1, 2, 3, 1], [1, 1, 2, 3], [3, 1, 1, 2]]


def apply(state: list[int], m=M) -> list[int]:
    out = []
    for row in m:
        v = 0
        for a, x in zip(row, state):
            v ^= gf256.mul(a, x)
        out.append(v)
    return out


def weight(v) -> int:
    return sum(1 for x in v if x)


def branch_number_lowweight(m=M, max_in_weight: int = 2) -> int:
    """Brute-force min wt(x)+wt(Mx) over all nonzero inputs of weight <= max_in_weight.
    A CROSS-CHECK only; the proof is gf256.all_minors_nonzero (exact over all weights)."""
    best = 99
    from itertools import combinations, product
    for w in range(1, max_in_weight + 1):
        for pos in combinations(range(4), w):
            for vals in product(range(1, 256), repeat=w):
                x = [0] * 4
                for p, v in zip(pos, vals):
                    x[p] = v
                best = min(best, w + weight(apply(x, m)))
    return best


def active_byte_sample(trials: int, seed: int = 1) -> list[int]:
    """Implementation validation (NOT a proof): wt(dx)+wt(M dx) for random non-zero input differences.
    Input weight is drawn uniformly from 1..4 so low-weight (worst-case) differences are well sampled."""
    rng = random.Random(seed)
    out = []
    for _ in range(trials):
        w = rng.randint(1, 4)
        pos = rng.sample(range(4), w)
        dx = [0] * 4
        for p in pos:
            dx[p] = rng.randrange(1, 256)
        out.append(w + weight(apply(dx)))
    return out
