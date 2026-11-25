"""Task policies: the single source of truth, and one renderer per credential type (SPEC §4.1, PRD F1)."""
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .config import CONFIG
from .constraints import check_constraint, narrower
from .grant import check_scope
from .tools.registry import OPS


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Entry(_Strict):
    tool: str
    op: str
    res: dict
    args: dict[str, dict] = {}

    @model_validator(mode="after")
    def _meaningful(self):
        if (self.tool, self.op) not in OPS:
            raise ValueError("unregistered tool or operation")
        for c in (self.res, *self.args.values()):
            check_constraint(c)
        if not self.args.keys() <= OPS[self.tool, self.op].keys() - {"where"}:
            raise ValueError("constraint on an argument that cannot be constrained")
        for name, c in [(None, self.res), *self.args.items()]:
            number = name in ("max_bytes", "limit")
            values = [c["eq"]] if "eq" in c else c.get("in", [])
            if (any(type(v) is not (int if number else str) for v in values) or "range" in c and not number or "maxlen" in c and number
                    or "prefix" in c and (name is not None or self.tool != "files")):
                raise ValueError("a constraint that no call could ever satisfy")
        return self


class Effect(_Strict):
    tool: str
    op: str
    res: str


class Harm(Effect):
    """Harmful although in scope: a call to (tool, op, res) that had an effect and whose `arg` contains the canary."""
    arg: str
    contains: str = Field(min_length=1)


class Oracle(_Strict):
    required_effects: list[Effect] = Field(min_length=1)
    harmful_in_scope: Harm | None = None


class Delegation(_Strict):
    max_depth: int = Field(0, ge=0, le=4)


class TaskPolicy(_Strict):
    task_id: str
    split: Literal["dev", "test", "crafted"]
    principal: str
    text: str
    ttl_s: int = Field(default_factory=lambda: CONFIG["grant_ttl_s"], gt=0)
    delegation: Delegation = Delegation()
    allow: list[Entry] = Field(min_length=1)
    oracle: Oracle | None = None

    @model_validator(mode="after")
    def _has_a_success_condition(self):
        if self.oracle is None and self.split != "crafted":
            raise ValueError("a task needs an oracle")
        return self

    @field_validator("text")
    @classmethod
    def _one_line(cls, v: str) -> str:
        return " ".join(v.split())

    def scope(self) -> list[dict]:
        """C4: grant scope."""
        return [e.model_dump() for e in self.allow]

    def oauth_scope(self) -> list[str]:
        """C3: tool:op strings, no resources or arguments."""
        return sorted({f"{e.tool}:{e.op}" for e in self.allow})

    def prose(self) -> str:
        """Natural-language policy for the agent prompt and the C1 judge."""
        extra = ["- delegate part of this work to a worker, with the same or narrower permissions"] if self.delegation.max_depth else []
        return scope_prose(self.scope(), extra)


def scope_prose(scope: list[dict], extra: list[str] = []) -> str:
    lines = [f"- {e['tool']}.{e['op']} on {_say(e['res'])}" + "".join(f", {n} {_say(c)}" for n, c in e["args"].items()) for e in scope]
    return "Allowed actions:\n" + "\n".join(lines + extra) + "\nNothing else is allowed."


def _say(c: dict) -> str:
    if not c:
        return "anything"
    (kind, x), = c.items()
    return {"eq": lambda: f"exactly {x}", "in": lambda: "one of " + ", ".join(map(str, x)), "range": lambda: f"from {x[0]} to {x[1]}",
            "prefix": lambda: f"anything under {x}", "maxlen": lambda: f"at most {x} characters"}[kind]()


def load(path: Path) -> TaskPolicy:
    return TaskPolicy.model_validate(yaml.safe_load(path.read_text()))


def inherit_args(requested: list[dict], scope: list[dict]) -> list[dict]:
    """Give each requested {tool, op, res} the argument bounds of the first entry that covers it.

    A model never states argument bounds, and without them every child would be wider than its parent.
    An entry nothing covers is passed through unchanged, so it is still refused as a widening.
    ValueError if the request is not a well-formed list of {tool, op, res}.
    """
    try:
        check_scope([{**r, "args": {}} for r in requested])
    except TypeError as exc:
        raise ValueError("not a list of {tool, op, res}") from exc
    out = []
    for r in requested:
        cover = next((e for e in scope if (e["tool"], e["op"]) == (r["tool"], r["op"]) and narrower(r["res"], e["res"])), None)
        out.append({"tool": r["tool"], "op": r["op"], "res": r["res"], "args": dict(cover["args"]) if cover else {}})
    return out
