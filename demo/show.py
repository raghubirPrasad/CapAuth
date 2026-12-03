"""How the demo scripts report: aligned text in a terminal, or JSON for the web page (demo/app.py) with --json.

A Doc is a title and parts. A part holds blocks in order: facts (label, value), a table, or lines of text.
A row marked bad= is a result the script did not expect: the text adds << EXPECTED, the page marks the row, the exit code is 1.
"""
import json
import sys
import time

START = time.perf_counter()


class Doc:
    def __init__(self, title: str, *lines: str):
        self.doc = {"title": title, "lines": list(lines), "parts": [], "ok": True}

    def part(self, title: str) -> None:
        self.doc["parts"].append({"title": title, "blocks": []})

    def _items(self, kind: str) -> list:
        blocks = self.doc["parts"][-1]["blocks"]
        if not blocks or blocks[-1]["kind"] != kind:
            blocks.append({"kind": kind, "items": []})
        return blocks[-1]["items"]

    def fact(self, label: str, value) -> None:
        self._items("facts").append([label, str(value)])

    def text(self, line: str) -> None:
        self._items("text").append(line)

    def table(self, *columns: str) -> None:
        self.doc["parts"][-1]["blocks"].append({"kind": "table", "columns": list(columns), "items": []})

    def row(self, *cells, bad: str = "") -> None:
        table = self.doc["parts"][-1]["blocks"][-1]
        assert table["kind"] == "table" and len(cells) == len(table["columns"]), "row() needs a table() with as many columns"
        table["items"].append({"cells": [str(c) for c in cells], "bad": bad})
        self.doc["ok"] = self.doc["ok"] and not bad

    def done(self) -> None:
        self.doc["runtime_s"] = round(time.perf_counter() - START, 2)
        print(json.dumps(self.doc) if "--json" in sys.argv[1:] else render(self.doc))
        sys.exit(0 if self.doc["ok"] else 1)


def render(doc: dict) -> str:
    out = [doc["title"], *doc["lines"]]
    for part in doc["parts"]:
        out += ["", part["title"]]
        for i, b in enumerate(part["blocks"]):
            out += [""] if i else []
            if b["kind"] == "facts":
                w = max(len(k) for k, _ in b["items"])
                out += [f"  {k:<{w}}  {v}" for k, v in b["items"]]
            elif b["kind"] == "text":
                out += [f"  {line}" for line in b["items"]]
            else:
                rows = [b["columns"], *(r["cells"] for r in b["items"])]
                widths = [max(len(r[i]) for r in rows) for i in range(len(b["columns"]))]
                for cells, bad in zip(rows, ["", *(r["bad"] for r in b["items"])]):
                    out.append(("  " + "  ".join(c.ljust(w) for c, w in zip(cells, widths))).rstrip() + (f"   << EXPECTED {bad}" if bad else ""))
    out += ["", f"{'All results as expected' if doc['ok'] else 'SOME RESULTS WERE NOT AS EXPECTED'}  [{doc['runtime_s']} s]"]
    return "\n".join(out)
