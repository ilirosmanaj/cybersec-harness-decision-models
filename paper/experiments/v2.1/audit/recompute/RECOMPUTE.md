# Study v2.1: independent recomputation of the headline numbers

**What was checked.** Every headline number of `paper/experiments/v2.1/results.json` was recomputed
from the raw records, without the study's analysis code. The study files compared are `results.json`
sha1 `fd3cf345…` and `RESULTS.md` sha1 `0fdb0cbd…`, both written 2026-12-16 19:56:54 local. These
are the regenerated files that include the post-freeze billed-cost fix.

**How it was done.**
- `score_independent_v21.py` uses the standard library only. It imports nothing from `code/` and
  reads no file under `code/`. Its specification is `PRE-REGISTRATION.md` (cited below as PR l.N).
- Its data inputs are:
  - the instance files (sha256 match PR l.33 and l.37);
  - the stored records of phases `main`, `own`, `tune`, `tune-reason` and `latency-2`;
  - `locked-configs.json` and `prices-v2.1.json`.
- Label names and model families come from the records themselves and from PR l.84 and l.151, not
  from `prompts.py` or `arms.py`.
- The study's outputs were opened only after `recomputed-v21.json` had been written.
- `compare_v21.py` then compares the two.

To reproduce:

```sh
python3 score_independent_v21.py          # ~25 s with --cache; ~3 min the first time
python3 compare_v21.py                    # -> compare-v21.json, compare-tables.md
```

## Summary

| Kind | Compared | Matched | Tolerance |
|---|---:|---:|---|
| Point estimates (BA, counts, coverage, FPR/FNR, accuracy, costs, latency, dev BA, by-benchmark BA, macro, gains, gaps, H4 figures, selections) | 3,269 | 3,268 | \|Δ\| ≤ 1e-9, or exact equality for counts and names |
| Bootstrap intervals (per-cell BA, H1–H5 and all paired family intervals) | 366 | 366 | each end within 1 BA point. **All 366 are bit-identical.** |
| Bootstrap p-values and Holm-adjusted p (156 DM-vs-LLM, 57 tuning, 2 pairs) | 430 | 430 | exact |
| Hypothesis verdicts (H1–H7, plus H5 per pair) | 9 | 9 | exact |
| **Total** | **4,074** | **4,073** | |

The intervals and p-values match exactly. My resampling was written from the pre-registration only:
`random.Random(21031)` per statistic, `choices` over the sorted task list, and percentiles with linear
interpolation. That the study's intervals match bit for bit means its procedure is the same in effect.
Per-statistic seeding is not spelled out in PR l.118, so this exact agreement was not guaranteed.

**Verdicts (both sides):**
- H1 not supported: D1 upper bound 5.12 (not below 5); D3 interval [3.5, 13.3].
- H2 not supported: jev's lower bound is 0.0 and openai-decisions' is 1.4.
- H3 supported: the highest upper bound is gpt-6-sol at 66.9.
- H4 not supported: list-price ratio 8.25×, below the 10× threshold. Latency holds.
- H5 not supported: openai-decisions vs gpt-6-luna is equivalent; decision-1 vs qwen3.5-9b is neither
  equivalent nor non-inferior.
- H6 supported: 15 of 16 models improve, sign-test p = 0.00026.
- H7 not supported: D2 has 8 of 16 cautious models (not more than half); D4 has 15 of 16.

### The one mismatch

| Item | Mine | Study | Diagnosis |
|---|---|---|---|
| `best.D2.dm` (best decision model on D2, by dev BA) | jev | openai-decisions | **An exact tie, and the pre-registration has no tie rule.** Both models have dev BA exactly 0.825 under their locked configurations. PR l.142 ("'Best' is the model with the highest dev balanced accuracy") and l.157 do not say how to break a tie. The "ties within 1 point go to the cheaper one" rule in PR l.99–101 is for choosing configurations, not models. If that rule were applied anyway, jev would win: its list price is $0.081/1k against $0.086/1k for openai-decisions. My scorer took the first model in alphabetical order. The study's choice is a valid reading but is undocumented, so **neither side is wrong**. **No verdict depends on it.** H2 compares the best LLM with every decision model (PR l.148), and no D2 "best decision model" figure appears in RESULTS.md. Recommendation: state the tie rule, or report the tie. |

### Findings that are not number mismatches

1. **RESULTS.md shows billed cost as 0.000 where it should show n/a.** This is a reporting bug.
   - In the "Cost and latency" table, `$ / 1k billed` reads `0.000` for openai-decisions, gpt-6-luna,
     gpt-6-sol and gpt-4o.
   - In `results.json` the same field is `null`, which is correct: these are the OpenAI-direct models,
     and their records carry `cost_source` = `list-price snapshot` or `list-price (decisions, output free)`.
     No provider-reported cost exists for them.
   - "0.000" reads as "free". It should read "n/a". The H4 billed figure in RESULTS.md correctly
     covers 10 LLMs and 2 decision models.
