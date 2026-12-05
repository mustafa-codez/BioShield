"""Mode A: the conventional baseline.

    UTF-8 -> AES-256-GCM (vetted implementation, header as AAD) -> DNA encoding of the whole container.

No extra MAC, no extra binding key, no keyed DNA mapping: Mode A stays boring on purpose so that
benchmarks measure AES-GCM and not a custom wrapper. Each message uses a fresh 128-bit salt (hence a
fresh key) and a fresh 96-bit random nonce, so a key encrypts exactly one message.

Decrypt order: (1) bounded structural validation, (2) key derivation, (3) tag verification,
(4) only then release plaintext. No unauthenticated plaintext is ever returned.
"""
import secrets
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from . import container as C, dna, kdf
from .errors import AuthenticationError, FormatError

ROLES = ("enc",)


def encrypt(plaintext: str, passphrase: str, profile: int = 0x01, allow_test_profile: bool = False) -> str:
    data = plaintext.encode("utf-8")
    if len(data) > C.MAX_PAYLOAD:
        raise FormatError("payload too large")
    salt, nonce = secrets.token_bytes(C.SALT_LEN), secrets.token_bytes(C.NONCE_LEN)
    hdr = C.Header(C.VERSION, C.MODE_A, profile, C.ENC_DNA, salt, nonce, len(data))
    key = kdf.derive(passphrase, salt, profile, C.VERSION, "A", ROLES, allow_test_profile)["enc"]
    raw = hdr.pack()
    ct_tag = AESGCM(key).encrypt(nonce, data, raw)          # header is the AAD
    return dna.encode(raw + ct_tag)


def decrypt(strand: str, passphrase: str, allow_test_profile: bool = False) -> str:
    strand = "".join(strand.split())                         # tolerate whitespace/codon grouping
    if len(strand) > C.max_strand_len():                     # bound BEFORE any expensive work
        raise FormatError("input too large")
    hdr, raw, body = C.parse(dna.decode(strand))
    key = kdf.derive(passphrase, hdr.salt, hdr.profile, hdr.version, "A", ROLES, allow_test_profile)["enc"]
    try:
        return AESGCM(key).decrypt(hdr.nonce, body, raw).decode("utf-8")
    except InvalidTag:
        raise AuthenticationError("authentication failed") from None
