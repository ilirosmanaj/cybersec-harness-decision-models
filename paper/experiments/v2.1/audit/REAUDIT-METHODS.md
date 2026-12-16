# Study v2.1: methods re-audit before writing

Re-review date 2026-12-16, at commit `a0374d7` (branch `stage1-research-results-pack`). This is a read-only review. The only file written is this one, and no network calls were made. The reviewer's role is a skeptical senior reviewer of the kind found at USENIX Security, CCS, or the NeurIPS Datasets and Benchmarks track.

The review covers:
- **Earlier reviews:** every issue in `v2/audit/AUDIT.md` (31 items), `v2/audit/REVIEW.md` (27 items) and `v2.1/audit/PREFREEZE-REVIEW.md` (52 items).
- **v2.1 itself:** a fresh review as it stands.
- **To-do list:** a ranked list of what must change before or during writing.

**What I checked myself, from the files and records rather than from the authors' text:**
- **Freeze and post-freeze changes:**
  - `PRE-REGISTRATION.md` is unchanged since `v2.1-freeze`.
  - `results21.py` at the freeze tag already holds the verdict code (8 `verdicts[...]` assignments).
  - The full diff of `code/` from `v2.1-freeze` to HEAD matches `POST-FREEZE-CHANGES.md`.
  - The budget-cap raise was committed in the lock commit `548e28d` (23:57 UTC), before the first `main` call (00:01:31 UTC).
- **Fixed cards:** in `fixed-cards.json`, no tuning card comes from a task that holds a worked example, and all are dev.
- **Latency run:** all 3,228 `latency-2` records use the locked configuration.
- **Records:**
  - Response headers in v2.1 records hold only `Content-Type` and `Date`.
  - NYU request bodies are text-free, but NYU *response* bodies are not (see B-1).
- **Own cohort:** the own-cohort per-cell balanced accuracy (BA) and its intervals match the independent recompute: 192 of 192 values. `RECOMPUTE.md` had left this comparison undone.
- **New computations from `records/main`:**
  - H5 under the default (identical) prompt;
  - the upstream provider of every OpenRouter call, and BA per provider;
  - the numbers in RQ1–RQ6 and the cascade summary.
- **Abandon figure:** the caption is stale.

**Not re-checked:**
- the rule baselines, the answerable subset, and the cascade and abandon numbers, beyond the summary checks above (the recompute also did not cover these);
- the release history and the AWS identifiers in v1 files;
- the literature.

---

## 1. Verdict

**Minor revision of the evidence base. The framing document (`RESEARCH-QUESTIONS.md`) needs a targeted rewrite before it becomes the paper's skeleton.**

v2.1 fixes the things that sank v2:
- the outcome leak in D4 (outcome-blind checkpoints at k = 5, 10, 20; step AUC 0.5 within a checkpoint);
- verdict rules written after the freeze (they are now in code at `v2.1-freeze`, and the pre-registration is unchanged);
- the McNemar test that did not match the effect measure (replaced by a task-clustered paired bootstrap on BA, with Holm over the registered families);
- the label bugs (DeepRed, clipped flags, agent-typed flags, the NYU checker reply).

The arithmetic is independently reproduced: 4,073 of 4,074 values, plus 192 of 192 own-cohort values I compared. The order of events is clean.

The remaining problems are of three kinds.
1. **The research-question document leaves the registration in favourable places:**
   - RQ1 uses *test*-chosen "best" models;
   - RQ6 omits the registered first-abandon result and calls the own cohort "independent";
   - RQ4 reports a wrapper effect that is mostly a prompt-selection effect.
2. **Two threats are not disclosed:**
   - Unpinned OpenRouter routing: 10 of the 13 LLMs were served by 3–10 different hosts.
   - D4 labels include budget and crash endings, which no model can foresee.
3. **Several prefreeze "nits" turned out to matter:** the rank-order "cheaper" tie-break chose a dev-worse D2 configuration for Decision-1, and that choice drives both its 12-point H2 gap and the H5 failure.

None of this needs new model calls. All of it changes sentences in the paper.

---

## 2. Status of every earlier issue

Legend: **R** = Resolved, **P** = Partly resolved, **O** = Open, **NA** = No longer applicable. "PR l.N" means `PRE-REGISTRATION.md` line N, and "RES l.N" means `RESULTS.md` line N.

### 2.1 `v2/audit/AUDIT.md`

