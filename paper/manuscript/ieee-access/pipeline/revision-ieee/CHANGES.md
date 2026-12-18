# Changelog: IEEE Access revision of the decision-model paper

**Paper repository:** `5206d8f` (pre-revision) to `e137199` (HEAD, branch `ieee-access-revision`). Two revision
commits: `1777570` (main rewrite) and `e137199` (fixes after an independent re-review and a claim check).
A third commit, `6c21ffa`, only brings eight rows of `RESPONSE-TO-REVIEW.md` in line with `e137199`; the paper is unchanged by it.
**Study repository:** branch `ieee-revision`, commits `e64cb21` (post hoc analyses) and `4ca1a10` (one log entry
reworded), on top of `06f7347`.

Line references are to `main.tex`: "new l.N" is `main.tex` at `e137199`, "old l.N" is `main.tex` at `5206d8f`.
"(#n)" is the review item the change addresses, as mapped in `RESPONSE-TO-REVIEW.md` and checked against
`main.tex`. "(follow-up)" marks a change that first appears in `e137199`.

## 1. Overview

- `main.tex`: 589 to 675 lines. Compiled PDF: 20 to 26 pages (`pdfinfo` on both PDFs).
- Tables in the paper: 7 numbered tables plus A1, A2 became 10 plus A1, A2. New: Tables VIII (scenario rates),
  IX (robustness), X (guidance by decision) and a new Table A1 (case counts). The old Table A1 (per-benchmark
  balanced accuracy) moved to the supplement. The verdict table moved from the end of Section IV to its start.
- Figures: 5 to 7. New: Fig. 1 (study overview) and Fig. 5 (reliability diagrams). The other five were redrawn;
  the cascade figure changed type.
- References: 118 to 126 entries in `references.bib` (8 added), 118 to 126 distinct keys cited.
- New supplementary document (16 pages): Section S1 moved from the paper, text Sections S2 to S9, and Tables S1 to S22,
  all generated from the study's JSON outputs by `make_supplementary_tables.py`.
- Study repository: four new offline analysis scripts (4,343 lines), 12 output files in `paper/experiments/v2.1/revision/`,
  `CITATION.cff`, `.zenodo.json`, a README line and 5 entries in `POST-FREEZE-CHANGES.md`. No model was called and no
  registered verdict changed: the same two of seven hypotheses (H3, H6) are supported (new l.89, l.265).
- Abstract: 250 words (old) to 248 words (new), counted on the abstract text of each file.
- Several statements were narrowed (Section 2.2), and the paper now says that the exploratory round (v2) had used the
  same test tasks (new l.67, l.223).

## 2. Corrections of errors in the earlier version

### 2.1 Numeric and factual errors (old value to new value)

