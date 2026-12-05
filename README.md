<div align="center">

# 🧬 BioShield

### A reproducible cryptanalytic study of a DNA-inspired cipher design

[![CI](https://github.com/mustafa-codez/BioShield/actions/workflows/ci.yml/badge.svg)](https://github.com/mustafa-codez/BioShield/actions/workflows/ci.yml)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
![tests](https://img.shields.io/badge/tests-54%20passing-brightgreen)
![status](https://img.shields.io/badge/status-research%20prototype-orange)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

**[▶ Live interactive demo](https://mustafa-codez.github.io/BioShield/)** · [Findings](docs/FINDINGS.md) · [Project history](docs/PROJECT_HISTORY.md) · [Threat model](threat-model/STRIDE.md) · [Security limitations](security/security-limitations.md)

</div>

> **Read this first.** BioShield is a **learning and research project, not a secure product.** DNA encoding is a
> *reversible representation*, not encryption. For real data use **Mode A** (AES-256-GCM, a vetted primitive) and treat the
> DNA strand purely as an output *format*. The experimental cipher (Mode B) is an *object of study*: a documented weakness
> is an expected, valid result. Nothing here claims Mode B is secure.

---

## What this repository is

BioShield began as a single logic gate, became a browser toy that rewrites text as A/C/G/T, was attacked and threat-modelled
by its own author, redesigned on paper, and then **audited again** before any new cipher code was written. This repository
keeps the whole trail and turns every claim into something you can re-run:

| | |
|---|---|
| 🧪 **Reproducible experiments** | 10 scripts regenerate all 14 figures and all numbers in `research/results/` from fixed seeds |
| 🔐 **Reference implementation** | DNA layer, faithful port of the legacy v1 cipher + its attack, role-based KDF, canonical container, **Mode A** (AES-256-GCM + DNA) |
| ✅ **54 automated tests** | Known-answer tests (RFC 5869 HKDF, PBKDF2, FIPS-197), the BS-V01…V10 integrity checklist, and mathematical gates |
| 🛡️ **Threat model** | 23-threat STRIDE register as data (CSV), with mitigations, validation links and residual risk |
| 📄 **Full document trail** | Original proposal → STRIDE report → critical assessment → revised proposal, all in [`docs/proposals`](docs/proposals) |

## Headline results (all measured, all reproducible)

<table>
<tr><td width="50%">

**1 · v1 has no diffusion.** One flipped input bit changes only its own 2-bit base. The dependency map is a thin diagonal;
mean avalanche is **3.9 %** against the 50 % SAC reference. Adding a keyed byte S-box with MDS mixing reaches
**50.6 %** and full dependency in one round.

![avalanche](docs/figures/fig02_avalanche_histograms.png)
</td><td width="50%">

![dependency](docs/figures/fig03_dependency_maps.png)

**The Smart attack recovers v1's key letter by letter.** ≥ 98 % of the plaintext at 80 characters, the exact key at 160+;
the same attack on Mode A output recovers ~1 % (chance).

![smart](docs/figures/fig07_smart_attack.png)
</td></tr>
</table>

| Finding | Evidence |
|---|---|
| **The v1 base-shift is affine over GF(2)** (nonlinearity 0, algebraic degree 1) for *every* key, so it can never be the nonlinear layer of an SPN. | [`fig05`](docs/figures/fig05_substitution_gate.png), `tests/test_math_components.py` |
| **Good avalanche ≠ security.** v1-base-shift + MDS rounds reach 21–47 % avalanche, yet **100 %** of single-bit differentials stay deterministic (independent of key and plaintext). | [`fig04`](docs/figures/fig04_rounds_and_determinism.png) |
| **A random S-box is not automatically good.** 1,000 Fisher-Yates keyed S-boxes: differential uniformity 10–16 and nonlinearity 86–98, every one worse than AES (4 and 112). | [`fig05`](docs/figures/fig05_substitution_gate.png) |
| **MDS is proved, not sampled.** All 69 square submatrices of the MixColumns matrix are nonsingular ⇒ branch number 5. Sampling only validates the code. A non-MDS control fails the check. | [`fig06`](docs/figures/fig06_mds_gate.png) |
| **An 8-bit salt collides with 50 % probability after 20 messages**; a 128-bit salt stays negligible (≈ 0.39 even after 2⁶⁴ messages). | [`fig01`](docs/figures/fig01_salt_collision.png) |
| **A paper figure was corrected by re-measurement.** The proposal's "≈ 12 % avalanche" matches a *byte-S-box* model (12.6 %), not the actual base-shift (3.9 %). | [`docs/FINDINGS.md`](docs/FINDINGS.md) |

➡ Every claim, with its limits, is written up in **[docs/FINDINGS.md](docs/FINDINGS.md)**.

## Architecture

```mermaid
flowchart LR
  subgraph A["Mode A — conventional baseline (recommended)"]
    direction LR
    P1[UTF-8 plaintext] --> K1["AES-256-GCM<br/>header = AAD<br/>fresh salt + nonce"] --> D1[DNA encoding<br/>whole container] --> O1[(A/C/G/T strand)]
  end
  subgraph B["Mode B — research cipher (object of study)"]
    direction LR
    P2[plaintext] --> S[Substitution<br/>keyed S-box] --> M["MDS mixing<br/>GF(2^8)"] --> R{{"× R rounds<br/>spec frozen first"}} --> T[MAC over header + ciphertext] --> O2[(strand)]
  end
  KDF["PBKDF2-HMAC-SHA256 → HKDF-Extract → HKDF-Expand<br/>label = BioShield|v|mode|role"] --> A
  KDF --> B
```

The DNA layer is a **public, deterministic encoding** (A=00 C=01 G=10 T=11). No security property depends on it.

## Repository map

```
index.html                 the original single-file web demo (kept at root so GitHub Pages keeps working)
src/bioshield/             reference implementation
  dna.py v1.py smart_attack.py        representation layer · legacy cipher · attack baseline
  kdf.py container.py mode_a.py       role-based KDF · canonical header · AES-256-GCM + DNA
  gf256.py mds.py sbox.py             math components for the Mode B gates
research/                  exp01..exp10: one script per figure/measurement + results/*.json
tests/                     54 tests (KATs, BS-V01..V10, component gates)
threat-model/              STRIDE.md · threat-register.csv · attack-scenarios.md
architecture/ cryptography/ testing/ security/     design docs, validation plan, test results, policy
docs/                      FINDINGS · PROJECT_HISTORY · ROADMAP · figures/ · proposals/ (original PDFs)
```

## Quick start

```bash
git clone https://github.com/mustafa-codez/BioShield.git && cd BioShield
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

make test        # 54 tests
make figures     # regenerate every figure + results/*.json (about 1 minute)
```

```python
from bioshield import mode_a
strand = mode_a.encrypt("meet at dawn", "a long passphrase")   # AES-256-GCM, DNA-encoded container
print(strand[:48], "...", len(strand), "bases")
print(mode_a.decrypt(strand, "a long passphrase"))
```

Tampering is *rejected*, never silently decoded:

```python
from bioshield.errors import AuthenticationError
bad = strand[:300] + ("A" if strand[300] != "A" else "C") + strand[301:]
try: mode_a.decrypt(bad, "a long passphrase")
except AuthenticationError: print("modified strand detected")
```

## Interactive demo (original, v2 "Cyber Edition")

Open `index.html` or visit the [live demo](https://mustafa-codez.github.io/BioShield/). Text → UTF-8 → 4 bases per byte, a key shifts
each base around the A→C→G→T wheel (1 or 4 shifts per key letter), 4 random public salt bases lead the strand. The **Break It**
tab brute-forces short keys and runs the **Smart attack** (frequency analysis). *Never enter a real password.*

Version history: **v1** one base per character (lossy) → **v2 Cyber Edition** reversible 2-bit/base, key modes, salt, attack lab →
**v3 proposal** SPN + MDS + KDF + authentication → **revised** Mode A baseline + spec-first Mode B.

## Honest status

| Component | State |
|---|---|
| DNA representation, v1 port, Smart attack baseline | ✅ implemented and tested |
| Role-based KDF, canonical container, Mode A, BS-V01…V10 | ✅ implemented and tested (Python reference) |
| Substitution gate, MDS gate, diffusion/dependency measurements | ✅ measured |
| STRIDE register as data, reconciled ranking | ✅ |
| Mode B specification (state size, S-box, schedule, rounds, decryption) | ⏳ **not written yet**; frozen at week 12 of the plan |
| Mode B implementation, reduced-round differential/linear attacks | ⏳ follows the frozen spec |
| Browser port of Mode A (Web Crypto) + application-security tests | ⏳ planned |
| Optional PQC extension (ML-KEM + X25519, ML-DSA/SLH-DSA) | 💤 optional, outside core scope |

The 32-bit-block S-box + MDS experiments here are **exploratory component measurements**, not the Mode B specification.
See the [roadmap](docs/ROADMAP.md).

## Cite / license

MIT licensed (see `LICENSE`). Cite via [`CITATION.cff`](CITATION.cff).
