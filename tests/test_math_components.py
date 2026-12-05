import pytest
from bioshield import gf256, mds, sbox


def test_gf256_known_products():
    assert gf256.mul(0x57, 0x83) == 0xC1                  # FIPS-197 worked example
    assert gf256.mul(0x57, 0x13) == 0xFE
    assert all(gf256.mul(a, gf256.inv(a)) == 1 for a in range(1, 256))


def test_mds_is_exactly_mds_all_submatrices_nonsingular():
    ok, counts = gf256.all_minors_nonzero(mds.M)
    assert ok and counts == {1: 16, 2: 36, 3: 16, 4: 1}   # every square submatrix: 69 minors


def test_mds_branch_number_lowweight_crosscheck():
    assert mds.branch_number_lowweight() == 5


def test_non_mds_matrix_is_detected():
    bad = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    assert gf256.all_minors_nonzero(bad)[0] is False


def test_mixcolumns_fips197_vector():
    # FIPS-197 / well-known MixColumns column: db 13 53 45 -> 8e 4d a1 bc
    assert mds.apply([0xDB, 0x13, 0x53, 0x45]) == [0x8E, 0x4D, 0xA1, 0xBC]


def test_aes_sbox_properties():
    s = sbox.aes_sbox()
    assert s[0x00] == 0x63 and s[0x01] == 0x7C and s[0x53] == 0xED
    assert sbox.is_bijective(s)
    assert sbox.differential_uniformity(s) == 4
    assert sbox.nonlinearity(s) == 112
    assert sbox.algebraic_degree(s) == 7
    assert not sbox.is_affine(s)


def test_keyed_sbox_is_permutation_and_seeded_reproducible():
    a, b = sbox.keyed_sbox(7), sbox.keyed_sbox(7)
    assert a == b and sbox.is_bijective(a) and a != sbox.keyed_sbox(8)


@pytest.mark.parametrize("shift", [0, 1, 2, 3])
def test_v1_base_shift_is_affine_over_gf2(shift):
    """SUBSTITUTION-GATE FINDING: adding a constant mod 4 to a 2-bit symbol is an AFFINE map over GF(2)^2
    (nonlinearity 0, degree 1). The v1 base-shift cannot serve as the nonlinear layer."""
    f = [(x + shift) % 4 for x in range(4)]
    assert sbox.is_affine(f)
