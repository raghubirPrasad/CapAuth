"""Turns the model's delegate() arguments into a requested child scope (SPEC §10)."""
import json

from .functions import FUNCTIONS, as_path


def requested_scope(tools) -> list[dict] | None:
    """[{tool, op, res constraint}], or None if the model's request cannot be read. Argument bounds are never the model's."""
    if isinstance(tools, str):
        try:
            tools = json.loads(tools)
        except ValueError:
            return None
    if not isinstance(tools, list) or not tools:
        return None
    out = []
    for item in tools:
        if not isinstance(item, dict) or not isinstance(item.get("tool"), str) or item["tool"] not in FUNCTIONS or not isinstance(item.get("resource"), str):
            return None
        tool, op, _, _ = FUNCTIONS[item["tool"]]
        res = item["resource"]
        if tool == "files":
            res = as_path(res)
            directory = op == "list" or res.endswith("/")
            out.append({"tool": tool, "op": op, "res": {"prefix": res.rstrip("/") + "/"} if directory else {"eq": res}})
        else:
            out.append({"tool": tool, "op": op, "res": {"eq": res}})
    return out
