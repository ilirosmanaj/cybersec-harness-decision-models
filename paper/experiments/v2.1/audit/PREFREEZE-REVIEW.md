# Study v2.1: pre-freeze review of the pre-registration and analysis code

Reviewed on 2026-12-15, before the `v2.1-freeze` tag and before any v2.1 model call. This is a read-only review: no file was changed except this report, and no network calls were made.

Scope: `PRE-REGISTRATION.md` (PR), `DATASETS.md`, `DATA-CHECK.md`, and `code/v2/{results21,score,compare,cascade,prices,collect,tune,instances,prompts,rules,abandon,records}.py`, plus `bench/score.py` and `code/v2/test_v2.py`. The tests pass (53 tests, `python3 -m unittest v2.test_v2`). There is no end-to-end test of `results21.analyse`.

State of the working tree during the review: `code/v2/abandon.py` had uncommitted edits, and `paper/experiments/v2.1/prices-v2.1.json` was untracked (created 19:38 UTC today). The abandon findings below refer to the working-tree version.

Two findings were checked against the real instance file, with no model calls: B1 and B2.

Severity: **BLOCKER** means fix before tagging. **SHOULD** means fix before freeze if at all possible, because it can change a reported number or make the run fail on real data. **NIT** means cosmetic, or document it.

---

## BLOCKER

**B1. The rubric+ex worked examples differ between tuning and test, so the locked configuration is not the prompt that won on dev.**

- `collect.py:261-267` picks the examples with `exclude = {the rows of this run}`, and `examples_for` (`collect.py:114-125`) takes the first dev case by hash that is not excluded. The excluded set therefore changes with the phase.
- `R.config_key` ignores `examples` (`records.py:77-78`), so records made with different examples are merged under one config.
- Checked on the real file:
  - `tune` vs `main`: the examples differ for **10 of 12** (decision point, state) pairs.
  - `tune` vs `tune-reason`: they differ for **5 of 12**.
  - In every pair, the example comes from a task that also has scored cards in the dev tuning sample. The prompt still says "from other tasks" (`prompts.py:116`). This is same-task leakage on dev, and it inflates rubric+ex dev BA.
- **Fix:**
  - Freeze one pair of example case ids per (dp, state) in a committed file, drawn from dev tasks that have no tuning card.
  - Load that file in every phase.
  - Add the example ids to `config_key`, or assert at analysis time that they match the frozen ones.

**B2. The dev tuning sample depends on the phase name, so the label and reason grids are scored on different cards.**

- `collect.py:411-412` calls `select(..., salt=a.phase)`. As a result, `tune` and `tune-reason` draw different 120-card samples. Only 91, 70, 88 and 67 cards are shared for D1–D4.
- `tune.grid` (`tune.py:29-35`) then compares configurations evaluated on different cards. `results21.dev_scores` (`:218-227`, the "best model" choice) and the cascade dev set (`cascade.py:103`, which uses the intersection of the decision model's and the LLM's dev cards) inherit the same problem.
- **Fix:**
  - Use a fixed salt (for example `--salt tune`) for every dev phase.
  - Write the 120 dev case ids per decision point to a committed file before tagging.

**B3. The Mistral exception is hard-coded from v2 and applied unconditionally.**

- `tune.py:26,41-42` restricts `mistral-large` to 4 configurations taken from v2, whether or not the throughput exception fires.
- PR:91-94 says the exception applies only if Mistral has fewer than 60 rpm in smoke, and that the 4 configurations are "the 4 that won most often for the other models", in v2.1.
- No code measures the rpm (see "Not implemented").
- **Fix:**
  - Gate `ALLOWED` on a committed smoke-phase decision file.
  - Compute the 4 configurations from the v2.1 locked choices of the other 15 models, with a fixed tie-break.
  - Run the Mistral tuning after the others.

**B4. H4 cost: unknown costs silently become $0, zero costs are dropped, and the code can crash.**

- `results21.py:354-355` keeps a model's cost only `if table[a]["cost_per_1k"]["tuned"][basis]`. A decision model with cost 0 or None is therefore dropped from `max_dm`, which shrinks the denominator and biases H4 toward "supported".
- An empty list crashes `max()` and `statistics.median()` (`:356-357`) and takes down the whole analysis, H1–H7 included. On the billed basis this is likely if a decisions endpoint returns no `usage.cost`.
- Sources of silent $0:
  - `load_phase` (`:102-104`) falls back from list price to `cost_usd or 0.0`.
  - `prices.list_cost` returns None when the price or usage is missing (`prices.py:82-83`).
  - `collect.load_prices` returns `{}` if the snapshot is missing (`collect.py:60`), so `cost_of` returns None for OpenAI arms.
