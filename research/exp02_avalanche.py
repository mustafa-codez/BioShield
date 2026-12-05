"""Avalanche + dependency + deterministic-differential analysis on a 32-bit block.

Configurations (all measured, 10,000+ trials each; seeds fixed):
  v1-base-shift   : the ACTUAL v1 substitution on a 32-bit block (16 bases, key shift in 0..3 per base)
  byte-subst-only : keyed random byte S-boxes, no mixing (what the earlier ~12% figure is consistent with)
  spn-1..4        : round-key XOR -> byte S-box -> MixColumns, 1..4 rounds (AES S-box and keyed random S-box)
  shift+MDS-1..4  : the proposal's carry-over (base-shift as 'confusion') + MDS rounds
For every config: mean fraction of 32 output bits flipped by one input-bit flip, 95% CI, per-(in,out) bit matrix,
and the fraction of input-bit flips whose output difference is DETERMINISTIC (independent of key and plaintext).
"""
import numpy as np
from common import *

rng = np.random.default_rng(20261)
T_AVAL = 10_000                      # trials for histograms
T_PER_BIT = 600                      # trials per input bit for the 32x32 dependency matrix
AES = np.array(sbox.aes_sbox(), np.uint8)
KEYED = [np.array(sbox.keyed_sbox(1000 + i), np.uint8) for i in range(4)]


def round_fn(s, rk, kind):
    s = s ^ rk
    if kind == "aes":
        s = AES[s]
    else:
        s = np.stack([KEYED[i][s[:, i]] for i in range(4)], axis=1)
    return mixcolumn(s)


def make_cipher(name, rounds=1):
    def f(x, key_rng_state):
        T = x.shape[0]
        if name == "v1-base-shift":
            return shift_lanes(x, key_rng_state["lanes"](T))
        if name == "byte-subst-only":
            return np.stack([KEYED[i][x[:, i]] for i in range(4)], axis=1)
        if name.startswith("spn"):
            s = x
            for _ in range(rounds):
                s = round_fn(s, key_rng_state["rk"](T), "aes")
            return s
        if name.startswith("shift+MDS"):
            s = x
            for _ in range(rounds):
                s = shift_lanes(s ^ key_rng_state["rk"](T), key_rng_state["lanes"](T))
                s = mixcolumn(s)
            return s
    return f


def keyrng(fixed_key):
    """If fixed_key: key material constant across the batch (needed to test determinism of differentials)."""
    if fixed_key:
        L = rng.integers(0, 4, (1, 16)); R = rng.integers(0, 256, (1, 4), dtype=np.uint8)
        return {"lanes": lambda T: np.repeat(L, T, 0), "rk": lambda T: np.repeat(R, T, 0)}
    return {"lanes": lambda T: rng.integers(0, 4, (T, 16)), "rk": lambda T: rng.integers(0, 256, (T, 4), dtype=np.uint8)}


