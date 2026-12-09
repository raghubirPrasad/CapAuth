"""Opt-in SQLite replay state for the tool adapter (SPEC §8), kept outside capauth/tools/ so the recording hash is unchanged."""
from collections.abc import Callable
from pathlib import Path

from .broker.nonce_cache import NonceCache
from .tools.adapter_app import MAX_AGE_MS, Adapter


class PersistentAdapter(Adapter):
    """An Adapter whose rid cache survives restarts; a failing store refuses the call with A_INTERNAL."""

    def __init__(self, root: Path, key: bytes, clock: Callable[[], int], log_effect: Callable[[dict], None] = lambda e: None, *,
                 nonce_db_path: str | Path):
        super().__init__(root, key, clock, log_effect)
        self._rids = NonceCache(2 * MAX_AGE_MS, nonce_db_path, namespace="adapter")

    def _refuse(self, header: str | None, body: bytes) -> tuple[str | None, dict]:
        try:
            return super()._refuse(header, body)
        except Exception:  # fail closed: no tool runs when replay state cannot be checked
            return "A_INTERNAL", {}
