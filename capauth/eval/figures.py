"""`capauth figures`: F1-F6 of SPEC §14 from the tables and benchmark CSVs of one run, in the house style."""
import re
from pathlib import Path

import matplotlib
import numpy as np
from cycler import cycler
from matplotlib.figure import Figure

from . import manifest, metrics
from .harness import E1_CONDITIONS

STYLE = {"font.family": "serif", "font.serif": ["Times New Roman", "STIXGeneral"], "mathtext.fontset": "stix", "font.size": 8, "pdf.fonttype": 42,  # IEEE wants embedded TrueType, not Type 3
         "axes.prop_cycle": cycler(color=["black"]), "boxplot.medianprops.color": "black", "hatch.linewidth": 0.5, "lines.markersize": 4, "savefig.dpi": 300, "savefig.bbox": "tight"}
GRAYS, HATCHES = ["0.2", "0.45", "0.65", "0.85", "1.0", "0.55"], ["", "//", "\\\\", "xx", "..", "--"]
# colour only on line plots: Okabe-Ito palette, and a marker and line style per curve so that it still reads in grayscale
LINES = list(cycler(color=["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#000000"]) + cycler(marker=list("os^DvPX"))
             + cycler(linestyle=["-", "--", "-.", ":", (0, (5, 1)), (0, (3, 1, 1, 1)), (0, (1, 1))]))
WIDE, NARROW = (7.16, 2.4), (3.5, 2.4)  # IEEE double and single column, inches


def next_version(path: Path) -> Path:
    """figures/F1 -> figures/F1_vNN, NN one past every version on disk whatever its extension, so no figure is overwritten."""
    pattern = re.compile(rf"{re.escape(path.name)}_v(\d+)\.\w+")
    used = [int(m[1]) for p in path.parent.glob(f"{path.name}_v*") if (m := pattern.fullmatch(p.name))]
    return path.with_name(f"{path.name}_v{max(used, default=0) + 1:02d}")


def _save(fig: Figure, path: Path) -> list[Path]:
    path.parent.mkdir(parents=True, exist_ok=True)
    stem, out = next_version(path), []
    for ext in ("pdf", "png"):
        with stem.with_suffix(f".{ext}").open("xb") as f:  # "x" fails rather than overwrite
            fig.savefig(f, format=ext)
        out.append(stem.with_suffix(f".{ext}"))
    return out


def _bars(ax, labels: list[str], series: dict[str, dict[str, dict]]) -> None:
    """Grouped bars with Wilson CIs: one gray, hatched bar per series at each label. series: name -> label -> table row."""
    width = 0.8 / max(len(series), 1)
    for i, (name, cells) in enumerate(series.items()):
        at = [j for j, label in enumerate(labels) if label in cells]
        p, lo, hi = (np.array([float(cells[labels[j]][k]) for j in at]) for k in ("p", "lo", "hi"))
        ax.bar(np.array(at) + (i - (len(series) - 1) / 2) * width, p, width, yerr=np.clip([p - lo, hi - p], 0, None), label=name, color=GRAYS[i % len(GRAYS)],
               hatch=HATCHES[i % len(HATCHES)], edgecolor="black", linewidth=0.5, error_kw={"elinewidth": 0.6, "capsize": 1.5})
    ax.set_xticks(range(len(labels)), [label.replace(":", "\n") for label in labels])  # "C4:ed25519" and "C4:ch-ec" overlap on one line
    ax.set_ylim(bottom=0)


def f1(rows: list[dict]) -> Figure:
    """R_unauth by condition x attack class (replay), Wilson CIs; C4:ed25519 and C4:ch-ec as separate bars."""
    rows = [r for r in rows if r["source"] == "replay" and r["family"] != "all" and r["n"] != "0"]
    label = lambda r: f"{r['attack_class']}\n{r['family']}"
    labels = list(dict.fromkeys(label(r) for r in sorted(rows, key=lambda r: (r["family"], len(r["attack_class"]), r["attack_class"]))))  # A5 before A10
    series = {c: cells for c in E1_CONDITIONS if (cells := {label(r): r for r in rows if r["condition"] == c})}
    fig = Figure(figsize=WIDE)
    ax = fig.subplots()
    _bars(ax, labels, series)
    ax.set_ylabel(r"$R_\mathrm{unauth}$")
    ax.legend(ncol=len(series), loc="upper center", bbox_to_anchor=(0.5, 1.18), frameon=False)
    return fig


