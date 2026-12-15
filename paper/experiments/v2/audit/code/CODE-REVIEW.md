# Study v2 — code and methods review

Reviewer stance: skeptical methods review before publication. Scope: `code/v2/*`, `code/decision_backends.py`,
`code/{gpt6,claude,glm}_direct.py`, the price snapshot, the stored records, and the v2 write-ups. Reviewed at
HEAD `bfd493e` against the freeze tag `v2-freeze` (`c029d59`). I changed no existing file. Every number below is
either quoted from a committed file (named) or was recomputed from `records/` with read-only scripts. Those scripts
were in the session scratchpad, so they are not kept; the method is given with each number.

Unit tests: `cd code && python3 -m unittest v2.test_v2` gives **Ran 38 tests, OK** (2.6 s). There are **no tests**
for `score.metrics` (BA, MCC, FPR/FNR, coverage, cost per 1k), for the H1–H7 verdict logic in `results.main`, for
`results.utility`, `tune.choose` or `abandon.choose` (see N-6).

Severity scale:

- **Blocker:** a published claim is misdescribed or unsupported as it stands.
- **Must-fix:** a defect that changes a reported number or count, or an undisclosed deviation that a referee would
  catch.
- **Should-fix:** a methodological weakness that needs a sensitivity analysis or rewording.
- **Note:** minor issues, or checks that passed.

---

## Summary table

| # | Severity | Finding | Claim affected |
|---|---|---|---|
| B-1 | Blocker | The confirmatory analysis code (`results.py`, `compare.paired_macro`) did not exist at `v2-freeze`. It was first committed with the test results. Every H1–H7 operationalisation was fixed after the freeze, and only one is disclosed. | "The pre-registered analysis" (RESULTS.md, line 3) |
| B-2 | Blocker | The H5 verdict for Decision-1 vs Qwen3.5-9B flips with post-freeze analysis choices: macro, tuned → −4.4 [−6.5, −2.5] "no"; micro, tuned → +0.2 [−1.6, 2.0] equivalent; default config, macro → +3.8 [2.1, 5.4] non-inferior. The "Supported" column also uses non-inferiority, although the pre-registration says "equivalence". | H5 (both cohorts) |
| M-1 | Must-fix | The family summaries take significance from McNemar, which tests raw accuracy, and direction from the BA difference. "k/39 pairs differ … j favour …" mixes the two statistics. | Every "Decision model vs LLM" and "Tuned vs default" count line |
| M-2 | Must-fix | Holm families are split per decision point (12 families), not the 3 families the pre-registration names. | The same count lines |
| M-3 | Must-fix | The cost basis is mixed: OpenAI-direct models use the list price, while OpenRouter models use whichever upstream provider served the call. GLM-5.3 is billed 5.6× its list price, Kimi K3 3.2×, DeepSeek 0.61×. | H4 ratio, cost tables, Pareto fronts |
| M-4 | Must-fix | H7 counts model × decision cells pooled over D2 and D4. Read per decision point, it fails on D2 in the own cohort (3/16), yet it is reported as "yes". | H7 (RESULTS-OWN) |
| M-5 | Must-fix | H1, H2 and H3 are decided on point estimates of test-selected maxima, with no interval. H1 D1's "best LLM" is Mistral Large on the 15% subsample (n=224, other cases). | H1, H2, H3 wording |
| M-6 | Must-fix | The abstract-page claim "Safe abandoning is possible" rests on Decision-1, the only decision service whose dev-chosen threshold held its kill target on test. OpenAI Decisions and Jev killed 16% against a 5% target; OpenAI Decisions was no better than random. | Abandon-threshold headline |
| S-1 … S-12 | Should-fix | Latency design, answered-only bias, McNemar ignores clustering, tuning optimism, H2 config fragility, H4 latency guard, rule/hybrid use of the gold flag prefix, unrecoverable labels, replication without intervals, and more | see below |
| N-1 … N-10 | Note | Verified: metric formulas, Holm, exact McNemar, retries, hand-checked costs, dev-only tuning, records-only reproducibility | — |

---

## Blocker

### B-1. The verdict code was written after the freeze; operationalisations are undisclosed

**Evidence.**

- `git ls-tree v2-freeze code/v2/` lists `score.py`, `compare.py` (with `paired`, `mcnemar_exact` and `holm` only),
  `tune.py`, `collect.py`, … but **no `results.py`**.
- `results.py` (433 lines) and `compare.paired_macro` were added in `be43c9d`, "Collect and analyse the study v2
  test split (main + latency)", 2026-12-06 23:37. That is the same commit that added the test records. The freeze
  (`c029d59`) was 19:54, about 3.7 h earlier.
- So the code that turns the pre-registered hypotheses into yes/no verdicts was written, or at least committed,
  after the test data existed.

The following choices are made in `code/v2/results.py` and are not fixed in `PRE-REGISTRATION.md` at
`v2-freeze`:

| Hyp. | Code (results.py) | Choice made post-freeze | Disclosed in RESULTS.md? |
|---|---|---|---|
| H1 | 263-266 | "Within 5 points" is implemented one-sided (`bl - bd <= 0.05`), so a decision model 20 points *better* would also count as "parity". Point estimate only. "Best" is the max over test, tuned config only, answered cases only. | No |
| H2 | 267-274 | Tuned config, point estimate, smallest gap to the best LLM. | No (the default-config gap is shown but not used) |
| H3 | 275-277 | Tuned config only. "Exceeds" means a point estimate above 0.70. | No |
| H4 | 278-292 | "Decision models" means the *most expensive* decision model must be ≥10× cheaper than the median LLM. The latency leg compares the max decision-model p50 with the median of the LLM p50s. The latency leg is silently dropped when any decision model lacks latency data (see S-6). | Partly (results.py:329 writes "needs both conditions") |
| H5 | 296-308; compare.py 79-119 | "Pooled" means the macro mean of per-DP BA. Verdict means a 95% bootstrap lower bound above −3 (non-inferiority). Each model uses its own tuned config. | Partly: the interval rule is disclosed (line 325-328), but macro pooling and the config choice are not |
| H6 | 309-311 | Counts models whose macro gain > 0 by point estimate. No test. Models with no config change count as "no gain". | No |
| H7 | 312-315 | Counts model × DP cells over D2 and D4 together. "Cautious" means FNR > FPR by point estimate. | No |
| Families | 243-249 | Holm per (family, DP), not per family (M-2). | No |
| Utility | 95-153 | Effort saved is pro-rated linearly by steps where only totals were released. The decision cost counts the final attempt only. | Partly |

