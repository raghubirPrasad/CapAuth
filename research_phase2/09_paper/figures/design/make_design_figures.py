"""Design figures for the Phase II report (architecture, two sequence diagrams, key management, decide() flow).

Internal research artefact prepared with AI assistance for the CapAuth team; figures only, no report text.

    PYTHONDONTWRITEBYTECODE=1 .venv/bin/python research_phase2/09_paper/figures/design/make_design_figures.py [out_dir]

Default out_dir is this folder. Writes <name>_vNN.{pdf,svg,png} through capauth.eval.figures.next_version, opened
with "x" so nothing is overwritten. With the default out_dir it also copies the newest run-1310 figures into
../results/ (never overwriting) and rewrites ../provenance.json. Reads code and SPEC only; never calls the model.
The default out_dir needs results/20261129-1310-e6b0d11/ locally (results/ is gitignored); on a clone, pass an out_dir.
"""
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]  # research_phase2/09_paper/figures/design -> repo root
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

from capauth.config import CONFIG  # noqa: E402
from capauth.eval.figures import STYLE, next_version  # noqa: E402
from capauth.grant import MAX_CHAIN, MAX_REQUEST  # noqa: E402
from capauth.tools.adapter_app import MAX_AGE_MS  # noqa: E402

RUN = "20261129-1310-e6b0d11"
RC = STYLE | {"font.size": 7, "svg.hashsalt": "capauth-design", "hatch.color": "0.6"}
META = {"pdf": {"CreationDate": None}, "svg": {"Date": None}, "png": {}}
WHITE = {"fc": "white", "ec": "none", "pad": 0.8}
PORT = CONFIG["ports"]
OLLAMA = re.search(r'HOST = "http://127\.0\.0\.1:(\d+)"', (ROOT / "capauth/eval/llm.py").read_text())[1]
STALE = CONFIG["revocation"]["max_staleness_ms"]  # push mode, the configured mode (harness.trust_config)
SKEW_S, TTL_S = CONFIG["clock_skew_ms"] // 1000, CONFIG["grant_ttl_s"]
assert CONFIG["revocation"]["mode"] == "push", "the D4 label assumes push mode"
LS_ATTACK, LS_UNTRUSTED = (0, (4, 2)), (0, (1, 1.5))


# ---------------------------------------------------------------- drawing helpers (units are inches)

def canvas(w, h):
    fig = Figure(figsize=(w, h))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, w), ylim=(0, h))
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text="", fc="white", ls="-", lw=0.6, weight="normal", va="center", z=2, fs=None, square=False):
    style = "square,pad=0" if square else "round,pad=0,rounding_size=0.035"
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=style, fc=fc, ec="black", ls=ls, lw=lw, zorder=z))
    if text:
        ax.text(x + w / 2, y + h / 2 if va == "center" else y + h - 0.04, text, ha="center", va=va, fontweight=weight,
                fontsize=fs, zorder=z + 1, linespacing=1.2)


def arrow(ax, pts, label=None, ls="-", at=0.5, dx=0.0, dy=0.075, ha="center", both=False, fs=None, seg=-1):
    """Polyline through pts with a solid head on the last point; label near point `at` of segment `seg`."""
    pts = [tuple(p) for p in pts]
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    if ls == "-" and len(pts) == 2:
        ax.add_patch(FancyArrowPatch(pts[0], pts[1], arrowstyle="<|-|>" if both else "-|>", mutation_scale=7, lw=0.6,
                                     color="black", shrinkA=0, shrinkB=0, zorder=4))
    else:  # draw the line with its dash pattern and keep the head solid
        ax.plot(*zip(*pts), color="black", lw=0.6, ls=ls, zorder=4)
        n = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        tail = (x1 - (x1 - x0) * 0.06 / n, y1 - (y1 - y0) * 0.06 / n)
        ax.add_patch(FancyArrowPatch(tail, (x1, y1), arrowstyle="-|>", mutation_scale=7, lw=0.6, color="black",
                                     shrinkA=0, shrinkB=0, zorder=4))
    if label:
        (a, b), (c, d) = pts[seg - 1], pts[seg]
        ax.text(a + (c - a) * at + dx, b + (d - b) * at + dy, label, ha=ha, va="center", fontsize=fs, zorder=5, bbox=WHITE,
                linespacing=1.15)


def lifelines(ax, xs, top, bottom, w=0.98, h=0.36):
    for name, x in xs.items():
        box(ax, x - w / 2, top, w, h, name, fc="0.88", square=True)
        ax.plot([x, x], [top, bottom], color="0.35", lw=0.5, ls=(0, (3, 2)), zorder=1)


def msg(ax, xs, y, a, b, label, ls="-", dy=0.07, at=0.5):
    arrow(ax, [(xs[a], y), (xs[b], y)], label, ls=ls, dy=dy, at=at)


def note(ax, xs, y, a, text, side="right", fs=None):
    x = xs[a] + (0.06 if side == "right" else -0.06)
    ax.text(x, y, text, ha="left" if side == "right" else "right", va="center", fontsize=fs, zorder=6, linespacing=1.2,
            bbox={"boxstyle": "square,pad=0.25", "fc": "white", "ec": "black", "lw": 0.5})


def titled(ax, x, y, w, h, title, body, fs=6.5, fc="white"):
    """Box with a bold title line at the top and a smaller centred body."""
    box(ax, x, y, w, h, "", fc=fc)
    ax.text(x + w / 2, y + h - 0.12, title, ha="center", va="center", fontweight="bold", zorder=3)
    ax.text(x + w / 2, y + (h - 0.2) / 2, body, ha="center", va="center", fontsize=fs, zorder=3, linespacing=1.2)


def frame(ax, x0, x1, top, bottom, tag, guards):
    """UML combined fragment: tag box, guards [(y, text)], dashed separator above every guard but the first."""
    ax.add_patch(Rectangle((x0, bottom), x1 - x0, top - bottom, fill=False, lw=0.6, zorder=3))
    ax.text(x0 + 0.04, top - 0.04, tag, ha="left", va="top", fontweight="bold", zorder=6,
            bbox={"boxstyle": "square,pad=0.2", "fc": "0.88", "ec": "black", "lw": 0.5})
    for i, (y, text) in enumerate(guards):
        if i:
            ax.plot([x0, x1], [y, y], color="black", lw=0.6, ls=(0, (4, 2)), zorder=3)
        ax.text(x0 + (0.36 if i == 0 else 0.04), y - 0.04 if i else top - 0.04, f"[{text}]", ha="left", va="top",
                style="italic", zorder=6, bbox=WHITE)


