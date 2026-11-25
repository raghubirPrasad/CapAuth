"""Broker-side revocation view, fed by issuer-signed full snapshots (SPEC §7 D4, §13 E5)."""
import threading
from dataclasses import dataclass

from ..chains.ed25519 import verify
from ..encoding import REVOCATION, dec, enc


@dataclass(frozen=True)
class RevocationView:
    gids: frozenset[bytes]
    as_of: int


def sign_snapshot(issuer_sk, seq: int, as_of: int, gids) -> bytes:
    body = enc({"seq": seq, "as_of": as_of, "gids": sorted(gids)})
    return enc({"body": body, "sig": issuer_sk.sign(REVOCATION + body)})


class RevocationStore:
    """Each accepted snapshot replaces the set, so a lost message cannot leave a revoked grant usable for long."""

    def __init__(self, issuer_pk: bytes, skew_ms: int):
        self._pk, self._skew_ms, self._seq = issuer_pk, skew_ms, -1
        self.view: RevocationView | None = None
        self._lock = threading.Lock()

    def apply(self, snapshot: bytes, t: int) -> bool:
        """Accept a newer, correctly signed snapshot. Its age counts from when the issuer made it, so a late delivery is already old."""
        try:
            msg = dec(snapshot)
            if not verify(self._pk, msg["sig"], REVOCATION + msg["body"]):
                return False
            body = dec(msg["body"])
            seq, as_of, gids = body["seq"], body["as_of"], frozenset(body["gids"])
            with self._lock:
                if seq <= self._seq or abs(as_of - t) > self._skew_ms:
                    return False
                self._seq, self.view = seq, RevocationView(gids, min(as_of, t))
                return True
        except (ValueError, KeyError, TypeError):
            return False