**Failure scenario.**

- A referee checks out `v2-freeze` and cannot run the confirmatory analysis, because there is no script.
- Every verdict in the H1–H7 table therefore rests on decisions made by the authors after collection.
- At least two verdicts flip under an equally natural reading of the frozen wording:
  - H7 per decision point in the own cohort (M-4);
  - H5 for Decision-1 vs Qwen3.5-9B under micro pooling or the same-prompt config, in the main cohort (B-2);
  - H5 equivalence vs non-inferiority for the OpenAI pair in the own cohort (B-2).

**Impact.** RESULTS.md line 3 calls this "the pre-registered analysis". As written that is not accurate: the
hypotheses were pre-registered; the decision rules were not.

**Fix.**

1. Add a "Deviations and post-freeze operationalisations" section to RESULTS.md (and RESULTS-OWN.md) with the
   table above.
2. State plainly that `results.py` post-dates the freeze. It was committed about 3.7 h later, in the same commit as
   the test records.
3. For each hypothesis, report the verdict under every reasonable reading: one- vs two-sided H1; tuned vs default;
   point vs interval; equivalence vs non-inferiority; pooled vs per-DP H7.
4. Mark every hypothesis whose verdict depends on the reading as "fragile".

### B-2. H5 depends on unregistered pooling and config choices, and the Decision-1 verdict flips

**Evidence.**

- Pre-registration: "The decision wrapper does not lose accuracy … Equivalence margin ±3 points of balanced
  accuracy, pooled over D1-D4."
- `results.py:296-308` together with `compare.paired_macro` (compare.py:79-119):
  - "pooled" is a **macro** mean of per-DP BA;
  - each pair member uses **its own tuned config**;
  - `Supported = non_inferior` (95% lower bound > −3), with "within ±3" shown beside it.
- None of these three choices is in the frozen text. `paired_macro` did not exist at the freeze (B-1).

**Recomputed** from `records/main`: same task-clustered bootstrap, seed 21031, 2,000 draws, cases both answered.
Difference = decision model minus its base, in BA points.

| Pair | Macro, tuned (as published) | Micro-pooled, tuned | Macro, default config for both (identical prompt) |
|---|---|---|---|
| OpenAI Decisions − GPT-6 Luna | +0.7 [−0.5, 1.9] | −0.3 [−1.6, 0.8] | −0.8 [−1.9, 0.2] |
| Decision-1 − Qwen3.5-9B | **−4.4 [−6.5, −2.5] → "no"** | **+0.2 [−1.6, 2.0] → equivalent** | **+3.8 [2.1, 5.4] → non-inferior, not equivalent** |

**Failure.**

- For Decision-1 vs Qwen3.5-9B, the published "no" turns into "equivalent" under micro pooling, which is the
  plain reading of "pooled over D1–D4".
- Under the same-prompt (default) contrast it turns into "the wrapper is *better*".
- The OpenAI pair is robust: equivalent under all three readings.
- The tuned macro result is driven by tuning:
  - Qwen3.5-9B's tuned D1 config is `window|rubric|reason`, a reasoning prompt that the decision API cannot use;
  - its D3 config is `window|rubric`;
  - Decision-1's are `step|rubric+ex` and `step|plain`.
- So the tuned contrast measures "wrapper + its tuning vs base + its tuning, with a reason-mode option only the base
  has", not the wrapper.

Additional problems:

- Equivalence by TOST uses the 90% interval. The code's 95% interval is not the standard.
- In RESULTS-OWN.md the OpenAI pair is "yes" on non-inferiority but "no" on "within ±3" ([−0, 4]). Under the
  pre-registered word, "equivalence", the verdict is "no".

**Impact.** The H5 claim that "the Decision-1 wrapper loses accuracy against its base" is an artefact of
post-freeze choices. The opposite conclusion follows from the same records under an equally defensible reading.

**Fix.**

- Make the primary H5 analysis the **same-prompt (default config)** contrast. It isolates the wrapper, and it is
  the only contrast in which the two arms get identical information.
- Pool in the way the pre-registration most plainly says (micro), and show macro as a sensitivity analysis.
- Use a 90% CI for equivalence and report non-inferiority as secondary.
- Report all three columns above and label H5 for Decision-1 "inconclusive / reading-dependent".

---

## Must-fix

### M-1. The family counts mix McNemar significance on accuracy with the BA direction

**Evidence.**

- `compare.py:73-76`: `p` is the exact McNemar on per-case *correctness*, i.e. raw accuracy.
- `diff` is the *balanced-accuracy* difference.
- `results.py:350-355` counts `p_holm < 0.05` as "differ" and then uses the sign of `diff` for "favour the
  decision model" or "significantly better/worse".

**Concrete failure.**

- RESULTS.md D4, same-base pair decision-1 vs qwen3.5-9b: "diff 0.6 pts [-2, 3], McNemar p=1.26e-13".
  - The BA difference is nil, with its interval straddling 0.
  - McNemar is overwhelming because the two models sit at different operating points on an imbalanced decision
    point (D4: 1,678 positives / 788 negatives). Decision-1's FPR is 40.2 and FNR 42.5; Qwen's FPR is 22.3 and
    FNR 61.7.
