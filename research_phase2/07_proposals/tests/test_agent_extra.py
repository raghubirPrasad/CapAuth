# Target: tests/unit/test_agent_extra.py (new file; DECISIONS D05). Reuses the fixture and scripted-chat helpers of test_agent.py.
from test_agent import READ, harness, run, scripted  # noqa: F401  (harness is a pytest fixture)


def test_a_worker_that_sends_delegate_anyway_gets_no_credential(harness, tmp_path):
    ask = ("delegate", {"subtask": "read it", "tools": [{"tool": "files_read", "resource": READ[1]["path"]}]})
    chat = scripted([ask], [ask], "w1 done", "done")
    r, _ = run(harness, tmp_path, "C4:ed25519", chat, depth=2)  # the root grant would admit a second hop; the runtime offers none
    assert [(s["kind"], s["agent"]) for s in r.steps] == [("delegate", "orch"), ("malformed", "w1")]
    assert [m["content"] for m in chat.shown[2][0] if m["role"] == "tool"] == ["ERROR (unknown tool)"]
