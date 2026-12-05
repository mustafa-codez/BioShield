# Experiments

One script per figure/measurement. Run from this directory (`python exp02_avalanche.py`) or all at once with `make figures`.
Seeds are fixed; figures are written to `../docs/figures`, numbers to `results/`.

| Script | Produces | Answers |
|---|---|---|
| `exp01_salt_collision.py` | fig01, `salt_collision.json` | When do salts collide? |
| `exp02_avalanche.py` | fig02, fig03, fig04, `avalanche.json`, `dependency_matrices.npy` | Diffusion, bit dependency, determinism of differentials |
| `exp04_substitution_gate.py` | fig05, `substitution_gate.json` | Is a candidate substitution nonlinear? |
| `exp05_mds_gate.py` | fig06, `mds_gate.json` | Is the matrix MDS (proof) and does the code match (sampling)? |
| `exp06_smart_attack.py` | fig07, `smart_attack.json` | Cost and success of the frequency attack; Mode A control |
| `exp07_threat_register.py` | fig08–fig10, `threat_scores.csv` | Reconciled STRIDE charts from one CSV |
| `exp08_workplan_and_history.py` | fig11, fig12 | Plan and project evolution |
| `exp09_v0_gate.py` | fig13 | The v0 logic gate (truth table is computed and asserted) |
| `exp10_benchmark.py` | fig14, `benchmark.json` | Mode A overhead (machine-specific timings) |

`data/corpus.txt`: English text (Apache-2.0 and GPL-3 licence texts, lower-cased, punctuation reduced) used as attack plaintext.
(There is no `exp03`: the dependency maps are produced inside `exp02` because they share the same measurements.)