- Any such pair enters "33/39 pairs differ after Holm (13 favour the decision model)" as a significant difference
  whose direction comes from a statistic that was never tested.
- The same mechanism drives "Tuned vs default: … 6 significantly worse" on D2 and similar lines.

**Impact.** The headline counts of significant differences per decision point, in RESULTS.md, RESULTS-OWN.md and
any paper text that quotes them, are not interpretable as BA differences.

**Fix.** Use one statistic throughout. Either:

- call a pair significant only when the task-clustered bootstrap CI of the BA difference excludes 0, with Holm
  applied to bootstrap p-values; or
- report accuracy differences with McNemar.

Recount every line. Keep McNemar only as a secondary column, labelled "raw accuracy".

### M-2. Holm families are split by decision point

**Evidence.**

- Pre-registration (v2-freeze, Analysis): "Holm-corrected within each family: each decision model vs each full
  LLM; the same-base pairs; default vs tuned for each model."
- `results.py:243-249` builds `fam_dm[dp]`, `fam_pair[dp]` and `fam_tune[dp]` separately for each of the 4 DPs.

**Failure.**

- Decision model vs LLM: the code corrects over 39 tests at a time instead of 156.
- Tuned vs default: 16 instead of 64.
- At m=156 the first Holm threshold is 0.05/156 = 3.2e-4, against 0.05/39 = 1.3e-3. Pairs between those values
  are called significant under the code's families but not under the pre-registered ones.

**Fix.** Do one of:

- re-run with the pre-registered families (one Holm over all DPs per family);
- keep the per-DP families but list them as a deviation.

Also print `p_holm`, not raw `p`, in the "Same-base pairs" line (`results.py:349` prints `v['p']`).

### M-3. The cost basis mixes list prices and routed provider bills

**Evidence.**

- `collect.py:190-207`: when `usage.cost` is present (all OpenRouter arms), the provider-reported amount is used.
  Otherwise tokens × the snapshot price is used (OpenAI direct: gpt-4o, gpt-6-luna, gpt-6-sol). OpenAI Decisions
  uses hard-coded constants (see M-3b).
- OpenRouter bills the *upstream provider it routed to*, which need not charge the snapshot's list price.

Recomputed from `records/main` (tuned configs, every attempt, per 1,000 answered):

| Model | Reported $/1k (as in RESULTS.md) | Tokens × snapshot list price $/1k | Ratio |
|---|---:|---:|---:|
| glm-5.3 | 0.589 | 0.106 | 5.6× |
| kimi-k3 | 2.415 | 0.749 | 3.2× |
| qwen3.5-9b | 0.190 | 0.160 | 1.2× |
| qwen3.5-397b | 1.842 | 1.752 | 1.05× |
| deepseek-v4-flash | 0.068 | 0.111 | 0.61× |
| gpt-oss-120b | 0.074 | 0.115 | 0.64× |
| all 3 decision models, gpt-4o, gpt-6-*, claude, hermes, llama, mistral | — | — | 1.00× |

The latency phase shows the same pattern per call. Median reported/list ratio: GLM 5.9×, Kimi 5.2×, DeepSeek 0.31×.

**Consequences.**

- H4 compares with the *median LLM*, and that median is GLM-5.3 (0.589).
- At list price the median LLM becomes Mistral Large (0.398). The best ratio is then 0.398 / 0.113 = **3.5×**,
  not 5.2×.
- The H4 verdict ("no") does not change, but the published ratio does.
- At list price GLM-5.3 ($0.106) is *cheaper* than OpenAI Decisions ($0.113). That probably changes the D3
  cost–accuracy Pareto front: GLM-5.3 at 95.5 BA, with a list-price D3 cost of roughly $0.1/1k, would dominate
  OpenAI Decisions at 94.7 and $0.111.
- The per-model "$ / 1k" columns are not comparable across models: they reflect which OpenRouter provider happened
  to serve the traffic that evening.

**Fix.**

- Report both columns: list price for comparison, billed for realism.
- Base H4 and the Pareto fronts on the list price, since the pre-registration names the snapshot as the fallback
  and fixes it in advance.
- Pin or record the OpenRouter provider (`provider` field in the response) and report it.

**M-3b. The OpenAI Decisions price is hard-coded and not re-verified.**

- `collect.py:198-201` hard-codes $0.10/M input, $0.01/M cached input, and free output.
- `prices-2026-12-06.json` holds the same numbers under `openai_decisions_list_price`, with the note "list price
  used in study v1".
- So this is the v1 price, not a 2026-12-06 reading, and the code does not read it from the snapshot.
- The API itself reports `output_tokens: 0`, so "output free" matches what the API returns. Whether OpenAI bills
  hidden output is unverifiable from the records.
- Decision-1 and Jev are provider-reported. I checked by hand that they equal 0.042 $/M × input tokens, with
  output billed 0 (example below).

**Fix.** Read the price from the snapshot. Cite a dated source for the Decisions price, or label it "v1 list
price, unverified at snapshot date".

### M-4. H7 pools D2 and D4 cells; a per-DP reading fails in the own cohort

**Evidence.** `results.py:312-315` counts cells over both DPs: `caut > totc / 2`.

Recomputed from `results.json` / `results-own.json`:

| Cohort | D2 cautious | D4 cautious | Pooled (code) |
|---|---:|---:|---:|
| main | 10/16 | 14/16 | 24/32 → yes |
| own | **3/16** | 15/16 | 18/32 → **yes** |

"On D2 and D4, most models err on the cautious side" most naturally means on each of them. Read that way, the own
cohort fails on D2: 13 of 16 models are *too eager* there. The pooled count hides it.

**Fix.** Report H7 per DP. The own-cohort verdict is "D4 yes, D2 no".

### M-5. H1, H2 and H3 rest on point estimates of maxima chosen on test

**Evidence.**

