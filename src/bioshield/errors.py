class BioShieldError(Exception):
    """Base class. Messages are deliberately generic and never contain secrets."""

class FormatError(BioShieldError):
    """Structurally invalid container (bad characters, length, version, mode, params)."""

class AuthenticationError(BioShieldError):
    """Tag verification failed: wrong key, modified header/ciphertext, or truncation."""
