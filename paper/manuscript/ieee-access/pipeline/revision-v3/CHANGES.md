# Revision 3: changes (18 December 2026)

From the 26-page second version to the 20-page third version. Item numbers refer to `ROADMAP.md`;
`RESPONSE-TO-REVIEW-v2.md` answers each one.

## Paper (`main.tex`)
- Length 26 → 20 pages, including references and four biographies with photos (N1, M3). Moved to the
  supplement: the H3 simultaneous bounds, roster and similar-price comparisons, the error-direction detail, the
  prevalence table, the calibration detail and figure, the cascade saturation and gap-closure detail,
  self-judging, non-answers, resampling and routing, the abandonment figure, the sensitivity table (old Table IX),
  and Appendices A–C (prompts, case counts, model identifiers). Related work, data and labels, ethics and the
  discussion were condensed.
- New Fig. 1: the agent loop with D1–D4 (`figures/fig0_loop.tex`), replacing the study-overview figure (M14).
- New Table VIII: H1–H7 on the main set and on the own cohort (N2). Contribution 3, the abstract and §IV-G
  scope the D4 claim to the released runs.
- "GPT-6 Sol" → "GPT-6.2 Sol" everywhere (F2).
- The no-transcript probe result in §IV-C, §VI and the Conclusion (M8).
- Three IEEE papers added from a Crossref search on IEEE's DOI prefix, and a truthful §II-G (M9).
- Wording: F3/N3 (frozen analysis plan, "reproducible" removed), F7, F8, F9, F11/N4, M7, M11, M12, m4, m10,
  N7, N8.
- Addresses and biographies with photos (`figures/authors/`), drafted and marked `\CONFIRM{}` (N5).
- Abstract at 250 words.

## Figures
- `make_figures.py`: display-name map for GPT-6.2 Sol; wider label clearance and a larger penalty for labels on
  the frontier line (Fig. 3(c), N8); headroom above the top points. All figures regenerated.

## Supplement
- New `s10_moved.tex`: Sections S10–S15, Tables S23–S27, Figs. S1–S2. S15 and Table S27 hold the
  probe. Figures are now numbered S1, S2. Builds with 0 errors and 0 undefined references, 26 pages.
- `make_supplementary_tables.py`: GPT-6.2 Sol display name; tables regenerated.

## Checks
- pdfLaTeX + BibTeX: 0 errors, 0 undefined citations or references, 20 pages.
- `trace_numbers.py`: 1,122 numbers checked. 2 are not traced: 1,899 (from
  `pipeline/stage4/analyses/run_cost.md`) and 1994 (a year in a biography).
- No registered verdict changes. H3 and H6 are supported, as before.

## Revision 3b (2026-12-18, Ilir's read of the v3 PDF)
- Title: "Commercial" removed ("Decision Models Versus Large Language Models for the Harness Decisions of Offensive-Security Agents: A Pre-Registered Evaluation"); also in the supplement title and README. "commercial" stays in the body, abstract and index terms.
- Pages 1-3 were text only. Fig. 1 (agent loop) moved from Section III-A into the Introduction (now p.2); Table I (closest prior work) defined in the Introduction so it floats to p.3.
- New Fig. 2, "Results at a glance" (`figures/fig_glance.pdf`, `fig_glance()` in `make_figures.py`): per decision, test balanced accuracy of the three decision models, the 13 LLMs, the median LLM and the rule baseline. Values read from `results.json`; they match Table V. Later figures renumber by one (all references are `\ref`).
- Still 20 pages; no text trimmed. trace_numbers: 1,127 numbers, 0 untraced. No verdict changes.

## Revision 3c (2026-12-18): reference list cut from 100 to 50

Asked by Ilir: "cut to around 50, not more". Kept every source the study design, results, threats and Table I rely on (benchmarks, decision-model documentation and prices, statistics, closest prior work, the AI-use disclosure). Removed 50 background citations, mostly from the related-work groupings and the introduction:
kong2025vulnbot, shen2025pentestagent, singer2026incalmo, peng2026hackers, yu2026assistant, deusser2026evaluating, liu2026security, yang2024sweagent, muzsai2024hacksynth, happe2023pwnd, bakker2025autonomous, fang2024llm, xu2024autoattacker, yang2023intercode, yang2026pentesteval, tekeoglu2026ics, zhang2025bountybench, wang2025cybergym, solca2026leniency, li2026robustjudge, lightman2024verify, zhuge2025agent, ma2024agentboard, greenblatt2024control, cemri2025mas, shao2026ctfjudge, benkraouda2026reveree, naagarajan2026structural, snell2025scaling, kapoor2026hal, ruan2026doomed, srinivasan2026continue, li2026laststep, shao2026beyond, sarraute2012pomdps, schwartz2020pomdp, gondara2026dataselection, ong2025routellm, varshney2022cascading, gupta2024cascades, chow1970optimum, kadavath2022know, tian2023just, kamath2020selective, hofman2023preregistration, biderman2024lessons, balloccu2024leak, xu2024bdcsurvey, chen2024chatgpt, gebru2021datasheets.
Sentences that carried only removed citations were deleted or reworded so that no claim is left without a source. No result, number from the study, hypothesis or verdict changed. Build: 0 errors, 18 pages; trace_numbers: 1,118 checked, 0 untraced. Unused entries stay in references.bib (BibTeX prints only cited ones).

## Revision 3d (2026-12-18): author biographies from the authors' resumes

Ilir supplied the four resumes (Downloads, 18 Dec 2026). The bios now follow them:
- Osmanaj: M.Sc. TU Wien year corrected to 2023 (resume: 2018-2023); current position Chief AI Officer, Assail (replaces Head of AI Engineering, Jupus, from an older CV).
- Krasniqi: degrees (B.Sc. 2009, M.Sc. 2017, University of Prishtina), 3CIS, Nettxio, Assail; skeleton replaced.
- Fetahaj: B.Sc. corrected to computer engineering (2012); M.Sc. year corrected to 2024; Ptera Technologies, The Daily Wire.
- Rexha: Siemens 2000-2007, Head of the Computer Engineering Department 2012-2020, Deputy Minister 2008-2011, KAA 2015-2017.
Printed [CONFIRM] markers in the bios removed. Still open: Fetahaj's address block (Kosova Cyber Team street address, e-mail domain), which the resumes do not settle.

## Study repository
- `dedae20`: test-retest scores of both passes (no model calls).
- `c1d978b`, `298c558`: probe design, then code, records and results ($14.44 of a $40 cap; study total $755.95).
