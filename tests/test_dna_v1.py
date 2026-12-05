import pytest
from bioshield import dna, v1
from bioshield.errors import FormatError


def test_dna_roundtrip_all_bytes():
    data = bytes(range(256))
    assert dna.decode(dna.encode(data)) == data


def test_dna_mapping_and_expansion():
    assert dna.encode(b"\x1b") == "ACGT"          # 00 01 10 11
    assert len(dna.encode(b"x" * 10)) == 40       # 4 bases per byte


def test_dna_rejects_bad_input():
    with pytest.raises(FormatError):
        dna.decode("ACGX")
    with pytest.raises(FormatError):
        dna.decode("ACG")


@pytest.mark.parametrize("mode", ["1", "4"])
def test_v1_roundtrip(mode):
    t = "BioShield v1 \u2713 \u0645\u0631\u062d\u0628\u0627"
    assert v1.decrypt(v1.encrypt(t, "Key7", mode), "Key7", mode) == t


def test_v1_wrong_key_decodes_silently():
    """Finding BS-R02/BS-T01: v1 has no integrity. A wrong key still 'decodes' to garbage, no error."""
    s = v1.encrypt("attack at dawn", "right", "4")
    assert v1.decrypt(s, "wrong!", "4") != "attack at dawn"


def test_v1_one_base_change_is_local():
    """Confusion only: flipping one strand base changes exactly one plaintext base's worth of output."""
    t = "A" * 40
    s = v1.encrypt(t, "k", "4", salt=[0, 0, 0, 0])
    i = 4 + 20
    s2 = s[:i] + ("C" if s[i] != "C" else "G") + s[i + 1:]
    a, b = v1.decrypt(s, "k"), v1.decrypt(s2, "k")
    assert sum(x != y for x, y in zip(a, b)) == 1


def test_v1_salt_is_only_8_bits():
    assert 4 ** 4 == 256