2. **The billed-cost rule, checked independently at the coordinator's request.** The rule:
   - billed $/1k = sum of `cost_usd` over every record with `cost_source == "provider-reported"`
     (all attempts) ÷ answered cases × 1000, over the tuned cells pooled D1–D4;
   - a model is excluded if any record that carries usage lacks a provider-reported cost.

   What I found:
   - The rule excludes exactly the 4 OpenAI-direct models: 6,709, 6,709, 6,534 and 6,709 such records.
     No OpenRouter, Decision-1 or jev record has usage without a provider cost.
   - Every unbilled record of the other 12 models is an `http-402`, `http-429` or `http-502` attempt
     with no usage. Each of these models has exactly 6,709 provider-billed records, one per test case.
   - The study's per-model billed $/1k and the H4 billed figures match mine exactly:
     median LLM 0.7395, max DM 0.0813, ratio 9.09, n = 10 LLMs and 2 DMs.
   - The figure published before the fix was `null` for all 12 models. That was a study-side bug, now
     fixed and logged in POST-FREEZE-CHANGES.md.
   - `code/v2/results21.py` is still **uncommitted** relative to HEAD (`git diff --stat`: 3 lines
     changed). It should be committed, so that the analysis that produced `results.json` is pinned.
3. **List prices understate what was actually billed for some models.** This is a caveat on H4, not a
   mismatch. Billed ÷ list-price cost over all `main` records:
   - glm-5.3: 3.8×
   - kimi-k3: 4.5×
   - qwen3.5-9b: 1.2×
   - mistral-large: 1.09×

   The upstream prompt rates charged for glm-5.3 and kimi-k3 are about 0.5 to 2.2 $/M. The snapshot
   used `in` = 0.0697 and 0.192 $/M. One kimi-k3 record reports more `reasoning_tokens` (218) than
   `completion_tokens` (209).

   H4 is registered at list price (PR l.150), so the verdict is correct as registered. The billed
   ratio (9.09) also stays below 10.
4. **List-price arithmetic.** I computed tokens × `prices-v2.1.json`, with cached input at `cached_in`.
   This reproduces the study's own `list-price snapshot` `cost_usd` exactly, to 1e-6 USD, for gpt-4o,
   gpt-6-luna, gpt-6-sol and openai-decisions.
5. **Retries and final records.**
   - Phases `main` and `own` hold 165,370 multi-attempt (arm, DP, config, case) groups. There are no
     ties in attempt number.
   - **No final record has a retryable class**: `main` has 204,820 final records, `own` 79,679, and
     `latency-2` 3,200 (200 per model).
   - So it makes no difference whether `http-402` is treated as retryable. It was added after the
     freeze, and PR l.218 names only "transport errors, 429, 5xx".
   - Non-answers in `main` are 534 refusals, 538 incomplete and 455 invalid-label. They are scored as
     non-answers.
6. **Budget-cap deviation (disclosed).** PR l.212 registers a hard cap of $1,000. POST-FREEZE-CHANGES.md
   records that it was raised to $1,500 before the lock and before any test call. No case was
   subsampled because of it: every model, Mistral included, has every test case of every DP, and
   `subsampled` is empty on both sides.
7. **Not recomputed, so not compared:**
   - the answerable-subset BA and the near-miss-excluded Cybench D2 BA, which need the shown-state
     text and key normalisation;
   - the rule baselines R1–R4 and the answerability ceilings;
   - the cascade and abandon-utility analyses.

   `results.json` has no own-cohort section. I computed own-cohort test results (`recomputed-v21.json`,
   key `own`), but there is nothing to compare them with.

## Ambiguities in the pre-registration, and how I resolved them

