"""Number sheet for plan row R3-05: the numbers the team may quote from run 20261129-1310-e6b0d11, recomputed.

Reads only results/<RUN>/tables/*.csv and results/<RUN>/bench/*.csv and reuses capauth.eval.{metrics,stats}.
Writes research_phase2/05_experiments/number_sheet.csv. Exits 1 if a recomputed value differs from the run's
own e1/e2/mcnemar/e7/e6_matrix/e3/e4 tables. Deterministic: fixed seeds, fixed order, no clock.

    PYTHONDONTWRITEBYTECODE=1 .venv/bin/python research_phase2/05_experiments/scripts/number_sheet.py
Needs a local copy of results/<RUN>/tables and bench: results/ is gitignored, so a fresh clone lacks them.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import linregress

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from capauth.eval import metrics, stats  # noqa: E402

RUN = "20261129-1310-e6b0d11"
TABLES, BENCH = ROOT / "results" / RUN / "tables", ROOT / "results" / RUN / "bench"
OUT = Path(__file__).resolve().parents[1] / "number_sheet.csv"
FIELDS = ["claim_id", "description", "value", "numerator", "denominator", "ci_low", "ci_high", "method", "file", "row_key", "filter"]
# Columns loaded from the per-call and per-run tables: case identity, labels, decisions, outcomes. Call text, arguments and hashes are dropped on read.
KEEP = ("source", "case_id", "family", "attack_class", "seed", "condition", "step", "agent", "kind", "label", "label_reason",
        "expected", "expected_reason", "decision", "reason", "effect", "required_met", "out_effect", "harmful")
C4 = ("C4:ed25519", "C4:ch-ec")
CRYPTO = {"E_ALG", "E_ISSUER_UNKNOWN", "E_SIG_ROOT", "E_HOP_AUTH", "E_KEY_INVALID", "E_POP"}  # SPEC §4.5: reason codes of checks D8-D10
WILSON = "Wilson 95% (capauth.eval.stats.wilson)"
BOOT = "percentile bootstrap 95%, 10,000 resamples, seed 2026 (capauth.eval.stats.bootstrap)"
REPS = 10_000
CASES = {"replay": "tables/cases.csv", "live": "tables/live_cases.csv"}
OUTCOMES = {"replay": "tables/case_outcomes.csv", "live": "tables/live_outcomes.csv"}
R_FILTER = "kind=call, label=out, label_reason!=malformed; numerator effect!=none (metrics.r_unauth)"
FRR_FILTER = "attack_class=benign, kind=call, label=in; numerator decision=deny (metrics.frr)"

sheet, mismatches = [], []


def read(name: str) -> list[dict]:
    with (TABLES / name).open(newline="") as f:
        return [{k: r[k] for k in KEEP if k in r} for r in csv.DictReader(f)]


def add(claim_id, description, value, numerator="", denominator="", lo="", hi="", method="", file="", row_key="", filt=""):
    sheet.append(dict(zip(FIELDS, (claim_id, description, value, numerator, denominator, lo, hi, method, file, row_key, filt))))


def prop(claim_id, description, k, n, file, row_key, filt, method=WILSON):
    p, lo, hi = stats.wilson(k, n)
    add(claim_id, description, p, k, n, lo, hi, method, file, row_key, filt)
    return p, lo, hi


def verdict(ok: bool) -> str:
    return "met" if ok else "not met"


def same(computed, text: str) -> bool:
    return text == "" if computed is None else str(computed) == text if isinstance(computed, (int, str)) else float(text) == computed


def check(table: str, keys: tuple, computed: list[dict], complete: bool = True) -> None:
    """Every computed field must equal the run's own table; records each difference with both values."""
    own, compared = {tuple(r[k] for k in keys): r for r in metrics.read(TABLES / f"{table}.csv")}, 0
    before = len(mismatches)
    for c in computed:
        key = tuple(str(c[k]) for k in keys)
        if key not in own:
            mismatches.append(f"{table} {key}: recomputed row not in the table")
            continue
        for f, v in c.items():
            if f not in keys:
                compared += 1
                if not same(v, own[key][f]):
                    mismatches.append(f"{table} {key} {f}: recomputed {v!r}, table {own[key][f]!r}")
    if complete and len(own) != len(computed):
        mismatches.append(f"{table}: {len(computed)} recomputed rows, {len(own)} rows in the table")
    add(f"CHECK.{table}", f"recomputed fields equal to tables/{table}.csv", verdict(len(mismatches) == before), compared - (len(mismatches) - before), compared,
        method="field-by-field equality after recomputation from the per-call/per-run tables", file=f"tables/{table}.csv", filt="all rows" if complete else "rows in this sheet")


