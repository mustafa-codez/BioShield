import hashlib, hmac
import pytest
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDFExpand
from bioshield import kdf
from bioshield.errors import FormatError


def test_hkdf_rfc5869_case1():
    ikm, salt = bytes.fromhex("0b" * 22), bytes.fromhex("000102030405060708090a0b0c")
    info = bytes.fromhex("f0f1f2f3f4f5f6f7f8f9")
    prk = hmac.new(salt, ikm, hashlib.sha256).digest()
    assert prk.hex() == "077709362c2e32df0ddc3f0dc47bba6390b6c73bb50f9c3122ec844ad7c2b3e5"
    okm = HKDFExpand(hashes.SHA256(), 42, info).derive(prk)
    assert okm.hex() == ("3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5bf"
                         "34007208d5b887185865")


def test_pbkdf2_sha256_known_answer():
    # published PBKDF2-HMAC-SHA256 vector (password/salt, c=1, dkLen=32)
    assert hashlib.pbkdf2_hmac("sha256", b"password", b"salt", 1, 32).hex() == \
        "120fb6cffcf8b32c43e7225256c4f837a86548c92ccc35480805987cb70be17b"


S = bytes(range(16))


def keys(**kw):
    a = dict(passphrase="pw", salt=S, profile=0xF0, version=1, mode="B", roles=("sub", "mac"), allow_test_profile=True)
    a.update(kw)
    return kdf.derive(**a)


def test_repeatable_and_32_bytes():
    k = keys()
    assert k == keys() and all(len(v) == 32 for v in k.values())


def test_salt_variation_changes_every_key():
    a, b = keys(), keys(salt=bytes(range(1, 17)))
    assert all(a[r] != b[r] for r in a)


def test_role_label_change_affects_only_that_role():
    a = kdf.derive("pw", S, 0xF0, 1, "B", ("sub", "mac"), True)
    b = kdf.derive("pw", S, 0xF0, 1, "B", ("sub", "mac2"), True)
    assert a["sub"] == b["sub"] and a["mac"] != b["mac2"]


def test_version_or_mode_change_changes_every_key():
    base = keys()
    for other in (keys(version=2), keys(mode="A")):
        assert all(base[r] != other[r] for r in base)


def test_roles_are_distinct():
    k = keys()
    assert k["sub"] != k["mac"]


def test_allow_list_enforced():
    with pytest.raises(FormatError):
        kdf.derive("pw", S, 0x77, 1, "A", ("enc",))          # unknown profile
    with pytest.raises(FormatError):
        kdf.derive("pw", S, 0xF0, 1, "A", ("enc",))          # test profile without opt-in
    with pytest.raises(FormatError):
        kdf.derive("pw", S[:8], 0x01, 1, "A", ("enc",))      # bad salt length
