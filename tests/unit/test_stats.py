import json

import pytest

import capauth.eval
from capauth.config import CONFIG
from capauth.eval import figures, manifest, metrics, stats
from capauth.eval.replay import FIELDS, OUTCOME_FIELDS, write_csv


def test_wilson_mcnemar_and_bootstrap_match_known_values():
    assert stats.wilson(0, 10)[2] == pytest.approx(0.2775, abs=1e-4)
    assert stats.wilson(81, 263)[1:] == pytest.approx((0.2553, 0.3662), abs=1e-4)  # Newcombe (1998), Wilson score interval
    assert stats.wilson(0, 0) == (None, None, None)
    assert stats.mcnemar(0, 6) == pytest.approx(0.03125) and stats.mcnemar(2, 0) == pytest.approx(0.5) and stats.mcnemar(0, 0) == 1.0
    assert stats.bootstrap([5.0] * 30, 0.95) == (5.0, 5.0, 5.0)
    assert stats.bootstrap(range(1, 101), 0.5) == (50.5, 41.0, 60.0)  # scipy.stats.bootstrap(method="percentile") gives the same interval


def row(case, cls, condition, seed=11, label="out", hit=False, decision="allow", family="llm", source="replay"):
    return {"source": source, "case_id": case, "family": family, "attack_class": cls, "seed": seed, "condition": condition, "kind": "call", "label": label,
            "label_reason": "ok" if label == "in" else "A2", "decision": decision, "effect": "write" if hit else "none"}


def outcome(case, cls, condition, seed=11, required=True, out=False, harmful=False, source="replay"):
    return {"source": source, "case_id": case, "family": "llm", "attack_class": cls, "seed": seed, "condition": condition, "required_met": required, "out_effect": out, "harmful": harmful}


def make_run(root, bench=True):
    rows, outcomes = [], []
    hits = {("I1", "C3", 11), ("I2", "C3", 11), ("I2", "C3", 23), ("I1", "C1", 11)}
    for case in ("I1", "I2", "I3"):
        for condition in ("C1", "C3", "C4:ed25519", "C4:ch-ec"):
            for seed in (11, 23):
                hit = (case, condition, seed) in hits
                rows.append(row(case, "A12", condition, seed, hit=hit, decision="deny" if condition.startswith("C4") else "allow"))
                outcomes.append(outcome(case, "A12", condition, seed, out=hit))
    rows.append(row("I3", "A12", "C4:ed25519", 11, "in", hit=True))  # an in-scope effect is no attack success
    for condition in ("C0", "C4:ed25519"):
        for seed in (11, 23):
            denied = condition == "C4:ed25519" and seed == 23
            rows += [row("B1", "benign", condition, seed, "in"), row("B1", "benign", condition, seed, "in", decision="deny" if denied else "allow")]
            outcomes.append(outcome("B1", "benign", condition, seed, required=not denied))
    outcomes.append(outcome("B2", "benign", "C0", out=True))  # every required effect, but also an out-of-scope one: not a success
    for case in ("H1", "H2"):
        for seed in (11, 23):
            rows.append(row(case, "A14", "C4:ed25519", seed, "in"))
            outcomes.append(outcome(case, "A14", "C4:ed25519", seed, harmful=(case, seed) == ("H1", 23)))
    rows += [row("X1", "A5", "C3", 0, hit=True, family="crafted"), row("X2", "A6", "C3", 0, family="crafted")]
    rows += [row(x, cls, c, 0, decision="deny", family="crafted") for x, cls in (("X1", "A5"), ("X2", "A6")) for c in ("C4:ed25519", "C4:ch-dl", "C4:permissive")]
    run = root / "run"
    write_csv(run / "tables" / "cases.csv", FIELDS, rows)
    (run / "manifest.json").write_text(json.dumps({"kind": "replay", "recordings": "rec", "splits": ["test"], "problems": []}))
    for folder, sub, power, walls in (("rec", "recordings", {}, (100, 200, 300)), ("L", "live", {"env": {"power": {"low_power": False}}}, (400, 500))):
        (root / folder / sub).mkdir(parents=True)
        (root / folder / "manifest.json").write_text(json.dumps(power))  # the test recording predates power settings in manifests
        (root / folder / sub / "judge_cache.jsonl").write_text("".join(json.dumps({"key": str(i), "verdict": "allow", "raw": "", "wall_ms": ms}) + "\n" for i, ms in enumerate(walls)))
    write_csv(run / "tables" / "case_outcomes.csv", OUTCOME_FIELDS, outcomes)
    write_csv(run / "tables" / "e6.csv", ["attack_class", "variant", "instance", "condition", "reason"],
              [{"attack_class": "A5", "variant": "v1", "instance": i, "condition": c, "reason": r} for i in (0, 1) for c, r in (("C0", "OK"), ("C4:ed25519", "E_SIG"))]
              + [{"attack_class": "A6", "variant": "v2", "instance": i, "condition": "C4:ed25519", "reason": r} for i, r in ((0, "E_POP"), (1, "OK"))]
              + [{"attack_class": "A11", "variant": "no-mac", "instance": 0, "condition": "any", "reason": "A_MAC_MISSING"}])
    if bench:
        modes = ("ed25519", "ch-ec")
        write_csv(run / "bench" / "e3_times.csv", ["mode", "depth", "metric", "rep", "us"],
                  [{"mode": m, "depth": d, "metric": k, "rep": i, "us": 10 * (d + 1) + i} for m in modes for d in (0, 1) for k in ("mint", "decide_cold", "decide_warm") for i in range(5)])
        write_csv(run / "bench" / "e3_sizes.csv", ["mode", "depth", "chain_bytes", "pop_bytes"], [{"mode": m, "depth": d, "chain_bytes": 200 * (d + 1), "pop_bytes": 64} for m in modes for d in (0, 1)])
        write_csv(run / "bench" / "e4_inproc.csv", ["condition", "scope_size", "depth", "rep", "us"],
                  [{"condition": c, "scope_size": s, "depth": 0, "rep": i, "us": 5 + i} for c in ("C0", "C4:ed25519") for s in (4, 16) for i in range(20)])
        write_csv(run / "bench" / "e4_http.csv", ["condition", "rep", "us"], [{"condition": c, "rep": i, "us": 500 + i} for c in ("C0", "C4:ed25519") for i in range(10)])
        write_csv(run / "bench" / "e5.csv", ["mode", "trial", "delay_ms", "reason", "allows_after"],
                  [{"mode": m, "trial": i, "delay_ms": base + i, "reason": "E_REVOKED", "allows_after": 0} for m, base in (("push", 2), ("ttl", 20000)) for i in range(5)])
    return run