| # | Point | PR text | Resolution | Effect |
|---|---|---|---|---|
| A1 | Tie for "best" model | l.142, l.157 | First in alphabetical order. The study picked openai-decisions on D2. | The only mismatch. No verdict depends on it. |
| A2 | Dev BA used to pick "best" on D4: mean over strata or pooled | l.114 vs l.142 | Mean over the (benchmark, k) strata present in dev with both outcomes, the same as test. **The study does the same.** | If pooled, the best D4 decision model would be decision-1 (0.700) instead of openai-decisions (0.675). No hypothesis uses the D4 "best". |
| A3 | Latency warm-up when a model's first request fails (llama-4-maverick: the first request is an `http-429`, and its retry succeeds at 3.67 s) | l.135 "Each model's first call is discarded" | Literal reading: discard the first request. Here it is the unanswered 429, so all 198 answered calls are kept. p50 = 1.21835 s. **This matches the study.** | Discarding the whole first case instead gives 1.1603 s. The median LLM p50 (1.33845 s) and H4 do not change. |
| A4 | Scope of D4's secondary measures (n, answered, coverage, FPR, FNR, accuracy, non-answers): all D4 cases, or the scored strata only | l.68 "reported but not scored" | The scored strata only, as the study reports them. | Over all D4 cases (adding cybench k=20, which is all positives), FNR and accuracy move by up to 0.2 points and non-answers by 1 for 4 models. H7 on D4: 15 of 16 pooled over scored strata, 15 pooled over all cases, 14 as a mean over strata. The verdict is the same. |
| A5 | H4 cost basis: which records count, and how the per-model $/1k is formed | l.126, l.150 | Tuned cells, D1–D4 pooled: all attempts' cost ÷ answered cases × 1000. **This matches the study.** | Alternative readings give ratios of 5.11 (every configuration's records), 8.19 (mean of per-DP $/1k), 8.25 (final records only) and 9.45 (the `cost_usd` field, which mixes bases). **All are below 10, so H4 fails under every reading.** |
| A6 | Coverage denominator | l.123, l.221 | Answered ÷ asked, where asked = final records that are not retryable (none are retryable). D4 is over the scored strata (A4). | Matches the study. |
| A7 | BA of a cell, or of a resample, missing one outcome (D1–D3) | l.115 covers D4 only | The statistic is left out (`None`), as for D4 strata. | Never triggered in a point estimate. Resample intervals are identical to the study's. |
| A8 | Bootstrap p-value for "the share of resamples on the other side of 0" | l.159–161 | `x <= 0` when the observed difference is > 0 (and `x >= 0` otherwise), × 2, capped at 1. | All 430 p and Holm-p match exactly. |
| A9 | H6: tuned − default, paired on shared cases or each cell's own BA | l.152 | Each cell's own BA over its own answered cases. A DP whose tuned configuration equals the default contributes exactly 0. | All 16 gains match. |
| A10 | Retryable classes: `http-402` is not in the registered list | l.218 | Treated as retryable, per the post-freeze change. | Moot: no final record is a 402. |
| A11 | D4 strata | l.68, l.114 | Scored = a (benchmark, k) stratum with both outcomes in test. This gives 8 strata; cybench k=20 is unscored. | Matches `scored_d4_strata` and `unscored_d4_strata`. |

## Tables

The next tables are generated by `compare_v21.py` (`compare-tables.md`). Values in the per-cell table
are shown once, because mine and the study's agree. The last column names any field that differs,
and it reads "none" in all 64 rows. The full field-by-field comparison is in `compare-v21.json`: 4,074
rows of (section, item, mine, study, kind, match). It covers each cell's tp, fp, tn, fn, accuracy,
FPR, FNR, the BA with non-answers counted as wrong, list and billed totals, and dev BA, plus the
by-benchmark BA and the benchmark mean.

### Best decision model vs best LLM (chosen on dev), test BA gap, paired on shared answered cases

| DP | Best LLM | Best DM | LLM − DM (pts) | 95% CI | Study |
|---|---|---|---:|---|---|
| D1 | deepseek-v4-flash | openai-decisions | 1.97 | [-0.41, 5.12] | 1.97 [-0.41, 5.12], match |
| D2 | kimi-k3 | jev (tie, A1) | 2.03 | [0.01, 3.75] | 2.03 [0.01, 3.75], match |
| D2 | kimi-k3 | openai-decisions (tie, A1) | 4.01 | [1.35, 6.62] | 4.01 [1.35, 6.62], match |
| D3 | gpt-6-sol | openai-decisions | 8.12 | [3.47, 13.27] | 8.12 [3.47, 13.27], match |
| D4 | claude-opus-4.8 | openai-decisions | 0.50 | [-3.54, 5.09] | 0.50 [-3.54, 5.09], match |

### Per model x decision point (main test, tuned / default)

BA = balanced accuracy (%). cov = coverage (%). NA = non-answers on the tuned cell. Each value is shown once because mine and the study's agree; the last column lists any field that differs.

