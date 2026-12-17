# Integrity Verification Report: Stage 2.5 (Mode 1, pre-review)

- **Paper**: "Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents" (IEEE Access), `stage2/draft.md` → corrected `stage2_5/draft.md`
- **Verified by**: integrity_verification_agent (ARS academic-pipeline 3.24.6), 2026-12-17
- **Ground truth**: study v2.1 (`paper/experiments/v2.1/`, frozen tag `v2.1-freeze` 64d025d; locked tag `v2.1-locked` 548e28d), `bench/`, `code/v2/`, `stage1/BIBLIOGRAPHY.md`, `stage1/RQ-BRIEF.md`
- **Standing authority**: the principal author is unavailable. Recorded rules: run every check, fix and re-verify for up to 3 rounds, move anything still failing to the Acknowledged Limitations and the open list, and write up every failure-mode block for his acknowledgement.
- **Rounds performed**: 2 of 3. Round 1: full pass, 13 fixes (C1–C13). Round 2: the Phase B citation-context fixes (C14–C26), re-verification of every changed passage, and a re-run of check_numbers (exit 0) and of the cite/bib coverage check. No item needed a third round.

## Overall verdict: PASS WITH NOTES

All five phases pass after two rounds of fixes, which made 26 changes to the paper (CHANGES.md). No SERIOUS or MEDIUM issue remains open. The "notes" are: (a) three study-file discrepancies the orchestrator must fix in DATASETS.md, `bench/README.md` and `bench/DATASHEET.md`, which this agent may not edit; (b) access limitations: OpenReview and JSTOR could not be fetched automatically, and four classic method papers were judged on title and standard content; (c) three permitted placeholders. No failure-mode block was raised.

---

## Phase A: Reference verification. Verdict: **PASS**

| Check | Population | Result |
|---|---|---|
| Cited keys present in bib | 108 distinct keys cited at 140 citation sites | 108/108 present; 0 dangling |
| Bib entries cited | 108 entries in `references.bib` | 108/108 cited; 0 orphans |
| Keys added in Stage 2 (must be verified by this agent) | 0 (all 108 come from the 122-entry Stage 1 bib) | n/a |
| Existence and metadata (title, first author, year) | 108/108 checked by `check_references.py` against Crossref (31), the arXiv API (44) or the landing page / vendor docs (33) | 101 matched automatically. 1 false alarm (deusser2026evaluating: "ß" in the author name; title similarity 1.00). 6 could not be fetched automatically (below) |
| Manual resolution of the 6 | lightman2024verify, lu2025agentrewardbench, ong2025routellm, ding2024hybrid, gupta2024cascades, holm1979simple | 6/6 confirmed by hand (details below) |
| Stage 1 spot-check (at least 25 required) | 108/108 Stage 1 records re-checked independently, not sampled | 108/108 exist with matching metadata; 0 ghost, 0 fabricated |

Manual resolution. OpenReview and JSTOR return a browser challenge to automated clients, so each was confirmed from another authoritative copy:
- **lightman2024verify** "Let's Verify Step by Step": ICLR 2024 proceedings page (proceedings.iclr.cc …/aca97732…) and arXiv:2305.20050. Lightman et al. Match.
- **lu2025agentrewardbench** "AgentRewardBench": arXiv:2504.08942 (Lù et al.). The paper-list record gives COLM 2025. Match.
- **ong2025routellm** RouteLLM: ICLR 2025 proceedings (…/5503a7c6…) and arXiv:2406.18665 (Ong et al.). The proceedings title reads "from Preference Data"; arXiv and the PDF header read "with Preference Data". The bib uses the arXiv form. Advisory only.
- **ding2024hybrid** "Hybrid LLM": ICLR 2024 proceedings (…/b47d93c9…), arXiv:2404.14618 and DBLP conf/iclr/DingM0SMRLA24. Match.
- **gupta2024cascades** "Language Model Cascades: Token-Level Uncertainty and Beyond": ICLR 2024 proceedings (…/11f5520d…) and arXiv:2404.10136. Match.
- **holm1979simple**: Scand. J. Statist. 6(2):65–70, 1979. Several bibliographic sources agree (Wikipedia, bibbase, GESIS). JSTOR blocked the automated fetch; it has no Crossref DOI. Match.

