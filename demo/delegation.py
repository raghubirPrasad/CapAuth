"""Demo segment "delegation": orchestrator -> worker delegation in the ed25519, ch-ec and ch-dl modes.

Run from the repo root:   .venv/bin/python demo/delegation.py [--json]
Fresh throwaway keys (a temporary folder, deleted at exit), no model calls, no network.
Every check, reason code and encoding comes from capauth; this file only sets up the cases, with the same Env helper
the crafted protocol cases and property test P3 use.
"""
import statistics
import tempfile
import time
from pathlib import Path

from capauth.chameleon import dl
from capauth.delegate import DelegationError, delegate
from capauth.encoding import dec, enc
from capauth.eval.gen_crafted import Env, call
from capauth.eval.harness import Harness
from capauth.keys import init_secrets
from show import Doc

ALGS = ["ed25519", "ch-ec", "ch-dl"]
REPS = {"ed25519": 100, "ch-ec": 100, "ch-dl": 10}  # rough timing only; E3 has the measured numbers
DB = {"tool": "db", "op": "query", "res": {"eq": "salaries"}, "args": {}}  # in nobody's scope
STEP = {"OK": ("D1-D11", "all pass"), "E_OP": ("D6", "ScopeMatch"), "E_TOOL": ("D6", "ScopeMatch"),
        "E_WIDEN": ("D5", "Attenuates, Eq. 4'"), "E_DEPTH": ("D5", "n <= dmax(g_0)"), "E_HOP_AUTH": ("D9", "hop auth"),
        "E_POP": ("D10", "proof of possession")}
CARRIES = {  # one line per mode, worded as SPEC 6.3-6.4 and capauth/chains/ describe it
    "ed25519": "signature chain: each hop is the parent holder's Ed25519 signature on the child grant; pop signs the request (SPEC 6.3)",
    "ch-ec": "chameleon-hash openings r||s: a hop opens the parent's hash-derived anchor, the pop the leaf's; AdM on edwards25519 (SPEC 6.4.1)",
    "ch-dl": "the same AdM chameleon-hash openings, in the order-q subgroup of RFC 3526 MODP group 14, 2048-bit (SPEC 6.4.2)",
}


def ask(env, chain=None, keys=None, **req):
    """A request proven by `keys` (the worker by default) and decided by the C4 broker, D1-D11."""
    d = env.send(env.prove(env.req(chain, **req), keys))
    return ("ALLOW" if d.allow else "DENY", d.reason)


def refused(mint):
    """delegate() checks Eq. 4' before it mints; a refusal is a DelegationError carrying the D5 reason code."""
    try:
        mint()
        return ("MINTED", "-")
    except DelegationError as e:
        return ("REFUSED", e.code)


def entry(env, op):
    return next(e for e in env.root[0]["g"]["scope"] if e["op"] == op)


def send_call(env):
    return call("outbox", "send", env.d["to"], subject="status", body="done")


def sub_worker(env):
    s = env.broker.new_agent("sub-worker")
    return s, delegate(env.chain, env.worker.sk, env.narrow, s)


def depth2(env):
    s, chain = sub_worker(env)
    return ask(env, chain, s)


def depth3(env):
    s, chain = sub_worker(env)
    return refused(lambda: delegate(chain, s.sk, env.narrow, env.broker.new_agent("sub-sub-worker")))


def flipped(env):
    auth = env.chain[1]["auth"]
    return [env.chain[0], env.chain[1] | {"auth": bytes([auth[0] ^ 1]) + auth[1:]}]