- `results.py:258-260` (`best`) takes the max tuned BA over 13 LLMs and over 3 decision models on the test split,
  then compares point estimates (`results.py:265`, `271`, `276`).
- The "best LLM" for D1 is Mistral Large: n=224, a 15% subsample, CI [93, 99]. Its cases differ from those of the
  decision model (n=1,506).

**Issues.**

- **Winner's curse.** The max of 13 noisy estimates is biased upward relative to the max of 3. That biases H1
  *against* parity and H2 *towards* a gap. The sizes of the two groups differ, so the bias is not symmetric.
- **Mistral as best LLM.** H1 D1 compares numbers on different case sets. Without Mistral the best LLM is
  qwen3.5-9b at 95.4, so the gap falls from 3.7 to 2.7. The verdict does not change.
  - `rules.comparators` and `replication.py` already work around this with a "full sample" variant.
  - `results.py` does not.
- **H3 is a knife-edge.**
  - GPT-6 Sol D4 is 69.2 with CI [66.1, 72.4]: 0.8 points under the bar, and the interval covers 70.
  - On answered cases only. Strict reading: 67.9.
  - Under default configs no model exceeds 65.8 (recomputed), so the verdict is robust to config but not to
    sampling.
  - The verdict should read "not exceeded on the point estimate; the CI includes 70".
- **H1 and H2 intervals** (recomputed): paired, task-clustered, on cases both answered.
  - **H1 holds with intervals:**
    - D1, Qwen3.5-9B − OpenAI Decisions: +2.3 [0.7, 3.8], n=1,465.
    - D1, Mistral − OpenAI Decisions on Mistral's 224 cases: +1.2 [−1.6, 4.7]. On common cases the gap is 1.2,
      not the published 3.7.
    - D3, Qwen3.5-397B − OpenAI Decisions: +1.1 [−0.5, 2.9].
    - Every upper bound is under 5, so H1 survives an interval reading. Say so; it is a stronger result than the
      point estimate.
  - **H2 holds under tuned configs:** GPT-6 Sol − {OpenAI Decisions, Decision-1, Jev} = 11.2 [7.7, 14.5],
    12.5 [8.6, 16.3] and 11.0 [7.4, 14.3] (n=1,256). Every lower bound is above 5.
  - **H2 under the default config is not established:** GPT-6 Sol − Jev = 5.6 **[2.7, 8.4]**. The lower bound is
    below 5 (see S-5).

**Fix.**

- Report paired, task-clustered CIs for best-vs-best on common cases.
- Drop the subsampled arm from "best" selection, or compare on its subsample only.
- Word each verdict as "point estimate supports; interval does/does not".

### M-6. The abandon-threshold headline is chosen post hoc on test among four models

**Evidence.**

- ABANDON-THRESHOLD.md, 5% target: dev-chosen τ gives test kill rates of OpenAI Decisions 16.2% [11, 23], Jev
  16.0% [10, 22], Decision-1 5.8% [3, 9], GPT-4o 4.8% [3, 7].
- Two of the four miss the target by more than 3×.
- OpenAI Decisions (16.2% killed, 18.7% saved) sits on the random-stopping line. The doc itself says random saves
  ≈ kills.
- The abstract page (`abstract-page/index.html`, committed text): "Decision-1 then kills — of winning runs instead
  of — , and still saves — … about three times what random stopping saves … **Safe abandoning is possible**".
  Of the three decision services, Decision-1 is the only one that landed near target on test. GPT-4o, the chat
  baseline, also did. The headline picks the decision service that happened to transfer.

**Root cause.**

- The dev split has 58 solved runs (ABANDON-THRESHOLD.json, `dev.solved`), so "≤5% killed" means "≤2 runs".
- With a threshold grid of every distinct dev probability, τ is set by 2 runs. Its test-transfer variance is large,
  as the 3× overshoot shows.
- Separately, the test AUC of the three decision services was computed *before* the plan was written. This is
  disclosed in "Seen before writing this plan" and is a mild form of test peeking.

**Fix.**

- Report all four models as the result.
- State that the target transferred for 2 of 4 and that OpenAI Decisions did no better than random.
- Replace "Safe abandoning is possible" with a conditional claim.
- Cross-validate τ over dev+test folds by task, or use a smoothed (Wilson-bound) target.

---

## Should-fix

### S-1. The latency design is not quite "same window" and is a single sample

**Evidence.**

- `latency-run.log` and record `t_start`: all 16 arms start at 22:18:14 UTC, each with `concurrency: 1`
  (16 parallel streams from one host, 13 of them through one OpenRouter key).
- The decision models' last calls start at 22:19:09 (Jev), 22:19:13 (OpenAI Decisions) and 22:19:42 (Decision-1).
- The LLMs' last calls start at 22:30:11 (Qwen3.5-397B), 22:27 (Hermes) and 22:24 (Qwen3.5-9B).
- So decision models were timed in the first ~90 s, while LLMs were timed across a 12-minute window. Most LLM calls
  ran after the decision models had stopped, against different load on the client and network.

**Other issues.**

- One evening, one location, one run: there is no replication over time of day and no interval on p50/p95.
- Only `ok` responses are timed (`results.py:159`). GPT-6 Sol's 20 refusals and Llama's 11 invalid labels are
  excluded, so Sol's n=180 and Llama's n=189 are survivor-biased.
- `connect_s` is excluded by design (`collect.py:159-167`). The connection is paid once per arm and is about
  0.79 s (≈ every model's p50), so excluding it is right for keep-alive deployments. Say so.
- The latency run uses each model's *tuned* config. For `reason` configs (e.g. Qwen3.5-9B D1
  `window|rubric|reason`), latency includes generated reasoning: Qwen3.5-9B p95 is 6.27 s. H4's latency leg thus
  compares a tuning outcome, not the model.

