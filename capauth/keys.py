"""Key material: issuer key, per-agent keys and the symmetric secrets under secrets/ (SPEC §6.6)."""
import hashlib
import os
import secrets
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from .config import ROOT

SECRETS = ROOT / "secrets"


def kid_of(pk: bytes) -> bytes:
    return hashlib.sha256(pk).digest()[:8]


@dataclass(frozen=True)
class AgentKeys:
    """Held in runtime memory only, never shown to the model."""
    id: str
    alg: str
    pk: bytes
    sk: Any = field(repr=False)


def init_secrets(directory: Path = SECRETS) -> list[str]:
    """Create whichever of the five secrets are missing, mode 0600; never overwrites."""
    directory.mkdir(mode=0o700, exist_ok=True)
    made = []
    for name in ("issuer.key", "ba.key", "macaroon.key", "c2.key", "c3.key"):
        if (directory / name).exists():
            continue
        fd, tmp = tempfile.mkstemp(dir=directory)  # mode 0600; linked into place whole, so no half-written key survives
        with os.fdopen(fd, "wb") as f:
            f.write(secrets.token_bytes(32))
        try:
            os.link(tmp, directory / name)  # unlike a rename, never replaces an existing key
        finally:
            os.unlink(tmp)
        made.append(name)
    return made


def load_secret(name: str, directory: Path = SECRETS) -> bytes:
    key = (directory / name).read_bytes()
    if len(key) != 32:
        raise ValueError(f"{name}: expected 32 bytes")
    return key


def load_issuer_key(directory: Path = SECRETS) -> Ed25519PrivateKey:
    return Ed25519PrivateKey.from_private_bytes(load_secret("issuer.key", directory))
