# Data flow and container format

## v1 (legacy, attack baseline)

```mermaid
flowchart LR
  A[plaintext + key] -- B1 --> B[UTF-8 bytes] --> C["DNA encoding<br/>00=A 01=C 10=G 11=T"] --> D["shift wheel<br/>(key-dependent)"] -- B3 --> E["+ 4 salt bases<br/>8 bits"] -- B4 --> F[(strand)]
  F -- B5 --> G[inverse shifts → bits → UTF-8]
```
Per-base: `out_i = (plain_i + key_shift[i mod len] + salt[i mod 4]) mod 4`. No header, no integrity, no diffusion.

## Mode A (implemented)

```mermaid
sequenceDiagram
  participant U as User
  participant K as KDF
  participant A as AES-256-GCM
  participant D as DNA layer
  U->>K: passphrase, fresh 128-bit salt, profile
  K->>K: PBKDF2-HMAC-SHA256 → HKDF-Extract → HKDF-Expand("BioShield|v1|A|enc")
  U->>A: plaintext, fresh 96-bit nonce, header as AAD
  A->>D: header ‖ ciphertext ‖ tag
  D->>U: A/C/G/T strand (4 bases per byte)
```

Decrypt order (enforced in `mode_a.decrypt`):
1. strip whitespace; **bound the strand length** (before any expensive work);
2. DNA → bytes, rejecting any character outside `ACGT`;
3. **structural validation** of the header (magic, version, mode, encoding id, payload length vs remaining bytes);
4. **KDF profile allow-list**, then key derivation;
5. **tag verification** (AES-GCM, constant-time); on failure a generic `AuthenticationError`;
6. only then plaintext is released.

## Container v1 header: 40 bytes, canonical, big-endian

| offset | size | field | value / rule |
|---|---|---|---|
| 0 | 4 | magic | `BSHD` |
| 4 | 1 | version | `0x01` |
| 5 | 1 | mode | `0x41` (A: AES-256-GCM) |
| 6 | 1 | KDF profile | allow-list `0x01` 600k, `0x02` 1M, `0xF0` test-only (rejected unless opted in) |
| 7 | 1 | encoding id | `0x01` DNA 2 bits/base |
| 8 | 16 | salt | CSPRNG, fresh per message |
| 24 | 12 | nonce | CSPRNG, fresh per message |
| 36 | 4 | payload length | ciphertext bytes (excl. 16-byte tag), ≤ 1 MiB |

Body = ciphertext ‖ tag. The whole blob is DNA-encoded. The header is the AEAD associated data, so any header change fails
authentication; version and mode are also inside the HKDF label.

## Key derivation

```
RK     = PBKDF2-HMAC-SHA256(passphrase, salt_kdf, iterations)       # SP 800-132; Argon2id (RFC 9106) = research option
PRK    = HKDF-Extract(salt_hkdf, RK)                                # RFC 5869
K_role = HKDF-Expand(PRK, "BioShield|v<version>|<mode>|<role>", 32)
salt_kdf, salt_hkdf = HMAC-SHA256(salt, "BioShield|salt|kdf" / "…|hkdf")   # two contexts, never one reused value
```

Mode A needs **one** derived key (`enc`). Mode B will need two or three (`sub`, `mac`, `sched` only if the schedule needs separate input).
The six-key design of the original proposal was reduced: the nonce is a header field (not a key), the keyed DNA mapping has only
4! = 24 possibilities (≈ 4.6 bits) and is removed from the security design, and context binding is done by authenticating the header.

### Nonce and salt rules
* Every message gets a fresh 128-bit salt ⇒ a fresh key ⇒ a key encrypts exactly one message; random 96-bit nonce reuse under one
  key therefore cannot occur by design (avoids the SP 800-38D 2³² random-nonce limit). A future mode that reuses a key must enforce that limit.
* Encrypting the same plaintext twice must give different outputs (test V09, 200 samples, all unique).
