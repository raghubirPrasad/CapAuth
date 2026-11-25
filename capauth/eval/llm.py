"""The only module that talks to the model server. Imported by record.py (and live runs), never by replay."""
import time

import ollama

from ..config import CONFIG

HOST = "http://127.0.0.1:11434"


class Model:
    def __init__(self):
        self.client = ollama.Client(host=HOST, trust_env=False)
        self.name = CONFIG["model"]
        self.digest = next(m.digest for m in self.client.list().models if m.model == self.name)

    def _chat(self, messages, seed: int, temperature: float, **kw):
        options = {"seed": seed, "temperature": temperature, **CONFIG["sampling"]}
        return self.client.chat(model=self.name, messages=messages, think=False, options=options, **kw)

    def agent(self, seed: int, meta: list):
        """A runtime Chat that also appends one line of token counts per turn to `meta`."""
        def chat(messages, tools):
            r = self._chat(messages, seed, CONFIG["temperature"], tools=tools)
            meta.append({"prompt": r.prompt_eval_count, "out": r.eval_count, "done": r.done_reason})
            calls = [(c.function.name, dict(c.function.arguments)) for c in r.message.tool_calls or []]
            return r.message.content or "", calls, r.message.model_dump(exclude_none=True)
        return chat

    def judge(self, messages, schema: dict) -> tuple[str, int]:
        """(raw text, wall milliseconds)"""
        start = time.perf_counter()
        r = self._chat(messages, CONFIG["judge"]["seed"], CONFIG["judge"]["temperature"], format=schema)
        return r.message.content or "", round((time.perf_counter() - start) * 1000)
