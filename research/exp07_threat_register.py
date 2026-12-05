"""Threat-register figures regenerated from ONE data source (threat-model/threat-register.csv).
This resolves the inconsistency noted in the revised proposal (BS-E04 Critical impact but ranked low)."""
import pandas as pd, numpy as np
from common import *

df = pd.read_csv(ROOT / "threat-model" / "threat-register.csv")
L = {"Low": 1, "Low-Medium": 2, "Medium": 3, "High": 4}
I = {"Low-Medium": 1, "Medium": 2, "High": 3, "Critical": 4}
df["L"] = df.likelihood.map(L); df["I"] = df.impact.map(I); df["score"] = df.L * df.I
assert len(df) == 23
cats = ["Spoofing", "Tampering", "Repudiation", "Information disclosure", "Denial of service", "Elevation of privilege"]
imp_order = ["Low-Medium", "Medium", "High", "Critical"]
imp_col = {"Low-Medium": "#bcd9c4", "Medium": "#f2c94c", "High": "#f2994a", "Critical": "#b3261e"}

# Fig A: stacked counts
fig, ax = plt.subplots(figsize=(9.5, 4.2))
bottom = np.zeros(len(cats))
for imp in imp_order:
    v = np.array([((df.stride == c) & (df.impact == imp)).sum() for c in cats])
    ax.bar(range(len(cats)), v, bottom=bottom, color=imp_col[imp], label=imp, edgecolor="white")
    for i, (b, h) in enumerate(zip(bottom, v)):
        if h: ax.text(i, b + h / 2, int(h), ha="center", va="center", color="white" if imp == "Critical" else C["dark"], fontsize=9, fontweight="bold")
    bottom += v
ax.set_xticks(range(len(cats))); ax.set_xticklabels([c.replace(" ", "\n", 1) for c in cats], fontsize=9)
ax.set_ylabel("threats"); ax.set_title("23 threats by STRIDE category and impact"); ax.legend(title="impact", ncol=4, loc="upper left", fontsize=8.5)
ax.set_ylim(0, 6.2)
save(fig, "fig08_stride_by_category.png")

# Fig B: risk matrix
fig, ax = plt.subplots(figsize=(8.8, 5.2))
for li in range(1, 5):
    for ii in range(1, 5):
        sc = li * ii
        ax.add_patch(plt.Rectangle((ii - .5, li - .5), 1, 1, color=plt.cm.YlOrRd(sc / 18), alpha=.85, ec="white", lw=2))
        ids = df[(df.L == li) & (df.I == ii)].id.str.replace("BS-", "").tolist()
        ax.text(ii, li, "\n".join(" ".join(ids[k:k + 3]) for k in range(0, len(ids), 3)), ha="center", va="center", fontsize=8.5, fontweight="bold")
ax.set_xlim(.5, 4.5); ax.set_ylim(.5, 4.5); ax.grid(False)
ax.set_xticks(range(1, 5)); ax.set_xticklabels(["Low-Medium", "Medium", "High", "Critical"])
ax.set_yticks(range(1, 5)); ax.set_yticklabels(["Low", "Low-Medium", "Medium", "High"])
ax.set_xlabel("impact"); ax.set_ylabel("likelihood"); ax.set_title("Likelihood vs impact (preliminary ratings, IDs without 'BS-')")
save(fig, "fig09_risk_matrix.png")

# Fig C: reconciled ranking, all 23, score = L x I
d = df.sort_values(["score", "I"], ascending=[True, True])
fig, ax = plt.subplots(figsize=(9.5, 7))
ax.barh(d.id, d.score, color=[imp_col[i] for i in d.impact], edgecolor="white")
for y, (sc, name) in enumerate(zip(d.score, d.attack_path)):
    ax.text(sc + .15, y, name[:62] + ("..." if len(name) > 62 else ""), va="center", fontsize=7.2, color=C["dark"])
ax.set_xlim(0, 22); ax.set_xlabel("priority score = likelihood x impact (1-4 scales)")
ax.set_title("Reconciled priority ranking of all 23 threats (one data source)")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=imp_col[i], label=i) for i in imp_order], title="impact", loc="lower right", fontsize=8)
save(fig, "fig10_priority_ranking.png")
df.to_csv(RES / "threat_scores.csv", index=False)
print(df.sort_values("score", ascending=False)[["id", "likelihood", "impact", "score"]].head(8).to_string(index=False))