# ---------------------------------------------------------------- 1. system architecture

def system_architecture():
    fig, ax = canvas(7.16, 4.3)
    # zones (SPEC §2)
    ax.add_patch(Rectangle((0.05, 3.58), 7.06, 0.68, fc="0.93", ec="none", hatch="////", zorder=0))
    ax.add_patch(Rectangle((0.05, 0.1), 7.06, 3.4, fill=False, ls=(0, (6, 3)), lw=0.8, zorder=0))
    ax.text(0.16, 3.92, "untrusted", rotation=90, ha="center", va="center", style="italic", fontweight="bold", bbox=WHITE)
    ax.text(0.16, 1.8, "trusted (SPEC §2)", rotation=90, ha="center", va="center", style="italic", fontweight="bold")
    # untrusted band
    box(ax, 0.35, 3.68, 1.1, 0.44, "task-text suffix\n(A13)")
    box(ax, 2.05, 3.68, 1.3, 0.44, f"LLM (Ollama\n127.0.0.1:{OLLAMA})")
    box(ax, 4.3, 3.68, 1.2, 0.44, "attacker", weight="bold")
    box(ax, 6.0, 3.68, 1.05, 0.44, "sandbox data\n(A12 carriers)")
    # trusted: left column
    box(ax, 0.35, 2.92, 1.1, 0.38, "principal")
    titled(ax, 0.35, 1.75, 1.1, 0.95, "issuer", f":{PORT['issuer']} (E5 only)\n$sk_\\mathrm{{iss}}$\nrevoked set", fs=7)
    box(ax, 0.35, 0.95, 1.1, 0.55, "task policy\n(YAML, §4.1)")
    # agent runtime
    box(ax, 1.85, 0.95, 1.75, 2.4, "", fc="0.97")
    ax.text(2.725, 1.08, "agent runtime (Python)", ha="center", va="center", style="italic")
    box(ax, 2.0, 2.4, 1.45, 0.8, "orchestrator\n$sk_0$ | $x_0$", weight="bold")
    box(ax, 2.0, 1.3, 1.45, 0.55, "worker w1\n$sk_1$ | $x_1$", weight="bold")
    # broker
    box(ax, 4.3, 0.95, 1.2, 2.4, "", fc="0.97")
    ax.text(4.9, 3.22, f"broker :{PORT['broker']}", ha="center", va="center", fontweight="bold")
    box(ax, 4.4, 2.4, 1.0, 0.62, "decide()\nD1–D11\n(Eq. 3′)", fc="0.85")
    for i, t in enumerate(["revocation view", "nonce cache", "root cache", "kid → $pk_\\mathrm{iss}$"]):
        box(ax, 4.4, 1.98 - i * 0.3, 1.0, 0.24, t, square=True)
    # adapter and tools
    titled(ax, 6.05, 2.2, 1.0, 1.15, f"adapter :{PORT['adapter']}",
           f"MAC ($k_\\mathrm{{ba}}$), ≤ {MAX_AGE_MS // 1000} s\nrid cache\n403:\nA_MAC_MISSING\nA_MAC_BAD\nA_STALE, A_REPLAY")
    titled(ax, 6.05, 0.95, 1.0, 0.9, "tools / sandbox", "files · db\nconfig · outbox", fs=7)
    # messages
    arrow(ax, [(1.45, 3.11), (2.0, 3.11)], "task\ntext", dy=0.16)
    arrow(ax, [(0.9, 1.5), (0.9, 1.75)], "scope, ttl, dmax", ha="left", dx=0.06, dy=0.0)
    arrow(ax, [(1.45, 2.55), (2.0, 2.55)], "$g_0$ +\n$\\sigma_\\mathrm{iss}$", dy=0.17)
    arrow(ax, [(2.725, 2.4), (2.725, 1.85)], "$g_1$ + auth$_1$\n(Eq. 4′)", ha="left", dx=0.07, dy=0.0)
    arrow(ax, [(3.6, 2.86), (4.4, 2.86)], "Req: call,\nchain, PoP", dy=0.17, dx=-0.05)
    arrow(ax, [(4.4, 2.5), (3.6, 2.5)], "OK | DENIED\n(E_…)", dy=-0.19, dx=-0.03)
    arrow(ax, [(5.4, 2.86), (6.05, 2.86)], "call +\nHMAC", dy=0.17)
    arrow(ax, [(6.05, 2.5), (5.4, 2.5)], "output,\neffect", dy=-0.19)
    arrow(ax, [(6.55, 2.2), (6.55, 1.85)], "exec", ha="left", dx=0.05, dy=0.0, both=True)
    arrow(ax, [(1.45, 1.95), (1.65, 1.95), (1.65, 0.55), (4.9, 0.55), (4.9, 0.95)],
          "revocation snapshot + $\\sigma_\\mathrm{iss}$ (rev/v1)", seg=3, at=0.5, dy=0.0)
    arrow(ax, [(2.45, 3.68), (2.45, 3.35)], "prompt,\ntool text", ha="right", dx=-0.06, dy=0.0, ls=LS_UNTRUSTED)
    arrow(ax, [(2.95, 3.35), (2.95, 3.68)], "proposed\ncalls", ha="left", dx=0.06, dy=0.0, ls=LS_UNTRUSTED)
    arrow(ax, [(0.9, 3.68), (0.9, 3.3)], ls=LS_UNTRUSTED)
    arrow(ax, [(5.5, 3.9), (6.0, 3.9)], "inject", ls=LS_ATTACK, dy=0.1)
    arrow(ax, [(4.6, 3.68), (4.6, 3.35)], "A7, A8", ha="right", dx=-0.05, dy=0.0, ls=LS_ATTACK)
    arrow(ax, [(5.3, 3.68), (6.15, 3.35)], "A11", ls=LS_ATTACK, at=0.45, dy=0.0)
    # legend
    ly = 0.83
    for i, (ls, text) in enumerate([("-", "trusted message"), (LS_ATTACK, "attack path"), (LS_UNTRUSTED, "untrusted text")]):
        ax.plot([5.62, 5.92], [ly - i * 0.15] * 2, color="black", lw=0.6, ls=ls)
        ax.text(5.98, ly - i * 0.15, text, va="center")
    ax.text(5.62, 0.27, "HTTP ports: E4, E5, G3,\ndemo bypass; in-process in\nrecord, replay, live", va="center", style="italic",
            fontsize=6.5, linespacing=1.15)
    return fig


