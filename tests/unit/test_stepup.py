import sqlite3
from concurrent.futures import ThreadPoolExecutor

import pytest

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from capauth.broker.nonce_cache import NonceCache
from capauth.stepup import StepUpApprover, StepUpVerifier, runtime_from_config


def request():
    return {"tool": "outbox", "op": "send", "res": "bob@example.test",
            "args": {"subject": "Report", "body": "Approved summary"}}


def setup_stepup():
    sk = Ed25519PrivateKey.generate()
    return StepUpApprover(sk), StepUpVerifier(sk.public_key().public_bytes_raw(), nonce_cache=NonceCache(30_000))


def test_valid_stepup_approval_is_accepted_once():
    approver, verifier = setup_stepup()
    approval = approver.approve(b"g" * 16, "alice", request(), issued_ms=1000, expires_ms=5000)

    assert verifier.verify_and_consume(approval, b"g" * 16, "alice", request(), now_ms=1001)
    assert not verifier.verify_and_consume(approval, b"g" * 16, "alice", request(), now_ms=1002)


def test_stepup_approval_cannot_be_consumed_concurrently_twice():
    approver, verifier = setup_stepup()
    approval = approver.approve(b"g" * 16, "alice", request(), issued_ms=1000, expires_ms=5000)
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: verifier.verify_and_consume(
            approval, b"g" * 16, "alice", request(), now_ms=1001), range(16)))
    assert sum(results) == 1


def test_stepup_rejects_missing_bad_signature_expiry_and_wrong_bindings():
    approver, verifier = setup_stepup()
    call = request()
    approval = approver.approve(b"g" * 16, "alice", call, issued_ms=1000, expires_ms=5000)

    assert not verifier.verify_and_consume(None, b"g" * 16, "alice", call, now_ms=1001)
    assert not verifier.verify_and_consume(approval, b"x" * 16, "alice", call, now_ms=1001)
    assert not verifier.verify_and_consume(approval, b"g" * 16, "mallory", call, now_ms=1001)
    changed = {**call, "res": "mallory@example.test"}
    assert not verifier.verify_and_consume(approval, b"g" * 16, "alice", changed, now_ms=1001)
    changed_args = {**call, "args": {**call["args"], "body": "Different body"}}
    assert not verifier.verify_and_consume(approval, b"g" * 16, "alice", changed_args, now_ms=1001)
    assert not verifier.verify_and_consume(approval, b"g" * 16, "alice", call, now_ms=5000)

    damaged = {**approval, "signature": b"x" * 64}
    assert not verifier.verify_and_consume(damaged, b"g" * 16, "alice", call, now_ms=1001)


def test_stepup_issue_and_verification_reject_invalid_lifetime_and_request():
    approver, verifier = setup_stepup()
    call = request()
    sk = Ed25519PrivateKey.generate()
    with pytest.raises(ValueError, match="nonce store window"):
        StepUpVerifier(sk.public_key().public_bytes_raw(), nonce_cache=NonceCache(1000))
    with pytest.raises(ValueError, match="invalid approval request"):
        approver.approve(b"g" * 16, "alice", call, issued_ms=1000, expires_ms=40_001)

    approval = approver.approve(b"g" * 16, "alice", call, issued_ms=1000, expires_ms=5000)
    assert not verifier.verify_and_consume(approval, b"g" * 16, "alice", {**call, "args": []}, now_ms=1001)
    assert not verifier.verify_and_consume(approval, b"g" * 16, "alice", call, now_ms=999)


def config(**changes):
    sk = Ed25519PrivateKey.generate()
    return {"enabled": True, "required_calls": [{"tool": "outbox", "op": "send"}],
            "approver_public_key_hex": sk.public_key().public_bytes_raw().hex(), **changes}


@pytest.mark.parametrize("typo", [{"enable": True}, {"enabled": "true"}, {"enabled": 1}, {"enabled": None}])
def test_a_mistyped_enabled_field_refuses_the_configuration(typo):
    """Fail closed on operator error: a typo must not turn step-up off silently."""
    cfg = config(**typo)
    if "enable" in typo:
        del cfg["enabled"]
    with pytest.raises(ValueError):
        runtime_from_config(cfg)


def test_only_an_empty_or_explicitly_disabled_config_turns_stepup_off():
    assert runtime_from_config({}) is None and runtime_from_config(config(enabled=False)) is None
    assert runtime_from_config(config()) is not None
    with pytest.raises(ValueError):
        runtime_from_config(config(enabled=False, nonce_db="x"))


def test_a_non_empty_block_without_enabled_refuses_the_configuration():
    """P1: step-up is off only for an empty block or `enabled: false`, never by leaving the key out."""
    cfg = config()
    del cfg["enabled"]
    with pytest.raises(ValueError, match="enabled"):
        runtime_from_config(cfg)


@pytest.mark.parametrize("pk", ["01" + "00" * 31, "ec" + "ff" * 30 + "7f"])
def test_identity_and_small_order_approver_keys_are_refused(pk):
    """OpenSSL accepts signatures under the identity key, so anyone could forge approvals with it (D9 rule)."""
    with pytest.raises(ValueError):
        runtime_from_config(config(approver_public_key_hex=pk))
    with pytest.raises(ValueError):
        StepUpVerifier(bytes.fromhex(pk), nonce_cache=NonceCache(30_000))


def test_a_failing_replay_store_raises_instead_of_looking_like_a_bad_approval():
    approver, verifier = setup_stepup()
    approval = approver.approve(b"g" * 16, "alice", request(), issued_ms=1000, expires_ms=5000)
    verifier._nonces.check_and_insert = lambda nonce, t: (_ for _ in ()).throw(sqlite3.OperationalError("locked"))
    with pytest.raises(sqlite3.OperationalError):
        verifier.verify_and_consume(approval, b"g" * 16, "alice", request(), now_ms=1001)
