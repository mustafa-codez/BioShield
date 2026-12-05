# Findings

Every number below is produced by a script in [`research/`](../research) with a fixed seed and stored in
[`research/results/`](../research/results). Figures are in [`docs/figures/`](figures). Category matters: the project reports
**correctness**, **mathematical characterisation**, **empirical cryptographic evidence** and **application security** separately
and never merges them into one "security score" (see [validation plan](../testing/validation-plan.md)).

Legend: 🔵 mathematical (exact) · 🟠 empirical (sampling, evidence only) · 🟢 implementation correctness · ⚪ scope/limit

## F1 · v1 is confusion without diffusion  🟠
*Script `exp02_avalanche.py` · figs 02, 03 · 10,000 avalanche trials and 600 trials per input bit.*

| 32-bit block configuration | mean output bits flipped (95 % CI) | full bit-dependency |
|---|---|---|
| v1 base-shift (the actual v1 substitution) | 3.9 % (3.89–3.94) | no (diagonal map) |
| byte S-box, no mixing | 12.6 % (12.5–12.7) | no (8-bit blocks) |
| S-box + MDS, 1 round | 50.6 % (50.4–50.8) | yes |
| S-box + MDS, 2–4 rounds | 50.1 / 50.05 / 50.05 % | yes |

The 50 % value is a *reference*, not a pass mark. Good avalanche does not imply security (F3).

### Erratum (found by re-measuring)
The proposal and STRIDE report state that v1 flips "about 12 % of output bits". The measured figure for the **actual v1
base-shift** is **3.9 %**; the 12 % figure matches a **byte-wise S-box** model (12.6 %), which is what the earlier simulation
appears to have used. The *qualitative* conclusion (local, block-diagonal, no diffusion) is unchanged and in fact stronger:
in v1 an input bit affects only its own 2-bit base. Both numbers are reported; the proposal text should be updated.

## F2 · The v1 base-shift is affine, so it cannot be the nonlinear layer  🔵
*Script `exp04_substitution_gate.py` · fig 05 · `tests/test_math_components.py`.*

Adding a constant mod 4 to a 2-bit symbol is an affine map over GF(2)²: for shift +1, `b0' = ¬b0`, `b1' = b1 ⊕ b0`. Measured for
all four shifts: bijective, affine, nonlinearity 0, algebraic degree 1. On a whole byte (four independent lanes) it is affine
over GF(2)⁸ with nonlinearity 0 and differential uniformity 256. Consequence: for any fixed key, **all of v1 is an affine function
of the plaintext bits**, and no number of MDS rounds around it makes it nonlinear. This is exactly the failure the
substitution gate was written to catch ("if it is affine… that is a finding").

## F3 · Good avalanche is not security  🟠
*Script `exp02_avalanche.py` · fig 04.*

With v1 base-shift as the confusion stage, MDS rounds raise avalanche to 21 / 24 / 47 / 40 % (rounds 1–4, key-dependent) yet
**100 %** of the 32 single-bit input differentials produce a *deterministic* output difference for a fixed key (independent of the
plaintext): a probability-1 differential distinguisher. With a real S-box the share is **0 %**. Avalanche statistics would not have
revealed this; the affine check (F2) does.

## F4 · A random S-box is not assumed to be good  🔵
*Script `exp04_substitution_gate.py` · fig 05 · 1,000 Fisher-Yates keyed S-boxes (unbiased shuffle, rejection sampling).*

| | differential uniformity ↓ | nonlinearity ↑ | algebraic degree |
|---|---|---|---|
| AES S-box | 4 | 112 | 7 |
| random keyed S-box (n = 1000) | 10–16 (mean 11.3) | 86–98 (mean 92.7) | 7 |

100 % of the sampled random S-boxes are worse than the AES S-box on both criteria. A keyed S-box is a hypothesis to be tested
against these numbers, not an assumed improvement.