- **Fix:**
  - Raise if any record in a scored phase lacks usage, or if any arm lacks a list price.
  - Compare with `is not None`, not truthiness.
  - Report H4 as "undecidable" rather than crash.

**B5. The billed basis is not the billed price for OpenAI arms.**

- For `openai-chat` and `openai-decisions`, `collect.cost_of` (`collect.py:211-221`) stores a list-price computation in `cost_usd`.
- `results21.load_phase` (`:102`) sums `cost_usd` as "billed". The "billed" ratio in H4, cascade costs and abandon decision costs therefore mix list and provider-reported amounts.
- **Fix:** billed = the sum of `cost_usd` where `cost_source == "provider-reported"`. Where none is reported, show NA, as PR:114 says ("where one is returned").

**B6. H5 is ambiguous in two ways that can change the verdict.**

- **(a) Pooling.**
  - PR:132 says "all D1–D4 cases pooled". `results21.py:324-329` computes one BA over the union of D1–D4. This mixes four tasks with different base rates, weights them by case count (D3 and D4 dominate), and, because of `pooled=True` (`:129,140`), includes the unscored D4 stratum (Cybench@20, positives only) that every other analysis excludes.
  - A second analyst could reasonably use the macro over decision points (already in `compare.paired_macro`) or the stratum-mean BA for D4, and get a different interval.
- **(b) The overall verdict.** `verdicts["H5"]` is a dict of two booleans (`:371`). The PR does not say whether H5 holds if both pairs are equivalent or if either one is.
- **Fix:** in the PR, state the estimand exactly (recommended: the macro over D1–D4 of per-decision-point BA, with D4 as the stratum mean) and "H5 holds iff both pairs are equivalent". Make the code match.

**B7. The H4 latency protocol does not fix which configuration is timed, and the interleaving misaligns.**

- PR:116-118 does not say whether latency is measured on the default or the locked configuration. A chat model's locked `reason` config emits about 900 tokens and a `label` config about 1, so H4's "faster" can flip on this choice alone.
- With `--locked` and without `--no-default`, `collect.py:429-434` gives an arm 1 or 2 jobs per card. `drive_interleaved` (`:326-333`) interleaves by job index, so the same index points to different cards and configs across arms, and arms with more jobs finish outside the shared window.
- **Fix:** register the exact command, for example `--split test --per-dp 50 --locked … --no-default --interleave --workers 1`, and state which configuration is timed. Interleave by card, not by job index.

**B8. Freeze hygiene.**

- `prices-v2.1.json` is untracked, and `abandon.py` is modified. PR:3-6 says the tag holds all code, and PR:112-113 says the price snapshot is "captured at freeze time".
- **Fix:**
  - Commit both before tagging.
  - Record the sha256 of `prices-v2.1.json` in the PR, as is done for the instance file.

---

## SHOULD

**S1. D4 is scored with a different measure in tuning, best-model choice and H7 than in the registered effect measure.**

- `tune.choose` and `results21.dev_scores` use `S.metrics` (`score.py:117`), which gives pooled D4 BA, not the stratum mean. So the D4 configuration is selected on a different measure from the one H3 and H6 report.
- The dev–test gap (`results21.py:429`) compares pooled dev BA with stratum-mean test BA.
- H7's FNR and FPR (`:388`) are pooled over the D4 strata.
- **Fix:** use `results21.ba` with D4 strata everywhere, or state in the PR that tuning and H7 use pooled rates.

**S2. Exhausted retries are counted as non-answers.**

- After `MAX_ATTEMPTS = 4` (`collect.py:40,294`), the final record can be `transport-error` or `http-429`. `rows_of` and `S.metrics` then count it as a non-answer: it lowers coverage, and the strict sensitivity scores it as wrong (`results21.py:200-203`).
- PR:187-188: transient failures are "never counted as non-answers".
- **Fix:** treat a case whose last attempt is in `R.RETRYABLE` as "not asked" (drop it from n and report the count), and re-run such cases before analysis.

**S3. "Last record wins" depends on file order.**

- `records.iter_records` globs sorted `*.jsonl*` (`records.py:68-69`). If a phase is resumed after `pack`, the new `X.jsonl` is read *before* the old `X.jsonl.gz`, so an old attempt overrides the new final one (`results21.py:100`; `R.final` has the same problem).
- An interrupted `pack` leaves both files, which duplicates records and double-counts cost.
- **Fix:** pick the final record by `(attempt, t_start)`, and dedupe by `record_id`.

**S4. `results21` has no split filter and takes only one phase.**

