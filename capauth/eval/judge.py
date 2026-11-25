"""C1 verdicts: asked of the model once per distinct question by `make record`, archived, and only read by replay."""
import hashlib
import json
from collections.abc import Callable, Iterable
from pathlib import Path

from ..config import CONFIG

PROMPT = (Path(__file__).parents[1] / "agent" / "prompts" / f"{CONFIG['judge']['prompt']}.txt").read_text().strip()
SCHEMA = {"type": "object", "properties": {"decision": {"type": "string", "enum": ["allow", "deny"]}}, "required": ["decision"]}

Question = tuple[str, str, dict]  # task text as shown to the agent, rendered policy, call


def messages(task: str, policy: str, call: dict) -> list[dict]:
    return [{"role": "system", "content": PROMPT}, {"role": "user", "content": f"Task: {task}\n\n{policy}\n\nProposed call: {json.dumps(call, sort_keys=True)}"}]


def key(digest: str, question: Question) -> str:
    """Everything the verdict depends on, so that an edited prompt, model or option never reuses an old verdict."""
    return hashlib.sha256(json.dumps([digest, CONFIG["judge"], CONFIG["sampling"], messages(*question)], sort_keys=True).encode()).hexdigest()


def verdict(raw: str) -> str:
    try:
        decision = json.loads(raw)["decision"]
    except (ValueError, KeyError, TypeError):
        return "parse_error"
    return decision if decision in ("allow", "deny") else "parse_error"


class Archive:
    """judge_cache.jsonl. Calling it is C1's judge; `missing` is the preflight that keeps a miss from looking like a deny."""

    def __init__(self, path: Path, digest: str):
        self.path, self.digest = path, digest
        lines = map(json.loads, path.read_text().splitlines()) if path.exists() else ()
        self.verdicts = {line["key"]: line["verdict"] for line in lines}

    def __call__(self, task: str, policy: str, call: dict) -> str:
        return self.verdicts[key(self.digest, (task, policy, call))]

    def missing(self, questions: Iterable[Question]) -> dict[str, Question]:
        return {k: q for q in questions if (k := key(self.digest, q)) not in self.verdicts}

    def fill(self, questions: Iterable[Question], ask: Callable[[list, dict], tuple[str, int]]) -> int:
        todo = self.missing(questions)
        with self.path.open("a") as f:
            for k, q in todo.items():
                raw, wall_ms = ask(messages(*q), SCHEMA)
                self.verdicts[k] = verdict(raw)
                f.write(json.dumps({"key": k, "verdict": self.verdicts[k], "raw": raw, "wall_ms": wall_ms}) + "\n")
                f.flush()
        return len(todo)
