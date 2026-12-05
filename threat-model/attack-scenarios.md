# Attack scenarios

Each scenario states the attacker's assumption, what the repository demonstrates, and the validation that guards it.

| # | Scenario | Attacker has | Result against v1 | Against Mode A | Evidence |
|---|---|---|---|---|---|
| A1 | **Brute force, mode 1** (one shift per letter) | ciphertext | 4 options per key letter: 4,096 keys for 6 letters | n/a (AES-256 key) | Break It tab |
| A2 | **Smart attack** (index of coincidence + log-likelihood per key letter) | ciphertext, English plaintext | key recovered letter by letter, 100 % at ≥160 chars | recovery ≈ chance (1.0 %) | F6, `test_smart_attack.py` |
| A3 | **Wrong key** | ciphertext, guessed key | decodes silently to garbage, no error (BS-R02) | `AuthenticationError` | `test_v1_wrong_key_decodes_silently`, V02 |
| A4 | **Bit-flip / tampering** | write access to the strand | one flipped base = one changed plaintext base, undetected | tag check fails | `test_v1_one_base_change_is_local`, V01, V10 |
| A5 | **Salt reuse** | many ciphertexts | 8-bit salt repeats after ~20 messages | fresh 128-bit salt + 96-bit nonce | F7, V09 |
| A6 | **Header manipulation / downgrade** | write access | no header exists | version/mode/profile/length validated; header is AAD | V03, V03b-d |
| A7 | **Truncation / extension** | write access | silent | length field + tag | `test_truncation_detected` |
| A8 | **Resource exhaustion** (huge strand, huge KDF cost) | upload | no limits | size bound checked **before** decode and KDF; KDF cost allow-listed | V05, `test_allow_list_enforced` |
| A9 | **Offline passphrase guessing** | ciphertext | trivial | PBKDF2 600k iterations (≈114 ms/guess here); passphrase strength is the real limit | F9 |
| A10 | **Differential distinguisher, base-shift + MDS** | chosen plaintexts | 100 % of 1-bit differentials deterministic | n/a (research baseline) | F3 |

Not covered (future work, Mode B only): reduced-round differential and linear distinguishers, related-key checks, ECB-like leakage
of a narrow state. These need the frozen specification.