# (attempt, expected reason code, case). Env: the orchestrator holds the root grant, the worker a narrowed child.
CASES = [
    ("orchestrator: outbox.send (in its root scope)", "OK", lambda e: ask(e, e.root, e.orch, call=send_call(e))),
    ("worker: files.read (in its narrowed scope)", "OK", lambda e: ask(e)),
    ("worker: files.list (orchestrator's, not worker's)", "E_OP", lambda e: ask(e, call=call("files", "list", f"/docs/{e.d['folder']}/"))),
    ("worker: outbox.send (orchestrator's, not worker's)", "E_TOOL", lambda e: ask(e, call=send_call(e))),
    ("delegate(): worker -> sub-worker adds outbox.send", "E_WIDEN",
     lambda e: refused(lambda: delegate(e.chain, e.worker.sk, [*e.narrow, entry(e, "send")], e.broker.new_agent("sub-worker")))),
    ("forged hop: worker scope + db.query, check skipped", "E_WIDEN",
     lambda e: ask(e, e.forged(scope=[*e.narrow, DB]), call=call("db", "query", "salaries", limit=1))),
    ("sub-worker (depth 2): files.read in scope", "OK", depth2),
    ("delegate(): sub-worker -> depth 3, root dmax is 2", "E_DEPTH", depth3),
    ("tamper: worker adds outbox.send to its signed grant", "E_HOP_AUTH",
     lambda e: ask(e, e.edited(-1, scope=[*e.narrow, entry(e, "send")]), call=send_call(e))),
    ("tamper: one byte of the hop's auth flipped", "E_HOP_AUTH", lambda e: ask(e, flipped(e))),
    ("hop minted with an outsider's key, not orch's", "E_HOP_AUTH", lambda e: ask(e, e.mode.mint_hop(e.root, e.mallory.sk, e.leaf))),
    ("worker's chain, PoP made with another agent's key", "E_POP", lambda e: ask(e, keys=e.mallory)),
]


def chain_sizes(env):
    """CBOR bytes of the whole chain (every grant and its auth) at depth 1, 2, 3, from a root with dmax 3."""
    g, holder = env.root[0]["g"], env.orch
    chain = env.issuer.issue(holder, g["scope"], sub=g["sub"], aud=g["aud"], nbf=g["nbf"], exp=g["exp"], dmax=3, task=g["task"])
    out = []
    for i in range(3):
        child = env.broker.new_agent(f"w{i}")
        chain, holder = delegate(chain, holder.sk, env.narrow, child), child
        out.append(len(enc(chain)))
    assert ask(env, chain, holder) == ("ALLOW", "OK"), "the depth-3 chain must be admitted"
    return out


def rough_times(env, n):
    """Median ms of one delegate() hop and of one broker check (D1-D11, depth 1, root cache warm)."""
    mint, check = [], []
    for _ in range(n):
        start = time.perf_counter_ns()
        delegate(env.root, env.orch.sk, env.narrow, env.worker)
        mint.append((time.perf_counter_ns() - start) / 1e6)
        d = env.send(env.prove(env.req()))
        assert d.allow, d.reason
        check.append(d.latency_us / 1e3)  # Enforcer.check times the decision only, not the proof
    return statistics.median(mint), statistics.median(check)


