"""MDS gate: exact mathematical check (the proof) + sampling (implementation validation only)."""
import numpy as np
from common import *

ok, counts = gf256.all_minors_nonzero(mds.M)
bad = [[1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 1], [1, 0, 0, 1]]
bad_ok, _ = gf256.all_minors_nonzero(bad)
bn_good, bn_bad = mds.branch_number_lowweight(mds.M), mds.branch_number_lowweight(bad)
samples = np.array(mds.active_byte_sample(6000, seed=6))
bad_samples = np.array([mds.weight(x) + mds.weight(mds.apply(x, bad)) for x in
                        [[int(v) for v in row] for row in np.random.default_rng(6).integers(0, 256, (6000, 4)) * (np.random.default_rng(7).random((6000, 4)) < .5)] if any(x)])
print("MDS exact:", ok, counts, "| non-MDS:", bad_ok, "| branch (low-wt crosscheck):", bn_good, bn_bad)
print("sample min:", samples.min())

fig, axs = plt.subplots(1, 2, figsize=(11.5, 4))
vals, cnt = np.unique(samples, return_counts=True)
axs[0].bar(vals, cnt, color=C["spn"], width=.65)
axs[0].axvline(5, color=C["dark"], ls="--", lw=1); axs[0].text(5.1, cnt.max() * 1.02, "branch number 5 (proved by minors)", fontsize=8.5)
axs[0].set_xlabel("active bytes = wt(input diff) + wt(output diff)"); axs[0].set_ylabel("trials (of 6,000)")
axs[0].set_title("AES MDS matrix: implementation validation\n(sampling checks the code, it does not prove the minimum)", fontsize=10); axs[0].set_xticks(range(4, 10)); axs[0].set_xlim(3.4, 8.6)
bv, bc = np.unique(bad_samples, return_counts=True)
axs[1].bar(bv, bc, color=C["v1"], width=.65)
axs[1].set_xlabel("active bytes"); axs[1].set_title("Negative control: non-MDS circulant [1 1 0 0]\nminors test fails; branch number drops to 3", fontsize=10); axs[1].set_xticks(range(1, 10))
axs[1].set_xlim(1, 9)
save(fig, "fig06_mds_gate.png")
dump("mds_gate.json", {"aes_mixcolumns_is_mds": ok, "square_submatrices_checked": counts,
                       "total_minors": int(sum(counts.values())), "branch_number_lowweight_crosscheck": bn_good,
                       "sample_min_active_bytes": int(samples.min()),
                       "negative_control_is_mds": bad_ok, "negative_control_branch_number_crosscheck": bn_bad})
