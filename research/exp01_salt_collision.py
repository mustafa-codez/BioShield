"""Fig. salt-collision: probability that two messages share a salt (birthday bound), 8-bit vs 128-bit salt."""
import numpy as np
from common import *

def p_collision_exact(n, N):
    # exact: 1 - prod_{i<n} (1 - i/N), only for small N
    p = 1.0
    for i in range(n):
        p *= 1 - i / N
    return 1 - p

N8 = 256
n50 = next(n for n in range(1, 300) if p_collision_exact(n, N8) >= .5)
n50_approx = 1.1774 * np.sqrt(N8)
ns = np.unique(np.round(np.logspace(0, 12, 400)).astype(float))
p8 = np.array([p_collision_exact(int(n), N8) if n < 300 else 1.0 for n in ns])
p128 = -np.expm1(-ns * (ns - 1) / (2 * 2.0 ** 128))          # numerically stable birthday bound

fig, ax = plt.subplots(figsize=(8, 4.2))
ax.loglog(ns, np.clip(p8, 1e-30, 1), color=C["v1"], lw=2.2, label="v1 salt: 4 bases = 8 bits")
ax.loglog(ns, np.clip(p128, 1e-30, 1), color=C["modea"], lw=2.2, ls="--", label="proposed salt: 128 bits")
ax.axhline(.5, color=C["grey"], lw=.8, ls=":")
ax.scatter([n50], [.5], color=C["v1"], zorder=5)
ax.annotate(f"50% after {n50} messages", (n50, .5), (n50 * 4, 2e-3), arrowprops=dict(arrowstyle="->", color=C["grey"]), fontsize=9)
ax.set_ylim(1e-30, 3); ax.set_xlim(1, 1e12)
ax.set_xlabel("messages encrypted"); ax.set_ylabel("P(at least one salt collision)")
ax.set_title("Salt collision probability (birthday bound)")
ax.legend(loc="lower right")
save(fig, "fig01_salt_collision.png")
dump("salt_collision.json", {"N_8bit": N8, "n_for_50pct_exact": n50, "n_for_50pct_sqrt_approx": n50_approx,
                             "p_at_2pow64_msgs_128bit": float(-np.expm1(-(2.0**64) ** 2 / (2 * 2.0**128)))})
