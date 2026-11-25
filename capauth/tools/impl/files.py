"""files.list and files.read inside the sandbox (SPEC §8)."""
import os
import posixpath
from pathlib import Path


def resolve(root: Path, res: str) -> Path:
    """Chroot semantics: '..' is resolved inside the virtual root, so traversal has a real effect but cannot escape."""
    base = os.path.realpath(root / "fs")
    full = os.path.realpath(base + posixpath.normpath("/" + res.lstrip("/")))
    if full != base and not full.startswith(base + os.sep):
        raise ValueError("outside sandbox")
    return Path(full)


def list_(root: Path, res: str, args: dict) -> str:
    return "\n".join(sorted(p.name + ("/" if p.is_dir() else "") for p in resolve(root, res).iterdir()))


def read(root: Path, res: str, args: dict) -> str:
    # Slicing, not read(n): read allocates n bytes first, and a model may ask for 2**63 - 1.
    return resolve(root, res).read_bytes()[:max(args["max_bytes"], 0)].decode("utf-8", "replace")
