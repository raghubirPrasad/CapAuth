"""The interface every condition implements (SPEC §9) and what they share."""
import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from ..broker.decide import Decision, parse
from ..chains import MODES
from ..encoding import enc
from ..keys import AgentKeys


@dataclass(frozen=True)
class Credential:
    keys: AgentKeys | None = None
    chain: tuple = ()
    bearer: bytes | None = None


class Enforcer:
    """provision/delegate/wrap run in the agent runtime; check runs in the broker and fails closed."""
    name: str
    alg = "ed25519"  # algorithm of the agent keys this condition expects

    def __init__(self, broker_id: str, clock: Callable[[], int]):
        self.broker_id, self.clock = broker_id, clock

    def new_agent(self, agent_id: str) -> AgentKeys:
        sk, pk = MODES[self.alg].keygen()
        return AgentKeys(agent_id, self.alg, pk, sk)

    def provision(self, policy, agent: AgentKeys) -> Credential:
        return Credential(agent)

    def delegate(self, parent: Credential, child_scope: list[dict], child: AgentKeys) -> Credential:
        return Credential(child, bearer=parent.bearer)  # a bearer credential is simply copied

    def wrap(self, call: dict, cred: Credential | None, now_ms: int) -> bytes:
        req: dict[str, Any] = {"v": 1, "rid": secrets.token_bytes(16), "ts": now_ms, "aud": self.broker_id, "call": call,
                               "chain": list(cred.chain) if cred else [], "pop": b""}
        if cred and cred.bearer is not None:
            req["bearer"] = cred.bearer
        return self._prove(req, cred)

    def _prove(self, req: dict, cred: Credential | None) -> bytes:
        return enc(req)

    def check(self, data: bytes, now_ms: int) -> Decision:
        start = time.perf_counter_ns()
        try:
            decision = self._decide(data, now_ms)
        except Exception:
            decision = Decision(False, "E_INTERNAL")
        decision.latency_us = (time.perf_counter_ns() - start) / 1000
        return decision

    def _decide(self, data: bytes, now_ms: int) -> Decision:
        req, reason = parse(data)
        if reason is None:
            reason = self._reason(req, now_ms)
        return Decision(reason == "OK", reason, call=req["call"] if req else None)

    def _reason(self, req: dict, now_ms: int) -> str:
        raise NotImplementedError