## F5 · The MDS property is proved exactly; simulation only validates code  🔵 🟢
*Script `exp05_mds_gate.py` · fig 06.*

A 4×4 matrix is MDS iff every square submatrix is nonsingular. For the AES MixColumns circulant `[2 3 1 1]` all
16 + 36 + 16 + 1 = **69** minors over GF(2⁸) (poly 0x11B) are nonzero ⇒ branch number **5**. A weight ≤ 2 brute force
cross-check agrees, and the FIPS-197 MixColumns test vector passes. The 6,000-trial histogram (minimum 5) *validates the
implementation*; it cannot establish the minimum. A non-MDS control circulant `[1 1 0 0]` fails the minors test and has branch number 3.

## F6 · The Smart attack recovers v1's key one letter at a time  🟠
*Script `exp06_smart_attack.py` · fig 07 · 60 trials per point, English text windows, random printable keys of 2, 4, 6 bytes.*

| message length (chars) | 20 | 40 | 80 | 160 | 320 | 640 |
|---|---|---|---|---|---|---|
| plaintext recovered, 4-byte key | 55 % | 89 % | 98 % | 100 % | 100 % | 99.6 % |
| key recovered exactly, 4-byte key | 15 % | 73 % | 95 % | 100 % | 100 % | 98 % |

The attack costs ~256·L·n evaluations instead of 256^L: **no diffusion ⇒ the key falls letter by letter**. Index of coincidence
exposes the key length for v1 (peaks at 4, 8, 12); for Mode A it is flat at 1/256. The same attack run blindly on Mode A output
recovers 1.0 % of bytes (chance). A failed attack never proves security; this is a *baseline*, and reduced-round attacks on Mode B
are future work.

## F7 · Salt collisions  🔵
*Script `exp01_salt_collision.py` · fig 01.*

Exact birthday probability for an 8-bit salt reaches 50 % at **20** messages (19 messages: 49.6 %; the √ approximation gives 18.8,
hence "about 19" in the proposal). A 128-bit random salt: ≈ 1.5 × 10⁻¹⁵ at 10¹² messages, ≈ 0.39 at 2⁶⁴ messages. Salt needs
*uniqueness*, not nonce- or key-sized entropy; the earlier salt-vs-key bar chart was removed for that reason.

## F8 · Threat register reconciled from one data source  ⚪
*Script `exp07_threat_register.py` · figs 08–10.*

The earlier figures disagreed (BS-E04 had Critical impact but ranked low). Regenerated from
[`threat-register.csv`](../threat-model/threat-register.csv) with score = likelihood × impact (1–4 scales, preliminary), the top
tier is BS-I02, BS-I03, BS-E04 (Medium × Critical) and BS-I04 (High × High), all 12. These are ratings, not demonstrated exploits.

## F9 · Mode A overhead  🟢
*Script `exp10_benchmark.py` · fig 14 · sandbox timings, see `benchmark.json` for the machine.*

DNA expansion tends to 4.0002 bases/byte (header + tag = 224 bases). With the test KDF profile, Mode A encrypts ≈ 45 MB/s and
**decrypts ≈ 5.5 MB/s**: the pure-Python DNA decode, not AES-GCM, is the bottleneck. PBKDF2 at the default profile costs ≈ 114 ms
per message, which is the actual brake on offline passphrase guessing.

## F10 · Application-security note on the demo  ⚪
`index.html` contains no `localStorage`/`sessionStorage`/`indexedDB`/`eval`/`innerHTML` (test BS-V07), but it **loads web fonts from
fonts.gstatic.com**, an external request that conflicts with the "no external transmission" goal. Self-hosting the fonts would
close BS-E03's residual risk for the demo.

---
## What is *not* established
* Mode B is **not specified or implemented**, so nothing here says anything about its security.
* All 32-bit-block S-box/MDS numbers are *exploratory component measurements* (a 32-bit block alone is ECB-like and has only 2³² codewords).
* No claim is made about resistance to differential/linear cryptanalysis of any custom construction.