- `load_phase` (`:96-98`) keeps any case in the instance file, so a dev case that leaks into `main` would be scored as test.
- `--phase` is a single string. If Mistral, a budget subsample or a resumed run is collected under another phase name, it disappears silently.
- **Fix:** assert `rec["split"] == "test"`, accept a list of registered phase names, and print per-arm case counts.

**S5. The analysis does not verify its frozen inputs.**

- `analyse` reports the instance sha256 (`:446`) but does not assert it equals PR:31.
- `locked-configs.json` is read without checking it is the `v2.1-locked` version.
- **Fix:** assert the instance hash. Store and check the sha256 of `locked-configs.json` and of the prices snapshot, and refuse to run if any differs.

**S6. Several hypothesis bounds and families are ambiguous.**

- **H1, H2, H3:** "upper (lower) 95% bound". The code uses the two-sided 95% interval (`interval(…, 0.95)` gives the 2.5% and 97.5% quantiles); a one-sided 95% bound would be the 5% or 95% quantile. State which one.
- **H5 non-inferiority:** the same question applies.
- **Holm family 3** (PR:142, "default vs tuned for every model"): the code makes one test per (decision point, model) where the tuned config differs from the default (`:401-407`, up to 64 tests). A second analyst could make one macro test per model (16 tests). State which.
- **Subsampled and low-coverage models in H3, H4, H6 and H7:**
  - The code includes them (`:347,374,387`). A 15% Mistral subsample has a wide D4 interval, which can alone make H3 fail.
  - The PR excludes them only from the "best" choice.
  - State whether they enter H3, H6 and H7, and the median-LLM cost in H4.
- **H1, "best decision model":** the code chooses it per decision point (`:332`). State this.
- **Fix:** one sentence each in the PR.

**S7. The H4 claim and its rule disagree.**

- The claim says "at least 10× cheaper **and faster**". The rule (PR:131) and the code (`:358-360`) test only that latency is below the median LLM's.
- "Median LLM's" latency is also undefined. The code uses the median over LLMs of each LLM's p50 from the latency run, with the first call and non-ok calls dropped.
- **Fix:** reword the claim to match the rule, and define the median.

**S8. H5 can crash.**

- `v = pair(d, l, None)` and then `v["equivalent"] = …` (`:367-368`). `paired` returns None when there are no shared answered cases or fewer than 1,000 valid draws, so this raises a TypeError.
- **Fix:** guard it and report "undecidable".

**S9. Unscored D4 strata are not reported, and low coverage is not marked.**

- PR:66 says an unscored stratum is "reported but not scored". `stratum_of` returns None and the case vanishes from every table (`:109-113`).
- PR:189 says a model below 90% coverage is "marked". The report marks only "(subsample)" (`:498`).
- **Fix:** add an "unscored strata" line (n and recall per model) and a coverage flag.

**S10. Budget enforcement does not match the PR.**

- PR:185 sets "$1,000 across all phases". `collect.Budget(budget, R.spent(phase))` (`collect.py:318`) counts only the current phase.
- `R.spent` counts unknown-cost calls as $0 (`records.py:99-100`), although the live run reserved an estimate for them.
- The budget-binding rule ("most expensive models subsampled to a stratified 50%") has no code. A budget stop instead truncates every arm's thread at an arbitrary, non-stratified point.
- **Fix:**
  - Make `spent` sum over all v2.1 phases.
  - Run `--dry-run` before `main`, and if the estimate is over the cap, choose the subsampled models by the dry-run estimate (the rule fixed now) and use `--stratified-fraction 0.5`.

**S11. Tuning defaults do not match the analysis.**

- `tune.py:57` defaults `--phases tune`, while `results21` and `cascade` default to `tune,tune-reason`. Run with its own default, tuning never considers the reason configurations.
- The PR does not say whether `reason` is part of the full grid or chosen in a second stage, as v2 did (`reason-configs.json`: "reason variant at best state × question").
- **Fix:** register the grid and the command.

**S12. The cascade does not follow the registered measures.**

- Cost uses `cost_usd` (billed or mixed; `cascade.py:40`), not list price, which is the primary basis.
- D4 BA is pooled (`:63-66`).
- Cases where the decision model has no probability or no answer are dropped (`:50-55`), whereas the PR says "the decision model answers every case".
- **Fix:** use list cost and stratum BA for D4, and state how decision-model non-answers are treated (escalate them, which is the natural choice for a cascade).

**S13. The abandon-utility analysis does not match PR:171-177.**