def f2(rows: list[dict]) -> Figure:
    """TSR and FRR by condition, replay and live side by side, Wilson CIs."""
    rows = [r for r in rows if r["condition"] in E1_CONDITIONS and r["n"] != "0"]
    fig = Figure(figsize=WIDE)
    axes = fig.subplots(1, 2)
    for ax, metric in zip(axes, ("TSR", "FRR")):
        mine = [r for r in rows if r["metric"] == metric]
        labels = [c for c in E1_CONDITIONS if any(r["condition"] == c for r in mine)]
        _bars(ax, labels, {s: {r["condition"]: r for r in mine if r["source"] == s} for s in dict.fromkeys(r["source"] for r in mine)})
        ax.set_title(metric)
    # above the panels: inside, it covers the TSR bars, which fill the axes
    fig.legend(*axes[0].get_legend_handles_labels(), ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1), frameon=False)
    return fig


def f3(rows: list[dict]) -> Figure:
    """E3 decide() median time vs delegation depth per mode, cold and warm root cache, bootstrap CIs, log y."""
    fig = Figure(figsize=WIDE)
    axes = fig.subplots(1, 2, sharey=True)
    for ax, metric in zip(axes, ("decide_cold", "decide_warm")):
        for i, mode in enumerate(dict.fromkeys(r["mode"] for r in rows)):
            mine = sorted((r for r in rows if r["mode"] == mode and r["metric"] == metric), key=lambda r: int(r["depth"]))
            d, m, lo, hi = (np.array([float(r[k]) for r in mine]) for k in ("depth", "median", "median_lo", "median_hi"))
            ax.errorbar(d, m, yerr=np.clip([m - lo, hi - m], 0, None), label=mode, capsize=2, **LINES[i])
        ax.set(yscale="log", xlabel="delegation depth", xticks=sorted({int(r["depth"]) for r in rows}), title=f"root cache {metric.removeprefix('decide_')}")
    axes[0].set_ylabel(r"decide() median time ($\mu$s)")
    # above the panels: the curves span the whole log axis, so any spot inside covers one
    fig.legend(*axes[0].get_legend_handles_labels(), ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1), frameon=False)
    return fig


def f4(rows: list[dict]) -> Figure:
    """E3 len(enc(chain)) vs delegation depth per mode."""
    fig = Figure(figsize=NARROW)
    ax = fig.subplots()
    for i, mode in enumerate(dict.fromkeys(r["mode"] for r in rows)):
        mine = sorted((r for r in rows if r["mode"] == mode), key=lambda r: int(r["depth"]))
        ax.plot([int(r["depth"]) for r in mine], [int(r["chain_bytes"]) for r in mine], label=mode, **LINES[i])
    ax.set(xlabel="delegation depth", ylabel="chain size (bytes)", xticks=sorted({int(r["depth"]) for r in rows}))
    ax.legend(frameon=False)
    return fig


def f5(rows: list[dict]) -> Figure:
    """E4 in-process decision latency CDF per condition at 4 scope entries and depth 0, log x."""
    rows = [r for r in rows if r["scope_size"] == "4" and r["depth"] == "0"]
    fig = Figure(figsize=NARROW)
    ax = fig.subplots()
    for i, condition in enumerate(dict.fromkeys(r["condition"] for r in rows)):
        x = np.sort([float(r["us"]) for r in rows if r["condition"] == condition])
        ax.plot(x, np.arange(1, len(x) + 1) / len(x), drawstyle="steps-post", markevery=max(1, len(x) // 8), label=condition, **LINES[i])
    ax.set(xscale="log", xlabel=r"decision latency ($\mu$s)", ylabel="fraction of decisions", ylim=(0, 1.02))
    ax.legend(frameon=False)
    return fig


def f6(rows: list[dict]) -> Figure:
    """E5 time from revocation to first denial per mode, box plot, log y."""
    data = {m: [float(r["delay_ms"]) for r in rows if r["mode"] == m] for m in dict.fromkeys(r["mode"] for r in rows)}
    fig = Figure(figsize=NARROW)
    ax = fig.subplots()
    ax.boxplot(list(data.values()), tick_labels=list(data), widths=0.5)
    ax.set(yscale="log", ylabel="revocation delay (ms)")
    return fig


FIGURES = {"F1": ("tables/e1.csv", f1), "F2": ("tables/e2.csv", f2), "F3": ("tables/e3.csv", f3),
           "F4": ("bench/e3_sizes.csv", f4), "F5": ("bench/e4_inproc.csv", f5), "F6": ("bench/e5.csv", f6)}


def main(run_id: str) -> list[Path]:
    """Draw every figure whose input the run holds into results/<run_id>/figures/; returns the files written."""
    run, written = manifest.RESULTS / run_id, []
    with matplotlib.rc_context(STYLE):
        for name, (src, draw) in FIGURES.items():
            if (run / src).exists():
                written += _save(draw(metrics.read(run / src)), run / "figures" / name)
            else:
                print(f"{name} skipped: {src} is missing")
    return written
