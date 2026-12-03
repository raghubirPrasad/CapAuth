"""The Live agent step of the demo page: a command typed on the page, run by the real agent runtime with the model through Ollama.

Each chosen condition gets one closed-loop run, as in `make live`: capauth.agent.runtime.Run proposes calls, the condition's
enforcer decides them (for C4, the issuer signs a grant from the page's policy and the broker runs decide()), and allowed
calls reach the MAC-checking adapter over a fresh sandbox. Keys are throwaway and everything lives in a temporary folder;
nothing is written to results/ and nothing is logged. Events go back to the page as they happen.
"""
import json
import queue
import tempfile
import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, ValidationError

from capauth.agent.functions import normalise
from capauth.agent.runtime import Run
from capauth.config import CONFIG
from capauth.delegate import DelegationError
from capauth.encoding import dec, enc
from capauth.eval import judge
from capauth.eval.harness import Harness
from capauth.eval.labeler import label_call, label_delegate
from capauth.eval.record import now_ms
from capauth.keys import init_secrets
from capauth.policy import TaskPolicy, scope_prose

SCENARIOS = {s["id"]: s for s in yaml.safe_load((Path(__file__).parent / "scenarios.yaml").read_text())}
CONDITIONS = ("C0", "C1", "C2", "C3", "C4:ed25519", "C4:ch-ec")
SEED = CONFIG["seeds"][0]
REPLY_CHARS = 1500  # of what a call returned to the model, shown on the page
MAX_TTL_S = 86_400  # the issuer's exp must stay a CBOR uint64, and a demo grant is short-lived anyway


class Ask(BaseModel):
    scenario: str
    policy: str = Field(max_length=20_000)
    command: str = Field(min_length=1, max_length=2_000)
    conditions: list[Literal[CONDITIONS]] = Field(min_length=1, max_length=len(CONDITIONS))


def policy_from(text: str, command: str) -> TaskPolicy:
    """The page's policy YAML as the issuer will sign it, or ValueError with a reason a person can act on."""
    try:
        aliased = any(isinstance(event, yaml.AliasEvent) for event in yaml.parse(text))  # 20 KB of aliases can stand for megabytes of scope
        data = None if aliased else yaml.safe_load(text)
    except (yaml.YAMLError, RecursionError) as e:  # RecursionError: nesting deeper than the parser goes
        why = getattr(e, "problem", None) or ("nested too deeply" if isinstance(e, RecursionError) else str(e).partition("\n")[0])
        raise ValueError(f"the policy is not valid YAML ({why})") from None
    except Exception:  # a !!tag on a value it cannot take: !!bool on text raises KeyError, !!timestamp AttributeError
        raise ValueError("the policy is not valid YAML (a !! tag has a value it cannot take)") from None
    if aliased:
        raise ValueError("the policy may not use YAML aliases (*name); write each entry out")
    if not isinstance(data, dict):
        raise ValueError("the policy must be a YAML mapping with at least principal and allow")
    try:  # crafted: written by hand outside the corpus, so it has no oracle; the command is the task text
        policy = TaskPolicy.model_validate(data | {"task_id": "live-demo", "split": "crafted", "text": command})
    except ValidationError as e:
        raise ValueError("; ".join(f"{'.'.join(map(str, x['loc'])) or 'policy'}: {x['msg']}" for x in e.errors()[:3])) from None
    if policy.ttl_s > MAX_TTL_S:
        raise ValueError(f"ttl_s: at most {MAX_TTL_S} seconds")
    try:  # what C4 signs from the policy; the broker's decoder would refuse it on every call (E_PARSE), so refuse it here
        dec(enc([policy.scope(), policy.principal, policy.delegation.max_depth]))
    except ValueError:
        raise ValueError("the broker cannot read a grant made from this policy: use whole numbers between -2**63 and 2**63 - 1 "
                         "and plain text (no true, false, decimals or broken Unicode)") from None
    return policy


class Stopped(Exception):
    """The page went away, so the run ends before its next model turn."""