- It is not restricted to Cybench and NYU, the runs with timing (`abandon.py:56-63,185`).
- Random stopping is an analytic "same share" row with only shares (`:226-237`). The PR asks for seconds and dollars for random stopping and for the perfect predictor, and both have no interval.
- `MODELS` is hard-coded to 4 arms (`:27`); the PR names no models.
- The decision cost uses `cost_usd` (`:51,164`).
- **Fix:**
  - Filter by benchmark.
  - Report saved seconds and dollars, solved runs killed, and the decision cost for the controller, random stopping (expected value s × ceiling, plus a seeded simulation for the interval) and the perfect predictor.
  - Fix the model list in the PR.

**S14. The release scorer does not reproduce the study's numbers.**

- `bench/score.py:60` uses nearest-rank quantiles, while `results21` uses linearly interpolated quantiles (`score._q`). It has no "≥ 1,000 valid draws" rule and returns None for fewer than 2 clusters. Its intervals will differ in the last digit.
- It also reproduces only BA, strict BA and coverage. PR:179-180 says "reproduces every number above".
- **Fix:** copy `_q` and the draw rule, and narrow the PR wording to "every per-model balanced-accuracy number".

**S15. "Best" is chosen on the same dev cards used to pick the configuration.**

- This is a winner's curse. Chat models have 18 configurations and decision models 9, so the best LLM's dev BA is more inflated than the best decision model's.
- It is not a test leak, but it biases which model H1 and H2 compare.
- **Fix:** at least declare it in the PR. Better: split the 120 dev cards in two, select the configuration on one half and the best model on the other.

---

## NIT

- **N1.** Bootstrap p-values can be exactly 0 (`results21.py:160`), and then the Holm-adjusted p is 0 too. Use `(k+1)/(B+1)`.
- **N2.** In `best()`, ties in dev BA go to the alphabetically larger name (`:232`). Register a tie-break, for example the cheaper model.
- **N3.** In `tune.choose`, "cheaper" means rank order (state ≻ question ≻ output; `tune.py:23,47`), not measured cost. Say so in the PR. Also, no rule is registered for the case where no configuration reaches 90% coverage; the code falls back to the default (`collect.py:430`).
- **N4.** Answerable subset (`results21.py:431`): the code keeps every negative plus the positives whose flag is shown. PR:149-150 literally says "only cases where the flag is visible", which leaves no negatives. Document the code's reading.
- **N5.** The answerability ceiling uses `schema.shows_flag`, which also matches the inner text of the flag. PR:160 says "exact gold-flag match".
- **N6.** The rule baselines use the `raw` view (`results21.py:264`), not what the model saw. Say so.
- **N7.** The Mistral 15% subsample is stratified by (dp, benchmark, label), not by D4 checkpoint (`collect.py:101-111`), so D4 strata may lose a class. `ceil` also makes it more than 15%.
- **N8.** D4 dedupe removes checkpoints from 4 runs, so those runs are not "seen whole". This affects the abandon analysis only.
- **N9.** `compare.py:1-8` still describes McNemar and per-decision-point families. `compare.paired` is unused by `results21`; mark it as v2-only.
- **N10.** In `prompts.choose_budget` (`:217`), the variable `dev_pos` holds positives from all splits.
- **N11.** `abandon.figure` has a hard-coded v2 caption: "1,233 runs (394 winning)" (`:286`).
- **N12.** The OpenAI Decisions price is a constant in `prices.py:29`, not read from the page at snapshot time (PR:113). Record the date it was read.
- **N13.** The report omits accuracy and MCC, which PR:105-108 lists as secondary; they exist only in the JSON. Per-benchmark values and the equal-weight mean appear only in the sensitivity table (PR:109-110 says "every table").
- **N14.** `model_table` crashes if no records exist (`max()` of an empty sequence, `:174`).
- **N15.** The paired H1 and H2 differences use the intersection of answered cases, so they are not equal to the difference of the table BAs. Say so in the report.

---

## Not implemented (registered, no code)

1. The Mistral throughput rule: measuring rpm in smoke, the 60 rpm decision, and computing "the 4 configurations that won most often for the other models" (B3).
2. A smoke-phase report of each provider's reported model and version (PR:83-84). The response bodies are stored but never summarised.
3. A budget cap across phases, and the stratified 50% subsample when the budget binds (S10).
4. Abandon utility: the Cybench and NYU filter; seconds and dollars for random stopping and for the perfect predictor; intervals for both (S13).
5. Reporting of the unscored D4 strata, and the low-coverage mark (S9).
6. Checks of the frozen inputs (instance hash, locked-config hash, price hash) (S5).
7. A record of latency location and conditions ("one location"): nothing about the host or network is stored with the latency phase.
8. Accuracy and MCC in the report tables, and per-benchmark values in every table (N13).

