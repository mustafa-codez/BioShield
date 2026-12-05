"""Fig: BioShield v0 -- a 4-input minterm detector Y = A'BC'D, drawn as a gate graph + Karnaugh map. Truth table is computed."""
import itertools
from common import *
from matplotlib.patches import Rectangle, Circle, Polygon, Arc

tt = {(a, b, c, d): int((not a) and b and (not c) and d) for a, b, c, d in itertools.product([0, 1], repeat=4)}
assert [k for k, v in tt.items() if v] == [(0, 1, 0, 1)]         # single minterm

fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.3), gridspec_kw=dict(width_ratios=[1.25, 1]))
ax = axs[0]; ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.grid(False)
ys = {"A": 5, "B": 3.9, "C": 2.4, "D": 1.3}
for n, y in ys.items():
    ax.text(.2, y, n, fontweight="bold", va="center"); ax.plot([.7, 4.4 if n in "AC" else 6], [y, y], color=C["dark"], lw=1.4)
for n in "AC":
    y = ys[n]; ax.add_patch(Polygon([[2.3, y - .45], [2.3, y + .45], [3.4, y]], fc="#f3f4f6", ec=C["dark"])); ax.add_patch(Circle((3.5, y), .1, fc="white", ec=C["dark"]))
    ax.plot([3.6, 6], [y, y], color=C["dark"], lw=1.4); ax.text(2.55, y + .62, "NOT", fontsize=7.5, color=C["grey"])
ax.add_patch(Rectangle((6, .8), 1.6, 4.7, fc="#e5e7eb", ec=C["dark"]))
ax.add_patch(Arc((7.6, 3.15), 2.4, 4.7, theta1=-90, theta2=90, ec=C["dark"], fc="#e5e7eb"))
ax.text(7.2, 3.15, "4-input\nAND", ha="center", va="center", fontweight="bold", fontsize=9)
ax.plot([8.8, 9.6], [3.15, 3.15], color=C["dark"], lw=1.6); ax.text(9.7, 3.15, "Y", fontweight="bold", va="center")
ax.text(5, .1, "Y = A'BC'D", ha="center", fontsize=10.5, fontweight="bold"); ax.set_title("BioShield v0: gate-level graph")
ax = axs[1]; ax.grid(False)
cd = [(0, 0), (0, 1), (1, 1), (1, 0)]; ab = [(0, 0), (0, 1), (1, 1), (1, 0)]
for r, (a, b) in enumerate(ab):
    for c, (cc, d) in enumerate(cd):
        v = tt[(a, b, cc, d)]
        ax.add_patch(Rectangle((c, 3 - r), 1, 1, fc=C["dark"] if v else "white", ec=C["grey"]))
        ax.text(c + .5, 3 - r + .5, v, ha="center", va="center", color="white" if v else C["dark"], fontweight="bold")
for i, (a, b) in enumerate(ab): ax.text(-.15, 3 - i + .5, f"{a}{b}", ha="right", va="center", fontsize=9)
for i, (c, d) in enumerate(cd): ax.text(i + .5, 4.15, f"{c}{d}", ha="center", fontsize=9)
ax.text(2, 4.6, "CD", ha="center", fontsize=9, fontweight="bold"); ax.text(-.75, 2, "AB", rotation=90, va="center", fontsize=9, fontweight="bold")
ax.set_xlim(-1, 4.2); ax.set_ylim(-.2, 4.9); ax.axis("off"); ax.set_title("Karnaugh map: a single 1 at ABCD = 0101")
save(fig, "fig13_v0_logic_gate.png")