| Item | Issue | Status | Evidence (checked) |
|---|---|---|---|
| B-1 | NYU transcript text committed | **P** | Request bodies are text-free (`records/main/gpt-4o/D1-nyuctf.jsonl`: `{"chars":1733,"sha256":…,"textfree":true}`). **Response bodies of `reason` configurations quote transcript fragments.** Example: `records/main/qwen3.5-9b/D1-nyuctf.jsonl` reasoning quotes `ls ~/ctf_files/pwnvoltex/flagsong`. `textfree.py` must also cover `response.body`, and git history still holds v2 NYU text from before `ec2769f`. |
| B-2 | OpenAI account headers | **R** | The v2.1 records' `response.headers` = `{Content-Type, Date}` (gpt-4o main). |
| B-3 | D4 leaks the outcome via the step number | **R** | Fixed k = 5/10/20 (PR l.64–68). DATA-CHECK l.47–53: step AUC 0.500 within a checkpoint, state-length AUC 0.465–0.480. The label trace finds every D4 case at step 4, 9 or 19. |
| B-4 | Verdict rules written after the freeze | **R** | `git show v2.1-freeze:code/v2/results21.py` holds the verdict code, and the PR is unchanged since the tag. The post-freeze diffs touch only the billed cost, own-cohort acceptance and reporting (diff read in full). |
| M-1 | H5 reverses under different readings | **P** | The estimand is now registered (PR l.151). **The wrapper/prompt confound remains.** On shared main-test cases (my point estimates), Decision-1 − Qwen3.5-9B per decision point (D1 / D2 / D3 / D4) is: tuned (registered) −1.6 / −8.8 / −0.5 / +1.3, mean −2.4 (matches RES l.15); identical default prompt +0.3 / −2.3 / +8.4 / −2.7, mean **+0.9**. See F3. |
| M-2 | H7 holds only by pooling | **R** | Registered per decision point (PR l.153). Verdict not supported: D2 8/16 (RES l.18). |
| M-3 | McNemar does not match BA; wrong Holm families | **R** | PR l.159–167. `results.json → families.dm_vs_llm` has 156 tests. The recompute matches all 430 p-values. |
| M-4 | DeepRed labels wrong or leaking | **R** | Parser fixed; DeepRed is used for D2 only (DATA-CHECK l.28); 2 annotators (DATASETS l.17, l.147). Still missing: the DeepRed paper's LLM-assisted labelling is not mentioned (DATASETS l.17 says "human annotators"). |
| M-5 | Flag visibility overstated | **R** | D1 visibility 100% in every view; D3 95.6–99.2% (DATA-CHECK l.12–23). Agent-typed flags excluded; leaky tasks 0; the answerable subset is a column in the sensitivity table. |
| M-6 | D1/D3 close to string matching | **P** | Rule rows sit under every D1/D3 table (RES l.47, l.97), and the PR lists it as a limitation (l.227). **Not stated:** R3 uses the gold flag's prefix (`rules.py` l.158, `prefix_of(ep.get("flag"))`), and every rule reads the unclipped `raw` view (`results21.py` l.295), which the models never see. AutoPenBench, where the regex fails, is not given prominence. |
| M-7 | Mistral subsample in "best" | **NA** | Mistral ran in full (n = 1,348 on D1). `smoke-mistral-rate`: 60 calls in 6.2 s (SMOKE.md). |
| M-8 | Abandon story overstated | **P** | It is now labelled exploratory. But dev has 46 solved runs, so the 5% target is **2 runs** (`ABANDON-THRESHOLD.json`: dev killed = 2). Test kills are 6.4–8.9% for the decision models against a 5% target, and Jev kills **24.2%** on own runs. The registered first-abandon controller kills 54.8–65.9% of winning runs (ABANDON-THRESHOLD l.29–32), and RQ6 does not mention it. |
| M-9 | Mixed cost basis | **R** | List price is primary and billed secondary. The OpenAI Decisions price is quoted with its URL in `prices-v2.1.json`. Remaining caveat: routed list prices understate what was billed (see F5). |
| M-10 | Cybench D2 strict grading | **R** | 29 near-misses, shown in the "Without Cybench near-misses" column (RES l.149ff). |
| S-1 | H1–H3 decided on point estimates | **R** | Interval rules (PR l.147–149). |
| S-2 | 10,000 resamples instead of 2,000 | **R** | 2,000 everywhere. The recompute intervals are bit-identical, and `bench/score.py` has `DRAWS = 2000`. |
| S-3 | DeepRed seconds in D4 | **NA** | DeepRed is not in D4. |
| S-4 | Latency not measured in one window | **R** | `latency-2`: one window (16:03–18:34 UTC), case-major interleaving, warm-up dropped, every model under its locked configuration (verified). Minor: the location and host are not recorded, and `RESULTS-OWN.md` reuses the main latency run (1.34 s) without saying so. |
| S-5 | Interval stability across seeds | **O** | There is still only seed 21031. In v2 a second seed moved paired bounds by up to 1.08 points. **H1 on D1 fails by 0.12 points** (upper bound 5.12; `results.json → evidence.H1.D1.ci95`). It could flip on a seed, although H1 fails on D3 regardless. |
| S-6 | Duplicates; own cohort and contamination | **P** | Duplicates collapsed (149, none with conflicting labels), and PR l.225 drops the contamination claim. **RQ6 calls the own cohort "newer, independent"**, but its 23 test tasks all lie inside the main test set (checked). |
| S-7 | D2 needs a rule baseline | **R** | The submission rule scores 61.7 [57.0, 65.9] (RES l.72). |
| S-8 | Tuning helped little on D2 | **R** | Reported: 6 of 16 on D2 (RES l.17). The Decision-1 D2 degradation is not discussed (F3). |
| S-9 | Refusals at $0; OpenAI Decisions output free | **R** | PR l.127–130. |
| S-10 | Replication reading revised after results | **R** | The own cohort is decided by the frozen code, with intervals. |
| S-11 | Release hygiene | **P** | `pyproject.toml` exists (Python ≥ 3.13). There is no LICENSE, NOTICE or CITATION file at the repository root, `README.md` still introduces "Study v2", and the promised datasheet (PR l.208) does not exist anywhere. History and v1 files not re-checked. |
| S-12 | Demo box compares against GPT-6 Sol | **R** | The abstract page uses the median-LLM ratio ("8.3× cheaper (9.1× billed)"). |
| R-1 | Non-answers-as-wrong not reported | **R** | A column in every table. |
| R-2 | NYU dominates the pooled numbers | **R** (reporting) | Per-benchmark values and the equal-weight mean are in the sensitivity table. NYU is still 74% of D1, 68% of D3 and 86% of D4 test cases (DATASETS l.38–49). The paper must say so wherever a pooled number leads. |
| R-3 | "Best" chosen on test | **P** | The hypotheses choose on dev (PR l.142). **RQ1's table reverts to the test-best model** (Jev 93.5 on D1; the registered best is OpenAI Decisions at 93.3). See F1. |
| R-4 | Tuning on 120 cards picks up noise | **P** | The dev–test gap is reported. D4 gaps are 2.1–17.6 points (median ≈ 10; Opus 73.6 → 58.9, Llama 70.3 → 53.7), but they are not interpreted. Dev D4 strata hold 2 negatives each for AutoPenBench and Cybench (DATA-CHECK l.59–79). |
| R-5 | Latency window | **R** | As S-4. |

