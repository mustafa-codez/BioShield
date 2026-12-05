"""BioShield: a reproducible study of a DNA-inspired cipher design.

Modules
-------
dna         DNA representation layer (public, reversible, NOT encryption)
v1          Faithful Python port of the legacy shift-wheel cipher (attack baseline)
smart_attack  Frequency-analysis attack on v1 (index of coincidence + log-likelihood)
kdf         PBKDF2 -> HKDF-Extract -> role-labelled HKDF-Expand
container   Canonical header serialisation and bounded validation
mode_a      Conventional baseline: AES-256-GCM + DNA-encoded container
gf256, sbox, mds   Mathematical components used by the Mode B component gates
"""
__version__ = "0.1.0"
