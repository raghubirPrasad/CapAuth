from concurrent.futures import ThreadPoolExecutor

import pytest

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from capauth.broker.nonce_cache import NonceCache
from capauth.stepup import StepUpApprover, StepUpVerifier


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
