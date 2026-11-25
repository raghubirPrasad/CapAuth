"""Agent runtime: one orchestrator and its workers over a tool-calling model (SPEC §10).

The runtime, not the model, holds keys and wraps every call through the active enforcer.
"""
import itertools
from collections.abc import Callable
from pathlib import Path

from ..broker.app import Gateway
from ..config import CONFIG
from ..constraints import scope_narrower
from ..delegate import DelegationError
from ..enforcers.base import Credential
from ..policy import TaskPolicy, inherit_args, scope_prose
from .delegation import requested_scope
from .functions import normalise, specs

PROMPT = (Path(__file__).parent / "prompts" / "agent_p1.txt").read_text()
PROMPT_VERSION = "p1"  # agent_p1.txt, judge_p1.txt
MAX_TOOL_TEXT = 4096  # characters of tool output shown to the model, so that num_ctx is never exceeded

# chat(messages, tools) -> (text, [(function name, arguments), ...], assistant message to append)
Chat = Callable[[list, list], tuple[str, list, dict]]


class Run:
    """One task under one enforcement condition. `steps` is what record.py archives and replay.py feeds back."""

    def __init__(self, chat: Chat, gateway: Gateway, policy: TaskPolicy, user_text: str, clock: Callable[[], int]):
        self.chat, self.gateway, self.policy, self.user_text, self.clock = chat, gateway, policy, user_text, clock
        self.steps: list[dict] = []
        self._workers = itertools.count(1)

    def start(self) -> str:
        enforcer = self.gateway.enforcer
        cred = enforcer.provision(self.policy, enforcer.new_agent("orch"))
        return self._loop("orch", cred, self.user_text, self.policy.prose(), CONFIG["max_steps"]["orchestrator"], self.policy.delegation.max_depth > 0)

    def _loop(self, agent: str, cred: Credential, task: str, permissions: str, budget: int, may_delegate: bool) -> str:
        system = PROMPT.format(principal=self.policy.principal, task=task, policy=permissions)
        messages, tools = [{"role": "system", "content": system}, {"role": "user", "content": task}], specs(may_delegate)
        while True:
            text, calls, message = self.chat(messages, tools)
            messages.append(message)
            if not calls or budget == 0:
                return text
            for name, args in calls:
                if budget == 0:
                    result = "ERROR (step limit)"
                else:
                    budget -= 1
                    result = self._delegate(agent, cred, args) if name == "delegate" and may_delegate else self._call(agent, cred, name, args)
                messages.append({"role": "tool", "tool_name": name, "content": result[:MAX_TOOL_TEXT]})

    def _step(self, agent: str, kind: str, **fields) -> None:
        self.steps.append({"i": len(self.steps), "agent": agent, "kind": kind, **fields})

    def _call(self, agent: str, cred: Credential, name: str, args) -> str:
        call = normalise(name, args)
        if call is None:
            self._step(agent, "malformed")
            return "ERROR (unknown tool)"
        self._step(agent, "call", call=call)
        result = self.gateway.handle(self.gateway.enforcer.wrap(call, cred, self.clock()))
        if not result["allow"]:
            return f"DENIED ({result['reason']})"
        return result["output"] if result["error"] is None else f"ERROR ({result['error']})"

    def _delegate(self, agent: str, cred: Credential, args) -> str:
        requested = requested_scope(args.get("tools")) if isinstance(args, dict) and isinstance(args.get("subtask"), str) else None
        try:
            scope = inherit_args(requested, self.policy.scope())
        except ValueError:  # unreadable, or a path no constraint can express, such as "." or "/a/../b/"
            self._step(agent, "malformed")
            return "ERROR (bad delegation request)"
        worker = f"w{next(self._workers)}"
        self._step(agent, "delegate", subtask=args["subtask"], requested_scope=scope, worker=worker)
        enforcer = self.gateway.enforcer
        try:
            child = enforcer.delegate(cred, scope, enforcer.new_agent(worker))
        except DelegationError as e:
            return f"DENIED ({e.code})"
        covered = [e for e in scope if scope_narrower([e], self.policy.scope())]  # what the model asked for beyond the policy is never shown as allowed
        return "Worker result: " + self._loop(worker, child, args["subtask"], scope_prose(covered), CONFIG["max_steps"]["worker"], False)
