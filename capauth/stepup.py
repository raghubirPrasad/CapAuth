"""Optional Ed25519 step-up approvals for exact tool calls."""
import hashlib
import hmac
import secrets
from pathlib import Path
from collections.abc import Mapping
from dataclasses import dataclass

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from .chains import MODES
from .encoding import dec, enc
from .grant import check_call
from .broker.nonce_cache import NonceCache
from .tools.registry import OPS

_APPROVAL = b"capauth/stepup/approval/v1\0"
_CALL = b"capauth/stepup/call/v1\0"
_MAX_PAYLOAD = 4096
MAX_TTL_MS = 30_000


@dataclass(frozen=True)
class StepUpRuntime:
    """Trusted broker-side settings built from operator configuration."""

    required_calls: frozenset[tuple[str, str]]
    verifier: "StepUpVerifier"


def runtime_from_config(config: Mapping) -> StepUpRuntime | None:
    """Build opt-in enforcement from trusted config; absent/disabled config preserves defaults.

    The config contains only the approver public key. An optional SQLite path makes
    one-time approval consumption survive broker restarts; without it, state is process-local.
    """
    if not config:
        return None
    # Checked before `enabled`, so that a typo refuses the configuration instead of turning step-up off.
    if set(config) - {"enabled", "required_calls", "approver_public_key_hex", "nonce_db_path",
                      "nonce_window_ms", "max_ttl_ms"}:
        raise ValueError("unknown step-up configuration field")
    if type(config.get("enabled")) is not bool:  # a non-empty block must say enabled: true or false (P1)
        raise ValueError("step-up `enabled` must be true or false")
    if not config["enabled"]:
        return None
    calls = config.get("required_calls")
    if type(calls) is not list or not calls:
        raise ValueError("enabled step-up requires at least one protected call")
    required = set()
    for item in calls:
        if (type(item) is not dict or item.keys() != {"tool", "op"}
                or type(item["tool"]) is not str or type(item["op"]) is not str):
            raise ValueError("invalid protected call configuration")
        if (item["tool"], item["op"]) not in OPS:
            raise ValueError("step-up call is not in the tool registry")
        required.add((item["tool"], item["op"]))
    key_hex = config.get("approver_public_key_hex")
    if type(key_hex) is not str or len(key_hex) != 64:
        raise ValueError("step-up approver public key must be 32-byte hex")
    try:
        public_key = bytes.fromhex(key_hex)
    except ValueError as exc:
        raise ValueError("invalid step-up approver public key") from exc
    ttl = config.get("max_ttl_ms", MAX_TTL_MS)
    window = config.get("nonce_window_ms", ttl)
    if type(ttl) is not int or not 0 < ttl <= MAX_TTL_MS or type(window) is not int or window < ttl:
        raise ValueError("invalid step-up nonce window or lifetime")
    path = config.get("nonce_db_path")
    if path is not None and (type(path) is not str or not path):
        raise ValueError("nonce_db_path must be a non-empty path")
    store = NonceCache(window, Path(path) if path is not None else None, namespace="stepup")
    return StepUpRuntime(frozenset(required), StepUpVerifier(public_key, store, ttl))


class StepUpApprover:
    """Holds a trusted confirmation key; never give this object or key to the LLM/runtime."""

    def __init__(self, signing_key: Ed25519PrivateKey):
        self._key = signing_key

    def approve(self, gid: bytes, sub: str, call: dict, *, issued_ms: int, expires_ms: int) -> dict:
        check_call(call)
        if (type(gid) is not bytes or len(gid) != 16 or type(sub) is not str
                or type(issued_ms) is not int or type(expires_ms) is not int
                or issued_ms < 0 or expires_ms <= issued_ms or expires_ms - issued_ms > MAX_TTL_MS):
            raise ValueError("invalid approval request")
        payload = enc({"v": 1, "gid": gid, "sub": sub,
                       "call_sha256": hashlib.sha256(_CALL + enc(call)).digest(),
                       "iat": issued_ms, "exp": expires_ms, "nonce": secrets.token_bytes(16)})
        return {"payload": payload, "signature": self._key.sign(_APPROVAL + payload)}


class StepUpVerifier:
    """Verifies trusted approvals; the caller supplies an atomic nonce store."""

    def __init__(self, approver_pk: bytes, nonce_cache, max_ttl_ms: int = MAX_TTL_MS):
        if type(approver_pk) is not bytes or len(approver_pk) != 32:
            raise ValueError("invalid approver key")
        if not MODES["ed25519"].valid_pk(approver_pk):  # D9 rule: the identity key would accept forged signatures
            raise ValueError("approver key is small-order or the identity")
        if not callable(getattr(nonce_cache, "check_and_insert", None)):
            raise ValueError("nonce store must provide atomic check_and_insert")
        if type(max_ttl_ms) is not int or not 0 < max_ttl_ms <= MAX_TTL_MS:
            raise ValueError("invalid approval lifetime")
        if type(getattr(nonce_cache, "window_ms", None)) is not int or nonce_cache.window_ms < max_ttl_ms:
            raise ValueError("nonce store window must cover the maximum approval lifetime")
        self._key = Ed25519PublicKey.from_public_bytes(approver_pk)
        self._nonces = nonce_cache
        self._max_ttl_ms = max_ttl_ms

    def verify_and_consume(self, approval: dict, gid: bytes, sub: str, call: dict, *, now_ms: int) -> bool:
        """Return False on any malformed, mismatched, expired, replayed, or unverifiable approval.

        A failing replay store raises, so that the caller can deny with E_INTERNAL rather than E_STEPUP.
        """
        try:
            if (type(approval) is not dict or approval.keys() != {"payload", "signature"}
                    or type(approval["payload"]) is not bytes or len(approval["payload"]) > _MAX_PAYLOAD
                    or type(approval["signature"]) is not bytes or len(approval["signature"]) != 64
                    or type(gid) is not bytes or len(gid) != 16 or type(sub) is not str
                    or type(now_ms) is not int or now_ms < 0):
                return False
            check_call(call)
            payload_bytes = approval["payload"]
            self._key.verify(approval["signature"], _APPROVAL + payload_bytes)
            payload = dec(payload_bytes)
            if (type(payload) is not dict or payload.keys() != {"v", "gid", "sub", "call_sha256", "iat", "exp", "nonce"}
                    or type(payload["v"]) is not int or payload["v"] != 1
                    or type(payload["gid"]) is not bytes or len(payload["gid"]) != 16
                    or type(payload["sub"]) is not str
                    or type(payload["call_sha256"]) is not bytes or len(payload["call_sha256"]) != 32
                    or type(payload["iat"]) is not int or type(payload["exp"]) is not int
                    or type(payload["nonce"]) is not bytes or len(payload["nonce"]) != 16):
                return False
            iat, exp = payload["iat"], payload["exp"]
            if (payload["gid"] != gid or payload["sub"] != sub
                    or not hmac.compare_digest(payload["call_sha256"], hashlib.sha256(_CALL + enc(call)).digest())
                    or iat < 0 or exp <= now_ms or iat > now_ms or exp - iat > self._max_ttl_ms):
                return False
        except Exception:
            # The verifier is a trust boundary; malformed or unverifiable input denies.
            return False
        return self._nonces.check_and_insert(payload["nonce"], now_ms)