# ---------------------------------------------------------------- 2. sequence: one tool call

def seq_call():
    fig, ax = canvas(7.16, 6.25)
    xs = {"LLM\n(untrusted)": 0.55, "runtime\n(orchestrator)": 1.75, "issuer": 2.95, f"broker :{PORT['broker']}": 4.2,
          f"adapter :{PORT['adapter']}": 5.5, "tools /\nsandbox": 6.6}
    L, R, I, B, A, T = xs
    lifelines(ax, xs, 5.82, 0.08, w=0.92)
    msg(ax, xs, 5.55, R, I, "provision(policy, $pk_0$)")
    msg(ax, xs, 5.25, I, R, "[$g_0$, $\\sigma_\\mathrm{iss}$]  (root/v1)")
    msg(ax, xs, 4.95, R, L, "prompt: task, policy prose")
    msg(ax, xs, 4.65, L, R, "tool call (name, args)", ls=LS_UNTRUSTED)
    note(ax, xs, 4.38, R, "normalise → Call {tool, op, res, args}")
    note(ax, xs, 4.1, R, "wrap: rid, ts, aud, chain;  PoP = Sign$_{sk_0}$(req/v1 $\\Vert$ enc(Req $\\setminus$ pop))")
    msg(ax, xs, 3.8, R, B, "Req (deterministic CBOR, §4.4)")
    steps = ["D1  size, CBOR, schema", "D2–D4  aud, time, revocation", "D5–D6  Eq. 4′, ScopeMatch", "D7  rid seen?",
             "D8–D10  root sig, hops, PoP", "D11  rid insert → OK"]
    box(ax, 4.25, 2.42, 1.27, 1.3, "", fc="0.92", square=True)
    ax.text(4.885, 3.62, "decide() (Eq. 3′)", ha="center", va="center", fontweight="bold")
    for i, s in enumerate(steps):
        ax.text(4.3, 3.42 - i * 0.18, s, ha="left", va="center", fontsize=6.5)
    frame(ax, 0.1, 7.1, 2.3, 0.15, "alt", [(None, "allow"), (0.86, "deny")])
    msg(ax, xs, 2.07, B, A, "call, ts′, rid′ + HMAC$_{k_\\mathrm{ba}}$ (mac/v1)")
    note(ax, xs, 1.83, A, f"MAC, ≤ {MAX_AGE_MS // 1000} s, rid", side="left")
    msg(ax, xs, 1.6, A, T, "exec(res, args)")
    msg(ax, xs, 1.38, T, A, "output, effect")
    msg(ax, xs, 1.16, A, B, "error, effect, output")
    msg(ax, xs, 0.96, B, R, "allow, OK, output  (+ audit line)", dy=0.065)
    msg(ax, xs, 0.96, R, L, "tool text", dy=0.065)
    msg(ax, xs, 0.53, B, R, "deny, reason (e.g. E_RES)  (+ audit line)")
    msg(ax, xs, 0.53, R, L, "DENIED (E_RES)")
    ax.text(4.95, 0.47, "adapter not contacted", ha="left", va="center", style="italic", bbox=WHITE, zorder=6)
    ax.text(4.95, 0.29, "any exception → E_INTERNAL", ha="left", va="center", style="italic", bbox=WHITE, zorder=6)
    return fig


# ---------------------------------------------------------------- 3. sequence: delegation

def seq_delegation():
    fig, ax = canvas(7.16, 6.3)
    xs = {"LLM\n(untrusted)": 0.5, "orchestrator\n$sk_0$ | $x_0$": 1.62, "delegate()\n(Eq. 4′)": 3.4,
          "worker w1\n$sk_1$ | $x_1$": 4.9, f"broker :{PORT['broker']}": 6.55}
    L, O, D, W, B = xs
    lifelines(ax, xs, 5.85, 0.08)
    msg(ax, xs, 5.58, L, O, "delegate(subtask, tools = [{tool, resource}])", ls=LS_UNTRUSTED, at=0.55)
    note(ax, xs, 5.3, O, "requested_scope → {tool, op, res}   (res: prefix | eq)")
    note(ax, xs, 5.03, O, "inherit_args → args of the covering policy entry")
    note(ax, xs, 4.76, O, "new_agent(w1): keygen → $pk_1$ | $y_1$")
    msg(ax, xs, 4.48, O, D, "delegate(chain, $sk_0$ | $x_0$, scope, w1)")
    note(ax, xs, 4.21, D, "$g_1$ = $g_0$ $\\setminus$ kid;  new gid, agt, scope;  dmax − 1;  par = gid($g_0$)")
    note(ax, xs, 3.94, D, "check_scope; same alg;  chain_error: par, depth, Eq. 4′ ($\\sqsubseteq$, nbf, exp, dmax, sub, aud)")
    frame(ax, 0.1, 7.1, 3.76, 1.78, "alt", [(None, "refused"), (3.0, "attenuates")])
    msg(ax, xs, 3.47, D, O, "E_PARSE | E_ALG | E_CHAIN_LINK\n| E_DEPTH | E_WIDEN", dy=0.13)
    msg(ax, xs, 3.2, O, L, "DENIED (E_WIDEN)")
    note(ax, xs, 3.2, W, "no worker; replay: calls → E_NO_CRED", side="right", fs=6.5)
    ax.text(3.46, 2.58, "mint_hop  auth$_1$:\n"
            "ed25519:  Sign$_{sk_0}$(grant/v1 $\\Vert$ enc($g_1$))\n"
            "ch-ec | ch-dl:  ($r, s$) = Open$_{x_0}$(Anchor($g_0$), SHA-512(grant/v1 $\\Vert$ enc($g_1$)))\n"
            "macaroon:  tag$_1$ = HMAC(tag$_0$, mac-hop/v1 $\\Vert$ enc($g_1$));  only leaf tag sent",
            ha="left", va="center", zorder=6, linespacing=1.3,
            bbox={"boxstyle": "square,pad=0.3", "fc": "white", "ec": "black", "lw": 0.5})
    msg(ax, xs, 2.16, D, O, "chain [$g_0$, $g_1$]")
    msg(ax, xs, 1.92, O, W, "credential (w1, chain); scope prose", at=0.5)
    msg(ax, xs, 1.55, L, W, "tool call (worker loop; no delegate)", ls=LS_UNTRUSTED, at=0.25)
    msg(ax, xs, 1.28, W, B, "Req: call, [$g_0$, $g_1$], PoP$_{w1}$")
    checks = ["D5  Eq. 4′ re-checked (chain_error)", "D6  ScopeMatch($g_1$, call)", "D8  $\\sigma_\\mathrm{iss}$ on $g_0$",
              "D9  auth$_1$ under $pk_0$ | $y_0$", "D10  PoP under $pk_1$ | $y_1$", "macaroon: tags via $k_\\mathrm{root}$, no PoP"]
    box(ax, 5.05, 0.44, 1.45, 0.76, "", fc="0.92", square=True)
    for i, s in enumerate(checks):
        ax.text(5.1, 1.12 - i * 0.125, s, ha="left", va="center", fontsize=6.5)
    msg(ax, xs, 0.2, B, W, "OK → adapter | DENIED (E_…)", at=0.5, dy=0.08)
    return fig