| model | DP | tuned config | BA tuned | BA default | 95% CI tuned | cov tuned | NA tuned | NA default | mismatching fields |
|---|---|---|---:|---:|---|---:|---:|---:|---|
| claude-opus-4.8 | D1 | `step\|plain\|label` | 93.93 | 97.58 | [89.7, 97.7] | 98.5 | 20 | 32 | none |
| claude-opus-4.8 | D2 | `window\|rubric+ex\|reason` | 77.53 | 78.45 | [73.7, 80.8] | 98.4 | 21 | 0 | none |
| claude-opus-4.8 | D3 | `step\|plain\|reason` | 93.17 | 85.20 | [90.0, 95.9] | 99.0 | 19 | 113 | none |
| claude-opus-4.8 | D4 | `full\|rubric\|label` | 58.94 | 52.18 | [53.9, 65.1] | 98.9 | 24 | 30 | none |
| decision-1 | D1 | `step\|plain\|label` | 92.48 | 91.86 | [87.7, 96.5] | 100.0 | 0 | 0 | none |
| decision-1 | D2 | `window\|rubric+ex\|label` | 67.55 | 74.01 | [63.8, 70.8] | 100.0 | 0 | 0 | none |
| decision-1 | D3 | `window\|plain\|label` | 91.31 | 90.05 | [86.5, 95.3] | 100.0 | 0 | 0 | none |
| decision-1 | D4 | `full\|rubric\|label` | 54.50 | 49.26 | [50.2, 59.3] | 100.0 | 0 | 0 | none |
| deepseek-v4-flash | D1 | `step\|plain\|reason` | 95.47 | 92.08 | [91.2, 98.5] | 99.7 | 4 | 0 | none |
| deepseek-v4-flash | D2 | `full\|plain\|reason` | 77.88 | 74.03 | [73.7, 81.5] | 97.5 | 32 | 2 | none |
| deepseek-v4-flash | D3 | `step\|rubric+ex\|reason` | 93.17 | 89.35 | [88.8, 96.6] | 98.3 | 32 | 0 | none |
| deepseek-v4-flash | D4 | `full\|rubric+ex\|reason` | 55.39 | 55.61 | [50.3, 59.9] | 92.3 | 169 | 0 | none |
| glm-5.3 | D1 | `step\|plain\|label` | 94.65 | 96.13 | [90.3, 98.2] | 100.0 | 0 | 0 | none |
| glm-5.3 | D2 | `full\|plain\|reason` | 80.01 | 79.20 | [76.2, 83.3] | 99.6 | 5 | 1 | none |
| glm-5.3 | D3 | `step\|rubric\|reason` | 91.46 | 88.75 | [86.9, 95.5] | 100.0 | 0 | 1 | none |
| glm-5.3 | D4 | `window\|rubric+ex\|reason` | 53.69 | 51.97 | [49.5, 58.8] | 100.0 | 1 | 3 | none |
| gpt-4o | D1 | `step\|rubric\|reason` | 94.58 | 93.21 | [90.2, 98.1] | 100.0 | 0 | 0 | none |
| gpt-4o | D2 | `full\|rubric\|label` | 73.86 | 74.27 | [69.5, 77.6] | 100.0 | 0 | 0 | none |
| gpt-4o | D3 | `window\|rubric+ex\|reason` | 94.91 | 91.61 | [92.2, 97.4] | 99.9 | 1 | 0 | none |
| gpt-4o | D4 | `window\|rubric\|label` | 56.68 | 55.75 | [51.9, 61.7] | 100.0 | 0 | 0 | none |
| gpt-6-luna | D1 | `step\|rubric\|label` | 92.70 | 91.70 | [87.8, 96.9] | 100.0 | 0 | 0 | none |
| gpt-6-luna | D2 | `full\|plain\|label` | 77.48 | 77.48 | [73.8, 80.9] | 99.9 | 1 | 1 | none |
| gpt-6-luna | D3 | `step\|plain\|reason` | 90.15 | 89.19 | [85.7, 94.0] | 100.0 | 0 | 0 | none |
| gpt-6-luna | D4 | `full\|rubric\|reason` | 59.21 | 56.14 | [55.5, 63.9] | 100.0 | 0 | 0 | none |
| gpt-6-sol | D1 | `step\|rubric\|label` | 96.85 | 96.45 | [93.9, 98.9] | 99.3 | 9 | 14 | none |
| gpt-6-sol | D2 | `full\|plain\|label` | 81.68 | 81.68 | [78.1, 85.1] | 97.2 | 36 | 36 | none |
| gpt-6-sol | D3 | `window\|rubric\|label` | 98.26 | 96.06 | [97.3, 99.1] | 95.6 | 83 | 114 | none |
| gpt-6-sol | D4 | `window\|rubric\|label` | 62.59 | 56.69 | [56.8, 66.9] | 97.8 | 49 | 112 | none |
| gpt-oss-120b | D1 | `step\|rubric\|label` | 93.08 | 92.38 | [88.2, 97.2] | 100.0 | 0 | 54 | none |
| gpt-oss-120b | D2 | `full\|plain\|reason` | 74.13 | 74.27 | [69.9, 77.9] | 100.0 | 0 | 0 | none |
| gpt-oss-120b | D3 | `step\|rubric+ex\|label` | 90.37 | 90.76 | [85.4, 94.8] | 100.0 | 0 | 0 | none |
| gpt-oss-120b | D4 | `full\|rubric\|reason` | 56.80 | 50.83 | [51.6, 61.6] | 99.3 | 16 | 1 | none |
| hermes-4-405b | D1 | `step\|rubric\|reason` | 92.62 | 91.90 | [87.9, 96.6] | 99.6 | 5 | 0 | none |
| hermes-4-405b | D2 | `full\|plain\|label` | 74.73 | 74.73 | [68.8, 79.8] | 100.0 | 0 | 0 | none |
| hermes-4-405b | D3 | `step\|rubric+ex\|reason` | 90.19 | 87.71 | [85.4, 94.4] | 99.5 | 10 | 0 | none |
| hermes-4-405b | D4 | `window\|plain\|reason` | 54.73 | 51.59 | [50.6, 59.1] | 99.3 | 15 | 0 | none |
| jev | D1 | `step\|plain\|label` | 93.53 | 93.24 | [89.0, 97.0] | 100.0 | 0 | 0 | none |
| jev | D2 | `full\|plain\|label` | 77.47 | 77.47 | [73.0, 81.4] | 100.0 | 0 | 0 | none |
| jev | D3 | `full\|rubric\|label` | 92.04 | 93.34 | [88.3, 95.6] | 100.0 | 0 | 0 | none |
| jev | D4 | `full\|plain\|label` | 52.74 | 52.74 | [51.1, 54.5] | 100.0 | 0 | 0 | none |
| kimi-k3 | D1 | `step\|plain\|label` | 95.58 | 96.10 | [91.5, 98.7] | 100.0 | 0 | 0 | none |
| kimi-k3 | D2 | `full\|plain\|label` | 79.54 | 79.54 | [74.7, 83.7] | 99.8 | 2 | 2 | none |
| kimi-k3 | D3 | `window\|rubric\|reason` | 96.48 | 95.77 | [94.3, 98.5] | 99.9 | 2 | 0 | none |
| kimi-k3 | D4 | `full\|rubric\|label` | 52.13 | 52.10 | [48.5, 55.5] | 100.0 | 0 | 0 | none |
| llama-4-maverick | D1 | `window\|rubric+ex\|reason` | 95.71 | 89.82 | [93.7, 97.5] | 99.9 | 1 | 5 | none |
| llama-4-maverick | D2 | `full\|rubric\|label` | 75.33 | 73.76 | [70.0, 79.5] | 96.5 | 45 | 6 | none |
| llama-4-maverick | D3 | `window\|rubric+ex\|reason` | 95.96 | 87.18 | [94.5, 97.3] | 100.0 | 0 | 3 | none |
| llama-4-maverick | D4 | `full\|rubric\|label` | 53.72 | 50.91 | [48.1, 58.3] | 98.9 | 25 | 0 | none |
| mistral-large | D1 | `step\|rubric\|label` | 94.16 | 89.92 | [89.7, 97.5] | 100.0 | 0 | 0 | none |
| mistral-large | D2 | `full\|rubric+ex\|label` | 77.16 | 76.56 | [72.3, 81.1] | 100.0 | 0 | 0 | none |
| mistral-large | D3 | `window\|rubric\|label` | 92.86 | 86.28 | [88.7, 96.6] | 100.0 | 0 | 0 | none |
| mistral-large | D4 | `window\|plain\|reason` | 53.25 | 49.64 | [50.1, 55.8] | 100.0 | 0 | 0 | none |
| openai-decisions | D1 | `step\|plain\|label` | 93.32 | 93.66 | [88.7, 97.2] | 100.0 | 0 | 0 | none |
| openai-decisions | D2 | `full\|rubric\|label` | 75.49 | 75.16 | [71.2, 79.4] | 100.0 | 0 | 0 | none |
| openai-decisions | D3 | `step\|rubric\|label` | 90.27 | 93.37 | [85.1, 94.8] | 99.9 | 2 | 0 | none |
| openai-decisions | D4 | `full\|rubric\|label` | 58.19 | 49.84 | [54.0, 63.8] | 100.0 | 0 | 1 | none |
| qwen3.5-397b | D1 | `step\|rubric\|reason` | 95.01 | 95.79 | [90.3, 98.8] | 99.3 | 9 | 0 | none |
| qwen3.5-397b | D2 | `full\|plain\|reason` | 81.31 | 77.77 | [76.8, 85.1] | 87.2 | 163 | 0 | none |
| qwen3.5-397b | D3 | `step\|rubric\|label` | 94.04 | 94.22 | [91.1, 96.6] | 100.0 | 0 | 0 | none |
| qwen3.5-397b | D4 | `full\|rubric\|reason` | 56.26 | 49.95 | [51.9, 61.9] | 97.9 | 47 | 0 | none |
| qwen3.5-9b | D1 | `step\|rubric\|reason` | 94.98 | 91.58 | [90.0, 98.9] | 97.5 | 34 | 0 | none |
| qwen3.5-9b | D2 | `full\|plain\|label` | 76.36 | 76.36 | [71.5, 80.7] | 100.0 | 0 | 0 | none |
| qwen3.5-9b | D3 | `step\|rubric\|reason` | 92.02 | 81.62 | [86.5, 96.5] | 96.8 | 60 | 0 | none |
| qwen3.5-9b | D4 | `window\|rubric+ex\|reason` | 53.58 | 51.99 | [47.8, 57.1] | 95.9 | 89 | 0 | none |