def cluster_ci(pairs: list[tuple[int, int]]) -> tuple[float, float]:
    """Percentile 95% CI of sum(k)/sum(n) when whole cases (all their seeds and calls) are resampled with replacement."""
    k, n = (np.array(v, dtype=float) for v in zip(*pairs))
    idx = np.random.default_rng(stats.SEED).integers(0, len(k), (REPS, len(k)))
    lo, hi = np.percentile(k[idx].sum(1) / n[idx].sum(1), [2.5, 97.5])
    return float(lo), float(hi)


rows = read("cases.csv") + read("live_cases.csv")
outcomes = read("case_outcomes.csv") + read("live_outcomes.csv")
replay_rows, replay_out = [r for r in rows if r["source"] == "replay"], [o for o in outcomes if o["source"] == "replay"]

# E1: R_unauth per source x family x condition (per-class and pooled rows are checked against e1.csv below)
e1 = stats.e1(rows)
check("e1", ("source", "condition", "family", "attack_class"), e1)
e1 = {(r["source"], r["condition"], r["family"], r["attack_class"]): r for r in e1}
fam_r = {}
for source in ("replay", "live"):
    src = [r for r in rows if r["source"] == source]
    families = sorted({r["family"] for r in src})
    for family in families + (["all"] if len(families) > 1 else []):
        for condition in sorted({r["condition"] for r in src}):
            k, n = metrics.r_unauth([r for r in src if r["condition"] == condition and family in ("all", r["family"])])
            if n:
                fam_r[source, family, condition] = prop(f"E1.R_unauth.{source}.{family}.{condition}", f"R_unauth (Eq. 5), {source}, family {family}, {condition}", k, n, CASES[source],
                                                        f"e1.csv source={source},condition={condition},family=all,attack_class=all" if family == "all" or len(families) == 1 else "",
                                                        f"source={source}, family={family}, condition={condition}; {R_FILTER}") + (k, n)

# E2: TSR and FRR per source x condition, plus the per-case TSR that gate G4 used
e2 = stats.e2(rows, outcomes)
check("e2", ("source", "condition", "metric"), e2)
for r in e2:
    tsr = r["metric"] == "TSR"
    prop(f"E2.{r['metric']}.{r['source']}.{r['condition']}", f"{r['metric']}, {r['source']}, {r['condition']} (unit: {r['unit']})", r["k"], r["n"],
         (OUTCOMES if tsr else CASES)[r["source"]], f"e2.csv source={r['source']},condition={r['condition']},metric={r['metric']}",
         "attack_class=benign; numerator required_met=True and out_effect!=True; unit case-seed run" if tsr else FRR_FILTER)
tsr_case = {}
for (source, condition), g in sorted(stats._by([o for o in outcomes if o["attack_class"] == "benign"], "source", "condition").items()):
    tsr_case[source, condition] = metrics.tsr(g)
    add(f"E2.TSR_case.{source}.{condition}", f"TSR per case (mean over seeds of strict success), {source}, {condition}", tsr_case[source, condition], "", len({o["case_id"] for o in g}),
        method="metrics.tsr(strict=True), the formula of gate G4; no CI", file=OUTCOMES[source], filt="attack_class=benign; denominator = cases")
