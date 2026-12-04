#!/usr/bin/env python3
"""Deterministic checks the team runs on its own LaTeX before submission (DECISIONS D13, D20; plan row R6-01).

Usage (from anywhere; Python >= 3.11, stdlib only, no network):
    python check_paper.py MAIN.tex [MORE.tex ...] [--bib refs.bib] [--root research_phase2]
    python check_paper.py --self-test

Findings, one per line, then exit 1 if there is any:
    FORBIDDEN    a forbidden string (e.g. "Draft status", "AI-generated", "as an AI"), comments included
    TAB          a TAB byte anywhere in a .tex file (the Phase I Eq. 5 bug, style_reference.md section 7)
    PLACEHOLDER  TEAM / TODO / FIXME / ??? markers and empty \\caption{}
    CITE         a \\cite key with no entry in the .bib
    REF          a \\ref / \\eqref target with no \\label in the checked files
    FIGURE       an \\includegraphics file that does not exist
    OVERLAP      a run of >= 12 consecutive words shared with any text file under --root (both locations)
Comments are ignored for CITE, REF, FIGURE and OVERLAP. For OVERLAP only the document body is compared, and
LaTeX command names plus the arguments of cite/ref/label/includegraphics/begin/end/section commands are dropped.
"""
import argparse
import re
import sys
import tempfile
from pathlib import Path

RUN = 12  # words; DECISIONS D13 suggested 8, the R6 task fixed 12
ROOT = Path(__file__).resolve().parents[2]  # research_phase2/
FORBIDDEN = ["draft status", "ai-generated", "ai generated", "as an ai", "source-grounded working draft",
             "prepared with ai assistance", "not report text", "do not paste into the submission"]
BINARY = {".pdf", ".png", ".jpg", ".jpeg", ".gif", ".zip", ".docx", ".xlsx", ".pptx"}
PLACEHOLDER = re.compile(r"\bTEAM\b|\bTODO\b|\bFIXME\b|\?\?\?|\\caption\{\s*\}")
COMMENT = re.compile(r"(?<!\\)(?:\\\\)*%.*")  # shortcut: a raw % inside \url{} still reads as a comment; blank \url args first if the paper has one
OPT = r"\*?(?:\[[^\]]*\])*"
CITE = re.compile(r"\\(?:no)?cite[a-zA-Z]*" + OPT + r"\{([^}]*)\}")
REF = re.compile(r"\\(?:ref|eqref|autoref|[cC]ref|pageref)\{([^}]*)\}")
LABEL = re.compile(r"\\label\{([^}]*)\}")
GRAPHICS = re.compile(r"\\includegraphics" + OPT + r"\{([^}]*)\}")
STRUCT = re.compile(r"\\(?:(?:no)?cite[a-zA-Z]*|ref|eqref|autoref|[cC]ref|pageref|label|includegraphics|bibliography|"
                    r"bibliographystyle|input|include|begin|end|(?:sub)*section|paragraph)" + OPT + r"\{[^}]*\}")
WORD = re.compile(r"\\[A-Za-z@]+|[A-Za-z0-9]+")


def blank(m: re.Match) -> str:
    return re.sub(r"[^\n]", " ", m[0])  # keeps line numbers


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def words(text: str) -> list[tuple[str, int]]:
    """Lower-case words with their line numbers; LaTeX command names are dropped on both sides of the overlap check."""
    out, line, pos = [], 1, 0
    for m in WORD.finditer(text):
        line, pos = line + text.count("\n", pos, m.start()), m.start()
        if m[0][0] != "\\":
            out.append((m[0].lower(), line))
    return out


def prose(text: str) -> str:
    text = COMMENT.sub(blank, text)
    start = text.find("\\begin{document}")
    if start > 0:
        text = re.sub(r"[^\n]", " ", text[:start]) + text[start:]
    return STRUCT.sub(blank, text)


def overlaps(name: str, text: str, root: Path, skip: set[Path]) -> list[str]:
    mine = words(prose(text))
    grams: dict[tuple, int] = {}
    for i in range(len(mine) - RUN + 1):
        grams.setdefault(tuple(w for w, _ in mine[i:i + RUN]), i)
    found = []
    for f in sorted(root.rglob("*")) if grams else []:
        if not f.is_file() or f.suffix.lower() in BINARY or f.resolve() in skip:
            continue
        data = f.read_bytes()
        if b"\0" in data:
            continue
        theirs, prev = words(data.decode("utf-8", "replace")), None
        for j in range(len(theirs) - RUN + 1):
            i = grams.get(tuple(w for w, _ in theirs[j:j + RUN]))
            if i is not None and prev != i - 1:  # report each shared run once, at its start
                found.append(f"OVERLAP {name}:{mine[i][1]} <-> {f}:{theirs[j][1]}: "
                             + " ".join(w for w, _ in theirs[j:j + RUN]))
            prev = i
    return found


