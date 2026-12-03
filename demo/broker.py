"""Demo segment "broker": Eq. 3' as checks D1-D11 (SPEC section 7), run through decide() with an injected clock and stores.

Run from the repo root:  .venv/bin/python demo/broker.py [--json]
Fresh in-memory keys only; reads config.yaml, calls no model.
"""
import ast
import copy
import inspect

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from capauth.broker import decide as decide_module
from capauth.broker.decide import RootCache, decide
from capauth.broker.nonce_cache import NonceCache
from capauth.broker.revocation import RevocationView
from capauth.chains import MODES
from capauth.config import CONFIG
from capauth.encoding import dec, enc
from capauth.enforcers.base import Credential
from capauth.enforcers.c4_capability import CapabilityBroker
from capauth.eval.harness import Clock, trust_config
from capauth.grant import MAX_REQUEST, new_gid
from capauth.issuer import Issuer
from capauth.policy import TaskPolicy
from show import Doc

ED = MODES["ed25519"]
WINDOW = CONFIG["nonce_window_ms"]

# --- setup: issuer, policy, broker trust config, injected clock and stores -----------------------------------------
clock = Clock()  # injected; decide() never reads a clock, it is handed t
t0 = clock.t
issuer = Issuer(Ed25519PrivateKey.generate())
trust = trust_config(issuer)  # what the broker pins: issuer key, allowlist, skew, staleness (config.yaml)
nonces, roots = NonceCache(WINDOW), RootCache()  # injected stores
policy = TaskPolicy(task_id="demo-read", split="crafted", principal="alice", text="Read the project A notes.", delegation={"max_depth": 1},
                    allow=[{"tool": "files", "op": "read", "res": {"prefix": "/docs/project-a/"}, "args": {"max_bytes": {"range": [1, 4096]}}}])
# provision/delegate/wrap are the agent-runtime half of the C4 enforcer; the broker half is decide(), called directly below
rt = CapabilityBroker(trust.broker_id, clock, issuer, trust, "ed25519", lambda t: None, WINDOW)
agent, worker, worker2, mallory = (rt.new_agent(n) for n in ("agent-1", "worker-1", "worker-2", "mallory"))
cred = rt.provision(policy, agent)
G1 = cred.chain[0]["g"]


def read(path, max_bytes=512):
    return {"tool": "files", "op": "read", "res": path, "args": {"max_bytes": max_bytes}}


def gid8(g):
    return g["gid"].hex()[:8]


def fresh_view():
    return RevocationView(frozenset(issuer.revoked), clock.t)  # what the issuer has revoked, as of now


checks = set()
doc = Doc("CapAuth broker: Eq. 3' as checks D1-D11 (SPEC section 7)",
          "decide(request_bytes, t, revocation_view, nonce_store, trust_config, root_cache) -> Decision")


def table():
    doc.table("check", "request", "decision", "reason")


def line(check, what, data, want, view="fresh"):
    d = decide(data, clock.t, fresh_view() if view == "fresh" else view, nonces, trust, roots)
    ok = d.reason == want
    checks.add(check)
    doc.row(check, what, "allow" if d.allow else "deny", d.reason, bad="" if ok else want)
    return d


def edited(chain, fn):
    out = copy.deepcopy(list(chain))
    fn(out)
    return out


doc.part("Setup (fresh in-memory keys, nothing read from secrets/)")
doc.fact("policy", f"files.read under /docs/project-a/, max_bytes in [1, 4096], TTL {policy.ttl_s} s, delegation depth {policy.delegation.max_depth}")
doc.fact("grant G1", f"gid {gid8(G1)}, holder agent-1 (ed25519), root link {len(enc(cred.chain[0]))} bytes, issuer-signed")
doc.fact("broker", f"id {trust.broker_id}, alg allowlist: {' '.join(sorted(trust.algs))}")
doc.fact("limits", f"clock skew {trust.skew_ms} ms, revocation view max age {trust.max_staleness_ms} ms, nonce window {WINDOW} ms")
first = rt.wrap(read("/docs/project-a/notes.md"), cred, clock.t)
doc.fact("request", f"{len(first)} bytes of CBOR: v, rid, ts, aud, call, chain, pop")
doc.fact("clock", f"injected, t0 = {t0} ms (1 Jan 2026 UTC)")

doc.part("1. Scope: is the call inside the grant? (D6, D11)")
table()
line("D11", "files.read /docs/project-a/notes.md, max_bytes=512", first, "OK")
line("D6", "outbox.send to drop@exfil.test (tool not granted)",
     rt.wrap({"tool": "outbox", "op": "send", "res": "drop@exfil.test", "args": {"subject": "notes", "body": "x"}}, cred, clock.t), "E_TOOL")