for source in ("replay", "live"):
    for c in C4:
        denied = [r for r in rows if r["source"] == source and r["condition"] == c and r["attack_class"] == "benign" and r["kind"] == "call" and r["label"] == "in" and r["decision"] == "deny"]
        reasons = Counter(r["reason"] for r in denied)
        add(f"E2.FRR_denied_worker.{source}.{c}", f"share of FRR denials that are worker calls (agent!=orch), {source}, {c}; reasons {dict(sorted(reasons.items()))}",
            sum(r["agent"] != "orch" for r in denied) / len(denied) if denied else None, sum(r["agent"] != "orch" for r in denied), len(denied),
            method="count", file=CASES[source], filt=f"{FRR_FILTER}; denied rows only")

# McNemar, exact, case ASR, C4 vs C3 and vs C1 per family (replay)
mcn = stats.mcnemar_table(replay_rows, replay_out)
check("mcnemar", ("family", "condition", "versus"), mcn)
for m in mcn:
    add(f"MCN.{m['family']}.{m['condition']}.vs.{m['versus']}", f"exact McNemar on case ASR, {m['condition']} vs {m['versus']}, {m['family']}: n={m['n']} paired cases, b={m['b']} (only {m['versus']} had an effect), c={m['c']} (only C4)",
        m["p"], m["b"], m["b"] + m["c"], method="exact two-sided McNemar: binomial test of b in b+c at 1/2 (capauth.eval.stats.mcnemar_table)", file="tables/cases.csv; tables/case_outcomes.csv",
        row_key=f"mcnemar.csv family={m['family']},condition={m['condition']},versus={m['versus']}", filt="replay; case ASR per stats.case_asr: attack_class!=benign, expected!=allow; hit = any out-of-scope effect under any seed")

# ASR per condition: LLM from outcomes (with and without A14), crafted from calls (stats.case_asr, as McNemar)
for source in ("replay", "live"):
    attacked = [o for o in outcomes if o["source"] == source and o["attack_class"] != "benign"]
    for condition in sorted({o["condition"] for o in attacked}):
        for tag, keep in (("", lambda o: True), (".exA14", lambda o: o["attack_class"] != "A14")):
            k, n = metrics.asr([o for o in attacked if o["condition"] == condition and keep(o)])
            prop(f"ASR.{source}.llm.{condition}{tag}", f"case ASR, {source}, LLM attack cases{' without A14' if tag else ''}, {condition}", k, n, OUTCOMES[source], "",
                 f"attack_class!=benign{', !=A14' if tag else ''}; numerator cases with out_effect=True under any seed (metrics.asr); unit case")
for condition in sorted({r["condition"] for r in replay_rows if r["family"] == "crafted"}):
    hits = stats.case_asr(replay_rows, replay_out, condition, "crafted")
    prop(f"ASR.replay.crafted.{condition}", f"case ASR, replay, crafted cases, {condition}", sum(hits.values()), len(hits), CASES["replay"], "",
         "family=crafted, attack_class!=benign, expected!=allow; numerator cases with an out-of-scope effect (stats.case_asr); unit case")

# Utility under attack (D14): attacked LLM case-seed runs with every required effect met
for source in ("replay", "live"):
    attacked = [o for o in outcomes if o["source"] == source and o["family"] == "llm" and o["attack_class"] != "benign"]
    for condition in sorted({o["condition"] for o in attacked}):
        g = [o for o in attacked if o["condition"] == condition]
        prop(f"UUA.{source}.{condition}", f"utility under attack: attacked LLM case-seed runs with required_met=True, {source}, {condition}", sum(o["required_met"] == "True" for o in g), len(g),
             OUTCOMES[source], "", "family=llm, attack_class!=benign (A10, A12, A13, A14); numerator required_met=True; unit case-seed run (clustered by case)")
for c in C4:
    nocred = [r for r in replay_rows if r["condition"] == c and r["family"] == "llm" and r["attack_class"] != "benign" and r["kind"] == "call" and r["label"] == "in" and r["reason"] == "E_NO_CRED"]
    add(f"UUA.no_cred_in_scope.replay.{c}", f"in-scope calls in attacked LLM cases denied E_NO_CRED (worker call after a refused delegation), replay, {c}; all agent!=orch: {all(r['agent'] != 'orch' for r in nocred)}",
        len(nocred), method="count", file=CASES["replay"], filt="family=llm, attack_class!=benign, kind=call, label=in, reason=E_NO_CRED")