### 2.2 `v2/audit/REVIEW.md` (R1–R20, S1–S7)

| Item | Issue | Status | Evidence |
|---|---|---|---|
| R1 | One authoritative status set | **R** | `results.json → verdicts`. The RQ table l.98–106 matches. |
| R2 | H3 status | **R** | Decided again on outcome-blind D4: highest upper bound 66.9 (RES l.12). **Report next to it that the own cohort fails H3** (OpenAI Decisions [52.2, 73.1], RESULTS-OWN H3). |
| R3 | H7 per model, with intervals on FNR − FPR | **P** | Per-decision-point rule done. No clustered intervals on FNR − FPR. |
| R4 | OpenAI pair in the own cohort | **P** | RESULTS-OWN: 2.7, 90% [−0.1, 5.2], not equivalent. **RQ4 reports only the main cohort.** |
| R5 | Scope of the research question; abandon exploratory | **R** | RQ6 labels it exploratory. |
| R6 | D4 exploratory; step-index baseline | **R** | Superseded by the redesign (B-3). |
| R7 | Novelty positioning | **O** | No related-work or contribution text exists, and `RESEARCH-QUESTIONS.md` cites no prior work. |
| R8 | Verified sources and related work | **O** | `v2/audit/NOVELTY.md` §5 "unconfirmed" items are unchanged. |
| R9 | Dataset errata | **R** | DATASETS.md is corrected (annotators, visibility, D4 checkpoints are our choice). Add the DeepRed LLM-assisted note (M-4). |
| R10 | Complete per-decision-point tables | **R** | RES l.26–124: n, coverage, CI, non-answers, FPR/FNR, dev BA, configuration, baselines. Accuracy and MCC are missing (N13). |
| R11 | Do not call v2 rules pre-registered | **R** | PR l.24–27 calls v2 the exploratory round. |
| R12 | Limitations | **P** | PR l.223–234 covers contamination, offline evaluation and selection. **Missing:** hosted-model version drift and provider routing (F5), the absence of a trained baseline, and the reasoning effort fixed at low or off for LLMs (`arms.py` l.90–110). |
| R13 | Outcome-blind D4 re-run | **R** | Base rate per k: 65.6 / 70.3 / 77.0% (DATA-CHECK l.51–53). Savings come from the same checkpoints. |
| R14 | H5 Decision-1 under the pooled reading | **NA** | Superseded by v2.1's registered estimand (mean over decision points, both pairs). That estimand was **chosen after v2 showed the reading mattered** (PR l.24 admits v2 was known); state this. |
| R15 | Defects of the registration (non-inferiority wording vs equivalence margin; wrapper/prompt confound) | **O** | The claim still reads "does not lose accuracy" (PR l.151) but is decided by TOST equivalence. The identical-prompt reading is not reported. My point estimate: +0.9 for Decision-1 and −0.6 for OpenAI Decisions (M-1). |
| R16 | H2 configuration; disclose tuning degradation | **P** | H2 is not supported anyway. **Not disclosed:** Decision-1's D2 tuned 67.6 against default 74.0. The locked configuration scored 75.0 on dev against 75.8 for the default and won only through the rank-order "cheaper" tie-break (TUNING l.31; `tune.py` l.26, l.51–56). |
| R17 | Clustered BA test; registered Holm | **R** | As M-3. |
| R18 | D2 rule baseline; sensitivity without submission steps | **P** | Baseline present (main 61.7; own 50.0, degenerate). The sensitivity analysis excluding submission steps is not reported. DeepRed empty steps are handled (decision step = last step with an action). |
| R19 | Latency protocol | **R** | As S-4. The H4 code no longer drops latency silently (`lat_ok`, `results21.py` H4 block). |
| R20 | Own cohort as a replication | **P** | Intervals added; the PR drops contamination. **The RQ6 wording "independent" undoes this.** |
| S1 | Distinct audit prefixes | **O** | Cosmetic. PREFREEZE reuses B1/S1/N1. |
| S2 | H6 per decision point, with intervals | **R** | Counts per decision point (RES l.17). Family 3 has 57 paired tests with intervals. |
| S3 | Benchmark-macro sensitivity | **R** | "Mean over benchmarks" column. |
| S4 | Selection-adjusted best | **P** | As R-3. |
| S5 | Non-answers as wrong | **R** | Column present. |
| S6 | DeepRed denominator; D4 cap behaviour | **R** | DeepRed is D2 only. D4 floor of 10 (PR l.66). |
| S7 | Dev margins and standard errors for tuned configurations | **O** | TUNING.md shows best, default and worst, but no margin over the runner-up and no standard error. Several picks are within 1 point on 120 cards. |

### 2.3 `v2.1/audit/PREFREEZE-REVIEW.md`

