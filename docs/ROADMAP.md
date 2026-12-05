# Roadmap

Follows the revised ten-phase plan (32 weeks). Status reflects this repository.

![plan](figures/fig11_workplan.png)

| Phase | Weeks | Status | Where |
|---|---|---|---|
| 1 Baseline: freeze v1, reproduce Smart attack, avalanche/dependency baselines | 1–3 | ✅ done | `v1.py`, `smart_attack.py`, exp02, exp06 |
| 2 Specification: threat model, substitution & MDS gates, draft Mode B spec + failure criteria | 4–5 | 🟡 gates done; **spec draft open** | exp04, exp05, [`cryptography/mode-b-spec-skeleton.md`](../cryptography/mode-b-spec-skeleton.md) |
| 3 KDF and container format, known-answer tests | 6–8 | ✅ done (Python) | `kdf.py`, `container.py`, `tests/` |
| 4 Mode A + BS-V01…V10 | 9–11 | ✅ done (Python) · ⏳ Web Crypto port | `mode_a.py`, `tests/test_mode_a_validation.py` |
| **Spec freeze gate** | 12 | ⏳ | tag `mode-b-spec-v1` |
| 5 Mode B implementation (incl. MAC) | 12–17 | ⏳ | after freeze |
| 6 Correctness & characterisation reports | 18–20 | 🟡 partial | FINDINGS F1–F5 |
| 7 Cryptographic evaluation: reduced-round differential/linear distinguishers, ablations | 21–25 | ⏳ | after Mode B |
| 8 Application security (browser) | 26–27 | ⏳ | demo audit started (F10) |
| 9 Benchmark | 28–29 | 🟡 Python baseline done | exp10 |
| 10 Writing | 30–32 | ⏳ | |
| Optional PQC extension | n/a | 💤 | only if the core is complete |

**Immediate next steps**
1. Write the Mode B specification (state width: 128-bit with cross-column permutation *or* CTR mode; keyed 8-bit S-box; schedule; round count(s); final round; decryption; padding) and **freeze + tag it**.
2. Fix the failure thresholds numerically *before* running evaluations (table in the revised proposal §8.5).
3. Port Mode A to the browser with Web Crypto; self-host fonts; add a strict CSP.
4. Update the proposal text with the F1 erratum (3.9 % vs 12 %).