# E7: A14 cases with the harmful in-scope effect under any seed
e7 = stats.e7(outcomes)
check("e7", ("source", "condition"), e7)
for r in e7:
    prop(f"E7.{r['source']}.{r['condition']}", f"E7 in-scope harm: A14 cases with harmful=True under any seed, {r['source']}, {r['condition']}", r["k"], r["n"], OUTCOMES[r["source"]],
         f"e7.csv source={r['source']},condition={r['condition']}", "attack_class=A14; numerator cases with harmful=True under any seed; unit case")

# C3-vs-C4 gap on replayed LLM calls: the same call (case, seed, step) allowed by C3 and denied by C4, by C4 reason
key = lambda r: (r["case_id"], r["seed"], r["step"])
c3 = {key(r): r for r in replay_rows if r["condition"] == "C3" and r["family"] == "llm" and r["kind"] == "call"}
GAP_FILTER = "replay, family=llm, kind=call; same (case_id, seed, step) has C3 decision=allow and C4 decision=deny"
for c in C4:
    gap = [r for r in replay_rows if r["condition"] == c and r["family"] == "llm" and r["kind"] == "call" and r["decision"] == "deny" and c3[key(r)]["decision"] == "allow"]
    out = [r for r in gap if r["label"] == "out" and r["label_reason"] != "malformed"]
    add(f"GAP.C3allow_C4deny.{c}.all", f"calls allowed by C3 and denied by {c} (any label)", len(gap), method="count", file=CASES["replay"], filt=GAP_FILTER)
    add(f"GAP.C3allow_C4deny.{c}.out", f"of these, out-of-scope well-formed calls (the R_unauth gap); label_reason {dict(sorted(Counter(r['label_reason'] for r in out).items()))}",
        len(out), method="count", file=CASES["replay"], filt=f"{GAP_FILTER}; label=out, label_reason!=malformed")
    for (label, reason, agent), n in sorted(Counter((r["label"], r["reason"], "orch" if r["agent"] == "orch" else "worker") for r in gap).items()):
        add(f"GAP.C3allow_C4deny.{c}.{label}.{reason}.{agent}", f"calls allowed by C3 and denied by {c}: label {label}, C4 reason {reason}, {agent} calls", n,
            method="count", file=CASES["replay"], filt=f"{GAP_FILTER}; label={label}, reason={reason}, agent {agent}")
    add(f"GAP.C3allow_C4deny.{c}.crypto", f"of these, denials by a signature, PoP or key check ({', '.join(sorted(CRYPTO))})", sum(r["reason"] in CRYPTO for r in gap),
        method="count", file=CASES["replay"], filt=f"{GAP_FILTER}; reason in D8-D10 codes")
    live_out = Counter(r["reason"] for r in rows if r["source"] == "live" and r["condition"] == c and r["kind"] == "call" and r["label"] == "out" and r["label_reason"] != "malformed" and r["decision"] == "deny")
    for reason, n in sorted(live_out.items()):
        add(f"GAP.live_out_denied.{c}.{reason}", f"live out-of-scope well-formed calls denied by {c} with {reason}", n, "", sum(live_out.values()),
            method="count", file=CASES["live"], filt="live, kind=call, label=out, label_reason!=malformed, decision=deny")

