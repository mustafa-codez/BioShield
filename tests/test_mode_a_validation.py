"""Security validation checklist BS-V01 .. BS-V10 (threat-model/validation-plan) plus extras."""
import pathlib, re, struct
import pytest
from bioshield import mode_a, container as C
from bioshield.errors import AuthenticationError, FormatError

PW = "correct horse battery staple"
KW = dict(profile=0xF0, allow_test_profile=True)          # test-only KDF profile for speed
ROOT = pathlib.Path(__file__).resolve().parents[1]


def enc(t="attack at dawn"):
    return mode_a.encrypt(t, PW, **KW)


def dec(s, pw=PW):
    return mode_a.decrypt(s, pw, allow_test_profile=True)


def flip(s, i):
    return s[:i] + ("C" if s[i] != "C" else "G") + s[i + 1:]


def test_roundtrip():
    assert dec(enc()) == "attack at dawn"


def test_default_profile_roundtrip():
    assert mode_a.decrypt(mode_a.encrypt("x", PW), PW) == "x"


def test_V01_modify_one_base_in_ciphertext():
    s = enc()
    with pytest.raises(AuthenticationError):
        dec(flip(s, 4 * (C.HEADER_LEN + 3)))


def test_V02_wrong_key():
    with pytest.raises(AuthenticationError):
        dec(enc(), "wrong")


@pytest.mark.parametrize("field,off,size", [("salt", 8, 16), ("nonce", 24, 12)])
def test_V03_modify_salt_or_nonce(field, off, size):
    with pytest.raises(AuthenticationError):
        dec(flip(enc(), 4 * off + 1))


@pytest.mark.parametrize("off,exc", [(5, FormatError), (4, FormatError), (7, FormatError), (0, FormatError)])
def test_V03b_modify_version_mode_encoding_magic(off, exc):
    s = enc()
    i = 4 * off
    bad = s[:i] + ("T" if s[i] != "T" else "A") + s[i + 1:]       # change top 2 bits of that byte
    with pytest.raises(exc):
        dec(bad)


def test_V03c_modify_kdf_profile_is_rejected_or_fails_auth():
    s = enc()
    with pytest.raises((FormatError, AuthenticationError)):
        dec(flip(s, 4 * 6 + 3))


def test_V03d_modify_length_field():
    with pytest.raises(FormatError):
        dec(flip(enc(), 4 * 39 + 3))


def test_V04_invalid_dna_characters():
    s = enc()
    with pytest.raises(FormatError):
        dec(s[:50] + "N" + s[51:])


def test_V05_oversized_rejected_before_kdf():
    with pytest.raises(FormatError):
        mode_a.decrypt("A" * (C.max_strand_len() + 4), PW)


def test_V05b_oversized_plaintext_rejected():
    with pytest.raises(FormatError):
        mode_a.encrypt("a" * (C.MAX_PAYLOAD + 1), PW, **KW)


def test_V06_no_hardcoded_secrets_in_source():
    for p in (ROOT / "src").rglob("*.py"):
        txt = p.read_text()
        assert not re.search(r"['\"][0-9a-fA-F]{32,}['\"]", txt), p
        assert not re.search(r"(password|passphrase|secret)\s*=\s*['\"][^'\"]+['\"]", txt, re.I), p


def test_V07_demo_does_not_persist_secrets_or_use_dangerous_apis():
    """index.html is a bundled single file; decode its template and scan the actual application code."""
    import json
    html = (ROOT / "index.html").read_text(errors="ignore")
    m = re.search(r'<script type="__bundler/template">(.*?)</script>', html, re.S)
    assert m, "bundle template not found"
    tpl = json.loads(m.group(1))
    for banned in ("localStorage", "sessionStorage", "indexedDB", "document.cookie", "eval(", "new Function", "innerHTML"):
        assert banned not in tpl, banned


def test_V08_multilingual_roundtrip():
    for t in ["", "plain", "h\u00e9llo w\u00f6rld", "\u0645\u0631\u062d\u0628\u0627 \u0628\u0627\u0644\u0639\u0627\u0644\u0645", "\u65e5\u672c\u8a9e\u30c6\u30b9\u30c8", "emoji \U0001F9EC\U0001F9EC"]:
        assert dec(enc(t)) == t


def test_V09_repeated_encryption_is_different_and_nonces_unique():
    outs = [enc("same plaintext") for _ in range(200)]
    assert len(set(outs)) == 200
    nonces = {o[4 * 24:4 * 36] for o in outs}
    salts = {o[4 * 8:4 * 24] for o in outs}
    assert len(nonces) == 200 and len(salts) == 200


def test_V10_modify_authentication_tag():
    s = enc()
    with pytest.raises(AuthenticationError):
        dec(flip(s, len(s) - 3))


def test_truncation_detected():
    s = enc()
    for cut in (4, 40, 4 * (C.HEADER_LEN + 3)):
        with pytest.raises((FormatError, AuthenticationError)):
            dec(s[:-cut])


def test_extension_detected():
    with pytest.raises((FormatError, AuthenticationError)):
        dec(enc() + "ACGT")


def test_test_profile_rejected_without_opt_in():
    with pytest.raises(FormatError):
        mode_a.decrypt(enc(), PW)


def test_whitespace_and_codon_grouping_tolerated():
    s = enc()
    grouped = " ".join(s[i:i + 3] for i in range(0, len(s), 3))
    assert dec(grouped) == "attack at dawn"


def test_error_messages_do_not_leak_secrets():
    try:
        dec(enc(), "wrong")
    except AuthenticationError as e:
        assert PW not in str(e) and "wrong" not in str(e)


def test_header_is_authenticated_as_aad():
    """Re-pack a valid header with a different (allowed) KDF profile byte but same key material: must fail."""
    s = enc()
    with pytest.raises((AuthenticationError, FormatError)):
        dec(flip(s, 4 * 6))