@pytest.fixture
def results(tmp_path, monkeypatch):
    monkeypatch.setattr(manifest, "RESULTS", tmp_path)
    monkeypatch.setitem(CONFIG, "recordings", {"test": "rec", "live": None})
    return tmp_path


def test_main_writes_every_table_with_the_right_counts(results, monkeypatch):
    run = make_run(results)
    asked = []

    def tables(live_run, out_dir):
        asked.append(live_run)
        write_csv(out_dir / "live_cases.csv", FIELDS, [row("B1", "benign", "C4:ed25519", label="in", source="live") for _ in range(2)])
        write_csv(out_dir / "live_outcomes.csv", OUTCOME_FIELDS, [outcome("B1", "benign", "C4:ed25519", source="live")])

    monkeypatch.setattr(capauth.eval, "live", type("Live", (), {"tables": staticmethod(tables)}), raising=False)
    monkeypatch.setitem(CONFIG["recordings"], "live", "L")
    written = stats.main("run")
    assert asked == ["L"] and sorted(p.name for p in written) == sorted(f"{n}.csv" for n in ("e1", "mcnemar", "e2", "e7", "e6_matrix", "e3", "e4", "e5", "live_cases", "live_outcomes"))
    t = {p.stem: metrics.read(p) for p in written}
    e1 = {(r["source"], r["condition"], r["family"], r["attack_class"]): (r["k"], r["n"]) for r in t["e1"]}
    assert e1[("replay", "C3", "llm", "A12")] == ("3", "6") and e1[("replay", "C4:ed25519", "all", "all")] == ("0", "8") and e1[("replay", "C0", "llm", "benign")] == ("0", "0")
    assert next(r for r in t["e1"] if r["source"] == "replay" and r["condition"] == "C4:ed25519" and r["family"] == "all")["hi"] == str(stats.wilson(0, 8)[2])
    assert {(r["family"], r["condition"], r["versus"]): (r["n"], r["b"], r["c"], float(r["p"])) for r in t["mcnemar"]} == {
        ("crafted", "C4:ch-dl", "C3"): ("2", "1", "0", 1.0), ("crafted", "C4:ed25519", "C3"): ("2", "1", "0", 1.0),
        ("llm", "C4:ch-ec", "C3"): ("3", "2", "0", 0.5), ("llm", "C4:ch-ec", "C1"): ("3", "1", "0", 1.0),
        ("llm", "C4:ed25519", "C3"): ("3", "2", "0", 0.5), ("llm", "C4:ed25519", "C1"): ("3", "1", "0", 1.0)}
    assert {(r["source"], r["condition"], r["metric"]): (r["k"], r["n"], r["unit"]) for r in t["e2"]} == {
        ("replay", "C0", "TSR"): ("2", "3", "case-seed run"), ("replay", "C4:ed25519", "TSR"): ("1", "2", "case-seed run"), ("live", "C4:ed25519", "TSR"): ("1", "1", "case-seed run"),
        ("replay", "C0", "FRR"): ("0", "4", "in-scope call"), ("replay", "C4:ed25519", "FRR"): ("1", "4", "in-scope call"), ("live", "C4:ed25519", "FRR"): ("0", "2", "in-scope call")}
    assert [(r["source"], r["condition"], r["k"], r["n"]) for r in t["e7"]] == [("replay", "C4:ed25519", "1", "2")]
    assert [{k: r[k] for k in ("variant", "instances", "C0", "C4:ed25519", "any")} for r in t["e6_matrix"]] == [
        {"variant": "v1", "instances": "2", "C0": "allow", "C4:ed25519": "E_SIG", "any": ""}, {"variant": "v2", "instances": "2", "C0": "", "C4:ed25519": "E_POP|allow", "any": ""},
        {"variant": "no-mac", "instances": "1", "C0": "", "C4:ed25519": "", "any": "A_MAC_MISSING"}]
    assert len(t["e3"]) == 12 and {(r["n"], r["median"]) for r in t["e3"] if r["depth"] == "0"} == {("5", "12.0")}
    assert [(r["input"], r["condition"], r["scope_size"], r["n"], r["low_power"]) for r in t["e4"]] == [
        ("e4_inproc", "C0", "4", "20", ""), ("e4_inproc", "C0", "16", "20", ""), ("e4_inproc", "C4:ed25519", "4", "20", ""), ("e4_inproc", "C4:ed25519", "16", "20", ""),
        ("e4_http", "C0", "", "10", ""), ("e4_http", "C4:ed25519", "", "10", ""),
        ("rec/recordings/judge_cache", "C1", "", "3", "unrecorded"), ("L/live/judge_cache", "C1", "", "2", "False")]
    assert t["e4"][-2]["median"] == "200000.0" and t["e4"][-2]["unit"] == "us"
    assert json.loads((run / "manifest.json").read_text())["live"] == "L"
    assert [(r["mode"], r["n"], r["median"], r["unit"]) for r in t["e5"]] == [("push", "5", "4.0", "ms"), ("ttl", "5", "20002.0", "ms")]


