# STRIDE threat model

Source document: [`docs/proposals/00_BioShield_STRIDE_Threat_Modelling.pdf`](../docs/proposals/00_BioShield_STRIDE_Threat_Modelling.pdf).
Machine-readable register: [`threat-register.csv`](threat-register.csv) (23 threats). Ratings are **preliminary, not demonstrated exploits**.

## System and trust boundaries

```mermaid
flowchart LR
  U[User<br/>plaintext + passphrase] -- B1 --> E[Encoding engine<br/>UTF-8 → cipher → DNA]
  U -- B2 passphrase --> K[KDF<br/>PBKDF2 → HKDF]
  G[CSPRNG<br/>salt, nonce] -- B3 --> E
  K --> E
  E -- B4 --> S[(Storage / sharing<br/>A/C/G/T strand)]
  S -- B5 --> D[Decoding engine<br/>validate → derive → verify → decrypt]
  K --> D
```

| Asset | Objective |
|---|---|
| Original plaintext · Secret key | Confidentiality |
| Generated salt / nonce | Correctness and integrity |
| Encoded DNA sequence | Confidentiality and integrity |
| Transformation algorithm | Integrity (not secrecy: Kerckhoffs) |
| Decoding parameters | Availability and correctness |
| User input | Integrity |

## Register at a glance

| | Spoofing | Tampering | Repudiation | Info disclosure | DoS | Elevation |
|---|---|---|---|---|---|---|
| IDs | S01–S03 | T01–T04 | R01–R03 | I01–I05 | D01–D04 | E01–E04 |
| Critical | | | | I02, I03 | | E02, E04 |

![by category](../docs/figures/fig08_stride_by_category.png)
![matrix](../docs/figures/fig09_risk_matrix.png)
![ranking](../docs/figures/fig10_priority_ranking.png)

## Controls: direct mitigations vs risk reducers
* **Direct mitigations** change the property being attacked: AEAD/MAC for tampering (T01, T02, T04, R02), role-based KDF with a
  fresh 128-bit salt for S02, header-in-AAD for T04, parameter allow-list for D04.
* **Risk reducers** lower likelihood or blast radius but cannot remove the threat: size limits (D01–D03), CSP / no `eval` / safe DOM
  (E01, E02), no persistent secrets (I02, I03, I05, E04). A compromised browser or host defeats any algorithm.
* **Scope limits:** impersonation (S03), repudiation / audit (R03) and key establishment need an identity and trust model.
  Shared-key tags prove *possession of the secret*, not identity.

> No threat category is assigned zero residual risk. (The original "none for tag-verified data" was removed in the revision.)

## Why the cryptographic assessment matters (BS-I04)
1. DNA encoding is representation, not encryption.
2. Four random bases = 8 bits: collision at 50 % after 20 messages ([F7](../docs/FINDINGS.md)).
3. The shift wheel is affine and has no diffusion; the Smart attack proves it ([F1, F2, F6](../docs/FINDINGS.md)).

See [`attack-scenarios.md`](attack-scenarios.md) and the [validation plan](../testing/validation-plan.md).