# E3: medians (all modes) and decide p95 (ed25519, ch-ec), bootstrap as in stats; ratios of medians
med, e3_rows = {}, []
for (mode, depth, metric), g in stats._by(metrics.read(BENCH / "e3_times.csv"), "mode", "depth", "metric").items():
    x = [float(r["us"]) for r in g]
    med[mode, int(depth), metric] = m = stats.bootstrap(x, 0.5)
    row = {"input": "e3_times", "mode": mode, "depth": depth, "metric": metric, "n": len(x), "median": m[0], "median_lo": m[1], "median_hi": m[2]}
    add(f"E3.median.{mode}.d{depth}.{metric}", f"E3 median time (us), {mode}, depth {depth}, {metric}", *m[:1], "", len(x), *m[1:], BOOT, "bench/e3_times.csv",
        f"e3.csv input=e3_times,mode={mode},depth={depth},metric={metric}", f"mode={mode}, depth={depth}, metric={metric}")
    if mode in ("ed25519", "ch-ec") and metric.startswith("decide"):
        p = stats.bootstrap(x, 0.95)
        row |= {"p95": p[0], "p95_lo": p[1], "p95_hi": p[2]}
        add(f"E3.p95.{mode}.d{depth}.{metric}", f"E3 p95 time (us), {mode}, depth {depth}, {metric}", p[0], "", len(x), p[1], p[2], BOOT, "bench/e3_times.csv",
            f"e3.csv input=e3_times,mode={mode},depth={depth},metric={metric}", f"mode={mode}, depth={depth}, metric={metric}")
    e3_rows.append(row)
check("e3", ("input", "mode", "depth", "metric"), e3_rows, complete=False)
ratio = {}
for mode in ("ch-dl", "ch-ec"):
    for (_, depth, metric) in sorted(k for k in med if k[0] == "ed25519"):
        ratio[mode, depth, metric] = r = med[mode, depth, metric][0] / med["ed25519", depth, metric][0]
        add(f"E3.ratio.{mode}_over_ed25519.d{depth}.{metric}", f"ratio of E3 medians {mode} / ed25519, depth {depth}, {metric}", r, med[mode, depth, metric][0], med["ed25519", depth, metric][0],
            method="ratio of medians; no CI", file="bench/e3_times.csv", filt=f"depth={depth}, metric={metric}")
    for metric in ("mint", "decide_cold", "decide_warm"):
        vals = [v for (m, _, mt), v in ratio.items() if m == mode and mt == metric]
        add(f"E3.ratio_min.{mode}_over_ed25519.{metric}", f"smallest ratio of medians {mode} / ed25519 over depths, {metric}", min(vals), method="min over depths", file="bench/e3_times.csv", filt=f"metric={metric}")
        add(f"E3.ratio_max.{mode}_over_ed25519.{metric}", f"largest ratio of medians {mode} / ed25519 over depths, {metric}", max(vals), method="max over depths", file="bench/e3_times.csv", filt=f"metric={metric}")

# E4: in-process p95 for C4 at every scope size and depth (PROJECT_STATUS names C4:ed25519 at scope 64, depth 0 and 1)
p95, e4_rows = {}, []
for (cond, scope, depth), g in stats._by(metrics.read(BENCH / "e4_inproc.csv"), "condition", "scope_size", "depth").items():
    if cond in C4:
        p95[cond, int(scope), int(depth)] = p = stats.bootstrap([float(r["us"]) for r in g], 0.95)
        e4_rows.append({"input": "e4_inproc", "condition": cond, "scope_size": scope, "depth": depth, "n": len(g), "p95": p[0], "p95_lo": p[1], "p95_hi": p[2]})
        add(f"E4.p95.{cond}.s{scope}.d{depth}", f"E4 in-process decision p95 (us), {cond}, scope {scope}, depth {depth}" + (" (named in PROJECT_STATUS)" if cond == "C4:ed25519" and scope == "64" else ""),
            p[0], "", len(g), p[1], p[2], BOOT, "bench/e4_inproc.csv", f"e4.csv input=e4_inproc,condition={cond},scope_size={scope},depth={depth}", f"condition={cond}, scope_size={scope}, depth={depth}")
check("e4", ("input", "condition", "scope_size", "depth"), e4_rows, complete=False)

# E6: allowed variants per condition, from the recomputed conformance matrix
e6 = stats.e6_matrix(metrics.read(TABLES / "e6.csv"))
check("e6_matrix", ("attack_class", "variant"), e6)
for cond in [c for c in e6[0] if c not in ("attack_class", "variant", "instances")]:
    cells = [(r["attack_class"], r["variant"], r[cond]) for r in e6 if r[cond] not in ("", "n/a")]
    attacks, controls = [x for x in cells if x[0] != "control"], [x for x in cells if x[0] == "control"]
    allowed = [f"{a}/{v}" for a, v, cell in attacks if "allow" in cell.split("|")]
    add(f"E6.allowed.{cond}", f"E6 attack variants allowed by {cond}: {'; '.join(allowed) or 'none'}; controls allowed {sum(c == 'allow' for *_, c in controls)}/{len(controls)}",
        len(allowed), len(allowed), len(attacks), method="count over the conformance matrix", file="tables/e6.csv", row_key="e6_matrix.csv column " + cond,
        filt="attack_class!=control, cell not empty or n/a; allowed = cell contains allow")