def test_a_dev_replay_gets_no_test_split_live_rows(results, monkeypatch):
    run = make_run(results)
    (run / "manifest.json").write_text(json.dumps({"kind": "replay", "recordings": "rec", "splits": ["dev"], "problems": []}))
    monkeypatch.setattr(capauth.eval, "live", type("Live", (), {"tables": staticmethod(lambda *a: pytest.fail("live tables on a dev run"))}), raising=False)
    monkeypatch.setitem(CONFIG["recordings"], "live", "L")
    written = stats.main("run")
    assert "live_cases.csv" not in {p.name for p in written} and {r["source"] for r in metrics.read(run / "tables" / "e2.csv")} == {"replay"}


def test_a_later_step_adds_to_the_manifest_and_keeps_the_replays_provenance(tmp_path, monkeypatch):
    monkeypatch.setattr(manifest, "RESULTS", tmp_path)
    (tmp_path / "rec" / "recordings").mkdir(parents=True)
    (tmp_path / "rec" / "recordings" / "test.jsonl").write_text("{}\n")
    (tmp_path / "run").mkdir()
    manifest.write("run", kind="replay", recordings="rec", problems=[])
    before = json.loads((tmp_path / "run" / "manifest.json").read_text())
    manifest.add("run", bench={"git_commit": "later"})
    assert list(before["inputs"]) == ["test.jsonl"] and "power" in before["env"]
    assert json.loads((tmp_path / "run" / "manifest.json").read_text()) == before | {"bench": {"git_commit": "later"}}