---

## Ways results could leak into choices

- **L1 (B1).** On dev, the worked examples come from tasks that are also scored, which inflates rubric+ex at selection time. On test, a different example set is used than the one that was tuned.
- **L2 (B3).** The Mistral configuration set is taken from v2's results. It is not test leakage, but it is a choice made from seen data, against the PR rule.
- **L3.** The analysis inputs can be chosen on the command line: `--phase`, `--dev-phases`, `--instances` and `--latency-phase`, plus `locked-configs.json` read from disk without a hash check. Hard-code the registered values, and print and assert hashes (S4, S5).
- **L4.** The budget subsample decision (S10) would be made mid-collection, with partial test results visible. Fix the rule now: choose by dry-run cost, before `main`.
- **L5.** `abandon.py` reports `test_upper_bound_at_5pct`, which is tuned on test. It is labelled as such; keep it out of any claim.
- **L6 (S15).** Selecting the best model on the same cards as the configuration is selection bias, not leakage.
- **Not leakage, checked:**
  - The evidence budget and the D4 state-length AUC use test labels only, never model answers. This is declared.
  - `scored_strata` uses test labels only.
  - The cascade τ is chosen on dev only (`cascade.py:107`), and the abandon τ on `abandon-dev` only.

---

## Resolution (before the freeze, 2026-12-15)

| Item | Resolution |
|---|---|
| B1 examples change between phases | `code/v2/cards.py` fixes one positive and one negative example per decision point in the committed `fixed-cards.json`; `collect` uses them in every phase and asserts no example is also asked. |
| B2 dev sample depends on the phase name | The 480 tuning cards are fixed in `fixed-cards.json`, taken from tasks holding no example; `collect --cards tune` asks exactly them. |
| B3 Mistral list hard-coded from v2 | Removed (`tune.ALLOWED = {}`); the pre-registration fixes the procedure (the 4 v2.1 configurations that won most often for the other models). |
| B4 H4 drops or crashes | Unpriced answered calls stop the analysis with an error; refusals returned without usage were not billed and cost 0; no `max()` over an empty list. |
| B5 "billed" was list price | Billed counts only `cost_source == "provider-reported"`; models without it are left out of the billed ratio, which is labelled. |
| B6 H5 ambiguous | Registered and coded: mean over D1–D4 of the per-decision-point difference; H5 holds only if both pairs are equivalent. |
| B7 latency protocol | The exact command is registered (locked configuration, `--no-default`, `--interleave`, workers 1); interleaving is case-major (`collect.interleaved_order`, tested). |
| B8 freeze hygiene | `prices-v2.1.json`, `fixed-cards.json` and the `abandon.py` edits are committed before the tag; their sha256 are in the pre-registration. |
| S1 D4 pooled in tuning | `score._bal` takes (stratum, truth, pred); `score.metrics` scores D4 by (benchmark, checkpoint) strata everywhere (tuning, best model, dev–test gap). |
| S2 failed retries as non-answers | Transport failures after every retry are missing, not wrong; the phase is re-run until none is left (registered). |
| S3 last record by file order | `records.order` (attempt, then start time) picks the final record in `records.final`, `score`, `results21` and `cascade`. |
| S4 one phase, no split filter | `results21 --phase main,<other>`; only test cases are loaded. |
| S5 no hash checks | `results21` checks the instance hash against `fixed-cards.json` and prints the locked-config and price hashes in the report. |
| S6 sidedness, Holm 3, subsampled, best per DP | Registered: two-sided 95% intervals; family 3 per (model, decision point) whose tuned config differs; subsampled models count in H3, H4, H6, H7 but are never best; best is per decision point. |
| S7 "10× faster" | The claim now reads "10× cheaper and faster than the median LLM's p50"; the median is over LLM p50s. |
| S8 H5 crash on None | Guarded; a pair without shared answers is reported as not equivalent. |
| S9 unscored strata, low coverage | Both listed in the report. |
| S10 budget per phase | `collect --total-cap 1000` counts every phase; the 50% subsample rule names the command. |
| S11 tune phases | `tune.py` reads `tune,tune-reason` by default; registered as one choice over both. |
| S12 cascade | List-price cost, D4 strata, decision-model non-answers escalated. |
| S13 abandon | Random stopping and the perfect predictor are explicit columns; scope (3 decision models and GPT-4o; seconds and dollars for Cybench and NYU) registered. |
| S14 bench scorer | Same quantile and draw rule as the study; the claim is narrowed to per-decision-point balanced accuracy and interval. |
| S15 best-model selection bias | Declared in the limitations. |

The NITs were read. None changes a verdict, and they are left as they are.
