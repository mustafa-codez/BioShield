"""Role-based key derivation (revised proposal, Section 5).

    RK  = PBKDF2-HMAC-SHA-256(passphrase, salt_kdf, iterations)   # SP 800-132 option
    PRK = HKDF-Extract(salt_hkdf, RK)                             # RFC 5869
    K_role = HKDF-Expand(PRK, "BioShield|v<ver>|<mode>|<role>", 32)

salt_kdf and salt_hkdf are two separate values derived from the single 128-bit header salt
with distinct labels (never one reused value).
Parameters come from a fixed allow-list, never from untrusted input.
"""
import hashlib
import hmac
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDFExpand
from .errors import FormatError

# profile id -> PBKDF2 iterations. 0x01 is the default; 0x02 is stronger.
# 0xF0 is a TEST-ONLY profile and is rejected unless allow_test_profile=True.
KDF_PROFILES = {0x01: 600_000, 0x02: 1_000_000, 0xF0: 1_000}
TEST_PROFILE = 0xF0
SALT_LEN = 16


def _label_salt(salt: bytes, label: bytes) -> bytes:
    return hmac.new(salt, b"BioShield|salt|" + label, hashlib.sha256).digest()


def check_profile(profile: int, allow_test_profile: bool = False) -> int:
    if profile not in KDF_PROFILES or (profile == TEST_PROFILE and not allow_test_profile):
        raise FormatError("unsupported KDF profile")
    return KDF_PROFILES[profile]


def root_key(passphrase: str, salt: bytes, profile: int, allow_test_profile: bool = False) -> bytes:
    if len(salt) != SALT_LEN:
        raise FormatError("bad salt length")
    iters = check_profile(profile, allow_test_profile)
    return hashlib.pbkdf2_hmac("sha256", passphrase.encode("utf-8"), _label_salt(salt, b"kdf"), iters, 32)


def label(version: int, mode: str, role: str) -> bytes:
    return f"BioShield|v{version}|{mode}|{role}".encode()


def derive(passphrase: str, salt: bytes, profile: int, version: int, mode: str,
           roles: tuple[str, ...], allow_test_profile: bool = False) -> dict[str, bytes]:
    rk = root_key(passphrase, salt, profile, allow_test_profile)
    # HKDF-Extract is HMAC(salt, IKM); implemented explicitly so Extract and Expand stay separate.
    prk = hmac.new(_label_salt(salt, b"hkdf"), rk, hashlib.sha256).digest()
    return {r: HKDFExpand(hashes.SHA256(), 32, label(version, mode, r)).derive(prk) for r in roles}