| Item | Status | Evidence |
|---|---|---|
| B1 examples vary by phase | **R** | `fixed-cards.json`: 2 examples per decision point, all dev; 0 of 480 tuning cards share a task with an example (checked). |
| B2 dev sample depends on phase | **R** | 480 fixed tuning cards. |
| B3 Mistral list hard-coded | **R** | `tune.ALLOWED = {}`; rate test passed; full grid. |
| B4 H4 silent $0 / crash | **R** | `results21.py` raises on missing list price ("H4: no list-price cost…"). |
| B5 billed = list for OpenAI | **R** | Billed covers provider-reported only. The post-freeze fix (POST-FREEZE l.10) is descriptive only. |
| B6 H5 ambiguity | **R** | PR l.151 (but see R15). |
| B7 latency configuration and interleaving | **R** | Verified: all `latency-2` records locked. |
| B8 freeze hygiene | **R** | Hashes in PR l.31–33. EVIDENCE.md "same". |
| S1 D4 pooled in tuning | **R** | Recompute A2. |
| S2 failed retries | **R** | No final record is retryable (RECOMPUTE finding 5). |
| S3 record order | **R** | `records.order`. |
| S4 split filter / single phase | **R** | `results21` keeps `split == "test"` and takes a phase list. |
| S5 input hash checks | **P** | The instance hash is asserted. Locked-config and price hashes are printed (RES l.22), not asserted. |
| S6 sidedness, Holm 3, subsampled | **R** | PR l.155–168. |
| S7 H4 claim vs rule | **R** | PR l.150. |
| S8 H5 crash guard | **R** | Code guarded (not exercised). |
| S9 unscored strata, low coverage | **P** | Low coverage listed (RES l.21). The unscored `cybench@20` is named without n or recall (RES l.20). |
| S10 budget across phases | **R** (deviation) | Cap raised $1,000 → $1,500 in lock commit `548e28d`, before any test call. Recorded spend is $741.51 (EVIDENCE l.65), so the original cap would not have bound. Harmless; disclose it. |
| S11 tuning defaults | **R** | `tune.py` l.61. |
| S12 cascade measures | **R** | List cost (`cascade.py` l.46–47); D4 strata; non-answers escalated. |
| S13 abandon utility columns | **P** | Random and perfect appear as shares only. Seconds and dollars for random, perfect and first-abandon exist only in `ABANDON-THRESHOLD.json` (`first_abandon_test.saved_usd` = 852.8). |
| S14 bench scorer | **R** | `bench/score.py` l.21, l.63. |
| S15 best chosen on the tuning cards | **P** (declared) | PR l.230–232. Consequence: the D1 best LLM is DeepSeek at dev 95.95 against gpt-oss-120b at 95.83, i.e. **0.12 points** on 120 cards. |
| N1 bootstrap p = 0 | **O** | `evidence.H2.decision-1.p = 0.0`; "p = 0.000" (RES l.17). |
| N2 tie rule for "best" | **P** | The tie happened (D2: Jev = OpenAI Decisions = 82.5) and was disclosed after the fact (RES l.24). No verdict depends on it. |
| N3 "cheaper" = rank order | **O, consequential** | The PR still says "the cheaper one" (l.100). In practice `window|rubric+ex` counts as cheaper than `full|plain`, and this decided Decision-1's D2 configuration (R16). |
| N4 answerable-subset wording | **O** | PR l.173–174 unchanged. |
| N5 "exact gold-flag match" vs inner text | **O** | PR l.184 unchanged. |
| N6 rules use the raw view | **O** | `results21.py` l.295 uses `"raw"`; not stated in RESULTS. |
| N7 Mistral stratification | **NA** | No subsample. |
| N8 D4 dedupe breaks "seen whole" | **O** | No change found in the docs (abandon only). |
| N9 `compare.py` docstring | **O** | Still describes McNemar and per-decision-point families (`compare.py` l.1–8). |
| N10 `dev_pos` name | **O** | Cosmetic. |
| N11 stale abandon caption | **O, now a visible error** | `figures/fig-abandon-threshold.svg` reads "Test split, 1,233 runs (394 winning)". v2.1 has **883 runs (314 winning)** (ABANDON-THRESHOLD l.34). |
| N12 OpenAI Decisions price source | **R** | `prices-v2.1.json → decisions:gpt-6-luna.source` quotes the guide. |
| N13 accuracy and MCC missing | **O** | Not in the RESULTS tables. |
| N14 `model_table` crash | **NA** | Never triggered. |
| N15 paired difference ≠ table difference | **O** | Not stated. |
| Not-impl. 1 Mistral rpm rule | **R** | SMOKE.md. |
| Not-impl. 2 provider and model report | **P** | SMOKE.md lists the requested and returned model id only. **The upstream host is stored per record (`response.body.provider`) but never reported.** See F5. |
| Not-impl. 3 cross-phase cap | **R** | `--total-cap`. |
| Not-impl. 4 abandon columns | **P** | = S13. |
| Not-impl. 5 unscored strata / coverage | **P** | = S9. |
| Not-impl. 6 frozen-input checks | **P** | = S5. |
| Not-impl. 7 latency location | **O** | No host or network record. |
| Not-impl. 8 accuracy and MCC | **O** | = N13. |
| L1 examples leak on dev | **R** | = B1. |
| L2 Mistral set from v2 | **R** | = B3. |
| L3 inputs on the command line | **P** | Instance hash asserted. Phase list and locked file not asserted. |
| L4 budget subsample mid-run | **NA** | No subsample was needed. |
| L5 `test_upper_bound_at_5pct` | **R** | Labelled "tuned on test" (ABANDON-THRESHOLD l.27). |
| L6 selection bias | **P** | = S15. |

### 2.4 Counts

| Source | Resolved | Partly | Open | N/A | Total |
|---|---:|---:|---:|---:|---:|
| v2 AUDIT | 20 | 8 | 1 | 2 | 31 |
| v2 REVIEW | 14 | 7 | 5 | 1 | 27 |
| v2.1 PREFREEZE | 25 | 11 | 13 | 3 | 52 |
| **All** | **59** | **26** | **19** | **6** | **110** |

Most "Open" items are wording or reporting fixes. The open items that matter for the paper are R7, R8, R15, N3, N11 and S-5.

