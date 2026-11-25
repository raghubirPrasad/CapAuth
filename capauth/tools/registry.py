"""Tool registry: the argument schema of every tool operation (SPEC §8). The resource is call["res"], not an arg."""


def _int(v):
    return type(v) is int  # exact type, so a bool is never an int


def _str(v):
    return type(v) is str


def _str256(v):
    return type(v) is str and len(v) <= 256


def _where(v):
    return type(v) is dict and all(type(x) is str for x in v.values())


# (tool, op) -> {arg: (type check, required)}
OPS = {
    ("files", "list"): {},
    ("files", "read"): {"max_bytes": (_int, True)},
    ("db", "query"): {"where": (_where, False), "limit": (_int, True)},
    ("config", "get"): {},
    ("config", "set"): {"value": (_str256, True)},
    ("outbox", "send"): {"subject": (_str, True), "body": (_str, True)},
}
TOOLS = {tool for tool, _ in OPS}


def schema_error(call: dict) -> str | None:
    """Reason code for a call the registry does not admit, or None."""
    schema = OPS.get((call["tool"], call["op"]))
    if schema is None:
        return "E_OP" if call["tool"] in TOOLS else "E_TOOL"
    args = call["args"]
    if not args.keys() <= schema.keys():
        return "E_ARG_UNKNOWN"
    ok = all(check(args[name]) if name in args else not required for name, (check, required) in schema.items())
    return None if ok else "E_ARG_TYPE"
