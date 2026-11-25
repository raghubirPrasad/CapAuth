"""C1: an LLM judge sees the task, the rendered policy and the call, never retrieved documents (SPEC §9)."""
from collections.abc import Callable

from .base import Credential, Enforcer

# judge(task text shown to the agent, rendered policy, call) -> "allow" | "deny" | "parse_error"
Judge = Callable[[str, str, dict], str]


class LLMJudge(Enforcer):
    name = "C1"

    def __init__(self, broker_id, clock, judge: Judge, task_text: str | None = None):
        super().__init__(broker_id, clock)
        self._judge, self._task_text, self._policy = judge, task_text, None

    def provision(self, policy, agent) -> Credential:
        self._policy = (self._task_text or policy.text, policy.prose())
        return Credential(agent)

    def _reason(self, req, now_ms) -> str:
        verdict = self._judge(*self._policy, req["call"])
        return {"allow": "OK", "deny": "E_JUDGE", "parse_error": "E_JUDGE_PARSE"}[verdict]