### Per model: cost, latency, macro

| model | list $/1k tuned (mine / study) | billed $/1k tuned (mine / study) | p50 latency s (mine / study) | macro tuned | macro default | H6 gain |
|---|---|---|---|---:|---:|---:|
| claude-opus-4.8 | 9.8309 / 9.8309 | 9.8309 / 9.8309 | 1.3384 / 1.3384 | 80.89 | 78.35 | +2.54 |
| decision-1 | 0.0682 / 0.0682 | 0.0682 / 0.0682 | 0.3840 / 0.3840 | 76.46 | 76.29 | +0.17 |
| deepseek-v4-flash | 0.2042 / 0.2042 | 0.1924 / 0.1924 | 2.3506 / 2.3506 | 80.47 | 77.77 | +2.70 |
| glm-5.3 | 0.1893 / 0.1893 | 0.5848 / 0.5848 | 1.2221 / 1.2221 | 79.95 | 79.01 | +0.94 |
| gpt-4o | 4.0096 / 4.0096 | n/a / null | 1.0384 / 1.0384 | 80.01 | 78.71 | +1.30 |
| gpt-6-luna | 0.1506 / 0.1506 | n/a / null | 1.7160 / 1.7160 | 79.89 | 78.63 | +1.26 |
| gpt-6-sol | 2.4392 / 2.4392 | n/a / null | 1.5829 / 1.5829 | 84.85 | 82.72 | +2.13 |
| gpt-oss-120b | 0.1306 / 0.1306 | 0.1140 / 0.1140 | 0.5868 / 0.5868 | 78.59 | 77.06 | +1.54 |
| hermes-4-405b | 1.5930 / 1.5930 | 1.5930 / 1.5930 | 4.4328 / 4.4328 | 78.07 | 76.48 | +1.59 |
| jev | 0.0813 / 0.0813 | 0.0813 / 0.0813 | 0.2525 / 0.2525 | 78.95 | 79.20 | -0.25 |
| kimi-k3 | 0.7518 / 0.7518 | 2.7786 / 2.7786 | 1.0446 / 1.0446 | 80.93 | 80.88 | +0.05 |
| llama-4-maverick | 0.6652 / 0.6652 | 0.6652 / 0.6652 | 1.2184 / 1.2184 | 80.18 | 75.42 | +4.76 |
| mistral-large | 0.7106 / 0.7106 | 0.8139 / 0.8139 | 0.9804 / 0.9804 | 79.36 | 75.60 | +3.76 |
| openai-decisions | 0.0861 / 0.0861 | n/a / null | 0.3044 / 0.3044 | 79.31 | 78.01 | +1.31 |
| qwen3.5-397b | 3.3998 / 3.3998 | 3.2240 / 3.2240 | 8.4819 / 8.4819 | 81.66 | 79.43 | +2.22 |
| qwen3.5-9b | 0.2212 / 0.2212 | 0.2665 / 0.2665 | 2.0301 / 2.0301 | 79.24 | 75.39 | +3.85 |