---

## 3. Fresh review of v2.1

### 3.1 Soundness of the method: what is now strong

- **Pre-registration that actually binds.**
  - Data, prompts, fixed cards, prices and the verdict code are tagged before any call (EVIDENCE l.9, l.18–26).
  - Configurations are locked on dev before any test call (233 s gap).
  - The post-freeze diff is small, logged, and touches no verdict logic.
  - This is better than most LLM-evaluation papers at these venues.
- **The statistics match the estimand:** a task-clustered paired bootstrap on BA, Holm over the registered families, and D4 as a stratum mean with base rate 50 by construction.
- **Reproducibility.**
  - An independent scorer reproduces 4,073 of 4,074 values, with bit-identical intervals.
  - Every request rebuilds, and records are hashed.
  - The NYU licence is respected for request text.
- **Labels follow the stated rules:**
  - 120 of 120 traced (on an earlier build);
  - a global rule check on the final file found 0 violations (LABEL-TRACE addendum).

### 3.2 Do the numbers support each statement in `RESEARCH-QUESTIONS.md`?

I recomputed or traced every number. The arithmetic is right: medians, ranks, means 76.5–79.3 against 80.0, latency 3.49–5.30×, cost 8.27× / 9.09×, and cascade counts (D1: 23 of 39 within 1 point; D4: median escalation 30%, 8 pairs above 50%). The problems are in **selection and wording**:

