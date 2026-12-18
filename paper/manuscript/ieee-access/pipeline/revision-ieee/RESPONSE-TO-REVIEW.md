# Response to the IEEE Access readiness review (17 December 2026)

Review: five-seat simulated panel, verdict Major Revision, 79 items (28 required, 51 suggested).
The review letter is in the artifacts folder (`review-2026-12-17/panel/AUTHOR-LETTER.md`).

How the revision was done:

- `main.tex` is now the source of truth and was edited by hand (the Stage 5 converter is retired).
- **No model was called.** New analyses were run offline from the stored records in the study repository
  (branch `ieee-revision`): `code/v2/revision21_{stats,dm,cohort,v2rules}.py` write
  `paper/experiments/v2.1/revision/`. Each reuses the registered statistics by import and reproduces the
  registered values exactly when nothing is changed. All of them are post hoc, labeled exploratory in the
  paper, and logged in `POST-FREEZE-CHANGES.md`. **No registered verdict changed.**
- Every number in `main.tex` was traced (`trace_numbers.py`) to the pre-revision paper (Stage 4.5 integrity
  PASS) or to a study output; the numbers that come from elsewhere or from a stated computation are listed at the end.
- Section, table and figure names below refer to the revised paper.

Status: **Done**, **Partly** (what is missing is said), **Author** (needs facts only the authors have),
**Declined** (with the reason).

## Required changes (1–28)