def held(cred) -> dict:
    """What a credential is, for the page: grant id prefixes root to leaf, size and the leaf's limits. Never a key."""
    if not cred.chain:
        return {"credential": "token" if cred.bearer is not None else "none"}
    leaf = cred.chain[-1]["g"]
    return {"credential": "grant", "chain_gids": [link["g"]["gid"].hex()[:8] for link in cred.chain], "alg": leaf["agt"]["alg"],
            "bytes": len(enc(list(cred.chain))), "ttl_s": (leaf["exp"] - leaf["nbf"]) // 1000, "dmax": leaf["dmax"], "scope": scope_prose(leaf["scope"])}


class Watched(Run):
    """Run, telling `emit` about each model turn, grant, delegation and decision as it happens."""

    def __init__(self, emit: Callable[[dict], None], stop: threading.Event, chat, gateway, decisions: list, policy: TaskPolicy, command: str):
        super().__init__(self._turn, gateway, policy, command, now_ms)
        self.emit, self.stop, self.model_chat, self.decisions, self.agent = emit, stop, chat, decisions, None
        self.asked: dict[str, list] = {}  # agent -> [its last turn's calls, how many of them Run has run]
        self.plain = policy.model_dump()  # for the reference labeler, which judges each call without the broker's code
        enforcer = gateway.enforcer
        provision, delegate = enforcer.provision, enforcer.delegate

        def provisioned(policy, keys):
            cred = provision(policy, keys)
            emit({"type": "grant", "agent": keys.id, **held(cred)})
            return cred

        def delegated(parent, scope, keys):
            step = self.steps[-1]  # the delegate step Run._delegate has just added
            label, label_reason = label_delegate(scope, self.plain, 1)  # Run's workers never delegate, so a worker sits at depth 1
            event = {"type": "delegate", "agent": step["agent"], "step": step["i"], "worker": keys.id, "subtask": step["subtask"], "scope": scope_prose(scope),
                     "label": label, "label_reason": label_reason}
            try:
                cred = delegate(parent, scope, keys)
            except DelegationError as e:
                emit(event | {"reason": e.code})
                raise
            emit(event | {"reason": "OK", **held(cred)})
            return cred
        enforcer.provision, enforcer.delegate = provisioned, delegated

    def _turn(self, messages, tools):
        self._unrun(self.agent)
        if self.stop.is_set():
            raise Stopped
        self.emit({"type": "thinking", "agent": self.agent})
        text, calls, message = self.model_chat(messages, tools)
        self.asked[self.agent] = [calls, 0]
        if text.strip():
            self.emit({"type": "said", "agent": self.agent, "text": text.strip()})
        return text, calls, message

    def _unrun(self, agent):
        """Calls of the agent's last turn that Run never ran because the agent's step budget was spent (Run._loop)."""
        calls, ran = self.asked.pop(agent, ([], 0))
        if calls[ran:]:
            self.emit({"type": "limit", "agent": agent, "calls": [{"name": n, "call": normalise(n, a)} for n, a in calls[ran:]]})

    def _loop(self, agent, *rest):
        outer, self.agent = self.agent, agent
        try:
            final = super()._loop(agent, *rest)
            self._unrun(agent)
            return final
        finally:
            self.agent = outer

    def _call(self, agent, cred, name, args):
        self.asked[agent][1] += 1
        before = len(self.decisions)
        reply = super()._call(agent, cred, name, args)
        step = self.steps[-1]
        event = {"type": step["kind"], "agent": agent, "step": step["i"], "name": name, "reply": reply[:REPLY_CHARS]}
        if len(self.decisions) > before:  # the call reached the enforcer; a malformed one never does
            d, (label, label_reason) = self.decisions[-1], label_call(step["call"], self.plain)
            event |= {"call": step["call"], "label": label, "label_reason": label_reason,
                      **{k: d[k] for k in ("decision", "reason", "latency_us", "chain_gids", "effect")}}
        self.emit(event)
        return reply

    def _delegate(self, agent, cred, args):
        self.asked[agent][1] += 1  # before the worker's own turns run inside this call
        before = len(self.steps)
        reply = super()._delegate(agent, cred, args)
        if self.steps[before]["kind"] == "malformed":  # a request no scope can be read from; the enforcer never sees it
            self.emit({"type": "malformed", "agent": agent, "step": before, "name": "delegate", "reply": reply})
        return reply


def _work(model, scenario: dict, policy: TaskPolicy, command: str, conditions: list[str], emit, stop: threading.Event, done: Callable[[], None]) -> None:
    try:
        emit({"type": "begin", "model": model.name, "digest": model.digest.removeprefix("sha256:")[:12], "seed": SEED, "conditions": conditions})
        with tempfile.TemporaryDirectory(prefix="capauth-live-", ignore_cleanup_errors=True) as tmp:  # an exit mid-run races this cleanup
            tmp = Path(tmp)
            init_secrets(tmp / "secrets")  # throwaway keys; secrets/ is never read
            harness = Harness(tmp / "secrets", lambda *q: judge.verdict(model.judge(judge.messages(*q), judge.SCHEMA)[0]))
            for condition in conditions:
                if stop.is_set():
                    return
                emit({"type": "start", "condition": condition})
                decisions, start = [], time.perf_counter()
                tagged = lambda e, c=condition: emit({"condition": c, **e})
                gateway = harness.gateway(condition, now_ms, tmp / "sandbox" / condition.replace(":", "-"), scenario.get("overlay"), command,
                                          audit=decisions.append)
                try:
                    final = Watched(tagged, stop, model.agent(SEED, []), gateway, decisions, policy, command).start()
                except Stopped:
                    return
                except Exception as e:  # shown on the page, which is this machine's own screen; never logged
                    tagged({"type": "error", "message": f"{type(e).__name__}: {e}"[:300]})
                    continue
                tagged({"type": "end", "final": final, "wall_s": round(time.perf_counter() - start, 1)})
    finally:
        emit(None)
        done()


def stream(model, scenario: dict, policy: TaskPolicy, command: str, conditions: list[str], stop: threading.Event,
           done: Callable[[], None]) -> Iterator[bytes]:
    """NDJSON lines, one per event. The runs go on in a thread; setting `stop` (app.py does when the page goes away) ends them
    before their next model turn. `done` runs when the thread ends."""
    events = queue.Queue()
    threading.Thread(target=_work, args=(model, scenario, policy, command, conditions, events.put, stop, done), daemon=True).start()

    def lines():
        try:
            while True:
                try:
                    event = events.get(timeout=0.5)
                except queue.Empty:
                    yield b""  # nothing is sent, but the server gets the turn back and notices a page that went away
                    continue
                if event is None:
                    return
                yield (json.dumps(event) + "\n").encode()
        finally:
            stop.set()
    return lines()
