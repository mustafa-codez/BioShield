"""Mode A overhead vs raw AES-256-GCM, DNA expansion, and KDF cost. Timings are machine-specific (see JSON)."""
import time, os, platform, secrets
import numpy as np
from common import *
from bioshield import mode_a, dna, container as Cn, kdf
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def best(f, reps=5):
    ts = []
    for _ in range(reps):
        t = time.perf_counter(); f(); ts.append(time.perf_counter() - t)
    return min(ts)

sizes = [1_000, 10_000, 100_000, 1_000_000]
key = AESGCM.generate_key(256); a = AESGCM(key)
rows = []
for n in sizes:
    txt = "a" * n; raw = txt.encode(); nonce = secrets.token_bytes(12)
    t_gcm = best(lambda: a.encrypt(nonce, raw, b"hdr"))
    t_dna = best(lambda: dna.encode(raw + b"x" * 56))
    s = mode_a.encrypt(txt, "pw", profile=0xF0, allow_test_profile=True)
    t_a = best(lambda: mode_a.encrypt(txt, "pw", profile=0xF0, allow_test_profile=True), 3)
    t_d = best(lambda: mode_a.decrypt(s, "pw", allow_test_profile=True), 3)
    rows.append(dict(bytes=n, aesgcm_s=t_gcm, dna_encode_s=t_dna, modeA_encrypt_s_testKDF=t_a, modeA_decrypt_s_testKDF=t_d,
                     strand_bases=len(s), expansion_vs_plaintext=len(s) / n))
    print(rows[-1])
salt = secrets.token_bytes(16)
kdf_cost = {f"profile_{hex(p)}": best(lambda p=p: kdf.root_key("pw", salt, p, True), 3) for p in kdf.KDF_PROFILES}
print(kdf_cost)

fig, axs = plt.subplots(1, 3, figsize=(14.5, 4))
n = np.array([r["bytes"] for r in rows])
axs[0].loglog(n, n / np.array([r["aesgcm_s"] for r in rows]) / 1e6, "o-", color=C["modea"], lw=2, label="AES-256-GCM only")
axs[0].loglog(n, n / np.array([r["dna_encode_s"] for r in rows]) / 1e6, "o-", color=C["byte"], lw=2, label="DNA encode (pure Python)")
axs[0].loglog(n, n / np.array([r["modeA_encrypt_s_testKDF"] for r in rows]) / 1e6, "o-", color=C["spn"], lw=2, label="Mode A end to end (test KDF)")
axs[0].set_xlabel("message size (bytes)"); axs[0].set_ylabel("throughput (MB/s)"); axs[0].set_title("Throughput"); axs[0].legend(fontsize=8)
axs[1].plot(n, [r["expansion_vs_plaintext"] for r in rows], "o-", color=C["spn"], lw=2); axs[1].set_xscale("log")
axs[1].axhline(4, color=C["grey"], ls=":"); axs[1].text(n[-1], 4.15, "asymptote: 4 bases/byte", ha="right", fontsize=8.5, color=C["grey"])
axs[1].set_xlabel("message size (bytes)"); axs[1].set_ylabel("bases per plaintext byte"); axs[1].set_title("Output expansion (header + tag = 224 bases)")
names = ["test\n1k iters", "default\n600k", "strong\n1M"]
vals = [kdf_cost["profile_0xf0"], kdf_cost["profile_0x1"], kdf_cost["profile_0x2"]]
axs[2].bar(names, vals, color=[C["grey"], C["modea"], C["spn"]])
for i, v in enumerate(vals): axs[2].text(i, v * 1.03, f"{v*1000:.0f} ms", ha="center", fontsize=9)
axs[2].set_ylabel("seconds"); axs[2].set_title("PBKDF2-HMAC-SHA256 cost per message\n(the real brake on offline guessing)")
save(fig, "fig14_benchmark.png")
dump("benchmark.json", dict(machine=dict(platform=platform.platform(), python=platform.python_version(), cpus=os.cpu_count()), rows=rows, kdf_seconds=kdf_cost))