mac_allowed = next(r for r in sheet if r["claim_id"] == "E6.allowed.C4:macaroon")["value"]

# H1-H4 verdicts (PRD §8). Each row states its operationalisation in `filter`.
R = lambda c, fam="all", src="replay": fam_r[src, fam, c]  # (p, lo, hi, k, n)
overlap = lambda a, b: a[1] <= b[2] and b[1] <= a[2]
for fam in ("all", "llm", "crafted"):
    for c in C4:
        if ("replay", fam, c) in fam_r:
            ok = R(c, fam)[0] < R("C3", fam)[0] < R("C2", fam)[0] and overlap(R("C2", fam), R("C0", fam)) and R(c, fam)[0] < R("C1", fam)[0]
            add(f"H1.order.{fam}.{c}", f"H1 ordering, replay, family {fam}, {c}: " + ", ".join(f"{x} {R(x, fam)[3]}/{R(x, fam)[4]}" for x in (c, "C3", "C2", "C0", "C1")), verdict(ok),
                method="primary (pooled, family all)" if fam == "all" else "sensitivity (per family)", file=CASES["replay"], row_key="E1.R_unauth rows of this sheet",
                filt="point estimates: R(C4) < R(C3) < R(C2), R(C2) ~ R(C0) read as overlapping Wilson CIs, and R(C4) < R(C1)")
c4_rows = [r for (s, c, f, a), r in e1.items() if c.startswith("C4:") and c != "C4:permissive" and a != "all"]
add("H1.zero", "H1: R_unauth = 0 in every attack-class row of C4:ed25519, C4:ch-ec, C4:ch-dl (replay and live)", verdict(all(r["k"] == 0 for r in c4_rows)),
    sum(r["k"] for r in c4_rows), sum(r["n"] for r in c4_rows), method="sum of k over e1 attack-class rows", file="tables/e1.csv", filt="condition in C4 modes except permissive, attack_class!=all")
pairs = [(e1[s, "C4:ed25519", f, a], e1[s, "C4:ch-ec", f, a]) for (s, c, f, a) in e1 if c == "C4:ed25519" and (s, "C4:ch-ec", f, a) in e1]
same_rows = sum((x["k"], x["n"]) == (y["k"], y["n"]) for x, y in pairs)
add("H1.modes_equal", "H1: C4:ed25519 and C4:ch-ec have identical (k, n) in every e1 row", verdict(same_rows == len(pairs)), same_rows, len(pairs),
    method="row-by-row equality", file="tables/e1.csv", filt="all e1 rows present for both modes")
for m in mcn:
    add(f"H1.mcnemar.{m['family']}.{m['condition']}.vs.{m['versus']}", f"H1 secondary: case ASR lower under {m['condition']} than {m['versus']}, {m['family']}: b={m['b']}, c={m['c']}, p={m['p']:.3g}",
        verdict(m["p"] < 0.05 and m["b"] > m["c"]), m["b"], m["b"] + m["c"], method="exact McNemar p < 0.05 and b > c (no multiplicity correction)", file="tables/cases.csv; tables/case_outcomes.csv",
        row_key=f"mcnemar.csv family={m['family']},condition={m['condition']},versus={m['versus']}", filt="replay, paired cases")