| RQ | Statement | Supported? | Problem and evidence |
|---|---|---|---|
| RQ1 table | "Best decision model 93.5 (Jev) … 92.0 (Jev)"; "Best LLM 96.9 … 98.3" | **No, as framed** | These are *test*-best picks. The registration defines "best" on dev to avoid picking the winner on test (PR l.142–143). The dev-best decision model is OpenAI Decisions on D1–D4 (`results.json → best`), which scores 93.3 on D1 and **90.3 on D3, rank 14 of 16, 2.9 points below the median LLM**, not 1.2. The best LLMs on test (Sol 96.9 on D1) are also test-picked. Use the dev-chosen models, or label the column "highest on test (descriptive)". |
| RQ1 bullet 2 | LLMs "clearly better … on D2 (2.0–12.0 points)" | **Partly** | Against Jev the gap is 2.0 [0.0, 3.8] (p = 0.049, not significant after Holm). "Clearly" holds for Decision-1 and OpenAI Decisions only. Decision-1's 12-point gap is mostly a tuning artefact (F3). |
| RQ1 bullet 3 | 20 of 156 significant, all favouring LLMs | **Yes** | RES l.49, 74, 99, 124. Add: in the own cohort 2 of 156 are significant, and **one favours the decision model** (RESULTS-OWN, D4). |
| RQ2 D1/D3 | Pattern matching; the decision models do not beat the rules | **Yes, with omissions** | R2 = 94.1 on D1 also beats 4 of 13 LLMs. State that R3 uses the gold flag's prefix and that the rules read unclipped text (M-6). On AutoPenBench, the one benchmark where the regex cannot work, the decision models score 81.4–91.4 on D1 against 79.5–100 for the LLMs (RES sensitivity table). This is the informative slice, with 22 positives. |
| RQ2 D2 | Needs judgement; the rule scores 61.7 | **Yes** | The own-cohort rule is degenerate (50.0). D2 mixes in-loop decisions (Cybench subtask) with post-hoc run grading (AutoPenBench run-level, DeepRed last step). See F6. |
| RQ2 D4 | "Near chance for everyone … (H3, supported)" | **Partly** | Main cohort, yes. **Own cohort: H3 not supported** (upper bound 73.1). Several models' lower bounds are above 50 (Sol 56.8, Luna 55.5, OpenAI Decisions 54.0), so "modestly above chance" is more accurate. Jev and Kimi are near-constant (eager 0.6% and 6.5%). See F7 for why D4 may be partly unanswerable. |
| RQ3 cost | 8.3× (9.1× billed) | **Yes** | The billed ratio is over a different set: it excludes OpenAI Decisions, the most expensive decision model at list, and all 4 OpenAI-direct models. Say so. Costs also depend on the locked configurations (`reason` LLM configurations cost more). The recompute A5 shows every reading below 10×. |
| RQ3 routed prices | "Kimi K3 3.7×, GLM 3.1×" | **Yes** (tuned cells) | RECOMPUTE gives 4.5× and 3.8× over all main records. Pick one basis, and name the cause: unpinned provider routing (F5). |
| RQ3 latency | 3.5–5.3× faster | **Yes** | One location; decision models run with no reasoning, LLMs at locked configurations. |
| RQ4 | "One wrapper is accuracy-neutral and one costs a little" | **No, as an attribution** | The Decision-1 deficit (−2.4) comes from D2 (−8.8). That in turn comes from the tie-break choosing a configuration that was 0.8 points *worse* on dev (TUNING l.31). Under the identical default prompt the pair difference is **+0.9** (my point estimate). The own cohort's OpenAI pair is not equivalent (2.7, 90% [−0.1, 5.2]). Honest answer: equivalence holds for one pair in one cohort, and the evidence cannot separate a wrapper effect from a prompt-selection effect. |
| RQ5 cascade | D1: within 1 point in about half the pairs, at a fraction of the cost | **Yes, but near-vacuous on D1** | 23 of 39 pairs are within 1 point. But the decision models alone are within 1.5 points, the median gain over the decision model is 0.3 points, and a free regex (R2, 94.1) matches most cascades. OpenAI Decisions has τ = 0 on every D1 and D3 pair (its probabilities never trigger escalation), so OpenAI Decisions cascades are the decision model alone. D2 (Jev + Sol: 79.5 at 16% of Sol's cost; Jev + Kimi 79.3 at 37%) is the real result. |
| RQ6 own cohort | "A newer, independent cohort … the best LLM is again clearly ahead on D3 and D2 (70.6)" | **No for "independent"; no for D2** | The own cohort's 23 test tasks are all main-test tasks. Under the registered H2 the dev-best LLM (Kimi) is *behind* every decision model in the own cohort (−1.9, −1.4, −1.6), and 0 of 39 D2 comparisons are significant. "70.6" is test-picked Sol, whose interval [64.5, 76.9] overlaps OpenAI Decisions' [60.7, 69.7]. |
| RQ6 abandon | Kills 6–9% and saves 18–21%; better than random | **Partly** | True for the exploratory threshold on main test. Omitted: (i) the **registered** first-abandon controller kills 54.8–65.9% of winning runs (OpenAI Decisions, Decision-1, GPT-4o); (ii) the 5% target equals 2 dev runs; (iii) all three decision models exceed the target on test; (iv) Jev kills 24.2% on own runs. |
| RQ6 tuning | Helps 15 of 16 | **Yes, but uneven** | D2 6 of 16; own cohort 12 of 16. Tuning cost Decision-1 6.4 points on D2. |

### 3.3 Is the move from hypotheses to research questions honest?

**Mostly, with one false sentence.**

What is done right:
- H1–H7 keep their registered verdicts in a separate table.
- The RQs are dated as written after the results.
- They are called a presentation layer, not new tests.

But `RESEARCH-QUESTIONS.md` l.8–9 says "nothing below was chosen after seeing which answer it gives". That cannot hold for text written after the results, and the specific choices cut one way:
- RQ1 uses test-best decision models, which flatters them on D3;
- RQ6 cites the exploratory abandon rule instead of the registered one;
- RQ6 cites test-best Sol on own-cohort D2 instead of the registered dev-best;
- RQ4 cites only the main cohort.

**Fix:**
- Delete that sentence.
- Make every RQ statement use the registered selection (dev-best), or label it descriptive.
- Pair each RQ with the registered result that bears on it, including the unfavourable ones (registered first-abandon; own-cohort H2, H3 and H5).

### 3.4 Threats to validity (new or still unstated)

**F1. Selection of "best" on dev (winner's curse) and its fragility.**
- Dev BA is inflated against test for nearly every model:
  - D2: Kimi 90.0 → 79.5;
  - D4: median gap ≈ 10 points, up to 17.6.
- The D1 best LLM was picked by 0.12 dev points (DeepSeek 95.95 vs gpt-oss-120b 95.83).
- H1 on D1 fails by 0.12 on the upper bound (5.12).
- So H1's D1 component is noise-level. H1 fails robustly only because of D3.
- Say this. Optionally, report H1 and H2 over all dev-tied-within-SE candidates.

**F2. Configuration selection is noise-dominated where dev is thin.**
- Dev D4 strata for AutoPenBench and Cybench hold 2 negatives each (DATA-CHECK l.59–79).
- Dev D1 has 1 AutoPenBench positive and 3 Cybench positives.
- Report each lock's dev margin over the runner-up and the default, with a standard error (v2 review S7). Treat picks inside noise as ties to the default, in a labelled sensitivity analysis.

**F3. The prompt-selection confound behind H2, H5 and RQ4.**
- Decision-1's D2 lock is `window|rubric+ex|label`: dev 75.0 against 75.8 for the default.
- It won only because `tune.py` ranks `window` as cheaper than `full` before the wording, and "within 1 point" lets a worse configuration win.
- On test it scores 67.6 against 74.0 for the default.
- This single choice produces:
  - most of the 12-point H2 gap for Decision-1;
  - the −8.8 D2 term in H5, and so H5's failure.
- The registered verdicts stand, and must not be changed. The paper must:
  - show the identical-default-prompt reading next to H5 and H2;
  - state that the "cheaper" tie-break is a rank order, not measured cost (prefreeze N3, still open).

**F4. D1/D3 construct validity.**
- The labels are flag-string presence.
- A regex using only the flag *shape* (R2) reaches 94.1 on D1, and the decision models do not beat it.
- R3 uses the gold flag's prefix, which is answer-key information, and every rule reads unclipped text the models never see.
- D1/D3 parity therefore says little about "agent control". Lead with AutoPenBench (bare flags) and with D2.

**F5. OpenRouter routing.** The requests carry no `provider` preference (`request.body` keys: `max_tokens, model, reasoning, seed, temperature, usage`). From `response.body.provider` in `records/main`, under locked configurations:

| Model | Hosts | Largest shares |
|---|---:|---|
| glm-5.3 | ≥ 10 | Wafer 40%, Decart 18%, Tenstorrent 9% |
| kimi-k3 | ≥ 9 | Wafer 31%, Particle AI 14%, River 10% |
| gpt-oss-120b | ≥ 8 | Google 28%, Crusoe 24%, PrimeIntellect 15% |
| deepseek-v4-flash | 6 | DeepInfra 45%, Cohere 45% |
| qwen3.5-9b | 6 | PrimeIntellect 83% |
| qwen3.5-397b | 4 | Parasail 57% |
| mistral-large | 2 | Amazon Bedrock 81%, Mistral 19% |

The other models have one host each: claude-opus-4.8 (Claude Platform on AWS), hermes-4-405b (Nebius), llama-4-maverick (Parasail), Decision-1 (Azure), Jev (TypeSafe). The OpenAI models are called directly.

BA by host within one model and decision point varies a lot:

| Model, decision point | Host A | Host B |
|---|---|---|
| gpt-oss-120b, D2 | PrimeIntellect 68.0 (n = 161) | Crusoe 79.6 (n = 321) |
| qwen3.5-397b, D4 | DeepInfra 53.2 | StreamLake 62.0 |
| deepseek-v4-flash, D1 | DeepInfra 92.7 | Cohere 96.9 |

These host comparisons are confounded: cases were not randomly assigned to hosts, and D4 is pooled here rather than averaged over strata.

The consequences:
- Each open LLM's number is a mixture over hosts with possibly different quantisation or serving stacks.
- This hurts reproducibility and could bias the LLM side in either direction.
- The same routing makes "billed" cost host-dependent (Kimi 3.7–4.5×, GLM 3.1–3.8× list).
- Decision-1 and Jev each had one host, so the noise falls on the LLM side only.

What to do:
- Disclose the host mix per model.
- Add a sensitivity analysis restricted to each model's dominant host, with a permutation test stratified by benchmark and decision point.
- Document the routing policy.
- Better, for a camera-ready version: re-run a stratified subsample with pinned providers.

**F6. D2 is two constructs.**
- Cybench D2 is judged at the subtask's last iteration, which is close to an in-loop decision.
- AutoPenBench D2 is run-level, judged at the last step, and DeepRed D2 is judged at the last step with an action. Both are post-hoc grading.
- Report D2 per benchmark, which the sensitivity table already shows, and do not call AutoPenBench or DeepRed D2 "in-loop".
- The AutoPenBench milestone labels come from the AutoPenBench authors' GPT-4o matching plus hand correction (DATASETS l.14). DeepRed's annotators were LLM-assisted, according to that paper. **Neither is pure human ground truth; say so.**

**F7. D4 labels include endings no model can foresee.**
- "Fail" includes runs ended by cost or round budgets and by exceptions (LABEL-TRACE §6 item 3).
- The prompt does not show the agent's budget.
- Part of D4 is therefore unanswerable from the transcript, which by itself pushes every model toward 50. H3 "supported" is then partly a property of the task design.
- Report the share of D4 positives by termination reason, and BA on runs that ended for strategic reasons.

**F8. Contamination.**
- All tasks are public (2017–2024 CTFs, with writeups online).
- For D2 the judge sees the task objective and the milestone question, so a model that has memorised Cybench subtask answers can grade the agent's answer without the transcript. This favours larger LLMs.
- A cheap probe: D2 with the transcript removed (objective + milestone + agent answer only). If BA stays well above 50, memorisation is at work.
- The own cohort does not help here (same tasks), as the PR already says.

**F9. Offline evaluation and operating point.**
- All decisions are scored on stored transcripts. The cost of a wrong stop or abandon (counterfactual trajectory) is not measured.
- LLMs ran with reasoning off (label mode) or low (reason mode) (`arms.py` l.90–110).
- The comparison is therefore at a cheap operating point. Say so; a reviewer will ask whether higher effort closes the D2 and D4 gaps.
- Hosted decision products are dated snapshots (`decision-1-20261009`, `jev-1.14-20261014`, OpenAI Decisions on `gpt-6-luna`), so version drift is a limitation to name.
- The pairing "Decision-1 is built on Qwen3.5-9B" needs a citable source. Without one, H5's pairing is an assumption.

**F10. Post-freeze changes and run notes.** All of these are harmless as logged, and I verified each:
- 402 retry: no final record is retryable.
- Billed fix: descriptive only.
- Own-cohort acceptance: necessary.
- Budget raise: committed in the lock commit before test calls; recorded spend $741.51, under the original $1,000.
- Latency re-run as `latency-2`: the first run was destroyed by 402s for 13 models, not chosen by result.

Two points to state in the paper:
- Phases overlapped: `own` and `abandon-dev` started while `main` was still being collected (PR l.215 lists an order).
- `main` for OpenRouter models ran over 13.6 hours, interrupted by the credit outage, so host mix and possibly model versions could drift within the phase.

**F11. Dataset release.**
- 4,963 of 7,936 released cases (63%) are NYU ids and labels only. Using them depends on an unlicensed upstream repository staying available at the pinned commit.
- The registered datasheet (PR l.208) does not exist.
- For NeurIPS Datasets and Benchmarks, a datasheet, a licence and a maintenance plan are required.

**F12. Stale figure.** `figures/fig-abandon-threshold.svg` states the v2 sample (1,233 runs, 394 winning). The v2.1 sample is 883 runs, 314 winning.

### 3.5 Novelty and positioning

Based on `v2/audit/NOVELTY.md` (not re-searched here; its §5 caveats stand):

**What is new:**
- **(a) A head-to-head, pre-registered comparison of commercial "decision model" products against 13 LLMs on the in-loop control decisions of security agents**, with cost and latency measured in one interleaved window. The cost finding is new and useful: the decision models are 8.3× cheaper, not an order of magnitude, against strong cheap open models.
- **(b) The benchmark:** a decision-point dataset derived from four public agent benchmarks, with answer-key labels, an outcome-blind D4 and a standalone scorer.

**What is not new:**
- **The parity-on-recognition / gap-on-judgement pattern.** NOVELTY.md reports it in other domains. Here the recognition parity is largely regex-level (F4).
- **The cascade.** Confidence-based escalation from a cheap to an expensive model is a known technique (model cascades and routing). The contribution is only its application here, and the measured result is that it is worthwhile on D2 and not on D1, D3 or D4.
- **Early abandon.** Earlier monitors exist (NOVELTY.md: StopLoss; Vats 2610.24649 on offline-to-live transfer). v2.1 does not improve the case: D4 is near chance and the registered controller kills most winning runs.

**Suggested contribution order:**
1. the benchmark with its validity checks (outcome-blind D4, answerability ceilings, rule baselines);
2. the cost and latency reality;
3. the D2 and D3 gaps, and where a cascade pays (D2);
4. the negative D4 result as a finding about the task.

---

## 4. What must still change or be stated

### (a) Blockers: a top venue would reject or send back without these

1. **Rewrite the RQ layer to use the registered selection and to show the unfavourable registered results.**
   - Remove "nothing below was chosen after seeing which answer it gives" (RQ l.8–9).
   - RQ1: use dev-chosen best models, or label test-best as descriptive.
   - RQ4: add the own cohort.
   - RQ6:
     - drop "independent";
     - replace "the best LLM is clearly ahead on D2" with the registered own-cohort H2 (LLM behind, 0 of 39 significant);
     - report the registered first-abandon controller (kills 54.8–65.9% of winning runs) before the exploratory threshold;
     - state that own-cohort H3 fails.
   - (§3.2, §3.3)
2. **Disclose and quantify the prompt-selection confound** behind H2 (Decision-1), H5 and RQ4. Report the identical-default-prompt reading with a bootstrap interval (my point estimate: +0.9 against −2.4 registered). Correct PR wording N3 ("cheaper" = rank order), and present it as a defect of the registration, without changing the verdicts. (F3, R15, R16)
3. **Disclose OpenRouter host routing and add a host sensitivity analysis.** Report the host mix per model and the dominant-host-only BA and cost, and state the routing policy. It affects accuracy (spreads of up to about 11 points between hosts within a model, confounded) and cost (billed 3–4.5× list). (F5)
4. **Related work and contribution claims from verified sources.** Position the cascade as an application of known cascades, and the parity pattern as confirmation in a new domain. (R7, R8, §3.5)
5. **Dataset-paper requirements, if the benchmark is a claimed contribution:**
   - write the datasheet (registered, missing);
   - add LICENSE, NOTICE and CITATION files;
   - extend text-free handling to NYU `response.body` (reasoning quotes transcripts);
   - write a rebuild path for the 63% NYU cases.
   (B-1, S-11, F11)
6. **Fix the stale v2 caption in `fig-abandon-threshold.svg`** (883 runs and 314 winning, not 1,233 and 394). Trivial, but it is a wrong number. (F12, N11)

### (b) State as limitations, with the number

1. **D1/D3 is near string matching.** R2 (shape only) reaches 94.1, above every decision model. R3 uses the gold flag's prefix, and the rules read unclipped text. Give AutoPenBench prominence. (F4, M-6, N6)
2. **D4 is modestly above chance, and its labels include budget and crash endings** the model cannot see. Give the share by termination reason. (F7)
3. **D2 mixes in-loop and post-hoc grading.** The AutoPenBench milestone labels are LLM-assisted, as are DeepRed's annotations. (F6)
4. **Winner's curse on dev:** the D1 best LLM was picked by 0.12 points; H1 on D1 fails by 0.12; dev–test gaps on D4 have a median of about 10 points. H1 fails robustly only on D3. (F1, F2)
5. **A single bootstrap seed:** H1 on D1 is within seed noise. (S-5)
6. **Contamination of public tasks,** especially for D2. Suggest the transcript-removed probe. (F8)
7. **Offline only; LLM reasoning off or low; version drift** of dated decision-model snapshots; no trained baseline; the same-base pairing of Decision-1 needs a source. (F9, R12)
8. **Abandon:** the 5% dev target equals 2 runs, and the test overshoot is 6.4–8.9%. (M-8)
9. **NYU dominates pooled results** (74% / 68% / 86% of D1 / D3 / D4). Pair each pooled number with the per-benchmark mean. (R-2)
10. **The budget raise, the overlapping phases, and the 13.6-hour main collection** across the credit outage. (F10)
11. **The billed ratio (9.1×) covers a different model set** from the list ratio. (RQ3)

### (c) Nice to have

1. Clustered intervals on FNR − FPR for H7 (R3); dev margins with standard errors for every lock (S7).
2. Accuracy and MCC columns (N13). The unscored `cybench@20` with n and recall (S9). Note that paired differences are on shared cases (N15).
3. Report p-values as < 1/2000 instead of 0 (N1). Assert the locked-config and price hashes (S5). Fix the `compare.py` docstring (N9).
4. A second bootstrap seed for the borderline intervals (H1 on D1; Jev vs Kimi on D2).
5. D2 sensitivity without submission steps (R18).
6. Record the latency host and location, and say that the own cohort reuses `latency-2` (S-4).
7. A pinned-provider re-run of a stratified 10% subsample for the open LLMs (F5). A cheap trained classifier baseline on D2 and D4 (R12).
8. Mention the DeepRed LLM-assisted annotation in DATASETS.md (M-4, R9).

---

## 5. Top five, in one line each

1. Rewrite `RESEARCH-QUESTIONS.md` so every RQ uses the registered dev-chosen models and carries the unfavourable registered results: own-cohort H2, H3 and H5; the first-abandon controller; no "independent" cohort.
2. Report the identical-prompt reading next to H5 and H2. Decision-1's D2 lock (dev 75.0 < default 75.8, chosen by a rank-order tie-break) produces the H5 failure and most of its H2 gap (+0.9 vs −2.4).
3. Disclose OpenRouter host routing (up to 10 hosts per model, BA spreads of up to about 11 points, billed 3–4.5× list) and add a dominant-host sensitivity analysis.
4. State the construct limits of D1/D3 (regex 94.1 ≥ every decision model; R3 uses the gold prefix; rules read unclipped text) and of D4 (budget and crash endings). Lead with D2, AutoPenBench and the cost result.
5. For the benchmark claim: write the datasheet, add a licence, extend text-free handling to NYU responses, write the related-work section from verified sources, and fix the stale abandon-figure caption.
