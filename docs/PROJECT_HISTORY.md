# Project history: from one logic gate to a reproducible study

![evolution](figures/fig12_project_evolution.png)

Each stage kept its documents, and the failures are kept on purpose: they are the research data.

## v0: a logic gate
BioShield started as a 4-input, 1-output **minterm detector**, `Y = A'BC'D`, built from NOT gates on A and C feeding one
4-input AND: it outputs 1 only for `ABCD = 0101`. The DNA direction grew from the observation that four bases can form an
endless number of combinations.

![v0](figures/fig13_v0_logic_gate.png)

## v1 → v2 "Cyber Edition": a DNA toy you can attack
* UTF-8 → bytes → **2 bits per base** (A=00, C=01, G=10, T=11), 4 bases per byte, reversible (v1 had mapped one base per character: lossy).
* A **secret-key shift wheel** rotates each base around A→C→G→T (1 shift per key letter, or 4 shifts using all 8 bits).
* **Four random salt bases** are placed up front. They are public, so they add variety, not secrecy.
* **Break It lab:** brute-force of short keys and the **Smart attack** (frequency analysis).
* Code: [`index.html`](../index.html) (live demo) and a faithful Python port in [`src/bioshield/v1.py`](../src/bioshield/v1.py).

## STRIDE threat assessment + confusion-vs-diffusion study
Document: [`proposals/00_BioShield_STRIDE_Threat_Modelling.pdf`](proposals/00_BioShield_STRIDE_Threat_Modelling.pdf).
Five trust boundaries (B1–B5), seven assets, **23 threats** across the six STRIDE categories, a validation checklist
(BS-V01…V10) and a documentation structure. Its four cryptographic conclusions:

1. DNA encoding is a reversible representation, not encryption.
2. The shift gives confusion only; one-bit changes stay local; this is what the Smart attack exploits.
3. Four salt bases carry only 8 bits.
4. Nothing authenticates the output.

It recommended **AES-256-GCM first, DNA encoding of the ciphertext afterwards**, which became Mode A.

## v3 proposal (six-key architecture)
Documents: [`01_…SixKey.pdf`](proposals/01_BioShield_v3_Original_Proposal_SixKey.pdf) and the [black-and-white print version](proposals/01b_BioShield_v3_Original_Proposal_print_BW.pdf).
A keyed substitution-permutation cipher with a GF(2⁸) MDS diffusion layer and per-round keys; one root secret expanded by
HKDF into **six** keys (sub, sched, nonce, mac, map, bind); HMAC integrity; DNA-formatted output; an optional post-quantum layer
(hybrid ML-KEM + X25519, ML-DSA / SLH-DSA); evaluation against v1 and AES-256-GCM; a 32-week plan.

## Critical assessment and remediation
Document: [`02_…Critical_Assessment_and_Remediation.docx`](proposals/02_BioShield_Critical_Assessment_and_Remediation.docx).
A deliberate self-audit. What it kept: documenting failure, AES-256-GCM as Mode A, the STRIDE model, an evaluation
methodology. What it corrected:

| Original claim | Correction |
|---|---|
| The base-shift can serve as the confusion stage | Characterise it first (substitution gate); it may be affine |
| Simulation verifies the MDS branch number | Branch number is proved mathematically; simulation only validates code |
| One framework diagram = a cipher | Write a complete specification first (state, S-box, schedule, rounds, decryption) |
| Six keys | Key separation is right; the number six was not justified. Keep only keys with concrete roles |
| Salt / nonce conflated; 96-bit-nonce comparison | Separate roles; the quantity that matters is collision probability |
| Statistical key-correlation test | Cannot show cryptographic independence; replaced by label/context tests |
| "Residual risk: none for tag-verified data" | No category has zero residual risk |
| PQC as a core stage | Optional, modular; ML-KEM gives key establishment, not authentication |

## Revised proposal
Document: [`03_BioShield_Revised_Proposal.pdf`](proposals/03_BioShield_Revised_Proposal.pdf).
Reframed as *"A Reproducible Cryptanalytic Study of a DNA-Inspired Cipher Design"*: Mode A (deliberately boring) + Mode B
(object of study), a role-based KDF, a formally specified container, four separate evaluation categories, **failure
criteria fixed before evaluation**, a specification freeze at week 12, and success defined as honest reporting, not as a secure cipher.

## This repository
Implements everything in the revised plan that does not depend on the unwritten Mode B specification, regenerates every figure
from code, and corrects one number (F1 erratum in [FINDINGS](FINDINGS.md)).