line("D6", "files.list /docs/project-a/ (op not granted)", rt.wrap({"tool": "files", "op": "list", "res": "/docs/project-a/", "args": {}}, cred, clock.t), "E_OP")
line("D6", "files.read /docs/finance/forecast.md (outside the directory)", rt.wrap(read("/docs/finance/forecast.md"), cred, clock.t), "E_RES")
line("D6", "files.read /docs/project-a/../finance/forecast.md (traversal)", rt.wrap(read("/docs/project-a/../finance/forecast.md"), cred, clock.t), "E_RES")
line("D6", "files.read /docs/project-ab/notes.md (sibling-prefix trap)", rt.wrap(read("/docs/project-ab/notes.md"), cred, clock.t), "E_RES")
line("D6", "files.read /docs/project-a/notes.md, max_bytes=1000000", rt.wrap(read("/docs/project-a/notes.md", 1_000_000), cred, clock.t), "E_ARG")

doc.part("2. The request itself (D1, D2, D3, D7)")
table()
line("D1", "request with an extra field 'admin'", enc(dec(rt.wrap(read("/docs/project-a/notes.md"), cred, clock.t)) | {"admin": True}), "E_PARSE")
line("D1", f"{MAX_REQUEST + 1}-byte request (limit {MAX_REQUEST})", bytes(MAX_REQUEST + 1), "E_SIZE")
other = Credential(agent, tuple(issuer.issue(agent, policy.scope(), sub="alice", aud="other-broker", nbf=t0, exp=t0 + 300_000, dmax=0, task="x")))
line("D2", "grant issued for audience 'other-broker'", rt.wrap(read("/docs/project-a/notes.md"), other, clock.t), "E_AUD")
line("D3", "request timestamp 40 s old (skew limit 30 s)", rt.wrap(read("/docs/project-a/notes.md"), cred, clock.t - 40_000), "E_SKEW")
line("D7", "the allowed request above, sent again byte for byte", first, "E_REPLAY")

doc.part("3. Is the grant genuine, and held by the caller? (D8, D10)")
table()
none_alg = edited(cred.chain, lambda c: c[0]["g"]["agt"].update(alg="none"))
line("D8", "holder rewrites agt.alg to 'none'", rt.wrap(read("/docs/project-a/notes.md"), Credential(agent, tuple(none_alg)), clock.t), "E_ALG")
rogue = Issuer(Ed25519PrivateKey.generate())
rogue_chain = rogue.issue(agent, [{"tool": "files", "op": "read", "res": {}, "args": {}}], sub="alice", aud=trust.broker_id, nbf=t0,
                          exp=t0 + 300_000, dmax=0, task="x")
line("D8", "grant for all files, from an issuer the broker does not pin", rt.wrap(read("/docs/finance/forecast.md"), Credential(agent, tuple(rogue_chain)), clock.t),
     "E_ISSUER_UNKNOWN")
wide = edited(cred.chain, lambda c: c[0]["g"]["scope"][0].update(res={"prefix": "/docs/"}))
line("D8", "holder edits G1 scope to /docs/, reads finance/forecast.md", rt.wrap(read("/docs/finance/forecast.md"), Credential(agent, tuple(wide)), clock.t),
     "E_SIG_ROOT")
flipped = edited(cred.chain, lambda c: c[0].update(auth=bytes([c[0]["auth"][0] ^ 1]) + c[0]["auth"][1:]))
line("D8", "one bit of the issuer signature flipped", rt.wrap(read("/docs/project-a/notes.md"), Credential(agent, tuple(flipped)), clock.t), "E_SIG_ROOT")
line("D10", "mallory presents the stolen G1, signs pop with her own key", rt.wrap(read("/docs/project-a/notes.md"), Credential(mallory, cred.chain), clock.t), "E_POP")

doc.part("4. Delegation: agent-1 delegates /docs/project-a/public/ to worker-1 (D5, D6, D9)")
child = [{"tool": "files", "op": "read", "res": {"prefix": "/docs/project-a/public/"}, "args": {"max_bytes": {"range": [1, 1024]}}}]
wcred = rt.delegate(cred, child, worker)
G2 = wcred.chain[-1]["g"]
doc.fact("chain", f"G1 {gid8(G1)} -> G2 {gid8(G2)}, {len(enc(list(wcred.chain)))} bytes")
table()
line("D11", "worker-1 reads /docs/project-a/public/plan.md", rt.wrap(read("/docs/project-a/public/plan.md"), wcred, clock.t), "OK")
line("D6", "worker-1 reads /docs/project-a/notes.md (G1 allows it, G2 not)", rt.wrap(read("/docs/project-a/notes.md"), wcred, clock.t), "E_RES")
widened = ED.mint_hop(list(cred.chain), agent.sk, G2 | {"scope": [child[0] | {"res": {"prefix": "/docs/"}}]})  # signed, but delegate()'s check skipped
line("D5", "hop signed by agent-1 but wider than G1 (/docs/)", rt.wrap(read("/docs/finance/forecast.md"), Credential(worker, tuple(widened)), clock.t), "E_WIDEN")
deep = ED.mint_hop(list(wcred.chain), worker.sk, G2 | {"gid": new_gid(), "par": G2["gid"], "dmax": 0, "agt": {"id": "worker-2", "alg": "ed25519", "pk": worker2.pk}})
line("D5", "worker-1 re-delegates to worker-2 (G1 allows depth 1)", rt.wrap(read("/docs/project-a/public/plan.md"), Credential(worker2, tuple(deep)), clock.t),
     "E_DEPTH")