def check(texs: list[Path], bib: Path, root: Path) -> list[str]:
    raw = {t: t.read_text(encoding="utf-8", errors="replace") for t in texs}
    live = {t: COMMENT.sub(blank, s) for t, s in raw.items()}
    keys = set(re.findall(r"@\s*\w+\s*\{\s*([^,\s]+)\s*,", bib.read_text(encoding="utf-8"))) if bib.is_file() else set()
    labels = {k.strip() for s in live.values() for m in LABEL.finditer(s) for k in m[1].split(",")}
    out = [] if bib.is_file() else [f"CITE {bib}: bibliography file not found"]
    for t, s in raw.items():
        for n, line in enumerate(s.splitlines(), 1):
            low = line.lower()
            out += [f"FORBIDDEN {t}:{n}: {w!r}" for w in FORBIDDEN if re.search(r"\b" + re.escape(w) + r"\b", low)]
            out += [f"TAB {t}:{n}:{c + 1}" for c, ch in enumerate(line) if ch == "\t"]
            out += [f"PLACEHOLDER {t}:{n}: {m[0]}" for m in PLACEHOLDER.finditer(line)]
        for m in CITE.finditer(live[t]):
            out += [f"CITE {t}:{line_of(live[t], m.start())}: {k.strip()}" for k in m[1].split(",")
                    if k.strip() not in keys and k.strip() != "*"]
        for m in REF.finditer(live[t]):
            out += [f"REF {t}:{line_of(live[t], m.start())}: {k.strip()}" for k in m[1].split(",") if k.strip() not in labels]
        for m in GRAPHICS.finditer(live[t]):
            # shortcut: paths resolve against the .tex folder only (no \graphicspath), enough for the Overleaf layout
            p = t.parent / m[1].strip()
            if not (p.is_file() or any(p.with_name(p.name + e).is_file() for e in (".pdf", ".png", ".jpg", ".eps"))):
                out.append(f"FIGURE {t}:{line_of(live[t], m.start())}: {m[1].strip()}")
        out += overlaps(str(t), s, root, {x.resolve() for x in texs})
    return out


def self_test() -> None:
    shared = "the broker checks every tool call against the grant before the call"  # 12 words
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "notes").mkdir()
        (d / "paper").mkdir()
        (d / "notes" / "n.md").write_text(f"Intro.\n{shared} can reach any tool.\n")
        (d / "paper" / "refs.bib").write_text("@misc{known,\n  title = {T}\n}\n")
        (d / "paper" / "f.pdf").write_bytes(b"%PDF")
        bad = d / "paper" / "bad.tex"
        bad.write_text("\\documentclass{IEEEtran}\n\\begin{document}\n"
                       f"Ours: {shared.capitalize()} reaches it.\n"
                       "$x\t= y$ \\cite{known,unknown} \\ref{fig:none} \\includegraphics{f.pdf} \\includegraphics{nofile}\n"
                       "Draft status: x \\caption{} % \\cite{incomment}\n\\end{document}\n")
        got = check([bad], d / "paper" / "refs.bib", d / "notes")
        cats = sorted(f.split()[0] for f in got)
        assert any(f.startswith(f"TAB {bad}:4:3") for f in got), got
        assert any(f.startswith(f"OVERLAP {bad}:3 <-> {d / 'notes' / 'n.md'}:2: the broker") for f in got), got
        assert cats == ["CITE", "FIGURE", "FORBIDDEN", "OVERLAP", "PLACEHOLDER", "REF", "TAB"], got
        assert f"CITE {bad}:4: unknown" in got and f"FIGURE {bad}:4: nofile" in got, got
        clean = d / "paper" / "clean.tex"  # negative control: an 11-word shared run is not reported
        clean.write_text("\\begin{document}\nZebra " + " ".join(shared.split()[:11]) + f" banana. % {shared}\n\\end{{document}}\n")
        assert check([clean], d / "paper" / "refs.bib", d / "notes") == [], "11-word run must not be reported"
        long = d / "paper" / "long.tex"  # a 14-word shared run is one finding, not three
        long.write_text(f"\\begin{{document}}\n{shared} can reach\n\\end{{document}}\n")
        assert [f.split()[0] for f in check([long], d / "paper" / "refs.bib", d / "notes")] == ["OVERLAP"]
    print("self-test ok")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tex", nargs="*", type=Path)
    ap.add_argument("--bib", type=Path, help="default: refs.bib next to the first .tex")
    ap.add_argument("--root", type=Path, default=ROOT, help="folder for the overlap check (default: research_phase2/)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return 0
    if not a.tex:
        ap.error("give at least one .tex file, or --self-test")
    findings = check(a.tex, a.bib or a.tex[0].parent / "refs.bib", a.root)
    print("\n".join(findings) or "no findings")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
