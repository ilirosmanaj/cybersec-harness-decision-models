# IEEE Access manuscript: Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents?

The final manuscript (ARS pipeline Stage 5), in the IEEE Access LaTeX class.

## What is where

| Path | What it is |
|---|---|
| `main.tex` | The paper on the IEEE Access class. It is generated from `pipeline/stage4_5/draft.md` and is word-for-word the same as the draft. |
| `references.bib` | The bibliography: the 118 keys of the Stage 4.5 bib, cleaned for IEEEtran (0 BibTeX warnings). |
| `main.pdf` | The compiled paper: 20 pages, pdfLaTeX + BibTeX. |
| `figures/` | Figs. 1–5 (PDF) and `make_figures.py`, which generated them from the study outputs. |
| `template/` | The official IEEE Access template (`ACCESS_latex_template_20260513`). Tracked in full (fonts and logos too) while the repository is private; remove before it goes public. Do not edit it; see `template/NOTES.md` and `template/SOURCE.md`. |
| `OVERLEAF.md` | How to compile this in Overleaf, and the placeholders to fill. |
| `pipeline/` | The ARS pipeline record. `LEDGER.md` is the run ledger. There is one folder per stage (`stage1` research, `stage2` draft, `stage2_5` integrity, `stage3`/`stage3r` reviews, `stage4`/`stage4r` revisions, `stage4_5` final integrity, `stage5` this conversion). |
| `pipeline/stage5/` | `md2tex.py` (the converter), `build.sh` (regenerate and compile), `check_faithfulness.py` and its output, `CHECKPOINTS.md` (the decisions taken at this stage), `tortured_phrase_advisory.json` (the #660 advisory, `not_checked`), and the build logs. |

## Compile locally

You need pdfLaTeX (TeX Live) plus the `algorithms` and `courier` packages (`tlmgr --usermode install
algorithms courier`). Run this from this folder:

```sh
T="$PWD/template"
export TEXINPUTS="$T//:" TFMFONTS="$T//:" T1FONTS="$T//:" TEXFONTMAPS="$T//:" BSTINPUTS="$T//:"
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

The commands write auxiliary files next to `main.tex`. To keep this folder clean, copy `main.tex`,
`references.bib` and `figures/` to a scratch folder and run them there. Alternatively, run
`pipeline/stage5/build.sh`. It regenerates `main.tex` from the draft and builds in `$BUILD_DIR`, which defaults
to the session scratchpad. **Running `build.sh` overwrites `main.tex`**, so edit the draft (or the converter's
layout tables) instead of `main.tex` if you want to keep regenerating. Once you edit `main.tex` by hand, stop
using `build.sh` and compile with the four commands above.

XeLaTeX, LuaLaTeX and Tectonic are not supported by the class.

## Provenance

- **Text:** `pipeline/stage4_5/draft.md`, the Stage 4.5 final integrity PASS (sha256 `b4149a1f…7e810e`).
  See `pipeline/stage4_5/FINAL-INTEGRITY-REPORT.md`: 1,159 of 1,159 numbers traced to the study outputs,
  578 of 578 independent recomputations, 118 of 118 references verified, and 7 of 7 failure modes clear.
- **Review status:** the draft was revised after the Round 2 review (Major Revision) and was not reviewed
  again. Stage 4.5 verified it. See `pipeline/stage3r/` and `pipeline/stage4r/`, and
  `pipeline/stage4_5/RESPONSE-TO-REVIEWERS.md`.
- **Conversion:** `pipeline/stage5/CHECKPOINTS.md`. `check_faithfulness.py` checks that `main.tex` has the same
  numbers (1,793), citation keys (in order) and words (13,739) as the draft. Result: PASS.
- **Run ledger:** `pipeline/LEDGER.md`.

## Placeholders

These are listed in `OVERLEAF.md` § Placeholders:

- affiliation details (2);
- the repository DOI and release tag;
- four author biographies (photographs are optional);
- IEEE membership, if any;
- `\history` and `\doi`, which IEEE fills in.

The integrity report also lists open author decisions: the proposed title change, a manual IEEE
Xplore/DBLP search, and acknowledging the Stage 4.5 restores.