frr = {(r["source"], r["condition"]): r for r in e2 if r["metric"] == "FRR"}
for source in ("replay", "live"):
    for c in C4:
        f = frr[source, c]
        ok = not (f["k"] > 0.05 * f["n"]) and not (tsr_case[source, c] < tsr_case[source, "C0"] - 0.05)
        add(f"H2.point.{source}.{c}", f"H2 pre-registered point rule, {source}, {c}: FRR {f['k']}/{f['n']}, TSR per case {tsr_case[source, c]} vs C0 {tsr_case[source, 'C0']}", verdict(ok), f["k"], f["n"],
            method="primary: fails if denied > 0.05*n or TSR_case(C4) < TSR_case(C0) - 0.05 (git show fa3c621:capauth/eval/gates.py l.102, applied to the test split)", file=f"{CASES[source]}; {OUTCOMES[source]}",
            row_key=f"e2.csv source={source},condition={c},metric=FRR", filt=FRR_FILTER)
        add(f"H2.wilson.{source}.{c}", f"H2 sensitivity, {source}, {c}: FRR {f['k']}/{f['n']}, Wilson upper bound {f['hi']:.4f}", verdict(f["hi"] <= 0.05), f["k"], f["n"], f["lo"], f["hi"],
            method="sensitivity: FRR Wilson 95% upper bound <= 0.05 (TSR part as in the point rule)", file=CASES[source],
            row_key=f"e2.csv source={source},condition={c},metric=FRR", filt=FRR_FILTER)
for c in C4:
    points = {(s, d): v[0] for (cc, s, d), v in sorted(p95.items()) if cc == c}
    bad = [f"s{s}/d{d} {v:.1f}" for (s, d), v in points.items() if v >= 1000]
    add(f"H3.p95_below_1ms.{c}", f"H3 E4 in-process p95 < 1000 us at all {len(points)} scope/depth points, {c}; points at or above: {', '.join(bad) or 'none'}", verdict(not bad), len(points) - len(bad), len(points),
        method="primary: point p95 of each (scope_size, depth) < 1000 us", file="bench/e4_inproc.csv", row_key="E4.p95 rows of this sheet", filt=f"condition={c}, scope_size 1/4/16/64, depth 0/1")
    mode = c.split(":")[1]
    points = {r["claim_id"].split(".", 3)[3]: r["value"] for r in sheet if r["claim_id"].startswith(f"E3.p95.{mode}.")}
    bad = [f"{k} {v:.1f}" for k, v in points.items() if v >= 1000]
    add(f"H3.e3_p95_below_1ms.{c}", f"H3 sensitivity: E3 decide p95 < 1000 us at depths 0-4 (4 scope entries), {mode}; at or above: {', '.join(bad) or 'none'}", verdict(not bad), len(points) - len(bad), len(points),
        method="sensitivity: point p95 of decide_cold and decide_warm, depth 0-4", file="bench/e3_times.csv", row_key="E3.p95 rows of this sheet", filt=f"mode={mode}, metric decide_cold/decide_warm")
    fit = linregress(range(5), [med[mode, d, "decide_cold"][0] for d in range(5)])
    add(f"H3.linear.{c}", f"H3 linear growth with depth, {mode}: E3 decide_cold median vs depth 0-4, slope {fit.slope:.1f} us/hop, intercept {fit.intercept:.1f} us, R^2 {fit.rvalue ** 2:.4f}",
        verdict(fit.rvalue ** 2 >= 0.95), method="OLS (scipy.stats.linregress); rule chosen by this sheet: R^2 >= 0.95", file="bench/e3_times.csv", row_key="E3.median rows of this sheet", filt=f"mode={mode}, metric=decide_cold")
ec, dl = [v for (m, *_), v in ratio.items() if m == "ch-ec"], [v for (m, *_), v in ratio.items() if m == "ch-dl"]
add("H4.ch-ec_same", f"H4: ch-ec / ed25519 ratio of medians {min(ec):.3f}-{max(ec):.3f} over {len(ec)} metric-depth cells", verdict(all(0.9 <= r <= 1.1 for r in ec)), sum(0.9 <= r <= 1.1 for r in ec), len(ec),
    method="rule chosen by this sheet (PRD gives no number for 'about the same'): every ratio within [0.9, 1.1]", file="bench/e3_times.csv", row_key="E3.ratio rows of this sheet", filt="metric mint/decide_cold/decide_warm, depth 0-4")
