"""Fig: revised 10-phase work plan (spec frozen before Mode B is built) and a project-evolution timeline."""
from common import *
from matplotlib.patches import FancyBboxPatch

phases = [("1. Baseline", 1, 3), ("2. Specification", 4, 5), ("3. KDF and format", 6, 8), ("4. Mode A", 9, 11),
          ("5. Mode B", 12, 17), ("6. Correctness and characterisation", 18, 20), ("7. Cryptographic evaluation", 21, 25),
          ("8. Application security", 26, 27), ("9. Benchmark", 28, 29), ("10. Writing", 30, 32)]
fig, ax = plt.subplots(figsize=(10.5, 4.4))
for i, (n, a, b) in enumerate(phases):
    ax.barh(i, b - a + 1, left=a - 1, color=C["spn"] if i not in (0, 4) else (C["v1"] if i == 0 else C["byte"]), edgecolor="white", height=.62)
    ax.text(b, i, f" wk {a}-{b}", va="center", fontsize=8.5)
ax.axvline(11, color=C["dark"], ls="--", lw=1.2); ax.text(11.3, 9.45, "spec freeze (wk 12)", fontsize=8.5)
ax.set_yticks(range(len(phases))); ax.set_yticklabels([p[0] for p in phases]); ax.invert_yaxis()
ax.set_xlim(0, 36); ax.set_xlabel("project week"); ax.set_title("Work plan: the Mode B specification is frozen before it is built")
ax.text(24.5, 0.1, "optional PQC extension\nhas no fixed slot", fontsize=8.5, color=C["grey"])
save(fig, "fig11_workplan.png")

stages = [("v0", "4-input logic gate\nY = A'BC'D", C["grey"]), ("v1", "DNA encoding +\nshift wheel + 4-base salt", C["v1"]),
          ("v2 Cyber\nEdition", "Reversible 2-bit/base,\nkey modes, Break It lab", C["v1"]),
          ("STRIDE +\ndiffusion study", "23 threats; 12% avalanche;\nblock-diagonal map", C["byte"]),
          ("v3 proposal", "SPN + MDS + six-key\nKDF + AEAD", C["spn"]), ("Critical\nassessment", "claims audited;\nspec-first; honesty", C["byte"]),
          ("Revised\nproposal", "Mode A baseline,\nrole-based keys, gates", C["modea"]), ("This repo", "reference code,\nreproducible figures", C["modea"])]
fig, ax = plt.subplots(figsize=(14, 3.1)); ax.axis("off"); ax.set_xlim(0, len(stages)); ax.set_ylim(0, 1)
for i, (t, d, col) in enumerate(stages):
    ax.add_patch(FancyBboxPatch((i + .06, .3), .88, .55, boxstyle="round,pad=0.01,rounding_size=0.04", fc=col, ec="none", alpha=.92))
    ax.text(i + .5, .66, t, ha="center", va="center", color="white", fontweight="bold", fontsize=9.5)
    ax.text(i + .5, .13, d, ha="center", va="center", fontsize=7.8, color=C["dark"])
    if i < len(stages) - 1: ax.annotate("", (i + 1.06, .57), (i + .94, .57), arrowprops=dict(arrowstyle="->", color=C["dark"]))
save(fig, "fig12_project_evolution.png")
