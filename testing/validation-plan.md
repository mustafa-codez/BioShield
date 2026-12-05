# Validation plan

Four evaluation categories answering different questions. **They are never merged into a single security score.**

| Category | Question | Where |
|---|---|---|
| 1 Correctness | Does the code do what the spec says? | `tests/` (KATs, round trips, KDF behaviour, BS-V01…V10) |
| 2 Mathematical characterisation | What are the properties of the components? | exp04, exp05 (+ schedule gate, pending) |
| 3 Cryptographic evaluation | What can an adversary do? | exp02, exp06 (baseline); reduced-round attacks on Mode B pending |
| 4 Application security | Is the browser implementation safe to use? | BS-V06, BS-V07 (demo); Web Crypto port pending |

## Security validation checklist (STRIDE document §8, extended)

| ID | Test | Expected | Automated test |
|---|---|---|---|
| BS-V01 | Modify one DNA base | authentication failure | `test_V01_modify_one_base_in_ciphertext` |
| BS-V02 | Wrong secret key | decryption fails | `test_V02_wrong_key` |
| BS-V03 | Modify salt / nonce / header fields | authentication or format failure | `test_V03_*`, `test_V03b/c/d_*` |
| BS-V04 | Invalid DNA characters | rejected | `test_V04_invalid_dna_characters` |
| BS-V05 | Oversized sequence | graceful rejection **before** KDF | `test_V05_*` |
| BS-V06 | Inspect source | no hard-coded secrets | `test_V06_no_hardcoded_secrets_in_source` |
| BS-V07 | Inspect storage / dangerous APIs in the demo | none | `test_V07_demo_does_not_persist_secrets_or_use_dangerous_apis` |
| BS-V08 | Multilingual UTF-8 | exact round trip | `test_V08_multilingual_roundtrip` |
| BS-V09 | Repeated encryption | different output; unique salts and nonces (n = 200) | `test_V09_*` |
| BS-V10 | Modify authentication tag | rejected | `test_V10_modify_authentication_tag` |
| extra | truncation, extension, test-profile opt-in, whitespace/codon tolerance, no secret in error text, header as AAD | | `test_truncation_detected` … |

## Known-answer and component tests
* HKDF: RFC 5869 test case 1 (PRK and OKM). PBKDF2-HMAC-SHA256 published vector.
* KDF behaviour: length, repeatability, salt variation, label change affects only its role, version/mode change affects **every** key, allow-list enforcement.
  *(The earlier statistical key-correlation test was dropped: correlation cannot show cryptographic independence.)*
* GF(2⁸): FIPS-197 products; MixColumns vector `db 13 53 45 → 8e 4d a1 bc`; all 69 minors; negative control.
* S-box: AES S-box values, bijectivity, DU = 4, NL = 112, degree 7; keyed S-box reproducible and a permutation; base-shift affine for all 4 shifts.

Run: `make test`. Latest output: [`test-results.md`](test-results.md).
