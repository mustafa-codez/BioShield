# Mode B specification (skeleton: to be completed and FROZEN at week 12)

> Status: **DRAFT / incomplete.** Nothing below is a security claim. Any change after the freeze tag `mode-b-spec-v1` must be
> logged and every affected evaluation repeated.

| Item | Decision | Status |
|---|---|---|
| State size and representation | 128-bit with cross-column byte permutation, **or** CTR mode over a 32-bit core | ☐ open |
| Substitution | keyed 8-bit S-box, Fisher-Yates with rejection sampling (v1 base-shift excluded: affine) | ☐ open |
| Linear layer | matrix over GF(2⁸), reduction polynomial 0x11B; AES MixColumns `[2 3 1 1]` candidate; + byte permutation if state > 32 bit | ☐ confirm |
| Round function / order | round-key XOR → S-box → MDS (candidate) | ☐ open |
| Round counts tested | reduced-round variants first (1, 2, 3, …, R) | ☐ open |
| Final-round treatment | | ☐ open |
| Key schedule | complete definition; analysed as part of the cipher | ☐ open |
| Decryption | inverse MDS, inverse S-box, inverse schedule | ☐ open |
| Padding / length handling | | ☐ open |
| Authentication | MAC (HMAC-SHA-256) over canonical header ‖ ciphertext, verified before decode | ✔ decided |
| Nonce / counter | per-message, same freshness rule as Mode A | ✔ decided |
| Container | shared with Mode A (`mode = 0x42`) | ☐ assign |

Gates already run: substitution ✔ (exp04), MDS ✔ (exp05). Gate pending: schedule.
