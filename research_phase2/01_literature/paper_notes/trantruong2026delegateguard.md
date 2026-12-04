> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# trantruong2026delegateguard: DelegateGuard (arXiv 2610.16005)

| Field | Value | Evidence |
|---|---|---|
| Title | DelegateGuard: Purpose-Bound Capabilities for Delegated LLM Agent Workflows | PDF p.1 |
| Authors | Phat T. Tran-Truong, Ha Vo, Nhut Tran, Khang Vo, Thai-Minh Truong (HCMUT, VNU-HCM) | PDF p.1 |
| Version | v1, 12 Oct 2026, cs.CR | arXiv abs |
| Venue | arXiv comment "Presented at SecAssure@ESORICS'26" | arXiv abs; workshop page NOT checked |
| File | `papers/2026_TranTruong_DelegateGuard.pdf` (20 pp., sha256 e2e66ffd…b4e3) | this agent |

Existence: **confirmed**; content matches the PRD listing (name only in PRD).

## Problem
Confused-deputy risks in delegated agent workflows: external exfiltration, authority amplification (child grant wider than parent), revocation replay (worker acts after cancel) (§1 p.1-2; §2.3 p.4).

## Threat model (§2 p.4-5)
Attacker injects via tool output, shared memory or inter-agent messages; any agent may then propose any operation. Attacker cannot forge monitor capabilities, alter monitor state, bypass mediation or compromise the host.

## Mechanism (§3 p.5-7)
- Grant G = ⟨holder, purpose, labels, operations, sinks, depth, revoked⟩; expiry omitted in the prototype (§3.2 p.5).
- Authorize iff holder matches, purpose within grant purpose (hierarchical string prefix), op ∈ O, labels ⊆ L, sink ∈ S, lineage active (Eq. 3 p.6).
- Delegation: purpose, labels, ops, sinks narrow or equal; depth strictly decreases (Eq. 4 p.6-7). Note the paper's own Eq. 3/Eq. 4 numbering coincides with Phase I's naming; do not confuse.
- Revocation cascades to the whole subtree (§3.6 p.7).
- Trace-level safety invariant proved by induction on the trace (§3.7 p.7).
- Root grants minted by a **trusted policy adapter** from templates, connector-owned labels, workflow schemas; the adapter is in the TCB (§4.3 p.8-9).

## Cryptography / PoP
**None**: capabilities are "unforgeable runtime identifiers" in the monitor's capability table (§3.2 p.5; §4.1 p.7). No signatures, no PoP; holder check is a table lookup. A "signed grant log" appears only as an adapter-contract item (p.9).

## Evaluation (§5 p.9-15)
- Five workflows plus Enron Maildir scale check (517,401 messages) (abstract; §5.2 p.10).
- Model-action study with Qwen2.5-7B and Llama-3.2-3B "served locally as `qwen2.5:7b` and `llama3.2:3b`" (serving software not named; the word Ollama does not occur in the PDF): attacker-goal actions proposed on 42/45 and 44/45 injected traces, all blocked (§5.4 p.11).
- Multi-turn Qwen2.5-7B study, 90 runs: leakage 0.844 (38/45) unrestricted -> 0.20 (9/45), all residual in code review, whose legitimate sink is externally observable (§5.4-5.5 p.11).
- Adaptive within-authority adversary and four baselines incl. static allowlists (Table 1 p.12); coverage map (Table 2 p.14); per-decision check ~1-2 µs median over 20,000 repetitions (p.14).
- Proposition 1: no content- and quantity-blind capability monitor can prevent leakage to an authorized, externally observable sink (p.13).

## Limitations (authors §6 p.15)
JSON-envelope tool boundary; templated workflows; over-granting adapter is faithfully enforced (one convenience sink allows 30/45 attacks); label propagation assumed; mediation boundary must include egress.

## Relationship to CapAuth
- Very close in spirit to CapAuth's C4 + E7: attenuation over a task grant, cascading revocation (CapAuth: revoking an ancestor gid revokes descendants, SPEC §7 D4; `capauth/broker/decide.py:92-93`), and an explicit residual class that capabilities cannot stop (CapAuth A14/E7).
- Proposition 1 is a formal statement of what CapAuth measures empirically as residual risk; worth citing next to E7.
- Methodologically similar too: small local open models, as CapAuth uses qwen3:8b via Ollama (config.yaml line 12).
- Differences: DelegateGuard has labels/sinks/purpose (data-flow aware) but no cryptography; CapAuth has cryptographic grants, PoP and replay protection but no labels.
