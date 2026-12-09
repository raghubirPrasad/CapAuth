import base64
import copy
import sqlite3

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from fastapi.testclient import TestClient

from capauth.broker.app import Gateway, create_app
from capauth.broker.decide import Decision
from capauth.encoding import enc
from capauth.stepup import StepUpApprover, runtime_from_config


NOW = 1_000_000
GID = b"g" * 16
CALL = {"tool": "outbox", "op": "send", "res": "outbox", "args": {"subject": "hello", "body": "world"}}


class Clock:
    def __call__(self):
        return NOW


class Enforcer:
    def __init__(self, call):
        self.call = call

    def check(self, _data, _now):
        return Decision("OK", chain_gids=[GID.hex()[:8]], call=copy.deepcopy(self.call))


class Adapter:
    def __init__(self):
        self.calls = []

    def exec(self, *args):
        self.calls.append(args)
        return {"error": None, "effect": "performed", "output": "ok"}


def setup(tmp_path, *, enabled=True, db=False):
    key = Ed25519PrivateKey.generate()
    config = {"enabled": enabled, "required_calls": [{"tool": "outbox", "op": "send"}],
              "approver_public_key_hex": key.public_key().public_bytes_raw().hex(), "max_ttl_ms": 30_000,
              "nonce_window_ms": 30_000}
    if db:
        config["nonce_db_path"] = str(tmp_path / "stepup.sqlite3")
    adapter = Adapter()
    gateway = Gateway(Enforcer(CALL), adapter, b"adapter-key", Clock(), stepup=runtime_from_config(config))
    approver = StepUpApprover(key)
    return gateway, adapter, approver


def request_body(call=CALL):
    return enc({"chain": [{"g": {"gid": GID, "sub": "alice"}}], "call": call})


def approval(approver, call=CALL):
    return approver.approve(GID, "alice", call, issued_ms=NOW - 1, expires_ms=NOW + 10_000)


def test_required_call_fails_closed_without_approval_and_accepts_valid_http_approval(tmp_path):
    gateway, adapter, approver = setup(tmp_path)
    client = TestClient(create_app(gateway))
    body = request_body()

    denied = client.post("/v1/call", content=body)
    assert denied.status_code == 403 and denied.json()["reason"] == "E_STEPUP"
    assert adapter.calls == []

    encoded = base64.b64encode(enc(approval(approver))).decode("ascii")
    allowed = client.post("/v1/call", content=body, headers={"X-CapAuth-StepUp": encoded})
    assert allowed.status_code == 200 and allowed.json()["allow"] is True
    assert len(adapter.calls) == 1

    replay = client.post("/v1/call", content=body, headers={"X-CapAuth-StepUp": encoded})
    assert replay.status_code == 403 and replay.json()["reason"] == "E_STEPUP"
    assert len(adapter.calls) == 1


def test_approval_is_bound_to_exact_resource_and_arguments(tmp_path):
    gateway, adapter, approver = setup(tmp_path)
    approved = approval(approver)
    altered = copy.deepcopy(CALL)
    altered["res"] = "other-resource"
    altered["args"]["body"] = "changed"
    gateway.enforcer.call = altered

    result = gateway.handle(request_body(altered), approved)
    assert (result["allow"], result["reason"], result["effect"]) == (False, "E_STEPUP", "none")
    assert adapter.calls == []


def test_disabled_stepup_preserves_existing_behavior(tmp_path):
    gateway, adapter, _ = setup(tmp_path, enabled=False)
    result = gateway.handle(request_body())
    assert result["allow"] is True and result["reason"] == "OK"
    assert len(adapter.calls) == 1


def test_sqlite_replay_state_is_created_only_when_configured(tmp_path):
    key = Ed25519PrivateKey.generate()
    config = {"enabled": True, "required_calls": [{"tool": "outbox", "op": "send"}],
              "approver_public_key_hex": key.public_key().public_bytes_raw().hex(),
              "max_ttl_ms": 30_000, "nonce_window_ms": 30_000,
              "nonce_db_path": str(tmp_path / "stepup.sqlite3")}
    approver = StepUpApprover(key)
    approval_map = approval(approver)
    first_adapter = Adapter()
    first = Gateway(Enforcer(CALL), first_adapter, b"adapter-key", Clock(), stepup=runtime_from_config(config))
    assert first.handle(request_body(), approval_map)["allow"] is True

    restarted_adapter = Adapter()
    restarted = Gateway(Enforcer(CALL), restarted_adapter, b"adapter-key", Clock(), stepup=runtime_from_config(config))
    result = restarted.handle(request_body(), approval_map)
    assert result["allow"] is False and result["reason"] == "E_STEPUP"
    assert restarted_adapter.calls == []
    assert (tmp_path / "stepup.sqlite3").exists()


def test_a_failing_replay_store_denies_with_e_internal_and_calls_no_tool(tmp_path):
    gateway, adapter, approver = setup(tmp_path, db=True)
    gateway._stepup.verifier._nonces.check_and_insert = lambda nonce, t: (_ for _ in ()).throw(sqlite3.OperationalError("locked"))
    result = gateway.handle(request_body(), approval(approver))
    assert (result["allow"], result["reason"], result["effect"]) == (False, "E_INTERNAL", "none")
    assert adapter.calls == []


def test_an_unprotected_call_needs_no_approval_under_enabled_stepup(tmp_path):
    gateway, adapter, _ = setup(tmp_path)
    read = {"tool": "files", "op": "read", "res": "a.txt", "args": {"max_bytes": 10}}
    gateway.enforcer.call = read
    result = TestClient(create_app(gateway)).post("/v1/call", content=request_body(read))
    assert result.status_code == 200 and result.json()["allow"] is True
    assert len(adapter.calls) == 1