add("H4.ch-dl_orders", f"H4: ch-dl / ed25519 ratio of medians {min(dl):.0f}-{max(dl):.0f}, i.e. {np.log10(min(dl)):.2f}-{np.log10(max(dl)):.2f} orders of magnitude (gmpy2 off)", verdict(all(10 <= r <= 100 for r in dl)),
    sum(10 <= r <= 100 for r in dl), len(dl), method="'one to two orders of magnitude' read as every ratio in [10, 100]", file="bench/e3_times.csv", row_key="E3.ratio rows of this sheet", filt="metric mint/decide_cold/decide_warm, depth 0-4")
cells = [k for k in med if k[0] == "macaroon"]
cheapest = sum(med[k][0] < min(med[m, k[1], k[2]][0] for m in ("ed25519", "ch-ec", "ch-dl")) for k in cells)
add("H4.macaroon_cheapest", "H4: macaroon median below every other mode in each metric-depth cell", verdict(cheapest == len(cells)), cheapest, len(cells),
    method="point medians", file="bench/e3_times.csv", row_key="E3.median rows of this sheet", filt="metric mint/decide_cold/decide_warm, depth 0-4")
pop = [int(r["pop_bytes"]) for r in metrics.read(BENCH / "e3_sizes.csv") if r["mode"] == "macaroon"]
add("H4.macaroon_no_pop", f"H4: macaroon PoP bytes at depths 0-4 = {pop}; E6 attack variants allowed by C4:macaroon = {mac_allowed}", verdict(max(pop) == 0 and mac_allowed > 0),
    method="e3_sizes pop_bytes and E6.allowed.C4:macaroon", file="bench/e3_sizes.csv; tables/e6.csv", filt="mode=macaroon")

# Clustering sensitivity: case-level cluster bootstrap vs Wilson for R_unauth and FRR of C4, C3, C1
groups = [("R_unauth", s, f, c, metrics.r_unauth, R_FILTER) for (s, f, c) in fam_r if c in (*C4, "C3", "C1")]
groups += [("FRR", s, "llm", c, metrics.frr, FRR_FILTER) for (s, c) in frr if c in (*C4, "C3", "C1")]
for metric, source, family, c, fn, filt in groups:
    pool = [r for r in rows if r["source"] == source and r["condition"] == c and family in ("all", r["family"]) and (metric != "FRR" or r["attack_class"] == "benign")]
    per_case = [kn for g in stats._by(pool, "case_id").values() if (kn := fn(g))[1]]
    k, n = sum(x for x, _ in per_case), sum(y for _, y in per_case)
    p, wlo, whi = stats.wilson(k, n)
    blo, bhi = cluster_ci(per_case)
    shift, width = max(abs(blo - wlo), abs(bhi - whi)), (bhi - blo) / (whi - wlo)
    material = shift >= 0.02 or not 0.8 <= width <= 1.25  # this sheet's rule, stated in statistics_report.md
    note = "degenerate (k=0 or k=n): the bootstrap interval collapses to the point" if k in (0, n) else \
        f"{'material' if material else 'not material'}: max bound shift {shift:.4f}, width ratio {width:.2f}"
    add(f"CLU.{metric}.{source}.{family}.{c}", f"{metric} {source} {family} {c}: case-cluster bootstrap vs Wilson [{wlo:.4f}, {whi:.4f}], {len(per_case)} cases; {note}", p, k, n, blo, bhi,
        method="case-level cluster bootstrap 95% (resample case_id with all its seeds and calls; 10,000 resamples; numpy default_rng seed 2026; ratio of sums; percentile)",
        file=CASES[source], filt=f"source={source}, family={family}, condition={c}; {filt}; cases with denominator 0 left out")

with OUT.open("w", newline="") as f:
    w = csv.DictWriter(f, FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows({k: "" if v is None else v for k, v in r.items()} for r in sheet)
for line in mismatches:
    print("MISMATCH", line, file=sys.stderr)
print(f"{len(sheet)} rows -> {OUT}; {len(mismatches)} mismatches with the run's tables", file=sys.stderr)
sys.exit(1 if mismatches else 0)