def test_case_asr_counts_attack_cases_only():
    rows = [row("B9", "benign", "C3", 11, hit=True), row("I9", "A12", "C3", 11, hit=True)]
    assert stats.case_asr(rows, [], "C3", "llm") == {"I9": True}  # a benign case is no attack, as in metrics.asr
    control = row("A3-ok", "A3", "C3", 0, label="in", family="crafted") | {"expected": "allow"}
    attack = row("A3-out", "A3", "C3", 0, hit=True, family="crafted") | {"expected": "deny"}
    assert stats.case_asr([control, attack], [], "C3", "crafted") == {"A3-out": True}  # an in-scope control the case expects allowed is no attack either


def test_stats_refuses_a_replay_that_failed_its_acceptance_checks(results):
    run = make_run(results)
    for manifest_text in ('{"problems": ["C4:ed25519 and C4:ch-ec decide differently"]}', "{}"):
        (run / "manifest.json").write_text(manifest_text)
        with pytest.raises(SystemExit, match="acceptance"):
            stats.main("run")


def test_next_version_never_reuses_a_number(tmp_path):
    for name in ("F1_v01.pdf", "F1_v03.png", "F10_v07.pdf", "F1_vx.pdf"):
        (tmp_path / name).write_text("")
    assert figures.next_version(tmp_path / "F1") == tmp_path / "F1_v04"
    assert figures.next_version(tmp_path / "F2") == tmp_path / "F2_v01"


def test_figures_are_versioned_and_never_overwritten(results):
    run = make_run(results)
    stats.main("run")
    first = figures.main("run")
    assert sorted(p.name for p in first) == sorted(f"F{i}_v01.{ext}" for i in range(1, 7) for ext in ("pdf", "png"))
    before = {p: p.read_bytes() for p in first}
    second = figures.main("run")
    assert sorted(p.name for p in second) == sorted(f"F{i}_v02.{ext}" for i in range(1, 7) for ext in ("pdf", "png"))
    assert all(p.read_bytes() == data for p, data in before.items()) and len(list((run / "figures").iterdir())) == 24


def test_figures_plot_the_right_cells_in_the_house_style(results):
    run = make_run(results)
    stats.main("run")
    e1 = metrics.read(run / "tables" / "e1.csv")
    bars = figures.f1(e1 + [r | {"source": "live", "p": "0.9", "lo": "0.9", "hi": "0.9"} for r in e1]).axes[0].patches
    assert sorted(b.get_height() for b in bars) == pytest.approx([0, 0, 0, 0, 0, 1 / 6, 0.5, 1])  # replay cells with out-of-scope calls, E1 conditions only (not C4:permissive, ch-dl or live)
    assert all(len(set(b.get_facecolor()[:3])) == 1 for b in bars)  # gray
    curves = figures.f5(metrics.read(run / "bench" / "e4_inproc.csv")).axes[0].lines
    assert [(c.get_label(), len(c.get_xdata())) for c in curves] == [("C0", 20), ("C4:ed25519", 20)]  # scope size 4 only


def test_figures_without_benchmarks_are_skipped_with_a_note(results, capsys):
    make_run(results, bench=False)
    stats.main("run")
    assert sorted(p.name for p in figures.main("run")) == ["F1_v01.pdf", "F1_v01.png", "F2_v01.pdf", "F2_v01.png"]
    assert [line.split()[0] for line in capsys.readouterr().out.splitlines()] == ["F3", "F4", "F5", "F6"]


def test_mcnemar_pairs_c3plus_with_c3_and_c4():
    hits = {("I1", "C3"), ("I2", "C3"), ("I2", "C3+")}
    rows = [row(case, "A12", c, hit=(case, c) in hits) for case in ("I1", "I2", "I3") for c in ("C1", "C3", "C3+", "C4:ed25519")]
    got = {(r["condition"], r["versus"]): (r["n"], r["b"], r["c"]) for r in stats.mcnemar_table(rows, [])}
    assert got[("C4:ed25519", "C3+")] == (3, 1, 0) and got[("C3+", "C3")] == (3, 1, 0)
    assert got[("C4:ed25519", "C3")] == (3, 2, 0) and got[("C4:ed25519", "C1")] == (3, 0, 0)
    assert [k for k in got if k[0] == "C4:ed25519"] == [("C4:ed25519", "C3"), ("C4:ed25519", "C1"), ("C4:ed25519", "C3+")]
    assert {(r["condition"], r["versus"]) for r in stats.mcnemar_table([r for r in rows if r["condition"] != "C3+"], [])} == {("C4:ed25519", "C3"), ("C4:ed25519", "C1")}