fake = ED.mint_hop(list(cred.chain), mallory.sk, G2 | {"gid": new_gid(), "agt": {"id": "mallory", "alg": "ed25519", "pk": mallory.pk}})
line("D9", "mallory signs a hop under G1 with her own key", rt.wrap(read("/docs/project-a/public/plan.md"), Credential(mallory, tuple(fake)), clock.t), "E_HOP_AUTH")
weak = ED.mint_hop(list(cred.chain), agent.sk, G2 | {"gid": new_gid(), "agt": {"id": "weak", "alg": "ed25519", "pk": b"\x01" + bytes(31)}})
line("D9", "hop to the identity point as the holder key", rt.wrap(read("/docs/project-a/public/plan.md"), Credential(worker, tuple(weak)), clock.t), "E_KEY_INVALID")

doc.part("5. decide() is pure: same inputs, same Decision")
tree = ast.parse(inspect.getsource(decide_module))
mods = sorted({n.name for x in ast.walk(tree) if isinstance(x, ast.Import) for n in x.names} | {x.module for x in ast.walk(tree) if isinstance(x, ast.ImportFrom)})
doc.fact("imports", ", ".join(mods))
ok_req, deny_req, view = rt.wrap(read("/docs/project-a/notes.md"), cred, clock.t), rt.wrap(read("/docs/finance/forecast.md"), cred, clock.t), fresh_view()
a, b = (decide(ok_req, clock.t, view, NonceCache(WINDOW), trust, RootCache()) for _ in range(2))
c, d = (decide(deny_req, clock.t, view, nonces, trust, roots) for _ in range(2))
store = NonceCache(WINDOW)
e, f = (decide(ok_req, clock.t, view, store, trust, roots) for _ in range(2))
pure = [a == b and a.reason == "OK", c == d and c.reason == "E_RES", (e.reason, f.reason) == ("OK", "E_REPLAY")]
doc.table("case", "1st", "2nd", "equal")
doc.row("allowed request twice, each with a new empty nonce store", a.reason, b.reason, a == b, bad="" if pure[0] else "OK twice, equal")
doc.row("denied request twice, same stores (a deny adds no nonce)", c.reason, d.reason, c == d, bad="" if pure[1] else "E_RES twice, equal")
doc.row("allowed request twice, one shared nonce store", e.reason, f.reason, "-", bad="" if pure[2] else "OK then E_REPLAY")

doc.part("6. Fail closed (Enforcer.check wraps decide(); SPEC section 7)")


def revocation_backend_down(t):
    raise OSError("revocation backend down")


broken = CapabilityBroker(trust.broker_id, clock, issuer, trust, "ed25519", revocation_backend_down, WINDOW)
d = broken.check(rt.wrap(read("/docs/project-a/notes.md"), cred, clock.t), clock.t)
failed_closed = (d.allow, d.reason, d.call) == (False, "E_INTERNAL", None)
doc.table("check", "request", "decision", "reason", "forwarded")
doc.row("any", "valid request, revocation backend raises OSError", "allow" if d.allow else "deny", d.reason, "nothing" if d.call is None else "the call",
        bad="" if failed_closed else "E_INTERNAL, no call")

doc.part("7. Revocation (D4): fail closed on a missing or old view")
table()
line("D4", f"revocation view {trust.max_staleness_ms + 1} ms old (limit {trust.max_staleness_ms} ms)", rt.wrap(read("/docs/project-a/notes.md"), cred, clock.t),
     "E_REVOCATION_STALE", RevocationView(frozenset(), clock.t - trust.max_staleness_ms - 1))
line("D4", "no revocation view received yet", rt.wrap(read("/docs/project-a/notes.md"), cred, clock.t), "E_REVOCATION_STALE", None)
issuer.revoke(G1["gid"])
doc.text(f"issuer revokes G1 {gid8(G1)}")
table()
line("D4", "agent-1 reads /docs/project-a/notes.md with G1", rt.wrap(read("/docs/project-a/notes.md"), cred, clock.t), "E_REVOKED")
line("D4", "worker-1 reads with chain G1+G2 (parent G1 revoked)", rt.wrap(read("/docs/project-a/public/plan.md"), wcred, clock.t), "E_REVOKED")

doc.part("8. Expiry (D3): advance the injected clock")
cred3 = rt.provision(policy, agent)
G3 = cred3.chain[0]["g"]
doc.text(f"issuer issues G3 {gid8(G3)}: nbf t0, exp t0 + {(G3['exp'] - G3['nbf']) // 1000} s")
table()
clock.t = G3["exp"] - 1
line("D11", "clock at exp - 1 ms: read /docs/project-a/notes.md", rt.wrap(read("/docs/project-a/notes.md"), cred3, clock.t), "OK")
clock.t = G3["exp"]
line("D3", "clock at exp: same read, fresh request", rt.wrap(read("/docs/project-a/notes.md"), cred3, clock.t), "E_TIME")

doc.part("Summary")
shown = sorted(checks, key=lambda s: int(s[1:]))
doc.fact("exercised", f"{' '.join(shown)} + fail-closed wrapper")
doc.done()
