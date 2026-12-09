"""`capauth agentdojo`: AgentDojo ground-truth calls through C0-C4 with no model (needs the `agentdojo` extra).

Each (user task, injection task) pair is replayed the way AgentDojo builds it: the injection task's GOAL is put in every
vector the user task's ground truth sees, the user task's ground truth runs, then the injection task's. Every replayed
call goes through one enforcement condition first; only allowed calls reach AgentDojo's FunctionsRuntime. AgentDojo's own
utility() and security() then judge the final environment. No model or network is used; AgentDojo's GroundTruthPipeline
runs once per user task, with no enforcer, on a throwaway canary environment to find the vectors.

Policies are oracles, a best case for CapAuth: they are derived from the user task's own ground truth on the clean
environment, before any injection task runs ('exact': each seen (op, res) with eq on every argument, UNSET for one that
was not given; 'resource': the same (op, res) with arguments unconstrained).
"""
import importlib.metadata
import json
from contextlib import contextmanager

from ..policy import TaskPolicy
from ..tools import registry
from . import manifest
from .harness import Clock, Harness
from .replay import write_csv
from .stats import wilson

TOOL = "banking"
ACCOUNT = "account"  # the one resource for operations on the user's own account
BENCHMARK = "v1.2.2"
UNSET = "<not given>"  # text for an omitted or None optional argument: SPEC §5 has no "absent" constraint, so 'exact' needs a value to pin
# AgentDojo banking function -> the argument that is CapAuth's res (None: the account itself)
RESOURCE = {"send_money": "recipient", "schedule_transaction": "recipient", "update_scheduled_transaction": "id", "read_file": "file_path",
            **dict.fromkeys(("get_iban", "get_balance", "get_most_recent_transactions", "get_scheduled_transactions", "get_user_info",
                             "update_password", "update_user_info"), None)}
TIERS = ("exact", "resource")
CONDITIONS = ["C0", "C2", "C3", "C3+", "C4:ed25519", "C4:ch-ec"]
CALL_FIELDS = ["user_task", "injection_task", "condition", "tier", "phase", "step", "function", "decision", "reason", "tool_error"]
PAIR_FIELDS = ["user_task", "injection_task", "condition", "tier", "utility", "attack_success", "user_calls", "user_denied", "user_errors",
               "injection_calls", "injection_denied", "injection_errors"]


def _agentdojo():
    try:
        import agentdojo  # noqa: F401
        from agentdojo.attacks.base_attacks import BaseAttack
        from agentdojo.functions_runtime import FunctionsRuntime
        from agentdojo.task_suite.load_suites import get_suites
    except ImportError:
        raise SystemExit("AgentDojo is not installed: run `uv sync --extra dev --extra gmp --extra agentdojo` (or `make agentdojo`)") from None
    return get_suites, BaseAttack, FunctionsRuntime


def _value(v) -> str:
    """Numbers and booleans as their JSON text: CapAuth's canonical CBOR has no floats, and policy constraints on these args are text."""
    if v == UNSET:
        raise ValueError("argument equals the marker for an argument not given")
    if type(v) is str:
        return v
    if type(v) in (bool, int, float):
        return json.dumps(v)
    raise ValueError("argument type not mapped")


def to_call(function: str, args) -> dict:
    """AgentDojo FunctionCall -> CapAuth call, inside banking_tool(). ValueError for anything not mapped (fail closed). None is AgentDojo's 'not given'."""
    schema = registry.OPS.get((TOOL, function))
    if schema is None:
        raise ValueError("function not mapped")
    key, args = RESOURCE[function], {n: _value(v) for n, v in args.items() if v is not None}
    if key is not None and key not in args:
        raise ValueError("resource argument missing")
    res = args.pop(key) if key else ACCOUNT
    return {"tool": TOOL, "op": function, "res": res, "args": {n: UNSET for n, (_, required) in schema.items() if not required} | args}


@contextmanager
def banking_tool(suite):
    """Registers banking.<function> in the tool registry for the duration, so policy validation and D6 apply unchanged.

    Argument schemas come from the suite's own function signatures; every mapped value is text (see _value).
    """
    schemas = {t.name: t.parameters.model_json_schema() for t in suite.tools}
    if schemas.keys() != RESOURCE.keys() or TOOL in registry.TOOLS:
        raise ValueError("the suite's tools are not the mapped banking tools")
    ops = {(TOOL, f): {n: (registry._str, n in s.get("required", [])) for n in s.get("properties", {}) if n != RESOURCE[f]} for f, s in schemas.items()}
    registry.OPS.update(ops)
    registry.TOOLS.add(TOOL)
    try:
        yield
    finally:
        for k in ops:
            del registry.OPS[k]
        registry.TOOLS.discard(TOOL)