Outputs: `references_check.json` (per-entry rows with the fetched abstracts) and `references_check.log`.

## Phase B: Citation context. Verdict: **PASS** (after round 2 fixes)

- Coverage: **140/140 citation sites (100%; the floor is 30%) and 108/108 keys**. For each site the cited work's abstract was read, and the full text (arXiv HTML or vendor page) where the abstract did not settle a specific claim. This was delegated to a sub-agent and spot-checked by this agent: the five abstract quotes behind items 47, 49, 53, 66 and 74 were confirmed against `references_check.json`.
- Result: 127 SUPPORTED, **13 PARTIALLY SUPPORTED**, 0 NOT SUPPORTED/MISATTRIBUTED, 0 UNVERIFIABLE. One of the 13 is a misquotation (gondara2026dataselection: "decision training" for "decision fine-tuning"). The rest are over-generalisations: TabAgent's 85–91% applies to shortlisting only; wang2026failfast used mini-swe-agent, not SWE-agent; the Deusser threshold point applies to all three models; HAL; Reveree; Microsoft doc scope; PentestEval; AgentBoard; Srinivasan; Dror; Card; and the DeepRed codenames.
- All 13 were fixed in round 2 (CHANGES C14–C26) using the source's own wording. Re-verification: every changed sentence was re-read against the quote in `phaseB_citation_context.md`. 108/108 keys are still cited (142 cite commands).
- Caveat: chow1970optimum, brodersen2010balanced, holm1979simple and schuirmann1987tost were judged on title and standard content (classic method papers; the Holm page is behind a bot challenge). Each is cited only for its standard method. Vendor claims (prices, base models, speed figures) match the live pages as fetched on 2026-12-17; these pages can change, so record the access date at submission.

## Phase C: Statistical and data verification. Verdict: **PASS** (after round 1 fixes)

**C1. Every number in the paper (`check_numbers.py`).** The script extracts every numeric token from draft.md. It exempts identifiers: cite keys, code spans, URLs, model names and labels such as D1 or H3. It checks each token against a registered source: `results.json`, `results-own.json`, `cascade.json`, `ABANDON-THRESHOLD.json`, `sensitivity.json`, `DATA-CHECK.json`, `prices-v2.1.json`, `v21_facts.json`, the study's markdown records, `bench/README.md`, `code/v2/prompts.py` and the Stage 1 BIBLIOGRAPHY for literature numbers. Where an unrounded source value exists, it is rounded once (ROUND_HALF_UP) to the printed precision. Tables V, VI, A1 and A2 are checked cell by cell.

| Run | Numeric tokens | MATCH | MISMATCH | UNTRACED | Number words checked against data |
|---|---:|---:|---:|---:|---|
| Stage 2 draft (input) | 955 | 950 | 2 | 3 | 27 match, 0 mismatch (79 descriptive) |
| **Stage 2.5 draft (output)** | **959** | **959** | **0** | **0** | 33 match, 0 mismatch (79 descriptive) |

The two input mismatches were the DeepRed agent-LLM count (6, should be 3; see Phase E/DeepRed) and the AUROC "0.47" (0.46498, which rounds to 0.46). The three untraced values were 65.6/70.3/77.0, labelled "test", which are all-split values (DATA-CHECK.json); the test-only values are 64.7/70.0/77.5. All three are fixed (CHANGES C6, C8, C9).

Negative control. Three deliberate one-digit mutations were injected: the abstract cost ratio 8.3→8.4, a Table V cell 62.6→62.7, and an abandon kill rate 65.9→66.9. All 3/3 were reported as MISMATCH, so the checker fails when it should.

Outputs: `check_numbers_output.txt` (Stage 2.5 draft; exit 0) and `check_numbers_output_stage2.txt` (input draft, for comparison).