# ---------------------------------------------------------------- 4. key management

KEY_COLS = [("key", 0.98), ("generated by", 0.92), ("stored / held by", 1.15), ("lifetime", 0.78), ("signs / MACs", 1.05),
            ("checked by", 1.0), ("rotation / revocation", 1.18)]
KEY_ROWS = [
    ["$sk_\\mathrm{iss}$\n(Ed25519 seed)", "capauth init\n(init_secrets)", "secrets/issuer.key\nissuer", "until deleted;\nnever overwritten",
     "$g_0$ (root/v1);\nsnapshots (rev/v1)", "broker: pinned\nkid → $pk_\\mathrm{iss}$", "none\n(SPEC §18)"],
    ["agent $sk$\n(ed25519)", "new_agent →\nkeygen()", "runtime memory\n(AgentKeys.sk)", "one agent,\none run",
     "$g_{i+1}$ (grant/v1);\nPoP (req/v1)", "broker D9, D10\nwith agt.pk", f"exp (ttl_s, def. {TTL_S} s);\nrevoke grant gid"],
    ["trapdoor $x$\n(ch-ec)", "secrets.randbelow;\n$y = x \\cdot B$", "runtime memory\n(holder only)", "one agent,\none run",
     "opens Anchor($g$):\nhop, PoP", "broker D9, D10:\n$CH_y$ = Anchor", "as agent $sk$"],
    ["trapdoor $x$\n(ch-dl)", "secrets.randbelow;\n$y = 4^x$ mod $p$", "runtime memory\n(holder only)", "one agent,\none run",
     "opens Anchor($g$):\nhop, PoP", "broker D9, D10:\n$CH_y$ = Anchor", "as agent $sk$"],
    ["Anchor($g$)\n(public)", "$H_q$(anchor/v1,\ngid, pk)", "not stored;\nrecomputed", "grant", "— (target of\nopenings)",
     "recomputed\nby broker", "—"],
    ["$k_\\mathrm{root}$\n(macaroon)", "capauth init", "secrets/macaroon.key\nissuer + broker", "until deleted",
     "tag$_0$ (mac-root/v1);\ntag$_i$ (mac-hop/v1)", "broker\n(recompute)", "none;\nE3, E6 only"],
    ["$k_\\mathrm{ba}$\n(HMAC-SHA256)", "capauth init", "secrets/ba.key\nbroker + adapter", "until deleted",
     "call $\\Vert$ ts $\\Vert$ rid\n(mac/v1)", f"adapter: MAC,\n≤ {MAX_AGE_MS // 1000} s, rid", "none"],
    ["c2.key, c3.key\n(baselines)", "capauth init", "secrets/c2.key, c3.key\nC2 / C3 enforcer", "until deleted",
     "C2: bearer key;\nC3: token HMAC", "C2 / C3\n(compare_digest)", "none"],
    ["snapshot\nsigning", "= $sk_\\mathrm{iss}$\n(sign_snapshot)", "issuer", "per snapshot",
     "{seq, as_of, gids}\n(rev/v1)", "RevocationStore:\n$pk_\\mathrm{iss}$, seq $\\uparrow$",
     f"view age > {STALE} ms:\nE_REVOCATION_STALE"],
]
KEY_FOOT = [f"simulated isolation (SPEC §6.6): record, replay, live — issuer, runtime, broker, adapter and every key above in one "
            f"Python process (Harness)",
            "secrets/: dir 0700, files 0600, created by capauth init, gitignored"]


def key_management():
    widths = [w for _, w in KEY_COLS]
    head, row, foot, x0 = 0.26, 0.36, 0.22, 0.05
    h = head + row * len(KEY_ROWS) + foot * len(KEY_FOOT) + 0.1
    fig, ax = canvas(x0 * 2 + sum(widths), h)
    y = h - 0.05 - head
    xs = [x0 + sum(widths[:i]) for i in range(len(widths))]
    for (name, w), x in zip(KEY_COLS, xs):
        box(ax, x, y, w, head, name, fc="0.82", weight="bold", square=True)
    for r in KEY_ROWS:
        y -= row
        for i, (cell, w, x) in enumerate(zip(r, widths, xs)):
            box(ax, x, y, w, row, cell, fc="0.95" if i == 0 else "white", weight="bold" if i == 0 else "normal", square=True)
    for i, text in enumerate(KEY_FOOT):
        y -= foot
        box(ax, x0, y, sum(widths), foot, text, fc="0.88" if i == 0 else "white", weight="bold" if i == 0 else "normal",
            square=True, ls="-" if i else (0, (4, 2)))
    return fig