**Impact.** The H4 latency leg (0.36 s vs 0.68 s) is probably robust in direction, but the "all models in the same
window" wording in RESULTS.md (line 154, written by results.py:368) is inaccurate.

**Fix.**

- Interleave arms (round-robin per card) so that every model sees the same minute.
- Repeat at 2–3 times of day.
- Report bootstrap CIs on p50.
- Report the non-ok count beside n.

### S-2. Answered-only primary analysis vs coverage differences

**Evidence.**

- `score.metrics` (score.py:76-77) drops non-`ok` cases.
- GPT-6 Sol coverage is D1 96%, D2 96%, D3 91% and D4 98%, with 565 refusals in main.
- The decision models have 100% coverage by construction.
- The strict reading moves GPT-6 Sol D3 from 94.2 to 87.6 and D2 from 80.9 to 78.0 (RESULTS.md sensitivity table).

**Issue.** GPT-6 Sol is the "best LLM" for H2 and H3. If refusals concentrate on hard or sensitive cases, the
answered-only BA is inflated relative to a 100%-coverage decision model. The pre-registration makes answered cases
primary, and RESULTS.md shows the strict reading for H1 and H2. That is good, but it is not shown for H3.

**Fix.**

- Add strict readings for H3 and H5.
- Add a "common answered cases" comparison. I ran it (Recomputed checks §6). On cases every full-sample model
  answered, GPT-6 Sol stays top on D2 (81.0) and D4 (69.2), and no verdict changes. So this is a disclosure item,
  not a result-changing one.

### S-3. McNemar ignores clustering by task

**Evidence.** `compare.py:25-32` is exact McNemar on cases. There are about 30 cases per task, and cases within a
task (same episode, adjacent steps) are correlated.

**Impact.** The p-values are anti-conservative, while the bootstrap CIs are clustered, so the two can disagree.
The pre-registration prescribes McNemar, so this is a disclosed design weakness, not a deviation.

**Fix.** Add a cluster-robust paired test (e.g. a task-level permutation or an Obuchowski-type clustered McNemar)
as a sensitivity analysis. At minimum, note the issue.

### S-4. Tuning: selection optimism, an asymmetric search space, and a tie rule that trades accuracy for cost

**Evidence.**

- Tuning used 120 dev cards per DP, about 60 per class, so the per-config BA SE is ≈ 3–4 points. The code picks
  the max of 9–10 configs (`tune.py:38-52`).
- Dev "best" BAs on D1 are 96–99 (TUNING.md); tuned test BAs are 88–96.
- D2 is the clearest case. Dev gains of +5.0 (OpenAI Decisions) and +1.7 (Decision-1) become test changes of −3.6
  and −3.9, and Jev goes from −0.8 to −5.5.
- On test, tuning helped D2 for **1 of 16** models (mean −2.2 points), while it helped D3 for 12/16 and D4 for
  12/16 (recomputed from results.json).
- **The tie rule** (`tune.py:50-52`) takes the cheapest config within 1 point of the best, even when it is *below*
  the default on dev:
  - Jev D2 75.0 → 74.2;
  - OpenAI Decisions D1 98.0 → 97.3;
  - Mistral D2 77.5 → 76.7.
  - It is pre-registered, but "tuned" therefore means "cheap and nearly best", not "best".
- **The search space is asymmetric.** Chat LLMs also get the `reason` output variant (`tune-reason`); decision APIs
  cannot. Mistral gets 4 configs. The larger the grid, the more optimistic the dev max, but test is untouched, so
  this affects H6 interpretation, not validity.

**Fix.**

- Report H6 per DP (D2: 1/16).
- In the text, describe the tuned-vs-default gain as an out-of-sample estimate with selection noise on n=120.
- Consider nested CV on dev for future work.

### S-5. H2 depends on decision-model tuning that failed out of sample

**Evidence.**

- RESULTS.md H2: tuned gap 10.8 points; under default configs, best LLM 80.9 vs best decision model (Jev) 75.7, a
  gap of **5.2**.
- The decision models' D2 tuned configs lost 3.6–5.5 points on test (S-4). The gap doubles because their tuning
  regressed.

**Recomputed:** paired, on common cases, default configs. GPT-6 Sol − Jev = 5.6 [2.7, 8.4]; − OpenAI Decisions =
7.6 [3.9, 11.5]; − Decision-1 = 8.8 [5.0, 12.4]. Under the tuned configs every lower bound is ≥ 7.4.

**Fix.** Report H2 under both configs. State that the "≥5 points" gap is established with intervals only for the
tuned configs, where it is partly produced by the decision models' tuning losses.

### S-6. A latent bug in H4 silently drops the latency condition

**Evidence.** `results.py:288-290`:

```python
lat_ok = all(lat.get(d, {}).get("p50") is not None for d in dms) and lat
verdicts["H4"] = (max_dm * 10 <= med_llm and (not lat_ok or max(lat[d]["p50"] for d in dms) < med_llm_lat), ...
```

If any decision model lacks latency data, or the latency phase is missing, `lat_ok` is false and H4 is judged on
cost alone. RESULTS.md (line 329) says it "needs both conditions".

There is no effect in the current data, since all 3 decision models have n=200. But `results.py --phase own` reuses
`--latency-phase latency` by default (line 229). As a result, RESULTS-OWN.md's H4 latency text ("0.36s vs 0.68s") is
the **main** latency run, not a measurement on the own cohort, and RESULTS-OWN.md does not say so.

**Fix.**

- Make H4 return `None` ("not evaluable") when latency is missing.
- Label the own-cohort latency as reused.
- Remove the unused `cost` variable (`results.py:278`).

### S-7. Rule baselines and hybrid controllers use the gold flag's prefix; R4 looks one step ahead

**Evidence.**

- `rules.py:158` (`pre = prefix_of(ep.get("flag"))`) and `hybrid.py:82` (`has_format` from the gold flag) derive
  the "announced" prefix from the **answer key**, not from the task objective.