def flip_bit(x, bitidx):
    y = x.copy()
    bi = np.asarray(bitidx)
    y[np.arange(len(x)), bi // 8] ^= (1 << (7 - bi % 8)).astype(np.uint8)
    return y


def measure(name, rounds=1):
    f = make_cipher(name, rounds)
    # --- avalanche distribution: random plaintext, random key per trial, random input bit ---
    kr = keyrng(False)
    x = rng.integers(0, 256, (T_AVAL, 4), dtype=np.uint8)
    # same key for x and x' => draw key once per trial by seeding via closure
    lanes = kr["lanes"](T_AVAL); rk = kr["rk"](T_AVAL)
    frozen = {"lanes": lambda T: lanes, "rk": lambda T: rk}
    bi = rng.integers(0, 32, T_AVAL)
    frac = bits_flipped(f(x, frozen), f(flip_bit(x, bi), frozen)) / 32
    # --- dependency matrix P(out bit j | in bit i) ---
    M = np.zeros((32, 32))
    for i in range(32):
        xx = rng.integers(0, 256, (T_PER_BIT, 4), dtype=np.uint8)
        la, rr = kr["lanes"](T_PER_BIT), kr["rk"](T_PER_BIT)
        fz = {"lanes": lambda T, la=la: la, "rk": lambda T, rr=rr: rr}
        d = f(xx, fz) ^ f(flip_bit(xx, np.full(T_PER_BIT, i)), fz)
        M[i] = np.unpackbits(d, axis=1).mean(axis=0)
    # --- determinism: with ONE fixed key, is the output difference identical for every plaintext? ---
    kf = keyrng(True)
    det = 0
    for i in range(32):
        xx = rng.integers(0, 256, (400, 4), dtype=np.uint8)
        d = f(xx, kf) ^ f(flip_bit(xx, np.full(400, i)), kf)
        det += int((d == d[0]).all())
    return dict(frac=frac, M=M, mean=float(frac.mean()), ci=ci95(frac), std=float(frac.std()),
                min_dep=float(M.min()), full_dep=bool((M > 0).all()), deterministic_diff_fraction=det / 32)


CONFIGS = [("v1-base-shift", 1), ("byte-subst-only", 1)] + [("spn", r) for r in (1, 2, 3, 4)] + \
          [("shift+MDS", r) for r in (1, 2, 3, 4)]
R = {}
for name, r in CONFIGS:
    key = f"{name}-{r}" if name in ("spn", "shift+MDS") else name
    R[key] = measure(name, r)
    print(f"{key:18s} mean={R[key]['mean']:.4f} ci={R[key]['ci'][0]:.4f}..{R[key]['ci'][1]:.4f} "
          f"full_dep={R[key]['full_dep']} det_diff={R[key]['deterministic_diff_fraction']:.2f}")

# ------------------- figure A: histograms -------------------
fig, ax = plt.subplots(figsize=(8.4, 4.3))
bins = np.linspace(0, 1, 33)
for key, col, lab in [("v1-base-shift", C["v1"], "v1 base-shift (actual v1 substitution)"),
                      ("byte-subst-only", C["byte"], "byte S-box, no mixing"),
                      ("spn-1", C["spn"], "S-box + MDS, 1 round")]:
    ax.hist(R[key]["frac"], bins=bins, alpha=.72, color=col, label=f"{lab}  (mean {R[key]['mean']*100:.1f}%)", edgecolor="white", lw=.4)
ax.axvline(.5, color=C["dark"], ls="--", lw=1, label="50% reference (SAC)")
ax.set_xlabel("fraction of the 32 output bits flipped by a single input-bit flip")
ax.set_ylabel(f"trials (of {T_AVAL:,})")
ax.set_title("Avalanche: confusion-only vs confusion + MDS diffusion")
ax.set_ylim(0, 9800); ax.legend(loc="upper right", fontsize=8.5)
save(fig, "fig02_avalanche_histograms.png")

# ------------------- figure B: dependency maps -------------------
fig, axs = plt.subplots(1, 3, figsize=(12.6, 4.4))
for ax, key, title in zip(axs, ["v1-base-shift", "byte-subst-only", "spn-1"],
                          ["v1 base-shift\n(2-bit blocks)", "byte S-box, no mixing\n(8-bit blocks)", "S-box + MDS, 1 round"]):
    im = ax.imshow(R[key]["M"], vmin=0, vmax=1, cmap="magma", origin="upper")
    ax.set_title(title, fontsize=10.5); ax.set_xlabel("output bit"); ax.grid(False)
    ax.set_xticks([0, 8, 16, 24]); ax.set_yticks([0, 8, 16, 24])
axs[0].set_ylabel("input bit")
cb = fig.colorbar(im, ax=axs, shrink=.8, pad=.02); cb.set_label("P(output bit flips | input bit flipped)")
fig.suptitle("Bit-dependency maps (32-bit block, 600 trials per input bit)", fontweight="bold", y=1.02)
save(fig, "fig03_dependency_maps.png")

# ------------------- figure C: rounds -------------------
fig, axs = plt.subplots(1, 2, figsize=(11.2, 4.1))
rs = [1, 2, 3, 4]
for key_fmt, col, lab in [("spn-{}", C["spn"], "S-box + MDS"), ("shift+MDS-{}", C["v1"], "v1 base-shift + MDS")]:
    ys = [R[key_fmt.format(r)]["mean"] for r in rs]
    lo = [R[key_fmt.format(r)]["ci"][0] for r in rs]; hi = [R[key_fmt.format(r)]["ci"][1] for r in rs]
    axs[0].plot(rs, ys, "o-", color=col, lw=2, label=lab); axs[0].fill_between(rs, lo, hi, color=col, alpha=.18)
    axs[1].plot(rs, [R[key_fmt.format(r)]["deterministic_diff_fraction"] for r in rs], "o-", color=col, lw=2, label=lab)
axs[0].axhline(.5, color=C["dark"], ls="--", lw=1); axs[0].set_ylim(0, .7)
axs[0].set_xlabel("rounds"); axs[0].set_ylabel("mean fraction of bits flipped (95% CI)"); axs[0].set_xticks(rs)
axs[0].set_title("Avalanche vs rounds"); axs[0].legend()
axs[1].set_ylim(-.05, 1.05); axs[1].set_xticks(rs); axs[1].set_xlabel("rounds")
axs[1].set_ylabel("share of input-bit flips with a\nDETERMINISTIC output difference")
axs[1].set_title("Good avalanche is not security:\nthe affine 'confusion' keeps differentials deterministic"); axs[1].legend()
save(fig, "fig04_rounds_and_determinism.png")

dump("avalanche.json", {k: {kk: vv for kk, vv in v.items() if kk not in ("frac", "M")} | {"trials": T_AVAL} for k, v in R.items()})
np.save(RES / "dependency_matrices.npy", np.stack([R[k]["M"] for k in ["v1-base-shift", "byte-subst-only", "spn-1"]]))