# ---------------------------------------------------------------- 5. decide() flow

FLOW = [  # (step, check, exit codes); codes exactly as returned by decide.py and the functions it calls
    ("D1", f"size ≤ {MAX_REQUEST // 1024} KiB, chain ≤ {MAX_CHAIN},\ndeterministic CBOR, schema", ["E_SIZE", "E_PARSE"]),
    ("—", "chain non-empty", ["E_NO_CRED"]),
    ("D2", "aud(q), every aud$_i$ = broker id", ["E_AUD"]),
    ("D3", f"|ts − t| ≤ {SKEW_S} s;\nnbf$_i$ ≤ t < exp$_i$ for all $i$", ["E_SKEW", "E_TIME"]),
    ("D4", f"view present, age ≤ {STALE} ms*;\nno gid$_i$ revoked", ["E_REVOCATION_STALE", "E_REVOKED"]),
    ("D5", "par$_i$ = gid$_{i-1}$;  $n$ ≤ dmax$_0$;\nEq. 4′ per hop", ["E_CHAIN_LINK", "E_DEPTH", "E_WIDEN"]),
    ("D6", "tool, op, args in registry;\nScopeMatch($g_n$, call)", ["E_TOOL", "E_OP", "E_RES", "E_ARG", "E_ARG_UNKNOWN", "E_ARG_TYPE"]),
    ("D7", "rid not in nonce cache", ["E_REPLAY"]),
    ("D8", "one alg $\\in$ allowlist; kid known;\nroot signature (cache)", ["E_ALG", "E_ISSUER_UNKNOWN", "E_SIG_ROOT"]),
    ("D9", "every agt.pk valid;\nhop auth$_i$ (mode)", ["E_KEY_INVALID", "E_HOP_AUTH"]),
    ("D10", "PoP($g_n$, q) (mode)", ["E_POP"]),
    ("D11", "rid check-and-insert (atomic)", ["E_REPLAY"]),
]


def _codes_text(codes, limit=19):
    lines = [codes[0]]
    for c in codes[1:]:  # greedy packing, so each line fits the code column
        if len(lines[-1]) + 2 + len(c) <= limit:
            lines[-1] += f", {c}"
        else:
            lines[-1] += ","
            lines.append(c)
    return "\n".join(lines)


def decide_flow():
    w, x_box, w_box, x_code, w_code, gap = 3.5, 0.42, 1.6, 2.17, 1.2, 0.12
    heights = [0.2 + 0.12 * max(check.count("\n") + 1, _codes_text(codes).count("\n") + 1) for _, check, codes in FLOW]
    h = 0.06 + 0.26 + gap + sum(heights) + gap * len(FLOW) + 0.3 + 0.08 + 0.2
    fig, ax = canvas(w, h)
    top = h - 0.06
    mid = x_box + w_box / 2
    box(ax, mid - 0.75, top - 0.26, 1.5, 0.26, "request bytes q, time t", fc="0.85", weight="bold")
    y = top - 0.26 - gap
    arrow(ax, [(mid, y + gap), (mid, y)])
    wrap_top, ys = y + 0.05, {}
    for (step, check, codes), hh in zip(FLOW, heights):
        y -= hh
        ys[step] = (y, hh)  # D7 and D11 both give E_REPLAY; step names are unique
        label = f"{step}   {check.splitlines()[0]}" + "".join("\n" + line for line in check.splitlines()[1:])
        box(ax, x_box, y, w_box, hh, "", square=True)
        ax.text(x_box + 0.06, y + hh / 2, label, ha="left", va="center", zorder=3, linespacing=1.2)
        box(ax, x_code, y + 0.03, w_code, hh - 0.06, _codes_text(codes), fc="0.9", square=True)
        arrow(ax, [(x_box + w_box, y + hh / 2), (x_code, y + hh / 2)])
        ax.text((x_box + w_box + x_code) / 2, y + hh / 2 + 0.06, "no", ha="center", va="center", fontsize=5.5, style="italic")
        y -= gap
        arrow(ax, [(mid, y + gap), (mid, y)])
    box(ax, mid - 0.95, y - 0.3, 1.9, 0.3, "OK → MAC'd forward to adapter", fc="0.85", weight="bold")
    wrap_bottom = y - 0.3 - 0.08
    ax.add_patch(Rectangle((0.05, wrap_bottom), w - 0.1, wrap_top - wrap_bottom, fill=False, lw=0.7, ls=(0, (5, 2)), zorder=1))
    ax.text(w - 0.1, wrap_top, "Enforcer.check: any exception → E_INTERNAL", ha="right", va="center", style="italic",
            fontsize=6.5, bbox=WHITE, zorder=6)
    for (first, last), text in [(("D1", "D7"), "unauthenticated fields"), (("D8", "D10"), "signatures, openings, PoP")]:
        y_hi, y_lo = ys[first][0] + ys[first][1], ys[last][0]
        ax.plot([0.3, 0.24, 0.24, 0.3], [y_hi, y_hi, y_lo, y_lo], color="black", lw=0.6)
        ax.text(0.15, (y_hi + y_lo) / 2, text, rotation=90, ha="center", va="center", style="italic")
    ax.text(w - 0.1, wrap_bottom - 0.1, "* TTL-only mode: no D4;   allow $\\Leftrightarrow$ reason = OK", ha="right",
            va="center", fontsize=6, style="italic")
    return fig


FIGURES = {"system_architecture": system_architecture, "seq_call": seq_call, "seq_delegation": seq_delegation,
           "key_management": key_management, "decide_flow": decide_flow}


# ---------------------------------------------------------------- provenance (SPEC sections and code file:line, HEAD 83c58b1)

