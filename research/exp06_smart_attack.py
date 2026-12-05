"""Smart attack against v1 (mode 4): recovery vs message length, attack cost, and a Mode A negative control."""
import random, math
import numpy as np
from common import *
from bioshield import v1, smart_attack, mode_a

corpus = (ROOT / "research" / "data" / "corpus.txt").read_text()
rnd = random.Random(2026)
LENGTHS = [20, 40, 80, 160, 320, 640]
KEYLENS = [2, 4, 6]
TRIALS = 60
printable = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%"

def window(n):
    i = rnd.randrange(len(corpus) - n)
    return corpus[i:i + n]

rec = {}
for kl in KEYLENS:
    for n in LENGTHS:
        acc = []; keyok = 0
        for _ in range(TRIALS):
            t = window(n); key = "".join(rnd.choice(printable) for _ in range(kl))
            s = v1.encrypt(t, key, "4")
            k, plain, L, _ = smart_attack.attack(s)
            acc.append(sum(a == b for a, b in zip(plain, t.encode())) / len(t))
            keyok += bytes(k) == key.encode()
        rec[(kl, n)] = (float(np.mean(acc)), keyok / TRIALS)
    print(kl, [round(rec[(kl, n)][0], 2) for n in LENGTHS])

# index of coincidence per column count: v1 vs Mode A (true key length 4)
t = window(640); key = "Kx9!"
s_v1 = v1.encrypt(t, key, "4")
s_a = mode_a.encrypt(t, "pw", profile=0xF0, allow_test_profile=True)
def ic_curve(strand_bytes):
    return [smart_attack._ic(strand_bytes, L) for L in range(1, 13)]
ic_v1 = ic_curve(smart_attack.ciphertext_bytes(s_v1))
from bioshield import dna
ic_a = ic_curve(list(dna.decode(s_a)))
# attack run blindly on Mode A output (reinterpreting it as a v1 strand): recovered-plaintext fraction
fracs = []
for _ in range(TRIALS):
    t2 = window(320)
    sa = mode_a.encrypt(t2, "pw", profile=0xF0, allow_test_profile=True)
    k, plain, L, _ = smart_attack.attack(sa)
    tb = t2.encode()
    fracs.append(sum(a == b for a, b in zip(plain, tb)) / len(tb))
print("Mode A blind attack recovery:", np.mean(fracs))

fig, axs = plt.subplots(1, 3, figsize=(15, 4.1))
cols = [C["modea"], C["spn"], C["v1"]]
for kl, col in zip(KEYLENS, cols):
    axs[0].plot(LENGTHS, [rec[(kl, n)][0] * 100 for n in LENGTHS], "o-", color=col, lw=2, label=f"{kl}-byte key")
axs[0].plot(LENGTHS, [np.mean(fracs) * 100] * len(LENGTHS) if False else [100 * np.mean(fracs)] * len(LENGTHS), "--", color=C["grey"], label="same attack on Mode A (320 chars)")
axs[0].set_xscale("log"); axs[0].set_xticks(LENGTHS); axs[0].set_xticklabels(LENGTHS); axs[0].minorticks_off()
axs[0].set_xlabel("message length (characters)"); axs[0].set_ylabel("plaintext bytes recovered (%)")
axs[0].set_title(f"Smart attack on v1 (mode 4), {TRIALS} trials per point"); axs[0].set_ylim(-3, 103); axs[0].legend(fontsize=8.5)
Ls = list(range(1, 13))
axs[1].plot(Ls, ic_v1, "o-", color=C["v1"], lw=2, label="v1 ciphertext")
axs[1].plot(Ls, ic_a, "o-", color=C["modea"], lw=2, label="Mode A (AES-256-GCM)")
axs[1].axhline(1 / 256, color=C["grey"], ls=":", lw=1); axs[1].text(12, 1 / 256 + .002, "random: 1/256", ha="right", fontsize=8.5, color=C["grey"])
axs[1].set_xlabel("guessed key length (bytes)"); axs[1].set_ylabel("mean index of coincidence")
axs[1].set_title("Key length leaks from v1 (true length 4);\nnothing leaks from Mode A"); axs[1].legend(fontsize=8.5)
kls = np.arange(1, 13)
axs[2].semilogy(kls, 256.0 ** kls, "o-", color=C["v1"], lw=2, label="brute force: 256^L keys")
axs[2].semilogy(kls, 256 * kls * 300, "o-", color=C["spn"], lw=2, label="Smart attack: 256 x L x n (n=300 bytes)")
axs[2].set_xlabel("key length L (bytes)"); axs[2].set_ylabel("key-guess evaluations")
axs[2].set_title("Why 'letter by letter' matters:\nexponential becomes linear"); axs[2].legend(fontsize=8.5)
save(fig, "fig07_smart_attack.png")
dump("smart_attack.json", {"trials_per_point": TRIALS, "lengths": LENGTHS,
      "recovery": {f"keylen{kl}": {str(n): {"plaintext_recovered": rec[(kl, n)][0], "key_exactly_recovered": rec[(kl, n)][1]} for n in LENGTHS} for kl in KEYLENS},
      "mode_a_blind_attack_recovery_mean": float(np.mean(fracs)), "ic_v1": ic_v1, "ic_mode_a": ic_a})