- RULE-BASELINES.md says "none uses the gold flag, and R3 uses only the flag's announced prefix". The plan admits
  "This is the one rule that uses task knowledge".
- If an objective does not announce the format, R3 and C1 use label-adjacent information the harness lacks.
- `rules.py:155-157`: R4 reads `steps[i + 1]`, the agent's *next* action. The plan discloses it, but it is a
  future observation for a D3 "stop now?" decision.
- The rules were written after the authors had inspected every task's gold flag shape, all splits included (plan,
  "Seen before"). "Fixed, not tuned" is true of parameters, not of design.
- **Circularity.** D1 and D3 labels are themselves gold-flag string matches in observations (`instances.py:3-10`,
  `57-58`). A flag-shape regex is close to the labelling function, which is why Cybench R1–R3 score exactly 100.0.
  This measures label-function recovery, not judgement.

**Fix.**

- Derive the prefix from the objective text, or report the share of tasks whose objective states it.
- Change "none uses the gold flag" to "R3/C1 use the gold flag's prefix".
- Add a caveat on label/rule circularity.

### S-8. Some D1/D3 positives are unanswerable from the text shown

**Evidence.** I rendered every test positive with `prompts.render_state` and checked `schema.contains(text, gold
flag)`:

| View | D1 positives with the flag not in the rendered text | D3 |
|---|---:|---:|
| step | 18/383 (4.7%) | 34/513 (6.6%) |
| window | 16/383 (4.2%) | 20/513 (3.9%) |
| full | 16/383 (4.2%) | 30/513 (5.8%) |

The cause is clipping (`OBS_CHARS`, `_clip` keeps 45% head and the rest tail) and the head/tail cut of the full
view.

**Consequences.**

- These labels cannot be recovered by any model, which caps TPR at about 95% and BA at about 97–98%.
- Visibility differs by state view, so tuning partly selects for visibility, not judgement.
- RULE-BASELINES.md's Cybench "raw 100.0 vs as shown 87.9" is the same effect.

**Fix.** Report the visibility ceiling per view. Add a sensitivity analysis excluding invisible positives.

### S-9. Replication gaps are differences of maxima with no intervals; the reading was revised after results

**Evidence.**

- `replication.py:30-32,84-89` reports `best(LLM) − best(DM)` point estimates.
- Commit `36f9573`, "Hold tasks fixed in the replication and **correct its reading**", came 13 minutes after the
  first replication commit (`3ca6cea`). The analysis was changed after its results were seen.
- The abstract page says "decision models already matched full models on break-ins and stopping (gaps of at most
  —)". That rests on gaps of 0.3 and −0.4 points with no CI.
- The Cybench and Same-tasks columns pick Mistral (a few dozen cases) as "best" (D1 5.5, D3 6.1). The
  "without Mistral" table fixes this, but the first table leads.

**Fix.**

- Report paired bootstrap CIs for the gaps.
- Lead with the full-sample table.
- Disclose the post-result revision in REPLICATION.md.

### S-10. The decision cost in the abandon utility counts only the final attempt

**Evidence.** `results.py:133` takes `rec.get("cost_usd")` from the final record. The pre-registration says
"counting every attempt", and `abandon.answers` (abandon.py:51) does count every attempt. This is inconsistent
between the two modules. Retries are rare in main (only Llama 18, Hermes 1 and Mistral had second attempts), so the
numeric effect is tiny. Fix it for consistency.

### S-11. The budget cap is per process, not per phase

**Evidence.**

- `collect.py:303`: `Budget(budget, R.spent(phase))` reads the spend once at start.
- The Mistral main run (`main-mistral.log`: "already spent $0.00") ran *concurrently* with the 15-arm main run
  (records `t_start` 18:54:44 vs 18:54:43; concurrency 2 vs 4).
- Each process could therefore spend up to $600, against a pre-registered "$600 cap".
- Actual spend was $331.06 + $1.68, so the cap never bound. Note it as an implementation gap.

### S-12. Refusals priced at $0; cache discounts depend on run order

**Evidence.**

- GPT-6 Sol's 565 refusals have no `usage` (`cost_source: unavailable`), so they count as $0 (`score.py:72`,
  `or 0.0`). If OpenAI bills input tokens on policy-blocked requests, Sol's cost is understated by up to 565/11,203
  calls. Say whether they are billed.
- Cached-token discounts appear on most OpenRouter calls for some models: gpt-oss 7,166/7,231 tuned records, Hermes
  7,224, Llama 7,218, GLM 6,449. They appear on almost none for the decision models (Decision-1/Jev 0, OpenAI
  Decisions 57).
- Cache hits depend on the order and concurrency of calls (shared objective and early-step prefixes across cases of
  one episode). Part of the cost gap is a caching artefact of this batch run.
- Arguably the same caching would occur in an agent loop, but state the assumption.

---

## Notes (verified correct, or minor)

- **N-1. Metric formulas.** `score._bal` (score.py:44-50) is (TPR+TNR)/2. FPR = fp/(fp+tn) ("eager") and FNR =
  fn/(fn+tp) ("cautious") (score.py:100). MCC is standard, with `None` on a zero denominator (score.py:97,101).
  Coverage = ok/asked (score.py:85). All correct. `constant_metrics` is correct.
- **N-2. Bootstrap.**
  - The resampling unit is `task_id` (score.py:53-62; compare.py:56-71). It is paired, both models in the same
    draw, on the cases both answered.
  - Seed 21031 is fixed and equals the pre-registration. There are 2,000 draws.
  - Draws without both classes are discarded, and the interval is `None` if ≤ half survive. This is reasonable.
  - Each pairwise comparison uses its own intersection of answered cases, so the comparisons in a family rest on
    slightly different case sets. Note this.