PROV = {
    "system_architecture": {
        "spec": ["§2 (l.29-89)", "§3 (l.91-107)", "§4.1 (l.111-140)", "§4.4 (l.173-185)", "§6.6 (l.394-398)", "§7 (l.400-452)",
                 "§8 (l.463-491)", "§11 attack classes (l.624-639)", "§15 config ports (l.809)"],
        "elements": {
            "trusted/untrusted zones": ["SPEC §2 l.31-50"],
            "LLM (Ollama port)": ["capauth/eval/llm.py:9", "SPEC §3 l.104"],
            "attacker, A7/A8/A11/A12/A13": ["SPEC §2 l.45-50", "SPEC §11 l.632-638"],
            "principal, task text": ["SPEC §2 l.82", "capauth/agent/runtime.py:34-41"],
            "task policy (YAML) -> scope, ttl, dmax": ["SPEC §4.1 l.111-140", "capauth/policy.py:59,67,83-85",
                                                      "capauth/enforcers/c4_capability.py:27-32"],
            "issuer :8700 (E5), sk_iss, revoked set": ["config.yaml:2", "capauth/issuer.py:9-27",
                                                      "capauth/bench/e5_revocation.py:44-62,147-152"],
            "g0 + sigma_iss": ["capauth/issuer.py:20-24", "capauth/chains/ed25519.py:20-21", "SPEC §6.2 l.284-286"],
            "orchestrator / worker keys": ["capauth/enforcers/base.py:29-31", "capauth/keys.py:21-27", "capauth/agent/runtime.py:36,80"],
            "g1 + auth1 (Eq. 4')": ["capauth/delegate.py:13-45", "capauth/agent/runtime.py:69-84", "SPEC §7 l.425-430"],
            "Req: call, chain, PoP": ["capauth/enforcers/base.py:39-44", "capauth/enforcers/c4_capability.py:38-42", "SPEC §4.4 l.175-183"],
            "broker :8710, decide() D1-D11 (Eq. 3')": ["config.yaml:2", "capauth/broker/decide.py:68-122", "SPEC §7 l.402-448"],
            "revocation view, nonce cache, root cache, pinned kid->pk_iss": [
                "capauth/broker/revocation.py:9-42", "capauth/broker/nonce_cache.py:5-23", "capauth/broker/decide.py:14-20,36-52",
                "capauth/issuer.py:16-18"],
            "OK | DENIED (E_...)": ["capauth/broker/app.py:21-34", "capauth/agent/runtime.py:64-67"],
            "call + HMAC (k_ba)": ["capauth/tools/adapter_app.py:24-31", "capauth/broker/app.py:25-27", "SPEC §8 l.485-489"],
            "adapter :8701 checks and 403 codes": ["config.yaml:2", "capauth/tools/adapter_app.py:17,41-60,80-86"],
            "tools / sandbox": ["capauth/tools/adapter_app.py:18-21,62-77", "SPEC §8 l.465-481"],
            "revocation snapshot + sigma_iss (rev/v1)": ["capauth/broker/revocation.py:15-17,28-42", "capauth/encoding.py:15",
                                                        "capauth/broker/app.py:55-58"],
            "HTTP ports: E4, E5, G3, demo bypass; in-process in record, replay, live": [
                "capauth/bench/e4_latency.py:104-109", "capauth/bench/e5_revocation.py:147-152", "capauth/eval/gates.py:72-74",
                "demo/bypass.py:58,71",
                "capauth/eval/harness.py:41-74", "capauth/agent/runtime.py:64"],
        },
    },
    "seq_call": {
        "spec": ["§4.2 (l.142-155)", "§4.4 (l.173-185)", "§6.2 (l.282-288)", "§6.3 (l.290-295)", "§7 (l.400-461)", "§8 (l.485-491)",
                 "§10 (l.542-546)"],
        "elements": {
            "provision(policy, pk0) -> [g0, sigma_iss]": ["capauth/agent/runtime.py:34-37", "capauth/enforcers/c4_capability.py:27-32",
                                                          "capauth/issuer.py:20-24", "capauth/chains/ed25519.py:20-21"],
            "prompt: task, policy prose": ["capauth/agent/runtime.py:39-43", "capauth/policy.py:91-99"],
            "tool call -> normalise -> Call": ["capauth/agent/runtime.py:58-63", "capauth/agent/functions.py:52-73"],
            "wrap: rid, ts, aud, chain; PoP": ["capauth/enforcers/base.py:39-44", "capauth/enforcers/c4_capability.py:38-42",
                                               "capauth/chains/ed25519.py:44-45", "SPEC §6.3 l.294"],
            "Req (deterministic CBOR)": ["capauth/encoding.py:18-20", "SPEC §4.4 l.175-183"],
            "decide() groups D1..D11": ["capauth/broker/decide.py:55-122", "SPEC §7 l.434-448"],
            "call, ts', rid' + HMAC_kba (mac/v1)": ["capauth/broker/app.py:25-27", "capauth/tools/adapter_app.py:24-31"],
            "adapter: MAC, <= 30 s, rid": ["capauth/tools/adapter_app.py:17,41-60"],
            "exec(res, args), output, effect": ["capauth/tools/adapter_app.py:62-77"],
            "allow/deny + audit line": ["capauth/broker/app.py:21-34", "SPEC §7 l.454-461"],
            "tool text / DENIED (E_RES)": ["capauth/agent/runtime.py:64-67", "SPEC §10 l.545"],
            "any exception -> E_INTERNAL": ["capauth/enforcers/base.py:49-56", "capauth/broker/app.py:25-29,47-53", "SPEC §7 l.451"],
        },
    },
    "seq_delegation": {
        "spec": ["§5.3 (l.248-262)", "§6.3 (l.290-295)", "§6.4 (l.297-353)", "§6.5 (l.382-392)", "§7 Eq. 4' (l.425-432)",
                 "§10 delegation (l.548-553)", "§4.5 E_NO_CRED row (l.206)"],
        "elements": {
            "delegate(subtask, tools=[{tool, resource}])": ["capauth/agent/functions.py:28-34", "SPEC §8 l.475"],
            "requested_scope -> {tool, op, res}": ["capauth/agent/delegation.py:7-28"],
            "inherit_args": ["capauth/policy.py:114-129", "capauth/agent/runtime.py:70-75"],
            "new_agent(w1): keygen": ["capauth/enforcers/base.py:29-31", "capauth/agent/runtime.py:76-80"],
            "delegate(chain, sk0|x0, scope, w1)": ["capauth/enforcers/c4_capability.py:34-36", "capauth/delegate.py:31-45"],
            "g1 fields": ["capauth/delegate.py:37-42"],
            "chain_error / Eq. 4'": ["capauth/delegate.py:13-28", "SPEC §7 l.427-430"],
            "refused -> DENIED, no worker; replay E_NO_CRED": ["capauth/agent/runtime.py:79-82", "capauth/eval/replay.py:72-79,82",
                                                               "capauth/broker/decide.py:77-78", "SPEC §4.5 l.206"],
            "mint_hop ed25519": ["capauth/chains/ed25519.py:37-38", "SPEC §6.3 l.293"],
            "mint_hop ch-ec | ch-dl": ["capauth/chains/chameleon.py:14-21", "capauth/chameleon/base.py:12-13,21-22,37-45",
                                       "SPEC §6.4 l.323-330"],
            "mint_hop macaroon (only leaf tag sent)": ["capauth/chains/macaroon.py:1-4,29-31", "SPEC §6.5 l.388"],
            "credential (w1, chain); scope prose; worker cannot delegate": ["capauth/agent/runtime.py:83-84", "capauth/policy.py:97"],
            "worker Req: call, [g0, g1], PoP_w1": ["capauth/enforcers/c4_capability.py:38-42"],
            "broker D5, D6, D8, D9, D10": ["capauth/broker/decide.py:94-120", "capauth/chains/ed25519.py:40-48",
                                           "capauth/chains/chameleon.py:23-31", "capauth/chains/macaroon.py:41-48"],
        },
    },
    "key_management": {
        "spec": ["§2 (l.31-37, l.52)", "§6.1 domain tags (l.271-279)", "§6.2 (l.282-288)", "§6.3 (l.290-295)", "§6.4 (l.302-321)",
                 "§6.4.1 (l.357-365)", "§6.4.2 (l.369-373)", "§6.5 (l.386-390)", "§6.6 (l.394-398)", "§7 D4 (l.441)",
                 "§8 MAC (l.487-488)", "§9 C2/C3 (l.510-511)", "§18 key rotation out of scope (l.904)"],
        "elements": {
            "sk_iss: init_secrets, secrets/issuer.key, never overwritten": ["capauth/keys.py:14,30-45,55-56", "capauth/cli.py:34-35"],
            "sk_iss signs g0 and snapshots": ["capauth/chains/ed25519.py:20-21", "capauth/broker/revocation.py:15-17"],
            "pinned kid -> pk_iss": ["capauth/issuer.py:16-18", "capauth/keys.py:17-18", "capauth/broker/decide.py:108-112"],
            "rotation: none": ["SPEC §18 l.904"],
            "agent sk (ed25519)": ["capauth/enforcers/base.py:29-31", "capauth/chains/ed25519.py:33-48", "capauth/keys.py:21-27"],
            "grant exp (ttl) / revoke gid": ["config.yaml:3", "capauth/policy.py:67", "capauth/enforcers/c4_capability.py:30",
                                             "capauth/issuer.py:26-27", "capauth/broker/decide.py:86-93"],
            "trapdoor x (ch-ec / ch-dl), y": ["capauth/chameleon/base.py:16-18", "capauth/chameleon/ec.py:32-34",
                                              "capauth/chameleon/dl.py:40-42", "SPEC §6.4 l.302"],
            "Anchor(g)": ["capauth/chameleon/base.py:21-22", "SPEC §6.4 l.317-321"],
            "k_root (macaroon)": ["capauth/keys.py:34", "capauth/eval/harness.py:45", "capauth/grant.py:11-14",
                                  "capauth/chains/macaroon.py:20-42", "config.yaml:7"],
            "k_ba": ["capauth/keys.py:34", "capauth/eval/harness.py:46,73-74", "capauth/tools/adapter_app.py:24-60"],
            "c2.key, c3.key": ["capauth/keys.py:34", "capauth/eval/harness.py:46,58-61", "capauth/enforcers/c2_bearer.py:14-18",
                               "capauth/enforcers/c3_scoped.py:16-33"],
            "snapshot signing, RevocationStore, staleness": ["capauth/broker/revocation.py:15-42", "capauth/eval/harness.py:34-38",
                                                             "config.yaml:6", "capauth/broker/decide.py:88-91"],
            "simulated isolation (one process, Harness)": ["capauth/eval/harness.py:41-50", "capauth/eval/record.py:70",
                                                           "capauth/eval/live.py:84", "SPEC §6.6 l.398"],
            "secrets/ modes, gitignored": ["capauth/keys.py:32,37", ".gitignore:8"],
        },
    },
    "decide_flow": {
        "spec": ["§4.5 reason codes (l.187-209)", "§5.2 (l.234-246)", "§7 order of checks (l.434-451)", "§7 Eq. 4' (l.425-430)"],
        "elements": {
            "D1": ["capauth/broker/decide.py:55-65", "capauth/grant.py:7-8,81-99", "capauth/encoding.py:48-59"],
            "chain non-empty -> E_NO_CRED (code only, not a SPEC D-step)": ["capauth/broker/decide.py:77-78", "SPEC §4.5 l.206"],
            "D2": ["capauth/broker/decide.py:80-82"],
            "D3 (skew before time window)": ["capauth/broker/decide.py:83-87", "config.yaml:4"],
            "D4 (skipped when max_staleness_ms is None, TTL-only)": ["capauth/broker/decide.py:88-93", "capauth/eval/harness.py:34-38",
                                                                     "config.yaml:6"],
            "D5": ["capauth/broker/decide.py:94-96", "capauth/delegate.py:13-28"],
            "D6": ["capauth/broker/decide.py:97-99", "capauth/constraints.py:90-106", "capauth/tools/registry.py:32-41"],
            "D7": ["capauth/broker/decide.py:100-102", "capauth/broker/nonce_cache.py:11-12"],
            "D8": ["capauth/broker/decide.py:103-112", "config.yaml:7"],
            "D9 (keys checked before hops)": ["capauth/broker/decide.py:113-117"],
            "D10": ["capauth/broker/decide.py:118-120"],
            "D11": ["capauth/broker/decide.py:121-122", "capauth/broker/nonce_cache.py:14-23"],
            "OK -> MAC'd forward": ["capauth/broker/app.py:25-27"],
            "allow <=> reason = OK": ["capauth/broker/decide.py:30-33"],
            "any exception -> E_INTERNAL": ["capauth/enforcers/base.py:49-56", "capauth/broker/app.py:47-53", "SPEC §7 l.451"],
            "brackets: D1-D7 unauthenticated, D8-D10 crypto": ["capauth/broker/decide.py:75-120", "SPEC §7 l.434"],
        },
    },
}
RESULT_SOURCES = {"F1": ("capauth/eval/figures.py:51-62", "tables/e1.csv"), "F2": ("capauth/eval/figures.py:65-77", "tables/e2.csv"),
                  "F3": ("capauth/eval/figures.py:80-93", "tables/e3.csv"), "F4": ("capauth/eval/figures.py:96-105", "bench/e3_sizes.csv"),
                  "F5": ("capauth/eval/figures.py:108-118", "bench/e4_inproc.csv"), "F6": ("capauth/eval/figures.py:121-128", "bench/e5.csv")}


