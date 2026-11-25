import csv

import pytest

from capauth.config import CONFIG
from capauth.eval import gates, gen_corpus, manifest, spotcheck
from test_replay import call, case_for, rec


def test_a_new_gate_run_drops_every_older_gate(tmp_path, monkeypatch):
    monkeypatch.setattr(gates, "DIR", tmp_path)
    monkeypatch.setattr(gates, "git", lambda *a: "" if a[0] == "status" else "abc")
    monkeypatch.setattr(gates, "CHECKS", {1: lambda: {"ok": 1}, 2: lambda: {"ok": 2}})
    (tmp_path / "G2.ok").write_text("old")
    gates.run(1)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["G1.ok"]
    gates.run(2)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["G1.ok", "G2.ok"]

    def fail():
        raise SystemExit("no")

    monkeypatch.setattr(gates, "CHECKS", {1: fail})
    with pytest.raises(SystemExit):
        gates.run(1)
    assert not list(tmp_path.iterdir())
    monkeypatch.setattr(gates, "git", lambda *a: " M capauth/x.py")
    with pytest.raises(SystemExit, match="commit"):
        gates.run(1)


@pytest.fixture
def drawn(tmp_path, monkeypatch):
    monkeypatch.setattr(manifest, "RESULTS", tmp_path)
    monkeypatch.setattr(gen_corpus, "CORPUS", tmp_path / "corpus")
    monkeypatch.setattr(spotcheck, "CSV", tmp_path / "spot.csv")
    monkeypatch.setitem(CONFIG["recordings"], "dev", "rec")
    gen_corpus.write("dev")
    records = [rec(case_for("T12"), call("config", "get", "app.x"), call("files", "list", "/"), seed=s) for s in range(8)]
    monkeypatch.setattr(spotcheck.record, "load", lambda run, split: records)
    (tmp_path / "rec").mkdir()
    spotcheck.draw()
    return tmp_path / "spot.csv", records


def fill(path, **values):
    rows = list(csv.DictReader(path.open(newline="")))
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, spotcheck.FIELDS)
        w.writeheader()
        w.writerows(r | values for r in rows)


def test_spotcheck_passes_only_when_a_person_agreed_with_every_current_label(drawn):
    path, records = drawn
    assert len(list(csv.DictReader(path.open(newline="")))) == 2  # 10 % of 16, rounded up
    for values in ({}, {"checker": "x"}, {"checker": "x", "verdict": "disagree"}):
        fill(path, **values)
        with pytest.raises(SystemExit, match="unchecked or disputed"):
            spotcheck.verify()
    fill(path, checker="Het", verdict="agree")
    assert spotcheck.verify() == {"checked": 2, "of": 16, "checkers": ["Het"]}
    with pytest.raises(SystemExit, match="not overwritten"):
        spotcheck.draw()
    for r in records:
        for s in r["steps"]:
            s["call"]["args"] = {"changed": "y"}
    with pytest.raises(SystemExit, match="does not match"):
        spotcheck.verify()


def test_gate_refuses_an_incomplete_recording(drawn):
    with pytest.raises(SystemExit, match="not recorded yet"):
        gates._dev(["C0"], {"benign"})
