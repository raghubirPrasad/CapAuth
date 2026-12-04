# Optional step-up approval at the broker

Step-up is an opt-in broker check for selected `(tool, operation)` pairs. When enabled, the broker requires an Ed25519 approval carried in the `X-CapAuth-StepUp` header as base64-encoded canonical CBOR (`{"payload": bytes, "signature": bytes}`). The signed payload binds the exact canonical call (including resource and arguments), the presented leaf grant ID, the principal, a short validity interval, and a random one-use nonce. The original CapAuth request format is unchanged. Missing, malformed, expired, mismatched, or replayed approvals produce `E_STEPUP` before the adapter is called.

## Trusted configuration

Pass a mapping to `runtime_from_config` and give its result to `Gateway(..., stepup=...)`:

```python
stepup = runtime_from_config({
    "enabled": True,
    "required_calls": [{"tool": "outbox", "op": "send"}],
    "approver_public_key_hex": "<64 hex characters from the trusted approver key>",
    "max_ttl_ms": 30_000,
    "nonce_window_ms": 30_000,
    # Optional: "nonce_db_path": "/var/lib/capauth/stepup.sqlite3",
})
gateway = Gateway(enforcer, adapter, adapter_key, clock, stepup=stepup)
```

When omitted or disabled, the gateway keeps its existing behavior. Enabled configuration is rejected if the protected call list, key, or nonce-window settings are invalid. Nonces stay in process memory unless `nonce_db_path` is explicitly set; configure a durable, access-controlled SQLite path for restart-safe replay rejection. Back up and protect that state as security state.

## Key custody and limits

The approval private key belongs to an independent trusted approval service or human-controlled interface. It must not be available to the LLM, agent process, or tool runtime. The broker receives only a pinned public key through trusted operator configuration. The helper's `StepUpApprover` is for the trusted signer boundary; constructing approvals in tests or a scripted harness simulates signing and does not demonstrate human approval, informed consent, or usability.

This is an additional gate after the ordinary enforcer accepts a call, not a replacement for C4 authorization. It does not prevent prompt injection or make the model's reasoning trustworthy; it only blocks selected tool effects unless the exact call receives a valid approval. The prototype does not provide an approval UI, public-key rotation protocol, or distributed multi-broker state coordination. If multiple broker instances share the same protected calls, they must use one durable nonce database (or another shared atomic store) with appropriate operational controls; separate in-memory stores do not prevent cross-instance replay.