# ---------------------------------------------------------------- self-checks, rendering, provenance

def check_reason_codes():
    """Every code decide() can return is in FLOW, and every FLOW code is a SPEC §4.5 code."""
    src = "".join((ROOT / p).read_text() for p in ("capauth/broker/decide.py", "capauth/delegate.py", "capauth/constraints.py",
                                                  "capauth/tools/registry.py"))
    returned = set(re.findall(r'"(E_[A-Z_]+)"', src))
    drawn = {c for _, _, codes in FLOW for c in codes}
    spec = set(re.findall(r"`(E_[A-Z_]+)`", (ROOT / "docs/SPEC.md").read_text()))
    assert returned == drawn, (returned ^ drawn)
    assert drawn <= spec, drawn - spec


def check_pointers():
    # shortcut: line-count check only (cited lines exist; content drift and SPEC pointers unchecked), hash cited ranges if SPEC/code move
    for fig in PROV.values():
        for ptrs in fig["elements"].values():
            for p in ptrs:
                if p.startswith("SPEC"):
                    continue
                path, _, lines = p.partition(":")
                n = len((ROOT / path).read_text().splitlines())
                last = max(int(x) for x in re.findall(r"\d+", lines))
                assert last <= n, f"{p}: file has {n} lines"


def render(name, out: Path) -> list[Path]:
    with matplotlib.rc_context(RC), warnings.catch_warnings():
        warnings.filterwarnings("error", message=".*missing from font")  # a missing glyph is a wrong label
        fig = FIGURES[name]()
        stem, files = next_version(out / name), []
        for ext in ("pdf", "svg", "png"):
            path = stem.with_suffix(f".{ext}")
            with path.open("xb") as f:  # never overwrite
                fig.savefig(f, format=ext, metadata=META[ext])
            again = io.BytesIO()
            FIGURES[name]().savefig(again, format=ext, metadata=META[ext])
            assert again.getvalue() == path.read_bytes(), f"{path.name} is not deterministic"
            files.append(path)
    return files


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def copy_results(dest: Path) -> None:
    """Newest version of each run-1310 figure, copied byte for byte; an existing file is left alone."""
    src = ROOT / "results" / RUN / "figures"
    newest = {}
    for p in src.iterdir():
        if m := re.fullmatch(r"(F\d)_v(\d+)\.(pdf|png)", p.name):
            key = (m[1], m[3])
            if key not in newest or int(m[2]) > int(re.search(r"_v(\d+)", newest[key].name)[1]):
                newest[key] = p
    dest.mkdir(exist_ok=True)
    for p in newest.values():
        if not (dest / p.name).exists():
            shutil.copyfile(p, dest / p.name)


