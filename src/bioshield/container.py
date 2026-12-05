"""Container format v1 (canonical serialisation, bounded validation).

Header, fixed order and fixed lengths (40 bytes, big-endian):

    offset  size  field
    0       4     magic            b"BSHD"
    4       1     format version   0x01
    5       1     mode             0x41 'A' (AES-256-GCM)
    6       1     KDF profile id   (allow-listed, see kdf.KDF_PROFILES)
    7       1     encoding id      0x01 = DNA, 2 bits/base, A=00 C=01 G=10 T=11
    8       16    salt             128-bit CSPRNG, fresh per message
    24      12    nonce            96-bit CSPRNG, fresh per message
    36      4     payload length   ciphertext length in bytes (excludes the 16-byte tag)

Body = ciphertext || 16-byte tag. The whole blob (header + body) is DNA-encoded for transport.
The header bytes are the AEAD associated data, so any header change fails authentication.
"""
import struct
from dataclasses import dataclass
from .errors import FormatError

MAGIC = b"BSHD"
VERSION = 0x01
MODE_A = 0x41
ENC_DNA = 0x01
HEADER_LEN = 40
TAG_LEN = 16
NONCE_LEN = 12
SALT_LEN = 16
MAX_PAYLOAD = 1 << 20          # 1 MiB plaintext cap (resource limit, BS-D01/D02)
_FMT = ">4sBBBB16s12sI"
assert struct.calcsize(_FMT) == HEADER_LEN


@dataclass(frozen=True)
class Header:
    version: int
    mode: int
    profile: int
    encoding: int
    salt: bytes
    nonce: bytes
    length: int

    def pack(self) -> bytes:
        return struct.pack(_FMT, MAGIC, self.version, self.mode, self.profile, self.encoding,
                           self.salt, self.nonce, self.length)


def max_strand_len() -> int:
    return 4 * (HEADER_LEN + MAX_PAYLOAD + TAG_LEN)


def parse(blob: bytes) -> tuple[Header, bytes, bytes]:
    """Structural validation only (no crypto). Returns (header, raw_header_bytes, body)."""
    if len(blob) < HEADER_LEN + TAG_LEN:
        raise FormatError("truncated input")
    raw = blob[:HEADER_LEN]
    magic, ver, mode, profile, enc, salt, nonce, length = struct.unpack(_FMT, raw)
    if magic != MAGIC:
        raise FormatError("bad magic")
    if ver != VERSION:
        raise FormatError("unsupported version")
    if mode != MODE_A:
        raise FormatError("unsupported mode")
    if enc != ENC_DNA:
        raise FormatError("unsupported encoding")
    if length > MAX_PAYLOAD:
        raise FormatError("payload too large")
    body = blob[HEADER_LEN:]
    if len(body) != length + TAG_LEN:
        raise FormatError("length mismatch")
    return Header(ver, mode, profile, enc, salt, nonce, length), raw, body