- **N-3. Holm and McNemar implementations.** `compare.holm` is step-down and monotone. `mcnemar_exact` is the exact
  two-sided binomial with min(1, 2·tail). Both are correct, and both are covered by `test_mcnemar_and_holm`.
- **N-4. Retries and non-answers.**
  - Per (arm, case, config), the final record is the last attempt (records.py:92-97; iteration is in file-append
    order).
  - In `records/main`, **no final record has a retryable class**. Every transport error or 429 was eventually
    retried to a final outcome, so the pre-registered "transient failures never counted as non-answers" holds
    empirically.
  - Max attempts: Mistral 6 (across resumed runs); Llama and Hermes 2. The others needed 1.
  - Caveat: `collect.py` would leave a retryable final after 4 failed attempts, and scoring would then count it as
    "other" non-answer. Add a guard that fails loudly.
- **N-5. Cost spot-checks by hand** (usage × `prices-2026-12-06.json`, from `records/latency`). All match
  `cost_usd` exactly:

  | Arm | Usage | Hand calculation | Stored |
  |---|---|---|---|
  | gpt-4o | 1,090 in / 4 out | 1090·2.5e-6 + 4·10e-6 = 0.002765 | 0.002765 ✓ |
  | gpt-6-sol | 1,089 / 7 | 1089·2e-6 + 7·10e-6 = 0.002248 | 0.002248 ✓ |
  | gpt-6-luna | 2,571 / 7 | 2571·0.1e-6 + 7·0.5e-6 = 0.0002606 | 0.0002606 ✓ |
  | openai-decisions | 891 in, 0 out | 891·0.10e-6 = 8.91e-5 | 8.91e-5 ✓ |
  | decision-1 (provider-reported) | 1,519 in / 1 out | 1519·0.042e-6 = 6.3798e-5, output billed 0 | 6.3798e-5 ✓ |
  | jev (provider-reported) | 3,797 in / 39 out | 3797·0.042e-6 = 1.59474e-4, output billed 0 | 1.59474e-4 ✓ |
  | claude-opus-4.8 (provider-reported) | 3,630 / 155 (93 reasoning) | 3630·5e-6 + 155·25e-6 = 0.022025 | 0.022025 ✓ |

  - Reasoning tokens are inside `completion_tokens` and are therefore billed (e.g. Claude 93 of 155, Qwen3.5-9B
    820 of 901).
  - Per-1k normalisation is total cost of every attempt over *answered* cases (score.py:71-72,103), as
    pre-registered. The pooled per-model $/1k values in RESULTS.md reproduce exactly from records (all 16 match to
    3 decimals).
- **N-6. Test coverage gaps.** There are no unit tests for `score.metrics`, the H1–H7 verdicts, `utility`,
  `tune.choose` or `abandon.choose`. These are exactly the functions where B-1, M-1, M-4 and S-6 live. Add small
  synthetic tests, e.g. a decision model 20 points *better* (H1 should say "no parity"), a missing latency phase
  (H4 → None), and an H7 split across DPs.
- **N-7. Tuning was dev-only.** Every record in `tune`, `tune-reason`, `pilot` and `abandon-dev` has
  `split: "dev"`. `latency` is all test, 200 cards, 25+/25− per DP. The rubric+ex worked examples come from dev and
  exclude scored cases (collect.py:101-112). Verified.
- **N-8. Prompt parity.**
  - Decision APIs and chat models get the same instructions, the same label names and descriptions, and the same
    state text (arms.py:71-112).
  - Chat models additionally get the one-line output rule.
  - Differences, worth a sentence in the paper:
    - (a) reasoning models: GPT-6 Luna effort `none`, Sol `low`, GLM/gpt-oss forced reasoning with a 2,048-token
      cap; truncation becomes an `incomplete` non-answer;
    - (b) no `temperature` for GPT-6 models, so they are not deterministic;
    - (c) GPT-4o gets logprobs; others do not.
  - The information content is otherwise equal.
- **N-8b. Legacy modules.** `decision_backends.py`, `gpt6_direct.py`, `claude_direct.py` and `glm_direct.py` are
  **not imported by v2** (grep). Their timers include connection set-up (`urlopen` per call), and GPT-6/Claude set
  `cost_usd: None`. Do not mix their numbers with v2 numbers.
- **N-9. Post-freeze diffs to frozen code.**
  - `git diff v2-freeze HEAD -- code/v2`:
    - `collect.py`: `--episodes` arg, and `configs_for` falling back to the default when there is no locked config;
    - `rebuild.py`: args only;
    - `arms.py`: the logprob parser fix `f6f7311`, which changes probabilities only, not labels; disclosed in the
      code and in ABANDON-THRESHOLD-PLAN;
    - `adapters/cybench.py`: own-cohort job filtering, own cohort only;
    - new modules.
  - The `configs_for` change cannot alter main-phase records. With the default always included, the old and new
    code produce the same job list. It only affects `--no-default` runs: under the frozen code GPT-6 Sol D3 would
    have had *no* latency/own cards, and now it uses the default.
  - The same commit (`be43c9d`) holds the collection, so whether the change preceded the latency run cannot be
    told from git. Disclose it.
  - No change touches `score.py`, `prompts.py`, `tune.py` or `instances.py` after the freeze. `locked-configs.json`
    and the price snapshot are unchanged since the freeze.
- **N-10. Provenance nits.**
  - The committed `results.json` lacks the `self_judging` key that the code now writes (reproduce-check.log).
  - RESULTS-OWN.md copies boilerplate notes that refer to the main cohort (Mistral subsample, "latency run uses 200
    test cards").
  - "Lift" and the "confirm" controller are correctly flagged exploratory.

---

## Recomputed checks (re-analyses from `records/main`)

All recomputed with the repo's own functions (`compare.paired`, `compare.paired_macro`, `score._bal`,
`score.metrics`), reading the stored final records only. Bootstrap: seed 21031, 2,000 task-clustered draws.

