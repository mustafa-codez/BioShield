"""Substitution gate (spec 6.1 / failure criterion 'Substitution'): characterise candidates before integration."""
import numpy as np
from common import *

AES = sbox.aes_sbox()


def lane_shift_byte(k):
    """The v1 substitution as an 8-bit map: add key bits (4 lanes of 2 bits) mod 4 per lane."""
    out = []
    for x in range(256):
        r = 0
        for sh in (6, 4, 2, 0):
            r |= ((((x >> sh) & 3) + ((k >> sh) & 3)) % 4) << sh
        out.append(r)
    return out


def props(s):
    return dict(bijective=sbox.is_bijective(s), affine=sbox.is_affine(s), degree=sbox.algebraic_degree(s),
                nonlinearity=sbox.nonlinearity(s), diff_uniformity=sbox.differential_uniformity(s))


rows = {"AES S-box": props(AES)}
def small_props(f):
    """Generic n-bit (n=2) measurements, computed not assumed."""
    n = len(f); bits = n.bit_length() - 1
    du = max(sum(1 for x in range(n) if f[x] ^ f[x ^ dx] == dy) for dx in range(1, n) for dy in range(n))
    nl = n
    for b in range(1, n):
        w = max(abs(sum((-1) ** (bin(b & f[x]).count("1") + bin(a & x).count("1")) for x in range(n))) for a in range(n))
        nl = min(nl, (n - w) // 2)
    return dict(bijective=len(set(f)) == n, affine=sbox.is_affine(f), nonlinearity=nl, diff_uniformity=du)


one = [small_props([(x + s) % 4 for x in range(4)]) for s in range(4)]
assert all(p["affine"] and p["nonlinearity"] == 0 for p in one)
rows["v1 base-shift, one base (2-bit symbol), shifts 0-3"] = one[1] | {"degree": 1}
shifts = [props(lane_shift_byte(k)) for k in (0x1B, 0xA7, 0xFF, 0x4C)]
rows["v1 base-shift on a byte (4 lanes), 4 sample keys"] = shifts[0]
assert all(p["affine"] and p["degree"] == 1 and p["nonlinearity"] == 0 for p in shifts)

N = 1000
DU, NL, DEG = [], [], []
for seed in range(N):
    s = sbox.keyed_sbox(seed)
    DU.append(sbox.differential_uniformity(s)); NL.append(sbox.nonlinearity(s)); DEG.append(sbox.algebraic_degree(s))
DU, NL, DEG = map(np.array, (DU, NL, DEG))
rows[f"{N} keyed random S-boxes (Fisher-Yates)"] = dict(
    diff_uniformity_mean=float(DU.mean()), diff_uniformity_min=int(DU.min()), diff_uniformity_max=int(DU.max()),
    nonlinearity_mean=float(NL.mean()), nonlinearity_min=int(NL.min()), nonlinearity_max=int(NL.max()),
    degree_mean=float(DEG.mean()), share_worse_than_aes_du=float((DU > 4).mean()), share_worse_than_aes_nl=float((NL < 112).mean()))
for k, v in rows.items():
    print(k, v)

fig, axs = plt.subplots(1, 3, figsize=(13, 3.9))
axs[0].hist(DU, bins=np.arange(DU.min() - .5, DU.max() + 1.5, 2), color=C["grey"], edgecolor="white")
axs[0].axvline(4, color=C["modea"], lw=2); axs[0].text(4.1, axs[0].get_ylim()[1] * .85, "AES = 4", color=C["modea"], fontsize=9)
axs[0].axvline(256, color=C["v1"], lw=2) if False else None
axs[0].set_xlabel("differential uniformity (lower is better)"); axs[0].set_title("Random keyed S-boxes")
axs[1].hist(NL, bins=np.arange(NL.min() - .5, NL.max() + 1.5, 1), color=C["grey"], edgecolor="white")
axs[1].axvline(112, color=C["modea"], lw=2); axs[1].text(111, axs[1].get_ylim()[1] * .85, "AES = 112", color=C["modea"], fontsize=9, ha="right")
axs[1].set_xlabel("nonlinearity (higher is better)"); axs[1].set_title("A random S-box is not assumed good")
cats = ["v1 base-shift\n(byte, any key)", "random keyed\nS-box (mean)", "AES S-box"]
vals = [0, NL.mean(), 112]
axs[2].bar(cats, vals, color=[C["v1"], C["grey"], C["modea"]])
for i, v in enumerate(vals): axs[2].text(i, v + 2, f"{v:.0f}", ha="center", fontsize=9.5)
axs[2].set_ylabel("nonlinearity"); axs[2].set_title("Substitution gate verdict")
axs[2].set_ylim(0, 128)
save(fig, "fig05_substitution_gate.png")
dump("substitution_gate.json", rows)
