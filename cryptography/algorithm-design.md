# Algorithm design notes

## Principle
A custom construction is **not** a proven cipher until it survives independent cryptanalysis. BioShield therefore ships two modes
and keeps their claims separate.

| | Mode A | Mode B |
|---|---|---|
| Role | conventional baseline, recommended for real data | research cipher, object of study |
| Core | AES-256-GCM (vetted implementation) | substitution + MDS mixing over R rounds |
| Authentication | GCM tag, header as AAD | separate MAC over canonical header + ciphertext |
| Keys | 1 derived key | 2–3 derived keys |
| Claim | "boring on purpose": benchmarks measure AES-GCM, not a wrapper | none; a documented weakness is a valid result |
| DNA | encoding of the whole container | encoding of the byte stream |

## Evidence so far (component gates)
* **Substitution gate**: the v1 base-shift is affine (NL 0, degree 1) → **not carried forward** as the nonlinear layer. A keyed S-box
  must be measured against AES and against random permutations; random is not assumed good (F2, F4).
* **MDS gate**: AES MixColumns is MDS, branch number 5, proved by 69 non-zero minors; the sampling histogram is only implementation validation (F5).
* **Diffusion**: S-box + MDS reaches full dependency and ~50 % avalanche in one round; this is empirical characterisation, not security evidence (F1, F3).
* **Schedule gate**: pending (needs the specification).

## Open design questions (answered by the specification, then tested)
1. **State size.** A 4×4 MDS over four bytes implies a 32-bit state: only 2³² codewords and ECB-like behaviour (identical blocks → identical output).
   Either widen to 128 bits with a cross-column byte permutation (a column-wise MDS alone never mixes across columns) **or** place the
   construction in CTR mode with a per-message nonce.
2. **Substitution**: keyed 8-bit S-box (Fisher-Yates + rejection sampling) vs the v1 base-shift (already failing its gate).
3. **Round count**: an experimental *result* ("rounds needed for full dependency", "rounds an attack can break"), never a choice made to produce a good-looking figure.
4. **Decryption, final round, padding/length handling, output format.**

## Pre-stated failure criteria (to be given numeric thresholds at specification freeze)

| Question | Counts as a failure of the design hypothesis if… |
|---|---|
| Substitution | affine, or differential uniformity / nonlinearity no better than random permutations of the same size |
| Diffusion | full bit dependency not reached within the chosen R, or per-bit SAC outside the stated confidence band |
| Mode / state | identical blocks give identical output, or the state allows a practical codebook attack |
| Attacks | a distinguisher or key-recovery attack beats generic search on reduced-round Mode B |
| Keys | an ablated key (e.g. keyed DNA mapping) produces no measurable change |

Passing statistical tests (NIST SP 800-22 style) is a sanity check only; a predictable generator can pass them.
