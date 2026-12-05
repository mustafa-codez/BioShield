"""Shared helpers: plotting style, output paths, vectorised cipher primitives for the experiments."""
import json, pathlib, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
FIG = ROOT / "docs" / "figures"
RES = ROOT / "research" / "results"
FIG.mkdir(parents=True, exist_ok=True); RES.mkdir(parents=True, exist_ok=True)

from bioshield import gf256, sbox, mds  # noqa: E402

C = dict(v1="#c0392b", byte="#e08e0b", spn="#1f6fb2", modea="#2e8b57", grey="#6b7280", dark="#111827", light="#e5e7eb")
plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight", "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": "#e5e7eb", "grid.linewidth": .8,
    "axes.edgecolor": "#374151", "axes.titleweight": "bold", "axes.titlesize": 11.5, "axes.labelsize": 10,
    "font.size": 10, "legend.frameon": False, "figure.facecolor": "white",
})


def save(fig, name):
    fig.savefig(FIG / name)
    plt.close(fig)
    print("wrote", FIG / name)


def dump(name, obj):
    (RES / name).write_text(json.dumps(obj, indent=2, default=float))
    print("wrote", RES / name)


# ---- vectorised 32-bit-block primitives (state = (T,4) uint8) ----
_MUL = np.array([[gf256.mul(a, b) for b in range(256)] for a in range(4)], dtype=np.uint8)  # rows: *0..*3
_MUL2, _MUL3 = np.array([gf256.mul(2, b) for b in range(256)], np.uint8), np.array([gf256.mul(3, b) for b in range(256)], np.uint8)
_POP8 = np.array([bin(i).count("1") for i in range(256)], np.uint8)


def mixcolumn(s):
    """Apply the AES MixColumns circulant [2 3 1 1] to every row of s (T,4)."""
    a, b, c, d = s[:, 0], s[:, 1], s[:, 2], s[:, 3]
    return np.stack([_MUL2[a] ^ _MUL3[b] ^ c ^ d,
                     a ^ _MUL2[b] ^ _MUL3[c] ^ d,
                     a ^ b ^ _MUL2[c] ^ _MUL3[d],
                     _MUL3[a] ^ b ^ c ^ _MUL2[d]], axis=1).astype(np.uint8)


def bits_flipped(x, y):
    """Number of differing bits between two (T,4) uint8 states."""
    return _POP8[x ^ y].sum(axis=1)


def shift_lanes(s, k):
    """v1 base-shift on a 32-bit block: each byte = 4 two-bit bases; add per-lane key shift k (T,16) mod 4."""
    T = s.shape[0]
    lanes = np.stack([(s >> sh) & 3 for sh in (6, 4, 2, 0)], axis=2).reshape(T, 16)   # (T,16) base values
    out = (lanes + k) % 4
    o = out.reshape(T, 4, 4)
    return ((o[:, :, 0] << 6) | (o[:, :, 1] << 4) | (o[:, :, 2] << 2) | o[:, :, 3]).astype(np.uint8)


def ci95(x):
    x = np.asarray(x, float)
    h = 1.96 * x.std(ddof=1) / np.sqrt(len(x))
    return float(x.mean() - h), float(x.mean() + h)
