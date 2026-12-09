# CapAuth architecture (as implemented)

CapAuth mediates tool effects at a broker boundary. The language model proposes actions, but trusted policy—not model output—determines the root grant. The broker independently checks each request and only then asks an adapter to perform a registered operation.

## Main request path

```mermaid
sequenceDiagram
    participant P as Principal / trusted policy
    participant I as Issuer
    participant A as LLM agent runtime
    participant B as Authorization broker
    participant T as Tool adapter
    participant R as Sandboxed resource
    P->>I: Task policy and agent identity
    I->>A: Root grant with fixed scope
    A->>B: Proposed tool call + grant chain + holder proof
    B->>B: Parse, audience/time/revocation, attenuation,
    B->>B: resource/argument scope, signatures, PoP, replay checks
    alt All authorization checks pass
        B->>T: Authenticated adapter request
        T->>T: Verify adapter MAC and adapter replay ID
        T->>R: Execute registered operation
        R-->>T: Result/effect
        T-->>B: Result
        B-->>A: Allowed result
    else Any check fails
        B-->>A: Denial code; adapter is not called
    end
```

The exact ordered decision predicate and reason codes are in `capauth/broker/decide.py` and `capauth/grant.py`; the protocol and decision semantics remain governed by [`SPEC.md`](SPEC.md). The paper should distinguish an authorization denial from an adapter-side failure where the effect may be unknown.

## Components and trust boundaries

| Component | Responsibility | Trust assumption / boundary |
|---|---|---|
| Principal and policy | Choose the task and authorize a fixed root scope | Trusted to set intended scope; the LLM must not enlarge it |
| Issuer | Bind principal, audience, lifetime, scope, and delegation budget into the root grant | Signing key and issuance policy are trusted |
| Agent runtime | Interpret instructions and propose tool calls; optionally attenuate a grant for a worker | Treated as potentially misdirected; must not hold issuer or step-up keys |
| C4 broker | Validate request shape, grant chain, scope, cryptographic authentication, holder proof, freshness, revocation, and nonce | Trusted reference monitor; every adapter effect must pass it |
| Tool adapter | Check its request MAC and replay state, then invoke registered tools | Trusted to protect its key and sandbox boundary |
| Resource sandbox | Restrict file/database/configuration effects | Its isolation and allowed operations define the residual damage boundary |
| Step-up approver | Sign exact-call approvals for configured operations | Trusted signing key must remain outside agent/broker; prototype has no human UI |

The research/evaluation harness often instantiates issuer, gateway, adapter, and agent in one Python process. Cryptographic separation between protocol roles therefore does not establish OS-process isolation. The separate HTTP adapter/broker paths are exercised for particular gates/benchmarks, not used in every historical replay. Deployment diagrams must label this distinction.

## Authorization conditions

- **C0–C2:** baseline conditions defined by the experiment harness.
- **C3:** original scoped bearer comparator; its scope is narrower than an unrestricted bearer token but does not implement the full resource/argument binding provided by C4.
- **C3+:** post-freeze experimental comparator with resource and typed-argument qualification and trusted local scope narrowing. The six-call parity result is only a unit-test fixture; the corpus evidence is the replay-only C3+ runs `20261209-1812-6cb3ad7` (dev) and `20261209-1813-6cb3ad7` (test) in `VERIFIED_RESULTS.md`.
- **C4:** capability-chain enforcement with signed root and delegated grants, audience/time/revocation checks, attenuation, registered tool/resource/argument matching, proof-of-possession, and replay protection.
- **Step-up:** optional independent gate after normal authorization allows a configured call. It verifies an Ed25519 approval over the exact canonical call, grant ID, principal, short lifetime, and one-use nonce.
- **Persistent replay option:** SQLite-backed nonce storage can be configured for broker, adapter (the `PersistentAdapter` class in `capauth/adapter_persistence.py`, kept outside `capauth/tools/` so the recording hash is unchanged), or step-up use. Without a database path the existing process-local store is used; independent stores on multiple hosts do not coordinate.

## Important distinctions

The Ed25519 chain authenticates signing keys and request possession; it does not identify a human without a trusted enrollment binding. Chameleon-hash modes use a trapdoor and controlled openings, so their key custody and security properties differ from ordinary signatures. The measurements do not demonstrate that chameleon hashing is more secure than Ed25519. Step-up can constrain selected operations but does not make model reasoning trustworthy or establish that a signer understood the consequence. Cryptographic scope checks also do not block harmful actions that are already within the granted scope.