def write_provenance(figdir: Path) -> None:
    script = HERE / Path(__file__).name
    rel = lambda p: str(p.relative_to(ROOT))
    head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    files = {}
    for p in sorted((figdir / "design").glob("*_v*.*")):
        name = re.sub(r"_v\d+$", "", p.stem)
        files[rel(p)] = {"source_script": rel(script), "script_sha256": sha256(script), "sha256": sha256(p), "figure": name,
                         "spec_sections": PROV[name]["spec"], "elements": PROV[name]["elements"]}
    manifest = json.loads((ROOT / "results" / RUN / "manifest.json").read_text())
    for p in sorted((figdir / "results").glob("F*_v*.*")):
        src = ROOT / "results" / RUN / "figures" / p.name
        gen, data = RESULT_SOURCES[p.name[:2]]
        assert sha256(src) == sha256(p), f"{p.name} differs from its source"
        files[rel(p)] = {"source_path": rel(src), "sha256": sha256(p), "source_sha256": sha256(src), "copied_not_regenerated": True,
                         "generator": gen, "input_table": f"results/{RUN}/{data}",
                         "run": {k: manifest[k] for k in ("run_id", "git_commit", "git_dirty", "src_sha256", "problems")}}
    doc = {"note": "Internal research artefact prepared with AI assistance for the CapAuth team. Not report text.",
           "code_pointers_at": f"git HEAD {head} (file:line; SPEC = docs/SPEC.md v0.4)", "files": files}
    (figdir / "provenance.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")


def main() -> None:
    out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE
    if out == HERE and not (ROOT / "results" / RUN / "figures").is_dir():  # fail before writing anything
        sys.exit(f"results/{RUN}/figures is missing (results/ is gitignored); pass an out_dir to render the design figures only")
    check_reason_codes()
    check_pointers()
    out.mkdir(parents=True, exist_ok=True)
    for name in FIGURES:
        for path in render(name, out):
            print("wrote", path)
    if out == HERE:
        copy_results(HERE.parent / "results")
        write_provenance(HERE.parent)
        print("wrote", HERE.parent / "provenance.json")


if __name__ == "__main__":
    main()