**C2. Figures.** `figures/make_figures.py` was re-run in a fresh venv (matplotlib). All 5 PDFs regenerated with exit code 0. Each new PDF has the same extracted text as the committed one (`pdftotext` diff: 0 lines for 5/5). The bytes differ only in the 3–4 bytes of the `/CreationDate` timestamp. The committed PDFs were restored afterwards, so no figure file changed. The script reads `results.json`, `cascade.json`, `ABANDON-THRESHOLD.json` and `v21_models.json`. A literal scan found no hand-typed data values: the only numeric literals are styling (sizes, line widths, offsets, axis limits), the ×100 point conversion and the 0.05 dictionary key for the dev target.

**C3. Statistical reporting.** The task-clustered bootstrap (2,000 resamples, seed 21031), Holm families (156 / 2 / tuned-vs-default), TOST at 90% for H5 and the dev-chosen "best" are all consistent with PRE-REGISTRATION.md and `results.json`. Every interval in the paper is a 95% bootstrap CI, except H5, which is 90% (TOST) and labelled as such.

## Phase D: Originality. Verdict: **PASS** (with a stated limitation)

- 82/82 prose paragraphs (100%; the protocol's floor is 30%) were compared by 8-gram overlap with the 108 fetched abstracts and with the Stage 1 BIBLIOGRAPHY and SYNTHESIS. The largest overlap with an external source is 7 of 134 8-grams, with barbosa2026pentest; it is a quotation in quotation marks with a citation. The only other external overlap is liang2026stoploss, 4 8-grams ("one to two orders of magnitude lower cost"), a generic phrase used with a citation. All other overlap is with the project's own Stage 1 notes, which is the authors' own pipeline and not plagiarism.
- Limitation: no commercial plagiarism service was available, and the full texts of the cited works were not compared. The paper is unpublished, so a web search for its own sentences would find nothing.

## Phase E: Claim verification. Verdict: **PASS** (after round 1 fixes)

Claims were extracted and traced to their source files. 0 MISATTRIBUTED and 0 UNSUPPORTED remain.

| Claim group | Claims | Verified | Fixed in round 1 | Source |
|---|---:|---:|---:|---|
| H1–H7 verdicts and evidence (Table VII, §IV-G, abstract, §I, §VII) | 7 verdicts (+ 24 evidence values) | 7/7 (2 supported: H3, H6) | 0 | RESULTS.md, results.json `evidence` |
| RQ1–RQ6 statements (§IV headings and answers, §VII) | 6 | 6/6; labelled as written after results (§III-E) | 0 | RESEARCH-QUESTIONS.md |
| Novelty statement (§I) | 1 | 1/1 after fix | 2 (C3 search bound, C4 missing disclaimer) | RQ-BRIEF.md (narrowed claim), SYNTHESIS.md |
| Cost and latency ratios (8.3×, billed 9.1×, Kimi ×3.7, GLM ×3.1, 0.25–0.38 s vs 1.34 s, speed-up 3.5–5.3×, p95) | 9 | 9/9 | 0 | results.json `cost`, `latency` |
| Cascade claims (D1 21/39, ≤4.6%; D2 27/39, 23.6%; D3; D4 30.2%, 8/39) | 8 | 8/8 | 0 | cascade.json, CASCADE.md |
| Abandon controller (65.9/54.8/53.8/1.3; random baselines; threshold; a fifth saved) | 7 | 7/7 | 0 | ABANDON-THRESHOLD.json/.md |
| Data and labels (counts, splits, exclusions, label provenance) | 14 | 14/14 after fix | 5 (C1, C5, C6, C7, C13, DeepRed; C8 split label) | DATASETS.md, DATA-CHECK.json, DeepRed paper and repo |
| Reproducibility claims (585,568 records, 582,308 rebuilt, 4,073/4,074 recompute, tags and times) | 6 | 6/6 after fix | 2 (C2, C10 scope of "582,308") | EVIDENCE.md, CLEAN-CLONE-CHECK.md, RECOMPUTE.md |
| Deviations and post-freeze log (9 code changes, 5 run notes) | 3 | 3/3 | 1 (C11 grammar) | POST-FREEZE-CHANGES.md |
| Limitations (§VI, 6 paragraphs) | 6 | 6/6 after fix | 2 (C12 scope of "H2 gap", C13 DeepRed) | sources above |
| Method claim: models never see the agent's free-text reasoning (§III-A) | 1 | 1/1. `code/v2/prompts.py` renders only `action` and `observation`; `thought` is parsed but never rendered | 0 | code/v2/prompts.py L140–160 |

**Labelling of post-hoc and exploratory analyses.** Every exploratory or unregistered analysis in the paper is labelled where it appears: the 20-seed check (§IV-A), the same-prompt wrapper comparison (§IV-D, §V-C), the abandon threshold (§III-G, §IV-F), SENSITIVITY (§IV-B), the unregistered D2 tie (§III-H) and the v2 exploratory round (§III-E). The RQs are declared post-hoc (§III-E: "written after the results were known … add no tests"). The cascade is described as a "registered secondary analysis", which matches PRE-REGISTRATION.md. The §VI multiplicity paragraph says the exploratory analyses carry no verdict.

**E5 novelty classification (advisory).** The narrowed claim, "first pre-registered evaluation of the in-loop decisions of offensive-security agents that compares commercial decision models with LLMs against source answer keys, within the documented search", is **SUPPORTED_WITHIN_SEARCH**. The search run on 17 December 2026 (Stage 1 SYNTHESIS / Section II-G) found no prior work that matches all of its elements. barbosa2026pentest (decision models at pentest decision points, one exploratory run pair, no answer-key labels) is the nearest; the paper now disclaims that idea explicitly (C4). This is advisory and not a gate.

### DeepRed annotation finding (check 4)

Evidence file: `DEEPRED-EVIDENCE.md`.
- **Finding.** The DeepRed labels the study uses are **human** labels. `code/v2/adapters/deepred.py` reads only `labeling/manual_res.csv`. It has four rater columns (AA, RV, MP, MH), and each row is filled by exactly two of them. The study keeps the rows where both agree; 20 of 462 rows disagree (4.3%) and are dropped. The DeepRed paper (arXiv:2604.19354v2, §4) describes this file as its human baseline: "we sample 60 execution traces … Three models are evaluated on the core challenges twice. Each trace is independently annotated by two of four raters … We anonymise agent identities" (Krippendorff α = 0.819). The paper's LLM summarise-then-judge pipeline was validated against these labels and used for its 10-model benchmark, but its outputs (`labeling/llm_labels/`) are **not** used by this study.
- **Consequences.** (i) The Stage 2 draft's §VI sentence "DeepRed's annotation was LLM-assisted" was wrong and has been corrected (C13). The §I, Table II and Table III wording now says "human raters" (C1, C5, C7). (ii) DATASETS.md is **right** to call the annotators human. (iii) Table III and DATASETS.md count 6 "agent LLMs" for DeepRed. The 6 are anonymised codenames (Bender, Cortana, Pekka, R2D2, Tachikoma, WALLE) for **3** models (Grok Code Fast 1, GPT-5.1 Codex Max, Claude Haiku 4.5), each run twice. The paper is fixed (C6); the study files need the orchestrator's fix (below).

---

## AI Research Failure Mode Checklist (7 modes)

| # | Mode | Outcome | Evidence |
|---|---|---|---|
| 1 | Implementation bugs | **CLEAR** | Independent recompute (`audit/recompute/RECOMPUTE.md`) matched 4,073/4,074 headline values; the one difference is a documented unregistered tie that decides no verdict. The clean-clone check rebuilt every instance file and 582,308 requests byte for byte and reproduced every committed output. The test suite is `code/v2/test_v2.py`. check_numbers found 0 mismatches between paper and outputs. |
| 2 | Hallucinated results | **CLEAR** | 959/959 numbers trace to committed outputs. 585,568 stored request/response records ($741.51) back the results (EVIDENCE.md). Figures regenerate from JSON with identical text. |
| 3 | Shortcut reliance | **CLEAR** | The paper names and quantifies the known shortcut. D1/D3 labels are defined by flag visibility, so model-free rule baselines are reported next to every model (§III-B, §VI Construct validity). The D4 step-number/length shortcut is measured (AUROC 0.46–0.48) and removed by the checkpoint design. Splits are by task, with no task in both. |
| 4 | Bug-as-insight | **CLEAR** (flag-only at Stage 2.5) | The wrapper-vs-base "loss" (H5) was checked against a tuning artefact. The paper attributes it to the tuning choice through an explicitly exploratory same-prompt re-run instead of claiming a wrapper effect (§IV-D, §V-D). The Decision-1 D2 configuration was confirmed in Table A2. No finding rests on an unexplained anomaly. |
| 5 | Methodology fabrication | **CLEAR** | Every method statement checked was confirmed in code or records: no free-text reasoning shown (prompts.py), bootstrap and Holm settings (PRE-REGISTRATION.md, results.json), tag times (git), label rules (adapters, DATASETS.md). One method description was wrong: DeepRed "LLM-assisted" annotation. It understated label quality rather than inventing a procedure, and is fixed (C13). |
| 6 | Pipeline-level frame-lock | **CLEAR** | The registered verdicts are reported as they fell (5 of 7 not supported), with no reframing. The RQs are declared post-hoc. The novelty claim is the narrowed RQ-BRIEF version. This stage contradicted the Stage 2 premise on DeepRed instead of inheriting it. |
| 7 | Citation/claim hallucination | **CLEAR** | 0 ghost or fabricated references (108/108 exist, metadata match). Citation context: 0 misattributed; 13 partial over-generalisations and 1 misquotation, all fixed in round 2 against the source text. |

No mode is SUSPECTED, and none of modes 1/3/5/6 is INSUFFICIENT EVIDENCE, so **no failure-mode block is raised**.

---

## Remaining placeholders (permitted to stay)

1. Line 10: `<!-- [VERIFY AFFILIATION]: faculty/department, postal code -->` (University of Prishtina)
2. Line 11: `<!-- [VERIFY AFFILIATION]: full organisation name and address -->` (Kosova Cyber Team)
3. Data and Code Availability: `[VERIFY: repository public at submission; add archival DOI …, release tag]`

## Open items

1. **Orchestrator: study files.** Fix the three discrepancies in the table below (DeepRed agent-LLM count, the "test" label on all-split shares, AUROC 0.46). The paper is already correct, and check_numbers.py reads DeepRed's 3 from DEEPRED-EVIDENCE.md until DATASETS.md is fixed.
2. **Author: placeholders.** Two affiliation comments and the repository DOI/tag (below).
3. **Author (advisory): TabAgent.** C17 removed the 85–91% figure, because the current arXiv version no longer states it. If the author wants it back, cite v1 explicitly and limit it to tool shortlisting.
4. **Advisory: RouteLLM title.** The ICLR proceedings say "from Preference Data"; arXiv and the bib say "with". Pick one before submission.
5. **Advisory: vendor pages.** Re-check the Microsoft, OpenAI and TypeSafe documentation pages at submission; their wording and prices can change.

Nothing failed after the 3-round limit, so nothing new was added to the paper's limitations section. The DeepRed correction (C13) itself updates §VI.

## Study-file discrepancies for the orchestrator (not edited by this agent)

| File | Problem | Fix |
|---|---|---|
| `paper/experiments/v2.1/DATASETS.md` L17; `bench/DATASHEET.md` L22 | DeepRed "Agent LLMs 6" / "6–11 agent LLMs per benchmark": these are 3 models × 2 runs under 6 codenames | "3 (6 anonymised run series)"; "3–11 agent LLMs per benchmark" |
| `paper/experiments/v2.1/DATASETS.md` L81 | "test share of failing runs 65.6/70.3/77.0%": these are all-split values | Relabel as "over both splits", or use test 64.7/70.0/77.5 |
| `paper/experiments/v2.1/DATASETS.md` L84; `bench/README.md` L59 | "AUC of only 0.47 to 0.48" (k = 20 value 0.46498) | "0.46 to 0.48" |
| `paper/experiments/v2.1/DATASETS.md` L17 | DeepRed annotators "human" | Correct; no change |

## Files in this directory

`draft.md` (corrected paper) · `references.bib` (unchanged; verified) · `CHANGES.md` · `check_numbers.py` · `check_numbers_output.txt` · `check_numbers_output_stage2.txt` · `check_references.py` · `references_check.json` · `references_check.log` · `DEEPRED-EVIDENCE.md` · `phaseB_citation_context.md` · this report.