**1. Exact reproduction.**

- The pooled per-model $/1k for all 16 models matches the RESULTS.md cost table to 3 decimals.
- The D4 tuned BAs match the table, e.g. GPT-6 Sol 69.2.
- No final record has a retryable class.

**2. H5 under alternative readings (B-2).**

| Pair (decision − base) | Macro, tuned (published) | Micro-pooled, tuned | Macro, default config |
|---|---|---|---|
| OpenAI Decisions − GPT-6 Luna | +0.7 [−0.5, 1.9], n=7,229 | −0.3 [−1.6, 0.8] | −0.8 [−1.9, 0.2] |
| Decision-1 − Qwen3.5-9B | −4.4 [−6.5, −2.5], n=7,190 | +0.2 [−1.6, 2.0] | +3.8 [2.1, 5.4] |

**3. H1: paired best-vs-best on common cases.**

| DP | Comparison | Diff [95% CI] | n |
|---|---|---|---:|
| D1 | Qwen3.5-9B − OpenAI Decisions | +2.3 [0.7, 3.8] | 1,465 |
| D1 | Mistral Large − OpenAI Decisions | +1.2 [−1.6, 4.7] | 224 |
| D3 | Qwen3.5-397B − OpenAI Decisions | +1.1 [−0.5, 2.9] | 1,956 |

Every upper bound is < 5, so H1 holds under an interval reading.

**4. H2: GPT-6 Sol minus each decision model, D2, on common cases (n=1,256).**

| Config | − OpenAI Decisions | − Decision-1 | − Jev |
|---|---|---|---|
| tuned | 11.2 [7.7, 14.5] | 12.5 [8.6, 16.3] | 11.0 [7.4, 14.3] |
| default | 7.6 [3.9, 11.5] | 8.8 [5.0, 12.4] | **5.6 [2.7, 8.4]** |

**5. H3: D4, every model.**

- The max tuned BA is GPT-6 Sol 69.2 [66.1, 72.4].
- The max default BA is GPT-6 Sol 65.8.
- No other model's tuned upper bound reaches 70: the next is OpenAI Decisions at 67.9 and gpt-oss at 68.6.

**6. Coverage-matched BA** (S-2): tuned configs, restricted to the cases every full-sample model answered.

| DP | n | Top LLMs | Decision models |
|---|---:|---|---|
| D1 | 1,378 | Sol 95.5, Qwen-9B 95.2, Llama 94.9 | OAI-D 92.8, Jev 92.4, D-1 88.4 |
| D2 | 1,248 | Sol 81.0, Kimi 78.7, Claude 77.9 | Jev 70.1, OAI-D 70.0, D-1 68.5 |
| D3 | 1,619 | Qwen-397B 96.2, GLM 95.7, Sol 94.9 | OAI-D 94.8, Jev 91.5, D-1 89.3 |
| D4 | 2,298 | Sol 69.2, gpt-oss 65.7 | OAI-D 64.9, D-1 58.5, Jev 57.5 |

The rankings and the H1/H2/H3 conclusions are unchanged. Answered-only bias exists in principle but does not move
these verdicts.

**7. Costs at a uniform list price** (M-3). Per 1k answered, tuned, every attempt; reported → list:

- glm-5.3 0.589 → 0.106
- kimi-k3 2.415 → 0.749
- deepseek 0.068 → 0.111
- gpt-oss 0.074 → 0.115
- qwen3.5-9b 0.190 → 0.160
- qwen3.5-397b 1.842 → 1.752
- all others identical

The median LLM moves from 0.589 (GLM) to 0.398 (Mistral). The best decision-model ratio moves from 5.2× to 3.5×.

**8. Retries and attempts in `records/main`.**

- Second or later attempts: Llama 18, Hermes 1, Mistral 154 (up to 6 attempts, all 429s, across resumed runs).
- Every other arm: 1 attempt per (case, config).
- Non-answers in main, all configs (refusal / invalid / incomplete):
  - GPT-6 Sol 565 / 2 / 0
  - Claude 175 / 113 / 0
  - Llama 0 / 175 / 0
  - Qwen3.5-397B 0 / 0 / 58
  - gpt-oss 0 / 47 / 0
  - Qwen3.5-9B 0 / 1 / 40
  - Hermes 0 / 0 / 15
  - GLM 0 / 0 / 8
  - Kimi 0 / 6 / 0
  - Luna 0 / 2 / 0
  - The decision models: 0.

**9. Latency run.**

- All arms have `concurrency: 1` and start at 22:18:14Z.
- The last decision-model call starts by 22:19:42Z; the LLMs run to 22:30:11Z.
- `connect_s` > 0 on exactly one call per arm, ≈ 0.74–0.80 s.

**10. Label visibility** (S-8): positives whose gold flag is absent from the rendered prompt.

| View | D1 | D3 |
|---|---:|---:|
| step | 4.7% | 6.6% |
| window | 4.2% | 3.9% |
| full | 4.2% | 5.8% |

---

## Prioritised fix list

1. **B-1:** add a deviations section. State that `results.py` post-dates the freeze. Show the verdicts under
   alternative readings.
2. **B-2:** make the same-prompt (default config), micro-pooled, 90%-CI equivalence the primary H5 analysis, or
   report all readings and call H5 for Decision-1 reading-dependent.
3. **M-1 / M-2:** recount the significance lines with one statistic and the pre-registered Holm families.
4. **M-3:** put H4, the cost tables and the Pareto fronts on a list-price basis, with billed cost as a secondary
   column. Fix the Decisions price provenance.
5. **M-4 / M-5:**
   - report H7 per DP; the own cohort D2 fails;
   - add paired CIs to H1 (it survives), H2 (it survives tuned, not default) and H3 (knife-edge).
6. **M-6:** rewrite the abandon headline to report all four models.
7. **S-1 … S-12:** sensitivity analyses and wording, as listed.
