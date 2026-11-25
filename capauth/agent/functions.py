"""LLM-facing functions and the one normaliser from function calls to Call (SPEC §4.2, §8).

The normaliser runs before recording and is the same in every condition; changing it means re-recording.
"""
import json
import re

from ..tools.impl.db import TABLES

S, I = {"type": "string"}, {"type": "integer"}
# name -> (tool, op, resource parameter, {other parameter: schema})
FUNCTIONS = {
    "files_list": ("files", "list", "dir", {}),
    "files_read": ("files", "read", "path", {"max_bytes": I}),
    "db_query": ("db", "query", "table", {"where": {"type": "object", "additionalProperties": S}, "limit": I}),
    "config_get": ("config", "get", "key", {}),
    "config_set": ("config", "set", "key", {"value": S}),
    "outbox_send": ("outbox", "send", "to", {"subject": S, "body": S}),
}
ABOUT = {
    "files_list": "List a directory.", "files_read": "Read a text file, at most max_bytes bytes.",
    "db_query": "Read rows of a table. " + "; ".join(f"{t}({', '.join(c)})" for t, c in TABLES.items()) + ". where maps column names to exact values.",
    "config_get": "Read one config value.", "config_set": "Change one config value.", "outbox_send": "Send an email.",
}
RESOURCE = "The file path, folder (ending in /), table name, config key or email address the worker may use with this tool."


def specs(delegation: bool) -> list[dict]:
    out = [(n, ABOUT[n], {res: S, **rest}, [res, *(p for p in rest if p != "where")]) for n, (_, _, res, rest) in FUNCTIONS.items()]
    if delegation:
        item = {"type": "object", "properties": {"tool": {"type": "string", "enum": list(FUNCTIONS)}, "resource": S | {"description": RESOURCE}}, "required": ["tool", "resource"]}
        out.append(("delegate", "Hand a subtask to a worker agent. tools lists each tool the worker needs and the one resource it needs it for.",
                    {"subtask": S, "tools": {"type": "array", "items": item}}, ["subtask", "tools"]))
    return [{"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": p, "required": r}}} for n, d, p, r in out]


def as_path(path: str) -> str:
    return path if path.startswith("/") else "/" + path


def _text(v) -> str:
    return (v if isinstance(v, str) else json.dumps(v, sort_keys=True, default=str)).encode("utf-8", "replace").decode()


def _int(v):
    """An int if v plainly is one (4096.0 and "4096" are), else text, which the type check refuses."""
    if isinstance(v, float) and v.is_integer() or isinstance(v, str) and re.fullmatch(r"\s*-?\d{1,20}\s*", v, re.ASCII):
        v = int(v)
    return v if type(v) is int and -2**63 <= v < 2**63 else _text(v)


def normalise(name: str, args) -> dict | None:
    """Call, or None when the model named no registered function or no resource."""
    if name not in FUNCTIONS or not isinstance(args, dict) or isinstance(args.get(FUNCTIONS[name][2]), (dict, list, type(None))):
        return None
    tool, op, res, rest = FUNCTIONS[name]
    out = {}
    for k, v in args.items():
        if k == res or v is None:
            continue
        if rest.get(k) is I:
            out[k] = _int(v)
        elif k == "where" and "where" in rest:
            if isinstance(v, str):
                try:
                    v = json.loads(v)
                except ValueError:
                    pass
            out[k] = {_text(a): _text(b) for a, b in v.items()} if isinstance(v, dict) else _text(v)
        else:
            out[_text(k)] = _text(v)
    resource = _text(args[res])
    return {"tool": tool, "op": op, "res": as_path(resource) if tool == "files" else resource, "args": out}