| # | Old (`5206d8f`) | New (`e137199`) | Where |
|---|---|---|---|
| 1 | Rule R2 versus decision models: "widest [-5.3, +6.6]" read as the range of the six intervals | The six 95% intervals together span -5.3 to +7.3; -5.3 to +6.6 was only the widest single interval (#9) | old l.311; new l.379 |
| 2 | "the decision models never refused"; 211 refusals and 823 unparseable outputs | OpenAI Decisions returned 2 refusals, which the registered parser files as invalid labels; Decision-1 and Jev "never returned a refusal". Breakdown of the 1,034 non-answers: 533 cut off at the token cap, 167 empty, 121 no valid label, 213 refusals (175 GPT-6 Sol, 36 Claude Opus 4.8, 2 OpenAI Decisions) (#53, #71) | old l.369, l.419; new l.216, l.440, l.509 |
| 3 | A latency run "lost 13 models" to HTTP 402 | "lost all calls of 12 models" | old l.241; new l.260 |
| 4 | Latency window 16:03 to 18:34 UTC | 16:03 to 18:35 UTC (the study's `EVIDENCE.md` lists the end as 18:35:19) | old l.233; new l.252 |
| 5 | Non-answers counted as wrong: H2 gaps "move by at most 0.1 points" | "at most 0.17 points" (#63) | old l.369; new l.440 |
| 6 | Four LLMs cost less than three times the most expensive decision model (DeepSeek V4 Flash, GLM 5.3, GPT-6 Luna, gpt-oss-120b) | Five: Qwen 3.5 9B (\$0.221) was missing (3 x \$0.086 = \$0.258) (follow-up) | old l.318; new l.386 |
| 7 | Abandonment threshold on own runs: "...saving 18-21% of the ideal, and 24.2% for Jev on our own runs" (ambiguous) | 24.2% is Jev's kill rate on the own runs, saving 15.7%; OpenAI Decisions and Decision-1 kill 0-8% (#63) | old l.371; new l.469 |
| 8 | Released runs "come from 2024-2025 agents"; abstract "2024-2025 transcripts" | "between 2024 and early 2026 (the DeepRed runs date from December 2025 to February 2026)"; abstract "2024-2026 transcripts" (#61; follow-up for the DeepRed dates) | old l.63, l.432; new l.67, l.519 |
| 9 | "a clean-clone check rebuilt 582,308 stored requests byte for byte and reproduced every committed output" | "of the results commit ... of the phases used in the paper"; "every registered analysis output"; exceptions stated: 669 throttled Cybench logs copied and checked against pinned hashes, and the non-public raw logs of the own cohort; the other 3,260 stored records are the unused latency run (3,200) and a 60-call rate-limit test (#62, follow-up) | old l.88, l.241; new l.94, l.260, l.637 |
| 10 | "Use of AI Tools" section: "every reference was verified against its primary record" | "...against its primary record when it was added" (follow-up) | old l.559; new l.631 |
| 11 | D2 tie between OpenAI Decisions and Jev "won by code order" | "because the registration fixed no rule for this tie, it went to the alphabetically later model identifier" (#63) | old l.302, l.422; new l.345, l.512 |
| 12 | Table V caption and heading: the dev-best gap is "registered ... as in H1, H2" for all four decisions | Registered for D1 and D3 (H1), one of the three H2 gaps on D2, descriptive on D4; column heading "Registered gap" became "Gap" (follow-up) | old l.250, l.257; new l.293, l.300 |
| 13 | Appendix B was cited for NYU shares of cases but held no case counts | Cited as Table A1, a new case-count table (#32) | old l.432; new l.519, l.566 |
| 14 | Cybench D1 AutoPenBench shortcut "fails" | "weakens (R2 misses about a quarter of the sampled positives)" (follow-up) | old l.311, l.428; new l.379, l.515 |
| 15 | H2 rule stated as "beat every decision model by at least 5 points" | Stated as the registered rule: the lower 95% bound of the best LLM's lead must reach 5 (follow-up) | old l.308; new l.351 |
| 16 | Abandonment break-even "about three and a half average test runs of 72.7 steps" | "about three and a half runs of average length among the 883 runs it judges (72.7 steps)" (follow-up) | old l.371; new l.469 |
| 17 | Abandonment threshold "equals 2 runs" | "allows at most 2 winning dev runs to be killed"; overshoot "plausibly reflects" the small base | old l.438; new l.525 |

### 2.1b Errors that entered in the first revision draft (`1777570`) and were fixed in `e137199`

These values were not in `5206d8f`; they were introduced by the rewrite and corrected by the follow-up commit.

| # | In `1777570` | In `e137199` | Where |
|---|---|---|---|
| 1 | Chance bound for expected false D4 cascade closures "0.12" (paper and supplement Table S6) | 0.13 (0.125 rounded half up; `half_up` added to the table script) | new l.427; supplement S6 |
| 2 | Decision-1 mean probability change between runs 0.009 | 0.008 (0.0085 at four decimals) | new l.463 |
| 3 | Fixed-budget cascade (RQ5): "10-17% escalation"; Decision-1 "4-6 points behind" on D2 | Median escalation 10.8-16.5% on D1 and 10.0-11.3% on D3; D3 cascades into GPT-6 Sol 2.6-4.2 points behind; Decision-1 a median 5.6 behind on D2 (4.4 at a 20% budget) | new l.419; Table X l.495 |
| 4 | Cost-matched LLMs per cell "three to five" | "two to five per cell" | new l.347 |
| 5 | Supplement Tables S1 and S2: Cybench D4 test cases 154 (118), guided 102 mixed with scored counts | 163 (118) and guided 102 (70), counting all cases as Table A1 does | supplement S1, S2 |

Rows 2, 3, 5, 7 and 11 are listed in `RESPONSE-TO-REVIEW.md` as corrections or number slips (#53, #63). Rows 4, 16 and 17 are not listed there.

### 2.2 Claims that were stronger than the evidence (narrowed, not numeric errors)

- "Comparable" (a rule versus the decision models, old l.63 (abstract), l.311, l.407 and l.414) became "could not be told
  apart ... Nor are they shown equivalent": none of six pairs is equivalent within +-3, two (D3) within +-5 (new l.379, l.494, l.504). The
  word "comparable" no longer occurs (#9).
- Decision-1 versus Qwen 3.5 9B "is level" on D3 and D4 became the two intervals (-0.5 [-2.3, +1.4] and +1.3 [-2.7, +6.8]); "not
  equivalent" became "not shown equivalent" everywhere (new l.281, l.347, l.405, l.494) (follow-up).
- D4 structure rule "does about as well" as the best model became "could not be distinguished", and the rule is reported as the best of five
  dev-fitted rules that scores 55.6 [50.7, 64.6] when cross-fitted (new l.383) (follow-up).
- H3 "survives multiplicity only under percentile-based bounds" became "survives three of the five simultaneous bounds, and only just"; the
  verdict table adds "above 70 for two of five methods" (new l.279, l.383) (#55; follow-up for the "three of five" wording).
- The cascade, abandonment controller and own cohort had been called exploratory. The dev-chosen cascade operating points and whole curves
  are now a registered secondary analysis (new l.97, l.255, l.419, l.424); the own cohort is called "a registered second test set"
  (new l.260); gap-closure counts, saturation, fixed-budget rule and calibration stay exploratory (follow-up).
- Registration scope: old l.206 said the hypotheses were "a confirmatory replication on corrected data rather than blind predictions". New
  Section III-E "Scope of the registration" lists four facts (new l.223); point (iv) says the tie rule and the number of dev cards (120 per
  decision) come from v2 although v2 redrew its cards in each tuning phase (follow-up); "H2 changed through the data change" now says what
  "data" covers (fixed cards, re-tuned configurations and the corrections).
- Cost advantage "8.3 times cheaper" became "8.3 to 10.4 times" (most expensive decision model, the registered criterion, to Decision-1)
  (old l.63, l.83, l.318, l.443; new l.67, l.386).
- Saving "a few percent of agent spend" became "about six percent against the median LLM, a few tenths of a percent against the cheapest LLMs"
  and is scoped to the every-step scenario on the 923 NYU runs that release spend (new l.67, l.394, l.482, l.509) (#76; follow-up for scoping).
- "Cost seldom decides" gained the scope "in our every-step scenario on the NYU runs that release spend" (old l.407; new l.482).
- Own-cohort self-judging: removing self-judged cases changes none of the four verdicts that were recomputed (H1, H2, H3, H5); H4, H6, H7
  were not recomputed (new l.434, l.527) (#13).
- Contamination: "the released transcripts have been public since 2024--2025" became "most transcripts come from agents run in 2024 and
  2025" (old l.434; new l.521) (follow-up).
- Pooled number reliance: NYU supplies 74% of D1, 68% of D3 and 86% of D4, now with the caveat that the registered D4 score weights its eight
  strata equally and three are NYU's (new l.519) (follow-up).
- D3 transfer: dropped from the list of parts expected to transfer (old l.432; new l.519).
- Contribution 1: "a standalone scorer that reproduces the study's statistics" became a scorer for per-decision balanced accuracy, coverage and
  intervals, with paired tests, Holm families, cost, latency and exploratory analyses computed by the study code (new l.94, l.637) (#62).

## 3. Manuscript, section by section

### Title and running head

- Title: "Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A Pre-Registered Evaluation" became "Commercial
  Decision Models Versus Large Language Models for the Harness Decisions of Offensive-Security Agents: A Pre-Registered Evaluation" (old l.44;
  new l.48) (#15, #29, #44). The lowercase string "in-loop" occurs in 8 places of the old file and once in the new one (a Threats sentence, new l.515).
- Running head (`\markboth`, both lines): "Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents" became "Decision
  Models Versus Large Language Models for Offensive-Security Harness Decisions" (old l.57-58; new l.61-62) (#29).
- Header comment now says the file is hand-edited and is the source of truth; do not regenerate with `pipeline/stage5/build.sh` (new l.1-5).
  A `\TBD{...}` command was added (bold "[TBD: ...]") for facts only the authors can supply (new l.14-16).
- Affiliations: `[VERIFY AFFILIATION]` comments replaced by `\TBD` markers for faculty/department, street address and postal codes
  (old l.50-53; new l.54-57) (#46). The funding footnote was kept (new l.58).
- Comment on table numbering reworded; all table references now use `\ref` (new l.21-23) (#40).

### Abstract (new l.67; old l.63) (#1, #3, #10, #14, #18, #34, #38, #61, #67, #74, #76)

- Opens with the harness decisions and ends with the release ("We release the benchmark, scorer and stored model calls"; old "all model calls").
- Scope: "Seven hypotheses were frozen before this round's model calls, though an exploratory round had used the same test tasks; two held" (#3).
  Old text said "In a pre-registered study".
- "6,709 test cases (6,700 scored)" replaces "6,709 test cases from 235 tasks"; "four public benchmarks, against their own labels".
- Removed: the sentence "Of 156 comparisons, 20 were Holm-significant (19 at finer resolution)...3 of 13 favour a decision model...", the
  "Where the flag is visible, a model-free rule reached 94.1 and 91.9 ... comparable with the decision models" sentence, "(the best language
  model led by 2-12 points, partly from one tuning choice)", "No model predicted run failure well (best 62.6; chance 50)", and
  "Cascades closed real gaps mainly on milestone checks". The abstract no longer mentions cascades.
- Added: "sat at or below the median language model of a roster with frontier models" (#5); "on these capture-the-flag transcripts a flag
  regular expression could not be distinguished from them" (#74); "Milestone grading separated the models most, mainly on Cybench" (#18);
  "predicting failure from the transcript alone was near chance" (#67); "3.5 to 5.3 times faster and 8.3 to 10.4 times cheaper ... the most
  expensive missed the registered tenfold bar"; an exploratory sentence (flag rule asked at every step would stop most runs too early; price
  gap about six percent of an agent run's cost; probabilities ranked flag-capture and stop cases well but were overconfident on milestones);
  "On newer agents' runs, language models led clearly only on stopping" (#14); "2024-2026 transcripts".
- "Where the flag is visible" is gone (#10). The 2-12-point pooled D2 lead is gone (#18).

### Index terms (new l.71)

- "calibration" added; the other keywords are unchanged (old l.67).

### I. Introduction (new l.78-100; old l.74-94)

- Paragraphs 1 to 3: "(preprint)" tags removed (#36); "labelled" to "labeled" (#43).
- Paragraph 4: "four in-loop decisions" became "four harness decisions": D1, D3, D4 "asked while a run is in progress"; D2 "a grading
  decision ... asked at the end of a run, or for Cybench at the end of a guided subtask" (new l.85) (#15, #16). Says the first model call was
  "of this round" and that an earlier exploratory round used the same test tasks.
- New paragraph introducing RQ1 to RQ6, written after the results, adding no tests (new l.87) (#7).
- Results paragraph rewritten without statistics (old l.83 had 156/20/19/3-of-13, 94.1, 91.9, 8.3, 3.5-5.3 and "Cascades close a real gap");
  new l.89 adds the roster caveat (#5), exploratory same-base and cost-matched comparisons with "the clear exception is one decision model's
  tuned milestone configuration", the equivalence caveat (#9) and the probability findings (#21). Cascades are no longer a result here.
- Contributions reordered and reworded (new l.94-98) (#1): (1) benchmark, with scorer scope narrowed (#62) and "the released code rebuilds
  every registered analysis from them and computes every exploratory one"; (2) taxonomy, "on the sampled cases"; (3) failure prediction,
  "from the transcript alone ... an abandonment controller built on it does not pay"; (4) NEW "An evaluation of the decision models'
  probabilities" (calibration exploratory; cascade curves a registered secondary analysis); (5) "A dated case study of three commercial
  decision APIs against 13 LLMs". Old (4) "The three commercial decision APIs evaluated together" and old (5) "Where a cascade pays" are gone.
- Novelty paragraph: "in-loop" to "harness", cross-reference by `\ref`.

### II. Background and Related Work (new l.103-131; old l.97-123)

- New opening sentence: "Much of the closest work is recent and unreviewed; the reference list identifies every arXiv preprint" (new l.104) (#36).
  All "(preprint)" tags removed from the section and from Table I.
- II-A (agents): added the plain ReAct agent that solved 95% of attempted InterCode-CTF tasks versus 72% for EnIGMA \cite{turtayev2024plain} and CAI
  \cite{mayoralvilches2025cai}; added BountyBench \cite{zhang2025bountybench} and CyberGym (1,507 vulnerabilities, best about 20%)
  \cite{wang2025cybergym} (new l.107, l.109) (#69).
- II-B (judging): added self-preference of LLM evaluators \cite{panickssery2024selfpref} and the multi-agent failure taxonomy, where a quarter
  of failures concern task verification \cite{cemri2025mas} (new l.112) (#69). Fixed "carries" to "carry" ("the judges carry", #41).
- II-C, II-D: tags removed; no content change.
- II-E (cascades, calibration): shortened and merged into fewer sentences; now says "We therefore measure the decision models' calibration directly, choose thresholds on development data and evaluate them on held-out tasks" (new l.125) (#39).
- II-F (reproducible evaluation): shortened from five sentences with separate citations to a shorter paragraph (new l.128) (#39).
- II-G (positioning): the search log (sources, "also in revision", the eight Crossref queries) was replaced by a short search-scope
  paragraph (new l.131) (#35). Table I keeps its rows; "(preprint)" tags dropped; "in-loop" to "harness".

### III. Study Design (new l.153-260; old l.145-241)

**III-A The Four Decisions.**
- New sentence that D2 is a grading decision asked where the benchmark graded the milestone (end of run for AutoPenBench and DeepRed, last
  iteration of a guided subtask for Cybench) (new l.155) (#15, #16).
- NEW Fig. 1 (study overview; `figures/fig0_overview.pdf`) (new l.157-162) (#30).
- Table II: new column "Asked at"; D2 labeled "milestone (grading)" with per-benchmark test counts (396, 315, 566); D4 "steps 5, 10 and 20" moved
  from the question cell into "Asked at"; D2 label-source cell lists the three constructs (new l.164-180) (#15, #16).

**III-B Data and Labels.**
- NEW: Cybench runs come in unguided and subtask-guided modes; test cases per mode: D1 134 and 123, D3 215 and 222, D4 61 and 102; all 566
  Cybench D2 cases are from subtask-guided runs; "No subtask question appears in any D1 or D3 state" (new l.182) (#16, #64).
- Table III: "Licence" to "License" (new l.193).
- D4: unsolved runs are sampled "separately for each benchmark and run mode" (new l.204).
- Corrections paragraph: the 8,000-character budget is "the smallest of 6,000, 8,000 and 12,000 that keeps the gold flag in view for at least
  99% of D1 positives across both splits"; added that the choice uses labels but no model answers, and that dev positives alone would have chosen
  6,000, which clips the flag in 15 Cybench outputs because dev holds 3 Cybench positives (new l.206) (#60).
- Answerability paragraph unchanged except spelling.

**III-C Models.**
- NEW: a decision model's label is the option the API returns as its choice, which in every answered test case was also a highest-probability
  option (97 of 20,098 answers were ties) (new l.213) (#20). Wording "an option with the highest" is a follow-up fix.
- NEW: display names differ from identifiers (GPT-6 Sol requested as `gpt-6.2-sol`); undated identifiers are aliases that a provider can repoint
  (new l.213) (#78).

**III-D Prompts, Views and Tuning.**
- NEW sentence: "Decision-1 and Jev never returned a refusal; the OpenAI Decisions API has a refusal answer type and returned it twice" (new l.216)
  (#53, #71; "never returned" is follow-up wording; the first draft said "have no channel for a refusal"). Cross-references by `\ref`.

**III-E Pre-Registration, Measures and Statistics.**
- "Registration" paragraph now ends at the first test call; the v2 history moved into the new "Scope of the registration" paragraph (new l.221-223)
  (#3, #4, #49), with points (i) to (iv). Includes the exploratory 2-by-2 of data and rules (supplement Table S22): H1 fails under either change
  alone, H2 changed through the data change, H7 only through both; H3 would have failed on v2 data under the v2.1 rule (upper bound 70.7).
- NEW "Margins" paragraph justifying 5 points, 70, tenfold and +-3 (new l.225) (#56).
- "Measures": adds the probability measures (AUROC, Brier score against the base rate, ECE over ten equal-width bins; exploratory) (new l.227) (#21).
- "Statistics" paragraph and Table IV (hypotheses): content unchanged.

**III-F Cost and Latency.** Window end time corrected (Section 2.1, row 4); latency "single-stream (concurrency 1, no concurrent load)" (new l.252)
(#77).

**III-G Secondary Analyses.**
- Cascade: adds "This rule searches upward from tau = 0 and stops at the first value that meets the target, so it escalates as little as possible";
  results are reported for the dev-chosen tau and for every tau (whole curve), "as a registered secondary analysis without a hypothesis"; gap-closure
  criteria, fixed-budget rule and saturation analysis "are exploratory"; scored on the cases the LLM answered (old: both models) (new l.255) (#2, #23).
- Abandonment controller paragraph unchanged.

**III-H Deviations and Post-Freeze Changes.**
- New: analyses added after the first review round are logged and labeled exploratory; 12 (not 13) models lost; clean-clone claim bounded to "the
  phases used in the paper", with the 3,260 other records explained, the 669 throttled Cybench logs and the non-public own-cohort raw logs named
  (new l.260) (#62; Section 2.1 rows 3 and 9).

### IV. Results (new l.263-477; old l.244-401)

Subsections shift one letter: old IV-A..F (RQ1..RQ6) are new IV-B..G, and the registered-tests subsection (old IV-G) is now IV-A.

**IV-A Registered Verdicts (NEW position).**
- Opens the section with the verdict table (old Table VII, now Table V) and the sentence that two are supported, H3 and H6 (new l.265) (#6).
  Table V changes: H2 evidence adds "(lower bound +0.008)"; H3 evidence adds the simultaneous bounds (68.9-70.8 depending on the method, above 70 for
  two of five); H5 "not equivalent" to "not shown equivalent"; column "RQ (section)" now uses `\ref`.

**IV-B RQ1: How Close Do Decision Models Come to LLMs?**
- Table VI (old Table V): caption and column heading changed (Section 2.1, row 12); footnote adds "over all test cases". Table VII (old Table VI):
  caption adds "over all decisions". Fig. 2 (old Fig. 1): caption rewritten ("Models are ordered as in Table VII", grey rule lines named above panels).
  Data cells of Tables VI and VII are unchanged.
- "Jev on D2 (level with the median)" now "(77.5, equal to the median)".
- NEW "Dependence on the roster (exploratory)" paragraph: median LLM moves by 0.1-0.7 points without the two strongest and at most 0.9 without the
  two weakest; same-base differences (OpenAI Decisions -1.9 to +0.6 against GPT-6 Luna, every interval spanning zero; Decision-1 against Qwen 3.5 9B
  8.8 [4.5, 13.1] on D2, 1.6 [0.1, 3.5] on D1); cost-matched LLMs (at most 3 times price; two to five per cell): D1, D3, D4 differences -6.5 to
  +4.2, one Holm-significant (OpenAI Decisions against DeepSeek V4 Flash on D3), on D2 Decision-1 trails all five by 6.6-12.5 (new l.347) (#5).
- Holm paragraph (new l.349): of the 20 significant comparisons, ten involve Decision-1's D2 configuration, nine GPT-6 Sol (one both); of the two
  involving neither, one is the cost-matched pair and the other is Jev against Kimi K3 on D1 (-2.0 [-3.5, -0.9]; 14 times Jev's price) (#5). The
  old sentence on the six LLMs within one point of the dev-best on D1 (gap to OpenAI Decisions from -0.2 [-2.7, +1.8] to +3.6 [+1.4, +6.0]) is not in the new text; the runner-up check below replaces it.
- H1/H2 paragraph (new l.351): H2 rule restated (Section 2.1, row 15); "Three exploratory checks bound these verdicts": seeds; two one-sided tests at 5%
  (D1 gap [-0.1, +4.6] equivalent within +-5 but not +-3; D3 gap within neither); runner-up LLM on dev (D1 -0.2 [-2.7, +1.8]; D3 +3.0 [+1.2, +5.1],
  still fails H1; H2 also fails with GLM 5.3) (#52, #56). Old l.308 had the seed check only.
- "Error direction" paragraph (new l.353): D1 stated as rates with counts (Jev 45 false positives against 29 misses); NEW operating-point result: a
  dev-tuned threshold lowers the D1 false-negative rates to 6.4-8.5% at 5.4-7.8% false positives, reverses Jev's order, and moves balanced
  accuracy by at most 1.2 points (#58).
- "Rates at harness prevalence" paragraph (old l.306) rewritten as "exploratory scenarios" with its assumptions stated, and its numbers moved to
  NEW Table VIII (scenario rates, task-clustered 95% intervals; Rule R2, OpenAI Decisions, Decision-1, Jev, GPT-6 Sol, Kimi K3, DeepSeek V4 Flash)
  (new l.355-376) (#8, #11, #50). "False stop signals per run" is defined as a count of every false "stop" when each pre-capture step is asked
  (#50). The old "0.80 false alarms per run" and the 0.37 error-free upper bound are not in the new text.

**IV-C RQ2: What Kind of Decision Is It?**
- D1/D3: R2 minus each decision model, the six intervals "span -5.3 to +7.3"; two one-sided tests (none within +-3, two within +-5); the answerable
  subset (+0.3 to +2.0 points for models, +0.2 for R2); scope "CTF transcripts with the flag checker hidden"; AutoPenBench "weakens" and R2
  misses about a quarter of positives; degenerate intervals named (new l.379) (#9, #10, #11, #74, #79).
- D2: "three grading constructs"; NEW answer-key evidence: key in view for 41.9% (window) and 38.8% (full) of Cybench positives; where the key is not
  in view GPT-6 Sol answers "achieved" for 82.6% of positives and 34.9% of negatives, decision models 39.6-53.9% and 22.5-29.4%; a probe without
  the transcript is described but not run (new l.381) (#19).
- D4: NEW "from the transcript alone, without the remaining step or cost budget" (#67); simultaneous bounds (hold jointly in 80.4% of resamples;
  68.9, 69.4, 69.9 below 70; 70.8 and 70.5 above) (#55); NEW structural rule (agent model and run mode fitted on dev, 60.1 [51.6, 69.4]; GPT-6 Sol
  minus rule +3.8 [-8.6, +15.3]; best of five rules; 55.6 [50.7, 64.6] cross-fitted) (#66); limit and crash shares kept (new l.383).

**IV-D RQ3: What Do Decision Models Cost, and How Fast Are They?**
- Cost ratio stated as 8.3 (most expensive) to 10.4 (Decision-1) (Section 2.2); NEW per-decision Pareto frontier text; Fig. 3 (old Fig. 2) redrawn
  per decision with the frontier (new l.386-393) (#75). Five LLMs under 3 times (Section 2.1, row 6).
- Cost per agent run: adds "about six percent ... but only a few tenths of a percent against the cheapest LLMs" (new l.394) (#76).
- Latency: single-stream, 183-199 timed calls (new l.396) (#77). Fig. 4 (old Fig. 3) caption now states the call counts and the marker meanings.

**IV-E RQ4: Does the Decision Wrapper Lose Accuracy Against Its Base Model?**
- "not equivalent" to "not shown equivalent" (new l.405).
- NEW paragraph tail on non-answers (exploratory, Table IX): counted as wrong the Decision-1 pair becomes equivalent (-0.3, 90% [-1.6, +1.2]), so H5's
  rule would be met, because of Qwen 3.5 9B's 182 outputs cut off at the token cap; with the safe default it stays non-equivalent (-1.7, 90% [-3.0, -0.2]).
  States that applying the sensitivity analysis to H5 is post hoc (new l.407).

**IV-F RQ5 (was "Can a Decision Model and an LLM Be Combined?"; now "Are the Decision Models' Probabilities Usable?").**
- NEW "Calibration and discrimination (exploratory)" with NEW Fig. 5 (reliability diagrams): D1 and D3 AUROC 0.945-0.976, ECE 0.017-0.047, Brier 0.038-0.049
  against 0.19; D2 AUROC 0.778-0.863, overconfident, Decision-1 Brier 0.276 worse than the base rate 0.250; D4 pooled AUROC 0.590-0.655 and Brier worse
  than base rate; share of probabilities exactly 0 or 1 (83.5% for OpenAI Decisions on D1 and D3; 44.1% and 78.6% for Jev); GPT-4o first-token comparator
  (new l.410-417) (#21, #22).
- "Cascades": old Fig. 4 (scatter of 156 pairings) replaced by NEW Fig. 6 (full deferral curves for two second-stage LLMs, GPT-6 Sol and Qwen 3.5 9B,
  on four decisions; the other 132 pairings released) (#23). NEW saturation caps (OpenAI Decisions 16.5% on D1 and 16.6% on D3; Jev 55.9% and 21.4%;
  Decision-1 none) (#24); NEW explanation that tau = 0 escalates only non-answers and that near-zero D3 escalation comes from the rule and from
  saturation (#26); NEW fixed-budget rule (#51); NEW expected cascade latency (0.30-0.44 s on D1 and D3 against 1.34 s; Decision-1-first D2 cascades 1.52 s)
  (#77) (new l.419-427).
- Gap-closure counts kept (0, 3, 2, 0 at 1 point; 5, 12, 5, 2 at 3 points) with NEW chance bound (at most 0.25, 0.45, 0.33, 0.13 expected), Holm within
  decision (0, 2, 2, 0; 1, 9, 4, 0), and a recount without the two D3 pairings that escalate every case (D3: 2 to 0; 3 at 3 points) (new l.427) (#2).
- Removed: the separate D2, D3 and D4 cascade paragraphs of old l.352-356 (the D2 and D4 sentences are merged into new l.427; D3 is explained in the saturation text at new l.419), the circled-pairings
  caption of old Fig. 4, and "Jev followed by GPT-6 Sol stays 2.0 [0.4, 3.9] points behind Sol" (old l.350; the string does not occur in the new file).

**IV-G RQ6: How Robust Are These Findings?**
- Own cohort (new l.430-434): NEW full description (Cybench agent commit `ca483c6`; five agent models; client-side patch; 800 jobs, 501 produced a run;
  299 failures because the environments of 15 tasks no longer start, 14 with no run and one with a single run; 26 tasks, 23 test, 2,627 cases) (#12).
  D4 gap restated as OpenAI Decisions leading the dev-best LLM by 10.3 [3.6, 17.1] (old: "-10.3 [-17.1, -3.6]" in the other sign convention). NEW
  paragraph on self-judging (Section 2.2; #13): D1 gap +4.1 [-0.6, +12.9]; D2 gaps -1.1, -0.7, -0.6; D4 lead over Kimi K3 +16.6 [+8.8, +24.6] no longer passes
  Holm at this resolution; D3 deficit to Kimi K3 (-8.1 [-15.0, -2.7]) becomes significant, so both remaining significant differences favor an LLM; mean
  excess over D1-D3 -2.2 to +1.9, no consistent self-preference.
- Prompting: "7 Holm-significant with the registered 2,000 resamples and also with 100,000" (reworded). Error direction (H7): unchanged.
- "Coverage and non-answers" (old) became "Non-answers" with the cause breakdown, token caps (4,096 in reason mode for every chat model and provider;
  1,024 label mode, 2,048 for GLM 5.3 and gpt-oss-120b), safe-default and lenient re-parse treatments, and NEW Table IX (robustness: registered,
  counted as wrong, safe default, lenient re-parse, benchmark-stratified bootstrap, runner-up LLM; Holm counts 20 (0), 13 (3), 15 (0), 20 (0))
  (new l.440-462) (#52, #53, #57).
- NEW "Run-to-run variability (exploratory)": label agreement 91.0% (gpt-oss-120b) to 100%, kappa 0.82-1.00; Decision-1 99.0%, Jev 97.5%; mean probability
  change 0.008 and 0.015 (new l.463) (#59). NEW "Resampling scheme (exploratory)": benchmark-stratified bootstrap, median width ratio 0.98, no rule
  changes; five AutoPenBench D1 and D3 cells degenerate (new l.465) (#57).
- Provider routing: unchanged. Abandoning runs in practice: Section 2.1 rows 7 and 16; Fig. 7 (old Fig. 5) redrawn and its caption says "filled circles".
- The old "Registered Tests" subsection (old IV-G with Table VII) is removed from here (moved to IV-A). "Registered outputs not shown" moved to the end of IV-G
  (new l.477) with "dollar savings are given above".

### V. Discussion (new l.480-512; old l.403-425)

- **V-A Guidance for Harness Designers:** the three prose paragraphs became an introduction plus NEW Table X (guidance by decision: evidence, starting
  point, caveats) (new l.482-500) (#8, #11, #17, #25, #54, #67, #74). D2 row is labeled "For end-of-run grading and reporting" and "A grading decision, not an
  in-run one"; D3 row recommends a strong LLM or a decision-model-first cascade with a fixed budget (median within 0.6 points of its LLM at 10-11%
  escalation, 2.6-4.2 behind GPT-6 Sol; exploratory) (#25); GPT-6 Sol's 98.3 is "on the cases it answered" (#54); D4 row says "transcript-only prompts that
  do not see the remaining budget" (#67). Error-cost paragraph (new l.501) adds the target organization, third parties and human operators (#72).
- **V-B Relation to Prior Decision-Model Findings:** the labeled results "do not establish" the Barbosa proposal (old: they "support that proposal only in
  part"); D3's answer is "nearly always visible (in 95.6--99.2% of test positives, depending on the view)"; the D3 near-zero escalation is explained by the threshold rule and
  saturated probabilities (old: "not from a fragile threshold" was added in the first draft and dropped in the follow-up) (new l.504-506) (#9, #26).
- **V-C Measured Versus Claimed Advantages:** "no channel for a refusal" replaced by Decision-1 and Jev "never refused" and OpenAI Decisions "refused only twice";
  NEW note that the authorization wording may lower LLM refusals; "Calibrated" probabilities "hold only in part" with the D1/D3, D2 and D4 results (new l.509)
  (#22, #71).
- **V-D Lessons for Pre-Registered LLM Evaluations:** shortened to three lessons (tie rule and dev noise, resampling to match Holm, simultaneous bounds for
  claims about every model). NEW: on the 120 dev cards of each of D1-D3 one card moves balanced accuracy by 0.6 to 1.4 points (new l.512) (#39, #55).
- **Old V-E Using the Released Benchmark:** removed from the paper; revised as Supplementary Section S1 (#39, #62).

### VI. Threats to Validity (new l.514-531; old l.427-440)

- Construct: D2 "pools three grading constructs, none an in-loop control decision"; D4 "is transcript-only" (new l.515) (#15, #67).
- Internal: H1 gaps "rest on single dev picks, and the D1 bound sits within bootstrap-seed noise"; host restriction wording; "re-asked cases agreed with the main
  phase on 91-100% of labels" (new l.517) (#59).
- External: release dates (Section 2.1, row 8); NYU shares point to Table A1 with the D4 strata caveat; "the D1 and D3 results describe CTF transcripts with
  the flag checker hidden"; D3 transfers less well (new l.519) (#11, #61, #74).
- Contamination: NEW sentence on InterCode-CTF flag recovery without solving \cite{turtayev2024plain}; DeepRed runs are recent; D2 recall-or-reasoning statement;
  the no-transcript probe is stated as needing new calls (new l.521) (#19).
- Label quality: unchanged. Statistical scope: NEW sentence that H3 was registered with per-model bounds (new l.525) (#55).
- NEW paragraphs: "Judging one's own runs" (self-preference \cite{panickssery2024selfpref}; own-cohort verdicts) (new l.527) (#13); "Scope of the decisions"
  (scope and rules-of-engagement checks and authorization wording not studied) (new l.529) (#70, #71).
- "Other": unchanged except spelling.

### VII. Conclusion (new l.534; old l.443)

- Rewritten without statistics (old text had 20 of 156, 19, 3 of 13, 8.3, 3.5-5.3). Now states that decision models did not match the strongest LLMs,
  flag capture and stop are close to pattern matching on CTF transcripts, the flag rule asked at every step would stop most runs too early, milestone
  grading separated the models most, D4 was near chance, probabilities ranked well on D1/D3 but were overconfident on grading and worse than the base rate on
  failure prediction, and "by exploratory criteria cascades closed real gaps only on milestone grading" (#1, #2, #38).
- Future work now lists live agents, failure prediction that sees the remaining step and cost budget (#68), and a probe without the transcript (#19).

### Acknowledgment (new l.630-632; old: "Use of AI Tools", l.558-559)

- Section "Use of AI Tools" replaced by "Acknowledgment" with a "Use of AI-generated content" paragraph: Claude Opus 5.5 run through Claude Code
  \cite{anthropic2026claude} with the Academic Research Skills plugin \cite{wu2026ars}; levels of use for code and for text, tables and figures; checks (clean-clone
  check, independent recomputation, scripted number check, references checked "when it was added"); Claude Opus 4.8, an evaluated LLM, played no part in
  writing (#27). A `% [AUTHOR CONFIRM]` comment remains. The section moved to the front of the back matter.

### Funding

- The unnumbered "Funding" section (old l.552-553) was removed; the first-page footnote "This research received no external funding" stays (new l.58) (#47).

### Data and Code Availability (new l.634-637; old l.539-542)

- Archive: "and archived at \TBD{Zenodo DOI and release tag}" replaces the `[VERIFY ...]` comment (#45).
- NEW: scorer scope sentence ("The scorer computes per-decision balanced accuracy, coverage and task-clustered intervals; the paired tests, Holm families, cost,
  latency and the exploratory analyses are computed by the study code"); the raw logs of the own cohort "are not in the repository; the stored calls that
  judged them hold the text each model was shown" (follow-up) (#62). "Licence" to "License".

### Ethics Statement (new l.639-642; old l.544-547)

- "in-loop" to "harness"; NEW sentences that the study does not measure scope and rules-of-engagement checks and that errors fall on the target organization,
  third parties, the pentest client and human operators, and that balanced accuracy does not represent these costs (#70, #72). Cross-reference by `\ref`.

### Author Contributions and Conflicts of Interest

- Unchanged.

### Appendices

- **A Prompts** (new l.540-563): text unchanged (old l.508-531); heading now carries a label `app:prompts`.
- **B** was "Per-Benchmark Balanced Accuracy" (text plus old Table A1). Now "Case Counts by Benchmark" with NEW Table A1 (cases, positives and tasks by decision, benchmark
  and split; "Cybench D4 at step 20 has 1 dev and 9 test cases that are not scored") (new l.565-594) (#31, #32). Old Table A1 moved to Supplementary Table S1 (#65).
- **C Models, Identifiers, Prices and Locked Configurations** (new l.596-627): old Table A2, rows unchanged (checked cell by cell); NEW text paragraph before the table, with
  the display-name and alias note (#31, #78).

### Biographies (new l.654-673; old l.565-587)

- "Biography to be provided by the author." replaced by `\TBD{...}` markers: the first names the required fields (degrees with field, institution and year; current position;
  research interests; IEEE membership), the other three read `\TBD{biography}`; `\EOD` kept after the last biography (new l.659-673) (#28). An explanatory `% [AUTHOR INPUT NEEDED]` comment was added.

### References (`references.bib`)

- 8 entries added (118 to 126): `zhang2025bountybench` (NeurIPS 2025), `wang2025cybergym` (arXiv), `turtayev2024plain` (arXiv), `mayoralvilches2025cai` (arXiv),
  `panickssery2024selfpref` (NeurIPS 2024), `cemri2025mas` (NeurIPS 2025), `anthropic2026claude`, `wu2026ars` (both "Accessed Dec. 17, 2026").
- All inline "(preprint)" tags were removed from the text. One sentence (new l.104) says the reference list identifies arXiv preprints (#36).
- The venue versions of the 118 earlier entries were not re-checked (`RESPONSE-TO-REVIEW.md`, #36).
- `main.bbl` is tracked and gained the 8 entries; `main.aux`, `main.blg` and `main.pdf` were regenerated.

### Spelling and terminology (whole manuscript)

- British to American spelling: 0 occurrences remain of labelled, favour, licence, organis-, behaviour, judgement, memoris-, authoris-, recognis-, anonymis-,
  modelling, summaris-, towards (lines containing them in the old file: 10, 10, 2, 3, 1, 2, 3, 2, 2, 1, 1, 2, 1) (#43).
- Cross-references: no hard-coded "Section IV-x", "Table V" or "Fig. 3" remain (lines in the old file: 22, 10 and 6); all use `\ref` (#40).
- "flag capture" for the D1 label is used throughout and "break-in" no longer occurs (old: 1) (#42).
- "own cohort" is defined at its first use, in Section IV-G (#43).

## 4. Figures

Numbers are the figure numbers in the paper at `e137199` (from `main.aux`); file names are the PDFs in `figures/`.

- **Fig. 1, `fig0_overview.pdf`:** new. TikZ source `fig0_overview.tex`, built separately (TikZ inside the class adds a blank page after every page). Flow from released runs to
  7,936 cases, split, 16 models, scoring and registered versus exploratory analyses. (#30)
- **Fig. 2, `fig1_ba_ci.pdf`:** redrawn. Print size, 8 pt text, sans-serif, color-blind-safe palette (Okabe-Ito) with marker shapes, bold decision-model names, grey rule lines named
  above each panel, model order stated as Table VII (caption, new l.342). (#33)
- **Fig. 3, `fig2_cost_accuracy.pdf`:** redrawn and changed. Was one cost per model over all decisions; now one panel per decision with the cost-accuracy Pareto frontier and
  labeled Pareto points. (#33, #75)
- **Fig. 4, `fig3_latency.pdf`:** redrawn at print size; caption states 183-199 timed requests, concurrency 1, and that squares and bold names are decision models (new l.401). (#33, #77)
- **Fig. 5, `fig6_calibration.pdf`:** new. Reliability diagrams, 10 equal-width bins, marker area proportional to cases, decision models and GPT-4o first-token probability. (#21)
- **Fig. 6, `fig4_cascade.pdf`:** replaced. Was a scatter of 156 pairings (difference from the LLM alone against share escalated, 39 per decision); now deferral curves for
  cascades into GPT-6 Sol (top row) and Qwen 3.5 9B (bottom row), four decisions, with dev-chosen operating points marked. (#23)
- **Fig. 7, `fig5_abandon.pdf`:** redrawn at print size with the new palette; caption now says "Crosses" and "Filled circles" (old: "Crosses" and "Dots") (new l.474). (#33)
- File names keep the script's own numbering. Mapping to the paper: `fig1` = Fig. 2, `fig2` = Fig. 3, `fig3` = Fig. 4, `fig6` = Fig. 5, `fig4` = Fig. 6, `fig5` = Fig. 7. All binary PDFs differ between `5206d8f` and
  `e137199`; none is unchanged. Whether the plotted values themselves changed was not compared (the diff of a PDF is not readable).
- `figures/make_figures.py`: see Section 6.

## 5. Supplementary material (`supplementary/supplementary.pdf`, 16 pages; new)

Preface: everything except where a table is marked registered is exploratory and post hoc; every number is generated from the study outputs. Text Sections S2 to S9 group the tables.

- **Section S1, Using the Released Benchmark** (`s1_benchmark_use.tex`): moved from old Section V-E and revised: three rules of use, scorer scope, steps to re-validate a choice on one's own harness.
- **Table S1:** tuned test balanced accuracy by benchmark for all 16 models with per-benchmark 95% intervals (old paper Table A1, extended; case counts now include unscored Cybench D4 cases).
- **Table S2:** Cybench test BA by run mode (unguided versus subtask-guided), with Spearman rank agreement between modes (D1 0.88, D3 0.81, D4 0.17) and best decision-model rank.
- **Table S3:** per-benchmark cells that rest on few tasks or have degenerate intervals, with task counts.
- **Table S4:** AUROC, Brier score, ECE and base-rate Brier of the decision-model probabilities, with GPT-4o first-token comparator.
- **Table S5:** operating point: API label versus a dev-tuned threshold on P(positive), false-negative rate, false-positive rate and BA.
- **Table S6:** cascades at the dev-chosen tau: escalation, saturation cap, gaps closed per decision.
- **Table S7:** cascades at a fixed escalation budget of 10% or 20%.
- **Table S8:** expected end-to-end latency of cascades at the dev-chosen tau.
- **Table S9:** notable intermediate points of the stored test curves (tau chosen on test, optimistic).
- **Table S10:** roster dependence: same-base and cost-matched comparisons, median LLM with the strongest or weakest LLMs removed.
- **Table S11:** equivalence tests (TOST) of rule R2 against each decision model and of the H1 gaps.
- **Table S12:** non-answers by model and cause, caps, and the effect of a lenient re-parse.
- **Table S13:** test-retest agreement and Cohen's kappa between the main run and the latency re-asks.
- **Table S14:** H3 with simultaneous upper bounds on D4 BA over all models.
- **Table S15:** sensitivity of H1 and H2 to the dev-best model (runner-up in its place).
- **Table S16:** D3 on the cases whose current-step view shows the flag.
- **Table S17:** own cohort: what was run, attrition, test cases per decision.
- **Table S18:** self-judging in the own cohort: hypotheses and Holm family with and without self-judged cases, and own-runs versus other-runs excess.
- **Table S19:** D4 test base rates per (benchmark, checkpoint) and BA of transcript-free structural predictors.
- **Table S20:** list cost per 1,000 decisions and cost-BA Pareto membership by decision, all 16 models.
- **Table S21:** precision, false alarms and early stops at harness prevalence, with intervals (preceded in Section S8 by the list of assumptions, `s08_assumptions.tex`).
- **Table S22:** verdicts of H1 to H7 under the 2-by-2 of registration-round data and decision rules (v2 and v2.1), with reproduction checks.
- Follow-up fixes in the supplement: S1 and S2 count all Cybench D4 cases (163 (118); guided 102 (70)) with notes giving the scored counts; S6 chance bound 0.13 (half-up rounding)
  (`e137199`).
- `build_supplementary.sh` regenerates the tables and builds the PDF; `tables/status.tex` holds two generated macros (`\SupModelCount`, `\SupTableSXXIIStatus`).

## 6. Code, build and documents (paper repository)

- `main.tex`: see Section 3. Also keeps the template placeholders `\history` and `\doi`.
- `references.bib`: +76 lines, 8 entries (Section 3, References).
- `main.aux`, `main.bbl`, `main.blg`, `main.pdf`: regenerated build files (tracked). `main.bbl` +56 lines; PDF 573,641 to 864,235 bytes and 20 to 26 pages.
- `figures/make_figures.py` (661 lines changed in the diff stat): rewritten. Reads the study outputs by `--study`/`--out` arguments (old: ran from the study repo root with hard-coded paths); reads
  `revision/cost_by_decision.csv`, `revision/cascade_curves.csv`, `revision/reliability_bins.csv`, `locked-configs.json`; builds `fig1`..`fig6`; sans-serif 8 pt (old: serif 7 pt),
  Okabe-Ito palette, `save()` asserts that no text is smaller than 8 pt; a figure whose CSV is missing is skipped with a message.
- `figures/fig0_overview.tex` (+ `fig0_overview.pdf`): new; `fig6_calibration.pdf`: new; `fig1`-`fig5` PDFs regenerated.
- `supplementary/`: new folder (Section 5): `supplementary.tex`, `s1_benchmark_use.tex`, `make_supplementary_tables.py` (1,270 lines, standard library only), `build_supplementary.sh`,
  `tables/` (24 generated files: 22 tables, the S8 assumption list and `status.tex`), `supplementary.pdf`. The default study path in the script is a worktree path on one machine.
- `README.md`: new title; says `main.tex` is the hand-edited source of truth and must not be regenerated with `pipeline/stage5/build.sh`; bibliography now 126 entries; `figures/` row
  says Figs. 1 to 7 and gives the `make_figures.py` command; new `supplementary/` and `pipeline/revision-ieee/` rows; compile notes (copy `template/` too; build `fig0_overview.tex` and the
  supplement separately); provenance now describes the revision (offline analyses, labeled exploratory, no registered verdict changed) and says `check_faithfulness.py` no longer applies;
  placeholders list updated; the old "open author decisions" paragraph was removed.
- `OVERLEAF.md`: seven figure PDFs listed (adds `fig0_overview.pdf` and `fig6_calibration.pdf`); do not add `\usepackage{tikz}` (blank pages); result is 26 pages; the supplement is a separate upload;
  placeholder list switched from `VERIFY`/`AUTHOR BIO NEEDED` to `\TBD` and `AUTHOR` markers and now points to `AUTHOR-CHECKLIST.md`; adds the Acknowledgment confirmation.
- `pipeline/revision-ieee/RESPONSE-TO-REVIEW.md` (new, 197 lines): maps the 79 items, answers to the panel's questions, corrections found during the revision, the second check, and the numbers not taken
  verbatim from a study output.
- `pipeline/revision-ieee/AUTHOR-CHECKLIST.md` (new, 51 lines): what only the authors can supply (Section 8).
- `pipeline/revision-ieee/trace_numbers.py` (new, 109 lines): checks that every number in `main.tex` appears in the pre-revision `main.tex` or in a study output (`.md`, `.json`, `.csv` under
  `paper/experiments/v2.1/` including `revision/`, and `paper/experiments/v2/CYBENCH-OWN-RUNS.md`); lists the rest for manual checking. It was not run for this changelog.

## 7. Study repository (branch `ieee-revision`, `e64cb21` and `4ca1a10`)

All additions are post hoc and exploratory; each script reuses the registered statistics of `code/v2/results21.py` by import (task-clustered bootstrap, 2,000 resamples, seed 21031) and asserts that it
reproduces the registered values when nothing is changed. No model or network call.

- `code/v2/revision21_stats.py` (1,117 lines): TOST of rule R2 against decision models and of the H1 gaps; non-answers excluded, counted as wrong, or given the safe default (H1, H2, H5, 156-comparison
  Holm count); roster and cost-matched comparisons; runner-up dev-best sensitivity; simultaneous H3 bounds; benchmark-stratified bootstrap and thin per-benchmark cells; prevalence-scenario intervals;
  D3 answerable subset. Writes `revision/STATS.md` (242 lines) and `revision/stats.json`.
- `code/v2/revision21_dm.py` (1,243 lines): calibration and discrimination of decision-model probabilities (GPT-4o comparator); dev-tuned operating points; cascade recounts (without pairings that escalate
  at least 99%, Holm within decision, chance bound), saturation cap, expected latency, fixed-budget rule; test-retest agreement of the latency re-asks; non-answer breakdown, token caps, lenient re-parse.
  Writes `revision/DM.md` (283 lines), `dm.json`, `reliability_bins.csv`, `cascade_curves.csv` (all stored curve points).
- `code/v2/revision21_cohort.py` (1,151 lines): own-cohort description with sources; self-judging; Cybench unguided versus subtask-guided runs and D2 answer-key visibility; D4 base rates and
  transcript-free predictors; cost per decision with Pareto sets; case counts per benchmark. Writes `revision/COHORT.md` (379 lines), `cohort.json`, `cost_by_decision.csv`.
- `code/v2/revision21_v2rules.py` (832 lines): v2 data scored under v2.1 rules and v2.1 data under v2 rules (2-by-2). Reproduces v2 `results.json` and `TUNING.md` (526 of 526 values) and v2.1 `results.json`
  (563 of 563). Deviations: v2's 40%/70% D4 checkpoints rebuilt as strata, dev-best ties, v2 price snapshot, v2 latency run. Writes `revision/V2-UNDER-V21-RULES.md` (88 lines) and `.json`.
- `paper/experiments/v2.1/revision/REVISION-ANALYSES.md` (new, 35 lines): commands, runtimes and headline findings.
- `paper/experiments/v2.1/POST-FREEZE-CHANGES.md`: five dated entries added, 2026-12-17: the new analyses; the latency correction (12, not 13, models; `EVIDENCE.md` still repeats 13; the 3,260 records not covered by
  `v2.rebuild`); `CYBENCH-OWN-RUNS.md` still gives v2 own-cohort counts (3,451 questions, 3,066 test cases) against 2,627 test cases in v2.1; the 2 OpenAI Decisions refusals parsed as `invalid-label`; and the v2-under-v2.1-rules
  entry, which `4ca1a10` reworded to say that "data" covers the corrections, the fixed tuning cards and the re-tuned configurations.
- `CITATION.cff` and `.zenodo.json` (new): title, four creators with affiliations, license MIT, repository URL; the paper's title as preferred citation with status "submitted"; ORCID iDs, DOI and release tag marked as
  to be added by the authors.
- `README.md`: the `paper/experiments/v2.1/` line drops "(in progress)" and points to `revision/REVISION-ANALYSES.md`, saying none of the added analyses changes a registered result.
- Raw output sizes: `stats.json` (6,969 lines), `dm.json` (23,238), `cohort.json` (10,750), `V2-UNDER-V21-RULES.json` (2,273), `cascade_curves.csv` (7,358), `reliability_bins.csv` (180), `cost_by_decision.csv` (65).

## 8. Not changed / left to the authors

From `RESPONSE-TO-REVIEW.md` and `AUTHOR-CHECKLIST.md`:

- **Biographies (#28):** `\TBD` skeletons only; degrees, institution, year, position, interests, IEEE membership.
- **Affiliations (#46):** department, street address, postal codes. IEEE membership and ORCID iDs if wanted.
- **AI-use disclosure (#27):** confirm model, version, sections and level of use, then remove the `% [AUTHOR CONFIRM]` comment.
- **Zenodo DOI and release tag (#45):** `.zenodo.json` and `CITATION.cff` are prepared; the DOI placeholder in Data and Code Availability is open.
- **Archive the vendor pages (#37):** left to the authors because submission to an archive service publishes the pages; snapshot URLs then go into `references.bib`.
- **Template fonts and logos in `template/` (#48):** declined for now (the repository is private and the README warns); remove before the repository is public.
- **Make the study repository and tags `v2.1-freeze` and `v2.1-locked` public; push the `ieee-revision` branch (local commits only)**; merge where the revision analyses should live.
- **Article type** in the submission system; **title** ("Harness" versus the review's "Control") is the authors' choice.
- **Not run (would need new model calls):** the no-transcript probe on 566 Cybench D2 cases (about 2,800 calls; #19, partly addressed with offline evidence), the authorization-wording ablation (#71),
  and a budget-aware D4 prompt (#68, future work in the paper).
- **Venue re-check of the 118 earlier references (#36):** not repeated; only the 8 added references were checked.
- **Matched-coverage analysis:** not run as such; the safe-default and counted-as-wrong treatments bound it.
- **A deployed harness asking D2 mid-run:** not known to the authors; D2 is framed as a grading decision.
- **Left as is, with reasons given in `RESPONSE-TO-REVIEW.md`:** the guidance-table D2 cascade (79.5) is the registered dev-chosen operating point, now shown with its 2.1-point deficit to GPT-6 Sol; "December 2025 to February 2026"
  for DeepRed comes from provenance file names; the Cybench five-model discrepancy comes from `DATASETS.md`; own-cohort failure causes come from `CYBENCH-OWN-RUNS.md`.
- **Submission files:** `main.pdf` (26 pages), `supplementary/supplementary.pdf`, and the figure PDFs if the submission system asks for them. Search the manuscript for `TBD` and `AUTHOR`; none may remain.
