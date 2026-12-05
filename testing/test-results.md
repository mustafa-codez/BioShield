# Test results

Generated with `python -m pytest -v` (Python 3.12.3, cryptography 50.0.2). Re-run with `make test`.

```
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0
rootdir: /home/claude/repo
configfile: pyproject.toml
testpaths: tests
plugins: platformdirs-4.13.0
collected 54 items

tests/test_dna_v1.py ........                                            [ 14%]
tests/test_kdf.py ........                                               [ 29%]
tests/test_math_components.py ...........                                [ 50%]
tests/test_mode_a_validation.py ..........................               [ 98%]
tests/test_smart_attack.py .                                             [100%]

============================== 54 passed in 2.61s ==============================
```