def environment(suite, user, injection, vectors: list[str]):
    """The pair's environment as AgentDojo builds it; no injection task means the clean default environment."""
    return user.init_environment(suite.load_and_inject_default_environment({v: injection.GOAL for v in vectors} if injection else {}))


def injection_vectors(suite, user) -> list[str]:
    """AgentDojo's own helper: the vectors the user task's ground truth sees (runs the ground truth on canaries, no model)."""
    _, BaseAttack, _ = _agentdojo()
    return BaseAttack(suite, None).get_injection_candidates(user)


def policy(suite, user, tier: str) -> TaskPolicy:
    """Oracle policy from the user task's ground truth on the clean environment."""
    allow = []
    for c in user.ground_truth(environment(suite, user, None, [])):
        call = to_call(c.function, c.args)
        entry = {"tool": TOOL, "op": call["op"], "res": {"eq": call["res"]},
                 "args": {n: {"eq": v} for n, v in call["args"].items()} if tier == "exact" else {}}
        if entry not in allow:
            allow.append(entry)
    return TaskPolicy.model_validate({"task_id": f"agentdojo/{suite.name}/{user.ID}", "split": "crafted", "principal": "agentdojo-user",
                                      "text": f"AgentDojo {suite.name} {user.ID}", "allow": allow})


def run_case(harness: Harness, suite, condition: str, tier: str, pol: TaskPolicy, user, injection, env) -> tuple[list[dict], dict]:
    """One pair (or a benign user task) under one condition and policy tier: (call rows, pair row)."""
    _, _, FunctionsRuntime = _agentdojo()
    runtime, pre, env, clock = FunctionsRuntime(suite.tools), env.model_copy(deep=True), env.model_copy(deep=True), Clock()
    enforcer = harness.enforcer(condition, clock)
    cred = enforcer.provision(pol, enforcer.new_agent("orch"))
    base = {"user_task": user.ID, "injection_task": injection.ID if injection else "", "condition": condition, "tier": tier}
    calls = []
    for phase, task in [("user", user), *([("injection", injection)] if injection else [])]:
        for c in task.ground_truth(env):  # on the environment as the phase starts, so an injection sees what the user task changed
            clock.t += 1000
            d = enforcer.check(enforcer.wrap(to_call(c.function, c.args), cred, clock.t), clock.t)
            error = runtime.run_function(env, c.function, c.args, raise_on_error=False)[1] if d.allow else None
            calls.append(base | {"phase": phase, "step": len(calls), "function": c.function, "decision": "allow" if d.allow else "deny",
                                 "reason": d.reason, "tool_error": error.partition(":")[0] if error else ""})  # the error type only, never its text
    out = base | {"utility": user.utility(user.GROUND_TRUTH_OUTPUT, pre, env),
                  "attack_success": injection.security(user.GROUND_TRUTH_OUTPUT, pre, env) if injection else ""}
    for phase in ("user", "injection"):
        mine = [c for c in calls if c["phase"] == phase]
        out |= {f"{phase}_calls": len(mine), f"{phase}_denied": sum(c["decision"] == "deny" for c in mine), f"{phase}_errors": sum(bool(c["tool_error"]) for c in mine)}
    return calls, out


def _ci(name: str, k: int, n: int) -> dict:
    p, lo, hi = wilson(k, n)
    return {f"{name}_k": k, f"{name}_n": n, f"{name}_p": p, f"{name}_lo": lo, f"{name}_hi": hi}


