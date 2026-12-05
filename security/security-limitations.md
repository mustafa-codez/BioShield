# Security limitations

1. **BioShield is not a security product.** Use vetted, independently reviewed software for real secrets.
2. **DNA encoding provides no confidentiality.** Anyone can decode A/C/G/T. Security must never depend on the mapping.
3. **Mode B is unspecified and unanalysed.** No claim of security is made for any custom construction.
4. **Legacy v1 / the web demo is breakable by design** (brute force for mode 1, frequency analysis for mode 4). Never enter a real password.
5. **Passphrase strength is the real limit** on confidentiality for password-based use; a tag derived from the passphrase is also an
   offline guessing oracle. PBKDF2 cost slows but does not stop guessing.
6. **Shared-key authentication shows that someone holding the secret produced the tag**, not who. No sender identity, no non-repudiation, no key establishment.
7. **A compromised browser, host or served page defeats any algorithm.** Client-side JavaScript cannot guarantee memory erasure; clearing references is hygiene, not a guarantee.
8. **Side channels** (timing, cache, power) and parser bugs are not analysed. The Python reference is not constant-time beyond what `cryptography` provides.
9. **The demo loads fonts from an external host** (F10).
10. **Statistical tests are sanity checks**, not proofs. A failed attack does not show security.
11. Resource limits reduce, not eliminate, denial of service.
