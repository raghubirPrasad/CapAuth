> Internal research notes prepared with AI assistance for the CapAuth team. Not report text; do not paste into the submission.

# Overleaf project skeleton (p06-paper-workspace, 4 Dec 2026)

## What is in this folder

| File | What | Source |
|---|---|---|
| `main.tex` | IEEEtran conference skeleton: title and author placeholders "TEAM", candidate section headings, LaTeX comments per section (feedback items, evidence pointers, citation keys), 11 figure floats with an empty `\caption{}`. No sentence of report text. | generated from `../../08_paper_orchestra/workspace/outline.json` |
| `refs.bib` | 70 entries | byte copy of `../../01_literature/references.bib` |
| `figures/*.pdf` | 5 design figures (p05) and F1-F6 (run `20261129-1310-e6b0d11`), PDF only | byte copies of `../figures/design/` and `../figures/results/`; sha256 in `../figures/provenance.json` |

The headings, preamble lines and figure environments were produced by an AI agent as structure. The team decides whether to keep them. Every sentence, caption, table and equation in the submission is written by the team (DECISIONS D20; conference_guidelines.md G16).

## Upload to Overleaf

1. Zip the contents of this folder (not the folder itself), for example from the repo root:
   `cd "research_phase2/09_paper/overleaf" && zip -r ../capauth_overleaf.zip main.tex refs.bib figures`
2. Overleaf: **New Project → Upload Project**, choose the zip.
3. **Menu → Compiler: pdfLaTeX**; **Main document: `main.tex`**.
4. Do not upload `IEEEtran.cls` or `IEEEtran.bst`: Overleaf's TeX Live provides both. Not checked from this machine (no TeX installed, no network; DECISIONS D12).

## Expected compile messages on the empty skeleton (UNVERIFIED: no local TeX)

- No `\cite` is live, so BibTeX finds no citations and LaTeX may report "Something's wrong--perhaps a missing \item" for the empty bibliography. This goes away with the first `\cite`. To test the reference list layout, the team can temporarily add `\nocite{*}` (it is present only as a comment in `main.tex`).
- `refs.bib` line 314 is a `%` comment containing `SecAssure@ESORICS'26`. BibTeX does not treat `%` as a comment outside entries, so it may report "I was expecting a `{' or a `('" there. The copy is byte-identical to `../../01_literature/references.bib`; the fix (drop the `@` in that comment) belongs in the source file.
- Each empty `\caption{}` prints only "Fig. N.".

## Before submission

From the repo root, on the team's own `.tex` files (download the Overleaf project first):

```
python research_phase2/09_paper/checks/check_paper.py path/to/main.tex [more.tex ...] --bib path/to/refs.bib
```

It reports forbidden strings, TAB bytes, placeholders (TEAM, TODO, empty captions), undefined `\cite` keys and `\ref` targets, missing figure files, and any run of 12 or more words shared with a file under `research_phase2/`. Exit code 0 means no findings. On this skeleton it reports placeholders only (38).

## Team decisions left open

- Preamble: fonts, `hyperref`, page-number footer, `a4paper`, 1-inch margins (`../style_reference.md` §9; conference_guidelines.md G06-G09, G23).
- Headings and order (`../style_reference.md` §10), placement of the contribution statement (G11, G14).
- Which figures to keep and where; captions.