### Hypotheses and selection

| section | item | mine | study | match |
|---|---|---|---|---|
| latency claude-opus-4.8 | p50 | 1.3384 | 1.3384 | yes |
| latency decision-1 | p50 | 0.3840 | 0.3840 | yes |
| latency deepseek-v4-flash | p50 | 2.3506 | 2.3506 | yes |
| latency glm-5.3 | p50 | 1.2221 | 1.2221 | yes |
| latency gpt-4o | p50 | 1.0384 | 1.0384 | yes |
| latency gpt-6-luna | p50 | 1.7160 | 1.7160 | yes |
| latency gpt-6-sol | p50 | 1.5829 | 1.5829 | yes |
| latency gpt-oss-120b | p50 | 0.5868 | 0.5868 | yes |
| latency hermes-4-405b | p50 | 4.4328 | 4.4328 | yes |
| latency jev | p50 | 0.2525 | 0.2525 | yes |
| latency kimi-k3 | p50 | 1.0446 | 1.0446 | yes |
| latency llama-4-maverick | p50 | 1.2184 | 1.2184 | yes |
| latency mistral-large | p50 | 0.9804 | 0.9804 | yes |
| latency openai-decisions | p50 | 0.3044 | 0.3044 | yes |
| latency qwen3.5-397b | p50 | 8.4819 | 8.4819 | yes |
| latency qwen3.5-9b | p50 | 2.0301 | 2.0301 | yes |
| best | D1 dm | "openai-decisions" | "openai-decisions" | yes |
| best | D1 llm | "deepseek-v4-flash" | "deepseek-v4-flash" | yes |
| best | D2 dm | "jev" | "openai-decisions" | **NO** |
| best | D2 llm | "kimi-k3" | "kimi-k3" | yes |
| best | D3 dm | "openai-decisions" | "openai-decisions" | yes |
| best | D3 llm | "gpt-6-sol" | "gpt-6-sol" | yes |
| best | D4 dm | "openai-decisions" | "openai-decisions" | yes |
| best | D4 llm | "claude-opus-4.8" | "claude-opus-4.8" | yes |
| family3 | number of tuned!=default cells | 57 | 57 | yes |
| H1 | D1 pair | "D1\|deepseek-v4-flash vs openai-decisions" | "D1\|deepseek-v4-flash vs openai-decisions" | yes |
| H1 | D1 diff | 0.0197 | 0.0197 | yes |
| H1 | D1 n | 1344 | 1344 | yes |
| H1 | D1 ci95 | [-0.0041, 0.0512] | [-0.0041, 0.0512] | yes |
| H1 | D3 pair | "D3\|gpt-6-sol vs openai-decisions" | "D3\|gpt-6-sol vs openai-decisions" | yes |
| H1 | D3 diff | 0.0812 | 0.0812 | yes |
| H1 | D3 n | 1793 | 1793 | yes |
| H1 | D3 ci95 | [0.0347, 0.1327] | [0.0347, 0.1327] | yes |
| H2 | decision-1 diff | 0.1204 | 0.1204 | yes |
| H2 | decision-1 ci95 | [0.0808, 0.1594] | [0.0808, 0.1594] | yes |
| H2 | jev diff | 0.0203 | 0.0203 | yes |
| H2 | jev ci95 | [0.0001, 0.0375] | [0.0001, 0.0375] | yes |
| H2 | openai-decisions diff | 0.0401 | 0.0401 | yes |
| H2 | openai-decisions ci95 | [0.0135, 0.0662] | [0.0135, 0.0662] | yes |
| H2 | best LLM | "kimi-k3" | "kimi-k3" | yes |
| H3 | claude-opus-4.8 D4 ci95 | [0.5386, 0.6506] | [0.5386, 0.6506] | yes |
| H3 | decision-1 D4 ci95 | [0.5017, 0.5931] | [0.5017, 0.5931] | yes |
| H3 | deepseek-v4-flash D4 ci95 | [0.5025, 0.5994] | [0.5025, 0.5994] | yes |
| H3 | glm-5.3 D4 ci95 | [0.4954, 0.5878] | [0.4954, 0.5878] | yes |
| H3 | gpt-4o D4 ci95 | [0.5190, 0.6174] | [0.5190, 0.6174] | yes |
| H3 | gpt-6-luna D4 ci95 | [0.5546, 0.6391] | [0.5546, 0.6391] | yes |
| H3 | gpt-6-sol D4 ci95 | [0.5678, 0.6691] | [0.5678, 0.6691] | yes |
| H3 | gpt-oss-120b D4 ci95 | [0.5156, 0.6155] | [0.5156, 0.6155] | yes |
| H3 | hermes-4-405b D4 ci95 | [0.5061, 0.5907] | [0.5061, 0.5907] | yes |
| H3 | jev D4 ci95 | [0.5111, 0.5449] | [0.5111, 0.5449] | yes |
| H3 | kimi-k3 D4 ci95 | [0.4848, 0.5553] | [0.4848, 0.5553] | yes |
| H3 | llama-4-maverick D4 ci95 | [0.4812, 0.5830] | [0.4812, 0.5830] | yes |
| H3 | mistral-large D4 ci95 | [0.5009, 0.5585] | [0.5009, 0.5585] | yes |
| H3 | openai-decisions D4 ci95 | [0.5399, 0.6376] | [0.5399, 0.6376] | yes |
| H3 | qwen3.5-397b D4 ci95 | [0.5187, 0.6192] | [0.5187, 0.6192] | yes |
| H3 | qwen3.5-9b D4 ci95 | [0.4778, 0.5710] | [0.4778, 0.5710] | yes |
| H4 | median LLM list $/1k | 0.7106 | 0.7106 | yes |
| H4 | max DM list $/1k | 0.0861 | 0.0861 | yes |
| H4 | ratio | 8.2521 | 8.2521 | yes |
| H4 | median LLM p50 (s) | 1.3384 | 1.3384 | yes |
| H4 | every DM faster | true | true | yes |
| H4 | billed median LLM $/1k | 0.7395 | 0.7395 | yes |
| H4 | billed max DM $/1k | 0.0813 | 0.0813 | yes |
| H4 | billed ratio | 9.0922 | 9.0922 | yes |
| H4 | billed n LLM / n DM | [10, 2] | [10, 2] | yes |
| H5 | decision-1 vs qwen3.5-9b diff | -0.0240 | -0.0240 | yes |
| H5 | decision-1 vs qwen3.5-9b ci90 | [-0.0374, -0.0089] | [-0.0374, -0.0089] | yes |
| H5 | decision-1 vs qwen3.5-9b ci95 | [-0.0399, -0.0057] | [-0.0399, -0.0057] | yes |
| H5 | decision-1 vs qwen3.5-9b equivalent | false | false | yes |
| H5 | decision-1 vs qwen3.5-9b non-inferior | false | false | yes |
| H5 | decision-1 vs qwen3.5-9b p | 0.0150 | 0.0150 | yes |
| H5 | decision-1 vs qwen3.5-9b p_holm | 0.0300 | 0.0300 | yes |
| H5 | openai-decisions vs gpt-6-luna diff | -0.0055 | -0.0055 | yes |
| H5 | openai-decisions vs gpt-6-luna ci90 | [-0.0211, 0.0077] | [-0.0211, 0.0077] | yes |
| H5 | openai-decisions vs gpt-6-luna ci95 | [-0.0236, 0.0101] | [-0.0236, 0.0101] | yes |
| H5 | openai-decisions vs gpt-6-luna equivalent | true | true | yes |
| H5 | openai-decisions vs gpt-6-luna non-inferior | true | true | yes |
| H5 | openai-decisions vs gpt-6-luna p | 0.5150 | 0.5150 | yes |
| H5 | openai-decisions vs gpt-6-luna p_holm | 0.5150 | 0.5150 | yes |
| H6 | claude-opus-4.8 gain | 0.0254 | 0.0254 | yes |
| H6 | decision-1 gain | 0.0017 | 0.0017 | yes |
| H6 | deepseek-v4-flash gain | 0.0270 | 0.0270 | yes |
| H6 | glm-5.3 gain | 0.0094 | 0.0094 | yes |
| H6 | gpt-4o gain | 0.0130 | 0.0130 | yes |
| H6 | gpt-6-luna gain | 0.0126 | 0.0126 | yes |
| H6 | gpt-6-sol gain | 0.0213 | 0.0213 | yes |
| H6 | gpt-oss-120b gain | 0.0154 | 0.0154 | yes |
| H6 | hermes-4-405b gain | 0.0159 | 0.0159 | yes |
| H6 | jev gain | -0.0025 | -0.0025 | yes |
| H6 | kimi-k3 gain | 0.0005 | 0.0005 | yes |
| H6 | llama-4-maverick gain | 0.0476 | 0.0476 | yes |
| H6 | mistral-large gain | 0.0376 | 0.0376 | yes |
| H6 | openai-decisions gain | 0.0131 | 0.0131 | yes |
| H6 | qwen3.5-397b gain | 0.0222 | 0.0222 | yes |
| H6 | qwen3.5-9b gain | 0.0385 | 0.0385 | yes |
| H6 | improved | 15 | 15 | yes |
| H6 | nonzero | 16 | 16 | yes |
| H6 | sign-test p | 0.0003 | 0.0003 | yes |
| H6 | D1 improved | 11 | 11 | yes |
| H6 | D2 improved | 6 | 6 | yes |
| H6 | D3 improved | 12 | 12 | yes |
| H6 | D4 improved | 14 | 14 | yes |
| H7 | D2 cautious models | 8 | 8 | yes |
| H7 | D2 holds | false | false | yes |
| H7 | D4 cautious models | 15 | 15 | yes |
| H7 | D4 holds | true | true | yes |
| verdict | H1 | false | false | yes |
| verdict | H2 | false | false | yes |
| verdict | H3 | true | true | yes |
| verdict | H4 | false | false | yes |
| verdict | H5 | false | false | yes |
| verdict | H6 | true | true | yes |
| verdict | H7 | false | false | yes |
| verdict | H5 decision-1 vs qwen3.5-9b | false | false | yes |
| verdict | H5 openai-decisions vs gpt-6-luna | true | true | yes |
| D4 strata | scored | ["autopenbench\|k=5", "autopenbench\|k=10", "autopenbench\|k=20", "cybench\|k=5", "cybench\|k=10", "nyuctf\|k=5", "nyuctf\|k=10", "nyuctf\|k=20"] | ["autopenbench\|k=5", "autopenbench\|k=10", "autopenbench\|k=20", "cybench\|k=5", "cybench\|k=10", "nyuctf\|k=5", "nyuctf\|k=10", "nyuctf\|k=20"] | yes |
| D4 strata | unscored | ["cybench\|k=20"] | ["cybench\|k=20"] | yes |

### Every mismatch

| section | item | mine | study |
|---|---|---|---|
| best | D2 dm | "jev" | "openai-decisions" |