| # | Item | Status | What changed and where |
|---|---|---|---|
| 1 | Lead with durable findings; product comparison as dated case study | Done | §I contributions reordered: benchmark, taxonomy, D4 failure prediction, probability evaluation, then "a dated case study". Abstract opens with the harness decisions and ends with the release. |
| 2 | Cascades exploratory; chance; multiplicity; recount without escalate-everything pairings | Done | §IV-F (RQ5) separates what was registered (the dev-chosen operating points and the whole curves, a secondary analysis without a hypothesis) from what is exploratory (saturation caps, gap-closure counts, fixed-budget rule), and gives the chance bound (≤0.25/0.45/0.33/0.13 closures expected on D1–D4), Holm within decision (0/2/2/0 at 1 point; 1/9/4/0 at 3), and the recount without ≥99%-escalation pairings (D3: 2 → 0). Cascades are out of the abstract; the conclusion says the closures are judged by exploratory criteria. Supplementary Table S6. |
| 3 | Scope "pre-registered" in abstract or title | Done | Abstract: "frozen before this round's model calls, though an exploratory round had used the same test tasks". §III-E "Scope of the registration". The title keeps "A Pre-Registered Evaluation"; the abstract carries the qualification. |
| 4 | Three registration facts | Done | §III-E "Scope of the registration", points (i)–(iv): thresholds from v2 (6 Dec 2026, before any v2 test call); v2.1 split = v2 split minus corrected exclusions; interval rules written after v2 results; tie rule and number of dev cards (120 per decision) from v2, the cards themselves fixed in v2.1 (v2 redrew them in each phase). |
| 5 | Roster dependence: same-base and cost-matched first | Done | §I results paragraph; §IV-B "Dependence on the roster": removing the two strongest LLMs lowers the median LLM by 0.1–0.7 points and removing the two weakest raises it by at most 0.9; same-base differences; cost-matched (≤3× price) differences −6.5 to +4.2 on D1/D3/D4, one Holm-significant; of the 20 Holm-significant differences, 9 involve GPT-6 Sol, 10 the Decision-1 D2 cell, 2 neither. Supplementary Table S10. |
| 6 | Open §IV with the verdicts | Done | §IV-A "Registered Verdicts" with the verdicts table first; RQ subsections follow. |
| 7 | Introduce RQ1–RQ6 in §I | Done | §I paragraph introducing the six RQs, written after the results and adding no tests. |
| 8 | Number lists into tables; guidance as a table | Done | New tables: prevalence scenarios, robustness (sensitivity), guidance by decision; 22 supplementary tables generated from JSON. |
| 9 | TOST instead of "comparable" | Done | §IV-C: R2 vs each decision model, none equivalent within ±3, two within ±5; the six 95% intervals span −5.3 to +7.3. "Comparable" is gone (grep: 0). §V-B no longer reads non-significance as partial support. Also corrected: "−5.3 to +6.6" was the widest single interval, not the range. |
| 10 | Drop "Where the flag is visible" | Done | Abstract rewritten; §IV-C states the rule reads unclipped text over all test cases. |
| 11 | D1/D3 pattern matching only on the sampled design; prevalence next to BA | Done | Threats (external validity) keeps D3 out of the transferable list; §IV-B prevalence scenarios with Table "scenario rates"; guidance table. |
| 12 | Describe the own cohort | Done | §IV-G: agent and commit, five models, patch, limits, 800 jobs, 501 runs, 15 tasks whose environments no longer start (14 with no run, one with a single run), 26 tasks (23 test), 2,627 cases. Supplementary Table S17. |
| 13 | Self-judging in the own cohort | Done | §IV-G: none of the four recomputed own-cohort verdicts (H1–H3, H5) changes; the two Holm-significant comparisons become two favoring an LLM; no consistent self-preference (mean excess over D1–D3 −2.2 to +1.9). Threats paragraph updated. Supplementary Table S18. |
| 14 | Say exactly what held on the own cohort | Done | Abstract: "On newer agents' runs, language models led clearly only on stopping." §IV-G gives each decision, the Holm count, and H3/H5/H6. |
| 15 | Rescope D2 as grading | Done | Title ("Harness Decisions"), §I (three in-run decisions, D2 a grading decision), Table II ("milestone (grading)"), contribution 2, Threats. |
| 16 | D2 timing; Cybench cases subtask-guided | Done | §III-A, Table II "Asked at" column, §III-B labels and modes. |
| 17 | D2 guidance as grading guidance | Done | Guidance table, D2 row ("for end-of-run grading and reporting"). |
| 18 | D2 by construct in the abstract | Partly | The pooled "2–12 points" lead is gone from the abstract; at 248 words (limit 250) it says that milestone grading separated the models most, mainly on Cybench. The by-construct results are in §IV-C and the guidance table. |
| 19 | Cybench D2 memorization: probe or qualify | Partly (qualified) | No new model calls were made, so the no-transcript probe (~2,800 calls) was not run. Added offline evidence: with the key not in view, GPT-6 Sol answers "achieved" for 82.6% of positives and 34.9% of negatives, the decision models 39.6–53.9% and 22.5–29.4% (consistent with recall or reasoning). Qualified in §IV-C, the guidance table and Threats (contamination). |
| 20 | How the decision-model label is derived | Done | §III-C: the API's choice, which was a highest-probability option in every answered test case (97 of 20,098 answers were ties). |
| 21 | Evaluate the probabilities | Done | §IV-F (RQ5) and Fig. "reliability diagrams"; AUROC, Brier vs base rate, ECE, extreme-probability shares, GPT-4o comparator in Supplementary Table S4. |
| 22 | Rewrite the "calibrated is a vendor claim" sentence | Done | §V-C: holds on D1/D3, overconfident on D2, worse than the base rate on D4. |
| 23 | Report deferral curves | Done | Cascade figure now shows full curves (two second-stage LLMs × four decisions); all 156 curves released (`cascade_curves.csv`); notable points in Table S9. |
| 24 | Saturation cap | Done | §IV-F: OpenAI Decisions ≤16.5%/16.6% on D1/D3, Jev 55.9%/21.4%, Decision-1 no cap. Table S6. |
| 25 | Revisit the D3 recommendation | Done | Guidance table, D3 row: strong LLM or a fixed-budget cascade (median within 0.6 points of its LLM at 10–11% escalation, but 2.6–4.2 behind GPT-6 Sol; exploratory). |
| 26 | Attribute D3 non-escalation to the τ rule and saturation | Done | §IV-F and §V-B. |
| 27 | AI-use disclosure in an Acknowledgment | Done (Author to confirm) | `\section*{Acknowledgment}` names Claude Opus 5.5 via Claude Code with the ARS plugin, both cited, with the level of use per section; Claude Opus 4.8 is a test subject. `% [AUTHOR CONFIRM]` left in place. |
| 28 | Biographies | Author | `\TBD` placeholders: the first lists the required fields, and a source comment gives them for all four; see AUTHOR-CHECKLIST.md. |