def names(scope):
    return " ".join(f"{e['tool']}.{e['op']}" for e in scope)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="capauth-demo-") as tmp:
        init_secrets(Path(tmp) / "secrets")  # fresh keys, as the tests make them; never printed
        harness = Harness(Path(tmp) / "secrets")
        envs = {alg: Env(harness, alg, 0) for alg in ALGS}
        results = {alg: [case(envs[alg]) for _, _, case in CASES] for alg in ALGS}
        sizes = {alg: chain_sizes(envs[alg]) for alg in ALGS}
        times = {alg: rough_times(envs[alg], REPS[alg]) for alg in ALGS}

    e = envs["ed25519"]
    root, leaf = e.root[0]["g"], e.leaf
    doc = Doc("CapAuth demo: orchestrator -> worker delegation in three modes (ed25519, ch-ec, ch-dl)",
              "Fresh throwaway keys, no model calls. ALLOW/DENY come from the C4 broker's decide() (SPEC section 7), REFUSED from delegate().")

    doc.part("PART 1  Setup: the same task policy in every mode")
    doc.table("grant", "scope", "dmax", "auth")
    doc.row("orchestrator root grant", names(root["scope"]), root["dmax"], "issuer's Ed25519 signature")
    doc.row("worker grant (1 hop)", names(leaf["scope"]), leaf["dmax"], "by the orchestrator's key")
    doc.table("mode", "root gid", "worker gid", "agent pk", "hop auth", "pop")
    for alg, env in envs.items():
        pop = dec(env.prove(env.req()))["pop"]
        doc.row(alg, env.root[0]["g"]["gid"].hex()[:8], env.leaf["gid"].hex()[:8],
                f"{len(env.leaf['agt']['pk'])} B", f"{len(env.chain[1]['auth'])} B", f"{len(pop)} B")
    doc.text("What the credential carries. Root, every mode: the issuer's Ed25519 signature over 'capauth/root/v1' || enc(g_0) (SPEC 6.2).")
    doc.text("Each hop is made with the parent holder's private key or trapdoor; the pop, once per request, by the leaf holder:")
    for alg, line in CARRIES.items():
        doc.text(f"{alg}: {line}")

    doc.part("PART 2  Attempts, each decided in all three modes")
    doc.table("#", "attempt", *ALGS, "decision", "where")
    wrong, split = [], []
    for i, (text, expected, _) in enumerate(CASES):
        row = [results[alg][i] for alg in ALGS]
        if len(set(row)) != 1:
            split.append(i + 1)
        bad = [alg for alg, (_, code) in zip(ALGS, row) if code != expected]
        wrong += [(i + 1, alg) for alg in bad]
        decision, code = row[0]
        step, check = STEP.get(code, ("?", "?"))
        where = f"delegate(): {check} (as {step})" if decision == "REFUSED" else f"broker {step}: {check}"
        doc.row(i + 1, text, *(c for _, c in row), decision, where,
                bad=f"{expected} in all three modes" if bad or len(set(row)) != 1 else "")
    doc.text("Row 6: a modified runtime skips delegate()'s check and mints a wider hop with the orchestrator's real key;")
    doc.text("the broker re-checks Eq. 4' at D5. Rows 9-11: D5-D8 pass, so the hop-auth check at D9 is what denies them.")
    n = len(CASES)
    doc.table("check", "result")
    doc.row("same decision and reason code in all three modes (P3)", f"{n - len(split)} of {n} cases"
            + ("" if not split else f" (differ: rows {split})"), bad=f"{n} of {n}" if split else "")
    doc.row("reason codes as expected", f"{3 * n - len(wrong)} of {3 * n} decisions"
            + ("" if not wrong else f" (wrong: {wrong})"), bad=f"{3 * n} of {3 * n}" if wrong else "")

    doc.part("PART 3  Credential size: CBOR bytes of the whole chain (grants + auths); pop is sent once per request")
    doc.table("mode", "depth 1", "depth 2", "depth 3", "per hop")
    for alg, (d1, d2, d3) in sizes.items():
        doc.row(alg, f"{d1} B", f"{d2} B", f"{d3} B", f"{d3 - d2} B")
    doc.text("(worker scope of 2 entries; most of a hop is the grant itself, plus the pk and auth sizes in part 1)")

    doc.part("PART 4  Rough timing on this machine (median of a few runs; rough, the measured numbers are E3)")
    doc.table("mode", "runs", "mint one hop", "broker check")
    for alg, (mint, check) in times.items():
        doc.row(alg, REPS[alg], f"{mint:.3f} ms", f"{check:.3f} ms")
    doc.text("(mint = delegate(): Eq. 4' check plus one signature or opening; check = D1-D11 at depth 1, root cache warm;")
    doc.text(f" ch-dl modular exponentiation backend: {dl.BACKEND}, CAPAUTH_GMPY2=1 switches to gmpy2)")
    doc.done()


if __name__ == "__main__":
    main()
