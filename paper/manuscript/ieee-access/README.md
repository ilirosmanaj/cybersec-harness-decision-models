# IEEE Access manuscript: Decision Models Versus Large Language Models for the Harness Decisions of Offensive-Security Agents: A Pre-Registered Evaluation

The manuscript in the IEEE Access LaTeX class: generated at ARS pipeline Stage 5, then revised by hand after a
pre-submission review on 17 December 2026 (`pipeline/revision-ieee/`).

This repository holds the paper only. It was copied, with its git history, from `paper/manuscript/ieee-access/` of the study repository (https://github.com/ilirosmanaj/cybersec-harness-decision-models, branch `stage1-research-results-pack`). The study code, records and results are there; `figures/make_figures.py` and the pipeline's integrity checks read paths such as `paper/experiments/v2.1/` in that repository.

The `template/` folder holds IEEE's fonts and logos. They are not ours to redistribute, so keep this repository private or remove them before making it public.

## What is where

| Path | What it is |
|---|---|
| `main.tex` | The paper on the IEEE Access class, and its **source of truth**. It was generated from `pipeline/stage4_5/draft.md` at Stage 5 and then revised by hand; do not regenerate it with `pipeline/stage5/build.sh`. |
| `references.bib` | The bibliography (129 entries: the 118 Stage 4.5 keys, 8 added in the first revision and 3 IEEE papers added in revision 3; 100 are cited), cleaned for IEEEtran. |
| `main.pdf` | The compiled paper (pdfLaTeX + BibTeX). |
| `figures/` | Figs. 1–6 of the paper (`fig_glance.pdf` is Fig. 2, the results-at-a-glance chart in the Introduction) and Figs. S1–S2 of the supplement (PDF). `fig0_loop.tex` builds the agent-loop diagram (Fig. 1); `authors/` holds the four biography photographs; `make_figures.py` builds the data figures from the study outputs (`uv run --isolated --no-project --with matplotlib python figures/make_figures.py [--study <v2.1 folder>] [--out <dir>]`). |
| `supplementary/` | The supplementary material, a separate PDF: `supplementary.tex`, `s1_benchmark_use.tex`, `tables/` (generated) and `make_supplementary_tables.py`, which writes every table from the study's JSON outputs. |
| `template/` | The official IEEE Access template (`ACCESS_latex_template_20260513`). Tracked in full (fonts and logos too) while the repository is private; remove before it goes public. Do not edit it; see `template/NOTES.md` and `template/SOURCE.md`. |
| `OVERLEAF.md` | How to compile this in Overleaf, and the placeholders to fill. |
| `pipeline/` | The ARS pipeline record. `LEDGER.md` is the run ledger. There is one folder per stage (`stage1` research, `stage2` draft, `stage2_5` integrity, `stage3`/`stage3r` reviews, `stage4`/`stage4r` revisions, `stage4_5` final integrity, `stage5` this conversion). |
| `pipeline/revision-ieee/` | The IEEE Access revision: `RESPONSE-TO-REVIEW.md` (what was done for each of the 79 review items), `AUTHOR-CHECKLIST.md` (what only the authors can supply), and `trace_numbers.py` (checks that every number in `main.tex` comes from the pre-revision paper or a study output). |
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
`references.bib`, `figures/` and `template/` to a scratch folder and run them there. `main.tex` is now
edited by hand, so do not run `pipeline/stage5/build.sh`: it would overwrite `main.tex` with the
pre-revision draft.

The overview figure is built separately, because loading TikZ in this class inserts a blank page after
every page: `cd figures && pdflatex fig0_loop.tex`. The supplementary material builds on its own:
`cd supplementary && python3.13 make_supplementary_tables.py --study <study worktree> && pdflatex supplementary`.

XeLaTeX, LuaLaTeX and Tectonic are not supported by the class.

## Provenance

- **Revision (17 December 2026):** after a simulated five-seat pre-submission review (Major Revision, 79 items),
  the paper was revised by hand. New analyses were run offline from the stored records in the study repository
  (`paper/experiments/v2.1/revision/`, logged in `POST-FREEZE-CHANGES.md`); they are post hoc, labeled
  exploratory, and change no registered verdict. No model was called. See `pipeline/revision-ieee/RESPONSE-TO-REVIEW.md`.
- **Pre-revision text:** `pipeline/stage4_5/draft.md`, the Stage 4.5 final integrity PASS (sha256 `b4149a1f…7e810e`).
  See `pipeline/stage4_5/FINAL-INTEGRITY-REPORT.md`: 1,159 of 1,159 numbers traced to the study outputs,
  578 of 578 independent recomputations, 118 of 118 references verified, and 7 of 7 failure modes clear.
- **Conversion:** `pipeline/stage5/CHECKPOINTS.md`. `check_faithfulness.py` compared the Stage 5 `main.tex` with
  the draft; it no longer applies to the revised `main.tex`, which `pipeline/revision-ieee/trace_numbers.py` checks instead.
- **Run ledger:** `pipeline/LEDGER.md`.

## Placeholders

Marked `\TBD{...}` (printed in bold) and `% [AUTHOR INPUT NEEDED]` in `main.tex`; the full list is
`pipeline/revision-ieee/AUTHOR-CHECKLIST.md`:

- affiliation details (department, street address, postal codes);
- the Zenodo DOI and release tag;
- four author biographies (photographs are optional), and IEEE membership, if any;
- confirmation of the AI-use disclosure in the Acknowledgment;
- `\history` and `\doi`, which IEEE fills in.
