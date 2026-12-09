import json

import ollama
import pytest

from capauth.config import CONFIG
from capauth.eval import gates, gen_corpus, jsonl, llm, manifest, record
from capauth.keys import init_secrets


class FakeModel:
    """Answers every turn with the same tool call, then stops; keeps what it was asked."""
    name, digest = "fake", "digest"

    def __init__(self, done="stop", prompt=100, fail_on=()):
        self.done, self.prompt, self.fail_on, self.seeds, self.judged = done, prompt, set(fail_on), [], 0

    def server_version(self):
        return "0.0"

    def agent(self, seed, meta):
        self.seeds.append(seed)
        if len(self.seeds) in self.fail_on:
            raise ollama.ResponseError("server went away")
        turns = iter([[("config_get", {"key": "app.theme"})], []])

        def chat(messages, tools):
            meta.append({"prompt": self.prompt, "out": 1, "done": self.done})
            return "final", next(turns), {"role": "assistant", "content": ""}
        return chat

    def judge(self, messages, schema):
        self.judged += 1
        return '{"decision": "deny"}', 1


@pytest.fixture
def setup(tmp_path, monkeypatch):
    init_secrets(tmp_path / "secrets")
    monkeypatch.setattr(manifest, "RESULTS", tmp_path / "results")
    monkeypatch.setattr(gen_corpus, "CORPUS", tmp_path / "corpus")
    gen_corpus.write("dev")

    def go(model, run=None, only="benign"):
        monkeypatch.setattr(record, "Model", lambda: model)
        return record.main("dev", run, tmp_path / "secrets", only)
    return go


def test_recording_is_complete_resumable_and_described(setup):
    model = FakeModel()
    run = setup(model)
    runs = record.load(run, "dev")
    assert len(runs) == 72 and [r["seed"] for r in runs] == [s for s in CONFIG["seeds"] for _ in range(24)] == model.seeds
    assert runs[0]["steps"] == [{"i": 0, "agent": "orch", "kind": "call", "call": {"tool": "config", "op": "get", "res": "app.theme", "args": {}}}]
    assert not any(r["truncated"] for r in runs) and model.judged > 100
    data = json.loads((manifest.RESULTS / run / "manifest.json").read_text())
    assert (data["think"], data["ollama_server"], data["model_digest"]) == (False, "0.0", "digest") and set(data["inputs"]) == {"dev.jsonl", "judge_cache.jsonl"}
    again = FakeModel()
    assert setup(again, run) == run and again.seeds == [] and again.judged == 0


def test_truncated_and_looping_generations_are_marked(setup):
    for model in (FakeModel(done="length"), FakeModel(done="repeat"), FakeModel(prompt=record.CTX_LIMIT)):
        assert all(r["truncated"] for r in record.load(setup(model), "dev"))


def test_server_failure_skips_the_case_and_a_resume_records_it(setup, capsys):
    run = setup(FakeModel(fail_on=(3, 5)))
    out = capsys.readouterr().out
    assert "FAILED ResponseError" in out and "server went away" not in out  # an error's text may quote the call
    assert len(record.load(run, "dev")) == 70
    setup(FakeModel(), run)
    assert len(record.load(run, "dev")) == 72


def test_a_run_made_with_other_agent_code_no_longer_counts(setup, monkeypatch):
    run = setup(FakeModel())
    monkeypatch.setattr(record, "CODE_SHA", "changed")
    assert record.load(run, "dev") == []


def test_partial_lines_and_duplicates(setup, tmp_path):
    run = setup(FakeModel())
    path = manifest.RESULTS / run / "recordings" / "dev.jsonl"
    first = path.read_text().splitlines()[0]
    with path.open("a") as f:
        f.write(first[:40])  # killed in the middle of a write
    assert len(record.load(run, "dev")) == 72
    with jsonl.append_to(path) as f:
        f.write(first + "\n")
    with pytest.raises(SystemExit, match="twice"):
        record.load(run, "dev")
    assert jsonl.read(tmp_path / "missing.jsonl") == []


def test_a_resume_names_a_recording_of_the_split_and_model(setup):
    with pytest.raises(SystemExit, match="no manifest"):
        setup(FakeModel(), "typo")
    for about, why in (({"kind": "live", "split": "dev"}, "kind"), ({"kind": "record", "split": "test"}, "split"), ({"kind": "record", "split": "dev", "model_digest": "other"}, "model_digest"),
                       ({"kind": "record", "split": "dev", "ollama_server": "9.9"}, "ollama_server")):
        manifest.write(other := manifest.new_run(), **{"model_digest": "digest", "ollama_server": "0.0"} | about)
        with pytest.raises(SystemExit, match=why):
            setup(FakeModel(), other)


def test_test_split_needs_g5(setup, monkeypatch, tmp_path):
    monkeypatch.setattr(gates, "DIR", tmp_path / "gates")
    with pytest.raises(SystemExit, match="after gate G5"):
        record.main("test", None, tmp_path / "secrets")


class FakeClient:
    def __init__(self, error=None):
        self.error, self.calls = error, []

    def chat(self, **kw):
        self.calls.append(kw)
        if self.error:
            raise ollama.ResponseError(self.error)
        return ollama.ChatResponse(message=ollama.Message(role="assistant", content="hi", tool_calls=[{"function": {"name": "config_get", "arguments": {"key": "k"}}}]),
                                   prompt_eval_count=5, eval_count=2, done_reason="stop")


def model_with(client):
    m = llm.Model.__new__(llm.Model)
    m.client, m.name, m.digest = client, "qwen3:8b", "d"
    return m


def test_model_options_are_all_stated():
    client, meta = FakeClient(), []
    text, calls, message = model_with(client).agent(23, meta)([{"role": "user", "content": "x"}], ["tool"])
    assert (text, calls, meta) == ("hi", [("config_get", {"key": "k"})], [{"prompt": 5, "out": 2, "done": "stop"}])
    assert message["tool_calls"][0]["function"]["name"] == "config_get" and "thinking" not in message
    sent = client.calls[0]
    assert sent["think"] is False and sent["tools"] == ["tool"] and sent["options"] == {"seed": 23, "temperature": CONFIG["temperature"], **CONFIG["sampling"]}
    model_with(client).judge([], {"type": "object"})
    sent = client.calls[1]
    assert sent["format"] == {"type": "object"} and sent["options"]["seed"] == 7 and sent["options"]["temperature"] == 0


def test_only_the_repeat_abort_is_survived():
    looping = model_with(FakeClient("prediction aborted, token repeat limit reached"))
    meta = []
    assert looping.agent(1, meta)([], []) == ("", [], {"role": "assistant", "content": ""}) and meta[0]["done"] == "repeat"
    assert looping.judge([], {})[0] == ""
    for ask in (lambda m: m.agent(1, [])([], []), lambda m: m.judge([], {})):
        with pytest.raises(ollama.ResponseError):
            ask(model_with(FakeClient("out of memory")))


@pytest.mark.parametrize("split", ["dev", "test"])
def test_recording_code_hash_matches_the_pinned_recordings(split):
    """An edit under the hashed paths voids every pinned recording; catch it here, not at replay time."""
    path = manifest.RESULTS / CONFIG["recordings"][split] / "manifest.json"
    if not path.exists():
        pytest.skip("results archive is not present")
    assert record.CODE_SHA == json.loads(path.read_text())["recording_code_sha256"]