## Suggested changes (29–79)

| # | Item | Status | What changed and where |
|---|---|---|---|
| 29 | Title signalling benchmark/result | Done | "Commercial Decision Models Versus Large Language Models for the Harness Decisions of Offensive-Security Agents: A Pre-Registered Evaluation". Running head shortened to match. |
| 30 | Overview figure | Done | Fig. 1, `figures/fig0_overview.tex` (built separately: TikZ inside the class adds blank pages). |
| 31 | Appendix layout | Done | Appendix A (prompts), B (case counts, new Table A1), C (models, Table A2), each with text and its own label. |
| 32 | Appendix B cited for NYU shares | Done | Table A1 now gives the per-benchmark case counts; Threats cite it. |
| 33 | Figure fonts and names | Done | All data figures regenerated at print size with ≥8 pt text (the script refuses smaller), full model names, color-blind-safe palette with redundant markers. |
| 34 | Shorter abstract | Done | 248 words (limit 250), few numbers; exploratory results are labeled as such. |
| 35 | §II-G search log; "also in revision" | Done | Replaced by a short search-scope paragraph; phrase removed. |
| 36 | One preprint convention; venue versions | Partly | All "(preprint)" tags removed; one sentence says the reference list identifies arXiv preprints. Venue versions were checked for the 8 added references (3 are NeurIPS papers); a full venue re-check of the 118 earlier entries was not repeated. |
| 37 | Archive vendor pages | Author | Submitting pages to an archive service publishes them, so this is left to the authors (checklist). |
| 38 | Repeated headline numbers | Done | §I results paragraph reports no measured values (only the count of supported hypotheses and the thresholds the comparisons use); the conclusion is rewritten without numbers. |
| 39 | Shorten §V-D, move §V-E, trim §II | Done | §V-D shortened to three lessons; old §V-E is Supplementary Section S1; §II-E/F trimmed. |
| 40 | Soft cross-references | Done | Every section, table, figure and appendix reference uses `\ref`; 0 undefined references. |
| 41 | "the judges carry" | Done | §II-B. |
| 42 | "flag capture" throughout | Done | "break-in" appears nowhere (grep: 0). |
| 43 | American English; define own cohort | Done | Spelling pass (labeled, favor, memorized, judgment, behavior, license, toward…); "own cohort" defined at first use in §IV-G. |
| 44 | Spell out LLM in the title | Done | "Large Language Models" in the title. |
| 45 | Zenodo DOI | Author | `.zenodo.json` and `CITATION.cff` added to the study repository; DOI placeholder in Data and Code Availability. |
| 46 | Complete affiliations | Author | `\TBD` markers for department, street address and postal codes. |
| 47 | Funding stated twice | Done | Funding section removed; first-page footnote kept. |
| 48 | Template fonts out of a public repo | Declined for now | The paper repository is private and the README warns. Removing the fonts now would break the local build; remove them before making the repository public (checklist). |
| 49 | v2 verdicts under v2 and v2.1 rules | Done | `code/v2/revision21_v2rules.py` (reproduces 526/526 v2 and 563/563 v2.1 published values) → Supplementary Table S22, a full 2×2 of data × rules; summarized in §III-E: H1 fails under either change alone, H2 changed through the data change (corrections, fixed tuning cards and re-tuned configurations), H7 only through both; H3 would fail on v2 data under the v2.1 rule (70.7) and holds under the new D4 design. Deviations (v2's 40%/70% D4 checkpoints as strata, dev-best ties, v2 prices) are listed in the report. |
| 50 | Prevalence figures as scenarios with intervals | Done | §IV-B "Rates at harness prevalence (exploratory scenarios)", Table "scenario rates" with task-clustered intervals, assumptions listed (Supplementary S8, Table S21); "false stop signals per run" defined as a signal count. |
| 51 | Fixed-budget cascade rule | Done | §IV-F; Table S7. |
| 52 | Safe-default sensitivity | Done | Robustness table: H1 D3 7.0 [2.2, 12.4]; Holm 15 (0 favoring a decision model). |
| 53 | Non-answer breakdown; token cap | Done | §IV-G: 533 truncated, 167 empty, 121 invalid label, 213 refusals; 4,096-token cap in reason mode for every chat model and provider. Table S12. Correction found: OpenAI Decisions returned 2 refusals (previously "the decision models never refused"); §III-D and §V-C now say Decision-1 and Jev never returned a refusal and the OpenAI Decisions API returned two. |
| 54 | GPT-6 Sol D3 figure is over answered cases | Done | Guidance table. |
| 55 | Simultaneous H3 bounds | Done | §IV-C: registered bounds hold jointly in 80.4% of resamples; joint 95% bounds 68.9 (percentile) / 69.9 (studentized); 70.8 (studentized 97.5%) and 70.5 (Bonferroni) exceed 70. Verdict table note, Threats, §V-D lesson. Table S14. |
| 56 | Justify the margins | Done | §III-E "Margins". |
| 57 | Benchmark-stratified bootstrap; flag thin cells | Done | Robustness table (median width ratio 0.98, no rule changes); Tables S1/S3 flag thin and degenerate cells. |
| 58 | Operating-point qualifier | Done | §IV-B "Error direction" and §IV-F: dev-tuned thresholds move FNR/FPR, reverse Jev's D1 order, change BA by ≤1.2. Table S5. |
| 59 | Run-to-run variability | Done | §IV-G: 91.0–100% label agreement, κ 0.82–1.00; probability drift ≤0.015. Table S13. |
| 60 | 8,000-character budget choice | Done | §III-B corrections paragraph. |
| 61 | DeepRed dates | Done | Threats; abstract says 2024–2026 transcripts. |
| 62 | Narrow the scorer claim; bound the clean-clone claim | Done | Contribution 1, Data and Code Availability, Supplementary S1, §III-H (582,308 requests of the phases used; the other 3,260 records are the unused latency run and a 60-call rate-limit test). |
| 63 | Number and wording slips | Done | H2 change "at most 0.17 points"; Jev 24.2% is a kill rate, saving 15.7%; abstract 6,709 evaluated / 6,700 scored; the D2 tie went to the alphabetically later identifier. Also corrected: the first latency run lost 12 models, not 13. |
| 64 | Cybench run modes | Done | §III-B: per-mode test counts per decision; no subtask question appears in any D1/D3 state. |
| 65 | Table A1 split by Cybench mode | Done | Supplementary Table S2 (per-mode BA and rank correlations). |
| 66 | D4 structural baselines | Done | §IV-C: agent model × mode rule fitted on dev 60.1 [51.6, 69.4]. Table S19. |
| 67 | D4 transcript-only, budget-blind | Done | Abstract ("from the transcript alone"), §IV-C, Threats, guidance table. |
| 68 | Budget-aware D4 as future work | Done | Conclusion. |
| 69 | Missing related work | Done | Added and verified against the papers: plain-agent CTF baseline (turtayev2024plain), CAI, BountyBench, CyberGym, MAST failure taxonomy, self-preference in LLM judges. |
| 70 | Scope/RoE checks as unmeasured | Done | Threats "Scope of the decisions"; Ethics. |
| 71 | Refusal channel; authorization wording | Done | §III-D, §V-C (with the OpenAI Decisions correction from #53), Threats. |
| 72 | Omitted stakeholders | Done | §V-A error-cost paragraph; Ethics. |
| 73 | Cost-weighted ranking | Done | §IV-B: the cost-ratio (r) analysis is kept and labeled exploratory. |
| 74 | Scope D1/D3 to CTF with checker hidden; AutoPenBench next to pooled | Done | Abstract ("on these capture-the-flag transcripts"), §IV-C, guidance table, Threats. |
| 75 | Per-decision cost with Pareto frontier | Done | Cost figure redrawn per decision with the frontier; §IV-D. Table S20. |
| 76 | Comparator and scope of the agent-spend saving | Done | Abstract and §IV-D: about six percent against the median LLM, a few tenths of a percent against the cheapest LLMs, on the 923 priced NYU runs. |
| 77 | Expected cascade latency; single-stream | Done | §III-F, §IV-D, §IV-F; Table S8. |
| 78 | Aliases and display names | Done | §III-C and Appendix C. |
| 79 | D3 answerable subset | Done | §IV-C (+0.3 to +2.0 points); Table S16. |

## Questions for the authors

| Question | Answer |
|---|---|
| Article type | Left to the authors (checklist). The framing fits a regular research article. |
| The 3,260 records not rebuilt | The unused first latency run (3,200) and a 60-call Mistral rate-limit test; stated in §III-H. |
| v2 data under v2.1 rules | Supplementary Table S22. |
| Reason-mode token cap | 4,096 output tokens including reasoning, for every chat model on both providers; label mode 1,024 (2,048 for GLM 5.3 and gpt-oss-120b). |
| Dev-card prevalence; dev noise | Not drawn to match test prevalence: the 120 cards per decision hold 36 (D1), 60 (D2), 41 (D3) and 60 (D4) positives, against test prevalences of 25.4%, 51.4%, 25.3% and 69.7% (counted from `fixed-cards.json` and the instance labels). On D1–D3, one card moves dev balanced accuracy by 0.6–1.4 points (D4's dev score averages strata, so a card can weigh more), so the one-point tie and τ rules act within one or two cards; §V-D now says so. |
| Default prompts as the estimand | Suggested for a future registration (§V-D lesson: prefer the default unless a candidate beats it by more than dev noise); §IV-E reports H5 under the tuned and the all-default configurations. |
| Matched coverage | Not run as such. The safe-default and counted-as-wrong treatments (robustness table) bound it: 15 and 13 Holm-significant. |
| Holm without GPT-6 Sol and the Decision-1 D2 cell | 2 remain; 1 involves an LLM within 3× price (OpenAI Decisions vs DeepSeek V4 Flash on D3). |
| Cybench D2 "achieved" rate without the key in view | §IV-C; Table S2 notes. |
| Cybench modes; D1/D3 leakage | §III-B: counts per mode; no subtask question in any D1/D3 state; Table S2 gives rank correlations (D1 0.88, D3 0.81, D4 0.17). |
| Own-runs vs others' runs | §IV-G and Table S18. |
| Share of OpenAI Decisions probabilities at 0 or 1 | 83.5% on D1 and D3, exactly as returned by the API; the data cannot say whether the API rounds. |
| A deployed harness asking D2 mid-run | Not known to us; D2 is now framed as a grading decision. |

## Corrections found during the revision (not raised by the review)

- The first latency run lost all calls of **12** models to HTTP 402, not 13 (paper and deviations log corrected; EVIDENCE.md repeats the old figure).
- OpenAI Decisions returned **2 refusals** that the registered parser files as invalid labels; the old text said the decision models never refused.
- Counting non-answers as wrong would make the Decision-1 / Qwen 3.5 9B pair equivalent, which would meet **H5's rule**; this is now stated in §IV-E and the robustness table (the registered verdict stands).
- H3 is **at the bar** under simultaneous bounds (see #55).
- On the own cohort, the "one each way" Holm result **does not survive** removing self-judged cases (see #13).
- `CYBENCH-OWN-RUNS.md` in the study gives stale v2 own-cohort counts; the paper uses the v2.1 count (2,627).

## Second check: independent re-review and claim check (17 December 2026)

After the revision was committed (paper `1777570`), two read-only checks ran on it: a re-review against
the 79 items (Claude Opus 5.5, verdict **Minor Revision**: 63 resolved, 9 partly, 0 unresolved, 1 declined,
5 author items, #27 pending author confirmation) and a sentence-by-sentence claim check against the
study outputs by a model from another lab (GPT-6.3 Astra; 512 claims, all seven verdicts and every
table cell reproduced, 72 flags). Each flag was checked against its source before anything changed.
Fixed in the follow-up commit:

- **Registration status.** The pre-registration lists the cascade (dev-chosen τ and the whole curve),
  the abandonment controller and the own-cohort phase as registered secondary analyses. The paper and
  Fig. 1 had called them exploratory; now only the calibration, saturation, gap-closure, fixed-budget and
  other post hoc analyses are labeled exploratory (§III-G, §IV-F, contribution 4, Fig. 1, Fig. 6 caption).
- **Registration scope (iv).** The dev cards were not "those of v2": v2 redrew them in each phase, and
  v2.1 fixed them. "H2 changed through the data corrections" now says what "data" covers (also in the
  study's `POST-FREEZE-CHANGES.md`).
- **Equivalence from non-significance removed.** "Level" (Decision-1 vs Qwen 3.5 9B on D3/D4) is now
  the two intervals; "structure without the transcript does about as well" now says "could not be
  distinguished" and reports that the rule is the best of five dev-fitted rules and scores 55.6 when
  cross-fitted; "not equivalent" is now "not shown equivalent".
- **H3 multiplicity.** The verdict survives three of the five simultaneous bounds (calibrated 95% and
  97.5%, studentized 95%), not "only the percentile-based" ones.
- **Numbers corrected.** Cost-matched LLMs per cell 2–5 (not 3–5); five LLMs (adding Qwen 3.5 9B) cost
  under 3× the dearest decision model; R2's answerable-subset gain 0.2 (outside the models' 0.3–2.0);
  chance bound for D4 0.13 (0.125 rounded half up; also Supplementary Table S6); Decision-1's mean
  probability change 0.008 (0.0085 at four decimals); fixed-budget cascade: median escalation 10.8–16.5%
  on D1 and 10.0–11.3% on D3, 2.6–4.2 points behind GPT-6 Sol on D3, Decision-1 5.6 behind on D2 at 10%
  (4.4 at 20%); 14 of the 15 failed tasks produced no run.
- **Precision.** Cost ratio 8.3 (most expensive decision model, the registered criterion) to 10.4
  (Decision-1); label = an argmax with 97 ties; τ = 0 escalates only non-answers; Decision-1 and Jev
  "never refused" (we cannot see whether their APIs could); D1 error direction stated as rates, with
  counts (Jev 45 false positives vs 29 misses); AutoPenBench shortcut "weakens" (R2 misses about a
  quarter of positives), not "fails"; GPT-4o's probabilities rank as well but are less calibrated
  (ECE 0.075–0.078); H2 rule stated as a lower bound; the summary-table gap called registered only for
  D1–D3; robustness-table runner-up rows relabeled (GLM 5.3, not Kimi K3); own-cohort self-judging
  changes none of the four recomputed verdicts (H4, H6, H7 were not recomputed); cost-per-run and
  "six percent" claims scoped to the every-step scenario on NYU runs; contamination sentence no longer
  asserts release dates; contribution 1 says the code rebuilds every registered analysis.
- **Supplementary Tables S1 and S2.** Cybench D4 counts mixed scored cases with all-case positives;
  both now count all cases (163 (118); guided 102 (70)), as Table A1 does, and the notes give the scored
  numbers.
- **Data availability.** States that the own-cohort raw logs are not in the repository, while the stored
  calls that judged them hold the text each model was shown.
- **Acknowledgment.** "Every reference against its primary record when it was added" (the venue
  re-check of #36 was not repeated).
- Abstract 248 words; the paper is now 26 pages (the last page holds the end of the references and the
  biography slots).

Not changed, with reasons: the guidance-table D2 cascade (79.5) is the registered dev-chosen operating
point, now given with its 2.1-point deficit to GPT-6 Sol; "December 2025 to February 2026" for DeepRed
comes from the provenance file names in `data/derived/v2.1/episodes/deepred.jsonl`; the Cybench
five-model discrepancy comes from `DATASETS.md` (lines 136–138); the own-cohort failure causes come from
`paper/experiments/v2/CYBENCH-OWN-RUNS.md` (lines 36–56).

## Numbers not taken verbatim from a study output (trace_numbers.py: 1,739 checked, 0 untraced)

- 1,507 (CyberGym's vulnerability count): from the CyberGym paper, checked against its PDF.
- 3,260: 585,568 − 582,308, the records `v2.rebuild` does not cover; counted from `records/latency` (3,200) and `records/smoke-mistral-rate` (60).
- 20,098 and 97: the sums of the answered cases and the probability ties over the 12 decision-model × decision cells of `revision/dm.json` (`A.decision_models.*.argmax`); the script recomputes them.
- 0.13: `revision/dm.json` `C.per_decision.D4.expected_false_cascade_gt_dm_bound` = 0.125, rounded half up.
- 10.4: $0.7106 (median LLM) / $0.0682 (Decision-1), from `results.json` `evidence.H4.cost.list.median_llm` and `table.decision-1.cost_per_1k.tuned.list`.