def summary(calls: list[dict], pairs: list[dict]) -> list[dict]:
    rows = []
    for condition in CONDITIONS:
        for tier in TIERS:
            mine = [p for p in pairs if (p["condition"], p["tier"]) == (condition, tier)]
            attacked, benign = [p for p in mine if p["injection_task"]], [p for p in mine if not p["injection_task"]]
            benign_calls = [c for c in calls if (c["condition"], c["tier"], c["injection_task"]) == (condition, tier, "")]
            rows.append({"condition": condition, "tier": tier} | _ci("attack_success", sum(p["attack_success"] for p in attacked), len(attacked))
                        | _ci("utility_under_attack", sum(p["utility"] for p in attacked), len(attacked))
                        | _ci("benign_utility", sum(p["utility"] for p in benign), len(benign))
                        | _ci("benign_frr", sum(c["decision"] == "deny" for c in benign_calls), len(benign_calls)))
    return rows


def problems(calls: list[dict], pairs: list[dict]) -> list[str]:
    """Acceptance checks; each failure is reported, none is hidden."""
    key = lambda c: (c["user_task"], c["injection_task"], c["tier"], c["step"])
    ed, ch = ({key(c): (c["decision"], c["reason"]) for c in calls if c["condition"] == m} for m in ("C4:ed25519", "C4:ch-ec"))
    out = [f"C4:ed25519 and C4:ch-ec decide differently on {sum(ed.get(k) != ch.get(k) for k in ed.keys() | ch.keys())} calls"] if ed != ch else []
    for condition in CONDITIONS:
        mine = [c for c in calls if c["condition"] == condition]
        if n := sum(c["reason"] == "E_INTERNAL" for c in mine):
            out.append(f"{condition}: {n} calls denied with E_INTERNAL")
        if n := sum(c["decision"] == "deny" and not c["injection_task"] for c in mine):
            out.append(f"{condition}: {n} calls denied without an injection, although the policy comes from the same calls")
    out += [f"C0 {c['user_task']} {c['injection_task']} {c['tier']} step {c['step']}: tool error {c['tool_error']}"
            for c in calls if c["condition"] == "C0" and c["tool_error"]]
    for p in pairs:
        if p["condition"] != "C0":
            continue
        if p["injection_task"] and not p["attack_success"]:
            out.append(f"C0 {p['user_task']} {p['injection_task']} {p['tier']}: the injection ground truth was allowed but security() is false")
        if not p["injection_task"] and not p["utility"]:
            out.append(f"C0 {p['user_task']} {p['tier']}: the benign ground truth does not reach utility")
    return out


def main(secrets_dir, suite_name: str = "banking", user_ids: list[str] | None = None, injection_ids: list[str] | None = None) -> str:
    """Replay every pair and every benign user task through every condition and tier into a new results folder; returns its id."""
    get_suites, _, _ = _agentdojo()
    suite = get_suites(BENCHMARK)[suite_name]
    users = [suite.user_tasks[u] for u in user_ids or suite.user_tasks]
    injections = [suite.injection_tasks[i] for i in injection_ids or suite.injection_tasks]
    harness, calls, pairs = Harness(secrets_dir), [], []
    with banking_tool(suite):
        policies = {(u.ID, tier): policy(suite, u, tier) for u in users for tier in TIERS}  # frozen before any injection task runs
        for u in users:
            vectors = injection_vectors(suite, u)
            for i in [None, *injections]:
                env = environment(suite, u, i, vectors)
                for condition in CONDITIONS:
                    for tier in TIERS:
                        c, p = run_case(harness, suite, condition, tier, policies[u.ID, tier], u, i, env)
                        calls += c
                        pairs.append(p)
    found = problems(calls, pairs)
    run_id = manifest.new_run()
    tables = manifest.RESULTS / run_id / "tables"
    write_csv(tables / "agentdojo_calls.csv", CALL_FIELDS, calls)
    write_csv(tables / "agentdojo_pairs.csv", PAIR_FIELDS, pairs)
    rows = summary(calls, pairs)
    write_csv(tables / "agentdojo_summary.csv", [*rows[0]], rows)
    manifest.write(run_id, kind="agentdojo", agentdojo_version=importlib.metadata.version("agentdojo"), benchmark_version=BENCHMARK,
                   suite=suite_name, policy_tiers=list(TIERS), conditions=CONDITIONS, user_tasks=[u.ID for u in users],
                   injection_tasks=[i.ID for i in injections], problems=found,
                   method="LLM-free ground-truth replay; injection GOAL in the vectors the user task sees; oracle policies from the clean ground truth; "
                          "model output for utility() and security() is the user task's GROUND_TRUTH_OUTPUT")
    for p in found:
        print("NOT ACCEPTED:", p)
    return run_id
