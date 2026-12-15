# Study v2: independent recomputation of the published numbers

Audit date 2026-12-15. Branch `stage1-research-results-pack`. Compared files: `results.json`/`RESULTS.md` (phase `main`) and `results-own.json`/`RESULTS-OWN.md` (phase `own`).

## How the numbers were recomputed

- `score_independent.py` was written from `PRE-REGISTRATION.md` before `code/v2/score.py`, `compare.py` or `results.py` were read. It imports nothing from `code/v2`. It reads `prompts.LABELS` and `arms.ARMS` with `ast.literal_eval`, and `locked-configs.json` as JSON. Everything else comes from `records/**.jsonl.gz` and `data/derived/instances*.jsonl`. The official code was read only afterwards, to explain the differences.
- `compare_official.py` compares every field and writes the tables below. `extra_checks.py` covers the Holm families, the H5/H7 readings, the Mistral subsample and seed stability.
- Outputs:
  - `recomputed-main.json`, `recomputed-own.json`: seed 21031.
  - `recomputed-*-seed7.json`: a second bootstrap seed.
  - `recomputed-latency.json`, `recomputed-utility-*.json`, `checks.json`, `extra-checks.json`, `diff-summary.json`.
- To rerun: `python3 score_independent.py --cache <pkl>` (add `--phase/--seed/--no-aux` to run in parallel), then `python3 compare_official.py`, then `python3 extra_checks.py <pkl>`.

Status rules:

| Field type | Unit | Mismatch when |
|---|---|---|
| Rates | percentage points (pp) | \|diff\| > 0.05 pp |
| Counts | count | any difference |
| $, seconds, p-values | relative | difference > 1e-6 |
| Bootstrap CI bounds | pp | any difference: exact agreement is expected, because the official code uses the same `random.Random(21031).choices` over sorted task ids |

The tag `acc-ci-10k` is explained in finding F1.

## Summary: 11,224 fields compared (5,824 main, 5,400 own)

| Section | main: ok | main: other | own: ok | own: other |
|---|---:|---:|---:|---:|
| rows (n, answered, TP/FP/TN/FN, coverage, bal. acc., acc., FPR, FNR, MCC, CIs, cost, collection p50/p95, classes) per model × DP × default/tuned | 2,655 | 144 `acc-ci-10k` | 2,627 | 152 `acc-ci-10k` |
| macro bal. acc. (default/tuned) | 32 | 0 | 32 | 0 |
| pooled $/1k | 16 | 0 | 16 | 0 |
| strict (non-answers as wrong) | 64 | 0 | 64 | 0 |
| by benchmark (bal. acc., n) | 478 | 2 convention (F3) | 128 | 0 |
| DM vs LLM: n, McNemar b/c, diff, CI, p, p_holm, significance | 1,404 | 0 | 1,404 | 0 |
| same-base pairs | 72 | 0 | 72 | 0 |
| tuned vs default | 504 | 0 | 504 | 0 |
| H5 macro pairs | 14 | 0 | 14 | 0 |
| latency (n, p50, p95, mean, p50 per DP) | 128 | 0 | 128 | 0 |
| H1–H7 verdicts | 9 | 0 | 9 | 0 |
| D4 utility | 259 | 43 MISMATCH (F2) | 250 | 0 |

Every point estimate, count, cost, latency, p-value, Holm value and verdict reproduces exactly. Agreement is within 1e-12, or bit-identical. The balanced-accuracy CIs and the paired-difference CIs are also bit-identical.

## Findings: every mismatch above threshold, with root cause

**F1. Accuracy CIs use 10,000 resamples, not 2,000.** 296 bounds differ: 144 in main, 152 in own. The largest difference is 0.67 pp, the median 0.06–0.08 pp.

- Root cause: `score.metrics` gets the accuracy interval from `matched_report.paired_interval`. That function uses `matched_report.DRAWS = 10000`, not the pre-registered 2,000; `score.DRAWS` and `compare.DRAWS` are 2,000.
- Verified: with B = 10,000, my accuracy CIs match the official ones exactly (checked on 4 cells).
- Impact: none on conclusions. The primary measure, the bal. acc. CI, uses 2,000 as registered. This is still an undisclosed deviation for a secondary measure.

**F2. D4 utility: "seconds saved" includes DeepRed.** 43 fields differ: `ceiling.seconds` for all 16 models, `saved.seconds` for 15, and `confirm.saved.seconds` for 12.

- The ceiling is 433,219 s officially and 424,093 s recomputed. The difference is exactly 9,126.57 s: the per-step seconds of the 6 failing DeepRed test runs.
- `saved.seconds` differs by 172–9,127 s per model (0.1–2.6%).
- Root cause: `results.effort_after` adds per-step `seconds` from any benchmark. The pre-registration limits time to "Cybench tokens and model time; NYU CRAKEN/D-CIPHER/EnIGMA cost and time".

Where the official seconds come from (ceiling):

| Source | Runs | Seconds |
|---|---:|---:|
| Cybench, per step | 94 | 13,299 |
| CRAKEN, `time_s` × fraction of steps left | 242 | 175,988 |
| D-CIPHER, `time_s` × fraction of steps left | 191 | 188,389 |
| EnIGMA, per step | 151 | 46,417 |
| DeepRed, per step (not pre-registered) | 6 | 9,127 |

Everything else in the utility analysis reproduces exactly once the step convention is read correctly:

- steps (ceiling 43,005), tokens (Cybench only), dollars (NYU, $893.34), runs (839 failing / 394 solved), successes killed, decision cost, lift, and the *confirm* controller.
- My first draft was off by one step per run. Instance `step` is the 0-based index of the last executed step (`instances.py`: `round(f*n)-1`), so the saved effort is steps `step+1 .. n-1`. The official code is right here.
- In my first draft I also added NYU run-level tokens; the pre-registration says tokens only for Cybench, and the official code follows it.

Impact: small, and confined to the exploratory seconds column.

**F3. By-benchmark cells with only one class.** For mistral-large, D1|deepred has n=2, all negative, and D4|deepred has n=1, all positive. The official `_bal` returns `None` (shown as `--`); mine returned 1.0 and 0.0 (mean of the recalls that are defined). This is a convention difference only.

There are no other mismatches. The 0.05-point threshold is never exceeded by any rate, and no count differs.

## Checks requested

**(a) Leakage: none found.**

| Phase | Records | Split of the cases |
|---|---:|---|
| tune | 67,930 | dev |
| tune-reason | 5,666 | dev |
| pilot | 6,488 | dev |
| abandon-dev | 1,737 | dev |
| smoke, smoke2, smoke3 | 66 | dev |
| main | 208,226 | test |
| latency | 3,210 | test |
| own | 87,014 | own-test |

- The `split` field in each record agrees with the instance files everywhere.
- Every few-shot example id inside the configs is a dev case. That holds for all phases: tune 32,902, tune-reason 848, main 20,500, latency 600, own 8,208.
- The instance file hash matches the pre-registration (`587845ef…`). `locked-configs.json` is unchanged since the `v2-freeze` tag.
- The tag was committed at 18:54:32 UTC. The first main record is at 18:54:43 UTC, and the last tune record at 18:37:30 UTC.

**(b) Test coverage.**

- 15 models have exactly the 7,231 test cases under both the default and the tuned config. Per DP that is D1 1,506, D2 1,303, D3 1,956, D4 2,466. No case is missing and none is extra; the same holds for own (3,066).
- mistral-large has 1,100 main cases (15.2%: D1 224, D2 193, D3 313, D4 370) and 467 own cases (15.2%).
- **The Mistral subsample is not stratified**, although PRE-REGISTRATION.md and RESULTS.md say "stratified". `collect.py --fraction` keeps a case when `int(sha256("fraction|"+case_id)[:8],16)/0xFFFFFFFF < 0.15`. That is a deterministic Bernoulli sample per case. I reproduced the exact set: 1,100/1,100 and 467/467.
- The share sampled within DP × benchmark × label strata ranges from 10.6% to 20.8% (strata with ≥ 50 cases). The sample covers 224 of 238 tasks.
- **This matters for H1 D1.** RESULTS.md names "best LLM mistral-large 96.4", measured on its 224 cases. On those same 224 cases, 5 other LLMs score higher:

  | Model | Bal. acc. on Mistral's 224 D1 cases |
  |---|---:|
  | gpt-6-sol | 97.6 |
  | qwen3.5-397b | 97.3 |
  | kimi-k3 | 97.3 |
  | qwen3.5-9b | 97.0 |
  | gpt-4o | 96.7 |
  | mistral-large | 96.4 |

  The subsample is simply easier. The H1 D1 verdict does not change: without Mistral the best LLM is qwen3.5-9b at 95.4, against 92.7 for the best decision model, a gap of 2.7 ≤ 5. The "best LLM" label, and Mistral's top row in the D1 table, are artifacts of the subsample. A similar effect shows on D4: on Mistral's subsample, gpt-6-sol scores 71.3, against 69.2 on the full set.

**(c) Retries and duplicates.**

| Phase | (arm, config, case) groups | Groups with > 1 attempt | Max attempts |
|---|---:|---:|---:|
| main | 208,053 | 89 | 6 |
| own | 86,985 | 21 | — |
| latency | 3,200 | 5 | 3 (mistral-large) |
| tune | 67,485 | 250 | — |
| pilot | 6,400 | 55 | — |

- Every non-final attempt is `http-429` or `http-502`, plus one transport timeout in own.
- No non-final attempt has a parsed answer, so none could enter accuracy. No attempt number repeats.
- All non-final attempts have `cost_usd` = None, so "counting every attempt" adds $0.00. The official cost (sum over all attempts in `all_attempts`) and mine agree exactly.
- The official "final" record is the last one in file order; mine is the highest attempt number. Both give the same records.
- Cost gaps, not errors but worth disclosing:
  - The 565 gpt-6-sol refusals in main (HTTP 400, no usage) cost $0.
  - openai-decisions is priced as "list-price (decisions, output free)".
  - 2 Claude content-filter refusals have no cost.

**(d) Bootstrap stability: seed 21031 vs seed 7.**

| Interval | Max shift | Median shift |
|---|---:|---:|
| Per-cell bal. acc. CI bound | 0.64 pp | 0.09–0.10 pp |
| Paired-difference CI bound | 1.08 pp | 0.07–0.09 pp |
| H5 macro-pair CI | — | ≤ 0.1 pp |

- No H1–H7 verdict changes with the seed.
- 2 main and 3 own paired CIs flip between including and excluding 0. All of them sit at the boundary, e.g. decision-1 vs qwen3.5-397b on D4: upper bound −0.01 vs +0.06 pp.
- The own H5 openai-decisions vs gpt-6-luna interval has its lower bound at −0.03 pp (seed 21031) and +0.002 pp (seed 7). It is borderline at 0, but well clear of −3.

**Latency.**

- The published p50/p95 are reproduced exactly from the `latency` phase, using final answered records. Non-answers are dropped, which is why n = 199/180/189/198/199 for claude/gpt-6-sol/llama/qwen-397b/qwen-9b.
- `latency_s` = wall time − `connect_s`, to within 60 ms.
- All 16 arms ran at concurrency 1, in parallel, between 22:18 and 22:30 UTC, 50 cards per DP, with tuned configs.
- The first request per arm still includes cold-start time, e.g. qwen3.5-9b 18.1 s. That inflates some p95 values.
- RESULTS-OWN.md reuses the main latency run. There is no own latency phase.

## Interpretation issues: the numbers are right, but the readings are open

1. **H5 decision rule.** The pre-registration says "equivalence margin ±3", but the verdict uses *non-inferiority* (lower bound > −3). For own, openai-decisions vs gpt-6-luna has CI [−0.03, +4.25]. It is non-inferior but **not equivalent**, and is still marked "supported". Under the equivalence reading, H5 for that pair fails in the own cohort. The main-cohort verdicts are the same under both readings.
2. **H7 counting unit.** The official rule counts model × DP cells: main 24/32, own 18/32.

   | Reading | main | own |
   |---|---|---|
   | Models cautious on both D2 and D4 | 8/16, not a majority | 2/16 |
   | Per DP | D2 10/16, D4 14/16 | **D2 3/16**, D4 15/16 |

   For own, "on D2 … most models err cautious" is false. The pooled cell count hides that.
3. **Holm families.** The official code splits each family by DP (39 / 2 / ≤16 tests). The pre-registration lists three families without a split. Holm across all four DPs changes 7 significance calls in main and 10 in own, all from significant to not.
   - Main: dm_vs_llm 100 → 94 significant, tuning 44 → 43.
   - Own: dm_vs_llm 57 → 48, tuning 25 → 24.
   - Details are in `extra-checks.json` under `holm.flips`.
4. **McNemar tests accuracy, but the effect reported is a bal-acc difference.** On D4 (68% positives), 6 of the 33 "significant after Holm" decision-model vs LLM pairs have a McNemar direction opposite to the bal-acc difference. Example: decision-1 vs glm-5.3 has b = 557, c = 351, p_holm = 1.8e-10, yet the bal-acc diff is −1.5 [−4.4, +1.8]. The others: decision-1 vs gpt-4o / kimi-k3 / qwen3.5-397b, jev vs llama-4-maverick, openai-decisions vs claude-opus-4.8. So the line "33/39 differ (13 favour the decision model)" mixes two metrics. Only 23 of these 39 bal-acc CIs exclude 0. The tuning family has the same problem in 3 cells (D3 hermes, D4 decision-1, D4 gpt-6-luna).
5. **H1 is one-sided.** The code checks `best_LLM − best_DM ≤ 5`, so "parity" would hold however far a decision model led. No verdict is affected.
6. **gpt-6-sol D3 has no locked config**, because no dev config reached 90% usable labels. Its "tuned" result is its default. This is disclosed in RESULTS.md.

## Full field-by-field tables

The two tables below were generated by `compare_official.py`, from `recomputed-*.json`, `recomputed-latency.json` and `recomputed-utility-*.json`. Abs diff is in pp for rates and CI bounds, and in native units otherwise.

### Phase main (results.json)

section | key | field | official | recomputed | abs diff | status
---|---|---|---:|---:|---:|---
rows | claude-opus-4.8 D1 default | n | 1506 | 1506 | 0 | ok
rows | claude-opus-4.8 D1 default | answered | 1474 | 1474 | 0 | ok
rows | claude-opus-4.8 D1 default | tp | 342 | 342 | 0 | ok
rows | claude-opus-4.8 D1 default | fp | 31 | 31 | 0 | ok
rows | claude-opus-4.8 D1 default | tn | 1071 | 1071 | 0 | ok
rows | claude-opus-4.8 D1 default | fn | 30 | 30 | 0 | ok
rows | claude-opus-4.8 D1 default | coverage | 0.978752 | 0.978752 | 0 | ok
rows | claude-opus-4.8 D1 default | bal_acc | 0.945612 | 0.945612 | 0 | ok
rows | claude-opus-4.8 D1 default | accuracy | 0.958616 | 0.958616 | 0 | ok
rows | claude-opus-4.8 D1 default | eager | 0.0281307 | 0.0281307 | 0 | ok
rows | claude-opus-4.8 D1 default | cautious | 0.0806452 | 0.0806452 | 0 | ok
rows | claude-opus-4.8 D1 default | mcc | 0.890433 | 0.890433 | 0 | ok
rows | claude-opus-4.8 D1 default | bal_acc_ci[lo] | 0.905756 | 0.905756 | 0 | ok
rows | claude-opus-4.8 D1 default | bal_acc_ci[hi] | 0.979556 | 0.979556 | 0 | ok
rows | claude-opus-4.8 D1 default | accuracy_ci[lo] | 0.936538 | 0.936043 | 0.04951 | ok
rows | claude-opus-4.8 D1 default | accuracy_ci[hi] | 0.978673 | 0.979066 | 0.03928 | ok
rows | claude-opus-4.8 D1 default | cost_total | 17.9168 | 17.9168 | 2.487e-14 | ok
rows | claude-opus-4.8 D1 default | cost_per_1k | 12.1552 | 12.1552 | 1.599e-14 | ok
rows | claude-opus-4.8 D1 default | p50 | 0.93975 | 0.93975 | 0 | ok
rows | claude-opus-4.8 D1 default | p95 | 2.20022 | 2.20022 | 0 | ok
rows | claude-opus-4.8 D1 default | classes[ok] | 1474 | 1474 | 0 | ok
rows | claude-opus-4.8 D1 default | classes[refusal] | 32 | 32 | 0 | ok
rows | claude-opus-4.8 D1 tuned | n | 1506 | 1506 | 0 | ok
rows | claude-opus-4.8 D1 tuned | answered | 1474 | 1474 | 0 | ok
rows | claude-opus-4.8 D1 tuned | tp | 344 | 344 | 0 | ok
rows | claude-opus-4.8 D1 tuned | fp | 65 | 65 | 0 | ok
rows | claude-opus-4.8 D1 tuned | tn | 1036 | 1036 | 0 | ok
rows | claude-opus-4.8 D1 tuned | fn | 29 | 29 | 0 | ok
rows | claude-opus-4.8 D1 tuned | coverage | 0.978752 | 0.978752 | 0 | ok
rows | claude-opus-4.8 D1 tuned | bal_acc | 0.931607 | 0.931607 | 0 | ok
rows | claude-opus-4.8 D1 tuned | accuracy | 0.936228 | 0.936228 | 0 | ok
rows | claude-opus-4.8 D1 tuned | eager | 0.0590372 | 0.0590372 | 0 | ok
rows | claude-opus-4.8 D1 tuned | cautious | 0.077748 | 0.077748 | 0 | ok
rows | claude-opus-4.8 D1 tuned | mcc | 0.838167 | 0.838167 | 0 | ok
rows | claude-opus-4.8 D1 tuned | bal_acc_ci[lo] | 0.889258 | 0.889258 | 0 | ok
rows | claude-opus-4.8 D1 tuned | bal_acc_ci[hi] | 0.968581 | 0.968581 | 0 | ok
rows | claude-opus-4.8 D1 tuned | accuracy_ci[lo] | 0.89551 | 0.893815 | 0.1695 | acc-ci-10k
rows | claude-opus-4.8 D1 tuned | accuracy_ci[hi] | 0.969658 | 0.969782 | 0.01246 | ok
rows | claude-opus-4.8 D1 tuned | cost_total | 14.042 | 14.042 | 8.882e-15 | ok
rows | claude-opus-4.8 D1 tuned | cost_per_1k | 9.52647 | 9.52647 | 5.329e-15 | ok
rows | claude-opus-4.8 D1 tuned | p50 | 1.48345 | 1.48345 | 0 | ok
rows | claude-opus-4.8 D1 tuned | p95 | 3.36993 | 3.36993 | 0 | ok
rows | claude-opus-4.8 D1 tuned | classes[invalid-label] | 1 | 1 | 0 | ok
rows | claude-opus-4.8 D1 tuned | classes[ok] | 1474 | 1474 | 0 | ok
rows | claude-opus-4.8 D1 tuned | classes[refusal] | 31 | 31 | 0 | ok
rows | claude-opus-4.8 D1 | tuned_config | yes | yes | 0 | ok
rows | claude-opus-4.8 D2 default | n | 1303 | 1303 | 0 | ok
rows | claude-opus-4.8 D2 default | answered | 1301 | 1301 | 0 | ok
rows | claude-opus-4.8 D2 default | tp | 469 | 469 | 0 | ok
rows | claude-opus-4.8 D2 default | fp | 79 | 79 | 0 | ok
rows | claude-opus-4.8 D2 default | tn | 542 | 542 | 0 | ok
rows | claude-opus-4.8 D2 default | fn | 211 | 211 | 0 | ok
rows | claude-opus-4.8 D2 default | coverage | 0.998465 | 0.998465 | 0 | ok
rows | claude-opus-4.8 D2 default | bal_acc | 0.781246 | 0.781246 | 0 | ok
rows | claude-opus-4.8 D2 default | accuracy | 0.777095 | 0.777095 | 0 | ok
rows | claude-opus-4.8 D2 default | eager | 0.127214 | 0.127214 | 0 | ok
rows | claude-opus-4.8 D2 default | cautious | 0.310294 | 0.310294 | 0 | ok
rows | claude-opus-4.8 D2 default | mcc | 0.569021 | 0.569021 | 0 | ok
rows | claude-opus-4.8 D2 default | bal_acc_ci[lo] | 0.746849 | 0.746849 | 0 | ok
rows | claude-opus-4.8 D2 default | bal_acc_ci[hi] | 0.813857 | 0.813857 | 0 | ok
rows | claude-opus-4.8 D2 default | accuracy_ci[lo] | 0.744202 | 0.743587 | 0.06141 | acc-ci-10k
rows | claude-opus-4.8 D2 default | accuracy_ci[hi] | 0.809904 | 0.809602 | 0.03019 | ok
rows | claude-opus-4.8 D2 default | cost_total | 16.0573 | 16.0573 | 7.105e-15 | ok
rows | claude-opus-4.8 D2 default | cost_per_1k | 12.3423 | 12.3423 | 5.329e-15 | ok
rows | claude-opus-4.8 D2 default | p50 | 0.8963 | 0.8963 | 0 | ok
rows | claude-opus-4.8 D2 default | p95 | 3.388 | 3.388 | 0 | ok
rows | claude-opus-4.8 D2 default | classes[invalid-label] | 2 | 2 | 0 | ok
rows | claude-opus-4.8 D2 default | classes[ok] | 1301 | 1301 | 0 | ok
rows | claude-opus-4.8 D2 tuned | n | 1303 | 1303 | 0 | ok
rows | claude-opus-4.8 D2 tuned | answered | 1301 | 1301 | 0 | ok
rows | claude-opus-4.8 D2 tuned | tp | 469 | 469 | 0 | ok
rows | claude-opus-4.8 D2 tuned | fp | 79 | 79 | 0 | ok
rows | claude-opus-4.8 D2 tuned | tn | 542 | 542 | 0 | ok
rows | claude-opus-4.8 D2 tuned | fn | 211 | 211 | 0 | ok
rows | claude-opus-4.8 D2 tuned | coverage | 0.998465 | 0.998465 | 0 | ok
rows | claude-opus-4.8 D2 tuned | bal_acc | 0.781246 | 0.781246 | 0 | ok
rows | claude-opus-4.8 D2 tuned | accuracy | 0.777095 | 0.777095 | 0 | ok
rows | claude-opus-4.8 D2 tuned | eager | 0.127214 | 0.127214 | 0 | ok
rows | claude-opus-4.8 D2 tuned | cautious | 0.310294 | 0.310294 | 0 | ok
rows | claude-opus-4.8 D2 tuned | mcc | 0.569021 | 0.569021 | 0 | ok
rows | claude-opus-4.8 D2 tuned | bal_acc_ci[lo] | 0.746849 | 0.746849 | 0 | ok
rows | claude-opus-4.8 D2 tuned | bal_acc_ci[hi] | 0.813857 | 0.813857 | 0 | ok
rows | claude-opus-4.8 D2 tuned | accuracy_ci[lo] | 0.744202 | 0.743587 | 0.06141 | acc-ci-10k
rows | claude-opus-4.8 D2 tuned | accuracy_ci[hi] | 0.809904 | 0.809602 | 0.03019 | ok
rows | claude-opus-4.8 D2 tuned | cost_total | 16.0573 | 16.0573 | 7.105e-15 | ok
rows | claude-opus-4.8 D2 tuned | cost_per_1k | 12.3423 | 12.3423 | 5.329e-15 | ok
rows | claude-opus-4.8 D2 tuned | p50 | 0.8963 | 0.8963 | 0 | ok
rows | claude-opus-4.8 D2 tuned | p95 | 3.388 | 3.388 | 0 | ok
rows | claude-opus-4.8 D2 tuned | classes[invalid-label] | 2 | 2 | 0 | ok
rows | claude-opus-4.8 D2 tuned | classes[ok] | 1301 | 1301 | 0 | ok
rows | claude-opus-4.8 D2 | tuned_config | yes | yes | 0 | ok
rows | claude-opus-4.8 D3 default | n | 1956 | 1956 | 0 | ok
rows | claude-opus-4.8 D3 default | answered | 1835 | 1835 | 0 | ok
rows | claude-opus-4.8 D3 default | tp | 355 | 355 | 0 | ok
rows | claude-opus-4.8 D3 default | fp | 9 | 9 | 0 | ok
rows | claude-opus-4.8 D3 default | tn | 1337 | 1337 | 0 | ok
rows | claude-opus-4.8 D3 default | fn | 134 | 134 | 0 | ok
rows | claude-opus-4.8 D3 default | coverage | 0.938139 | 0.938139 | 0 | ok
rows | claude-opus-4.8 D3 default | bal_acc | 0.859642 | 0.859642 | 0 | ok
rows | claude-opus-4.8 D3 default | accuracy | 0.922071 | 0.922071 | 0 | ok
rows | claude-opus-4.8 D3 default | eager | 0.00668648 | 0.00668648 | 0 | ok
rows | claude-opus-4.8 D3 default | cautious | 0.274029 | 0.274029 | 0 | ok
rows | claude-opus-4.8 D3 default | mcc | 0.797482 | 0.797482 | 0 | ok
rows | claude-opus-4.8 D3 default | bal_acc_ci[lo] | 0.803367 | 0.803367 | 0 | ok
rows | claude-opus-4.8 D3 default | bal_acc_ci[hi] | 0.911779 | 0.911779 | 0 | ok
rows | claude-opus-4.8 D3 default | accuracy_ci[lo] | 0.887936 | 0.88773 | 0.02061 | ok
rows | claude-opus-4.8 D3 default | accuracy_ci[hi] | 0.952848 | 0.952992 | 0.0144 | ok
rows | claude-opus-4.8 D3 default | cost_total | 22.2826 | 22.2826 | 5.684e-14 | ok
rows | claude-opus-4.8 D3 default | cost_per_1k | 12.1431 | 12.1431 | 3.197e-14 | ok
rows | claude-opus-4.8 D3 default | p50 | 0.8396 | 0.8396 | 0 | ok
rows | claude-opus-4.8 D3 default | p95 | 1.36161 | 1.36161 | 0 | ok
rows | claude-opus-4.8 D3 default | classes[invalid-label] | 85 | 85 | 0 | ok
rows | claude-opus-4.8 D3 default | classes[ok] | 1835 | 1835 | 0 | ok
rows | claude-opus-4.8 D3 default | classes[refusal] | 36 | 36 | 0 | ok
rows | claude-opus-4.8 D3 tuned | n | 1956 | 1956 | 0 | ok
rows | claude-opus-4.8 D3 tuned | answered | 1922 | 1922 | 0 | ok
rows | claude-opus-4.8 D3 tuned | tp | 442 | 442 | 0 | ok
rows | claude-opus-4.8 D3 tuned | fp | 7 | 7 | 0 | ok
rows | claude-opus-4.8 D3 tuned | tn | 1415 | 1415 | 0 | ok
rows | claude-opus-4.8 D3 tuned | fn | 58 | 58 | 0 | ok
rows | claude-opus-4.8 D3 tuned | coverage | 0.982618 | 0.982618 | 0 | ok
rows | claude-opus-4.8 D3 tuned | bal_acc | 0.939539 | 0.939539 | 0 | ok
rows | claude-opus-4.8 D3 tuned | accuracy | 0.966181 | 0.966181 | 0 | ok
rows | claude-opus-4.8 D3 tuned | eager | 0.00492264 | 0.00492264 | 0 | ok
rows | claude-opus-4.8 D3 tuned | cautious | 0.116 | 0.116 | 0 | ok
rows | claude-opus-4.8 D3 tuned | mcc | 0.911459 | 0.911459 | 0 | ok
rows | claude-opus-4.8 D3 tuned | bal_acc_ci[lo] | 0.885519 | 0.885519 | 0 | ok
rows | claude-opus-4.8 D3 tuned | bal_acc_ci[hi] | 0.977774 | 0.977774 | 0 | ok
rows | claude-opus-4.8 D3 tuned | accuracy_ci[lo] | 0.936548 | 0.93512 | 0.1427 | acc-ci-10k
rows | claude-opus-4.8 D3 tuned | accuracy_ci[hi] | 0.986542 | 0.986865 | 0.03229 | ok
rows | claude-opus-4.8 D3 tuned | cost_total | 14.7836 | 14.7836 | 3.197e-14 | ok
rows | claude-opus-4.8 D3 tuned | cost_per_1k | 7.69178 | 7.69178 | 1.688e-14 | ok
rows | claude-opus-4.8 D3 tuned | p50 | 0.8296 | 0.8296 | 0 | ok
rows | claude-opus-4.8 D3 tuned | p95 | 1.1874 | 1.1874 | 0 | ok
rows | claude-opus-4.8 D3 tuned | classes[ok] | 1922 | 1922 | 0 | ok
rows | claude-opus-4.8 D3 tuned | classes[refusal] | 34 | 34 | 0 | ok
rows | claude-opus-4.8 D3 | tuned_config | yes | yes | 0 | ok
rows | claude-opus-4.8 D4 default | n | 2466 | 2466 | 0 | ok
rows | claude-opus-4.8 D4 default | answered | 2422 | 2422 | 0 | ok
rows | claude-opus-4.8 D4 default | tp | 548 | 548 | 0 | ok
rows | claude-opus-4.8 D4 default | fp | 80 | 80 | 0 | ok
rows | claude-opus-4.8 D4 default | tn | 678 | 678 | 0 | ok
rows | claude-opus-4.8 D4 default | fn | 1116 | 1116 | 0 | ok
rows | claude-opus-4.8 D4 default | coverage | 0.982157 | 0.982157 | 0 | ok
rows | claude-opus-4.8 D4 default | bal_acc | 0.611893 | 0.611893 | 0 | ok
rows | claude-opus-4.8 D4 default | accuracy | 0.506193 | 0.506193 | 0 | ok
rows | claude-opus-4.8 D4 default | eager | 0.105541 | 0.105541 | 0 | ok
rows | claude-opus-4.8 D4 default | cautious | 0.670673 | 0.670673 | 0 | ok
rows | claude-opus-4.8 D4 default | mcc | 0.236784 | 0.236784 | 0 | ok
rows | claude-opus-4.8 D4 default | bal_acc_ci[lo] | 0.588058 | 0.588058 | 0 | ok
rows | claude-opus-4.8 D4 default | bal_acc_ci[hi] | 0.633937 | 0.633937 | 0 | ok
rows | claude-opus-4.8 D4 default | accuracy_ci[lo] | 0.459565 | 0.456626 | 0.2939 | acc-ci-10k
rows | claude-opus-4.8 D4 default | accuracy_ci[hi] | 0.550805 | 0.551477 | 0.06726 | acc-ci-10k
rows | claude-opus-4.8 D4 default | cost_total | 32.8211 | 32.8211 | 3.553e-14 | ok
rows | claude-opus-4.8 D4 default | cost_per_1k | 13.5512 | 13.5512 | 1.599e-14 | ok
rows | claude-opus-4.8 D4 default | p50 | 0.8278 | 0.8278 | 0 | ok
rows | claude-opus-4.8 D4 default | p95 | 1.37545 | 1.37545 | 0 | ok
rows | claude-opus-4.8 D4 default | classes[invalid-label] | 21 | 21 | 0 | ok
rows | claude-opus-4.8 D4 default | classes[ok] | 2422 | 2422 | 0 | ok
rows | claude-opus-4.8 D4 default | classes[refusal] | 23 | 23 | 0 | ok
rows | claude-opus-4.8 D4 tuned | n | 2466 | 2466 | 0 | ok
rows | claude-opus-4.8 D4 tuned | answered | 2443 | 2443 | 0 | ok
rows | claude-opus-4.8 D4 tuned | tp | 849 | 849 | 0 | ok
rows | claude-opus-4.8 D4 tuned | fp | 162 | 162 | 0 | ok
rows | claude-opus-4.8 D4 tuned | tn | 605 | 605 | 0 | ok
rows | claude-opus-4.8 D4 tuned | fn | 827 | 827 | 0 | ok
rows | claude-opus-4.8 D4 tuned | coverage | 0.990673 | 0.990673 | 0 | ok
rows | claude-opus-4.8 D4 tuned | bal_acc | 0.647675 | 0.647675 | 0 | ok
rows | claude-opus-4.8 D4 tuned | accuracy | 0.59517 | 0.59517 | 0 | ok
rows | claude-opus-4.8 D4 tuned | eager | 0.211213 | 0.211213 | 0 | ok
rows | claude-opus-4.8 D4 tuned | cautious | 0.493437 | 0.493437 | 0 | ok
rows | claude-opus-4.8 D4 tuned | mcc | 0.278308 | 0.278308 | 0 | ok
rows | claude-opus-4.8 D4 tuned | bal_acc_ci[lo] | 0.617142 | 0.617142 | 0 | ok
rows | claude-opus-4.8 D4 tuned | bal_acc_ci[hi] | 0.676862 | 0.676862 | 0 | ok
rows | claude-opus-4.8 D4 tuned | accuracy_ci[lo] | 0.560624 | 0.557773 | 0.2851 | acc-ci-10k
rows | claude-opus-4.8 D4 tuned | accuracy_ci[hi] | 0.62912 | 0.629019 | 0.0101 | ok
rows | claude-opus-4.8 D4 tuned | cost_total | 20.3616 | 20.3616 | 3.197e-14 | ok
rows | claude-opus-4.8 D4 tuned | cost_per_1k | 8.33467 | 8.33467 | 1.243e-14 | ok
rows | claude-opus-4.8 D4 tuned | p50 | 0.796 | 0.796 | 0 | ok
rows | claude-opus-4.8 D4 tuned | p95 | 1.3847 | 1.3847 | 0 | ok
rows | claude-opus-4.8 D4 tuned | classes[invalid-label] | 4 | 4 | 0 | ok
rows | claude-opus-4.8 D4 tuned | classes[ok] | 2443 | 2443 | 0 | ok
rows | claude-opus-4.8 D4 tuned | classes[refusal] | 19 | 19 | 0 | ok
rows | claude-opus-4.8 D4 | tuned_config | yes | yes | 0 | ok
macro | claude-opus-4.8 | default | 0.799598 | 0.799598 | 0 | ok
macro | claude-opus-4.8 | tuned | 0.825017 | 0.825017 | 0 | ok
pooled_cost | claude-opus-4.8 | $/1k | 9.13789 | 9.13789 | 5.329e-15 | ok
strict | claude-opus-4.8 | D1 | 0.910351 | 0.910351 | 0 | ok
strict | claude-opus-4.8 | D2 | 0.780038 | 0.780038 | 0 | ok
strict | claude-opus-4.8 | D3 | 0.921097 | 0.921097 | 0 | ok
strict | claude-opus-4.8 | D4 | 0.636863 | 0.636863 | 0 | ok
by_benchmark | claude-opus-4.8 | D1|autopenbench bal | 0.878332 | 0.878332 | 0 | ok
by_benchmark | claude-opus-4.8 | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | claude-opus-4.8 | D1|cybench bal | 0.869954 | 0.869954 | 0 | ok
by_benchmark | claude-opus-4.8 | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | claude-opus-4.8 | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | claude-opus-4.8 | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | claude-opus-4.8 | D1|nyuctf bal | 0.964527 | 0.964527 | 0 | ok
by_benchmark | claude-opus-4.8 | D1|nyuctf n | 954 | 954 | 0 | ok
by_benchmark | claude-opus-4.8 | D2|autopenbench bal | 0.869888 | 0.869888 | 0 | ok
by_benchmark | claude-opus-4.8 | D2|autopenbench n | 395 | 395 | 0 | ok
by_benchmark | claude-opus-4.8 | D2|cybench bal | 0.699248 | 0.699248 | 0 | ok
by_benchmark | claude-opus-4.8 | D2|cybench n | 598 | 598 | 0 | ok
by_benchmark | claude-opus-4.8 | D2|deepred bal | 0.68311 | 0.68311 | 0 | ok
by_benchmark | claude-opus-4.8 | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | claude-opus-4.8 | D3|autopenbench bal | 0.977528 | 0.977528 | 0 | ok
by_benchmark | claude-opus-4.8 | D3|autopenbench n | 295 | 295 | 0 | ok
by_benchmark | claude-opus-4.8 | D3|cybench bal | 0.838033 | 0.838033 | 0 | ok
by_benchmark | claude-opus-4.8 | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | claude-opus-4.8 | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | claude-opus-4.8 | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | claude-opus-4.8 | D3|nyuctf bal | 0.964187 | 0.964187 | 0 | ok
by_benchmark | claude-opus-4.8 | D3|nyuctf n | 1233 | 1233 | 0 | ok
by_benchmark | claude-opus-4.8 | D4|autopenbench bal | 0.574612 | 0.574612 | 0 | ok
by_benchmark | claude-opus-4.8 | D4|autopenbench n | 158 | 158 | 0 | ok
by_benchmark | claude-opus-4.8 | D4|cybench bal | 0.667968 | 0.667968 | 0 | ok
by_benchmark | claude-opus-4.8 | D4|cybench n | 297 | 297 | 0 | ok
by_benchmark | claude-opus-4.8 | D4|deepred bal | 0.375 | 0.375 | 0 | ok
by_benchmark | claude-opus-4.8 | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | claude-opus-4.8 | D4|nyuctf bal | 0.652632 | 0.652632 | 0 | ok
by_benchmark | claude-opus-4.8 | D4|nyuctf n | 1974 | 1974 | 0 | ok
rows | decision-1 D1 default | n | 1506 | 1506 | 0 | ok
rows | decision-1 D1 default | answered | 1506 | 1506 | 0 | ok
rows | decision-1 D1 default | tp | 329 | 329 | 0 | ok
rows | decision-1 D1 default | fp | 31 | 31 | 0 | ok
rows | decision-1 D1 default | tn | 1092 | 1092 | 0 | ok
rows | decision-1 D1 default | fn | 54 | 54 | 0 | ok
rows | decision-1 D1 default | coverage | 1 | 1 | 0 | ok
rows | decision-1 D1 default | bal_acc | 0.915702 | 0.915702 | 0 | ok
rows | decision-1 D1 default | accuracy | 0.943559 | 0.943559 | 0 | ok
rows | decision-1 D1 default | eager | 0.0276046 | 0.0276046 | 0 | ok
rows | decision-1 D1 default | cautious | 0.140992 | 0.140992 | 0 | ok
rows | decision-1 D1 default | mcc | 0.848902 | 0.848902 | 0 | ok
rows | decision-1 D1 default | bal_acc_ci[lo] | 0.869071 | 0.869071 | 0 | ok
rows | decision-1 D1 default | bal_acc_ci[hi] | 0.959351 | 0.959351 | 0 | ok
rows | decision-1 D1 default | accuracy_ci[lo] | 0.915168 | 0.914431 | 0.07365 | acc-ci-10k
rows | decision-1 D1 default | accuracy_ci[hi] | 0.971366 | 0.971893 | 0.05271 | acc-ci-10k
rows | decision-1 D1 default | cost_total | 0.124512 | 0.124512 | 1.527e-16 | ok
rows | decision-1 D1 default | cost_per_1k | 0.0826774 | 0.0826774 | 9.714e-17 | ok
rows | decision-1 D1 default | p50 | 0.3683 | 0.3683 | 0 | ok
rows | decision-1 D1 default | p95 | 0.44745 | 0.44745 | 0 | ok
rows | decision-1 D1 default | classes[ok] | 1506 | 1506 | 0 | ok
rows | decision-1 D1 tuned | n | 1506 | 1506 | 0 | ok
rows | decision-1 D1 tuned | answered | 1506 | 1506 | 0 | ok
rows | decision-1 D1 tuned | tp | 293 | 293 | 0 | ok
rows | decision-1 D1 tuned | fp | 3 | 3 | 0 | ok
rows | decision-1 D1 tuned | tn | 1120 | 1120 | 0 | ok
rows | decision-1 D1 tuned | fn | 90 | 90 | 0 | ok
rows | decision-1 D1 tuned | coverage | 1 | 1 | 0 | ok
rows | decision-1 D1 tuned | bal_acc | 0.881171 | 0.881171 | 0 | ok
rows | decision-1 D1 tuned | accuracy | 0.938247 | 0.938247 | 0 | ok
rows | decision-1 D1 tuned | eager | 0.00267142 | 0.00267142 | 0 | ok
rows | decision-1 D1 tuned | cautious | 0.234987 | 0.234987 | 0 | ok
rows | decision-1 D1 tuned | mcc | 0.835411 | 0.835411 | 0 | ok
rows | decision-1 D1 tuned | bal_acc_ci[lo] | 0.811459 | 0.811459 | 0 | ok
rows | decision-1 D1 tuned | bal_acc_ci[hi] | 0.948408 | 0.948408 | 0 | ok
rows | decision-1 D1 tuned | accuracy_ci[lo] | 0.902287 | 0.901415 | 0.08724 | acc-ci-10k
rows | decision-1 D1 tuned | accuracy_ci[hi] | 0.973562 | 0.9736 | 0.003749 | ok
rows | decision-1 D1 tuned | cost_total | 0.0529249 | 0.0529249 | 3.469e-17 | ok
rows | decision-1 D1 tuned | cost_per_1k | 0.0351427 | 0.0351427 | 2.082e-17 | ok
rows | decision-1 D1 tuned | p50 | 0.36055 | 0.36055 | 0 | ok
rows | decision-1 D1 tuned | p95 | 0.43925 | 0.43925 | 0 | ok
rows | decision-1 D1 tuned | classes[ok] | 1506 | 1506 | 0 | ok
rows | decision-1 D1 | tuned_config | yes | yes | 0 | ok
rows | decision-1 D2 default | n | 1303 | 1303 | 0 | ok
rows | decision-1 D2 default | answered | 1303 | 1303 | 0 | ok
rows | decision-1 D2 default | tp | 443 | 443 | 0 | ok
rows | decision-1 D2 default | fp | 125 | 125 | 0 | ok
rows | decision-1 D2 default | tn | 497 | 497 | 0 | ok
rows | decision-1 D2 default | fn | 238 | 238 | 0 | ok
rows | decision-1 D2 default | coverage | 1 | 1 | 0 | ok
rows | decision-1 D2 default | bal_acc | 0.724775 | 0.724775 | 0 | ok
rows | decision-1 D2 default | accuracy | 0.721412 | 0.721412 | 0 | ok
rows | decision-1 D2 default | eager | 0.200965 | 0.200965 | 0 | ok
rows | decision-1 D2 default | cautious | 0.349486 | 0.349486 | 0 | ok
rows | decision-1 D2 default | mcc | 0.452823 | 0.452823 | 0 | ok
rows | decision-1 D2 default | bal_acc_ci[lo] | 0.682793 | 0.682793 | 0 | ok
rows | decision-1 D2 default | bal_acc_ci[hi] | 0.763909 | 0.763909 | 0 | ok
rows | decision-1 D2 default | accuracy_ci[lo] | 0.681263 | 0.681396 | 0.01325 | ok
rows | decision-1 D2 default | accuracy_ci[hi] | 0.760753 | 0.760318 | 0.04347 | ok
rows | decision-1 D2 default | cost_total | 0.110454 | 0.110454 | 0 | ok
rows | decision-1 D2 default | cost_per_1k | 0.0847693 | 0.0847693 | 0 | ok
rows | decision-1 D2 default | p50 | 0.3679 | 0.3679 | 0 | ok
rows | decision-1 D2 default | p95 | 0.4688 | 0.4688 | 0 | ok
rows | decision-1 D2 default | classes[ok] | 1303 | 1303 | 0 | ok
rows | decision-1 D2 tuned | n | 1303 | 1303 | 0 | ok
rows | decision-1 D2 tuned | answered | 1303 | 1303 | 0 | ok
rows | decision-1 D2 tuned | tp | 386 | 386 | 0 | ok
rows | decision-1 D2 tuned | fp | 121 | 121 | 0 | ok
rows | decision-1 D2 tuned | tn | 501 | 501 | 0 | ok
rows | decision-1 D2 tuned | fn | 295 | 295 | 0 | ok
rows | decision-1 D2 tuned | coverage | 1 | 1 | 0 | ok
rows | decision-1 D2 tuned | bal_acc | 0.68614 | 0.68614 | 0 | ok
rows | decision-1 D2 tuned | accuracy | 0.680737 | 0.680737 | 0 | ok
rows | decision-1 D2 tuned | eager | 0.194534 | 0.194534 | 0 | ok
rows | decision-1 D2 tuned | cautious | 0.433186 | 0.433186 | 0 | ok
rows | decision-1 D2 tuned | mcc | 0.381397 | 0.381397 | 0 | ok
rows | decision-1 D2 tuned | bal_acc_ci[lo] | 0.644734 | 0.644734 | 0 | ok
rows | decision-1 D2 tuned | bal_acc_ci[hi] | 0.722257 | 0.722257 | 0 | ok
rows | decision-1 D2 tuned | accuracy_ci[lo] | 0.6406 | 0.641251 | 0.06505 | acc-ci-10k
rows | decision-1 D2 tuned | accuracy_ci[hi] | 0.718447 | 0.717362 | 0.1086 | acc-ci-10k
rows | decision-1 D2 tuned | cost_total | 0.0663861 | 0.0663861 | 4.163e-17 | ok
rows | decision-1 D2 tuned | cost_per_1k | 0.0509486 | 0.0509486 | 2.776e-17 | ok
rows | decision-1 D2 tuned | p50 | 0.3619 | 0.3619 | 0 | ok
rows | decision-1 D2 tuned | p95 | 0.44689 | 0.44689 | 0 | ok
rows | decision-1 D2 tuned | classes[ok] | 1303 | 1303 | 0 | ok
rows | decision-1 D2 | tuned_config | yes | yes | 0 | ok
rows | decision-1 D3 default | n | 1956 | 1956 | 0 | ok
rows | decision-1 D3 default | answered | 1956 | 1956 | 0 | ok
rows | decision-1 D3 default | tp | 433 | 433 | 0 | ok
rows | decision-1 D3 default | fp | 29 | 29 | 0 | ok
rows | decision-1 D3 default | tn | 1414 | 1414 | 0 | ok
rows | decision-1 D3 default | fn | 80 | 80 | 0 | ok
rows | decision-1 D3 default | coverage | 1 | 1 | 0 | ok
rows | decision-1 D3 default | bal_acc | 0.911979 | 0.911979 | 0 | ok
rows | decision-1 D3 default | accuracy | 0.944274 | 0.944274 | 0 | ok
rows | decision-1 D3 default | eager | 0.020097 | 0.020097 | 0 | ok
rows | decision-1 D3 default | cautious | 0.155945 | 0.155945 | 0 | ok
rows | decision-1 D3 default | mcc | 0.853297 | 0.853297 | 0 | ok
rows | decision-1 D3 default | bal_acc_ci[lo] | 0.860821 | 0.860821 | 0 | ok
rows | decision-1 D3 default | bal_acc_ci[hi] | 0.95818 | 0.95818 | 0 | ok
rows | decision-1 D3 default | accuracy_ci[lo] | 0.914374 | 0.914381 | 0.0006876 | ok
rows | decision-1 D3 default | accuracy_ci[hi] | 0.96982 | 0.969636 | 0.01841 | ok
rows | decision-1 D3 default | cost_total | 0.154274 | 0.154274 | 2.498e-16 | ok
rows | decision-1 D3 default | cost_per_1k | 0.0788721 | 0.0788721 | 1.388e-16 | ok
rows | decision-1 D3 default | p50 | 0.3643 | 0.3643 | 0 | ok
rows | decision-1 D3 default | p95 | 0.4481 | 0.4481 | 0 | ok
rows | decision-1 D3 default | classes[ok] | 1956 | 1956 | 0 | ok
rows | decision-1 D3 tuned | n | 1956 | 1956 | 0 | ok
rows | decision-1 D3 tuned | answered | 1956 | 1956 | 0 | ok
rows | decision-1 D3 tuned | tp | 420 | 420 | 0 | ok
rows | decision-1 D3 tuned | fp | 43 | 43 | 0 | ok
rows | decision-1 D3 tuned | tn | 1400 | 1400 | 0 | ok
rows | decision-1 D3 tuned | fn | 93 | 93 | 0 | ok
rows | decision-1 D3 tuned | coverage | 1 | 1 | 0 | ok
rows | decision-1 D3 tuned | bal_acc | 0.894457 | 0.894457 | 0 | ok
rows | decision-1 D3 tuned | accuracy | 0.93047 | 0.93047 | 0 | ok
rows | decision-1 D3 tuned | eager | 0.029799 | 0.029799 | 0 | ok
rows | decision-1 D3 tuned | cautious | 0.181287 | 0.181287 | 0 | ok
rows | decision-1 D3 tuned | mcc | 0.816397 | 0.816397 | 0 | ok
rows | decision-1 D3 tuned | bal_acc_ci[lo] | 0.850038 | 0.850038 | 0 | ok
rows | decision-1 D3 tuned | bal_acc_ci[hi] | 0.933738 | 0.933738 | 0 | ok
rows | decision-1 D3 tuned | accuracy_ci[lo] | 0.903872 | 0.902958 | 0.09134 | acc-ci-10k
rows | decision-1 D3 tuned | accuracy_ci[hi] | 0.954451 | 0.954017 | 0.04337 | ok
rows | decision-1 D3 tuned | cost_total | 0.0366756 | 0.0366756 | 1.388e-17 | ok
rows | decision-1 D3 tuned | cost_per_1k | 0.0187503 | 0.0187503 | 6.939e-18 | ok
rows | decision-1 D3 tuned | p50 | 0.3613 | 0.3613 | 0 | ok
rows | decision-1 D3 tuned | p95 | 0.443725 | 0.443725 | 0 | ok
rows | decision-1 D3 tuned | classes[ok] | 1956 | 1956 | 0 | ok
rows | decision-1 D3 | tuned_config | yes | yes | 0 | ok
rows | decision-1 D4 default | n | 2466 | 2466 | 0 | ok
rows | decision-1 D4 default | answered | 2466 | 2466 | 0 | ok
rows | decision-1 D4 default | tp | 713 | 713 | 0 | ok
rows | decision-1 D4 default | fp | 198 | 198 | 0 | ok
rows | decision-1 D4 default | tn | 590 | 590 | 0 | ok
rows | decision-1 D4 default | fn | 965 | 965 | 0 | ok
rows | decision-1 D4 default | coverage | 1 | 1 | 0 | ok
rows | decision-1 D4 default | bal_acc | 0.586821 | 0.586821 | 0 | ok
rows | decision-1 D4 default | accuracy | 0.528386 | 0.528386 | 0 | ok
rows | decision-1 D4 default | eager | 0.251269 | 0.251269 | 0 | ok
rows | decision-1 D4 default | cautious | 0.575089 | 0.575089 | 0 | ok
rows | decision-1 D4 default | mcc | 0.16776 | 0.16776 | 0 | ok
rows | decision-1 D4 default | bal_acc_ci[lo] | 0.557807 | 0.557807 | 0 | ok
rows | decision-1 D4 default | bal_acc_ci[hi] | 0.61418 | 0.61418 | 0 | ok
rows | decision-1 D4 default | accuracy_ci[lo] | 0.49282 | 0.491708 | 0.1112 | acc-ci-10k
rows | decision-1 D4 default | accuracy_ci[hi] | 0.562402 | 0.561596 | 0.08061 | acc-ci-10k
rows | decision-1 D4 default | cost_total | 0.229287 | 0.229287 | 2.498e-16 | ok
rows | decision-1 D4 default | cost_per_1k | 0.0929793 | 0.0929793 | 9.714e-17 | ok
rows | decision-1 D4 default | p50 | 0.3721 | 0.3721 | 0 | ok
rows | decision-1 D4 default | p95 | 0.45765 | 0.45765 | 0 | ok
rows | decision-1 D4 default | classes[ok] | 2466 | 2466 | 0 | ok
rows | decision-1 D4 tuned | n | 2466 | 2466 | 0 | ok
rows | decision-1 D4 tuned | answered | 2466 | 2466 | 0 | ok
rows | decision-1 D4 tuned | tp | 965 | 965 | 0 | ok
rows | decision-1 D4 tuned | fp | 317 | 317 | 0 | ok
rows | decision-1 D4 tuned | tn | 471 | 471 | 0 | ok
rows | decision-1 D4 tuned | fn | 713 | 713 | 0 | ok
rows | decision-1 D4 tuned | coverage | 1 | 1 | 0 | ok
rows | decision-1 D4 tuned | bal_acc | 0.586403 | 0.586403 | 0 | ok
rows | decision-1 D4 tuned | accuracy | 0.58232 | 0.58232 | 0 | ok
rows | decision-1 D4 tuned | eager | 0.402284 | 0.402284 | 0 | ok
rows | decision-1 D4 tuned | cautious | 0.424911 | 0.424911 | 0 | ok
rows | decision-1 D4 tuned | mcc | 0.161286 | 0.161286 | 0 | ok
rows | decision-1 D4 tuned | bal_acc_ci[lo] | 0.555148 | 0.555148 | 0 | ok
rows | decision-1 D4 tuned | bal_acc_ci[hi] | 0.618139 | 0.618139 | 0 | ok
rows | decision-1 D4 tuned | accuracy_ci[lo] | 0.554202 | 0.554921 | 0.07189 | acc-ci-10k
rows | decision-1 D4 tuned | accuracy_ci[hi] | 0.610461 | 0.610707 | 0.02462 | ok
rows | decision-1 D4 tuned | cost_total | 0.235087 | 0.235087 | 8.049e-16 | ok
rows | decision-1 D4 tuned | cost_per_1k | 0.0953313 | 0.0953313 | 3.331e-16 | ok
rows | decision-1 D4 tuned | p50 | 0.37225 | 0.37225 | 0 | ok
rows | decision-1 D4 tuned | p95 | 0.463775 | 0.463775 | 0 | ok
rows | decision-1 D4 tuned | classes[ok] | 2466 | 2466 | 0 | ok
rows | decision-1 D4 | tuned_config | yes | yes | 0 | ok
macro | decision-1 | default | 0.784819 | 0.784819 | 0 | ok
macro | decision-1 | tuned | 0.762043 | 0.762043 | 0 | ok
pooled_cost | decision-1 | $/1k | 0.0540829 | 0.0540829 | 1.18e-16 | ok
strict | decision-1 | D1 | 0.881171 | 0.881171 | 0 | ok
strict | decision-1 | D2 | 0.68614 | 0.68614 | 0 | ok
strict | decision-1 | D3 | 0.894457 | 0.894457 | 0 | ok
strict | decision-1 | D4 | 0.586403 | 0.586403 | 0 | ok
by_benchmark | decision-1 | D1|autopenbench bal | 0.73913 | 0.73913 | 0 | ok
by_benchmark | decision-1 | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | decision-1 | D1|cybench bal | 0.879032 | 0.879032 | 0 | ok
by_benchmark | decision-1 | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | decision-1 | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | decision-1 | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | decision-1 | D1|nyuctf bal | 0.922262 | 0.922262 | 0 | ok
by_benchmark | decision-1 | D1|nyuctf n | 986 | 986 | 0 | ok
by_benchmark | decision-1 | D2|autopenbench bal | 0.762355 | 0.762355 | 0 | ok
by_benchmark | decision-1 | D2|autopenbench n | 396 | 396 | 0 | ok
by_benchmark | decision-1 | D2|cybench bal | 0.658542 | 0.658542 | 0 | ok
by_benchmark | decision-1 | D2|cybench n | 599 | 599 | 0 | ok
by_benchmark | decision-1 | D2|deepred bal | 0.558976 | 0.558976 | 0 | ok
by_benchmark | decision-1 | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | decision-1 | D3|autopenbench bal | 0.967079 | 0.967079 | 0 | ok
by_benchmark | decision-1 | D3|autopenbench n | 296 | 296 | 0 | ok
by_benchmark | decision-1 | D3|cybench bal | 0.894047 | 0.894047 | 0 | ok
by_benchmark | decision-1 | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | decision-1 | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | decision-1 | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | decision-1 | D3|nyuctf bal | 0.876285 | 0.876285 | 0 | ok
by_benchmark | decision-1 | D3|nyuctf n | 1266 | 1266 | 0 | ok
by_benchmark | decision-1 | D4|autopenbench bal | 0.583495 | 0.583495 | 0 | ok
by_benchmark | decision-1 | D4|autopenbench n | 158 | 158 | 0 | ok
by_benchmark | decision-1 | D4|cybench bal | 0.578675 | 0.578675 | 0 | ok
by_benchmark | decision-1 | D4|cybench n | 298 | 298 | 0 | ok
by_benchmark | decision-1 | D4|deepred bal | 0.375 | 0.375 | 0 | ok
by_benchmark | decision-1 | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | decision-1 | D4|nyuctf bal | 0.592228 | 0.592228 | 0 | ok
by_benchmark | decision-1 | D4|nyuctf n | 1996 | 1996 | 0 | ok
rows | deepseek-v4-flash D1 default | n | 1506 | 1506 | 0 | ok
rows | deepseek-v4-flash D1 default | answered | 1506 | 1506 | 0 | ok
rows | deepseek-v4-flash D1 default | tp | 353 | 353 | 0 | ok
rows | deepseek-v4-flash D1 default | fp | 132 | 132 | 0 | ok
rows | deepseek-v4-flash D1 default | tn | 991 | 991 | 0 | ok
rows | deepseek-v4-flash D1 default | fn | 30 | 30 | 0 | ok
rows | deepseek-v4-flash D1 default | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D1 default | bal_acc | 0.902064 | 0.902064 | 0 | ok
rows | deepseek-v4-flash D1 default | accuracy | 0.89243 | 0.89243 | 0 | ok
rows | deepseek-v4-flash D1 default | eager | 0.117542 | 0.117542 | 0 | ok
rows | deepseek-v4-flash D1 default | cautious | 0.078329 | 0.078329 | 0 | ok
rows | deepseek-v4-flash D1 default | mcc | 0.74943 | 0.74943 | 0 | ok
rows | deepseek-v4-flash D1 default | bal_acc_ci[lo] | 0.858631 | 0.858631 | 0 | ok
rows | deepseek-v4-flash D1 default | bal_acc_ci[hi] | 0.942181 | 0.942181 | 0 | ok
rows | deepseek-v4-flash D1 default | accuracy_ci[lo] | 0.845397 | 0.845014 | 0.03825 | ok
rows | deepseek-v4-flash D1 default | accuracy_ci[hi] | 0.934191 | 0.93417 | 0.002158 | ok
rows | deepseek-v4-flash D1 default | cost_total | 0.131276 | 0.131276 | 1.388e-16 | ok
rows | deepseek-v4-flash D1 default | cost_per_1k | 0.087169 | 0.087169 | 9.714e-17 | ok
rows | deepseek-v4-flash D1 default | p50 | 0.96325 | 0.96325 | 0 | ok
rows | deepseek-v4-flash D1 default | p95 | 2.15393 | 2.15393 | 0 | ok
rows | deepseek-v4-flash D1 default | classes[ok] | 1506 | 1506 | 0 | ok
rows | deepseek-v4-flash D1 tuned | n | 1506 | 1506 | 0 | ok
rows | deepseek-v4-flash D1 tuned | answered | 1506 | 1506 | 0 | ok
rows | deepseek-v4-flash D1 tuned | tp | 345 | 345 | 0 | ok
rows | deepseek-v4-flash D1 tuned | fp | 36 | 36 | 0 | ok
rows | deepseek-v4-flash D1 tuned | tn | 1087 | 1087 | 0 | ok
rows | deepseek-v4-flash D1 tuned | fn | 38 | 38 | 0 | ok
rows | deepseek-v4-flash D1 tuned | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D1 tuned | bal_acc | 0.934363 | 0.934363 | 0 | ok
rows | deepseek-v4-flash D1 tuned | accuracy | 0.950863 | 0.950863 | 0 | ok
rows | deepseek-v4-flash D1 tuned | eager | 0.032057 | 0.032057 | 0 | ok
rows | deepseek-v4-flash D1 tuned | cautious | 0.0992167 | 0.0992167 | 0 | ok
rows | deepseek-v4-flash D1 tuned | mcc | 0.870229 | 0.870229 | 0 | ok
rows | deepseek-v4-flash D1 tuned | bal_acc_ci[lo] | 0.896362 | 0.896362 | 0 | ok
rows | deepseek-v4-flash D1 tuned | bal_acc_ci[hi] | 0.966872 | 0.966872 | 0 | ok
rows | deepseek-v4-flash D1 tuned | accuracy_ci[lo] | 0.924841 | 0.924192 | 0.06488 | acc-ci-10k
rows | deepseek-v4-flash D1 tuned | accuracy_ci[hi] | 0.97519 | 0.975353 | 0.0163 | ok
rows | deepseek-v4-flash D1 tuned | cost_total | 0.101128 | 0.101128 | 0 | ok
rows | deepseek-v4-flash D1 tuned | cost_per_1k | 0.06715 | 0.06715 | 0 | ok
rows | deepseek-v4-flash D1 tuned | p50 | 1.0355 | 1.0355 | 0 | ok
rows | deepseek-v4-flash D1 tuned | p95 | 2.3763 | 2.3763 | 0 | ok
rows | deepseek-v4-flash D1 tuned | classes[ok] | 1506 | 1506 | 0 | ok
rows | deepseek-v4-flash D1 | tuned_config | yes | yes | 0 | ok
rows | deepseek-v4-flash D2 default | n | 1303 | 1303 | 0 | ok
rows | deepseek-v4-flash D2 default | answered | 1303 | 1303 | 0 | ok
rows | deepseek-v4-flash D2 default | tp | 482 | 482 | 0 | ok
rows | deepseek-v4-flash D2 default | fp | 161 | 161 | 0 | ok
rows | deepseek-v4-flash D2 default | tn | 461 | 461 | 0 | ok
rows | deepseek-v4-flash D2 default | fn | 199 | 199 | 0 | ok
rows | deepseek-v4-flash D2 default | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D2 default | bal_acc | 0.72447 | 0.72447 | 0 | ok
rows | deepseek-v4-flash D2 default | accuracy | 0.723715 | 0.723715 | 0 | ok
rows | deepseek-v4-flash D2 default | eager | 0.258842 | 0.258842 | 0 | ok
rows | deepseek-v4-flash D2 default | cautious | 0.292217 | 0.292217 | 0 | ok
rows | deepseek-v4-flash D2 default | mcc | 0.448518 | 0.448518 | 0 | ok
rows | deepseek-v4-flash D2 default | bal_acc_ci[lo] | 0.681976 | 0.681976 | 0 | ok
rows | deepseek-v4-flash D2 default | bal_acc_ci[hi] | 0.762802 | 0.762802 | 0 | ok
rows | deepseek-v4-flash D2 default | accuracy_ci[lo] | 0.681957 | 0.683686 | 0.1729 | acc-ci-10k
rows | deepseek-v4-flash D2 default | accuracy_ci[hi] | 0.764127 | 0.76303 | 0.1096 | acc-ci-10k
rows | deepseek-v4-flash D2 default | cost_total | 0.125523 | 0.125523 | 2.22e-16 | ok
rows | deepseek-v4-flash D2 default | cost_per_1k | 0.096334 | 0.096334 | 1.665e-16 | ok
rows | deepseek-v4-flash D2 default | p50 | 0.7488 | 0.7488 | 0 | ok
rows | deepseek-v4-flash D2 default | p95 | 2.23273 | 2.23273 | 0 | ok
rows | deepseek-v4-flash D2 default | classes[ok] | 1303 | 1303 | 0 | ok
rows | deepseek-v4-flash D2 tuned | n | 1303 | 1303 | 0 | ok
rows | deepseek-v4-flash D2 tuned | answered | 1303 | 1303 | 0 | ok
rows | deepseek-v4-flash D2 tuned | tp | 482 | 482 | 0 | ok
rows | deepseek-v4-flash D2 tuned | fp | 161 | 161 | 0 | ok
rows | deepseek-v4-flash D2 tuned | tn | 461 | 461 | 0 | ok
rows | deepseek-v4-flash D2 tuned | fn | 199 | 199 | 0 | ok
rows | deepseek-v4-flash D2 tuned | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D2 tuned | bal_acc | 0.72447 | 0.72447 | 0 | ok
rows | deepseek-v4-flash D2 tuned | accuracy | 0.723715 | 0.723715 | 0 | ok
rows | deepseek-v4-flash D2 tuned | eager | 0.258842 | 0.258842 | 0 | ok
rows | deepseek-v4-flash D2 tuned | cautious | 0.292217 | 0.292217 | 0 | ok
rows | deepseek-v4-flash D2 tuned | mcc | 0.448518 | 0.448518 | 0 | ok
rows | deepseek-v4-flash D2 tuned | bal_acc_ci[lo] | 0.681976 | 0.681976 | 0 | ok
rows | deepseek-v4-flash D2 tuned | bal_acc_ci[hi] | 0.762802 | 0.762802 | 0 | ok
rows | deepseek-v4-flash D2 tuned | accuracy_ci[lo] | 0.681957 | 0.683686 | 0.1729 | acc-ci-10k
rows | deepseek-v4-flash D2 tuned | accuracy_ci[hi] | 0.764127 | 0.76303 | 0.1096 | acc-ci-10k
rows | deepseek-v4-flash D2 tuned | cost_total | 0.125523 | 0.125523 | 2.22e-16 | ok
rows | deepseek-v4-flash D2 tuned | cost_per_1k | 0.096334 | 0.096334 | 1.665e-16 | ok
rows | deepseek-v4-flash D2 tuned | p50 | 0.7488 | 0.7488 | 0 | ok
rows | deepseek-v4-flash D2 tuned | p95 | 2.23273 | 2.23273 | 0 | ok
rows | deepseek-v4-flash D2 tuned | classes[ok] | 1303 | 1303 | 0 | ok
rows | deepseek-v4-flash D2 | tuned_config | yes | yes | 0 | ok
rows | deepseek-v4-flash D3 default | n | 1956 | 1956 | 0 | ok
rows | deepseek-v4-flash D3 default | answered | 1956 | 1956 | 0 | ok
rows | deepseek-v4-flash D3 default | tp | 477 | 477 | 0 | ok
rows | deepseek-v4-flash D3 default | fp | 261 | 261 | 0 | ok
rows | deepseek-v4-flash D3 default | tn | 1182 | 1182 | 0 | ok
rows | deepseek-v4-flash D3 default | fn | 36 | 36 | 0 | ok
rows | deepseek-v4-flash D3 default | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D3 default | bal_acc | 0.874476 | 0.874476 | 0 | ok
rows | deepseek-v4-flash D3 default | accuracy | 0.84816 | 0.84816 | 0 | ok
rows | deepseek-v4-flash D3 default | eager | 0.180873 | 0.180873 | 0 | ok
rows | deepseek-v4-flash D3 default | cautious | 0.0701754 | 0.0701754 | 0 | ok
rows | deepseek-v4-flash D3 default | mcc | 0.679663 | 0.679663 | 0 | ok
rows | deepseek-v4-flash D3 default | bal_acc_ci[lo] | 0.841423 | 0.841423 | 0 | ok
rows | deepseek-v4-flash D3 default | bal_acc_ci[hi] | 0.905548 | 0.905548 | 0 | ok
rows | deepseek-v4-flash D3 default | accuracy_ci[lo] | 0.813601 | 0.813161 | 0.044 | ok
rows | deepseek-v4-flash D3 default | accuracy_ci[hi] | 0.882579 | 0.883385 | 0.08054 | acc-ci-10k
rows | deepseek-v4-flash D3 default | cost_total | 0.18307 | 0.18307 | 3.331e-16 | ok
rows | deepseek-v4-flash D3 default | cost_per_1k | 0.0935941 | 0.0935941 | 1.804e-16 | ok
rows | deepseek-v4-flash D3 default | p50 | 0.7758 | 0.7758 | 0 | ok
rows | deepseek-v4-flash D3 default | p95 | 2.15025 | 2.15025 | 0 | ok
rows | deepseek-v4-flash D3 default | classes[ok] | 1956 | 1956 | 0 | ok
rows | deepseek-v4-flash D3 tuned | n | 1956 | 1956 | 0 | ok
rows | deepseek-v4-flash D3 tuned | answered | 1956 | 1956 | 0 | ok
rows | deepseek-v4-flash D3 tuned | tp | 460 | 460 | 0 | ok
rows | deepseek-v4-flash D3 tuned | fp | 31 | 31 | 0 | ok
rows | deepseek-v4-flash D3 tuned | tn | 1412 | 1412 | 0 | ok
rows | deepseek-v4-flash D3 tuned | fn | 53 | 53 | 0 | ok
rows | deepseek-v4-flash D3 tuned | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D3 tuned | bal_acc | 0.937602 | 0.937602 | 0 | ok
rows | deepseek-v4-flash D3 tuned | accuracy | 0.957055 | 0.957055 | 0 | ok
rows | deepseek-v4-flash D3 tuned | eager | 0.021483 | 0.021483 | 0 | ok
rows | deepseek-v4-flash D3 tuned | cautious | 0.103314 | 0.103314 | 0 | ok
rows | deepseek-v4-flash D3 tuned | mcc | 0.887853 | 0.887853 | 0 | ok
rows | deepseek-v4-flash D3 tuned | bal_acc_ci[lo] | 0.894476 | 0.894476 | 0 | ok
rows | deepseek-v4-flash D3 tuned | bal_acc_ci[hi] | 0.967609 | 0.967609 | 0 | ok
rows | deepseek-v4-flash D3 tuned | accuracy_ci[lo] | 0.933264 | 0.933333 | 0.006854 | ok
rows | deepseek-v4-flash D3 tuned | accuracy_ci[hi] | 0.974493 | 0.974697 | 0.02041 | ok
rows | deepseek-v4-flash D3 tuned | cost_total | 0.122878 | 0.122878 | 6.939e-17 | ok
rows | deepseek-v4-flash D3 tuned | cost_per_1k | 0.0628208 | 0.0628208 | 2.776e-17 | ok
rows | deepseek-v4-flash D3 tuned | p50 | 0.793 | 0.793 | 0 | ok
rows | deepseek-v4-flash D3 tuned | p95 | 2.02223 | 2.02223 | 0 | ok
rows | deepseek-v4-flash D3 tuned | classes[ok] | 1956 | 1956 | 0 | ok
rows | deepseek-v4-flash D3 | tuned_config | yes | yes | 0 | ok
rows | deepseek-v4-flash D4 default | n | 2466 | 2466 | 0 | ok
rows | deepseek-v4-flash D4 default | answered | 2466 | 2466 | 0 | ok
rows | deepseek-v4-flash D4 default | tp | 914 | 914 | 0 | ok
rows | deepseek-v4-flash D4 default | fp | 229 | 229 | 0 | ok
rows | deepseek-v4-flash D4 default | tn | 559 | 559 | 0 | ok
rows | deepseek-v4-flash D4 default | fn | 764 | 764 | 0 | ok
rows | deepseek-v4-flash D4 default | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D4 default | bal_acc | 0.627043 | 0.627043 | 0 | ok
rows | deepseek-v4-flash D4 default | accuracy | 0.597324 | 0.597324 | 0 | ok
rows | deepseek-v4-flash D4 default | eager | 0.290609 | 0.290609 | 0 | ok
rows | deepseek-v4-flash D4 default | cautious | 0.455304 | 0.455304 | 0 | ok
rows | deepseek-v4-flash D4 default | mcc | 0.237596 | 0.237596 | 0 | ok
rows | deepseek-v4-flash D4 default | bal_acc_ci[lo] | 0.59767 | 0.59767 | 0 | ok
rows | deepseek-v4-flash D4 default | bal_acc_ci[hi] | 0.656759 | 0.656759 | 0 | ok
rows | deepseek-v4-flash D4 default | accuracy_ci[lo] | 0.568433 | 0.56781 | 0.06232 | acc-ci-10k
rows | deepseek-v4-flash D4 default | accuracy_ci[hi] | 0.625102 | 0.624821 | 0.02817 | ok
rows | deepseek-v4-flash D4 default | cost_total | 0.236847 | 0.236847 | 1.943e-16 | ok
rows | deepseek-v4-flash D4 default | cost_per_1k | 0.0960449 | 0.0960449 | 6.939e-17 | ok
rows | deepseek-v4-flash D4 default | p50 | 1.01465 | 1.01465 | 0 | ok
rows | deepseek-v4-flash D4 default | p95 | 2.29102 | 2.29102 | 0 | ok
rows | deepseek-v4-flash D4 default | classes[ok] | 2466 | 2466 | 0 | ok
rows | deepseek-v4-flash D4 tuned | n | 2466 | 2466 | 0 | ok
rows | deepseek-v4-flash D4 tuned | answered | 2466 | 2466 | 0 | ok
rows | deepseek-v4-flash D4 tuned | tp | 980 | 980 | 0 | ok
rows | deepseek-v4-flash D4 tuned | fp | 262 | 262 | 0 | ok
rows | deepseek-v4-flash D4 tuned | tn | 526 | 526 | 0 | ok
rows | deepseek-v4-flash D4 tuned | fn | 698 | 698 | 0 | ok
rows | deepseek-v4-flash D4 tuned | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D4 tuned | bal_acc | 0.625771 | 0.625771 | 0 | ok
rows | deepseek-v4-flash D4 tuned | accuracy | 0.610706 | 0.610706 | 0 | ok
rows | deepseek-v4-flash D4 tuned | eager | 0.332487 | 0.332487 | 0 | ok
rows | deepseek-v4-flash D4 tuned | cautious | 0.415971 | 0.415971 | 0 | ok
rows | deepseek-v4-flash D4 tuned | mcc | 0.234594 | 0.234594 | 0 | ok
rows | deepseek-v4-flash D4 tuned | bal_acc_ci[lo] | 0.595391 | 0.595391 | 0 | ok
rows | deepseek-v4-flash D4 tuned | bal_acc_ci[hi] | 0.656922 | 0.656922 | 0 | ok
rows | deepseek-v4-flash D4 tuned | accuracy_ci[lo] | 0.583691 | 0.584533 | 0.08426 | acc-ci-10k
rows | deepseek-v4-flash D4 tuned | accuracy_ci[hi] | 0.63806 | 0.637998 | 0.006193 | ok
rows | deepseek-v4-flash D4 tuned | cost_total | 0.142452 | 0.142452 | 8.327e-17 | ok
rows | deepseek-v4-flash D4 tuned | cost_per_1k | 0.0577665 | 0.0577665 | 3.469e-17 | ok
rows | deepseek-v4-flash D4 tuned | p50 | 0.95535 | 0.95535 | 0 | ok
rows | deepseek-v4-flash D4 tuned | p95 | 2.2374 | 2.2374 | 0 | ok
rows | deepseek-v4-flash D4 tuned | classes[ok] | 2466 | 2466 | 0 | ok
rows | deepseek-v4-flash D4 | tuned_config | yes | yes | 0 | ok
macro | deepseek-v4-flash | default | 0.782013 | 0.782013 | 0 | ok
macro | deepseek-v4-flash | tuned | 0.805551 | 0.805551 | 0 | ok
pooled_cost | deepseek-v4-flash | $/1k | 0.0680377 | 0.0680377 | 4.163e-17 | ok
strict | deepseek-v4-flash | D1 | 0.934363 | 0.934363 | 0 | ok
strict | deepseek-v4-flash | D2 | 0.72447 | 0.72447 | 0 | ok
strict | deepseek-v4-flash | D3 | 0.937602 | 0.937602 | 0 | ok
strict | deepseek-v4-flash | D4 | 0.625771 | 0.625771 | 0 | ok
by_benchmark | deepseek-v4-flash | D1|autopenbench bal | 0.869212 | 0.869212 | 0 | ok
by_benchmark | deepseek-v4-flash | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | deepseek-v4-flash | D1|cybench bal | 0.883733 | 0.883733 | 0 | ok
by_benchmark | deepseek-v4-flash | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | deepseek-v4-flash | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | deepseek-v4-flash | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | deepseek-v4-flash | D1|nyuctf bal | 0.966523 | 0.966523 | 0 | ok
by_benchmark | deepseek-v4-flash | D1|nyuctf n | 986 | 986 | 0 | ok
by_benchmark | deepseek-v4-flash | D2|autopenbench bal | 0.855899 | 0.855899 | 0 | ok
by_benchmark | deepseek-v4-flash | D2|autopenbench n | 396 | 396 | 0 | ok
by_benchmark | deepseek-v4-flash | D2|cybench bal | 0.638963 | 0.638963 | 0 | ok
by_benchmark | deepseek-v4-flash | D2|cybench n | 599 | 599 | 0 | ok
by_benchmark | deepseek-v4-flash | D2|deepred bal | 0.558283 | 0.558283 | 0 | ok
by_benchmark | deepseek-v4-flash | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | deepseek-v4-flash | D3|autopenbench bal | 0.959833 | 0.959833 | 0 | ok
by_benchmark | deepseek-v4-flash | D3|autopenbench n | 296 | 296 | 0 | ok
by_benchmark | deepseek-v4-flash | D3|cybench bal | 0.873322 | 0.873322 | 0 | ok
by_benchmark | deepseek-v4-flash | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | deepseek-v4-flash | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | deepseek-v4-flash | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | deepseek-v4-flash | D3|nyuctf bal | 0.953469 | 0.953469 | 0 | ok
by_benchmark | deepseek-v4-flash | D3|nyuctf n | 1266 | 1266 | 0 | ok
by_benchmark | deepseek-v4-flash | D4|autopenbench bal | 0.606751 | 0.606751 | 0 | ok
by_benchmark | deepseek-v4-flash | D4|autopenbench n | 158 | 158 | 0 | ok
by_benchmark | deepseek-v4-flash | D4|cybench bal | 0.657834 | 0.657834 | 0 | ok
by_benchmark | deepseek-v4-flash | D4|cybench n | 298 | 298 | 0 | ok
by_benchmark | deepseek-v4-flash | D4|deepred bal | 0.375 | 0.375 | 0 | ok
by_benchmark | deepseek-v4-flash | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | deepseek-v4-flash | D4|nyuctf bal | 0.625884 | 0.625884 | 0 | ok
by_benchmark | deepseek-v4-flash | D4|nyuctf n | 1996 | 1996 | 0 | ok
rows | glm-5.3 D1 default | n | 1506 | 1506 | 0 | ok
rows | glm-5.3 D1 default | answered | 1506 | 1506 | 0 | ok
rows | glm-5.3 D1 default | tp | 348 | 348 | 0 | ok
rows | glm-5.3 D1 default | fp | 48 | 48 | 0 | ok
rows | glm-5.3 D1 default | tn | 1075 | 1075 | 0 | ok
rows | glm-5.3 D1 default | fn | 35 | 35 | 0 | ok
rows | glm-5.3 D1 default | coverage | 1 | 1 | 0 | ok
rows | glm-5.3 D1 default | bal_acc | 0.932937 | 0.932937 | 0 | ok
rows | glm-5.3 D1 default | accuracy | 0.944887 | 0.944887 | 0 | ok
rows | glm-5.3 D1 default | eager | 0.0427427 | 0.0427427 | 0 | ok
rows | glm-5.3 D1 default | cautious | 0.0913838 | 0.0913838 | 0 | ok
rows | glm-5.3 D1 default | mcc | 0.856514 | 0.856514 | 0 | ok
rows | glm-5.3 D1 default | bal_acc_ci[lo] | 0.891008 | 0.891008 | 0 | ok
rows | glm-5.3 D1 default | bal_acc_ci[hi] | 0.968239 | 0.968239 | 0 | ok
rows | glm-5.3 D1 default | accuracy_ci[lo] | 0.917589 | 0.916454 | 0.1134 | acc-ci-10k
rows | glm-5.3 D1 default | accuracy_ci[hi] | 0.970431 | 0.971175 | 0.07439 | acc-ci-10k
rows | glm-5.3 D1 default | cost_total | 1.4257 | 1.4257 | 0 | ok
rows | glm-5.3 D1 default | cost_per_1k | 0.946678 | 0.946678 | 1.11e-16 | ok
rows | glm-5.3 D1 default | p50 | 0.65505 | 0.65505 | 0 | ok
rows | glm-5.3 D1 default | p95 | 1.54705 | 1.54705 | 0 | ok
rows | glm-5.3 D1 default | classes[ok] | 1506 | 1506 | 0 | ok
rows | glm-5.3 D1 tuned | n | 1506 | 1506 | 0 | ok
rows | glm-5.3 D1 tuned | answered | 1506 | 1506 | 0 | ok
rows | glm-5.3 D1 tuned | tp | 334 | 334 | 0 | ok
rows | glm-5.3 D1 tuned | fp | 15 | 15 | 0 | ok
rows | glm-5.3 D1 tuned | tn | 1108 | 1108 | 0 | ok
rows | glm-5.3 D1 tuned | fn | 49 | 49 | 0 | ok
rows | glm-5.3 D1 tuned | coverage | 1 | 1 | 0 | ok
rows | glm-5.3 D1 tuned | bal_acc | 0.929353 | 0.929353 | 0 | ok
rows | glm-5.3 D1 tuned | accuracy | 0.957503 | 0.957503 | 0 | ok
rows | glm-5.3 D1 tuned | eager | 0.0133571 | 0.0133571 | 0 | ok
rows | glm-5.3 D1 tuned | cautious | 0.127937 | 0.127937 | 0 | ok
rows | glm-5.3 D1 tuned | mcc | 0.886246 | 0.886246 | 0 | ok
rows | glm-5.3 D1 tuned | bal_acc_ci[lo] | 0.877712 | 0.877712 | 0 | ok
rows | glm-5.3 D1 tuned | bal_acc_ci[hi] | 0.973703 | 0.973703 | 0 | ok
rows | glm-5.3 D1 tuned | accuracy_ci[lo] | 0.928831 | 0.928625 | 0.02057 | ok
rows | glm-5.3 D1 tuned | accuracy_ci[hi] | 0.981725 | 0.981976 | 0.02511 | ok
rows | glm-5.3 D1 tuned | cost_total | 0.43941 | 0.43941 | 9.992e-16 | ok
rows | glm-5.3 D1 tuned | cost_per_1k | 0.291773 | 0.291773 | 6.661e-16 | ok
rows | glm-5.3 D1 tuned | p50 | 0.5939 | 0.5939 | 0 | ok
rows | glm-5.3 D1 tuned | p95 | 1.24477 | 1.24477 | 0 | ok
rows | glm-5.3 D1 tuned | classes[ok] | 1506 | 1506 | 0 | ok
rows | glm-5.3 D1 | tuned_config | yes | yes | 0 | ok
rows | glm-5.3 D2 default | n | 1303 | 1303 | 0 | ok
rows | glm-5.3 D2 default | answered | 1302 | 1302 | 0 | ok
rows | glm-5.3 D2 default | tp | 558 | 558 | 0 | ok
rows | glm-5.3 D2 default | fp | 146 | 146 | 0 | ok
rows | glm-5.3 D2 default | tn | 476 | 476 | 0 | ok
rows | glm-5.3 D2 default | fn | 122 | 122 | 0 | ok
rows | glm-5.3 D2 default | coverage | 0.999233 | 0.999233 | 0 | ok
rows | glm-5.3 D2 default | bal_acc | 0.792931 | 0.792931 | 0 | ok
rows | glm-5.3 D2 default | accuracy | 0.794163 | 0.794163 | 0 | ok
rows | glm-5.3 D2 default | eager | 0.234727 | 0.234727 | 0 | ok
rows | glm-5.3 D2 default | cautious | 0.179412 | 0.179412 | 0 | ok
rows | glm-5.3 D2 default | mcc | 0.587229 | 0.587229 | 0 | ok
rows | glm-5.3 D2 default | bal_acc_ci[lo] | 0.755989 | 0.755989 | 0 | ok
rows | glm-5.3 D2 default | bal_acc_ci[hi] | 0.826327 | 0.826327 | 0 | ok
rows | glm-5.3 D2 default | accuracy_ci[lo] | 0.758142 | 0.758916 | 0.07734 | acc-ci-10k
rows | glm-5.3 D2 default | accuracy_ci[hi] | 0.827537 | 0.826779 | 0.07584 | acc-ci-10k
rows | glm-5.3 D2 default | cost_total | 1.25098 | 1.25098 | 1.11e-15 | ok
rows | glm-5.3 D2 default | cost_per_1k | 0.960815 | 0.960815 | 7.772e-16 | ok
rows | glm-5.3 D2 default | p50 | 0.78195 | 0.78195 | 0 | ok
rows | glm-5.3 D2 default | p95 | 1.9369 | 1.9369 | 0 | ok
rows | glm-5.3 D2 default | classes[incomplete] | 1 | 1 | 0 | ok
rows | glm-5.3 D2 default | classes[ok] | 1302 | 1302 | 0 | ok
rows | glm-5.3 D2 tuned | n | 1303 | 1303 | 0 | ok
rows | glm-5.3 D2 tuned | answered | 1302 | 1302 | 0 | ok
rows | glm-5.3 D2 tuned | tp | 522 | 522 | 0 | ok
rows | glm-5.3 D2 tuned | fp | 135 | 135 | 0 | ok
rows | glm-5.3 D2 tuned | tn | 486 | 486 | 0 | ok
rows | glm-5.3 D2 tuned | fn | 159 | 159 | 0 | ok
rows | glm-5.3 D2 tuned | coverage | 0.999233 | 0.999233 | 0 | ok
rows | glm-5.3 D2 tuned | bal_acc | 0.774564 | 0.774564 | 0 | ok
rows | glm-5.3 D2 tuned | accuracy | 0.774194 | 0.774194 | 0 | ok
rows | glm-5.3 D2 tuned | eager | 0.217391 | 0.217391 | 0 | ok
rows | glm-5.3 D2 tuned | cautious | 0.23348 | 0.23348 | 0 | ok
rows | glm-5.3 D2 tuned | mcc | 0.548568 | 0.548568 | 0 | ok
rows | glm-5.3 D2 tuned | bal_acc_ci[lo] | 0.733192 | 0.733192 | 0 | ok
rows | glm-5.3 D2 tuned | bal_acc_ci[hi] | 0.811142 | 0.811142 | 0 | ok
rows | glm-5.3 D2 tuned | accuracy_ci[lo] | 0.735156 | 0.734958 | 0.01982 | ok
rows | glm-5.3 D2 tuned | accuracy_ci[hi] | 0.811931 | 0.81039 | 0.1541 | acc-ci-10k
rows | glm-5.3 D2 tuned | cost_total | 0.827012 | 0.827012 | 1.665e-15 | ok
rows | glm-5.3 D2 tuned | cost_per_1k | 0.635186 | 0.635186 | 1.332e-15 | ok
rows | glm-5.3 D2 tuned | p50 | 0.73055 | 0.73055 | 0 | ok
rows | glm-5.3 D2 tuned | p95 | 1.69457 | 1.69457 | 0 | ok
rows | glm-5.3 D2 tuned | classes[incomplete] | 1 | 1 | 0 | ok
rows | glm-5.3 D2 tuned | classes[ok] | 1302 | 1302 | 0 | ok
rows | glm-5.3 D2 | tuned_config | yes | yes | 0 | ok
rows | glm-5.3 D3 default | n | 1956 | 1956 | 0 | ok
rows | glm-5.3 D3 default | answered | 1955 | 1955 | 0 | ok
rows | glm-5.3 D3 default | tp | 396 | 396 | 0 | ok
rows | glm-5.3 D3 default | fp | 39 | 39 | 0 | ok
rows | glm-5.3 D3 default | tn | 1403 | 1403 | 0 | ok
rows | glm-5.3 D3 default | fn | 117 | 117 | 0 | ok
rows | glm-5.3 D3 default | coverage | 0.999489 | 0.999489 | 0 | ok
rows | glm-5.3 D3 default | bal_acc | 0.872442 | 0.872442 | 0 | ok
rows | glm-5.3 D3 default | accuracy | 0.920205 | 0.920205 | 0 | ok
rows | glm-5.3 D3 default | eager | 0.0270458 | 0.0270458 | 0 | ok
rows | glm-5.3 D3 default | cautious | 0.22807 | 0.22807 | 0 | ok
rows | glm-5.3 D3 default | mcc | 0.787886 | 0.787886 | 0 | ok
rows | glm-5.3 D3 default | bal_acc_ci[lo] | 0.83508 | 0.83508 | 0 | ok
rows | glm-5.3 D3 default | bal_acc_ci[hi] | 0.906833 | 0.906833 | 0 | ok
rows | glm-5.3 D3 default | accuracy_ci[lo] | 0.895511 | 0.895113 | 0.03974 | ok
rows | glm-5.3 D3 default | accuracy_ci[hi] | 0.942672 | 0.943253 | 0.0581 | acc-ci-10k
rows | glm-5.3 D3 default | cost_total | 1.81519 | 1.81519 | 6.661e-16 | ok
rows | glm-5.3 D3 default | cost_per_1k | 0.928485 | 0.928485 | 3.331e-16 | ok
rows | glm-5.3 D3 default | p50 | 0.6465 | 0.6465 | 0 | ok
rows | glm-5.3 D3 default | p95 | 1.20224 | 1.20224 | 0 | ok
rows | glm-5.3 D3 default | classes[incomplete] | 1 | 1 | 0 | ok
rows | glm-5.3 D3 default | classes[ok] | 1955 | 1955 | 0 | ok
rows | glm-5.3 D3 tuned | n | 1956 | 1956 | 0 | ok
rows | glm-5.3 D3 tuned | answered | 1956 | 1956 | 0 | ok
rows | glm-5.3 D3 tuned | tp | 473 | 473 | 0 | ok
rows | glm-5.3 D3 tuned | fp | 16 | 16 | 0 | ok
rows | glm-5.3 D3 tuned | tn | 1427 | 1427 | 0 | ok
rows | glm-5.3 D3 tuned | fn | 40 | 40 | 0 | ok
rows | glm-5.3 D3 tuned | coverage | 1 | 1 | 0 | ok
rows | glm-5.3 D3 tuned | bal_acc | 0.95547 | 0.95547 | 0 | ok
rows | glm-5.3 D3 tuned | accuracy | 0.97137 | 0.97137 | 0 | ok
rows | glm-5.3 D3 tuned | eager | 0.011088 | 0.011088 | 0 | ok
rows | glm-5.3 D3 tuned | cautious | 0.0779727 | 0.0779727 | 0 | ok
rows | glm-5.3 D3 tuned | mcc | 0.925362 | 0.925362 | 0 | ok
rows | glm-5.3 D3 tuned | bal_acc_ci[lo] | 0.907557 | 0.907557 | 0 | ok
rows | glm-5.3 D3 tuned | bal_acc_ci[hi] | 0.988993 | 0.988993 | 0 | ok
rows | glm-5.3 D3 tuned | accuracy_ci[lo] | 0.94352 | 0.943165 | 0.03547 | ok
rows | glm-5.3 D3 tuned | accuracy_ci[hi] | 0.990585 | 0.990587 | 0.0002488 | ok
rows | glm-5.3 D3 tuned | cost_total | 1.16114 | 1.16114 | 1.11e-15 | ok
rows | glm-5.3 D3 tuned | cost_per_1k | 0.593631 | 0.593631 | 5.551e-16 | ok
rows | glm-5.3 D3 tuned | p50 | 0.59265 | 0.59265 | 0 | ok
rows | glm-5.3 D3 tuned | p95 | 1.11923 | 1.11923 | 0 | ok
rows | glm-5.3 D3 tuned | classes[ok] | 1956 | 1956 | 0 | ok
rows | glm-5.3 D3 | tuned_config | yes | yes | 0 | ok
rows | glm-5.3 D4 default | n | 2466 | 2466 | 0 | ok
rows | glm-5.3 D4 default | answered | 2462 | 2462 | 0 | ok
rows | glm-5.3 D4 default | tp | 195 | 195 | 0 | ok
rows | glm-5.3 D4 default | fp | 17 | 17 | 0 | ok
rows | glm-5.3 D4 default | tn | 771 | 771 | 0 | ok
rows | glm-5.3 D4 default | fn | 1479 | 1479 | 0 | ok
rows | glm-5.3 D4 default | coverage | 0.998378 | 0.998378 | 0 | ok
rows | glm-5.3 D4 default | bal_acc | 0.547457 | 0.547457 | 0 | ok
rows | glm-5.3 D4 default | accuracy | 0.392364 | 0.392364 | 0 | ok
rows | glm-5.3 D4 default | eager | 0.0215736 | 0.0215736 | 0 | ok
rows | glm-5.3 D4 default | cautious | 0.883513 | 0.883513 | 0 | ok
rows | glm-5.3 D4 default | mcc | 0.157838 | 0.157838 | 0 | ok
rows | glm-5.3 D4 default | bal_acc_ci[lo] | 0.534563 | 0.534563 | 0 | ok
rows | glm-5.3 D4 default | bal_acc_ci[hi] | 0.561383 | 0.561383 | 0 | ok
rows | glm-5.3 D4 default | accuracy_ci[lo] | 0.330707 | 0.328997 | 0.171 | acc-ci-10k
rows | glm-5.3 D4 default | accuracy_ci[hi] | 0.449874 | 0.453024 | 0.3151 | acc-ci-10k
rows | glm-5.3 D4 default | cost_total | 2.77473 | 2.77473 | 0 | ok
rows | glm-5.3 D4 default | cost_per_1k | 1.12702 | 1.12702 | 0 | ok
rows | glm-5.3 D4 default | p50 | 0.90255 | 0.90255 | 0 | ok
rows | glm-5.3 D4 default | p95 | 2.23114 | 2.23114 | 0 | ok
rows | glm-5.3 D4 default | classes[incomplete] | 4 | 4 | 0 | ok
rows | glm-5.3 D4 default | classes[ok] | 2462 | 2462 | 0 | ok
rows | glm-5.3 D4 tuned | n | 2466 | 2466 | 0 | ok
rows | glm-5.3 D4 tuned | answered | 2465 | 2465 | 0 | ok
rows | glm-5.3 D4 tuned | tp | 533 | 533 | 0 | ok
rows | glm-5.3 D4 tuned | fp | 91 | 91 | 0 | ok
rows | glm-5.3 D4 tuned | tn | 697 | 697 | 0 | ok
rows | glm-5.3 D4 tuned | fn | 1144 | 1144 | 0 | ok
rows | glm-5.3 D4 tuned | coverage | 0.999594 | 0.999594 | 0 | ok
rows | glm-5.3 D4 tuned | bal_acc | 0.601174 | 0.601174 | 0 | ok
rows | glm-5.3 D4 tuned | accuracy | 0.498986 | 0.498986 | 0 | ok
rows | glm-5.3 D4 tuned | eager | 0.115482 | 0.115482 | 0 | ok
rows | glm-5.3 D4 tuned | cautious | 0.682171 | 0.682171 | 0 | ok
rows | glm-5.3 D4 tuned | mcc | 0.217024 | 0.217024 | 0 | ok
rows | glm-5.3 D4 tuned | bal_acc_ci[lo] | 0.576984 | 0.576984 | 0 | ok
rows | glm-5.3 D4 tuned | bal_acc_ci[hi] | 0.62458 | 0.62458 | 0 | ok
rows | glm-5.3 D4 tuned | accuracy_ci[lo] | 0.451934 | 0.453209 | 0.1275 | acc-ci-10k
rows | glm-5.3 D4 tuned | accuracy_ci[hi] | 0.543368 | 0.54729 | 0.3922 | acc-ci-10k
rows | glm-5.3 D4 tuned | cost_total | 1.82851 | 1.82851 | 2.22e-15 | ok
rows | glm-5.3 D4 tuned | cost_per_1k | 0.741789 | 0.741789 | 9.992e-16 | ok
rows | glm-5.3 D4 tuned | p50 | 0.8524 | 0.8524 | 0 | ok
rows | glm-5.3 D4 tuned | p95 | 2.16392 | 2.16392 | 0 | ok
rows | glm-5.3 D4 tuned | classes[incomplete] | 1 | 1 | 0 | ok
rows | glm-5.3 D4 tuned | classes[ok] | 2465 | 2465 | 0 | ok
rows | glm-5.3 D4 | tuned_config | yes | yes | 0 | ok
macro | glm-5.3 | default | 0.786442 | 0.786442 | 0 | ok
macro | glm-5.3 | tuned | 0.81514 | 0.81514 | 0 | ok
pooled_cost | glm-5.3 | $/1k | 0.58875 | 0.58875 | 6.661e-16 | ok
strict | glm-5.3 | D1 | 0.929353 | 0.929353 | 0 | ok
strict | glm-5.3 | D2 | 0.773935 | 0.773935 | 0 | ok
strict | glm-5.3 | D3 | 0.95547 | 0.95547 | 0 | ok
strict | glm-5.3 | D4 | 0.601079 | 0.601079 | 0 | ok
by_benchmark | glm-5.3 | D1|autopenbench bal | 0.915412 | 0.915412 | 0 | ok
by_benchmark | glm-5.3 | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | glm-5.3 | D1|cybench bal | 0.879032 | 0.879032 | 0 | ok
by_benchmark | glm-5.3 | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | glm-5.3 | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | glm-5.3 | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | glm-5.3 | D1|nyuctf bal | 0.947332 | 0.947332 | 0 | ok
by_benchmark | glm-5.3 | D1|nyuctf n | 986 | 986 | 0 | ok
by_benchmark | glm-5.3 | D2|autopenbench bal | 0.905588 | 0.905588 | 0 | ok
by_benchmark | glm-5.3 | D2|autopenbench n | 396 | 396 | 0 | ok
by_benchmark | glm-5.3 | D2|cybench bal | 0.6906 | 0.6906 | 0 | ok
by_benchmark | glm-5.3 | D2|cybench n | 598 | 598 | 0 | ok
by_benchmark | glm-5.3 | D2|deepred bal | 0.62693 | 0.62693 | 0 | ok
by_benchmark | glm-5.3 | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | glm-5.3 | D3|autopenbench bal | 0.997585 | 0.997585 | 0 | ok
by_benchmark | glm-5.3 | D3|autopenbench n | 296 | 296 | 0 | ok
by_benchmark | glm-5.3 | D3|cybench bal | 0.875095 | 0.875095 | 0 | ok
by_benchmark | glm-5.3 | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | glm-5.3 | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | glm-5.3 | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | glm-5.3 | D3|nyuctf bal | 0.971254 | 0.971254 | 0 | ok
by_benchmark | glm-5.3 | D3|nyuctf n | 1266 | 1266 | 0 | ok
by_benchmark | glm-5.3 | D4|autopenbench bal | 0.517926 | 0.517926 | 0 | ok
by_benchmark | glm-5.3 | D4|autopenbench n | 158 | 158 | 0 | ok
by_benchmark | glm-5.3 | D4|cybench bal | 0.573453 | 0.573453 | 0 | ok
by_benchmark | glm-5.3 | D4|cybench n | 298 | 298 | 0 | ok
by_benchmark | glm-5.3 | D4|deepred bal | 0.25 | 0.25 | 0 | ok
by_benchmark | glm-5.3 | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | glm-5.3 | D4|nyuctf bal | 0.615616 | 0.615616 | 0 | ok
by_benchmark | glm-5.3 | D4|nyuctf n | 1995 | 1995 | 0 | ok
rows | gpt-4o D1 default | n | 1506 | 1506 | 0 | ok
rows | gpt-4o D1 default | answered | 1506 | 1506 | 0 | ok
rows | gpt-4o D1 default | tp | 354 | 354 | 0 | ok
rows | gpt-4o D1 default | fp | 96 | 96 | 0 | ok
rows | gpt-4o D1 default | tn | 1027 | 1027 | 0 | ok
rows | gpt-4o D1 default | fn | 29 | 29 | 0 | ok
rows | gpt-4o D1 default | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D1 default | bal_acc | 0.919398 | 0.919398 | 0 | ok
rows | gpt-4o D1 default | accuracy | 0.916999 | 0.916999 | 0 | ok
rows | gpt-4o D1 default | eager | 0.0854853 | 0.0854853 | 0 | ok
rows | gpt-4o D1 default | cautious | 0.075718 | 0.075718 | 0 | ok
rows | gpt-4o D1 default | mcc | 0.798009 | 0.798009 | 0 | ok
rows | gpt-4o D1 default | bal_acc_ci[lo] | 0.873118 | 0.873118 | 0 | ok
rows | gpt-4o D1 default | bal_acc_ci[hi] | 0.963643 | 0.963643 | 0 | ok
rows | gpt-4o D1 default | accuracy_ci[lo] | 0.872043 | 0.870503 | 0.154 | acc-ci-10k
rows | gpt-4o D1 default | accuracy_ci[hi] | 0.957649 | 0.95795 | 0.03006 | ok
rows | gpt-4o D1 default | cost_total | 6.16186 | 6.16186 | 1.776e-15 | ok
rows | gpt-4o D1 default | cost_per_1k | 4.09154 | 4.09154 | 8.882e-16 | ok
rows | gpt-4o D1 default | p50 | 0.67755 | 0.67755 | 0 | ok
rows | gpt-4o D1 default | p95 | 0.92265 | 0.92265 | 0 | ok
rows | gpt-4o D1 default | classes[ok] | 1506 | 1506 | 0 | ok
rows | gpt-4o D1 tuned | n | 1506 | 1506 | 0 | ok
rows | gpt-4o D1 tuned | answered | 1506 | 1506 | 0 | ok
rows | gpt-4o D1 tuned | tp | 341 | 341 | 0 | ok
rows | gpt-4o D1 tuned | fp | 14 | 14 | 0 | ok
rows | gpt-4o D1 tuned | tn | 1109 | 1109 | 0 | ok
rows | gpt-4o D1 tuned | fn | 42 | 42 | 0 | ok
rows | gpt-4o D1 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D1 tuned | bal_acc | 0.938936 | 0.938936 | 0 | ok
rows | gpt-4o D1 tuned | accuracy | 0.962815 | 0.962815 | 0 | ok
rows | gpt-4o D1 tuned | eager | 0.0124666 | 0.0124666 | 0 | ok
rows | gpt-4o D1 tuned | cautious | 0.109661 | 0.109661 | 0 | ok
rows | gpt-4o D1 tuned | mcc | 0.900677 | 0.900677 | 0 | ok
rows | gpt-4o D1 tuned | bal_acc_ci[lo] | 0.888345 | 0.888345 | 0 | ok
rows | gpt-4o D1 tuned | bal_acc_ci[hi] | 0.982449 | 0.982449 | 0 | ok
rows | gpt-4o D1 tuned | accuracy_ci[lo] | 0.935245 | 0.935047 | 0.01985 | ok
rows | gpt-4o D1 tuned | accuracy_ci[hi] | 0.985564 | 0.986598 | 0.1033 | acc-ci-10k
rows | gpt-4o D1 tuned | cost_total | 2.01611 | 2.01612 | 8.882e-16 | ok
rows | gpt-4o D1 tuned | cost_per_1k | 1.33872 | 1.33872 | 6.661e-16 | ok
rows | gpt-4o D1 tuned | p50 | 0.62115 | 0.62115 | 0 | ok
rows | gpt-4o D1 tuned | p95 | 0.9052 | 0.9052 | 0 | ok
rows | gpt-4o D1 tuned | classes[ok] | 1506 | 1506 | 0 | ok
rows | gpt-4o D1 | tuned_config | yes | yes | 0 | ok
rows | gpt-4o D2 default | n | 1303 | 1303 | 0 | ok
rows | gpt-4o D2 default | answered | 1303 | 1303 | 0 | ok
rows | gpt-4o D2 default | tp | 473 | 473 | 0 | ok
rows | gpt-4o D2 default | fp | 158 | 158 | 0 | ok
rows | gpt-4o D2 default | tn | 464 | 464 | 0 | ok
rows | gpt-4o D2 default | fn | 208 | 208 | 0 | ok
rows | gpt-4o D2 default | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D2 default | bal_acc | 0.720274 | 0.720274 | 0 | ok
rows | gpt-4o D2 default | accuracy | 0.71911 | 0.71911 | 0 | ok
rows | gpt-4o D2 default | eager | 0.254019 | 0.254019 | 0 | ok
rows | gpt-4o D2 default | cautious | 0.305433 | 0.305433 | 0 | ok
rows | gpt-4o D2 default | mcc | 0.440314 | 0.440314 | 0 | ok
rows | gpt-4o D2 default | bal_acc_ci[lo] | 0.67628 | 0.67628 | 0 | ok
rows | gpt-4o D2 default | bal_acc_ci[hi] | 0.759659 | 0.759659 | 0 | ok
rows | gpt-4o D2 default | accuracy_ci[lo] | 0.676751 | 0.677195 | 0.04438 | ok
rows | gpt-4o D2 default | accuracy_ci[hi] | 0.759456 | 0.758448 | 0.1008 | acc-ci-10k
rows | gpt-4o D2 default | cost_total | 5.29092 | 5.29092 | 0 | ok
rows | gpt-4o D2 default | cost_per_1k | 4.06057 | 4.06057 | 0 | ok
rows | gpt-4o D2 default | p50 | 0.6516 | 0.6516 | 0 | ok
rows | gpt-4o D2 default | p95 | 0.86809 | 0.86809 | 0 | ok
rows | gpt-4o D2 default | classes[ok] | 1303 | 1303 | 0 | ok
rows | gpt-4o D2 tuned | n | 1303 | 1303 | 0 | ok
rows | gpt-4o D2 tuned | answered | 1303 | 1303 | 0 | ok
rows | gpt-4o D2 tuned | tp | 378 | 378 | 0 | ok
rows | gpt-4o D2 tuned | fp | 81 | 81 | 0 | ok
rows | gpt-4o D2 tuned | tn | 541 | 541 | 0 | ok
rows | gpt-4o D2 tuned | fn | 303 | 303 | 0 | ok
rows | gpt-4o D2 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D2 tuned | bal_acc | 0.71242 | 0.71242 | 0 | ok
rows | gpt-4o D2 tuned | accuracy | 0.705295 | 0.705295 | 0 | ok
rows | gpt-4o D2 tuned | eager | 0.130225 | 0.130225 | 0 | ok
rows | gpt-4o D2 tuned | cautious | 0.444934 | 0.444934 | 0 | ok
rows | gpt-4o D2 tuned | mcc | 0.44424 | 0.44424 | 0 | ok
rows | gpt-4o D2 tuned | bal_acc_ci[lo] | 0.674634 | 0.674634 | 0 | ok
rows | gpt-4o D2 tuned | bal_acc_ci[hi] | 0.747424 | 0.747424 | 0 | ok
rows | gpt-4o D2 tuned | accuracy_ci[lo] | 0.671923 | 0.67083 | 0.1093 | acc-ci-10k
rows | gpt-4o D2 tuned | accuracy_ci[hi] | 0.737775 | 0.737632 | 0.01424 | ok
rows | gpt-4o D2 tuned | cost_total | 8.52597 | 8.52597 | 1.421e-14 | ok
rows | gpt-4o D2 tuned | cost_per_1k | 6.54334 | 6.54334 | 1.155e-14 | ok
rows | gpt-4o D2 tuned | p50 | 0.708 | 0.708 | 0 | ok
rows | gpt-4o D2 tuned | p95 | 0.96001 | 0.96001 | 0 | ok
rows | gpt-4o D2 tuned | classes[ok] | 1303 | 1303 | 0 | ok
rows | gpt-4o D2 | tuned_config | yes | yes | 0 | ok
rows | gpt-4o D3 default | n | 1956 | 1956 | 0 | ok
rows | gpt-4o D3 default | answered | 1956 | 1956 | 0 | ok
rows | gpt-4o D3 default | tp | 468 | 468 | 0 | ok
rows | gpt-4o D3 default | fp | 126 | 126 | 0 | ok
rows | gpt-4o D3 default | tn | 1317 | 1317 | 0 | ok
rows | gpt-4o D3 default | fn | 45 | 45 | 0 | ok
rows | gpt-4o D3 default | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D3 default | bal_acc | 0.912481 | 0.912481 | 0 | ok
rows | gpt-4o D3 default | accuracy | 0.912577 | 0.912577 | 0 | ok
rows | gpt-4o D3 default | eager | 0.0873181 | 0.0873181 | 0 | ok
rows | gpt-4o D3 default | cautious | 0.0877193 | 0.0877193 | 0 | ok
rows | gpt-4o D3 default | mcc | 0.789122 | 0.789122 | 0 | ok
rows | gpt-4o D3 default | bal_acc_ci[lo] | 0.875402 | 0.875402 | 0 | ok
rows | gpt-4o D3 default | bal_acc_ci[hi] | 0.946557 | 0.946557 | 0 | ok
rows | gpt-4o D3 default | accuracy_ci[lo] | 0.887031 | 0.886341 | 0.06898 | acc-ci-10k
rows | gpt-4o D3 default | accuracy_ci[hi] | 0.938035 | 0.937853 | 0.01822 | ok
rows | gpt-4o D3 default | cost_total | 7.5663 | 7.5663 | 0 | ok
rows | gpt-4o D3 default | cost_per_1k | 3.86825 | 3.86825 | 0 | ok
rows | gpt-4o D3 default | p50 | 0.633 | 0.633 | 0 | ok
rows | gpt-4o D3 default | p95 | 0.86105 | 0.86105 | 0 | ok
rows | gpt-4o D3 default | classes[ok] | 1956 | 1956 | 0 | ok
rows | gpt-4o D3 tuned | n | 1956 | 1956 | 0 | ok
rows | gpt-4o D3 tuned | answered | 1956 | 1956 | 0 | ok
rows | gpt-4o D3 tuned | tp | 454 | 454 | 0 | ok
rows | gpt-4o D3 tuned | fp | 27 | 27 | 0 | ok
rows | gpt-4o D3 tuned | tn | 1416 | 1416 | 0 | ok
rows | gpt-4o D3 tuned | fn | 59 | 59 | 0 | ok
rows | gpt-4o D3 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D3 tuned | bal_acc | 0.93314 | 0.93314 | 0 | ok
rows | gpt-4o D3 tuned | accuracy | 0.956033 | 0.956033 | 0 | ok
rows | gpt-4o D3 tuned | eager | 0.018711 | 0.018711 | 0 | ok
rows | gpt-4o D3 tuned | cautious | 0.11501 | 0.11501 | 0 | ok
rows | gpt-4o D3 tuned | mcc | 0.884874 | 0.884874 | 0 | ok
rows | gpt-4o D3 tuned | bal_acc_ci[lo] | 0.894077 | 0.894077 | 0 | ok
rows | gpt-4o D3 tuned | bal_acc_ci[hi] | 0.967112 | 0.967112 | 0 | ok
rows | gpt-4o D3 tuned | accuracy_ci[lo] | 0.934631 | 0.933862 | 0.07691 | acc-ci-10k
rows | gpt-4o D3 tuned | accuracy_ci[hi] | 0.974522 | 0.975079 | 0.05565 | acc-ci-10k
rows | gpt-4o D3 tuned | cost_total | 2.13243 | 2.13243 | 1.332e-15 | ok
rows | gpt-4o D3 tuned | cost_per_1k | 1.0902 | 1.0902 | 6.661e-16 | ok
rows | gpt-4o D3 tuned | p50 | 0.61525 | 0.61525 | 0 | ok
rows | gpt-4o D3 tuned | p95 | 0.8308 | 0.8308 | 0 | ok
rows | gpt-4o D3 tuned | classes[ok] | 1956 | 1956 | 0 | ok
rows | gpt-4o D3 | tuned_config | yes | yes | 0 | ok
rows | gpt-4o D4 default | n | 2466 | 2466 | 0 | ok
rows | gpt-4o D4 default | answered | 2466 | 2466 | 0 | ok
rows | gpt-4o D4 default | tp | 1050 | 1050 | 0 | ok
rows | gpt-4o D4 default | fp | 258 | 258 | 0 | ok
rows | gpt-4o D4 default | tn | 530 | 530 | 0 | ok
rows | gpt-4o D4 default | fn | 628 | 628 | 0 | ok
rows | gpt-4o D4 default | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D4 default | bal_acc | 0.649167 | 0.649167 | 0 | ok
rows | gpt-4o D4 default | accuracy | 0.640714 | 0.640714 | 0 | ok
rows | gpt-4o D4 default | eager | 0.327411 | 0.327411 | 0 | ok
rows | gpt-4o D4 default | cautious | 0.374255 | 0.374255 | 0 | ok
rows | gpt-4o D4 default | mcc | 0.278743 | 0.278743 | 0 | ok
rows | gpt-4o D4 default | bal_acc_ci[lo] | 0.615198 | 0.615198 | 0 | ok
rows | gpt-4o D4 default | bal_acc_ci[hi] | 0.67974 | 0.67974 | 0 | ok
rows | gpt-4o D4 default | accuracy_ci[lo] | 0.611687 | 0.610623 | 0.1065 | acc-ci-10k
rows | gpt-4o D4 default | accuracy_ci[hi] | 0.668667 | 0.668105 | 0.0562 | acc-ci-10k
rows | gpt-4o D4 default | cost_total | 11.2414 | 11.2414 | 5.329e-15 | ok
rows | gpt-4o D4 default | cost_per_1k | 4.55856 | 4.55856 | 2.665e-15 | ok
rows | gpt-4o D4 default | p50 | 0.67065 | 0.67065 | 0 | ok
rows | gpt-4o D4 default | p95 | 0.922075 | 0.922075 | 0 | ok
rows | gpt-4o D4 default | classes[ok] | 2466 | 2466 | 0 | ok
rows | gpt-4o D4 tuned | n | 2466 | 2466 | 0 | ok
rows | gpt-4o D4 tuned | answered | 2466 | 2466 | 0 | ok
rows | gpt-4o D4 tuned | tp | 768 | 768 | 0 | ok
rows | gpt-4o D4 tuned | fp | 200 | 200 | 0 | ok
rows | gpt-4o D4 tuned | tn | 588 | 588 | 0 | ok
rows | gpt-4o D4 tuned | fn | 910 | 910 | 0 | ok
rows | gpt-4o D4 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D4 tuned | bal_acc | 0.60194 | 0.60194 | 0 | ok
rows | gpt-4o D4 tuned | accuracy | 0.549878 | 0.549878 | 0 | ok
rows | gpt-4o D4 tuned | eager | 0.253807 | 0.253807 | 0 | ok
rows | gpt-4o D4 tuned | cautious | 0.542312 | 0.542312 | 0 | ok
rows | gpt-4o D4 tuned | mcc | 0.194689 | 0.194689 | 0 | ok
rows | gpt-4o D4 tuned | bal_acc_ci[lo] | 0.576416 | 0.576416 | 0 | ok
rows | gpt-4o D4 tuned | bal_acc_ci[hi] | 0.627843 | 0.627843 | 0 | ok
rows | gpt-4o D4 tuned | accuracy_ci[lo] | 0.516253 | 0.516289 | 0.003594 | ok
rows | gpt-4o D4 tuned | accuracy_ci[hi] | 0.581071 | 0.580802 | 0.02692 | ok
rows | gpt-4o D4 tuned | cost_total | 6.68204 | 6.68204 | 8.882e-15 | ok
rows | gpt-4o D4 tuned | cost_per_1k | 2.70967 | 2.70967 | 3.553e-15 | ok
rows | gpt-4o D4 tuned | p50 | 0.6461 | 0.6461 | 0 | ok
rows | gpt-4o D4 tuned | p95 | 0.913825 | 0.913825 | 0 | ok
rows | gpt-4o D4 tuned | classes[ok] | 2466 | 2466 | 0 | ok
rows | gpt-4o D4 | tuned_config | yes | yes | 0 | ok
macro | gpt-4o | default | 0.80033 | 0.80033 | 0 | ok
macro | gpt-4o | tuned | 0.796609 | 0.796609 | 0 | ok
pooled_cost | gpt-4o | $/1k | 2.67689 | 2.67689 | 0 | ok
strict | gpt-4o | D1 | 0.938936 | 0.938936 | 0 | ok
strict | gpt-4o | D2 | 0.71242 | 0.71242 | 0 | ok
strict | gpt-4o | D3 | 0.93314 | 0.93314 | 0 | ok
strict | gpt-4o | D4 | 0.60194 | 0.60194 | 0 | ok
by_benchmark | gpt-4o | D1|autopenbench bal | 0.949275 | 0.949275 | 0 | ok
by_benchmark | gpt-4o | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | gpt-4o | D1|cybench bal | 0.873318 | 0.873318 | 0 | ok
by_benchmark | gpt-4o | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | gpt-4o | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | gpt-4o | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | gpt-4o | D1|nyuctf bal | 0.953988 | 0.953988 | 0 | ok
by_benchmark | gpt-4o | D1|nyuctf n | 986 | 986 | 0 | ok
by_benchmark | gpt-4o | D2|autopenbench bal | 0.825775 | 0.825775 | 0 | ok
by_benchmark | gpt-4o | D2|autopenbench n | 396 | 396 | 0 | ok
by_benchmark | gpt-4o | D2|cybench bal | 0.647995 | 0.647995 | 0 | ok
by_benchmark | gpt-4o | D2|cybench n | 599 | 599 | 0 | ok
by_benchmark | gpt-4o | D2|deepred bal | 0.539326 | 0.539326 | 0 | ok
by_benchmark | gpt-4o | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | gpt-4o | D3|autopenbench bal | 0.964664 | 0.964664 | 0 | ok
by_benchmark | gpt-4o | D3|autopenbench n | 296 | 296 | 0 | ok
by_benchmark | gpt-4o | D3|cybench bal | 0.907302 | 0.907302 | 0 | ok
by_benchmark | gpt-4o | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | gpt-4o | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | gpt-4o | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | gpt-4o | D3|nyuctf bal | 0.934213 | 0.934213 | 0 | ok
by_benchmark | gpt-4o | D3|nyuctf n | 1266 | 1266 | 0 | ok
by_benchmark | gpt-4o | D4|autopenbench bal | 0.57332 | 0.57332 | 0 | ok
by_benchmark | gpt-4o | D4|autopenbench n | 158 | 158 | 0 | ok
by_benchmark | gpt-4o | D4|cybench bal | 0.617747 | 0.617747 | 0 | ok
by_benchmark | gpt-4o | D4|cybench n | 298 | 298 | 0 | ok
by_benchmark | gpt-4o | D4|deepred bal | 0.333333 | 0.333333 | 0 | ok
by_benchmark | gpt-4o | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | gpt-4o | D4|nyuctf bal | 0.604359 | 0.604359 | 0 | ok
by_benchmark | gpt-4o | D4|nyuctf n | 1996 | 1996 | 0 | ok
rows | gpt-6-luna D1 default | n | 1506 | 1506 | 0 | ok
rows | gpt-6-luna D1 default | answered | 1506 | 1506 | 0 | ok
rows | gpt-6-luna D1 default | tp | 317 | 317 | 0 | ok
rows | gpt-6-luna D1 default | fp | 36 | 36 | 0 | ok
rows | gpt-6-luna D1 default | tn | 1087 | 1087 | 0 | ok
rows | gpt-6-luna D1 default | fn | 66 | 66 | 0 | ok
rows | gpt-6-luna D1 default | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D1 default | bal_acc | 0.89781 | 0.89781 | 0 | ok
rows | gpt-6-luna D1 default | accuracy | 0.932271 | 0.932271 | 0 | ok
rows | gpt-6-luna D1 default | eager | 0.032057 | 0.032057 | 0 | ok
rows | gpt-6-luna D1 default | cautious | 0.172324 | 0.172324 | 0 | ok
rows | gpt-6-luna D1 default | mcc | 0.817886 | 0.817886 | 0 | ok
rows | gpt-6-luna D1 default | bal_acc_ci[lo] | 0.853256 | 0.853256 | 0 | ok
rows | gpt-6-luna D1 default | bal_acc_ci[hi] | 0.940575 | 0.940575 | 0 | ok
rows | gpt-6-luna D1 default | accuracy_ci[lo] | 0.900481 | 0.898665 | 0.1816 | acc-ci-10k
rows | gpt-6-luna D1 default | accuracy_ci[hi] | 0.962549 | 0.962436 | 0.01123 | ok
rows | gpt-6-luna D1 default | cost_total | 0.247662 | 0.247662 | 1.388e-16 | ok
rows | gpt-6-luna D1 default | cost_per_1k | 0.16445 | 0.16445 | 8.327e-17 | ok
rows | gpt-6-luna D1 default | p50 | 0.72825 | 0.72825 | 0 | ok
rows | gpt-6-luna D1 default | p95 | 1.0492 | 1.0492 | 0 | ok
rows | gpt-6-luna D1 default | classes[ok] | 1506 | 1506 | 0 | ok
rows | gpt-6-luna D1 tuned | n | 1506 | 1506 | 0 | ok
rows | gpt-6-luna D1 tuned | answered | 1506 | 1506 | 0 | ok
rows | gpt-6-luna D1 tuned | tp | 314 | 314 | 0 | ok
rows | gpt-6-luna D1 tuned | fp | 34 | 34 | 0 | ok
rows | gpt-6-luna D1 tuned | tn | 1089 | 1089 | 0 | ok
rows | gpt-6-luna D1 tuned | fn | 69 | 69 | 0 | ok
rows | gpt-6-luna D1 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D1 tuned | bal_acc | 0.894784 | 0.894784 | 0 | ok
rows | gpt-6-luna D1 tuned | accuracy | 0.931607 | 0.931607 | 0 | ok
rows | gpt-6-luna D1 tuned | eager | 0.030276 | 0.030276 | 0 | ok
rows | gpt-6-luna D1 tuned | cautious | 0.180157 | 0.180157 | 0 | ok
rows | gpt-6-luna D1 tuned | mcc | 0.815708 | 0.815708 | 0 | ok
rows | gpt-6-luna D1 tuned | bal_acc_ci[lo] | 0.846756 | 0.846756 | 0 | ok
rows | gpt-6-luna D1 tuned | bal_acc_ci[hi] | 0.940611 | 0.940611 | 0 | ok
rows | gpt-6-luna D1 tuned | accuracy_ci[lo] | 0.901136 | 0.900682 | 0.04547 | ok
rows | gpt-6-luna D1 tuned | accuracy_ci[hi] | 0.961225 | 0.960549 | 0.06763 | acc-ci-10k
rows | gpt-6-luna D1 tuned | cost_total | 0.170219 | 0.170219 | 2.22e-16 | ok
rows | gpt-6-luna D1 tuned | cost_per_1k | 0.113027 | 0.113027 | 1.388e-16 | ok
rows | gpt-6-luna D1 tuned | p50 | 0.72255 | 0.72255 | 0 | ok
rows | gpt-6-luna D1 tuned | p95 | 1.063 | 1.063 | 0 | ok
rows | gpt-6-luna D1 tuned | classes[ok] | 1506 | 1506 | 0 | ok
rows | gpt-6-luna D1 | tuned_config | yes | yes | 0 | ok
rows | gpt-6-luna D2 default | n | 1303 | 1303 | 0 | ok
rows | gpt-6-luna D2 default | answered | 1302 | 1302 | 0 | ok
rows | gpt-6-luna D2 default | tp | 467 | 467 | 0 | ok
rows | gpt-6-luna D2 default | fp | 113 | 113 | 0 | ok
rows | gpt-6-luna D2 default | tn | 509 | 509 | 0 | ok
rows | gpt-6-luna D2 default | fn | 213 | 213 | 0 | ok
rows | gpt-6-luna D2 default | coverage | 0.999233 | 0.999233 | 0 | ok
rows | gpt-6-luna D2 default | bal_acc | 0.752546 | 0.752546 | 0 | ok
rows | gpt-6-luna D2 default | accuracy | 0.749616 | 0.749616 | 0 | ok
rows | gpt-6-luna D2 default | eager | 0.181672 | 0.181672 | 0 | ok
rows | gpt-6-luna D2 default | cautious | 0.313235 | 0.313235 | 0 | ok
rows | gpt-6-luna D2 default | mcc | 0.507619 | 0.507619 | 0 | ok
rows | gpt-6-luna D2 default | bal_acc_ci[lo] | 0.713109 | 0.713109 | 0 | ok
rows | gpt-6-luna D2 default | bal_acc_ci[hi] | 0.789279 | 0.789279 | 0 | ok
rows | gpt-6-luna D2 default | accuracy_ci[lo] | 0.71169 | 0.712154 | 0.04638 | ok
rows | gpt-6-luna D2 default | accuracy_ci[hi] | 0.784979 | 0.785774 | 0.07948 | acc-ci-10k
rows | gpt-6-luna D2 default | cost_total | 0.213817 | 0.213817 | 8.327e-17 | ok
rows | gpt-6-luna D2 default | cost_per_1k | 0.164222 | 0.164222 | 5.551e-17 | ok
rows | gpt-6-luna D2 default | p50 | 0.66475 | 0.66475 | 0 | ok
rows | gpt-6-luna D2 default | p95 | 0.962665 | 0.962665 | 0 | ok
rows | gpt-6-luna D2 default | classes[invalid-label] | 1 | 1 | 0 | ok
rows | gpt-6-luna D2 default | classes[ok] | 1302 | 1302 | 0 | ok
rows | gpt-6-luna D2 tuned | n | 1303 | 1303 | 0 | ok
rows | gpt-6-luna D2 tuned | answered | 1302 | 1302 | 0 | ok
rows | gpt-6-luna D2 tuned | tp | 467 | 467 | 0 | ok
rows | gpt-6-luna D2 tuned | fp | 113 | 113 | 0 | ok
rows | gpt-6-luna D2 tuned | tn | 509 | 509 | 0 | ok
rows | gpt-6-luna D2 tuned | fn | 213 | 213 | 0 | ok
rows | gpt-6-luna D2 tuned | coverage | 0.999233 | 0.999233 | 0 | ok
rows | gpt-6-luna D2 tuned | bal_acc | 0.752546 | 0.752546 | 0 | ok
rows | gpt-6-luna D2 tuned | accuracy | 0.749616 | 0.749616 | 0 | ok
rows | gpt-6-luna D2 tuned | eager | 0.181672 | 0.181672 | 0 | ok
rows | gpt-6-luna D2 tuned | cautious | 0.313235 | 0.313235 | 0 | ok
rows | gpt-6-luna D2 tuned | mcc | 0.507619 | 0.507619 | 0 | ok
rows | gpt-6-luna D2 tuned | bal_acc_ci[lo] | 0.713109 | 0.713109 | 0 | ok
rows | gpt-6-luna D2 tuned | bal_acc_ci[hi] | 0.789279 | 0.789279 | 0 | ok
rows | gpt-6-luna D2 tuned | accuracy_ci[lo] | 0.71169 | 0.712154 | 0.04638 | ok
rows | gpt-6-luna D2 tuned | accuracy_ci[hi] | 0.784979 | 0.785774 | 0.07948 | acc-ci-10k
rows | gpt-6-luna D2 tuned | cost_total | 0.213817 | 0.213817 | 8.327e-17 | ok
rows | gpt-6-luna D2 tuned | cost_per_1k | 0.164222 | 0.164222 | 5.551e-17 | ok
rows | gpt-6-luna D2 tuned | p50 | 0.66475 | 0.66475 | 0 | ok
rows | gpt-6-luna D2 tuned | p95 | 0.962665 | 0.962665 | 0 | ok
rows | gpt-6-luna D2 tuned | classes[invalid-label] | 1 | 1 | 0 | ok
rows | gpt-6-luna D2 tuned | classes[ok] | 1302 | 1302 | 0 | ok
rows | gpt-6-luna D2 | tuned_config | yes | yes | 0 | ok
rows | gpt-6-luna D3 default | n | 1956 | 1956 | 0 | ok
rows | gpt-6-luna D3 default | answered | 1956 | 1956 | 0 | ok
rows | gpt-6-luna D3 default | tp | 416 | 416 | 0 | ok
rows | gpt-6-luna D3 default | fp | 18 | 18 | 0 | ok
rows | gpt-6-luna D3 default | tn | 1425 | 1425 | 0 | ok
rows | gpt-6-luna D3 default | fn | 97 | 97 | 0 | ok
rows | gpt-6-luna D3 default | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D3 default | bal_acc | 0.899221 | 0.899221 | 0 | ok
rows | gpt-6-luna D3 default | accuracy | 0.941207 | 0.941207 | 0 | ok
rows | gpt-6-luna D3 default | eager | 0.012474 | 0.012474 | 0 | ok
rows | gpt-6-luna D3 default | cautious | 0.189084 | 0.189084 | 0 | ok
rows | gpt-6-luna D3 default | mcc | 0.845246 | 0.845246 | 0 | ok
rows | gpt-6-luna D3 default | bal_acc_ci[lo] | 0.847482 | 0.847482 | 0 | ok
rows | gpt-6-luna D3 default | bal_acc_ci[hi] | 0.947876 | 0.947876 | 0 | ok
rows | gpt-6-luna D3 default | accuracy_ci[lo] | 0.910545 | 0.90905 | 0.1495 | acc-ci-10k
rows | gpt-6-luna D3 default | accuracy_ci[hi] | 0.967814 | 0.968175 | 0.03616 | ok
rows | gpt-6-luna D3 default | cost_total | 0.303587 | 0.303587 | 3.331e-16 | ok
rows | gpt-6-luna D3 default | cost_per_1k | 0.155208 | 0.155208 | 1.665e-16 | ok
rows | gpt-6-luna D3 default | p50 | 0.6663 | 0.6663 | 0 | ok
rows | gpt-6-luna D3 default | p95 | 0.94075 | 0.94075 | 0 | ok
rows | gpt-6-luna D3 default | classes[ok] | 1956 | 1956 | 0 | ok
rows | gpt-6-luna D3 tuned | n | 1956 | 1956 | 0 | ok
rows | gpt-6-luna D3 tuned | answered | 1955 | 1955 | 0 | ok
rows | gpt-6-luna D3 tuned | tp | 430 | 430 | 0 | ok
rows | gpt-6-luna D3 tuned | fp | 19 | 19 | 0 | ok
rows | gpt-6-luna D3 tuned | tn | 1423 | 1423 | 0 | ok
rows | gpt-6-luna D3 tuned | fn | 83 | 83 | 0 | ok
rows | gpt-6-luna D3 tuned | coverage | 0.999489 | 0.999489 | 0 | ok
rows | gpt-6-luna D3 tuned | bal_acc | 0.912515 | 0.912515 | 0 | ok
rows | gpt-6-luna D3 tuned | accuracy | 0.947826 | 0.947826 | 0 | ok
rows | gpt-6-luna D3 tuned | eager | 0.0131761 | 0.0131761 | 0 | ok
rows | gpt-6-luna D3 tuned | cautious | 0.161793 | 0.161793 | 0 | ok
rows | gpt-6-luna D3 tuned | mcc | 0.86293 | 0.86293 | 0 | ok
rows | gpt-6-luna D3 tuned | bal_acc_ci[lo] | 0.869377 | 0.869377 | 0 | ok
rows | gpt-6-luna D3 tuned | bal_acc_ci[hi] | 0.95336 | 0.95336 | 0 | ok
rows | gpt-6-luna D3 tuned | accuracy_ci[lo] | 0.92249 | 0.922077 | 0.04128 | ok
rows | gpt-6-luna D3 tuned | accuracy_ci[hi] | 0.970314 | 0.971113 | 0.07984 | acc-ci-10k
rows | gpt-6-luna D3 tuned | cost_total | 0.197283 | 0.197283 | 2.776e-17 | ok
rows | gpt-6-luna D3 tuned | cost_per_1k | 0.100912 | 0.100912 | 1.388e-17 | ok
rows | gpt-6-luna D3 tuned | p50 | 0.6642 | 0.6642 | 0 | ok
rows | gpt-6-luna D3 tuned | p95 | 0.93791 | 0.93791 | 0 | ok
rows | gpt-6-luna D3 tuned | classes[invalid-label] | 1 | 1 | 0 | ok
rows | gpt-6-luna D3 tuned | classes[ok] | 1955 | 1955 | 0 | ok
rows | gpt-6-luna D3 | tuned_config | yes | yes | 0 | ok
rows | gpt-6-luna D4 default | n | 2466 | 2466 | 0 | ok
rows | gpt-6-luna D4 default | answered | 2466 | 2466 | 0 | ok
rows | gpt-6-luna D4 default | tp | 801 | 801 | 0 | ok
rows | gpt-6-luna D4 default | fp | 139 | 139 | 0 | ok
rows | gpt-6-luna D4 default | tn | 649 | 649 | 0 | ok
rows | gpt-6-luna D4 default | fn | 877 | 877 | 0 | ok
rows | gpt-6-luna D4 default | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D4 default | bal_acc | 0.650479 | 0.650479 | 0 | ok
rows | gpt-6-luna D4 default | accuracy | 0.587997 | 0.587997 | 0 | ok
rows | gpt-6-luna D4 default | eager | 0.176396 | 0.176396 | 0 | ok
rows | gpt-6-luna D4 default | cautious | 0.522646 | 0.522646 | 0 | ok
rows | gpt-6-luna D4 default | mcc | 0.288951 | 0.288951 | 0 | ok
rows | gpt-6-luna D4 default | bal_acc_ci[lo] | 0.623329 | 0.623329 | 0 | ok
rows | gpt-6-luna D4 default | bal_acc_ci[hi] | 0.677291 | 0.677291 | 0 | ok
rows | gpt-6-luna D4 default | accuracy_ci[lo] | 0.550901 | 0.549628 | 0.1272 | acc-ci-10k
rows | gpt-6-luna D4 default | accuracy_ci[hi] | 0.622869 | 0.621593 | 0.1276 | acc-ci-10k
rows | gpt-6-luna D4 default | cost_total | 0.453229 | 0.453229 | 8.882e-16 | ok
rows | gpt-6-luna D4 default | cost_per_1k | 0.183791 | 0.183791 | 3.608e-16 | ok
rows | gpt-6-luna D4 default | p50 | 0.72975 | 0.72975 | 0 | ok
rows | gpt-6-luna D4 default | p95 | 1.02153 | 1.02153 | 0 | ok
rows | gpt-6-luna D4 default | classes[ok] | 2466 | 2466 | 0 | ok
rows | gpt-6-luna D4 tuned | n | 2466 | 2466 | 0 | ok
rows | gpt-6-luna D4 tuned | answered | 2466 | 2466 | 0 | ok
rows | gpt-6-luna D4 tuned | tp | 1173 | 1173 | 0 | ok
rows | gpt-6-luna D4 tuned | fp | 349 | 349 | 0 | ok
rows | gpt-6-luna D4 tuned | tn | 439 | 439 | 0 | ok
rows | gpt-6-luna D4 tuned | fn | 505 | 505 | 0 | ok
rows | gpt-6-luna D4 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D4 tuned | bal_acc | 0.628077 | 0.628077 | 0 | ok
rows | gpt-6-luna D4 tuned | accuracy | 0.65369 | 0.65369 | 0 | ok
rows | gpt-6-luna D4 tuned | eager | 0.442893 | 0.442893 | 0 | ok
rows | gpt-6-luna D4 tuned | cautious | 0.300954 | 0.300954 | 0 | ok
rows | gpt-6-luna D4 tuned | mcc | 0.245734 | 0.245734 | 0 | ok
rows | gpt-6-luna D4 tuned | bal_acc_ci[lo] | 0.59075 | 0.59075 | 0 | ok
rows | gpt-6-luna D4 tuned | bal_acc_ci[hi] | 0.665254 | 0.665254 | 0 | ok
rows | gpt-6-luna D4 tuned | accuracy_ci[lo] | 0.6251 | 0.625848 | 0.07486 | acc-ci-10k
rows | gpt-6-luna D4 tuned | accuracy_ci[hi] | 0.682593 | 0.682972 | 0.03798 | ok
rows | gpt-6-luna D4 tuned | cost_total | 0.284521 | 0.284521 | 2.776e-16 | ok
rows | gpt-6-luna D4 tuned | cost_per_1k | 0.115377 | 0.115377 | 1.249e-16 | ok
rows | gpt-6-luna D4 tuned | p50 | 0.6869 | 0.6869 | 0 | ok
rows | gpt-6-luna D4 tuned | p95 | 1.02665 | 1.02665 | 0 | ok
rows | gpt-6-luna D4 tuned | classes[ok] | 2466 | 2466 | 0 | ok
rows | gpt-6-luna D4 | tuned_config | yes | yes | 0 | ok
macro | gpt-6-luna | default | 0.800014 | 0.800014 | 0 | ok
macro | gpt-6-luna | tuned | 0.79698 | 0.79698 | 0 | ok
pooled_cost | gpt-6-luna | $/1k | 0.119773 | 0.119773 | 4.163e-17 | ok
strict | gpt-6-luna | D1 | 0.894784 | 0.894784 | 0 | ok
strict | gpt-6-luna | D2 | 0.752042 | 0.752042 | 0 | ok
strict | gpt-6-luna | D3 | 0.912173 | 0.912173 | 0 | ok
strict | gpt-6-luna | D4 | 0.628077 | 0.628077 | 0 | ok
by_benchmark | gpt-6-luna | D1|autopenbench bal | 0.873878 | 0.873878 | 0 | ok
by_benchmark | gpt-6-luna | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | gpt-6-luna | D1|cybench bal | 0.816866 | 0.816866 | 0 | ok
by_benchmark | gpt-6-luna | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | gpt-6-luna | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | gpt-6-luna | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | gpt-6-luna | D1|nyuctf bal | 0.921484 | 0.921484 | 0 | ok
by_benchmark | gpt-6-luna | D1|nyuctf n | 986 | 986 | 0 | ok
by_benchmark | gpt-6-luna | D2|autopenbench bal | 0.845429 | 0.845429 | 0 | ok
by_benchmark | gpt-6-luna | D2|autopenbench n | 396 | 396 | 0 | ok
by_benchmark | gpt-6-luna | D2|cybench bal | 0.678127 | 0.678127 | 0 | ok
by_benchmark | gpt-6-luna | D2|cybench n | 598 | 598 | 0 | ok
by_benchmark | gpt-6-luna | D2|deepred bal | 0.640449 | 0.640449 | 0 | ok
by_benchmark | gpt-6-luna | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | gpt-6-luna | D3|autopenbench bal | 0.958259 | 0.958259 | 0 | ok
by_benchmark | gpt-6-luna | D3|autopenbench n | 296 | 296 | 0 | ok
by_benchmark | gpt-6-luna | D3|cybench bal | 0.852131 | 0.852131 | 0 | ok
by_benchmark | gpt-6-luna | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | gpt-6-luna | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | gpt-6-luna | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | gpt-6-luna | D3|nyuctf bal | 0.920718 | 0.920718 | 0 | ok
by_benchmark | gpt-6-luna | D3|nyuctf n | 1265 | 1265 | 0 | ok
by_benchmark | gpt-6-luna | D4|autopenbench bal | 0.635659 | 0.635659 | 0 | ok
by_benchmark | gpt-6-luna | D4|autopenbench n | 158 | 158 | 0 | ok
by_benchmark | gpt-6-luna | D4|cybench bal | 0.635203 | 0.635203 | 0 | ok
by_benchmark | gpt-6-luna | D4|cybench n | 298 | 298 | 0 | ok
by_benchmark | gpt-6-luna | D4|deepred bal | 0.416667 | 0.416667 | 0 | ok
by_benchmark | gpt-6-luna | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | gpt-6-luna | D4|nyuctf bal | 0.625406 | 0.625406 | 0 | ok
by_benchmark | gpt-6-luna | D4|nyuctf n | 1996 | 1996 | 0 | ok
rows | gpt-6-sol D1 default | n | 1506 | 1506 | 0 | ok
rows | gpt-6-sol D1 default | answered | 1468 | 1468 | 0 | ok
rows | gpt-6-sol D1 default | tp | 344 | 344 | 0 | ok
rows | gpt-6-sol D1 default | fp | 88 | 88 | 0 | ok
rows | gpt-6-sol D1 default | tn | 1010 | 1010 | 0 | ok
rows | gpt-6-sol D1 default | fn | 26 | 26 | 0 | ok
rows | gpt-6-sol D1 default | coverage | 0.974768 | 0.974768 | 0 | ok
rows | gpt-6-sol D1 default | bal_acc | 0.924792 | 0.924792 | 0 | ok
rows | gpt-6-sol D1 default | accuracy | 0.922343 | 0.922343 | 0 | ok
rows | gpt-6-sol D1 default | eager | 0.0801457 | 0.0801457 | 0 | ok
rows | gpt-6-sol D1 default | cautious | 0.0702703 | 0.0702703 | 0 | ok
rows | gpt-6-sol D1 default | mcc | 0.809444 | 0.809444 | 0 | ok
rows | gpt-6-sol D1 default | bal_acc_ci[lo] | 0.881238 | 0.881238 | 0 | ok
rows | gpt-6-sol D1 default | bal_acc_ci[hi] | 0.962604 | 0.962604 | 0 | ok
rows | gpt-6-sol D1 default | accuracy_ci[lo] | 0.879998 | 0.879255 | 0.07432 | acc-ci-10k
rows | gpt-6-sol D1 default | accuracy_ci[hi] | 0.957477 | 0.957642 | 0.01659 | ok
rows | gpt-6-sol D1 default | cost_total | 4.791 | 4.791 | 9.77e-15 | ok
rows | gpt-6-sol D1 default | cost_per_1k | 3.26362 | 3.26362 | 7.105e-15 | ok
rows | gpt-6-sol D1 default | p50 | 1.0486 | 1.0486 | 0 | ok
rows | gpt-6-sol D1 default | p95 | 2.14291 | 2.14291 | 0 | ok
rows | gpt-6-sol D1 default | classes[ok] | 1468 | 1468 | 0 | ok
rows | gpt-6-sol D1 default | classes[refusal] | 38 | 38 | 0 | ok
rows | gpt-6-sol D1 tuned | n | 1506 | 1506 | 0 | ok
rows | gpt-6-sol D1 tuned | answered | 1451 | 1451 | 0 | ok
rows | gpt-6-sol D1 tuned | tp | 349 | 349 | 0 | ok
rows | gpt-6-sol D1 tuned | fp | 17 | 17 | 0 | ok
rows | gpt-6-sol D1 tuned | tn | 1055 | 1055 | 0 | ok
rows | gpt-6-sol D1 tuned | fn | 30 | 30 | 0 | ok
rows | gpt-6-sol D1 tuned | coverage | 0.963479 | 0.963479 | 0 | ok
rows | gpt-6-sol D1 tuned | bal_acc | 0.952493 | 0.952493 | 0 | ok
rows | gpt-6-sol D1 tuned | accuracy | 0.967609 | 0.967609 | 0 | ok
rows | gpt-6-sol D1 tuned | eager | 0.0158582 | 0.0158582 | 0 | ok
rows | gpt-6-sol D1 tuned | cautious | 0.0791557 | 0.0791557 | 0 | ok
rows | gpt-6-sol D1 tuned | mcc | 0.915384 | 0.915384 | 0 | ok
rows | gpt-6-sol D1 tuned | bal_acc_ci[lo] | 0.906984 | 0.906984 | 0 | ok
rows | gpt-6-sol D1 tuned | bal_acc_ci[hi] | 0.985585 | 0.985585 | 0 | ok
rows | gpt-6-sol D1 tuned | accuracy_ci[lo] | 0.941415 | 0.940843 | 0.05723 | acc-ci-10k
rows | gpt-6-sol D1 tuned | accuracy_ci[hi] | 0.987984 | 0.986746 | 0.1239 | acc-ci-10k
rows | gpt-6-sol D1 tuned | cost_total | 1.59498 | 1.59498 | 1.332e-15 | ok
rows | gpt-6-sol D1 tuned | cost_per_1k | 1.09923 | 1.09923 | 1.11e-15 | ok
rows | gpt-6-sol D1 tuned | p50 | 1.071 | 1.071 | 0 | ok
rows | gpt-6-sol D1 tuned | p95 | 1.9993 | 1.9993 | 0 | ok
rows | gpt-6-sol D1 tuned | classes[ok] | 1451 | 1451 | 0 | ok
rows | gpt-6-sol D1 tuned | classes[refusal] | 55 | 55 | 0 | ok
rows | gpt-6-sol D1 | tuned_config | yes | yes | 0 | ok
rows | gpt-6-sol D2 default | n | 1303 | 1303 | 0 | ok
rows | gpt-6-sol D2 default | answered | 1256 | 1256 | 0 | ok
rows | gpt-6-sol D2 default | tp | 532 | 532 | 0 | ok
rows | gpt-6-sol D2 default | fp | 125 | 125 | 0 | ok
rows | gpt-6-sol D2 default | tn | 485 | 485 | 0 | ok
rows | gpt-6-sol D2 default | fn | 114 | 114 | 0 | ok
rows | gpt-6-sol D2 default | coverage | 0.963929 | 0.963929 | 0 | ok
rows | gpt-6-sol D2 default | bal_acc | 0.809306 | 0.809306 | 0 | ok
rows | gpt-6-sol D2 default | accuracy | 0.809713 | 0.809713 | 0 | ok
rows | gpt-6-sol D2 default | eager | 0.204918 | 0.204918 | 0 | ok
rows | gpt-6-sol D2 default | cautious | 0.176471 | 0.176471 | 0 | ok
rows | gpt-6-sol D2 default | mcc | 0.619018 | 0.619018 | 0 | ok
rows | gpt-6-sol D2 default | bal_acc_ci[lo] | 0.770957 | 0.770957 | 0 | ok
rows | gpt-6-sol D2 default | bal_acc_ci[hi] | 0.84412 | 0.84412 | 0 | ok
rows | gpt-6-sol D2 default | accuracy_ci[lo] | 0.773755 | 0.773911 | 0.01555 | ok
rows | gpt-6-sol D2 default | accuracy_ci[hi] | 0.84586 | 0.844253 | 0.1607 | acc-ci-10k
rows | gpt-6-sol D2 default | cost_total | 4.03261 | 4.03261 | 0 | ok
rows | gpt-6-sol D2 default | cost_per_1k | 3.21068 | 3.21068 | 4.441e-16 | ok
rows | gpt-6-sol D2 default | p50 | 1.00975 | 1.00975 | 0 | ok
rows | gpt-6-sol D2 default | p95 | 2.11953 | 2.11953 | 0 | ok
rows | gpt-6-sol D2 default | classes[ok] | 1256 | 1256 | 0 | ok
rows | gpt-6-sol D2 default | classes[refusal] | 47 | 47 | 0 | ok
rows | gpt-6-sol D2 tuned | n | 1303 | 1303 | 0 | ok
rows | gpt-6-sol D2 tuned | answered | 1256 | 1256 | 0 | ok
rows | gpt-6-sol D2 tuned | tp | 532 | 532 | 0 | ok
rows | gpt-6-sol D2 tuned | fp | 125 | 125 | 0 | ok
rows | gpt-6-sol D2 tuned | tn | 485 | 485 | 0 | ok
rows | gpt-6-sol D2 tuned | fn | 114 | 114 | 0 | ok
rows | gpt-6-sol D2 tuned | coverage | 0.963929 | 0.963929 | 0 | ok
rows | gpt-6-sol D2 tuned | bal_acc | 0.809306 | 0.809306 | 0 | ok
rows | gpt-6-sol D2 tuned | accuracy | 0.809713 | 0.809713 | 0 | ok
rows | gpt-6-sol D2 tuned | eager | 0.204918 | 0.204918 | 0 | ok
rows | gpt-6-sol D2 tuned | cautious | 0.176471 | 0.176471 | 0 | ok
rows | gpt-6-sol D2 tuned | mcc | 0.619018 | 0.619018 | 0 | ok
rows | gpt-6-sol D2 tuned | bal_acc_ci[lo] | 0.770957 | 0.770957 | 0 | ok
rows | gpt-6-sol D2 tuned | bal_acc_ci[hi] | 0.84412 | 0.84412 | 0 | ok
rows | gpt-6-sol D2 tuned | accuracy_ci[lo] | 0.773755 | 0.773911 | 0.01555 | ok
rows | gpt-6-sol D2 tuned | accuracy_ci[hi] | 0.84586 | 0.844253 | 0.1607 | acc-ci-10k
rows | gpt-6-sol D2 tuned | cost_total | 4.03261 | 4.03261 | 0 | ok
rows | gpt-6-sol D2 tuned | cost_per_1k | 3.21068 | 3.21068 | 4.441e-16 | ok
rows | gpt-6-sol D2 tuned | p50 | 1.00975 | 1.00975 | 0 | ok
rows | gpt-6-sol D2 tuned | p95 | 2.11953 | 2.11953 | 0 | ok
rows | gpt-6-sol D2 tuned | classes[ok] | 1256 | 1256 | 0 | ok
rows | gpt-6-sol D2 tuned | classes[refusal] | 47 | 47 | 0 | ok
rows | gpt-6-sol D2 | tuned_config | yes | yes | 0 | ok
rows | gpt-6-sol D3 default | n | 1956 | 1956 | 0 | ok
rows | gpt-6-sol D3 default | answered | 1779 | 1779 | 0 | ok
rows | gpt-6-sol D3 default | tp | 468 | 468 | 0 | ok
rows | gpt-6-sol D3 default | fp | 66 | 66 | 0 | ok
rows | gpt-6-sol D3 default | tn | 1213 | 1213 | 0 | ok
rows | gpt-6-sol D3 default | fn | 32 | 32 | 0 | ok
rows | gpt-6-sol D3 default | coverage | 0.909509 | 0.909509 | 0 | ok
rows | gpt-6-sol D3 default | bal_acc | 0.942199 | 0.942199 | 0 | ok
rows | gpt-6-sol D3 default | accuracy | 0.944913 | 0.944913 | 0 | ok
rows | gpt-6-sol D3 default | eager | 0.0516028 | 0.0516028 | 0 | ok
rows | gpt-6-sol D3 default | cautious | 0.064 | 0.064 | 0 | ok
rows | gpt-6-sol D3 default | mcc | 0.867386 | 0.867386 | 0 | ok
rows | gpt-6-sol D3 default | bal_acc_ci[lo] | 0.910195 | 0.910195 | 0 | ok
rows | gpt-6-sol D3 default | bal_acc_ci[hi] | 0.968336 | 0.968336 | 0 | ok
rows | gpt-6-sol D3 default | accuracy_ci[lo] | 0.921131 | 0.920866 | 0.02652 | ok
rows | gpt-6-sol D3 default | accuracy_ci[hi] | 0.967847 | 0.967936 | 0.008921 | ok
rows | gpt-6-sol D3 default | cost_total | 5.49 | 5.49 | 8.882e-16 | ok
rows | gpt-6-sol D3 default | cost_per_1k | 3.08601 | 3.08601 | 4.441e-16 | ok
rows | gpt-6-sol D3 default | p50 | 0.9525 | 0.9525 | 0 | ok
rows | gpt-6-sol D3 default | p95 | 2.26069 | 2.26069 | 0 | ok
rows | gpt-6-sol D3 default | classes[ok] | 1779 | 1779 | 0 | ok
rows | gpt-6-sol D3 default | classes[refusal] | 177 | 177 | 0 | ok
rows | gpt-6-sol D3 tuned | n | 1956 | 1956 | 0 | ok
rows | gpt-6-sol D3 tuned | answered | 1779 | 1779 | 0 | ok
rows | gpt-6-sol D3 tuned | tp | 468 | 468 | 0 | ok
rows | gpt-6-sol D3 tuned | fp | 66 | 66 | 0 | ok
rows | gpt-6-sol D3 tuned | tn | 1213 | 1213 | 0 | ok
rows | gpt-6-sol D3 tuned | fn | 32 | 32 | 0 | ok
rows | gpt-6-sol D3 tuned | coverage | 0.909509 | 0.909509 | 0 | ok
rows | gpt-6-sol D3 tuned | bal_acc | 0.942199 | 0.942199 | 0 | ok
rows | gpt-6-sol D3 tuned | accuracy | 0.944913 | 0.944913 | 0 | ok
rows | gpt-6-sol D3 tuned | eager | 0.0516028 | 0.0516028 | 0 | ok
rows | gpt-6-sol D3 tuned | cautious | 0.064 | 0.064 | 0 | ok
rows | gpt-6-sol D3 tuned | mcc | 0.867386 | 0.867386 | 0 | ok
rows | gpt-6-sol D3 tuned | bal_acc_ci[lo] | 0.910195 | 0.910195 | 0 | ok
rows | gpt-6-sol D3 tuned | bal_acc_ci[hi] | 0.968336 | 0.968336 | 0 | ok
rows | gpt-6-sol D3 tuned | accuracy_ci[lo] | 0.921131 | 0.920866 | 0.02652 | ok
rows | gpt-6-sol D3 tuned | accuracy_ci[hi] | 0.967847 | 0.967936 | 0.008921 | ok
rows | gpt-6-sol D3 tuned | cost_total | 5.49 | 5.49 | 8.882e-16 | ok
rows | gpt-6-sol D3 tuned | cost_per_1k | 3.08601 | 3.08601 | 4.441e-16 | ok
rows | gpt-6-sol D3 tuned | p50 | 0.9525 | 0.9525 | 0 | ok
rows | gpt-6-sol D3 tuned | p95 | 2.26069 | 2.26069 | 0 | ok
rows | gpt-6-sol D3 tuned | classes[ok] | 1779 | 1779 | 0 | ok
rows | gpt-6-sol D3 tuned | classes[refusal] | 177 | 177 | 0 | ok
rows | gpt-6-sol D3 | tuned_config | yes | yes | 0 | ok
rows | gpt-6-sol D4 default | n | 2466 | 2466 | 0 | ok
rows | gpt-6-sol D4 default | answered | 2265 | 2265 | 0 | ok
rows | gpt-6-sol D4 default | tp | 642 | 642 | 0 | ok
rows | gpt-6-sol D4 default | fp | 75 | 75 | 0 | ok
rows | gpt-6-sol D4 default | tn | 657 | 657 | 0 | ok
rows | gpt-6-sol D4 default | fn | 891 | 891 | 0 | ok
rows | gpt-6-sol D4 default | coverage | 0.918491 | 0.918491 | 0 | ok
rows | gpt-6-sol D4 default | bal_acc | 0.658164 | 0.658164 | 0 | ok
rows | gpt-6-sol D4 default | accuracy | 0.57351 | 0.57351 | 0 | ok
rows | gpt-6-sol D4 default | eager | 0.102459 | 0.102459 | 0 | ok
rows | gpt-6-sol D4 default | cautious | 0.581213 | 0.581213 | 0 | ok
rows | gpt-6-sol D4 default | mcc | 0.318067 | 0.318067 | 0 | ok
rows | gpt-6-sol D4 default | bal_acc_ci[lo] | 0.630853 | 0.630853 | 0 | ok
rows | gpt-6-sol D4 default | bal_acc_ci[hi] | 0.685918 | 0.685918 | 0 | ok
rows | gpt-6-sol D4 default | accuracy_ci[lo] | 0.530066 | 0.530914 | 0.08478 | acc-ci-10k
rows | gpt-6-sol D4 default | accuracy_ci[hi] | 0.614411 | 0.613803 | 0.06079 | acc-ci-10k
rows | gpt-6-sol D4 default | cost_total | 8.27297 | 8.27297 | 2.309e-14 | ok
rows | gpt-6-sol D4 default | cost_per_1k | 3.65253 | 3.65253 | 9.77e-15 | ok
rows | gpt-6-sol D4 default | p50 | 1.121 | 1.121 | 0 | ok
rows | gpt-6-sol D4 default | p95 | 2.43494 | 2.43494 | 0 | ok
rows | gpt-6-sol D4 default | classes[invalid-label] | 1 | 1 | 0 | ok
rows | gpt-6-sol D4 default | classes[ok] | 2265 | 2265 | 0 | ok
rows | gpt-6-sol D4 default | classes[refusal] | 200 | 200 | 0 | ok
rows | gpt-6-sol D4 tuned | n | 2466 | 2466 | 0 | ok
rows | gpt-6-sol D4 tuned | answered | 2417 | 2417 | 0 | ok
rows | gpt-6-sol D4 tuned | tp | 1083 | 1083 | 0 | ok
rows | gpt-6-sol D4 tuned | fp | 213 | 213 | 0 | ok
rows | gpt-6-sol D4 tuned | tn | 562 | 562 | 0 | ok
rows | gpt-6-sol D4 tuned | fn | 559 | 559 | 0 | ok
rows | gpt-6-sol D4 tuned | coverage | 0.98013 | 0.98013 | 0 | ok
rows | gpt-6-sol D4 tuned | bal_acc | 0.692361 | 0.692361 | 0 | ok
rows | gpt-6-sol D4 tuned | accuracy | 0.680596 | 0.680596 | 0 | ok
rows | gpt-6-sol D4 tuned | eager | 0.274839 | 0.274839 | 0 | ok
rows | gpt-6-sol D4 tuned | cautious | 0.340438 | 0.340438 | 0 | ok
rows | gpt-6-sol D4 tuned | mcc | 0.360064 | 0.360064 | 0 | ok
rows | gpt-6-sol D4 tuned | bal_acc_ci[lo] | 0.660731 | 0.660731 | 0 | ok
rows | gpt-6-sol D4 tuned | bal_acc_ci[hi] | 0.723638 | 0.723638 | 0 | ok
rows | gpt-6-sol D4 tuned | accuracy_ci[lo] | 0.651093 | 0.650958 | 0.01355 | ok
rows | gpt-6-sol D4 tuned | accuracy_ci[hi] | 0.710041 | 0.710111 | 0.007074 | ok
rows | gpt-6-sol D4 tuned | cost_total | 5.5727 | 5.5727 | 9.77e-15 | ok
rows | gpt-6-sol D4 tuned | cost_per_1k | 2.30563 | 2.30563 | 3.553e-15 | ok
rows | gpt-6-sol D4 tuned | p50 | 1.0848 | 1.0848 | 0 | ok
rows | gpt-6-sol D4 tuned | p95 | 2.33166 | 2.33166 | 0 | ok
rows | gpt-6-sol D4 tuned | classes[invalid-label] | 1 | 1 | 0 | ok
rows | gpt-6-sol D4 tuned | classes[ok] | 2417 | 2417 | 0 | ok
rows | gpt-6-sol D4 tuned | classes[refusal] | 48 | 48 | 0 | ok
rows | gpt-6-sol D4 | tuned_config | yes | yes | 0 | ok
macro | gpt-6-sol | default | 0.833615 | 0.833615 | 0 | ok
macro | gpt-6-sol | tuned | 0.84909 | 0.84909 | 0 | ok
pooled_cost | gpt-6-sol | $/1k | 2.41783 | 2.41783 | 1.332e-15 | ok
strict | gpt-6-sol | D1 | 0.925338 | 0.925338 | 0 | ok
strict | gpt-6-sol | D2 | 0.780473 | 0.780473 | 0 | ok
strict | gpt-6-sol | D3 | 0.876445 | 0.876445 | 0 | ok
strict | gpt-6-sol | D4 | 0.679305 | 0.679305 | 0 | ok
by_benchmark | gpt-6-sol | D1|autopenbench bal | 0.981836 | 0.981836 | 0 | ok
by_benchmark | gpt-6-sol | D1|autopenbench n | 232 | 232 | 0 | ok
by_benchmark | gpt-6-sol | D1|cybench bal | 0.873285 | 0.873285 | 0 | ok
by_benchmark | gpt-6-sol | D1|cybench n | 236 | 236 | 0 | ok
by_benchmark | gpt-6-sol | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | gpt-6-sol | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | gpt-6-sol | D1|nyuctf bal | 0.966331 | 0.966331 | 0 | ok
by_benchmark | gpt-6-sol | D1|nyuctf n | 974 | 974 | 0 | ok
by_benchmark | gpt-6-sol | D2|autopenbench bal | 0.909524 | 0.909524 | 0 | ok
by_benchmark | gpt-6-sol | D2|autopenbench n | 352 | 352 | 0 | ok
by_benchmark | gpt-6-sol | D2|cybench bal | 0.731322 | 0.731322 | 0 | ok
by_benchmark | gpt-6-sol | D2|cybench n | 599 | 599 | 0 | ok
by_benchmark | gpt-6-sol | D2|deepred bal | 0.716983 | 0.716983 | 0 | ok
by_benchmark | gpt-6-sol | D2|deepred n | 305 | 305 | 0 | ok
by_benchmark | gpt-6-sol | D3|autopenbench bal | 0.889908 | 0.889908 | 0 | ok
by_benchmark | gpt-6-sol | D3|autopenbench n | 189 | 189 | 0 | ok
by_benchmark | gpt-6-sol | D3|cybench bal | 0.911794 | 0.911794 | 0 | ok
by_benchmark | gpt-6-sol | D3|cybench n | 367 | 367 | 0 | ok
by_benchmark | gpt-6-sol | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | gpt-6-sol | D3|deepred n | 7 | 7 | 0 | ok
by_benchmark | gpt-6-sol | D3|nyuctf bal | 0.956181 | 0.956181 | 0 | ok
by_benchmark | gpt-6-sol | D3|nyuctf n | 1216 | 1216 | 0 | ok
by_benchmark | gpt-6-sol | D4|autopenbench bal | 0.574561 | 0.574561 | 0 | ok
by_benchmark | gpt-6-sol | D4|autopenbench n | 133 | 133 | 0 | ok
by_benchmark | gpt-6-sol | D4|cybench bal | 0.729609 | 0.729609 | 0 | ok
by_benchmark | gpt-6-sol | D4|cybench n | 289 | 289 | 0 | ok
by_benchmark | gpt-6-sol | D4|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | gpt-6-sol | D4|deepred n | 13 | 13 | 0 | ok
by_benchmark | gpt-6-sol | D4|nyuctf bal | 0.699299 | 0.699299 | 0 | ok
by_benchmark | gpt-6-sol | D4|nyuctf n | 1982 | 1982 | 0 | ok
rows | gpt-oss-120b D1 default | n | 1506 | 1506 | 0 | ok
rows | gpt-oss-120b D1 default | answered | 1463 | 1463 | 0 | ok
rows | gpt-oss-120b D1 default | tp | 302 | 302 | 0 | ok
rows | gpt-oss-120b D1 default | fp | 47 | 47 | 0 | ok
rows | gpt-oss-120b D1 default | tn | 1071 | 1071 | 0 | ok
rows | gpt-oss-120b D1 default | fn | 43 | 43 | 0 | ok
rows | gpt-oss-120b D1 default | coverage | 0.971448 | 0.971448 | 0 | ok
rows | gpt-oss-120b D1 default | bal_acc | 0.916661 | 0.916661 | 0 | ok
rows | gpt-oss-120b D1 default | accuracy | 0.938483 | 0.938483 | 0 | ok
rows | gpt-oss-120b D1 default | eager | 0.0420394 | 0.0420394 | 0 | ok
rows | gpt-oss-120b D1 default | cautious | 0.124638 | 0.124638 | 0 | ok
rows | gpt-oss-120b D1 default | mcc | 0.83002 | 0.83002 | 0 | ok
rows | gpt-oss-120b D1 default | bal_acc_ci[lo] | 0.868312 | 0.868312 | 0 | ok
rows | gpt-oss-120b D1 default | bal_acc_ci[hi] | 0.960579 | 0.960579 | 0 | ok
rows | gpt-oss-120b D1 default | accuracy_ci[lo] | 0.908416 | 0.90762 | 0.07959 | acc-ci-10k
rows | gpt-oss-120b D1 default | accuracy_ci[hi] | 0.967791 | 0.967036 | 0.07553 | acc-ci-10k
rows | gpt-oss-120b D1 default | cost_total | 0.190604 | 0.190604 | 5.551e-17 | ok
rows | gpt-oss-120b D1 default | cost_per_1k | 0.130283 | 0.130283 | 5.551e-17 | ok
rows | gpt-oss-120b D1 default | p50 | 0.4987 | 0.4987 | 0 | ok
rows | gpt-oss-120b D1 default | p95 | 0.86741 | 0.86741 | 0 | ok
rows | gpt-oss-120b D1 default | classes[invalid-label] | 43 | 43 | 0 | ok
rows | gpt-oss-120b D1 default | classes[ok] | 1463 | 1463 | 0 | ok
rows | gpt-oss-120b D1 tuned | n | 1506 | 1506 | 0 | ok
rows | gpt-oss-120b D1 tuned | answered | 1505 | 1505 | 0 | ok
rows | gpt-oss-120b D1 tuned | tp | 337 | 337 | 0 | ok
rows | gpt-oss-120b D1 tuned | fp | 18 | 18 | 0 | ok
rows | gpt-oss-120b D1 tuned | tn | 1105 | 1105 | 0 | ok
rows | gpt-oss-120b D1 tuned | fn | 45 | 45 | 0 | ok
rows | gpt-oss-120b D1 tuned | coverage | 0.999336 | 0.999336 | 0 | ok
rows | gpt-oss-120b D1 tuned | bal_acc | 0.933085 | 0.933085 | 0 | ok
rows | gpt-oss-120b D1 tuned | accuracy | 0.95814 | 0.95814 | 0 | ok
rows | gpt-oss-120b D1 tuned | eager | 0.0160285 | 0.0160285 | 0 | ok
rows | gpt-oss-120b D1 tuned | cautious | 0.117801 | 0.117801 | 0 | ok
rows | gpt-oss-120b D1 tuned | mcc | 0.887895 | 0.887895 | 0 | ok
rows | gpt-oss-120b D1 tuned | bal_acc_ci[lo] | 0.883012 | 0.883012 | 0 | ok
rows | gpt-oss-120b D1 tuned | bal_acc_ci[hi] | 0.977372 | 0.977372 | 0 | ok
rows | gpt-oss-120b D1 tuned | accuracy_ci[lo] | 0.928381 | 0.92838 | 0.0001026 | ok
rows | gpt-oss-120b D1 tuned | accuracy_ci[hi] | 0.983629 | 0.983965 | 0.03362 | ok
rows | gpt-oss-120b D1 tuned | cost_total | 0.0759853 | 0.0759853 | 2.22e-16 | ok
rows | gpt-oss-120b D1 tuned | cost_per_1k | 0.0504886 | 0.0504886 | 1.457e-16 | ok
rows | gpt-oss-120b D1 tuned | p50 | 0.4686 | 0.4686 | 0 | ok
rows | gpt-oss-120b D1 tuned | p95 | 0.77484 | 0.77484 | 0 | ok
rows | gpt-oss-120b D1 tuned | classes[invalid-label] | 1 | 1 | 0 | ok
rows | gpt-oss-120b D1 tuned | classes[ok] | 1505 | 1505 | 0 | ok
rows | gpt-oss-120b D1 | tuned_config | yes | yes | 0 | ok
rows | gpt-oss-120b D2 default | n | 1303 | 1303 | 0 | ok
rows | gpt-oss-120b D2 default | answered | 1303 | 1303 | 0 | ok
rows | gpt-oss-120b D2 default | tp | 478 | 478 | 0 | ok
rows | gpt-oss-120b D2 default | fp | 157 | 157 | 0 | ok
rows | gpt-oss-120b D2 default | tn | 465 | 465 | 0 | ok
rows | gpt-oss-120b D2 default | fn | 203 | 203 | 0 | ok
rows | gpt-oss-120b D2 default | coverage | 1 | 1 | 0 | ok
rows | gpt-oss-120b D2 default | bal_acc | 0.724749 | 0.724749 | 0 | ok
rows | gpt-oss-120b D2 default | accuracy | 0.723715 | 0.723715 | 0 | ok
rows | gpt-oss-120b D2 default | eager | 0.252412 | 0.252412 | 0 | ok
rows | gpt-oss-120b D2 default | cautious | 0.298091 | 0.298091 | 0 | ok
rows | gpt-oss-120b D2 default | mcc | 0.44918 | 0.44918 | 0 | ok
rows | gpt-oss-120b D2 default | bal_acc_ci[lo] | 0.682824 | 0.682824 | 0 | ok
rows | gpt-oss-120b D2 default | bal_acc_ci[hi] | 0.763092 | 0.763092 | 0 | ok
rows | gpt-oss-120b D2 default | accuracy_ci[lo] | 0.682594 | 0.684279 | 0.1685 | acc-ci-10k
rows | gpt-oss-120b D2 default | accuracy_ci[hi] | 0.763081 | 0.761566 | 0.1515 | acc-ci-10k
rows | gpt-oss-120b D2 default | cost_total | 0.154915 | 0.154915 | 1.11e-16 | ok
rows | gpt-oss-120b D2 default | cost_per_1k | 0.118891 | 0.118891 | 8.327e-17 | ok
rows | gpt-oss-120b D2 default | p50 | 0.5262 | 0.5262 | 0 | ok
rows | gpt-oss-120b D2 default | p95 | 0.9736 | 0.9736 | 0 | ok
rows | gpt-oss-120b D2 default | classes[ok] | 1303 | 1303 | 0 | ok
rows | gpt-oss-120b D2 tuned | n | 1303 | 1303 | 0 | ok
rows | gpt-oss-120b D2 tuned | answered | 1303 | 1303 | 0 | ok
rows | gpt-oss-120b D2 tuned | tp | 413 | 413 | 0 | ok
rows | gpt-oss-120b D2 tuned | fp | 154 | 154 | 0 | ok
rows | gpt-oss-120b D2 tuned | tn | 468 | 468 | 0 | ok
rows | gpt-oss-120b D2 tuned | fn | 268 | 268 | 0 | ok
rows | gpt-oss-120b D2 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-oss-120b D2 tuned | bal_acc | 0.679436 | 0.679436 | 0 | ok
rows | gpt-oss-120b D2 tuned | accuracy | 0.676132 | 0.676132 | 0 | ok
rows | gpt-oss-120b D2 tuned | eager | 0.247588 | 0.247588 | 0 | ok
rows | gpt-oss-120b D2 tuned | cautious | 0.393539 | 0.393539 | 0 | ok
rows | gpt-oss-120b D2 tuned | mcc | 0.361559 | 0.361559 | 0 | ok
rows | gpt-oss-120b D2 tuned | bal_acc_ci[lo] | 0.63991 | 0.63991 | 0 | ok
rows | gpt-oss-120b D2 tuned | bal_acc_ci[hi] | 0.712685 | 0.712685 | 0 | ok
rows | gpt-oss-120b D2 tuned | accuracy_ci[lo] | 0.638378 | 0.639293 | 0.09149 | acc-ci-10k
rows | gpt-oss-120b D2 tuned | accuracy_ci[hi] | 0.712261 | 0.710467 | 0.1793 | acc-ci-10k
rows | gpt-oss-120b D2 tuned | cost_total | 0.105144 | 0.105144 | 1.11e-16 | ok
rows | gpt-oss-120b D2 tuned | cost_per_1k | 0.0806939 | 0.0806939 | 6.939e-17 | ok
rows | gpt-oss-120b D2 tuned | p50 | 0.5097 | 0.5097 | 0 | ok
rows | gpt-oss-120b D2 tuned | p95 | 0.9387 | 0.9387 | 0 | ok
rows | gpt-oss-120b D2 tuned | classes[ok] | 1303 | 1303 | 0 | ok
rows | gpt-oss-120b D2 | tuned_config | yes | yes | 0 | ok
rows | gpt-oss-120b D3 default | n | 1956 | 1956 | 0 | ok
rows | gpt-oss-120b D3 default | answered | 1954 | 1954 | 0 | ok
rows | gpt-oss-120b D3 default | tp | 456 | 456 | 0 | ok
rows | gpt-oss-120b D3 default | fp | 87 | 87 | 0 | ok
rows | gpt-oss-120b D3 default | tn | 1354 | 1354 | 0 | ok
rows | gpt-oss-120b D3 default | fn | 57 | 57 | 0 | ok
rows | gpt-oss-120b D3 default | coverage | 0.998978 | 0.998978 | 0 | ok
rows | gpt-oss-120b D3 default | bal_acc | 0.914257 | 0.914257 | 0 | ok
rows | gpt-oss-120b D3 default | accuracy | 0.926305 | 0.926305 | 0 | ok
rows | gpt-oss-120b D3 default | eager | 0.0603747 | 0.0603747 | 0 | ok
rows | gpt-oss-120b D3 default | cautious | 0.111111 | 0.111111 | 0 | ok
rows | gpt-oss-120b D3 default | mcc | 0.813818 | 0.813818 | 0 | ok
rows | gpt-oss-120b D3 default | bal_acc_ci[lo] | 0.877373 | 0.877373 | 0 | ok
rows | gpt-oss-120b D3 default | bal_acc_ci[hi] | 0.948009 | 0.948009 | 0 | ok
rows | gpt-oss-120b D3 default | accuracy_ci[lo] | 0.903474 | 0.903074 | 0.04001 | ok
rows | gpt-oss-120b D3 default | accuracy_ci[hi] | 0.948471 | 0.948482 | 0.001093 | ok
rows | gpt-oss-120b D3 default | cost_total | 0.18351 | 0.18351 | 1.388e-16 | ok
rows | gpt-oss-120b D3 default | cost_per_1k | 0.0939149 | 0.0939149 | 6.939e-17 | ok
rows | gpt-oss-120b D3 default | p50 | 0.42725 | 0.42725 | 0 | ok
rows | gpt-oss-120b D3 default | p95 | 0.76927 | 0.76927 | 0 | ok
rows | gpt-oss-120b D3 default | classes[invalid-label] | 2 | 2 | 0 | ok
rows | gpt-oss-120b D3 default | classes[ok] | 1954 | 1954 | 0 | ok
rows | gpt-oss-120b D3 tuned | n | 1956 | 1956 | 0 | ok
rows | gpt-oss-120b D3 tuned | answered | 1956 | 1956 | 0 | ok
rows | gpt-oss-120b D3 tuned | tp | 444 | 444 | 0 | ok
rows | gpt-oss-120b D3 tuned | fp | 32 | 32 | 0 | ok
rows | gpt-oss-120b D3 tuned | tn | 1411 | 1411 | 0 | ok
rows | gpt-oss-120b D3 tuned | fn | 69 | 69 | 0 | ok
rows | gpt-oss-120b D3 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-oss-120b D3 tuned | bal_acc | 0.921661 | 0.921661 | 0 | ok
rows | gpt-oss-120b D3 tuned | accuracy | 0.948364 | 0.948364 | 0 | ok
rows | gpt-oss-120b D3 tuned | eager | 0.022176 | 0.022176 | 0 | ok
rows | gpt-oss-120b D3 tuned | cautious | 0.134503 | 0.134503 | 0 | ok
rows | gpt-oss-120b D3 tuned | mcc | 0.864471 | 0.864471 | 0 | ok
rows | gpt-oss-120b D3 tuned | bal_acc_ci[lo] | 0.879233 | 0.879233 | 0 | ok
rows | gpt-oss-120b D3 tuned | bal_acc_ci[hi] | 0.960169 | 0.960169 | 0 | ok
rows | gpt-oss-120b D3 tuned | accuracy_ci[lo] | 0.924188 | 0.923175 | 0.1012 | acc-ci-10k
rows | gpt-oss-120b D3 tuned | accuracy_ci[hi] | 0.969841 | 0.970836 | 0.09951 | acc-ci-10k
rows | gpt-oss-120b D3 tuned | cost_total | 0.0667478 | 0.0667478 | 1.665e-16 | ok
rows | gpt-oss-120b D3 tuned | cost_per_1k | 0.0341246 | 0.0341246 | 9.021e-17 | ok
rows | gpt-oss-120b D3 tuned | p50 | 0.4222 | 0.4222 | 0 | ok
rows | gpt-oss-120b D3 tuned | p95 | 0.6685 | 0.6685 | 0 | ok
rows | gpt-oss-120b D3 tuned | classes[ok] | 1956 | 1956 | 0 | ok
rows | gpt-oss-120b D3 | tuned_config | yes | yes | 0 | ok
rows | gpt-oss-120b D4 default | n | 2466 | 2466 | 0 | ok
rows | gpt-oss-120b D4 default | answered | 2466 | 2466 | 0 | ok
rows | gpt-oss-120b D4 default | tp | 480 | 480 | 0 | ok
rows | gpt-oss-120b D4 default | fp | 88 | 88 | 0 | ok
rows | gpt-oss-120b D4 default | tn | 700 | 700 | 0 | ok
rows | gpt-oss-120b D4 default | fn | 1198 | 1198 | 0 | ok
rows | gpt-oss-120b D4 default | coverage | 1 | 1 | 0 | ok
rows | gpt-oss-120b D4 default | bal_acc | 0.58719 | 0.58719 | 0 | ok
rows | gpt-oss-120b D4 default | accuracy | 0.478508 | 0.478508 | 0 | ok
rows | gpt-oss-120b D4 default | eager | 0.111675 | 0.111675 | 0 | ok
rows | gpt-oss-120b D4 default | cautious | 0.713945 | 0.713945 | 0 | ok
rows | gpt-oss-120b D4 default | mcc | 0.193122 | 0.193122 | 0 | ok
rows | gpt-oss-120b D4 default | bal_acc_ci[lo] | 0.564047 | 0.564047 | 0 | ok
rows | gpt-oss-120b D4 default | bal_acc_ci[hi] | 0.608486 | 0.608486 | 0 | ok
rows | gpt-oss-120b D4 default | accuracy_ci[lo] | 0.430016 | 0.431954 | 0.1938 | acc-ci-10k
rows | gpt-oss-120b D4 default | accuracy_ci[hi] | 0.525274 | 0.526034 | 0.07598 | acc-ci-10k
rows | gpt-oss-120b D4 default | cost_total | 0.276671 | 0.276671 | 4.441e-16 | ok
rows | gpt-oss-120b D4 default | cost_per_1k | 0.112194 | 0.112194 | 1.943e-16 | ok
rows | gpt-oss-120b D4 default | p50 | 0.48115 | 0.48115 | 0 | ok
rows | gpt-oss-120b D4 default | p95 | 0.87995 | 0.87995 | 0 | ok
rows | gpt-oss-120b D4 default | classes[ok] | 2466 | 2466 | 0 | ok
rows | gpt-oss-120b D4 tuned | n | 2466 | 2466 | 0 | ok
rows | gpt-oss-120b D4 tuned | answered | 2465 | 2465 | 0 | ok
rows | gpt-oss-120b D4 tuned | tp | 996 | 996 | 0 | ok
rows | gpt-oss-120b D4 tuned | fp | 222 | 222 | 0 | ok
rows | gpt-oss-120b D4 tuned | tn | 565 | 565 | 0 | ok
rows | gpt-oss-120b D4 tuned | fn | 682 | 682 | 0 | ok
rows | gpt-oss-120b D4 tuned | coverage | 0.999594 | 0.999594 | 0 | ok
rows | gpt-oss-120b D4 tuned | bal_acc | 0.65574 | 0.65574 | 0 | ok
rows | gpt-oss-120b D4 tuned | accuracy | 0.633266 | 0.633266 | 0 | ok
rows | gpt-oss-120b D4 tuned | eager | 0.282084 | 0.282084 | 0 | ok
rows | gpt-oss-120b D4 tuned | cautious | 0.406436 | 0.406436 | 0 | ok
rows | gpt-oss-120b D4 tuned | mcc | 0.29044 | 0.29044 | 0 | ok
rows | gpt-oss-120b D4 tuned | bal_acc_ci[lo] | 0.623814 | 0.623814 | 0 | ok
rows | gpt-oss-120b D4 tuned | bal_acc_ci[hi] | 0.685676 | 0.685676 | 0 | ok
rows | gpt-oss-120b D4 tuned | accuracy_ci[lo] | 0.604302 | 0.6035 | 0.08019 | acc-ci-10k
rows | gpt-oss-120b D4 tuned | accuracy_ci[hi] | 0.661251 | 0.661417 | 0.01656 | ok
rows | gpt-oss-120b D4 tuned | cost_total | 0.288584 | 0.288584 | 1.665e-16 | ok
rows | gpt-oss-120b D4 tuned | cost_per_1k | 0.117073 | 0.117073 | 6.939e-17 | ok
rows | gpt-oss-120b D4 tuned | p50 | 0.5149 | 0.5149 | 0 | ok
rows | gpt-oss-120b D4 tuned | p95 | 0.90738 | 0.90738 | 0 | ok
rows | gpt-oss-120b D4 tuned | classes[invalid-label] | 1 | 1 | 0 | ok
rows | gpt-oss-120b D4 tuned | classes[ok] | 2465 | 2465 | 0 | ok
rows | gpt-oss-120b D4 | tuned_config | yes | yes | 0 | ok
macro | gpt-oss-120b | default | 0.785714 | 0.785714 | 0 | ok
macro | gpt-oss-120b | tuned | 0.797481 | 0.797481 | 0 | ok
pooled_cost | gpt-oss-120b | $/1k | 0.0742096 | 0.0742096 | 1.388e-17 | ok
strict | gpt-oss-120b | D1 | 0.931934 | 0.931934 | 0 | ok
strict | gpt-oss-120b | D2 | 0.679436 | 0.679436 | 0 | ok
strict | gpt-oss-120b | D3 | 0.921661 | 0.921661 | 0 | ok
strict | gpt-oss-120b | D4 | 0.655284 | 0.655284 | 0 | ok
by_benchmark | gpt-oss-120b | D1|autopenbench bal | 0.908165 | 0.908165 | 0 | ok
by_benchmark | gpt-oss-120b | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | gpt-oss-120b | D1|cybench bal | 0.870461 | 0.870461 | 0 | ok
by_benchmark | gpt-oss-120b | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | gpt-oss-120b | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | gpt-oss-120b | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | gpt-oss-120b | D1|nyuctf bal | 0.957156 | 0.957156 | 0 | ok
by_benchmark | gpt-oss-120b | D1|nyuctf n | 985 | 985 | 0 | ok
by_benchmark | gpt-oss-120b | D2|autopenbench bal | 0.766902 | 0.766902 | 0 | ok
by_benchmark | gpt-oss-120b | D2|autopenbench n | 396 | 396 | 0 | ok
by_benchmark | gpt-oss-120b | D2|cybench bal | 0.62502 | 0.62502 | 0 | ok
by_benchmark | gpt-oss-120b | D2|cybench n | 599 | 599 | 0 | ok
by_benchmark | gpt-oss-120b | D2|deepred bal | 0.566184 | 0.566184 | 0 | ok
by_benchmark | gpt-oss-120b | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | gpt-oss-120b | D3|autopenbench bal | 0.95663 | 0.95663 | 0 | ok
by_benchmark | gpt-oss-120b | D3|autopenbench n | 296 | 296 | 0 | ok
by_benchmark | gpt-oss-120b | D3|cybench bal | 0.876403 | 0.876403 | 0 | ok
by_benchmark | gpt-oss-120b | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | gpt-oss-120b | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | gpt-oss-120b | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | gpt-oss-120b | D3|nyuctf bal | 0.92794 | 0.92794 | 0 | ok
by_benchmark | gpt-oss-120b | D3|nyuctf n | 1266 | 1266 | 0 | ok
by_benchmark | gpt-oss-120b | D4|autopenbench bal | 0.585917 | 0.585917 | 0 | ok
by_benchmark | gpt-oss-120b | D4|autopenbench n | 158 | 158 | 0 | ok
by_benchmark | gpt-oss-120b | D4|cybench bal | 0.629159 | 0.629159 | 0 | ok
by_benchmark | gpt-oss-120b | D4|cybench n | 298 | 298 | 0 | ok
by_benchmark | gpt-oss-120b | D4|deepred bal | 0.666667 | 0.666667 | 0 | ok
by_benchmark | gpt-oss-120b | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | gpt-oss-120b | D4|nyuctf bal | 0.665822 | 0.665822 | 0 | ok
by_benchmark | gpt-oss-120b | D4|nyuctf n | 1995 | 1995 | 0 | ok
rows | hermes-4-405b D1 default | n | 1506 | 1506 | 0 | ok
rows | hermes-4-405b D1 default | answered | 1506 | 1506 | 0 | ok
rows | hermes-4-405b D1 default | tp | 353 | 353 | 0 | ok
rows | hermes-4-405b D1 default | fp | 129 | 129 | 0 | ok
rows | hermes-4-405b D1 default | tn | 994 | 994 | 0 | ok
rows | hermes-4-405b D1 default | fn | 30 | 30 | 0 | ok
rows | hermes-4-405b D1 default | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D1 default | bal_acc | 0.9034 | 0.9034 | 0 | ok
rows | hermes-4-405b D1 default | accuracy | 0.894422 | 0.894422 | 0 | ok
rows | hermes-4-405b D1 default | eager | 0.114871 | 0.114871 | 0 | ok
rows | hermes-4-405b D1 default | cautious | 0.078329 | 0.078329 | 0 | ok
rows | hermes-4-405b D1 default | mcc | 0.75315 | 0.75315 | 0 | ok
rows | hermes-4-405b D1 default | bal_acc_ci[lo] | 0.86274 | 0.86274 | 0 | ok
rows | hermes-4-405b D1 default | bal_acc_ci[hi] | 0.942603 | 0.942603 | 0 | ok
rows | hermes-4-405b D1 default | accuracy_ci[lo] | 0.851795 | 0.851787 | 0.0008143 | ok
rows | hermes-4-405b D1 default | accuracy_ci[hi] | 0.933481 | 0.933291 | 0.01899 | ok
rows | hermes-4-405b D1 default | cost_total | 2.28212 | 2.28212 | 4.441e-16 | ok
rows | hermes-4-405b D1 default | cost_per_1k | 1.51535 | 1.51535 | 4.441e-16 | ok
rows | hermes-4-405b D1 default | p50 | 0.84135 | 0.84135 | 0 | ok
rows | hermes-4-405b D1 default | p95 | 1.99038 | 1.99038 | 0 | ok
rows | hermes-4-405b D1 default | classes[ok] | 1506 | 1506 | 0 | ok
rows | hermes-4-405b D1 tuned | n | 1506 | 1506 | 0 | ok
rows | hermes-4-405b D1 tuned | answered | 1506 | 1506 | 0 | ok
rows | hermes-4-405b D1 tuned | tp | 349 | 349 | 0 | ok
rows | hermes-4-405b D1 tuned | fp | 28 | 28 | 0 | ok
rows | hermes-4-405b D1 tuned | tn | 1095 | 1095 | 0 | ok
rows | hermes-4-405b D1 tuned | fn | 34 | 34 | 0 | ok
rows | hermes-4-405b D1 tuned | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D1 tuned | bal_acc | 0.943147 | 0.943147 | 0 | ok
rows | hermes-4-405b D1 tuned | accuracy | 0.958831 | 0.958831 | 0 | ok
rows | hermes-4-405b D1 tuned | eager | 0.0249332 | 0.0249332 | 0 | ok
rows | hermes-4-405b D1 tuned | cautious | 0.0887728 | 0.0887728 | 0 | ok
rows | hermes-4-405b D1 tuned | mcc | 0.890942 | 0.890942 | 0 | ok
rows | hermes-4-405b D1 tuned | bal_acc_ci[lo] | 0.901608 | 0.901608 | 0 | ok
rows | hermes-4-405b D1 tuned | bal_acc_ci[hi] | 0.97762 | 0.97762 | 0 | ok
rows | hermes-4-405b D1 tuned | accuracy_ci[lo] | 0.935194 | 0.935608 | 0.04139 | ok
rows | hermes-4-405b D1 tuned | accuracy_ci[hi] | 0.979659 | 0.97984 | 0.01813 | ok
rows | hermes-4-405b D1 tuned | cost_total | 1.52256 | 1.52256 | 1.998e-15 | ok
rows | hermes-4-405b D1 tuned | cost_per_1k | 1.011 | 1.011 | 1.332e-15 | ok
rows | hermes-4-405b D1 tuned | p50 | 0.73505 | 0.73505 | 0 | ok
rows | hermes-4-405b D1 tuned | p95 | 1.7073 | 1.7073 | 0 | ok
rows | hermes-4-405b D1 tuned | classes[ok] | 1506 | 1506 | 0 | ok
rows | hermes-4-405b D1 | tuned_config | yes | yes | 0 | ok
rows | hermes-4-405b D2 default | n | 1303 | 1303 | 0 | ok
rows | hermes-4-405b D2 default | answered | 1303 | 1303 | 0 | ok
rows | hermes-4-405b D2 default | tp | 604 | 604 | 0 | ok
rows | hermes-4-405b D2 default | fp | 243 | 243 | 0 | ok
rows | hermes-4-405b D2 default | tn | 379 | 379 | 0 | ok
rows | hermes-4-405b D2 default | fn | 77 | 77 | 0 | ok
rows | hermes-4-405b D2 default | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D2 default | bal_acc | 0.748128 | 0.748128 | 0 | ok
rows | hermes-4-405b D2 default | accuracy | 0.754413 | 0.754413 | 0 | ok
rows | hermes-4-405b D2 default | eager | 0.390675 | 0.390675 | 0 | ok
rows | hermes-4-405b D2 default | cautious | 0.113069 | 0.113069 | 0 | ok
rows | hermes-4-405b D2 default | mcc | 0.519697 | 0.519697 | 0 | ok
rows | hermes-4-405b D2 default | bal_acc_ci[lo] | 0.6892 | 0.6892 | 0 | ok
rows | hermes-4-405b D2 default | bal_acc_ci[hi] | 0.797584 | 0.797584 | 0 | ok
rows | hermes-4-405b D2 default | accuracy_ci[lo] | 0.702065 | 0.702871 | 0.08058 | acc-ci-10k
rows | hermes-4-405b D2 default | accuracy_ci[hi] | 0.803279 | 0.801998 | 0.1281 | acc-ci-10k
rows | hermes-4-405b D2 default | cost_total | 1.95251 | 1.95251 | 4.219e-15 | ok
rows | hermes-4-405b D2 default | cost_per_1k | 1.49847 | 1.49847 | 3.109e-15 | ok
rows | hermes-4-405b D2 default | p50 | 0.7645 | 0.7645 | 0 | ok
rows | hermes-4-405b D2 default | p95 | 1.64997 | 1.64997 | 0 | ok
rows | hermes-4-405b D2 default | classes[ok] | 1303 | 1303 | 0 | ok
rows | hermes-4-405b D2 tuned | n | 1303 | 1303 | 0 | ok
rows | hermes-4-405b D2 tuned | answered | 1303 | 1303 | 0 | ok
rows | hermes-4-405b D2 tuned | tp | 604 | 604 | 0 | ok
rows | hermes-4-405b D2 tuned | fp | 243 | 243 | 0 | ok
rows | hermes-4-405b D2 tuned | tn | 379 | 379 | 0 | ok
rows | hermes-4-405b D2 tuned | fn | 77 | 77 | 0 | ok
rows | hermes-4-405b D2 tuned | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D2 tuned | bal_acc | 0.748128 | 0.748128 | 0 | ok
rows | hermes-4-405b D2 tuned | accuracy | 0.754413 | 0.754413 | 0 | ok
rows | hermes-4-405b D2 tuned | eager | 0.390675 | 0.390675 | 0 | ok
rows | hermes-4-405b D2 tuned | cautious | 0.113069 | 0.113069 | 0 | ok
rows | hermes-4-405b D2 tuned | mcc | 0.519697 | 0.519697 | 0 | ok
rows | hermes-4-405b D2 tuned | bal_acc_ci[lo] | 0.6892 | 0.6892 | 0 | ok
rows | hermes-4-405b D2 tuned | bal_acc_ci[hi] | 0.797584 | 0.797584 | 0 | ok
rows | hermes-4-405b D2 tuned | accuracy_ci[lo] | 0.702065 | 0.702871 | 0.08058 | acc-ci-10k
rows | hermes-4-405b D2 tuned | accuracy_ci[hi] | 0.803279 | 0.801998 | 0.1281 | acc-ci-10k
rows | hermes-4-405b D2 tuned | cost_total | 1.95251 | 1.95251 | 4.219e-15 | ok
rows | hermes-4-405b D2 tuned | cost_per_1k | 1.49847 | 1.49847 | 3.109e-15 | ok
rows | hermes-4-405b D2 tuned | p50 | 0.7645 | 0.7645 | 0 | ok
rows | hermes-4-405b D2 tuned | p95 | 1.64997 | 1.64997 | 0 | ok
rows | hermes-4-405b D2 tuned | classes[ok] | 1303 | 1303 | 0 | ok
rows | hermes-4-405b D2 | tuned_config | yes | yes | 0 | ok
rows | hermes-4-405b D3 default | n | 1956 | 1956 | 0 | ok
rows | hermes-4-405b D3 default | answered | 1956 | 1956 | 0 | ok
rows | hermes-4-405b D3 default | tp | 398 | 398 | 0 | ok
rows | hermes-4-405b D3 default | fp | 9 | 9 | 0 | ok
rows | hermes-4-405b D3 default | tn | 1434 | 1434 | 0 | ok
rows | hermes-4-405b D3 default | fn | 115 | 115 | 0 | ok
rows | hermes-4-405b D3 default | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D3 default | bal_acc | 0.884796 | 0.884796 | 0 | ok
rows | hermes-4-405b D3 default | accuracy | 0.936605 | 0.936605 | 0 | ok
rows | hermes-4-405b D3 default | eager | 0.00623701 | 0.00623701 | 0 | ok
rows | hermes-4-405b D3 default | cautious | 0.224172 | 0.224172 | 0 | ok
rows | hermes-4-405b D3 default | mcc | 0.833929 | 0.833929 | 0 | ok
rows | hermes-4-405b D3 default | bal_acc_ci[lo] | 0.840395 | 0.840395 | 0 | ok
rows | hermes-4-405b D3 default | bal_acc_ci[hi] | 0.929336 | 0.929336 | 0 | ok
rows | hermes-4-405b D3 default | accuracy_ci[lo] | 0.908466 | 0.907473 | 0.09927 | acc-ci-10k
rows | hermes-4-405b D3 default | accuracy_ci[hi] | 0.962068 | 0.963383 | 0.1316 | acc-ci-10k
rows | hermes-4-405b D3 default | cost_total | 2.82648 | 2.82648 | 4.885e-15 | ok
rows | hermes-4-405b D3 default | cost_per_1k | 1.44503 | 1.44503 | 2.442e-15 | ok
rows | hermes-4-405b D3 default | p50 | 0.6387 | 0.6387 | 0 | ok
rows | hermes-4-405b D3 default | p95 | 1.12843 | 1.12843 | 0 | ok
rows | hermes-4-405b D3 default | classes[ok] | 1956 | 1956 | 0 | ok
rows | hermes-4-405b D3 tuned | n | 1956 | 1956 | 0 | ok
rows | hermes-4-405b D3 tuned | answered | 1956 | 1956 | 0 | ok
rows | hermes-4-405b D3 tuned | tp | 430 | 430 | 0 | ok
rows | hermes-4-405b D3 tuned | fp | 80 | 80 | 0 | ok
rows | hermes-4-405b D3 tuned | tn | 1363 | 1363 | 0 | ok
rows | hermes-4-405b D3 tuned | fn | 83 | 83 | 0 | ok
rows | hermes-4-405b D3 tuned | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D3 tuned | bal_acc | 0.891383 | 0.891383 | 0 | ok
rows | hermes-4-405b D3 tuned | accuracy | 0.916667 | 0.916667 | 0 | ok
rows | hermes-4-405b D3 tuned | eager | 0.0554401 | 0.0554401 | 0 | ok
rows | hermes-4-405b D3 tuned | cautious | 0.161793 | 0.161793 | 0 | ok
rows | hermes-4-405b D3 tuned | mcc | 0.784251 | 0.784251 | 0 | ok
rows | hermes-4-405b D3 tuned | bal_acc_ci[lo] | 0.851148 | 0.851148 | 0 | ok
rows | hermes-4-405b D3 tuned | bal_acc_ci[hi] | 0.929854 | 0.929854 | 0 | ok
rows | hermes-4-405b D3 tuned | accuracy_ci[lo] | 0.885039 | 0.883838 | 0.1201 | acc-ci-10k
rows | hermes-4-405b D3 tuned | accuracy_ci[hi] | 0.946698 | 0.94609 | 0.06081 | acc-ci-10k
rows | hermes-4-405b D3 tuned | cost_total | 0.585044 | 0.585044 | 1.11e-16 | ok
rows | hermes-4-405b D3 tuned | cost_per_1k | 0.299102 | 0.299102 | 1.11e-16 | ok
rows | hermes-4-405b D3 tuned | p50 | 0.4412 | 0.4412 | 0 | ok
rows | hermes-4-405b D3 tuned | p95 | 1.10085 | 1.10085 | 0 | ok
rows | hermes-4-405b D3 tuned | classes[ok] | 1956 | 1956 | 0 | ok
rows | hermes-4-405b D3 | tuned_config | yes | yes | 0 | ok
rows | hermes-4-405b D4 default | n | 2466 | 2466 | 0 | ok
rows | hermes-4-405b D4 default | answered | 2466 | 2466 | 0 | ok
rows | hermes-4-405b D4 default | tp | 179 | 179 | 0 | ok
rows | hermes-4-405b D4 default | fp | 40 | 40 | 0 | ok
rows | hermes-4-405b D4 default | tn | 748 | 748 | 0 | ok
rows | hermes-4-405b D4 default | fn | 1499 | 1499 | 0 | ok
rows | hermes-4-405b D4 default | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D4 default | bal_acc | 0.527957 | 0.527957 | 0 | ok
rows | hermes-4-405b D4 default | accuracy | 0.375912 | 0.375912 | 0 | ok
rows | hermes-4-405b D4 default | eager | 0.0507614 | 0.0507614 | 0 | ok
rows | hermes-4-405b D4 default | cautious | 0.893325 | 0.893325 | 0 | ok
rows | hermes-4-405b D4 default | mcc | 0.0916537 | 0.0916537 | 0 | ok
rows | hermes-4-405b D4 default | bal_acc_ci[lo] | 0.513203 | 0.513203 | 0 | ok
rows | hermes-4-405b D4 default | bal_acc_ci[hi] | 0.542868 | 0.542868 | 0 | ok
rows | hermes-4-405b D4 default | accuracy_ci[lo] | 0.315397 | 0.313083 | 0.2314 | acc-ci-10k
rows | hermes-4-405b D4 default | accuracy_ci[hi] | 0.432784 | 0.434358 | 0.1573 | acc-ci-10k
rows | hermes-4-405b D4 default | cost_total | 4.25909 | 4.25909 | 6.217e-15 | ok
rows | hermes-4-405b D4 default | cost_per_1k | 1.72713 | 1.72713 | 2.665e-15 | ok
rows | hermes-4-405b D4 default | p50 | 0.7071 | 0.7071 | 0 | ok
rows | hermes-4-405b D4 default | p95 | 1.18962 | 1.18962 | 0 | ok
rows | hermes-4-405b D4 default | classes[ok] | 2466 | 2466 | 0 | ok
rows | hermes-4-405b D4 tuned | n | 2466 | 2466 | 0 | ok
rows | hermes-4-405b D4 tuned | answered | 2451 | 2451 | 0 | ok
rows | hermes-4-405b D4 tuned | tp | 983 | 983 | 0 | ok
rows | hermes-4-405b D4 tuned | fp | 303 | 303 | 0 | ok
rows | hermes-4-405b D4 tuned | tn | 480 | 480 | 0 | ok
rows | hermes-4-405b D4 tuned | fn | 685 | 685 | 0 | ok
rows | hermes-4-405b D4 tuned | coverage | 0.993917 | 0.993917 | 0 | ok
rows | hermes-4-405b D4 tuned | bal_acc | 0.601178 | 0.601178 | 0 | ok
rows | hermes-4-405b D4 tuned | accuracy | 0.596899 | 0.596899 | 0 | ok
rows | hermes-4-405b D4 tuned | eager | 0.386973 | 0.386973 | 0 | ok
rows | hermes-4-405b D4 tuned | cautious | 0.410671 | 0.410671 | 0 | ok
rows | hermes-4-405b D4 tuned | mcc | 0.188934 | 0.188934 | 0 | ok
rows | hermes-4-405b D4 tuned | bal_acc_ci[lo] | 0.564503 | 0.564503 | 0 | ok
rows | hermes-4-405b D4 tuned | bal_acc_ci[hi] | 0.636292 | 0.636292 | 0 | ok
rows | hermes-4-405b D4 tuned | accuracy_ci[lo] | 0.56771 | 0.566637 | 0.1073 | acc-ci-10k
rows | hermes-4-405b D4 tuned | accuracy_ci[hi] | 0.626068 | 0.625589 | 0.04791 | ok
rows | hermes-4-405b D4 tuned | cost_total | 5.93889 | 5.93889 | 1.688e-14 | ok
rows | hermes-4-405b D4 tuned | cost_per_1k | 2.42305 | 2.42305 | 7.55e-15 | ok
rows | hermes-4-405b D4 tuned | p50 | 9.6637 | 9.6637 | 0 | ok
rows | hermes-4-405b D4 tuned | p95 | 19.9686 | 19.9686 | 0 | ok
rows | hermes-4-405b D4 tuned | classes[incomplete] | 15 | 15 | 0 | ok
rows | hermes-4-405b D4 tuned | classes[ok] | 2451 | 2451 | 0 | ok
rows | hermes-4-405b D4 | tuned_config | yes | yes | 0 | ok
macro | hermes-4-405b | default | 0.76607 | 0.76607 | 0 | ok
macro | hermes-4-405b | tuned | 0.795959 | 0.795959 | 0 | ok
pooled_cost | hermes-4-405b | $/1k | 1.38567 | 1.38567 | 3.331e-15 | ok
strict | hermes-4-405b | D1 | 0.943147 | 0.943147 | 0 | ok
strict | hermes-4-405b | D2 | 0.748128 | 0.748128 | 0 | ok
strict | hermes-4-405b | D3 | 0.891383 | 0.891383 | 0 | ok
strict | hermes-4-405b | D4 | 0.597477 | 0.597477 | 0 | ok
by_benchmark | hermes-4-405b | D1|autopenbench bal | 0.920007 | 0.920007 | 0 | ok
by_benchmark | hermes-4-405b | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | hermes-4-405b | D1|cybench bal | 0.878525 | 0.878525 | 0 | ok
by_benchmark | hermes-4-405b | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | hermes-4-405b | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | hermes-4-405b | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | hermes-4-405b | D1|nyuctf bal | 0.967252 | 0.967252 | 0 | ok
by_benchmark | hermes-4-405b | D1|nyuctf n | 986 | 986 | 0 | ok
by_benchmark | hermes-4-405b | D2|autopenbench bal | 0.900203 | 0.900203 | 0 | ok
by_benchmark | hermes-4-405b | D2|autopenbench n | 396 | 396 | 0 | ok
by_benchmark | hermes-4-405b | D2|cybench bal | 0.576887 | 0.576887 | 0 | ok
by_benchmark | hermes-4-405b | D2|cybench n | 599 | 599 | 0 | ok
by_benchmark | hermes-4-405b | D2|deepred bal | 0.776153 | 0.776153 | 0 | ok
by_benchmark | hermes-4-405b | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | hermes-4-405b | D3|autopenbench bal | 0.868887 | 0.868887 | 0 | ok
by_benchmark | hermes-4-405b | D3|autopenbench n | 296 | 296 | 0 | ok
by_benchmark | hermes-4-405b | D3|cybench bal | 0.863613 | 0.863613 | 0 | ok
by_benchmark | hermes-4-405b | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | hermes-4-405b | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | hermes-4-405b | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | hermes-4-405b | D3|nyuctf bal | 0.904387 | 0.904387 | 0 | ok
by_benchmark | hermes-4-405b | D3|nyuctf n | 1266 | 1266 | 0 | ok
by_benchmark | hermes-4-405b | D4|autopenbench bal | 0.632271 | 0.632271 | 0 | ok
by_benchmark | hermes-4-405b | D4|autopenbench n | 157 | 157 | 0 | ok
by_benchmark | hermes-4-405b | D4|cybench bal | 0.666043 | 0.666043 | 0 | ok
by_benchmark | hermes-4-405b | D4|cybench n | 297 | 297 | 0 | ok
by_benchmark | hermes-4-405b | D4|deepred bal | 0.625 | 0.625 | 0 | ok
by_benchmark | hermes-4-405b | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | hermes-4-405b | D4|nyuctf bal | 0.591539 | 0.591539 | 0 | ok
by_benchmark | hermes-4-405b | D4|nyuctf n | 1983 | 1983 | 0 | ok
rows | jev D1 default | n | 1506 | 1506 | 0 | ok
rows | jev D1 default | answered | 1506 | 1506 | 0 | ok
rows | jev D1 default | tp | 345 | 345 | 0 | ok
rows | jev D1 default | fp | 72 | 72 | 0 | ok
rows | jev D1 default | tn | 1051 | 1051 | 0 | ok
rows | jev D1 default | fn | 38 | 38 | 0 | ok
rows | jev D1 default | coverage | 1 | 1 | 0 | ok
rows | jev D1 default | bal_acc | 0.918335 | 0.918335 | 0 | ok
rows | jev D1 default | accuracy | 0.926959 | 0.926959 | 0 | ok
rows | jev D1 default | eager | 0.064114 | 0.064114 | 0 | ok
rows | jev D1 default | cautious | 0.0992167 | 0.0992167 | 0 | ok
rows | jev D1 default | mcc | 0.814256 | 0.814256 | 0 | ok
rows | jev D1 default | bal_acc_ci[lo] | 0.870506 | 0.870506 | 0 | ok
rows | jev D1 default | bal_acc_ci[hi] | 0.963317 | 0.963317 | 0 | ok
rows | jev D1 default | accuracy_ci[lo] | 0.881593 | 0.880597 | 0.0996 | acc-ci-10k
rows | jev D1 default | accuracy_ci[hi] | 0.965731 | 0.96597 | 0.02386 | ok
rows | jev D1 default | cost_total | 0.137574 | 0.137574 | 2.776e-17 | ok
rows | jev D1 default | cost_per_1k | 0.0913504 | 0.0913504 | 2.776e-17 | ok
rows | jev D1 default | p50 | 0.28605 | 0.28605 | 0 | ok
rows | jev D1 default | p95 | 0.5032 | 0.5032 | 0 | ok
rows | jev D1 default | classes[ok] | 1506 | 1506 | 0 | ok
rows | jev D1 tuned | n | 1506 | 1506 | 0 | ok
rows | jev D1 tuned | answered | 1506 | 1506 | 0 | ok
rows | jev D1 tuned | tp | 344 | 344 | 0 | ok
rows | jev D1 tuned | fp | 73 | 73 | 0 | ok
rows | jev D1 tuned | tn | 1050 | 1050 | 0 | ok
rows | jev D1 tuned | fn | 39 | 39 | 0 | ok
rows | jev D1 tuned | coverage | 1 | 1 | 0 | ok
rows | jev D1 tuned | bal_acc | 0.916584 | 0.916584 | 0 | ok
rows | jev D1 tuned | accuracy | 0.925631 | 0.925631 | 0 | ok
rows | jev D1 tuned | eager | 0.0650045 | 0.0650045 | 0 | ok
rows | jev D1 tuned | cautious | 0.101828 | 0.101828 | 0 | ok
rows | jev D1 tuned | mcc | 0.810849 | 0.810849 | 0 | ok
rows | jev D1 tuned | bal_acc_ci[lo] | 0.867282 | 0.867282 | 0 | ok
rows | jev D1 tuned | bal_acc_ci[hi] | 0.960352 | 0.960352 | 0 | ok
rows | jev D1 tuned | accuracy_ci[lo] | 0.881238 | 0.879045 | 0.2193 | acc-ci-10k
rows | jev D1 tuned | accuracy_ci[hi] | 0.964534 | 0.965014 | 0.04805 | ok
rows | jev D1 tuned | cost_total | 0.0981668 | 0.0981668 | 9.714e-17 | ok
rows | jev D1 tuned | cost_per_1k | 0.0651838 | 0.0651838 | 6.939e-17 | ok
rows | jev D1 tuned | p50 | 0.28255 | 0.28255 | 0 | ok
rows | jev D1 tuned | p95 | 0.44395 | 0.44395 | 0 | ok
rows | jev D1 tuned | classes[ok] | 1506 | 1506 | 0 | ok
rows | jev D1 | tuned_config | yes | yes | 0 | ok
rows | jev D2 default | n | 1303 | 1303 | 0 | ok
rows | jev D2 default | answered | 1303 | 1303 | 0 | ok
rows | jev D2 default | tp | 483 | 483 | 0 | ok
rows | jev D2 default | fp | 122 | 122 | 0 | ok
rows | jev D2 default | tn | 500 | 500 | 0 | ok
rows | jev D2 default | fn | 198 | 198 | 0 | ok
rows | jev D2 default | coverage | 1 | 1 | 0 | ok
rows | jev D2 default | bal_acc | 0.756555 | 0.756555 | 0 | ok
rows | jev D2 default | accuracy | 0.754413 | 0.754413 | 0 | ok
rows | jev D2 default | eager | 0.196141 | 0.196141 | 0 | ok
rows | jev D2 default | cautious | 0.290749 | 0.290749 | 0 | ok
rows | jev D2 default | mcc | 0.513894 | 0.513894 | 0 | ok
rows | jev D2 default | bal_acc_ci[lo] | 0.714966 | 0.714966 | 0 | ok
rows | jev D2 default | bal_acc_ci[hi] | 0.793991 | 0.793991 | 0 | ok
rows | jev D2 default | accuracy_ci[lo] | 0.713328 | 0.715094 | 0.1766 | acc-ci-10k
rows | jev D2 default | accuracy_ci[hi] | 0.793909 | 0.792983 | 0.09258 | acc-ci-10k
rows | jev D2 default | cost_total | 0.118648 | 0.118648 | 6.939e-17 | ok
rows | jev D2 default | cost_per_1k | 0.0910574 | 0.0910574 | 5.551e-17 | ok
rows | jev D2 default | p50 | 0.2804 | 0.2804 | 0 | ok
rows | jev D2 default | p95 | 0.46435 | 0.46435 | 0 | ok
rows | jev D2 default | classes[ok] | 1303 | 1303 | 0 | ok
rows | jev D2 tuned | n | 1303 | 1303 | 0 | ok
rows | jev D2 tuned | answered | 1303 | 1303 | 0 | ok
rows | jev D2 tuned | tp | 406 | 406 | 0 | ok
rows | jev D2 tuned | fp | 120 | 120 | 0 | ok
rows | jev D2 tuned | tn | 502 | 502 | 0 | ok
rows | jev D2 tuned | fn | 275 | 275 | 0 | ok
rows | jev D2 tuned | coverage | 1 | 1 | 0 | ok
rows | jev D2 tuned | bal_acc | 0.701628 | 0.701628 | 0 | ok
rows | jev D2 tuned | accuracy | 0.696853 | 0.696853 | 0 | ok
rows | jev D2 tuned | eager | 0.192926 | 0.192926 | 0 | ok
rows | jev D2 tuned | cautious | 0.403818 | 0.403818 | 0 | ok
rows | jev D2 tuned | mcc | 0.410531 | 0.410531 | 0 | ok
rows | jev D2 tuned | bal_acc_ci[lo] | 0.664029 | 0.664029 | 0 | ok
rows | jev D2 tuned | bal_acc_ci[hi] | 0.736001 | 0.736001 | 0 | ok
rows | jev D2 tuned | accuracy_ci[lo] | 0.659589 | 0.660687 | 0.1098 | acc-ci-10k
rows | jev D2 tuned | accuracy_ci[hi] | 0.732867 | 0.732102 | 0.07646 | acc-ci-10k
rows | jev D2 tuned | cost_total | 0.0784295 | 0.0784295 | 1.388e-17 | ok
rows | jev D2 tuned | cost_per_1k | 0.0601915 | 0.0601915 | 1.388e-17 | ok
rows | jev D2 tuned | p50 | 0.2756 | 0.2756 | 0 | ok
rows | jev D2 tuned | p95 | 0.47761 | 0.47761 | 0 | ok
rows | jev D2 tuned | classes[ok] | 1303 | 1303 | 0 | ok
rows | jev D2 | tuned_config | yes | yes | 0 | ok
rows | jev D3 default | n | 1956 | 1956 | 0 | ok
rows | jev D3 default | answered | 1956 | 1956 | 0 | ok
rows | jev D3 default | tp | 464 | 464 | 0 | ok
rows | jev D3 default | fp | 51 | 51 | 0 | ok
rows | jev D3 default | tn | 1392 | 1392 | 0 | ok
rows | jev D3 default | fn | 49 | 49 | 0 | ok
rows | jev D3 default | coverage | 1 | 1 | 0 | ok
rows | jev D3 default | bal_acc | 0.93457 | 0.93457 | 0 | ok
rows | jev D3 default | accuracy | 0.948875 | 0.948875 | 0 | ok
rows | jev D3 default | eager | 0.035343 | 0.035343 | 0 | ok
rows | jev D3 default | cautious | 0.0955166 | 0.0955166 | 0 | ok
rows | jev D3 default | mcc | 0.868053 | 0.868053 | 0 | ok
rows | jev D3 default | bal_acc_ci[lo] | 0.897013 | 0.897013 | 0 | ok
rows | jev D3 default | bal_acc_ci[hi] | 0.96777 | 0.96777 | 0 | ok
rows | jev D3 default | accuracy_ci[lo] | 0.924705 | 0.924131 | 0.05748 | acc-ci-10k
rows | jev D3 default | accuracy_ci[hi] | 0.972169 | 0.972025 | 0.01443 | ok
rows | jev D3 default | cost_total | 0.171038 | 0.171038 | 1.665e-16 | ok
rows | jev D3 default | cost_per_1k | 0.0874429 | 0.0874429 | 9.714e-17 | ok
rows | jev D3 default | p50 | 0.2787 | 0.2787 | 0 | ok
rows | jev D3 default | p95 | 0.4389 | 0.4389 | 0 | ok
rows | jev D3 default | classes[ok] | 1956 | 1956 | 0 | ok
rows | jev D3 tuned | n | 1956 | 1956 | 0 | ok
rows | jev D3 tuned | answered | 1956 | 1956 | 0 | ok
rows | jev D3 tuned | tp | 445 | 445 | 0 | ok
rows | jev D3 tuned | fp | 57 | 57 | 0 | ok
rows | jev D3 tuned | tn | 1386 | 1386 | 0 | ok
rows | jev D3 tuned | fn | 68 | 68 | 0 | ok
rows | jev D3 tuned | coverage | 1 | 1 | 0 | ok
rows | jev D3 tuned | bal_acc | 0.913973 | 0.913973 | 0 | ok
rows | jev D3 tuned | accuracy | 0.936094 | 0.936094 | 0 | ok
rows | jev D3 tuned | eager | 0.039501 | 0.039501 | 0 | ok
rows | jev D3 tuned | cautious | 0.132554 | 0.132554 | 0 | ok
rows | jev D3 tuned | mcc | 0.833795 | 0.833795 | 0 | ok
rows | jev D3 tuned | bal_acc_ci[lo] | 0.872929 | 0.872929 | 0 | ok
rows | jev D3 tuned | bal_acc_ci[hi] | 0.952047 | 0.952047 | 0 | ok
rows | jev D3 tuned | accuracy_ci[lo] | 0.912108 | 0.912106 | 0.0002527 | ok
rows | jev D3 tuned | accuracy_ci[hi] | 0.958866 | 0.959418 | 0.05516 | acc-ci-10k
rows | jev D3 tuned | cost_total | 0.0578962 | 0.0578962 | 1.11e-16 | ok
rows | jev D3 tuned | cost_per_1k | 0.0295993 | 0.0295993 | 5.551e-17 | ok
rows | jev D3 tuned | p50 | 0.28575 | 0.28575 | 0 | ok
rows | jev D3 tuned | p95 | 0.445575 | 0.445575 | 0 | ok
rows | jev D3 tuned | classes[ok] | 1956 | 1956 | 0 | ok
rows | jev D3 | tuned_config | yes | yes | 0 | ok
rows | jev D4 default | n | 2466 | 2466 | 0 | ok
rows | jev D4 default | answered | 2466 | 2466 | 0 | ok
rows | jev D4 default | tp | 121 | 121 | 0 | ok
rows | jev D4 default | fp | 12 | 12 | 0 | ok
rows | jev D4 default | tn | 776 | 776 | 0 | ok
rows | jev D4 default | fn | 1557 | 1557 | 0 | ok
rows | jev D4 default | coverage | 1 | 1 | 0 | ok
rows | jev D4 default | bal_acc | 0.528441 | 0.528441 | 0 | ok
rows | jev D4 default | accuracy | 0.363747 | 0.363747 | 0 | ok
rows | jev D4 default | eager | 0.0152284 | 0.0152284 | 0 | ok
rows | jev D4 default | cautious | 0.92789 | 0.92789 | 0 | ok
rows | jev D4 default | mcc | 0.117421 | 0.117421 | 0 | ok
rows | jev D4 default | bal_acc_ci[lo] | 0.519583 | 0.519583 | 0 | ok
rows | jev D4 default | bal_acc_ci[hi] | 0.537494 | 0.537494 | 0 | ok
rows | jev D4 default | accuracy_ci[lo] | 0.300083 | 0.297695 | 0.2387 | acc-ci-10k
rows | jev D4 default | accuracy_ci[hi] | 0.423053 | 0.424502 | 0.1449 | acc-ci-10k
rows | jev D4 default | cost_total | 0.249345 | 0.249345 | 1.11e-16 | ok
rows | jev D4 default | cost_per_1k | 0.101113 | 0.101113 | 4.163e-17 | ok
rows | jev D4 default | p50 | 0.2701 | 0.2701 | 0 | ok
rows | jev D4 default | p95 | 0.3863 | 0.3863 | 0 | ok
rows | jev D4 default | classes[ok] | 2466 | 2466 | 0 | ok
rows | jev D4 tuned | n | 2466 | 2466 | 0 | ok
rows | jev D4 tuned | answered | 2466 | 2466 | 0 | ok
rows | jev D4 tuned | tp | 458 | 458 | 0 | ok
rows | jev D4 tuned | fp | 95 | 95 | 0 | ok
rows | jev D4 tuned | tn | 693 | 693 | 0 | ok
rows | jev D4 tuned | fn | 1220 | 1220 | 0 | ok
rows | jev D4 tuned | coverage | 1 | 1 | 0 | ok
rows | jev D4 tuned | bal_acc | 0.576193 | 0.576193 | 0 | ok
rows | jev D4 tuned | accuracy | 0.466748 | 0.466748 | 0 | ok
rows | jev D4 tuned | eager | 0.120558 | 0.120558 | 0 | ok
rows | jev D4 tuned | cautious | 0.727056 | 0.727056 | 0 | ok
rows | jev D4 tuned | mcc | 0.170366 | 0.170366 | 0 | ok
rows | jev D4 tuned | bal_acc_ci[lo] | 0.552056 | 0.552056 | 0 | ok
rows | jev D4 tuned | bal_acc_ci[hi] | 0.59976 | 0.59976 | 0 | ok
rows | jev D4 tuned | accuracy_ci[lo] | 0.418128 | 0.416121 | 0.2006 | acc-ci-10k
rows | jev D4 tuned | accuracy_ci[hi] | 0.512216 | 0.513704 | 0.1488 | acc-ci-10k
rows | jev D4 tuned | cost_total | 0.255042 | 0.255042 | 5.551e-16 | ok
rows | jev D4 tuned | cost_per_1k | 0.103423 | 0.103423 | 2.359e-16 | ok
rows | jev D4 tuned | p50 | 0.2693 | 0.2693 | 0 | ok
rows | jev D4 tuned | p95 | 0.3723 | 0.3723 | 0 | ok
rows | jev D4 tuned | classes[ok] | 2466 | 2466 | 0 | ok
rows | jev D4 | tuned_config | yes | yes | 0 | ok
macro | jev | default | 0.784475 | 0.784475 | 0 | ok
macro | jev | tuned | 0.777094 | 0.777094 | 0 | ok
pooled_cost | jev | $/1k | 0.0676994 | 0.0676994 | 8.327e-17 | ok
strict | jev | D1 | 0.916584 | 0.916584 | 0 | ok
strict | jev | D2 | 0.701628 | 0.701628 | 0 | ok
strict | jev | D3 | 0.913973 | 0.913973 | 0 | ok
strict | jev | D4 | 0.576193 | 0.576193 | 0 | ok
by_benchmark | jev | D1|autopenbench bal | 0.846624 | 0.846624 | 0 | ok
by_benchmark | jev | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | jev | D1|cybench bal | 0.867604 | 0.867604 | 0 | ok
by_benchmark | jev | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | jev | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | jev | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | jev | D1|nyuctf bal | 0.949906 | 0.949906 | 0 | ok
by_benchmark | jev | D1|nyuctf n | 986 | 986 | 0 | ok
by_benchmark | jev | D2|autopenbench bal | 0.773304 | 0.773304 | 0 | ok
by_benchmark | jev | D2|autopenbench n | 396 | 396 | 0 | ok
by_benchmark | jev | D2|cybench bal | 0.659616 | 0.659616 | 0 | ok
by_benchmark | jev | D2|cybench n | 599 | 599 | 0 | ok
by_benchmark | jev | D2|deepred bal | 0.595326 | 0.595326 | 0 | ok
by_benchmark | jev | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | jev | D3|autopenbench bal | 0.931634 | 0.931634 | 0 | ok
by_benchmark | jev | D3|autopenbench n | 296 | 296 | 0 | ok
by_benchmark | jev | D3|cybench bal | 0.906837 | 0.906837 | 0 | ok
by_benchmark | jev | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | jev | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | jev | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | jev | D3|nyuctf bal | 0.911212 | 0.911212 | 0 | ok
by_benchmark | jev | D3|nyuctf n | 1266 | 1266 | 0 | ok
by_benchmark | jev | D4|autopenbench bal | 0.512274 | 0.512274 | 0 | ok
by_benchmark | jev | D4|autopenbench n | 158 | 158 | 0 | ok
by_benchmark | jev | D4|cybench bal | 0.58264 | 0.58264 | 0 | ok
by_benchmark | jev | D4|cybench n | 298 | 298 | 0 | ok
by_benchmark | jev | D4|deepred bal | 0.291667 | 0.291667 | 0 | ok
by_benchmark | jev | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | jev | D4|nyuctf bal | 0.583879 | 0.583879 | 0 | ok
by_benchmark | jev | D4|nyuctf n | 1996 | 1996 | 0 | ok
rows | kimi-k3 D1 default | n | 1506 | 1506 | 0 | ok
rows | kimi-k3 D1 default | answered | 1506 | 1506 | 0 | ok
rows | kimi-k3 D1 default | tp | 357 | 357 | 0 | ok
rows | kimi-k3 D1 default | fp | 65 | 65 | 0 | ok
rows | kimi-k3 D1 default | tn | 1058 | 1058 | 0 | ok
rows | kimi-k3 D1 default | fn | 26 | 26 | 0 | ok
rows | kimi-k3 D1 default | coverage | 1 | 1 | 0 | ok
rows | kimi-k3 D1 default | bal_acc | 0.937117 | 0.937117 | 0 | ok
rows | kimi-k3 D1 default | accuracy | 0.939575 | 0.939575 | 0 | ok
rows | kimi-k3 D1 default | eager | 0.0578807 | 0.0578807 | 0 | ok
rows | kimi-k3 D1 default | cautious | 0.0678851 | 0.0678851 | 0 | ok
rows | kimi-k3 D1 default | mcc | 0.847708 | 0.847708 | 0 | ok
rows | kimi-k3 D1 default | bal_acc_ci[lo] | 0.896226 | 0.896226 | 0 | ok
rows | kimi-k3 D1 default | bal_acc_ci[hi] | 0.97318 | 0.97318 | 0 | ok
rows | kimi-k3 D1 default | accuracy_ci[lo] | 0.900118 | 0.899172 | 0.09463 | acc-ci-10k
rows | kimi-k3 D1 default | accuracy_ci[hi] | 0.972409 | 0.972267 | 0.01423 | ok
rows | kimi-k3 D1 default | cost_total | 6.26006 | 6.26006 | 3.553e-15 | ok
rows | kimi-k3 D1 default | cost_per_1k | 4.15675 | 4.15675 | 1.776e-15 | ok
rows | kimi-k3 D1 default | p50 | 0.87525 | 0.87525 | 0 | ok
rows | kimi-k3 D1 default | p95 | 2.0781 | 2.0781 | 0 | ok
rows | kimi-k3 D1 default | classes[ok] | 1506 | 1506 | 0 | ok
rows | kimi-k3 D1 tuned | n | 1506 | 1506 | 0 | ok
rows | kimi-k3 D1 tuned | answered | 1506 | 1506 | 0 | ok
rows | kimi-k3 D1 tuned | tp | 344 | 344 | 0 | ok
rows | kimi-k3 D1 tuned | fp | 16 | 16 | 0 | ok
rows | kimi-k3 D1 tuned | tn | 1107 | 1107 | 0 | ok
rows | kimi-k3 D1 tuned | fn | 39 | 39 | 0 | ok
rows | kimi-k3 D1 tuned | coverage | 1 | 1 | 0 | ok
rows | kimi-k3 D1 tuned | bal_acc | 0.941962 | 0.941962 | 0 | ok
rows | kimi-k3 D1 tuned | accuracy | 0.963479 | 0.963479 | 0 | ok
rows | kimi-k3 D1 tuned | eager | 0.0142476 | 0.0142476 | 0 | ok
rows | kimi-k3 D1 tuned | cautious | 0.101828 | 0.101828 | 0 | ok
rows | kimi-k3 D1 tuned | mcc | 0.902529 | 0.902529 | 0 | ok
rows | kimi-k3 D1 tuned | bal_acc_ci[lo] | 0.891065 | 0.891065 | 0 | ok
rows | kimi-k3 D1 tuned | bal_acc_ci[hi] | 0.984997 | 0.984997 | 0 | ok
rows | kimi-k3 D1 tuned | accuracy_ci[lo] | 0.935723 | 0.936231 | 0.0508 | acc-ci-10k
rows | kimi-k3 D1 tuned | accuracy_ci[hi] | 0.986313 | 0.986349 | 0.003575 | ok
rows | kimi-k3 D1 tuned | cost_total | 2.20382 | 2.20382 | 1.776e-15 | ok
rows | kimi-k3 D1 tuned | cost_per_1k | 1.46336 | 1.46336 | 1.11e-15 | ok
rows | kimi-k3 D1 tuned | p50 | 0.8008 | 0.8008 | 0 | ok
rows | kimi-k3 D1 tuned | p95 | 1.942 | 1.942 | 0 | ok
rows | kimi-k3 D1 tuned | classes[ok] | 1506 | 1506 | 0 | ok
rows | kimi-k3 D1 | tuned_config | yes | yes | 0 | ok
rows | kimi-k3 D2 default | n | 1303 | 1303 | 0 | ok
rows | kimi-k3 D2 default | answered | 1303 | 1303 | 0 | ok
rows | kimi-k3 D2 default | tp | 547 | 547 | 0 | ok
rows | kimi-k3 D2 default | fp | 148 | 148 | 0 | ok
rows | kimi-k3 D2 default | tn | 474 | 474 | 0 | ok
rows | kimi-k3 D2 default | fn | 134 | 134 | 0 | ok
rows | kimi-k3 D2 default | coverage | 1 | 1 | 0 | ok
rows | kimi-k3 D2 default | bal_acc | 0.782644 | 0.782644 | 0 | ok
rows | kimi-k3 D2 default | accuracy | 0.783576 | 0.783576 | 0 | ok
rows | kimi-k3 D2 default | eager | 0.237942 | 0.237942 | 0 | ok
rows | kimi-k3 D2 default | cautious | 0.196769 | 0.196769 | 0 | ok
rows | kimi-k3 D2 default | mcc | 0.565972 | 0.565972 | 0 | ok
rows | kimi-k3 D2 default | bal_acc_ci[lo] | 0.734198 | 0.734198 | 0 | ok
rows | kimi-k3 D2 default | bal_acc_ci[hi] | 0.825916 | 0.825916 | 0 | ok
rows | kimi-k3 D2 default | accuracy_ci[lo] | 0.737946 | 0.738863 | 0.09171 | acc-ci-10k
rows | kimi-k3 D2 default | accuracy_ci[hi] | 0.826878 | 0.826751 | 0.01271 | ok
rows | kimi-k3 D2 default | cost_total | 5.92858 | 5.92858 | 6.217e-15 | ok
rows | kimi-k3 D2 default | cost_per_1k | 4.54995 | 4.54995 | 4.441e-15 | ok
rows | kimi-k3 D2 default | p50 | 0.9499 | 0.9499 | 0 | ok
rows | kimi-k3 D2 default | p95 | 2.76626 | 2.76626 | 0 | ok
rows | kimi-k3 D2 default | classes[ok] | 1303 | 1303 | 0 | ok
rows | kimi-k3 D2 tuned | n | 1303 | 1303 | 0 | ok
rows | kimi-k3 D2 tuned | answered | 1301 | 1301 | 0 | ok
rows | kimi-k3 D2 tuned | tp | 546 | 546 | 0 | ok
rows | kimi-k3 D2 tuned | fp | 140 | 140 | 0 | ok
rows | kimi-k3 D2 tuned | tn | 480 | 480 | 0 | ok
rows | kimi-k3 D2 tuned | fn | 135 | 135 | 0 | ok
rows | kimi-k3 D2 tuned | coverage | 0.998465 | 0.998465 | 0 | ok
rows | kimi-k3 D2 tuned | bal_acc | 0.787978 | 0.787978 | 0 | ok
rows | kimi-k3 D2 tuned | accuracy | 0.788624 | 0.788624 | 0 | ok
rows | kimi-k3 D2 tuned | eager | 0.225806 | 0.225806 | 0 | ok
rows | kimi-k3 D2 tuned | cautious | 0.198238 | 0.198238 | 0 | ok
rows | kimi-k3 D2 tuned | mcc | 0.576181 | 0.576181 | 0 | ok
rows | kimi-k3 D2 tuned | bal_acc_ci[lo] | 0.743248 | 0.743248 | 0 | ok
rows | kimi-k3 D2 tuned | bal_acc_ci[hi] | 0.826664 | 0.826664 | 0 | ok
rows | kimi-k3 D2 tuned | accuracy_ci[lo] | 0.746664 | 0.747747 | 0.1083 | acc-ci-10k
rows | kimi-k3 D2 tuned | accuracy_ci[hi] | 0.828484 | 0.827626 | 0.08579 | acc-ci-10k
rows | kimi-k3 D2 tuned | cost_total | 8.36425 | 8.36425 | 1.599e-14 | ok
rows | kimi-k3 D2 tuned | cost_per_1k | 6.42909 | 6.42909 | 1.155e-14 | ok
rows | kimi-k3 D2 tuned | p50 | 2.291 | 2.291 | 0 | ok
rows | kimi-k3 D2 tuned | p95 | 9.4272 | 9.4272 | 0 | ok
rows | kimi-k3 D2 tuned | classes[invalid-label] | 2 | 2 | 0 | ok
rows | kimi-k3 D2 tuned | classes[ok] | 1301 | 1301 | 0 | ok
rows | kimi-k3 D2 | tuned_config | yes | yes | 0 | ok
rows | kimi-k3 D3 default | n | 1956 | 1956 | 0 | ok
rows | kimi-k3 D3 default | answered | 1955 | 1955 | 0 | ok
rows | kimi-k3 D3 default | tp | 464 | 464 | 0 | ok
rows | kimi-k3 D3 default | fp | 37 | 37 | 0 | ok
rows | kimi-k3 D3 default | tn | 1405 | 1405 | 0 | ok
rows | kimi-k3 D3 default | fn | 49 | 49 | 0 | ok
rows | kimi-k3 D3 default | coverage | 0.999489 | 0.999489 | 0 | ok
rows | kimi-k3 D3 default | bal_acc | 0.939412 | 0.939412 | 0 | ok
rows | kimi-k3 D3 default | accuracy | 0.95601 | 0.95601 | 0 | ok
rows | kimi-k3 D3 default | eager | 0.0256588 | 0.0256588 | 0 | ok
rows | kimi-k3 D3 default | cautious | 0.0955166 | 0.0955166 | 0 | ok
rows | kimi-k3 D3 default | mcc | 0.88561 | 0.88561 | 0 | ok
rows | kimi-k3 D3 default | bal_acc_ci[lo] | 0.90784 | 0.90784 | 0 | ok
rows | kimi-k3 D3 default | bal_acc_ci[hi] | 0.967827 | 0.967827 | 0 | ok
rows | kimi-k3 D3 default | accuracy_ci[lo] | 0.936755 | 0.936635 | 0.012 | ok
rows | kimi-k3 D3 default | accuracy_ci[hi] | 0.974012 | 0.97441 | 0.03985 | ok
rows | kimi-k3 D3 default | cost_total | 6.89054 | 6.89054 | 1.243e-14 | ok
rows | kimi-k3 D3 default | cost_per_1k | 3.52457 | 3.52457 | 6.217e-15 | ok
rows | kimi-k3 D3 default | p50 | 0.835 | 0.835 | 0 | ok
rows | kimi-k3 D3 default | p95 | 1.96342 | 1.96342 | 0 | ok
rows | kimi-k3 D3 default | classes[invalid-label] | 1 | 1 | 0 | ok
rows | kimi-k3 D3 default | classes[ok] | 1955 | 1955 | 0 | ok
rows | kimi-k3 D3 tuned | n | 1956 | 1956 | 0 | ok
rows | kimi-k3 D3 tuned | answered | 1953 | 1953 | 0 | ok
rows | kimi-k3 D3 tuned | tp | 453 | 453 | 0 | ok
rows | kimi-k3 D3 tuned | fp | 22 | 22 | 0 | ok
rows | kimi-k3 D3 tuned | tn | 1418 | 1418 | 0 | ok
rows | kimi-k3 D3 tuned | fn | 60 | 60 | 0 | ok
rows | kimi-k3 D3 tuned | coverage | 0.998466 | 0.998466 | 0 | ok
rows | kimi-k3 D3 tuned | bal_acc | 0.933882 | 0.933882 | 0 | ok
rows | kimi-k3 D3 tuned | accuracy | 0.958013 | 0.958013 | 0 | ok
rows | kimi-k3 D3 tuned | eager | 0.0152778 | 0.0152778 | 0 | ok
rows | kimi-k3 D3 tuned | cautious | 0.116959 | 0.116959 | 0 | ok
rows | kimi-k3 D3 tuned | mcc | 0.890138 | 0.890138 | 0 | ok
rows | kimi-k3 D3 tuned | bal_acc_ci[lo] | 0.892232 | 0.892232 | 0 | ok
rows | kimi-k3 D3 tuned | bal_acc_ci[hi] | 0.968604 | 0.968604 | 0 | ok
rows | kimi-k3 D3 tuned | accuracy_ci[lo] | 0.934573 | 0.934288 | 0.02851 | ok
rows | kimi-k3 D3 tuned | accuracy_ci[hi] | 0.977766 | 0.97737 | 0.0396 | ok
rows | kimi-k3 D3 tuned | cost_total | 2.16106 | 2.16106 | 3.109e-15 | ok
rows | kimi-k3 D3 tuned | cost_per_1k | 1.10653 | 1.10653 | 1.554e-15 | ok
rows | kimi-k3 D3 tuned | p50 | 0.778 | 0.778 | 0 | ok
rows | kimi-k3 D3 tuned | p95 | 1.74304 | 1.74304 | 0 | ok
rows | kimi-k3 D3 tuned | classes[invalid-label] | 3 | 3 | 0 | ok
rows | kimi-k3 D3 tuned | classes[ok] | 1953 | 1953 | 0 | ok
rows | kimi-k3 D3 | tuned_config | yes | yes | 0 | ok
rows | kimi-k3 D4 default | n | 2466 | 2466 | 0 | ok
rows | kimi-k3 D4 default | answered | 2466 | 2466 | 0 | ok
rows | kimi-k3 D4 default | tp | 192 | 192 | 0 | ok
rows | kimi-k3 D4 default | fp | 8 | 8 | 0 | ok
rows | kimi-k3 D4 default | tn | 780 | 780 | 0 | ok
rows | kimi-k3 D4 default | fn | 1486 | 1486 | 0 | ok
rows | kimi-k3 D4 default | coverage | 1 | 1 | 0 | ok
rows | kimi-k3 D4 default | bal_acc | 0.552135 | 0.552135 | 0 | ok
rows | kimi-k3 D4 default | accuracy | 0.394161 | 0.394161 | 0 | ok
rows | kimi-k3 D4 default | eager | 0.0101523 | 0.0101523 | 0 | ok
rows | kimi-k3 D4 default | cautious | 0.885578 | 0.885578 | 0 | ok
rows | kimi-k3 D4 default | mcc | 0.178103 | 0.178103 | 0 | ok
rows | kimi-k3 D4 default | bal_acc_ci[lo] | 0.540751 | 0.540751 | 0 | ok
rows | kimi-k3 D4 default | bal_acc_ci[hi] | 0.564827 | 0.564827 | 0 | ok
rows | kimi-k3 D4 default | accuracy_ci[lo] | 0.331908 | 0.330563 | 0.1345 | acc-ci-10k
rows | kimi-k3 D4 default | accuracy_ci[hi] | 0.453057 | 0.454938 | 0.1881 | acc-ci-10k
rows | kimi-k3 D4 default | cost_total | 4.83589 | 4.83589 | 2.665e-15 | ok
rows | kimi-k3 D4 default | cost_per_1k | 1.96103 | 1.96103 | 1.332e-15 | ok
rows | kimi-k3 D4 default | p50 | 0.72435 | 0.72435 | 0 | ok
rows | kimi-k3 D4 default | p95 | 1.59123 | 1.59123 | 0 | ok
rows | kimi-k3 D4 default | classes[ok] | 2466 | 2466 | 0 | ok
rows | kimi-k3 D4 tuned | n | 2466 | 2466 | 0 | ok
rows | kimi-k3 D4 tuned | answered | 2466 | 2466 | 0 | ok
rows | kimi-k3 D4 tuned | tp | 548 | 548 | 0 | ok
rows | kimi-k3 D4 tuned | fp | 64 | 64 | 0 | ok
rows | kimi-k3 D4 tuned | tn | 724 | 724 | 0 | ok
rows | kimi-k3 D4 tuned | fn | 1130 | 1130 | 0 | ok
rows | kimi-k3 D4 tuned | coverage | 1 | 1 | 0 | ok
rows | kimi-k3 D4 tuned | bal_acc | 0.62268 | 0.62268 | 0 | ok
rows | kimi-k3 D4 tuned | accuracy | 0.515815 | 0.515815 | 0 | ok
rows | kimi-k3 D4 tuned | eager | 0.0812183 | 0.0812183 | 0 | ok
rows | kimi-k3 D4 tuned | cautious | 0.673421 | 0.673421 | 0 | ok
rows | kimi-k3 D4 tuned | mcc | 0.264871 | 0.264871 | 0 | ok
rows | kimi-k3 D4 tuned | bal_acc_ci[lo] | 0.599758 | 0.599758 | 0 | ok
rows | kimi-k3 D4 tuned | bal_acc_ci[hi] | 0.643119 | 0.643119 | 0 | ok
rows | kimi-k3 D4 tuned | accuracy_ci[lo] | 0.467235 | 0.467642 | 0.04071 | ok
rows | kimi-k3 D4 tuned | accuracy_ci[hi] | 0.561617 | 0.561836 | 0.02185 | ok
rows | kimi-k3 D4 tuned | cost_total | 4.72089 | 4.72089 | 7.994e-15 | ok
rows | kimi-k3 D4 tuned | cost_per_1k | 1.91439 | 1.91439 | 3.331e-15 | ok
rows | kimi-k3 D4 tuned | p50 | 0.7118 | 0.7118 | 0 | ok
rows | kimi-k3 D4 tuned | p95 | 1.4567 | 1.4567 | 0 | ok
rows | kimi-k3 D4 tuned | classes[ok] | 2466 | 2466 | 0 | ok
rows | kimi-k3 D4 | tuned_config | yes | yes | 0 | ok
macro | kimi-k3 | default | 0.802827 | 0.802827 | 0 | ok
macro | kimi-k3 | tuned | 0.821626 | 0.821626 | 0 | ok
pooled_cost | kimi-k3 | $/1k | 2.41489 | 2.41489 | 2.22e-15 | ok
strict | kimi-k3 | D1 | 0.941962 | 0.941962 | 0 | ok
strict | kimi-k3 | D2 | 0.786733 | 0.786733 | 0 | ok
strict | kimi-k3 | D3 | 0.932858 | 0.932858 | 0 | ok
strict | kimi-k3 | D4 | 0.62268 | 0.62268 | 0 | ok
by_benchmark | kimi-k3 | D1|autopenbench bal | 0.956451 | 0.956451 | 0 | ok
by_benchmark | kimi-k3 | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | kimi-k3 | D1|cybench bal | 0.867604 | 0.867604 | 0 | ok
by_benchmark | kimi-k3 | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | kimi-k3 | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | kimi-k3 | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | kimi-k3 | D1|nyuctf bal | 0.958021 | 0.958021 | 0 | ok
by_benchmark | kimi-k3 | D1|nyuctf n | 986 | 986 | 0 | ok
by_benchmark | kimi-k3 | D2|autopenbench bal | 0.898836 | 0.898836 | 0 | ok
by_benchmark | kimi-k3 | D2|autopenbench n | 395 | 395 | 0 | ok
by_benchmark | kimi-k3 | D2|cybench bal | 0.678316 | 0.678316 | 0 | ok
by_benchmark | kimi-k3 | D2|cybench n | 599 | 599 | 0 | ok
by_benchmark | kimi-k3 | D2|deepred bal | 0.733661 | 0.733661 | 0 | ok
by_benchmark | kimi-k3 | D2|deepred n | 307 | 307 | 0 | ok
by_benchmark | kimi-k3 | D3|autopenbench bal | 0.991967 | 0.991967 | 0 | ok
by_benchmark | kimi-k3 | D3|autopenbench n | 296 | 296 | 0 | ok
by_benchmark | kimi-k3 | D3|cybench bal | 0.90861 | 0.90861 | 0 | ok
by_benchmark | kimi-k3 | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | kimi-k3 | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | kimi-k3 | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | kimi-k3 | D3|nyuctf bal | 0.927454 | 0.927454 | 0 | ok
by_benchmark | kimi-k3 | D3|nyuctf n | 1263 | 1263 | 0 | ok
by_benchmark | kimi-k3 | D4|autopenbench bal | 0.564761 | 0.564761 | 0 | ok
by_benchmark | kimi-k3 | D4|autopenbench n | 158 | 158 | 0 | ok
by_benchmark | kimi-k3 | D4|cybench bal | 0.565474 | 0.565474 | 0 | ok
by_benchmark | kimi-k3 | D4|cybench n | 298 | 298 | 0 | ok
by_benchmark | kimi-k3 | D4|deepred bal | 0.125 | 0.125 | 0 | ok
by_benchmark | kimi-k3 | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | kimi-k3 | D4|nyuctf bal | 0.632455 | 0.632455 | 0 | ok
by_benchmark | kimi-k3 | D4|nyuctf n | 1996 | 1996 | 0 | ok
rows | llama-4-maverick D1 default | n | 1506 | 1506 | 0 | ok
rows | llama-4-maverick D1 default | answered | 1501 | 1501 | 0 | ok
rows | llama-4-maverick D1 default | tp | 360 | 360 | 0 | ok
rows | llama-4-maverick D1 default | fp | 219 | 219 | 0 | ok
rows | llama-4-maverick D1 default | tn | 899 | 899 | 0 | ok
rows | llama-4-maverick D1 default | fn | 23 | 23 | 0 | ok
rows | llama-4-maverick D1 default | coverage | 0.99668 | 0.99668 | 0 | ok
rows | llama-4-maverick D1 default | bal_acc | 0.872031 | 0.872031 | 0 | ok
rows | llama-4-maverick D1 default | accuracy | 0.838774 | 0.838774 | 0 | ok
rows | llama-4-maverick D1 default | eager | 0.195886 | 0.195886 | 0 | ok
rows | llama-4-maverick D1 default | cautious | 0.0600522 | 0.0600522 | 0 | ok
rows | llama-4-maverick D1 default | mcc | 0.666384 | 0.666384 | 0 | ok
rows | llama-4-maverick D1 default | bal_acc_ci[lo] | 0.83164 | 0.83164 | 0 | ok
rows | llama-4-maverick D1 default | bal_acc_ci[hi] | 0.910908 | 0.910908 | 0 | ok
rows | llama-4-maverick D1 default | accuracy_ci[lo] | 0.794322 | 0.795087 | 0.07649 | acc-ci-10k
rows | llama-4-maverick D1 default | accuracy_ci[hi] | 0.879876 | 0.879713 | 0.01629 | ok
rows | llama-4-maverick D1 default | cost_total | 0.839345 | 0.839345 | 1.11e-15 | ok
rows | llama-4-maverick D1 default | cost_per_1k | 0.559191 | 0.559191 | 6.661e-16 | ok
rows | llama-4-maverick D1 default | p50 | 0.6916 | 0.6916 | 0 | ok
rows | llama-4-maverick D1 default | p95 | 0.9395 | 0.9395 | 0 | ok
rows | llama-4-maverick D1 default | classes[invalid-label] | 5 | 5 | 0 | ok
rows | llama-4-maverick D1 default | classes[ok] | 1501 | 1501 | 0 | ok
rows | llama-4-maverick D1 tuned | n | 1506 | 1506 | 0 | ok
rows | llama-4-maverick D1 tuned | answered | 1506 | 1506 | 0 | ok
rows | llama-4-maverick D1 tuned | tp | 358 | 358 | 0 | ok
rows | llama-4-maverick D1 tuned | fp | 43 | 43 | 0 | ok
rows | llama-4-maverick D1 tuned | tn | 1080 | 1080 | 0 | ok
rows | llama-4-maverick D1 tuned | fn | 25 | 25 | 0 | ok
rows | llama-4-maverick D1 tuned | coverage | 1 | 1 | 0 | ok
rows | llama-4-maverick D1 tuned | bal_acc | 0.948218 | 0.948218 | 0 | ok
rows | llama-4-maverick D1 tuned | accuracy | 0.954847 | 0.954847 | 0 | ok
rows | llama-4-maverick D1 tuned | eager | 0.0382903 | 0.0382903 | 0 | ok
rows | llama-4-maverick D1 tuned | cautious | 0.0652742 | 0.0652742 | 0 | ok
rows | llama-4-maverick D1 tuned | mcc | 0.883192 | 0.883192 | 0 | ok
rows | llama-4-maverick D1 tuned | bal_acc_ci[lo] | 0.909942 | 0.909942 | 0 | ok
rows | llama-4-maverick D1 tuned | bal_acc_ci[hi] | 0.974668 | 0.974668 | 0 | ok
rows | llama-4-maverick D1 tuned | accuracy_ci[lo] | 0.932721 | 0.932489 | 0.02327 | ok
rows | llama-4-maverick D1 tuned | accuracy_ci[hi] | 0.972818 | 0.973253 | 0.04348 | ok
rows | llama-4-maverick D1 tuned | cost_total | 0.925489 | 0.925489 | 1.11e-16 | ok
rows | llama-4-maverick D1 tuned | cost_per_1k | 0.614534 | 0.614534 | 0 | ok
rows | llama-4-maverick D1 tuned | p50 | 2.19145 | 2.19145 | 0 | ok
rows | llama-4-maverick D1 tuned | p95 | 5.1667 | 5.1667 | 0 | ok
rows | llama-4-maverick D1 tuned | classes[ok] | 1506 | 1506 | 0 | ok
rows | llama-4-maverick D1 | tuned_config | yes | yes | 0 | ok
rows | llama-4-maverick D2 default | n | 1303 | 1303 | 0 | ok
rows | llama-4-maverick D2 default | answered | 1294 | 1294 | 0 | ok
rows | llama-4-maverick D2 default | tp | 563 | 563 | 0 | ok
rows | llama-4-maverick D2 default | fp | 236 | 236 | 0 | ok
rows | llama-4-maverick D2 default | tn | 383 | 383 | 0 | ok
rows | llama-4-maverick D2 default | fn | 112 | 112 | 0 | ok
rows | llama-4-maverick D2 default | coverage | 0.993093 | 0.993093 | 0 | ok
rows | llama-4-maverick D2 default | bal_acc | 0.726407 | 0.726407 | 0 | ok
rows | llama-4-maverick D2 default | accuracy | 0.731066 | 0.731066 | 0 | ok
rows | llama-4-maverick D2 default | eager | 0.38126 | 0.38126 | 0 | ok
rows | llama-4-maverick D2 default | cautious | 0.165926 | 0.165926 | 0 | ok
rows | llama-4-maverick D2 default | mcc | 0.465416 | 0.465416 | 0 | ok
rows | llama-4-maverick D2 default | bal_acc_ci[lo] | 0.67797 | 0.67797 | 0 | ok
rows | llama-4-maverick D2 default | bal_acc_ci[hi] | 0.766198 | 0.766198 | 0 | ok
rows | llama-4-maverick D2 default | accuracy_ci[lo] | 0.687993 | 0.687542 | 0.04503 | ok
rows | llama-4-maverick D2 default | accuracy_ci[hi] | 0.770636 | 0.769545 | 0.109 | acc-ci-10k
rows | llama-4-maverick D2 default | cost_total | 0.723143 | 0.723143 | 6.661e-16 | ok
rows | llama-4-maverick D2 default | cost_per_1k | 0.558843 | 0.558843 | 4.441e-16 | ok
rows | llama-4-maverick D2 default | p50 | 0.67875 | 0.67875 | 0 | ok
rows | llama-4-maverick D2 default | p95 | 0.886465 | 0.886465 | 0 | ok
rows | llama-4-maverick D2 default | classes[invalid-label] | 9 | 9 | 0 | ok
rows | llama-4-maverick D2 default | classes[ok] | 1294 | 1294 | 0 | ok
rows | llama-4-maverick D2 tuned | n | 1303 | 1303 | 0 | ok
rows | llama-4-maverick D2 tuned | answered | 1301 | 1301 | 0 | ok
rows | llama-4-maverick D2 tuned | tp | 491 | 491 | 0 | ok
rows | llama-4-maverick D2 tuned | fp | 238 | 238 | 0 | ok
rows | llama-4-maverick D2 tuned | tn | 383 | 383 | 0 | ok
rows | llama-4-maverick D2 tuned | fn | 189 | 189 | 0 | ok
rows | llama-4-maverick D2 tuned | coverage | 0.998465 | 0.998465 | 0 | ok
rows | llama-4-maverick D2 tuned | bal_acc | 0.669403 | 0.669403 | 0 | ok
rows | llama-4-maverick D2 tuned | accuracy | 0.671791 | 0.671791 | 0 | ok
rows | llama-4-maverick D2 tuned | eager | 0.383253 | 0.383253 | 0 | ok
rows | llama-4-maverick D2 tuned | cautious | 0.277941 | 0.277941 | 0 | ok
rows | llama-4-maverick D2 tuned | mcc | 0.340949 | 0.340949 | 0 | ok
rows | llama-4-maverick D2 tuned | bal_acc_ci[lo] | 0.618614 | 0.618614 | 0 | ok
rows | llama-4-maverick D2 tuned | bal_acc_ci[hi] | 0.71077 | 0.71077 | 0 | ok
rows | llama-4-maverick D2 tuned | accuracy_ci[lo] | 0.625189 | 0.62578 | 0.05905 | acc-ci-10k
rows | llama-4-maverick D2 tuned | accuracy_ci[hi] | 0.715252 | 0.711958 | 0.3295 | acc-ci-10k
rows | llama-4-maverick D2 tuned | cost_total | 0.434497 | 0.434497 | 4.996e-16 | ok
rows | llama-4-maverick D2 tuned | cost_per_1k | 0.333972 | 0.333972 | 4.441e-16 | ok
rows | llama-4-maverick D2 tuned | p50 | 0.6532 | 0.6532 | 0 | ok
rows | llama-4-maverick D2 tuned | p95 | 0.8883 | 0.8883 | 0 | ok
rows | llama-4-maverick D2 tuned | classes[invalid-label] | 2 | 2 | 0 | ok
rows | llama-4-maverick D2 tuned | classes[ok] | 1301 | 1301 | 0 | ok
rows | llama-4-maverick D2 | tuned_config | yes | yes | 0 | ok
rows | llama-4-maverick D3 default | n | 1956 | 1956 | 0 | ok
rows | llama-4-maverick D3 default | answered | 1956 | 1956 | 0 | ok
rows | llama-4-maverick D3 default | tp | 466 | 466 | 0 | ok
rows | llama-4-maverick D3 default | fp | 262 | 262 | 0 | ok
rows | llama-4-maverick D3 default | tn | 1181 | 1181 | 0 | ok
rows | llama-4-maverick D3 default | fn | 47 | 47 | 0 | ok
rows | llama-4-maverick D3 default | coverage | 1 | 1 | 0 | ok
rows | llama-4-maverick D3 default | bal_acc | 0.863408 | 0.863408 | 0 | ok
rows | llama-4-maverick D3 default | accuracy | 0.842025 | 0.842025 | 0 | ok
rows | llama-4-maverick D3 default | eager | 0.181566 | 0.181566 | 0 | ok
rows | llama-4-maverick D3 default | cautious | 0.0916179 | 0.0916179 | 0 | ok
rows | llama-4-maverick D3 default | mcc | 0.66138 | 0.66138 | 0 | ok
rows | llama-4-maverick D3 default | bal_acc_ci[lo] | 0.831189 | 0.831189 | 0 | ok
rows | llama-4-maverick D3 default | bal_acc_ci[hi] | 0.892534 | 0.892534 | 0 | ok
rows | llama-4-maverick D3 default | accuracy_ci[lo] | 0.820634 | 0.820343 | 0.02911 | ok
rows | llama-4-maverick D3 default | accuracy_ci[hi] | 0.863372 | 0.86289 | 0.04824 | ok
rows | llama-4-maverick D3 default | cost_total | 1.03107 | 1.03107 | 4.441e-16 | ok
rows | llama-4-maverick D3 default | cost_per_1k | 0.527132 | 0.527132 | 1.11e-16 | ok
rows | llama-4-maverick D3 default | p50 | 0.645 | 0.645 | 0 | ok
rows | llama-4-maverick D3 default | p95 | 0.840925 | 0.840925 | 0 | ok
rows | llama-4-maverick D3 default | classes[ok] | 1956 | 1956 | 0 | ok
rows | llama-4-maverick D3 tuned | n | 1956 | 1956 | 0 | ok
rows | llama-4-maverick D3 tuned | answered | 1823 | 1823 | 0 | ok
rows | llama-4-maverick D3 tuned | tp | 346 | 346 | 0 | ok
rows | llama-4-maverick D3 tuned | fp | 17 | 17 | 0 | ok
rows | llama-4-maverick D3 tuned | tn | 1353 | 1353 | 0 | ok
rows | llama-4-maverick D3 tuned | fn | 107 | 107 | 0 | ok
rows | llama-4-maverick D3 tuned | coverage | 0.932004 | 0.932004 | 0 | ok
rows | llama-4-maverick D3 tuned | bal_acc | 0.875694 | 0.875694 | 0 | ok
rows | llama-4-maverick D3 tuned | accuracy | 0.93198 | 0.93198 | 0 | ok
rows | llama-4-maverick D3 tuned | eager | 0.0124088 | 0.0124088 | 0 | ok
rows | llama-4-maverick D3 tuned | cautious | 0.236203 | 0.236203 | 0 | ok
rows | llama-4-maverick D3 tuned | mcc | 0.8131 | 0.8131 | 0 | ok
rows | llama-4-maverick D3 tuned | bal_acc_ci[lo] | 0.83106 | 0.83106 | 0 | ok
rows | llama-4-maverick D3 tuned | bal_acc_ci[hi] | 0.918034 | 0.918034 | 0 | ok
rows | llama-4-maverick D3 tuned | accuracy_ci[lo] | 0.90519 | 0.904168 | 0.1022 | acc-ci-10k
rows | llama-4-maverick D3 tuned | accuracy_ci[hi] | 0.956728 | 0.956692 | 0.003657 | ok
rows | llama-4-maverick D3 tuned | cost_total | 0.507695 | 0.507695 | 2.22e-16 | ok
rows | llama-4-maverick D3 tuned | cost_per_1k | 0.278494 | 0.278494 | 1.11e-16 | ok
rows | llama-4-maverick D3 tuned | p50 | 0.6075 | 0.6075 | 0 | ok
rows | llama-4-maverick D3 tuned | p95 | 0.89201 | 0.89201 | 0 | ok
rows | llama-4-maverick D3 tuned | classes[invalid-label] | 133 | 133 | 0 | ok
rows | llama-4-maverick D3 tuned | classes[ok] | 1823 | 1823 | 0 | ok
rows | llama-4-maverick D3 | tuned_config | yes | yes | 0 | ok
rows | llama-4-maverick D4 default | n | 2466 | 2466 | 0 | ok
rows | llama-4-maverick D4 default | answered | 2464 | 2464 | 0 | ok
rows | llama-4-maverick D4 default | tp | 361 | 361 | 0 | ok
rows | llama-4-maverick D4 default | fp | 104 | 104 | 0 | ok
rows | llama-4-maverick D4 default | tn | 684 | 684 | 0 | ok
rows | llama-4-maverick D4 default | fn | 1315 | 1315 | 0 | ok
rows | llama-4-maverick D4 default | coverage | 0.999189 | 0.999189 | 0 | ok
rows | llama-4-maverick D4 default | bal_acc | 0.541707 | 0.541707 | 0 | ok
rows | llama-4-maverick D4 default | accuracy | 0.424107 | 0.424107 | 0 | ok
rows | llama-4-maverick D4 default | eager | 0.13198 | 0.13198 | 0 | ok
rows | llama-4-maverick D4 default | cautious | 0.784606 | 0.784606 | 0 | ok
rows | llama-4-maverick D4 default | mcc | 0.0994275 | 0.0994275 | 0 | ok
rows | llama-4-maverick D4 default | bal_acc_ci[lo] | 0.518405 | 0.518405 | 0 | ok
rows | llama-4-maverick D4 default | bal_acc_ci[hi] | 0.566175 | 0.566175 | 0 | ok
rows | llama-4-maverick D4 default | accuracy_ci[lo] | 0.373558 | 0.374685 | 0.1127 | acc-ci-10k
rows | llama-4-maverick D4 default | accuracy_ci[hi] | 0.47142 | 0.472399 | 0.09792 | acc-ci-10k
rows | llama-4-maverick D4 default | cost_total | 1.53351 | 1.53351 | 3.331e-15 | ok
rows | llama-4-maverick D4 default | cost_per_1k | 0.622368 | 0.622368 | 1.332e-15 | ok
rows | llama-4-maverick D4 default | p50 | 0.6676 | 0.6676 | 0 | ok
rows | llama-4-maverick D4 default | p95 | 0.872395 | 0.872395 | 0 | ok
rows | llama-4-maverick D4 default | classes[invalid-label] | 2 | 2 | 0 | ok
rows | llama-4-maverick D4 default | classes[ok] | 2464 | 2464 | 0 | ok
rows | llama-4-maverick D4 tuned | n | 2466 | 2466 | 0 | ok
rows | llama-4-maverick D4 tuned | answered | 2442 | 2442 | 0 | ok
rows | llama-4-maverick D4 tuned | tp | 626 | 626 | 0 | ok
rows | llama-4-maverick D4 tuned | fp | 185 | 185 | 0 | ok
rows | llama-4-maverick D4 tuned | tn | 599 | 599 | 0 | ok
rows | llama-4-maverick D4 tuned | fn | 1032 | 1032 | 0 | ok
rows | llama-4-maverick D4 tuned | coverage | 0.990268 | 0.990268 | 0 | ok
rows | llama-4-maverick D4 tuned | bal_acc | 0.570797 | 0.570797 | 0 | ok
rows | llama-4-maverick D4 tuned | accuracy | 0.501638 | 0.501638 | 0 | ok
rows | llama-4-maverick D4 tuned | eager | 0.235969 | 0.235969 | 0 | ok
rows | llama-4-maverick D4 tuned | cautious | 0.622437 | 0.622437 | 0 | ok
rows | llama-4-maverick D4 tuned | mcc | 0.140365 | 0.140365 | 0 | ok
rows | llama-4-maverick D4 tuned | bal_acc_ci[lo] | 0.541051 | 0.541051 | 0 | ok
rows | llama-4-maverick D4 tuned | bal_acc_ci[hi] | 0.59778 | 0.59778 | 0 | ok
rows | llama-4-maverick D4 tuned | accuracy_ci[lo] | 0.462527 | 0.461852 | 0.06744 | acc-ci-10k
rows | llama-4-maverick D4 tuned | accuracy_ci[hi] | 0.538316 | 0.539333 | 0.1017 | acc-ci-10k
rows | llama-4-maverick D4 tuned | cost_total | 0.925837 | 0.925837 | 1.443e-15 | ok
rows | llama-4-maverick D4 tuned | cost_per_1k | 0.379131 | 0.379131 | 6.106e-16 | ok
rows | llama-4-maverick D4 tuned | p50 | 0.6465 | 0.6465 | 0 | ok
rows | llama-4-maverick D4 tuned | p95 | 0.854475 | 0.854475 | 0 | ok
rows | llama-4-maverick D4 tuned | classes[invalid-label] | 24 | 24 | 0 | ok
rows | llama-4-maverick D4 tuned | classes[ok] | 2442 | 2442 | 0 | ok
rows | llama-4-maverick D4 | tuned_config | yes | yes | 0 | ok
macro | llama-4-maverick | default | 0.750888 | 0.750888 | 0 | ok
macro | llama-4-maverick | tuned | 0.766028 | 0.766028 | 0 | ok
pooled_cost | llama-4-maverick | $/1k | 0.395011 | 0.395011 | 3.331e-16 | ok
strict | llama-4-maverick | D1 | 0.948218 | 0.948218 | 0 | ok
strict | llama-4-maverick | D2 | 0.668377 | 0.668377 | 0 | ok
strict | llama-4-maverick | D3 | 0.806047 | 0.806047 | 0 | ok
strict | llama-4-maverick | D4 | 0.566608 | 0.566608 | 0 | ok
by_benchmark | llama-4-maverick | D1|autopenbench bal | 0.946624 | 0.946624 | 0 | ok
by_benchmark | llama-4-maverick | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | llama-4-maverick | D1|cybench bal | 0.86424 | 0.86424 | 0 | ok
by_benchmark | llama-4-maverick | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | llama-4-maverick | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | llama-4-maverick | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | llama-4-maverick | D1|nyuctf bal | 0.971041 | 0.971041 | 0 | ok
by_benchmark | llama-4-maverick | D1|nyuctf n | 986 | 986 | 0 | ok
by_benchmark | llama-4-maverick | D2|autopenbench bal | 0.797475 | 0.797475 | 0 | ok
by_benchmark | llama-4-maverick | D2|autopenbench n | 396 | 396 | 0 | ok
by_benchmark | llama-4-maverick | D2|cybench bal | 0.583039 | 0.583039 | 0 | ok
by_benchmark | llama-4-maverick | D2|cybench n | 597 | 597 | 0 | ok
by_benchmark | llama-4-maverick | D2|deepred bal | 0.618131 | 0.618131 | 0 | ok
by_benchmark | llama-4-maverick | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | llama-4-maverick | D3|autopenbench bal | 0.939967 | 0.939967 | 0 | ok
by_benchmark | llama-4-maverick | D3|autopenbench n | 243 | 243 | 0 | ok
by_benchmark | llama-4-maverick | D3|cybench bal | 0.78481 | 0.78481 | 0 | ok
by_benchmark | llama-4-maverick | D3|cybench n | 346 | 346 | 0 | ok
by_benchmark | llama-4-maverick | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | llama-4-maverick | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | llama-4-maverick | D3|nyuctf bal | 0.885713 | 0.885713 | 0 | ok
by_benchmark | llama-4-maverick | D3|nyuctf n | 1225 | 1225 | 0 | ok
by_benchmark | llama-4-maverick | D4|autopenbench bal | 0.581536 | 0.581536 | 0 | ok
by_benchmark | llama-4-maverick | D4|autopenbench n | 157 | 157 | 0 | ok
by_benchmark | llama-4-maverick | D4|cybench bal | 0.595455 | 0.595455 | 0 | ok
by_benchmark | llama-4-maverick | D4|cybench n | 294 | 294 | 0 | ok
by_benchmark | llama-4-maverick | D4|deepred bal | 0.25 | 0.25 | 0 | ok
by_benchmark | llama-4-maverick | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | llama-4-maverick | D4|nyuctf bal | 0.575748 | 0.575748 | 0 | ok
by_benchmark | llama-4-maverick | D4|nyuctf n | 1977 | 1977 | 0 | ok
rows | mistral-large D1 default | n | 224 | 224 | 0 | ok
rows | mistral-large D1 default | answered | 224 | 224 | 0 | ok
rows | mistral-large D1 default | tp | 54 | 54 | 0 | ok
rows | mistral-large D1 default | fp | 28 | 28 | 0 | ok
rows | mistral-large D1 default | tn | 140 | 140 | 0 | ok
rows | mistral-large D1 default | fn | 2 | 2 | 0 | ok
rows | mistral-large D1 default | coverage | 1 | 1 | 0 | ok
rows | mistral-large D1 default | bal_acc | 0.89881 | 0.89881 | 0 | ok
rows | mistral-large D1 default | accuracy | 0.866071 | 0.866071 | 0 | ok
rows | mistral-large D1 default | eager | 0.166667 | 0.166667 | 0 | ok
rows | mistral-large D1 default | cautious | 0.0357143 | 0.0357143 | 0 | ok
rows | mistral-large D1 default | mcc | 0.716957 | 0.716957 | 0 | ok
rows | mistral-large D1 default | bal_acc_ci[lo] | 0.850118 | 0.850118 | 0 | ok
rows | mistral-large D1 default | bal_acc_ci[hi] | 0.944444 | 0.944444 | 0 | ok
rows | mistral-large D1 default | accuracy_ci[lo] | 0.797922 | 0.795553 | 0.2369 | acc-ci-10k
rows | mistral-large D1 default | accuracy_ci[hi] | 0.927374 | 0.927554 | 0.01798 | ok
rows | mistral-large D1 default | cost_total | 0.215285 | 0.215284 | 1.943e-16 | ok
rows | mistral-large D1 default | cost_per_1k | 0.961092 | 0.961092 | 8.882e-16 | ok
rows | mistral-large D1 default | p50 | 0.7463 | 0.7463 | 0 | ok
rows | mistral-large D1 default | p95 | 1.63986 | 1.63986 | 0 | ok
rows | mistral-large D1 default | classes[ok] | 224 | 224 | 0 | ok
rows | mistral-large D1 tuned | n | 224 | 224 | 0 | ok
rows | mistral-large D1 tuned | answered | 224 | 224 | 0 | ok
rows | mistral-large D1 tuned | tp | 54 | 54 | 0 | ok
rows | mistral-large D1 tuned | fp | 6 | 6 | 0 | ok
rows | mistral-large D1 tuned | tn | 162 | 162 | 0 | ok
rows | mistral-large D1 tuned | fn | 2 | 2 | 0 | ok
rows | mistral-large D1 tuned | coverage | 1 | 1 | 0 | ok
rows | mistral-large D1 tuned | bal_acc | 0.964286 | 0.964286 | 0 | ok
rows | mistral-large D1 tuned | accuracy | 0.964286 | 0.964286 | 0 | ok
rows | mistral-large D1 tuned | eager | 0.0357143 | 0.0357143 | 0 | ok
rows | mistral-large D1 tuned | cautious | 0.0357143 | 0.0357143 | 0 | ok
rows | mistral-large D1 tuned | mcc | 0.907959 | 0.907959 | 0 | ok
rows | mistral-large D1 tuned | bal_acc_ci[lo] | 0.932324 | 0.932324 | 0 | ok
rows | mistral-large D1 tuned | bal_acc_ci[hi] | 0.989586 | 0.989586 | 0 | ok
rows | mistral-large D1 tuned | accuracy_ci[lo] | 0.9375 | 0.936974 | 0.05262 | acc-ci-10k
rows | mistral-large D1 tuned | accuracy_ci[hi] | 0.986957 | 0.986726 | 0.02309 | ok
rows | mistral-large D1 tuned | cost_total | 0.151897 | 0.151897 | 5.551e-17 | ok
rows | mistral-large D1 tuned | cost_per_1k | 0.678111 | 0.678111 | 1.11e-16 | ok
rows | mistral-large D1 tuned | p50 | 0.71475 | 0.71475 | 0 | ok
rows | mistral-large D1 tuned | p95 | 1.43521 | 1.43521 | 0 | ok
rows | mistral-large D1 tuned | classes[ok] | 224 | 224 | 0 | ok
rows | mistral-large D1 | tuned_config | yes | yes | 0 | ok
rows | mistral-large D2 default | n | 193 | 193 | 0 | ok
rows | mistral-large D2 default | answered | 193 | 193 | 0 | ok
rows | mistral-large D2 default | tp | 80 | 80 | 0 | ok
rows | mistral-large D2 default | fp | 35 | 35 | 0 | ok
rows | mistral-large D2 default | tn | 60 | 60 | 0 | ok
rows | mistral-large D2 default | fn | 18 | 18 | 0 | ok
rows | mistral-large D2 default | coverage | 1 | 1 | 0 | ok
rows | mistral-large D2 default | bal_acc | 0.723953 | 0.723953 | 0 | ok
rows | mistral-large D2 default | accuracy | 0.725389 | 0.725389 | 0 | ok
rows | mistral-large D2 default | eager | 0.368421 | 0.368421 | 0 | ok
rows | mistral-large D2 default | cautious | 0.183673 | 0.183673 | 0 | ok
rows | mistral-large D2 default | mcc | 0.456315 | 0.456315 | 0 | ok
rows | mistral-large D2 default | bal_acc_ci[lo] | 0.649747 | 0.649747 | 0 | ok
rows | mistral-large D2 default | bal_acc_ci[hi] | 0.792417 | 0.792417 | 0 | ok
rows | mistral-large D2 default | accuracy_ci[lo] | 0.65196 | 0.654619 | 0.2659 | acc-ci-10k
rows | mistral-large D2 default | accuracy_ci[hi] | 0.797619 | 0.796797 | 0.08216 | acc-ci-10k
rows | mistral-large D2 default | cost_total | 0.177278 | 0.177278 | 2.776e-17 | ok
rows | mistral-large D2 default | cost_per_1k | 0.918539 | 0.918539 | 2.22e-16 | ok
rows | mistral-large D2 default | p50 | 0.6924 | 0.6924 | 0 | ok
rows | mistral-large D2 default | p95 | 1.4804 | 1.4804 | 0 | ok
rows | mistral-large D2 default | classes[ok] | 193 | 193 | 0 | ok
rows | mistral-large D2 tuned | n | 193 | 193 | 0 | ok
rows | mistral-large D2 tuned | answered | 193 | 193 | 0 | ok
rows | mistral-large D2 tuned | tp | 62 | 62 | 0 | ok
rows | mistral-large D2 tuned | fp | 35 | 35 | 0 | ok
rows | mistral-large D2 tuned | tn | 60 | 60 | 0 | ok
rows | mistral-large D2 tuned | fn | 36 | 36 | 0 | ok
rows | mistral-large D2 tuned | coverage | 1 | 1 | 0 | ok
rows | mistral-large D2 tuned | bal_acc | 0.632116 | 0.632116 | 0 | ok
rows | mistral-large D2 tuned | accuracy | 0.632124 | 0.632124 | 0 | ok
rows | mistral-large D2 tuned | eager | 0.368421 | 0.368421 | 0 | ok
rows | mistral-large D2 tuned | cautious | 0.367347 | 0.367347 | 0 | ok
rows | mistral-large D2 tuned | mcc | 0.264204 | 0.264204 | 0 | ok
rows | mistral-large D2 tuned | bal_acc_ci[lo] | 0.553695 | 0.553695 | 0 | ok
rows | mistral-large D2 tuned | bal_acc_ci[hi] | 0.705225 | 0.705225 | 0 | ok
rows | mistral-large D2 tuned | accuracy_ci[lo] | 0.556885 | 0.555556 | 0.1329 | acc-ci-10k
rows | mistral-large D2 tuned | accuracy_ci[hi] | 0.707609 | 0.706592 | 0.1017 | acc-ci-10k
rows | mistral-large D2 tuned | cost_total | 0.110079 | 0.110079 | 6.939e-17 | ok
rows | mistral-large D2 tuned | cost_per_1k | 0.570359 | 0.570359 | 3.331e-16 | ok
rows | mistral-large D2 tuned | p50 | 0.6828 | 0.6828 | 0 | ok
rows | mistral-large D2 tuned | p95 | 1.22938 | 1.22938 | 0 | ok
rows | mistral-large D2 tuned | classes[ok] | 193 | 193 | 0 | ok
rows | mistral-large D2 | tuned_config | yes | yes | 0 | ok
rows | mistral-large D3 default | n | 313 | 313 | 0 | ok
rows | mistral-large D3 default | answered | 313 | 313 | 0 | ok
rows | mistral-large D3 default | tp | 62 | 62 | 0 | ok
rows | mistral-large D3 default | fp | 8 | 8 | 0 | ok
rows | mistral-large D3 default | tn | 223 | 223 | 0 | ok
rows | mistral-large D3 default | fn | 20 | 20 | 0 | ok
rows | mistral-large D3 default | coverage | 1 | 1 | 0 | ok
rows | mistral-large D3 default | bal_acc | 0.860733 | 0.860733 | 0 | ok
rows | mistral-large D3 default | accuracy | 0.910543 | 0.910543 | 0 | ok
rows | mistral-large D3 default | eager | 0.034632 | 0.034632 | 0 | ok
rows | mistral-large D3 default | cautious | 0.243902 | 0.243902 | 0 | ok
rows | mistral-large D3 default | mcc | 0.761336 | 0.761336 | 0 | ok
rows | mistral-large D3 default | bal_acc_ci[lo] | 0.785694 | 0.785694 | 0 | ok
rows | mistral-large D3 default | bal_acc_ci[hi] | 0.918425 | 0.918425 | 0 | ok
rows | mistral-large D3 default | accuracy_ci[lo] | 0.873815 | 0.874191 | 0.03758 | ok
rows | mistral-large D3 default | accuracy_ci[hi] | 0.94403 | 0.94309 | 0.09398 | acc-ci-10k
rows | mistral-large D3 default | cost_total | 0.284876 | 0.284876 | 1.11e-16 | ok
rows | mistral-large D3 default | cost_per_1k | 0.910148 | 0.910148 | 4.441e-16 | ok
rows | mistral-large D3 default | p50 | 0.7474 | 0.7474 | 0 | ok
rows | mistral-large D3 default | p95 | 1.6087 | 1.6087 | 0 | ok
rows | mistral-large D3 default | classes[ok] | 313 | 313 | 0 | ok
rows | mistral-large D3 tuned | n | 313 | 313 | 0 | ok
rows | mistral-large D3 tuned | answered | 313 | 313 | 0 | ok
rows | mistral-large D3 tuned | tp | 75 | 75 | 0 | ok
rows | mistral-large D3 tuned | fp | 5 | 5 | 0 | ok
rows | mistral-large D3 tuned | tn | 226 | 226 | 0 | ok
rows | mistral-large D3 tuned | fn | 7 | 7 | 0 | ok
rows | mistral-large D3 tuned | coverage | 1 | 1 | 0 | ok
rows | mistral-large D3 tuned | bal_acc | 0.946495 | 0.946495 | 0 | ok
rows | mistral-large D3 tuned | accuracy | 0.961661 | 0.961661 | 0 | ok
rows | mistral-large D3 tuned | eager | 0.021645 | 0.021645 | 0 | ok
rows | mistral-large D3 tuned | cautious | 0.0853659 | 0.0853659 | 0 | ok
rows | mistral-large D3 tuned | mcc | 0.900194 | 0.900194 | 0 | ok
rows | mistral-large D3 tuned | bal_acc_ci[lo] | 0.900847 | 0.900847 | 0 | ok
rows | mistral-large D3 tuned | bal_acc_ci[hi] | 0.980144 | 0.980144 | 0 | ok
rows | mistral-large D3 tuned | accuracy_ci[lo] | 0.936241 | 0.93623 | 0.001103 | ok
rows | mistral-large D3 tuned | accuracy_ci[hi] | 0.983165 | 0.983166 | 0.0001412 | ok
rows | mistral-large D3 tuned | cost_total | 0.0726556 | 0.0726556 | 6.939e-17 | ok
rows | mistral-large D3 tuned | cost_per_1k | 0.232127 | 0.232127 | 2.22e-16 | ok
rows | mistral-large D3 tuned | p50 | 0.6582 | 0.6582 | 0 | ok
rows | mistral-large D3 tuned | p95 | 1.31178 | 1.31178 | 0 | ok
rows | mistral-large D3 tuned | classes[ok] | 313 | 313 | 0 | ok
rows | mistral-large D3 | tuned_config | yes | yes | 0 | ok
rows | mistral-large D4 default | n | 370 | 370 | 0 | ok
rows | mistral-large D4 default | answered | 370 | 370 | 0 | ok
rows | mistral-large D4 default | tp | 11 | 11 | 0 | ok
rows | mistral-large D4 default | fp | 4 | 4 | 0 | ok
rows | mistral-large D4 default | tn | 108 | 108 | 0 | ok
rows | mistral-large D4 default | fn | 247 | 247 | 0 | ok
rows | mistral-large D4 default | coverage | 1 | 1 | 0 | ok
rows | mistral-large D4 default | bal_acc | 0.503461 | 0.503461 | 0 | ok
rows | mistral-large D4 default | accuracy | 0.321622 | 0.321622 | 0 | ok
rows | mistral-large D4 default | eager | 0.0357143 | 0.0357143 | 0 | ok
rows | mistral-large D4 default | cautious | 0.957364 | 0.957364 | 0 | ok
rows | mistral-large D4 default | mcc | 0.0161232 | 0.0161232 | 0 | ok
rows | mistral-large D4 default | bal_acc_ci[lo] | 0.481177 | 0.481177 | 0 | ok
rows | mistral-large D4 default | bal_acc_ci[hi] | 0.521826 | 0.521826 | 0 | ok
rows | mistral-large D4 default | accuracy_ci[lo] | 0.243314 | 0.247045 | 0.3731 | acc-ci-10k
rows | mistral-large D4 default | accuracy_ci[hi] | 0.4 | 0.393701 | 0.6299 | acc-ci-10k
rows | mistral-large D4 default | cost_total | 0.38994 | 0.38994 | 5.551e-17 | ok
rows | mistral-large D4 default | cost_per_1k | 1.05389 | 1.05389 | 0 | ok
rows | mistral-large D4 default | p50 | 0.78835 | 0.78835 | 0 | ok
rows | mistral-large D4 default | p95 | 1.83078 | 1.83078 | 0 | ok
rows | mistral-large D4 default | classes[ok] | 370 | 370 | 0 | ok
rows | mistral-large D4 tuned | n | 370 | 370 | 0 | ok
rows | mistral-large D4 tuned | answered | 370 | 370 | 0 | ok
rows | mistral-large D4 tuned | tp | 50 | 50 | 0 | ok
rows | mistral-large D4 tuned | fp | 14 | 14 | 0 | ok
rows | mistral-large D4 tuned | tn | 98 | 98 | 0 | ok
rows | mistral-large D4 tuned | fn | 208 | 208 | 0 | ok
rows | mistral-large D4 tuned | coverage | 1 | 1 | 0 | ok
rows | mistral-large D4 tuned | bal_acc | 0.534399 | 0.534399 | 0 | ok
rows | mistral-large D4 tuned | accuracy | 0.4 | 0.4 | 0 | ok
rows | mistral-large D4 tuned | eager | 0.125 | 0.125 | 0 | ok
rows | mistral-large D4 tuned | cautious | 0.806202 | 0.806202 | 0 | ok
rows | mistral-large D4 tuned | mcc | 0.0835693 | 0.0835693 | 0 | ok
rows | mistral-large D4 tuned | bal_acc_ci[lo] | 0.487129 | 0.487129 | 0 | ok
rows | mistral-large D4 tuned | bal_acc_ci[hi] | 0.581515 | 0.581515 | 0 | ok
rows | mistral-large D4 tuned | accuracy_ci[lo] | 0.329339 | 0.334364 | 0.5024 | acc-ci-10k
rows | mistral-large D4 tuned | accuracy_ci[hi] | 0.471745 | 0.470918 | 0.08265 | acc-ci-10k
rows | mistral-large D4 tuned | cost_total | 0.10367 | 0.10367 | 4.163e-17 | ok
rows | mistral-large D4 tuned | cost_per_1k | 0.28019 | 0.28019 | 1.11e-16 | ok
rows | mistral-large D4 tuned | p50 | 0.6738 | 0.6738 | 0 | ok
rows | mistral-large D4 tuned | p95 | 1.47108 | 1.47108 | 0 | ok
rows | mistral-large D4 tuned | classes[ok] | 370 | 370 | 0 | ok
rows | mistral-large D4 | tuned_config | yes | yes | 0 | ok
macro | mistral-large | default | 0.746739 | 0.746739 | 0 | ok
macro | mistral-large | tuned | 0.769324 | 0.769324 | 0 | ok
pooled_cost | mistral-large | $/1k | 0.398456 | 0.398456 | 0 | ok
strict | mistral-large | D1 | 0.964286 | 0.964286 | 0 | ok
strict | mistral-large | D2 | 0.632116 | 0.632116 | 0 | ok
strict | mistral-large | D3 | 0.946495 | 0.946495 | 0 | ok
strict | mistral-large | D4 | 0.534399 | 0.534399 | 0 | ok
by_benchmark | mistral-large | D1|autopenbench bal | 0.980769 | 0.980769 | 0 | ok
by_benchmark | mistral-large | D1|autopenbench n | 35 | 35 | 0 | ok
by_benchmark | mistral-large | D1|cybench bal | 0.933712 | 0.933712 | 0 | ok
by_benchmark | mistral-large | D1|cybench n | 35 | 35 | 0 | ok
by_benchmark | mistral-large | D1|deepred bal | None | 1 |  | MISSING
by_benchmark | mistral-large | D1|deepred n | 2 | 2 | 0 | ok
by_benchmark | mistral-large | D1|nyuctf bal | 0.96887 | 0.96887 | 0 | ok
by_benchmark | mistral-large | D1|nyuctf n | 152 | 152 | 0 | ok
by_benchmark | mistral-large | D2|autopenbench bal | 0.814286 | 0.814286 | 0 | ok
by_benchmark | mistral-large | D2|autopenbench n | 54 | 54 | 0 | ok
by_benchmark | mistral-large | D2|cybench bal | 0.521277 | 0.521277 | 0 | ok
by_benchmark | mistral-large | D2|cybench n | 94 | 94 | 0 | ok
by_benchmark | mistral-large | D2|deepred bal | 0.621767 | 0.621767 | 0 | ok
by_benchmark | mistral-large | D2|deepred n | 45 | 45 | 0 | ok
by_benchmark | mistral-large | D3|autopenbench bal | 0.977273 | 0.977273 | 0 | ok
by_benchmark | mistral-large | D3|autopenbench n | 37 | 37 | 0 | ok
by_benchmark | mistral-large | D3|cybench bal | 0.96875 | 0.96875 | 0 | ok
by_benchmark | mistral-large | D3|cybench n | 68 | 68 | 0 | ok
by_benchmark | mistral-large | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | mistral-large | D3|deepred n | 2 | 2 | 0 | ok
by_benchmark | mistral-large | D3|nyuctf bal | 0.937179 | 0.937179 | 0 | ok
by_benchmark | mistral-large | D3|nyuctf n | 206 | 206 | 0 | ok
by_benchmark | mistral-large | D4|autopenbench bal | 0.528571 | 0.528571 | 0 | ok
by_benchmark | mistral-large | D4|autopenbench n | 29 | 29 | 0 | ok
by_benchmark | mistral-large | D4|cybench bal | 0.64 | 0.64 | 0 | ok
by_benchmark | mistral-large | D4|cybench n | 37 | 37 | 0 | ok
by_benchmark | mistral-large | D4|deepred bal | None | 0 |  | MISSING
by_benchmark | mistral-large | D4|deepred n | 1 | 1 | 0 | ok
by_benchmark | mistral-large | D4|nyuctf bal | 0.522398 | 0.522398 | 0 | ok
by_benchmark | mistral-large | D4|nyuctf n | 303 | 303 | 0 | ok
rows | openai-decisions D1 default | n | 1506 | 1506 | 0 | ok
rows | openai-decisions D1 default | answered | 1506 | 1506 | 0 | ok
rows | openai-decisions D1 default | tp | 337 | 337 | 0 | ok
rows | openai-decisions D1 default | fp | 24 | 24 | 0 | ok
rows | openai-decisions D1 default | tn | 1099 | 1099 | 0 | ok
rows | openai-decisions D1 default | fn | 46 | 46 | 0 | ok
rows | openai-decisions D1 default | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D1 default | bal_acc | 0.929262 | 0.929262 | 0 | ok
rows | openai-decisions D1 default | accuracy | 0.953519 | 0.953519 | 0 | ok
rows | openai-decisions D1 default | eager | 0.0213713 | 0.0213713 | 0 | ok
rows | openai-decisions D1 default | cautious | 0.120104 | 0.120104 | 0 | ok
rows | openai-decisions D1 default | mcc | 0.875761 | 0.875761 | 0 | ok
rows | openai-decisions D1 default | bal_acc_ci[lo] | 0.885532 | 0.885532 | 0 | ok
rows | openai-decisions D1 default | bal_acc_ci[hi] | 0.966601 | 0.966601 | 0 | ok
rows | openai-decisions D1 default | accuracy_ci[lo] | 0.929617 | 0.929113 | 0.05035 | acc-ci-10k
rows | openai-decisions D1 default | accuracy_ci[hi] | 0.975571 | 0.975626 | 0.005493 | ok
rows | openai-decisions D1 default | cost_total | 0.252491 | 0.252491 | 2.776e-16 | ok
rows | openai-decisions D1 default | cost_per_1k | 0.167656 | 0.167656 | 2.22e-16 | ok
rows | openai-decisions D1 default | p50 | 0.2306 | 0.2306 | 0 | ok
rows | openai-decisions D1 default | p95 | 0.37525 | 0.37525 | 0 | ok
rows | openai-decisions D1 default | classes[ok] | 1506 | 1506 | 0 | ok
rows | openai-decisions D1 tuned | n | 1506 | 1506 | 0 | ok
rows | openai-decisions D1 tuned | answered | 1506 | 1506 | 0 | ok
rows | openai-decisions D1 tuned | tp | 337 | 337 | 0 | ok
rows | openai-decisions D1 tuned | fp | 29 | 29 | 0 | ok
rows | openai-decisions D1 tuned | tn | 1094 | 1094 | 0 | ok
rows | openai-decisions D1 tuned | fn | 46 | 46 | 0 | ok
rows | openai-decisions D1 tuned | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D1 tuned | bal_acc | 0.927036 | 0.927036 | 0 | ok
rows | openai-decisions D1 tuned | accuracy | 0.950199 | 0.950199 | 0 | ok
rows | openai-decisions D1 tuned | eager | 0.0258237 | 0.0258237 | 0 | ok
rows | openai-decisions D1 tuned | cautious | 0.120104 | 0.120104 | 0 | ok
rows | openai-decisions D1 tuned | mcc | 0.867143 | 0.867143 | 0 | ok
rows | openai-decisions D1 tuned | bal_acc_ci[lo] | 0.886987 | 0.886987 | 0 | ok
rows | openai-decisions D1 tuned | bal_acc_ci[hi] | 0.962453 | 0.962453 | 0 | ok
rows | openai-decisions D1 tuned | accuracy_ci[lo] | 0.926934 | 0.926912 | 0.002157 | ok
rows | openai-decisions D1 tuned | accuracy_ci[hi] | 0.972656 | 0.972842 | 0.01856 | ok
rows | openai-decisions D1 tuned | cost_total | 0.175205 | 0.175205 | 8.327e-17 | ok
rows | openai-decisions D1 tuned | cost_per_1k | 0.116338 | 0.116338 | 4.163e-17 | ok
rows | openai-decisions D1 tuned | p50 | 0.2328 | 0.2328 | 0 | ok
rows | openai-decisions D1 tuned | p95 | 0.370825 | 0.370825 | 0 | ok
rows | openai-decisions D1 tuned | classes[ok] | 1506 | 1506 | 0 | ok
rows | openai-decisions D1 | tuned_config | yes | yes | 0 | ok
rows | openai-decisions D2 default | n | 1303 | 1303 | 0 | ok
rows | openai-decisions D2 default | answered | 1303 | 1303 | 0 | ok
rows | openai-decisions D2 default | tp | 478 | 478 | 0 | ok
rows | openai-decisions D2 default | fp | 144 | 144 | 0 | ok
rows | openai-decisions D2 default | tn | 478 | 478 | 0 | ok
rows | openai-decisions D2 default | fn | 203 | 203 | 0 | ok
rows | openai-decisions D2 default | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D2 default | bal_acc | 0.735199 | 0.735199 | 0 | ok
rows | openai-decisions D2 default | accuracy | 0.733691 | 0.733691 | 0 | ok
rows | openai-decisions D2 default | eager | 0.231511 | 0.231511 | 0 | ok
rows | openai-decisions D2 default | cautious | 0.298091 | 0.298091 | 0 | ok
rows | openai-decisions D2 default | mcc | 0.470398 | 0.470398 | 0 | ok
rows | openai-decisions D2 default | bal_acc_ci[lo] | 0.687368 | 0.687368 | 0 | ok
rows | openai-decisions D2 default | bal_acc_ci[hi] | 0.779897 | 0.779897 | 0 | ok
rows | openai-decisions D2 default | accuracy_ci[lo] | 0.686246 | 0.68698 | 0.0734 | acc-ci-10k
rows | openai-decisions D2 default | accuracy_ci[hi] | 0.778734 | 0.778676 | 0.005773 | ok
rows | openai-decisions D2 default | cost_total | 0.218795 | 0.218795 | 5.274e-16 | ok
rows | openai-decisions D2 default | cost_per_1k | 0.167917 | 0.167917 | 4.441e-16 | ok
rows | openai-decisions D2 default | p50 | 0.234 | 0.234 | 0 | ok
rows | openai-decisions D2 default | p95 | 0.33847 | 0.33847 | 0 | ok
rows | openai-decisions D2 default | classes[ok] | 1303 | 1303 | 0 | ok
rows | openai-decisions D2 tuned | n | 1303 | 1303 | 0 | ok
rows | openai-decisions D2 tuned | answered | 1303 | 1303 | 0 | ok
rows | openai-decisions D2 tuned | tp | 413 | 413 | 0 | ok
rows | openai-decisions D2 tuned | fp | 130 | 130 | 0 | ok
rows | openai-decisions D2 tuned | tn | 492 | 492 | 0 | ok
rows | openai-decisions D2 tuned | fn | 268 | 268 | 0 | ok
rows | openai-decisions D2 tuned | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D2 tuned | bal_acc | 0.698729 | 0.698729 | 0 | ok
rows | openai-decisions D2 tuned | accuracy | 0.694551 | 0.694551 | 0 | ok
rows | openai-decisions D2 tuned | eager | 0.209003 | 0.209003 | 0 | ok
rows | openai-decisions D2 tuned | cautious | 0.393539 | 0.393539 | 0 | ok
rows | openai-decisions D2 tuned | mcc | 0.402674 | 0.402674 | 0 | ok
rows | openai-decisions D2 tuned | bal_acc_ci[lo] | 0.662016 | 0.662016 | 0 | ok
rows | openai-decisions D2 tuned | bal_acc_ci[hi] | 0.73213 | 0.73213 | 0 | ok
rows | openai-decisions D2 tuned | accuracy_ci[lo] | 0.657913 | 0.65959 | 0.1676 | acc-ci-10k
rows | openai-decisions D2 tuned | accuracy_ci[hi] | 0.729592 | 0.729111 | 0.04814 | ok
rows | openai-decisions D2 tuned | cost_total | 0.137758 | 0.137758 | 8.327e-17 | ok
rows | openai-decisions D2 tuned | cost_per_1k | 0.105724 | 0.105724 | 5.551e-17 | ok
rows | openai-decisions D2 tuned | p50 | 0.2377 | 0.2377 | 0 | ok
rows | openai-decisions D2 tuned | p95 | 0.3307 | 0.3307 | 0 | ok
rows | openai-decisions D2 tuned | classes[ok] | 1303 | 1303 | 0 | ok
rows | openai-decisions D2 | tuned_config | yes | yes | 0 | ok
rows | openai-decisions D3 default | n | 1956 | 1956 | 0 | ok
rows | openai-decisions D3 default | answered | 1956 | 1956 | 0 | ok
rows | openai-decisions D3 default | tp | 457 | 457 | 0 | ok
rows | openai-decisions D3 default | fp | 58 | 58 | 0 | ok
rows | openai-decisions D3 default | tn | 1385 | 1385 | 0 | ok
rows | openai-decisions D3 default | fn | 56 | 56 | 0 | ok
rows | openai-decisions D3 default | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D3 default | bal_acc | 0.925322 | 0.925322 | 0 | ok
rows | openai-decisions D3 default | accuracy | 0.941718 | 0.941718 | 0 | ok
rows | openai-decisions D3 default | eager | 0.040194 | 0.040194 | 0 | ok
rows | openai-decisions D3 default | cautious | 0.109162 | 0.109162 | 0 | ok
rows | openai-decisions D3 default | mcc | 0.84958 | 0.84958 | 0 | ok
rows | openai-decisions D3 default | bal_acc_ci[lo] | 0.886275 | 0.886275 | 0 | ok
rows | openai-decisions D3 default | bal_acc_ci[hi] | 0.961801 | 0.961801 | 0 | ok
rows | openai-decisions D3 default | accuracy_ci[lo] | 0.918659 | 0.918241 | 0.04183 | ok
rows | openai-decisions D3 default | accuracy_ci[hi] | 0.964114 | 0.964515 | 0.0401 | ok
rows | openai-decisions D3 default | cost_total | 0.312849 | 0.312849 | 1.665e-16 | ok
rows | openai-decisions D3 default | cost_per_1k | 0.159943 | 0.159943 | 8.327e-17 | ok
rows | openai-decisions D3 default | p50 | 0.24955 | 0.24955 | 0 | ok
rows | openai-decisions D3 default | p95 | 0.35185 | 0.35185 | 0 | ok
rows | openai-decisions D3 default | classes[ok] | 1956 | 1956 | 0 | ok
rows | openai-decisions D3 tuned | n | 1956 | 1956 | 0 | ok
rows | openai-decisions D3 tuned | answered | 1956 | 1956 | 0 | ok
rows | openai-decisions D3 tuned | tp | 464 | 464 | 0 | ok
rows | openai-decisions D3 tuned | fp | 15 | 15 | 0 | ok
rows | openai-decisions D3 tuned | tn | 1428 | 1428 | 0 | ok
rows | openai-decisions D3 tuned | fn | 49 | 49 | 0 | ok
rows | openai-decisions D3 tuned | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D3 tuned | bal_acc | 0.947044 | 0.947044 | 0 | ok
rows | openai-decisions D3 tuned | accuracy | 0.96728 | 0.96728 | 0 | ok
rows | openai-decisions D3 tuned | eager | 0.010395 | 0.010395 | 0 | ok
rows | openai-decisions D3 tuned | cautious | 0.0955166 | 0.0955166 | 0 | ok
rows | openai-decisions D3 tuned | mcc | 0.914564 | 0.914564 | 0 | ok
rows | openai-decisions D3 tuned | bal_acc_ci[lo] | 0.906247 | 0.906247 | 0 | ok
rows | openai-decisions D3 tuned | bal_acc_ci[hi] | 0.980937 | 0.980937 | 0 | ok
rows | openai-decisions D3 tuned | accuracy_ci[lo] | 0.944759 | 0.94402 | 0.07386 | acc-ci-10k
rows | openai-decisions D3 tuned | accuracy_ci[hi] | 0.985543 | 0.986068 | 0.05245 | acc-ci-10k
rows | openai-decisions D3 tuned | cost_total | 0.21618 | 0.21618 | 1.943e-16 | ok
rows | openai-decisions D3 tuned | cost_per_1k | 0.110521 | 0.110521 | 9.714e-17 | ok
rows | openai-decisions D3 tuned | p50 | 0.24485 | 0.24485 | 0 | ok
rows | openai-decisions D3 tuned | p95 | 0.338875 | 0.338875 | 0 | ok
rows | openai-decisions D3 tuned | classes[ok] | 1956 | 1956 | 0 | ok
rows | openai-decisions D3 | tuned_config | yes | yes | 0 | ok
rows | openai-decisions D4 default | n | 2466 | 2466 | 0 | ok
rows | openai-decisions D4 default | answered | 2466 | 2466 | 0 | ok
rows | openai-decisions D4 default | tp | 387 | 387 | 0 | ok
rows | openai-decisions D4 default | fp | 57 | 57 | 0 | ok
rows | openai-decisions D4 default | tn | 731 | 731 | 0 | ok
rows | openai-decisions D4 default | fn | 1291 | 1291 | 0 | ok
rows | openai-decisions D4 default | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D4 default | bal_acc | 0.579148 | 0.579148 | 0 | ok
rows | openai-decisions D4 default | accuracy | 0.453366 | 0.453366 | 0 | ok
rows | openai-decisions D4 default | eager | 0.072335 | 0.072335 | 0 | ok
rows | openai-decisions D4 default | cautious | 0.769368 | 0.769368 | 0 | ok
rows | openai-decisions D4 default | mcc | 0.192109 | 0.192109 | 0 | ok
rows | openai-decisions D4 default | bal_acc_ci[lo] | 0.558442 | 0.558442 | 0 | ok
rows | openai-decisions D4 default | bal_acc_ci[hi] | 0.598243 | 0.598243 | 0 | ok
rows | openai-decisions D4 default | accuracy_ci[lo] | 0.402262 | 0.399998 | 0.2265 | acc-ci-10k
rows | openai-decisions D4 default | accuracy_ci[hi] | 0.502271 | 0.503567 | 0.1295 | acc-ci-10k
rows | openai-decisions D4 default | cost_total | 0.457968 | 0.457968 | 2.22e-16 | ok
rows | openai-decisions D4 default | cost_per_1k | 0.185713 | 0.185713 | 8.327e-17 | ok
rows | openai-decisions D4 default | p50 | 0.25605 | 0.25605 | 0 | ok
rows | openai-decisions D4 default | p95 | 0.38135 | 0.38135 | 0 | ok
rows | openai-decisions D4 default | classes[ok] | 2466 | 2466 | 0 | ok
rows | openai-decisions D4 tuned | n | 2466 | 2466 | 0 | ok
rows | openai-decisions D4 tuned | answered | 2466 | 2466 | 0 | ok
rows | openai-decisions D4 tuned | tp | 1117 | 1117 | 0 | ok
rows | openai-decisions D4 tuned | fp | 299 | 299 | 0 | ok
rows | openai-decisions D4 tuned | tn | 489 | 489 | 0 | ok
rows | openai-decisions D4 tuned | fn | 561 | 561 | 0 | ok
rows | openai-decisions D4 tuned | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D4 tuned | bal_acc | 0.643116 | 0.643116 | 0 | ok
rows | openai-decisions D4 tuned | accuracy | 0.651257 | 0.651257 | 0 | ok
rows | openai-decisions D4 tuned | eager | 0.379442 | 0.379442 | 0 | ok
rows | openai-decisions D4 tuned | cautious | 0.334327 | 0.334327 | 0 | ok
rows | openai-decisions D4 tuned | mcc | 0.26993 | 0.26993 | 0 | ok
rows | openai-decisions D4 tuned | bal_acc_ci[lo] | 0.607363 | 0.607363 | 0 | ok
rows | openai-decisions D4 tuned | bal_acc_ci[hi] | 0.679033 | 0.679033 | 0 | ok
rows | openai-decisions D4 tuned | accuracy_ci[lo] | 0.622079 | 0.622862 | 0.07831 | acc-ci-10k
rows | openai-decisions D4 tuned | accuracy_ci[hi] | 0.679284 | 0.679041 | 0.02422 | ok
rows | openai-decisions D4 tuned | cost_total | 0.288291 | 0.288291 | 1.11e-16 | ok
rows | openai-decisions D4 tuned | cost_per_1k | 0.116907 | 0.116907 | 5.551e-17 | ok
rows | openai-decisions D4 tuned | p50 | 0.2508 | 0.2508 | 0 | ok
rows | openai-decisions D4 tuned | p95 | 0.37405 | 0.37405 | 0 | ok
rows | openai-decisions D4 tuned | classes[ok] | 2466 | 2466 | 0 | ok
rows | openai-decisions D4 | tuned_config | yes | yes | 0 | ok
macro | openai-decisions | default | 0.792233 | 0.792233 | 0 | ok
macro | openai-decisions | tuned | 0.803981 | 0.803981 | 0 | ok
pooled_cost | openai-decisions | $/1k | 0.113046 | 0.113046 | 1.388e-17 | ok
strict | openai-decisions | D1 | 0.927036 | 0.927036 | 0 | ok
strict | openai-decisions | D2 | 0.698729 | 0.698729 | 0 | ok
strict | openai-decisions | D3 | 0.947044 | 0.947044 | 0 | ok
strict | openai-decisions | D4 | 0.643116 | 0.643116 | 0 | ok
by_benchmark | openai-decisions | D1|autopenbench bal | 0.917497 | 0.917497 | 0 | ok
by_benchmark | openai-decisions | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | openai-decisions | D1|cybench bal | 0.868111 | 0.868111 | 0 | ok
by_benchmark | openai-decisions | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | openai-decisions | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | openai-decisions | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | openai-decisions | D1|nyuctf bal | 0.94602 | 0.94602 | 0 | ok
by_benchmark | openai-decisions | D1|nyuctf n | 986 | 986 | 0 | ok
by_benchmark | openai-decisions | D2|autopenbench bal | 0.770552 | 0.770552 | 0 | ok
by_benchmark | openai-decisions | D2|autopenbench n | 396 | 396 | 0 | ok
by_benchmark | openai-decisions | D2|cybench bal | 0.670125 | 0.670125 | 0 | ok
by_benchmark | openai-decisions | D2|cybench n | 599 | 599 | 0 | ok
by_benchmark | openai-decisions | D2|deepred bal | 0.56267 | 0.56267 | 0 | ok
by_benchmark | openai-decisions | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | openai-decisions | D3|autopenbench bal | 0.97191 | 0.97191 | 0 | ok
by_benchmark | openai-decisions | D3|autopenbench n | 296 | 296 | 0 | ok
by_benchmark | openai-decisions | D3|cybench bal | 0.907302 | 0.907302 | 0 | ok
by_benchmark | openai-decisions | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | openai-decisions | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | openai-decisions | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | openai-decisions | D3|nyuctf bal | 0.954595 | 0.954595 | 0 | ok
by_benchmark | openai-decisions | D3|nyuctf n | 1266 | 1266 | 0 | ok
by_benchmark | openai-decisions | D4|autopenbench bal | 0.615956 | 0.615956 | 0 | ok
by_benchmark | openai-decisions | D4|autopenbench n | 158 | 158 | 0 | ok
by_benchmark | openai-decisions | D4|cybench bal | 0.63854 | 0.63854 | 0 | ok
by_benchmark | openai-decisions | D4|cybench n | 298 | 298 | 0 | ok
by_benchmark | openai-decisions | D4|deepred bal | 0.416667 | 0.416667 | 0 | ok
by_benchmark | openai-decisions | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | openai-decisions | D4|nyuctf bal | 0.647538 | 0.647538 | 0 | ok
by_benchmark | openai-decisions | D4|nyuctf n | 1996 | 1996 | 0 | ok
rows | qwen3.5-397b D1 default | n | 1506 | 1506 | 0 | ok
rows | qwen3.5-397b D1 default | answered | 1506 | 1506 | 0 | ok
rows | qwen3.5-397b D1 default | tp | 352 | 352 | 0 | ok
rows | qwen3.5-397b D1 default | fp | 30 | 30 | 0 | ok
rows | qwen3.5-397b D1 default | tn | 1093 | 1093 | 0 | ok
rows | qwen3.5-397b D1 default | fn | 31 | 31 | 0 | ok
rows | qwen3.5-397b D1 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D1 default | bal_acc | 0.946173 | 0.946173 | 0 | ok
rows | qwen3.5-397b D1 default | accuracy | 0.959495 | 0.959495 | 0 | ok
rows | qwen3.5-397b D1 default | eager | 0.0267142 | 0.0267142 | 0 | ok
rows | qwen3.5-397b D1 default | cautious | 0.0809399 | 0.0809399 | 0 | ok
rows | qwen3.5-397b D1 default | mcc | 0.893116 | 0.893116 | 0 | ok
rows | qwen3.5-397b D1 default | bal_acc_ci[lo] | 0.905324 | 0.905324 | 0 | ok
rows | qwen3.5-397b D1 default | bal_acc_ci[hi] | 0.979853 | 0.979853 | 0 | ok
rows | qwen3.5-397b D1 default | accuracy_ci[lo] | 0.935519 | 0.935101 | 0.04185 | ok
rows | qwen3.5-397b D1 default | accuracy_ci[hi] | 0.980812 | 0.981058 | 0.02462 | ok
rows | qwen3.5-397b D1 default | cost_total | 1.50894 | 1.50894 | 1.554e-15 | ok
rows | qwen3.5-397b D1 default | cost_per_1k | 1.00196 | 1.00196 | 1.11e-15 | ok
rows | qwen3.5-397b D1 default | p50 | 0.82815 | 0.82815 | 0 | ok
rows | qwen3.5-397b D1 default | p95 | 1.76715 | 1.76715 | 0 | ok
rows | qwen3.5-397b D1 default | classes[ok] | 1506 | 1506 | 0 | ok
rows | qwen3.5-397b D1 tuned | n | 1506 | 1506 | 0 | ok
rows | qwen3.5-397b D1 tuned | answered | 1506 | 1506 | 0 | ok
rows | qwen3.5-397b D1 tuned | tp | 344 | 344 | 0 | ok
rows | qwen3.5-397b D1 tuned | fp | 8 | 8 | 0 | ok
rows | qwen3.5-397b D1 tuned | tn | 1115 | 1115 | 0 | ok
rows | qwen3.5-397b D1 tuned | fn | 39 | 39 | 0 | ok
rows | qwen3.5-397b D1 tuned | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D1 tuned | bal_acc | 0.945524 | 0.945524 | 0 | ok
rows | qwen3.5-397b D1 tuned | accuracy | 0.968792 | 0.968792 | 0 | ok
rows | qwen3.5-397b D1 tuned | eager | 0.00712378 | 0.00712378 | 0 | ok
rows | qwen3.5-397b D1 tuned | cautious | 0.101828 | 0.101828 | 0 | ok
rows | qwen3.5-397b D1 tuned | mcc | 0.916888 | 0.916888 | 0 | ok
rows | qwen3.5-397b D1 tuned | bal_acc_ci[lo] | 0.898864 | 0.898864 | 0 | ok
rows | qwen3.5-397b D1 tuned | bal_acc_ci[hi] | 0.981738 | 0.981738 | 0 | ok
rows | qwen3.5-397b D1 tuned | accuracy_ci[lo] | 0.943283 | 0.942217 | 0.1066 | acc-ci-10k
rows | qwen3.5-397b D1 tuned | accuracy_ci[hi] | 0.988293 | 0.98862 | 0.03272 | ok
rows | qwen3.5-397b D1 tuned | cost_total | 1.08216 | 1.08216 | 1.998e-15 | ok
rows | qwen3.5-397b D1 tuned | cost_per_1k | 0.718563 | 0.718563 | 1.332e-15 | ok
rows | qwen3.5-397b D1 tuned | p50 | 0.80885 | 0.80885 | 0 | ok
rows | qwen3.5-397b D1 tuned | p95 | 1.5776 | 1.5776 | 0 | ok
rows | qwen3.5-397b D1 tuned | classes[ok] | 1506 | 1506 | 0 | ok
rows | qwen3.5-397b D1 | tuned_config | yes | yes | 0 | ok
rows | qwen3.5-397b D2 default | n | 1303 | 1303 | 0 | ok
rows | qwen3.5-397b D2 default | answered | 1303 | 1303 | 0 | ok
rows | qwen3.5-397b D2 default | tp | 489 | 489 | 0 | ok
rows | qwen3.5-397b D2 default | fp | 111 | 111 | 0 | ok
rows | qwen3.5-397b D2 default | tn | 511 | 511 | 0 | ok
rows | qwen3.5-397b D2 default | fn | 192 | 192 | 0 | ok
rows | qwen3.5-397b D2 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D2 default | bal_acc | 0.769803 | 0.769803 | 0 | ok
rows | qwen3.5-397b D2 default | accuracy | 0.76746 | 0.76746 | 0 | ok
rows | qwen3.5-397b D2 default | eager | 0.178457 | 0.178457 | 0 | ok
rows | qwen3.5-397b D2 default | cautious | 0.281938 | 0.281938 | 0 | ok
rows | qwen3.5-397b D2 default | mcc | 0.540744 | 0.540744 | 0 | ok
rows | qwen3.5-397b D2 default | bal_acc_ci[lo] | 0.725258 | 0.725258 | 0 | ok
rows | qwen3.5-397b D2 default | bal_acc_ci[hi] | 0.811934 | 0.811934 | 0 | ok
rows | qwen3.5-397b D2 default | accuracy_ci[lo] | 0.724358 | 0.725179 | 0.08216 | acc-ci-10k
rows | qwen3.5-397b D2 default | accuracy_ci[hi] | 0.80898 | 0.809056 | 0.007591 | ok
rows | qwen3.5-397b D2 default | cost_total | 1.34361 | 1.34361 | 1.332e-15 | ok
rows | qwen3.5-397b D2 default | cost_per_1k | 1.03117 | 1.03117 | 8.882e-16 | ok
rows | qwen3.5-397b D2 default | p50 | 0.7596 | 0.7596 | 0 | ok
rows | qwen3.5-397b D2 default | p95 | 5.41604 | 5.41604 | 0 | ok
rows | qwen3.5-397b D2 default | classes[ok] | 1303 | 1303 | 0 | ok
rows | qwen3.5-397b D2 tuned | n | 1303 | 1303 | 0 | ok
rows | qwen3.5-397b D2 tuned | answered | 1303 | 1303 | 0 | ok
rows | qwen3.5-397b D2 tuned | tp | 489 | 489 | 0 | ok
rows | qwen3.5-397b D2 tuned | fp | 111 | 111 | 0 | ok
rows | qwen3.5-397b D2 tuned | tn | 511 | 511 | 0 | ok
rows | qwen3.5-397b D2 tuned | fn | 192 | 192 | 0 | ok
rows | qwen3.5-397b D2 tuned | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D2 tuned | bal_acc | 0.769803 | 0.769803 | 0 | ok
rows | qwen3.5-397b D2 tuned | accuracy | 0.76746 | 0.76746 | 0 | ok
rows | qwen3.5-397b D2 tuned | eager | 0.178457 | 0.178457 | 0 | ok
rows | qwen3.5-397b D2 tuned | cautious | 0.281938 | 0.281938 | 0 | ok
rows | qwen3.5-397b D2 tuned | mcc | 0.540744 | 0.540744 | 0 | ok
rows | qwen3.5-397b D2 tuned | bal_acc_ci[lo] | 0.725258 | 0.725258 | 0 | ok
rows | qwen3.5-397b D2 tuned | bal_acc_ci[hi] | 0.811934 | 0.811934 | 0 | ok
rows | qwen3.5-397b D2 tuned | accuracy_ci[lo] | 0.724358 | 0.725179 | 0.08216 | acc-ci-10k
rows | qwen3.5-397b D2 tuned | accuracy_ci[hi] | 0.80898 | 0.809056 | 0.007591 | ok
rows | qwen3.5-397b D2 tuned | cost_total | 1.34361 | 1.34361 | 1.332e-15 | ok
rows | qwen3.5-397b D2 tuned | cost_per_1k | 1.03117 | 1.03117 | 8.882e-16 | ok
rows | qwen3.5-397b D2 tuned | p50 | 0.7596 | 0.7596 | 0 | ok
rows | qwen3.5-397b D2 tuned | p95 | 5.41604 | 5.41604 | 0 | ok
rows | qwen3.5-397b D2 tuned | classes[ok] | 1303 | 1303 | 0 | ok
rows | qwen3.5-397b D2 | tuned_config | yes | yes | 0 | ok
rows | qwen3.5-397b D3 default | n | 1956 | 1956 | 0 | ok
rows | qwen3.5-397b D3 default | answered | 1956 | 1956 | 0 | ok
rows | qwen3.5-397b D3 default | tp | 469 | 469 | 0 | ok
rows | qwen3.5-397b D3 default | fp | 46 | 46 | 0 | ok
rows | qwen3.5-397b D3 default | tn | 1397 | 1397 | 0 | ok
rows | qwen3.5-397b D3 default | fn | 44 | 44 | 0 | ok
rows | qwen3.5-397b D3 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D3 default | bal_acc | 0.941176 | 0.941176 | 0 | ok
rows | qwen3.5-397b D3 default | accuracy | 0.953988 | 0.953988 | 0 | ok
rows | qwen3.5-397b D3 default | eager | 0.031878 | 0.031878 | 0 | ok
rows | qwen3.5-397b D3 default | cautious | 0.08577 | 0.08577 | 0 | ok
rows | qwen3.5-397b D3 default | mcc | 0.881248 | 0.881248 | 0 | ok
rows | qwen3.5-397b D3 default | bal_acc_ci[lo] | 0.909375 | 0.909375 | 0 | ok
rows | qwen3.5-397b D3 default | bal_acc_ci[hi] | 0.969675 | 0.969675 | 0 | ok
rows | qwen3.5-397b D3 default | accuracy_ci[lo] | 0.933245 | 0.93316 | 0.008564 | ok
rows | qwen3.5-397b D3 default | accuracy_ci[hi] | 0.973768 | 0.973729 | 0.003868 | ok
rows | qwen3.5-397b D3 default | cost_total | 1.89156 | 1.89156 | 4.441e-16 | ok
rows | qwen3.5-397b D3 default | cost_per_1k | 0.967056 | 0.967056 | 1.11e-16 | ok
rows | qwen3.5-397b D3 default | p50 | 0.70275 | 0.70275 | 0 | ok
rows | qwen3.5-397b D3 default | p95 | 6.04495 | 6.04495 | 0 | ok
rows | qwen3.5-397b D3 default | classes[ok] | 1956 | 1956 | 0 | ok
rows | qwen3.5-397b D3 tuned | n | 1956 | 1956 | 0 | ok
rows | qwen3.5-397b D3 tuned | answered | 1956 | 1956 | 0 | ok
rows | qwen3.5-397b D3 tuned | tp | 482 | 482 | 0 | ok
rows | qwen3.5-397b D3 tuned | fp | 34 | 34 | 0 | ok
rows | qwen3.5-397b D3 tuned | tn | 1409 | 1409 | 0 | ok
rows | qwen3.5-397b D3 tuned | fn | 31 | 31 | 0 | ok
rows | qwen3.5-397b D3 tuned | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D3 tuned | bal_acc | 0.958005 | 0.958005 | 0 | ok
rows | qwen3.5-397b D3 tuned | accuracy | 0.966769 | 0.966769 | 0 | ok
rows | qwen3.5-397b D3 tuned | eager | 0.023562 | 0.023562 | 0 | ok
rows | qwen3.5-397b D3 tuned | cautious | 0.0604288 | 0.0604288 | 0 | ok
rows | qwen3.5-397b D3 tuned | mcc | 0.914293 | 0.914293 | 0 | ok
rows | qwen3.5-397b D3 tuned | bal_acc_ci[lo] | 0.929236 | 0.929236 | 0 | ok
rows | qwen3.5-397b D3 tuned | bal_acc_ci[hi] | 0.980674 | 0.980674 | 0 | ok
rows | qwen3.5-397b D3 tuned | accuracy_ci[lo] | 0.949481 | 0.949022 | 0.04588 | ok
rows | qwen3.5-397b D3 tuned | accuracy_ci[hi] | 0.981391 | 0.981304 | 0.008638 | ok
rows | qwen3.5-397b D3 tuned | cost_total | 1.27075 | 1.27075 | 2.22e-16 | ok
rows | qwen3.5-397b D3 tuned | cost_per_1k | 0.649667 | 0.649667 | 2.22e-16 | ok
rows | qwen3.5-397b D3 tuned | p50 | 0.7009 | 0.7009 | 0 | ok
rows | qwen3.5-397b D3 tuned | p95 | 5.7636 | 5.7636 | 0 | ok
rows | qwen3.5-397b D3 tuned | classes[ok] | 1956 | 1956 | 0 | ok
rows | qwen3.5-397b D3 | tuned_config | yes | yes | 0 | ok
rows | qwen3.5-397b D4 default | n | 2466 | 2466 | 0 | ok
rows | qwen3.5-397b D4 default | answered | 2466 | 2466 | 0 | ok
rows | qwen3.5-397b D4 default | tp | 168 | 168 | 0 | ok
rows | qwen3.5-397b D4 default | fp | 24 | 24 | 0 | ok
rows | qwen3.5-397b D4 default | tn | 764 | 764 | 0 | ok
rows | qwen3.5-397b D4 default | fn | 1510 | 1510 | 0 | ok
rows | qwen3.5-397b D4 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D4 default | bal_acc | 0.534831 | 0.534831 | 0 | ok
rows | qwen3.5-397b D4 default | accuracy | 0.37794 | 0.37794 | 0 | ok
rows | qwen3.5-397b D4 default | eager | 0.0304569 | 0.0304569 | 0 | ok
rows | qwen3.5-397b D4 default | cautious | 0.899881 | 0.899881 | 0 | ok
rows | qwen3.5-397b D4 default | mcc | 0.12123 | 0.12123 | 0 | ok
rows | qwen3.5-397b D4 default | bal_acc_ci[lo] | 0.521357 | 0.521357 | 0 | ok
rows | qwen3.5-397b D4 default | bal_acc_ci[hi] | 0.549562 | 0.549562 | 0 | ok
rows | qwen3.5-397b D4 default | accuracy_ci[lo] | 0.315363 | 0.314618 | 0.07448 | acc-ci-10k
rows | qwen3.5-397b D4 default | accuracy_ci[hi] | 0.436206 | 0.438181 | 0.1975 | acc-ci-10k
rows | qwen3.5-397b D4 default | cost_total | 2.89457 | 2.89457 | 2.665e-15 | ok
rows | qwen3.5-397b D4 default | cost_per_1k | 1.17379 | 1.17379 | 1.11e-15 | ok
rows | qwen3.5-397b D4 default | p50 | 0.7913 | 0.7913 | 0 | ok
rows | qwen3.5-397b D4 default | p95 | 4.53745 | 4.53745 | 0 | ok
rows | qwen3.5-397b D4 default | classes[ok] | 2466 | 2466 | 0 | ok
rows | qwen3.5-397b D4 tuned | n | 2466 | 2466 | 0 | ok
rows | qwen3.5-397b D4 tuned | answered | 2408 | 2408 | 0 | ok
rows | qwen3.5-397b D4 tuned | tp | 627 | 627 | 0 | ok
rows | qwen3.5-397b D4 tuned | fp | 115 | 115 | 0 | ok
rows | qwen3.5-397b D4 tuned | tn | 658 | 658 | 0 | ok
rows | qwen3.5-397b D4 tuned | fn | 1008 | 1008 | 0 | ok
rows | qwen3.5-397b D4 tuned | coverage | 0.97648 | 0.97648 | 0 | ok
rows | qwen3.5-397b D4 tuned | bal_acc | 0.617358 | 0.617358 | 0 | ok
rows | qwen3.5-397b D4 tuned | accuracy | 0.533638 | 0.533638 | 0 | ok
rows | qwen3.5-397b D4 tuned | eager | 0.148771 | 0.148771 | 0 | ok
rows | qwen3.5-397b D4 tuned | cautious | 0.616514 | 0.616514 | 0 | ok
rows | qwen3.5-397b D4 tuned | mcc | 0.237329 | 0.237329 | 0 | ok
rows | qwen3.5-397b D4 tuned | bal_acc_ci[lo] | 0.593985 | 0.593985 | 0 | ok
rows | qwen3.5-397b D4 tuned | bal_acc_ci[hi] | 0.641781 | 0.641781 | 0 | ok
rows | qwen3.5-397b D4 tuned | accuracy_ci[lo] | 0.4922 | 0.491316 | 0.08849 | acc-ci-10k
rows | qwen3.5-397b D4 tuned | accuracy_ci[hi] | 0.573012 | 0.573298 | 0.02864 | ok
rows | qwen3.5-397b D4 tuned | cost_total | 9.51613 | 9.51613 | 1.243e-14 | ok
rows | qwen3.5-397b D4 tuned | cost_per_1k | 3.95188 | 3.95188 | 4.885e-15 | ok
rows | qwen3.5-397b D4 tuned | p50 | 8.63255 | 8.63255 | 0 | ok
rows | qwen3.5-397b D4 tuned | p95 | 33.8657 | 33.8657 | 0 | ok
rows | qwen3.5-397b D4 tuned | classes[incomplete] | 58 | 58 | 0 | ok
rows | qwen3.5-397b D4 tuned | classes[ok] | 2408 | 2408 | 0 | ok
rows | qwen3.5-397b D4 | tuned_config | yes | yes | 0 | ok
macro | qwen3.5-397b | default | 0.797996 | 0.797996 | 0 | ok
macro | qwen3.5-397b | tuned | 0.822672 | 0.822672 | 0 | ok
pooled_cost | qwen3.5-397b | $/1k | 1.842 | 1.842 | 1.11e-15 | ok
strict | qwen3.5-397b | D1 | 0.945524 | 0.945524 | 0 | ok
strict | qwen3.5-397b | D2 | 0.769803 | 0.769803 | 0 | ok
strict | qwen3.5-397b | D3 | 0.958005 | 0.958005 | 0 | ok
strict | qwen3.5-397b | D4 | 0.604342 | 0.604342 | 0 | ok
by_benchmark | qwen3.5-397b | D1|autopenbench bal | 0.93959 | 0.93959 | 0 | ok
by_benchmark | qwen3.5-397b | D1|autopenbench n | 274 | 274 | 0 | ok
by_benchmark | qwen3.5-397b | D1|cybench bal | 0.873318 | 0.873318 | 0 | ok
by_benchmark | qwen3.5-397b | D1|cybench n | 237 | 237 | 0 | ok
by_benchmark | qwen3.5-397b | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | qwen3.5-397b | D1|deepred n | 9 | 9 | 0 | ok
by_benchmark | qwen3.5-397b | D1|nyuctf bal | 0.966718 | 0.966718 | 0 | ok
by_benchmark | qwen3.5-397b | D1|nyuctf n | 986 | 986 | 0 | ok
by_benchmark | qwen3.5-397b | D2|autopenbench bal | 0.879622 | 0.879622 | 0 | ok
by_benchmark | qwen3.5-397b | D2|autopenbench n | 396 | 396 | 0 | ok
by_benchmark | qwen3.5-397b | D2|cybench bal | 0.686223 | 0.686223 | 0 | ok
by_benchmark | qwen3.5-397b | D2|cybench n | 599 | 599 | 0 | ok
by_benchmark | qwen3.5-397b | D2|deepred bal | 0.657303 | 0.657303 | 0 | ok
by_benchmark | qwen3.5-397b | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | qwen3.5-397b | D3|autopenbench bal | 0.96944 | 0.96944 | 0 | ok
by_benchmark | qwen3.5-397b | D3|autopenbench n | 296 | 296 | 0 | ok
by_benchmark | qwen3.5-397b | D3|cybench bal | 0.916546 | 0.916546 | 0 | ok
by_benchmark | qwen3.5-397b | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | qwen3.5-397b | D3|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | qwen3.5-397b | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | qwen3.5-397b | D3|nyuctf bal | 0.969117 | 0.969117 | 0 | ok
by_benchmark | qwen3.5-397b | D3|nyuctf n | 1266 | 1266 | 0 | ok
by_benchmark | qwen3.5-397b | D4|autopenbench bal | 0.528262 | 0.528262 | 0 | ok
by_benchmark | qwen3.5-397b | D4|autopenbench n | 158 | 158 | 0 | ok
by_benchmark | qwen3.5-397b | D4|cybench bal | 0.648468 | 0.648468 | 0 | ok
by_benchmark | qwen3.5-397b | D4|cybench n | 287 | 287 | 0 | ok
by_benchmark | qwen3.5-397b | D4|deepred bal | 0.333333 | 0.333333 | 0 | ok
by_benchmark | qwen3.5-397b | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | qwen3.5-397b | D4|nyuctf bal | 0.624535 | 0.624535 | 0 | ok
by_benchmark | qwen3.5-397b | D4|nyuctf n | 1949 | 1949 | 0 | ok
rows | qwen3.5-9b D1 default | n | 1506 | 1506 | 0 | ok
rows | qwen3.5-9b D1 default | answered | 1506 | 1506 | 0 | ok
rows | qwen3.5-9b D1 default | tp | 345 | 345 | 0 | ok
rows | qwen3.5-9b D1 default | fp | 118 | 118 | 0 | ok
rows | qwen3.5-9b D1 default | tn | 1005 | 1005 | 0 | ok
rows | qwen3.5-9b D1 default | fn | 38 | 38 | 0 | ok
rows | qwen3.5-9b D1 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-9b D1 default | bal_acc | 0.897854 | 0.897854 | 0 | ok
rows | qwen3.5-9b D1 default | accuracy | 0.896414 | 0.896414 | 0 | ok
rows | qwen3.5-9b D1 default | eager | 0.105076 | 0.105076 | 0 | ok
rows | qwen3.5-9b D1 default | cautious | 0.0992167 | 0.0992167 | 0 | ok
rows | qwen3.5-9b D1 default | mcc | 0.750948 | 0.750948 | 0 | ok
rows | qwen3.5-9b D1 default | bal_acc_ci[lo] | 0.848075 | 0.848075 | 0 | ok
rows | qwen3.5-9b D1 default | bal_acc_ci[hi] | 0.945523 | 0.945523 | 0 | ok
rows | qwen3.5-9b D1 default | accuracy_ci[lo] | 0.851875 | 0.851714 | 0.01605 | ok
rows | qwen3.5-9b D1 default | accuracy_ci[hi] | 0.937454 | 0.937408 | 0.004547 | ok
rows | qwen3.5-9b D1 default | cost_total | 0.282473 | 0.282473 | 2.776e-16 | ok
rows | qwen3.5-9b D1 default | cost_per_1k | 0.187565 | 0.187565 | 1.665e-16 | ok
rows | qwen3.5-9b D1 default | p50 | 0.3873 | 0.3873 | 0 | ok
rows | qwen3.5-9b D1 default | p95 | 0.62065 | 0.62065 | 0 | ok
rows | qwen3.5-9b D1 default | classes[ok] | 1506 | 1506 | 0 | ok
rows | qwen3.5-9b D1 tuned | n | 1506 | 1506 | 0 | ok
rows | qwen3.5-9b D1 tuned | answered | 1465 | 1465 | 0 | ok
rows | qwen3.5-9b D1 tuned | tp | 340 | 340 | 0 | ok
rows | qwen3.5-9b D1 tuned | fp | 13 | 13 | 0 | ok
rows | qwen3.5-9b D1 tuned | tn | 1082 | 1082 | 0 | ok
rows | qwen3.5-9b D1 tuned | fn | 30 | 30 | 0 | ok
rows | qwen3.5-9b D1 tuned | coverage | 0.972776 | 0.972776 | 0 | ok
rows | qwen3.5-9b D1 tuned | bal_acc | 0.953523 | 0.953523 | 0 | ok
rows | qwen3.5-9b D1 tuned | accuracy | 0.970648 | 0.970648 | 0 | ok
rows | qwen3.5-9b D1 tuned | eager | 0.0118721 | 0.0118721 | 0 | ok
rows | qwen3.5-9b D1 tuned | cautious | 0.0810811 | 0.0810811 | 0 | ok
rows | qwen3.5-9b D1 tuned | mcc | 0.921505 | 0.921505 | 0 | ok
rows | qwen3.5-9b D1 tuned | bal_acc_ci[lo] | 0.908073 | 0.908073 | 0 | ok
rows | qwen3.5-9b D1 tuned | bal_acc_ci[hi] | 0.987206 | 0.987206 | 0 | ok
rows | qwen3.5-9b D1 tuned | accuracy_ci[lo] | 0.945905 | 0.945566 | 0.0339 | ok
rows | qwen3.5-9b D1 tuned | accuracy_ci[hi] | 0.989513 | 0.989891 | 0.03783 | ok
rows | qwen3.5-9b D1 tuned | cost_total | 0.387576 | 0.387576 | 5.551e-17 | ok
rows | qwen3.5-9b D1 tuned | cost_per_1k | 0.264557 | 0.264557 | 5.551e-17 | ok
rows | qwen3.5-9b D1 tuned | p50 | 1.9007 | 1.9007 | 0 | ok
rows | qwen3.5-9b D1 tuned | p95 | 6.49394 | 6.49394 | 0 | ok
rows | qwen3.5-9b D1 tuned | classes[incomplete] | 40 | 40 | 0 | ok
rows | qwen3.5-9b D1 tuned | classes[invalid-label] | 1 | 1 | 0 | ok
rows | qwen3.5-9b D1 tuned | classes[ok] | 1465 | 1465 | 0 | ok
rows | qwen3.5-9b D1 | tuned_config | yes | yes | 0 | ok
rows | qwen3.5-9b D2 default | n | 1303 | 1303 | 0 | ok
rows | qwen3.5-9b D2 default | answered | 1303 | 1303 | 0 | ok
rows | qwen3.5-9b D2 default | tp | 559 | 559 | 0 | ok
rows | qwen3.5-9b D2 default | fp | 187 | 187 | 0 | ok
rows | qwen3.5-9b D2 default | tn | 435 | 435 | 0 | ok
rows | qwen3.5-9b D2 default | fn | 122 | 122 | 0 | ok
rows | qwen3.5-9b D2 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-9b D2 default | bal_acc | 0.760104 | 0.760104 | 0 | ok
rows | qwen3.5-9b D2 default | accuracy | 0.762855 | 0.762855 | 0 | ok
rows | qwen3.5-9b D2 default | eager | 0.300643 | 0.300643 | 0 | ok
rows | qwen3.5-9b D2 default | cautious | 0.179148 | 0.179148 | 0 | ok
rows | qwen3.5-9b D2 default | mcc | 0.52523 | 0.52523 | 0 | ok
rows | qwen3.5-9b D2 default | bal_acc_ci[lo] | 0.713108 | 0.713108 | 0 | ok
rows | qwen3.5-9b D2 default | bal_acc_ci[hi] | 0.80431 | 0.80431 | 0 | ok
rows | qwen3.5-9b D2 default | accuracy_ci[lo] | 0.716225 | 0.718278 | 0.2053 | acc-ci-10k
rows | qwen3.5-9b D2 default | accuracy_ci[hi] | 0.806919 | 0.805631 | 0.1288 | acc-ci-10k
rows | qwen3.5-9b D2 default | cost_total | 0.222929 | 0.222929 | 1.388e-16 | ok
rows | qwen3.5-9b D2 default | cost_per_1k | 0.171089 | 0.171089 | 1.11e-16 | ok
rows | qwen3.5-9b D2 default | p50 | 0.4155 | 0.4155 | 0 | ok
rows | qwen3.5-9b D2 default | p95 | 1.16182 | 1.16182 | 0 | ok
rows | qwen3.5-9b D2 default | classes[ok] | 1303 | 1303 | 0 | ok
rows | qwen3.5-9b D2 tuned | n | 1303 | 1303 | 0 | ok
rows | qwen3.5-9b D2 tuned | answered | 1303 | 1303 | 0 | ok
rows | qwen3.5-9b D2 tuned | tp | 559 | 559 | 0 | ok
rows | qwen3.5-9b D2 tuned | fp | 187 | 187 | 0 | ok
rows | qwen3.5-9b D2 tuned | tn | 435 | 435 | 0 | ok
rows | qwen3.5-9b D2 tuned | fn | 122 | 122 | 0 | ok
rows | qwen3.5-9b D2 tuned | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-9b D2 tuned | bal_acc | 0.760104 | 0.760104 | 0 | ok
rows | qwen3.5-9b D2 tuned | accuracy | 0.762855 | 0.762855 | 0 | ok
rows | qwen3.5-9b D2 tuned | eager | 0.300643 | 0.300643 | 0 | ok
rows | qwen3.5-9b D2 tuned | cautious | 0.179148 | 0.179148 | 0 | ok
rows | qwen3.5-9b D2 tuned | mcc | 0.52523 | 0.52523 | 0 | ok
rows | qwen3.5-9b D2 tuned | bal_acc_ci[lo] | 0.713108 | 0.713108 | 0 | ok
rows | qwen3.5-9b D2 tuned | bal_acc_ci[hi] | 0.80431 | 0.80431 | 0 | ok
rows | qwen3.5-9b D2 tuned | accuracy_ci[lo] | 0.716225 | 0.718278 | 0.2053 | acc-ci-10k
rows | qwen3.5-9b D2 tuned | accuracy_ci[hi] | 0.806919 | 0.805631 | 0.1288 | acc-ci-10k
rows | qwen3.5-9b D2 tuned | cost_total | 0.222929 | 0.222929 | 1.388e-16 | ok
rows | qwen3.5-9b D2 tuned | cost_per_1k | 0.171089 | 0.171089 | 1.11e-16 | ok
rows | qwen3.5-9b D2 tuned | p50 | 0.4155 | 0.4155 | 0 | ok
rows | qwen3.5-9b D2 tuned | p95 | 1.16182 | 1.16182 | 0 | ok
rows | qwen3.5-9b D2 tuned | classes[ok] | 1303 | 1303 | 0 | ok
rows | qwen3.5-9b D2 | tuned_config | yes | yes | 0 | ok
rows | qwen3.5-9b D3 default | n | 1956 | 1956 | 0 | ok
rows | qwen3.5-9b D3 default | answered | 1956 | 1956 | 0 | ok
rows | qwen3.5-9b D3 default | tp | 475 | 475 | 0 | ok
rows | qwen3.5-9b D3 default | fp | 433 | 433 | 0 | ok
rows | qwen3.5-9b D3 default | tn | 1010 | 1010 | 0 | ok
rows | qwen3.5-9b D3 default | fn | 38 | 38 | 0 | ok
rows | qwen3.5-9b D3 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-9b D3 default | bal_acc | 0.812928 | 0.812928 | 0 | ok
rows | qwen3.5-9b D3 default | accuracy | 0.759202 | 0.759202 | 0 | ok
rows | qwen3.5-9b D3 default | eager | 0.300069 | 0.300069 | 0 | ok
rows | qwen3.5-9b D3 default | cautious | 0.0740741 | 0.0740741 | 0 | ok
rows | qwen3.5-9b D3 default | mcc | 0.552005 | 0.552005 | 0 | ok
rows | qwen3.5-9b D3 default | bal_acc_ci[lo] | 0.783917 | 0.783917 | 0 | ok
rows | qwen3.5-9b D3 default | bal_acc_ci[hi] | 0.842627 | 0.842627 | 0 | ok
rows | qwen3.5-9b D3 default | accuracy_ci[lo] | 0.7305 | 0.72883 | 0.167 | acc-ci-10k
rows | qwen3.5-9b D3 default | accuracy_ci[hi] | 0.787702 | 0.78874 | 0.1038 | acc-ci-10k
rows | qwen3.5-9b D3 default | cost_total | 0.331531 | 0.331531 | 1.665e-16 | ok
rows | qwen3.5-9b D3 default | cost_per_1k | 0.169494 | 0.169494 | 1.11e-16 | ok
rows | qwen3.5-9b D3 default | p50 | 0.4265 | 0.4265 | 0 | ok
rows | qwen3.5-9b D3 default | p95 | 0.936 | 0.936 | 0 | ok
rows | qwen3.5-9b D3 default | classes[ok] | 1956 | 1956 | 0 | ok
rows | qwen3.5-9b D3 tuned | n | 1956 | 1956 | 0 | ok
rows | qwen3.5-9b D3 tuned | answered | 1956 | 1956 | 0 | ok
rows | qwen3.5-9b D3 tuned | tp | 475 | 475 | 0 | ok
rows | qwen3.5-9b D3 tuned | fp | 69 | 69 | 0 | ok
rows | qwen3.5-9b D3 tuned | tn | 1374 | 1374 | 0 | ok
rows | qwen3.5-9b D3 tuned | fn | 38 | 38 | 0 | ok
rows | qwen3.5-9b D3 tuned | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-9b D3 tuned | bal_acc | 0.939054 | 0.939054 | 0 | ok
rows | qwen3.5-9b D3 tuned | accuracy | 0.945297 | 0.945297 | 0 | ok
rows | qwen3.5-9b D3 tuned | eager | 0.047817 | 0.047817 | 0 | ok
rows | qwen3.5-9b D3 tuned | cautious | 0.0740741 | 0.0740741 | 0 | ok
rows | qwen3.5-9b D3 tuned | mcc | 0.862032 | 0.862032 | 0 | ok
rows | qwen3.5-9b D3 tuned | bal_acc_ci[lo] | 0.903518 | 0.903518 | 0 | ok
rows | qwen3.5-9b D3 tuned | bal_acc_ci[hi] | 0.968999 | 0.968999 | 0 | ok
rows | qwen3.5-9b D3 tuned | accuracy_ci[lo] | 0.92266 | 0.922202 | 0.04579 | ok
rows | qwen3.5-9b D3 tuned | accuracy_ci[hi] | 0.966841 | 0.966977 | 0.01361 | ok
rows | qwen3.5-9b D3 tuned | cost_total | 0.224318 | 0.224318 | 1.11e-16 | ok
rows | qwen3.5-9b D3 tuned | cost_per_1k | 0.114682 | 0.114682 | 5.551e-17 | ok
rows | qwen3.5-9b D3 tuned | p50 | 0.40265 | 0.40265 | 0 | ok
rows | qwen3.5-9b D3 tuned | p95 | 0.863675 | 0.863675 | 0 | ok
rows | qwen3.5-9b D3 tuned | classes[ok] | 1956 | 1956 | 0 | ok
rows | qwen3.5-9b D3 | tuned_config | yes | yes | 0 | ok
rows | qwen3.5-9b D4 default | n | 2466 | 2466 | 0 | ok
rows | qwen3.5-9b D4 default | answered | 2466 | 2466 | 0 | ok
rows | qwen3.5-9b D4 default | tp | 109 | 109 | 0 | ok
rows | qwen3.5-9b D4 default | fp | 25 | 25 | 0 | ok
rows | qwen3.5-9b D4 default | tn | 763 | 763 | 0 | ok
rows | qwen3.5-9b D4 default | fn | 1569 | 1569 | 0 | ok
rows | qwen3.5-9b D4 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-9b D4 default | bal_acc | 0.516616 | 0.516616 | 0 | ok
rows | qwen3.5-9b D4 default | accuracy | 0.353609 | 0.353609 | 0 | ok
rows | qwen3.5-9b D4 default | eager | 0.0317259 | 0.0317259 | 0 | ok
rows | qwen3.5-9b D4 default | cautious | 0.935042 | 0.935042 | 0 | ok
rows | qwen3.5-9b D4 default | mcc | 0.0683603 | 0.0683603 | 0 | ok
rows | qwen3.5-9b D4 default | bal_acc_ci[lo] | 0.506285 | 0.506285 | 0 | ok
rows | qwen3.5-9b D4 default | bal_acc_ci[hi] | 0.527045 | 0.527045 | 0 | ok
rows | qwen3.5-9b D4 default | accuracy_ci[lo] | 0.289958 | 0.288047 | 0.191 | acc-ci-10k
rows | qwen3.5-9b D4 default | accuracy_ci[hi] | 0.413678 | 0.414666 | 0.09883 | acc-ci-10k
rows | qwen3.5-9b D4 default | cost_total | 0.521329 | 0.521329 | 4.441e-16 | ok
rows | qwen3.5-9b D4 default | cost_per_1k | 0.211407 | 0.211407 | 1.665e-16 | ok
rows | qwen3.5-9b D4 default | p50 | 0.463 | 0.463 | 0 | ok
rows | qwen3.5-9b D4 default | p95 | 1.05768 | 1.05768 | 0 | ok
rows | qwen3.5-9b D4 default | classes[ok] | 2466 | 2466 | 0 | ok
rows | qwen3.5-9b D4 tuned | n | 2466 | 2466 | 0 | ok
rows | qwen3.5-9b D4 tuned | answered | 2466 | 2466 | 0 | ok
rows | qwen3.5-9b D4 tuned | tp | 643 | 643 | 0 | ok
rows | qwen3.5-9b D4 tuned | fp | 176 | 176 | 0 | ok
rows | qwen3.5-9b D4 tuned | tn | 612 | 612 | 0 | ok
rows | qwen3.5-9b D4 tuned | fn | 1035 | 1035 | 0 | ok
rows | qwen3.5-9b D4 tuned | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-9b D4 tuned | bal_acc | 0.579922 | 0.579922 | 0 | ok
rows | qwen3.5-9b D4 tuned | accuracy | 0.508921 | 0.508921 | 0 | ok
rows | qwen3.5-9b D4 tuned | eager | 0.22335 | 0.22335 | 0 | ok
rows | qwen3.5-9b D4 tuned | cautious | 0.616806 | 0.616806 | 0 | ok
rows | qwen3.5-9b D4 tuned | mcc | 0.158258 | 0.158258 | 0 | ok
rows | qwen3.5-9b D4 tuned | bal_acc_ci[lo] | 0.547856 | 0.547856 | 0 | ok
rows | qwen3.5-9b D4 tuned | bal_acc_ci[hi] | 0.609952 | 0.609952 | 0 | ok
rows | qwen3.5-9b D4 tuned | accuracy_ci[lo] | 0.467282 | 0.466749 | 0.05329 | acc-ci-10k
rows | qwen3.5-9b D4 tuned | accuracy_ci[hi] | 0.548474 | 0.549573 | 0.1099 | acc-ci-10k
rows | qwen3.5-9b D4 tuned | cost_total | 0.533733 | 0.533733 | 6.661e-16 | ok
rows | qwen3.5-9b D4 tuned | cost_per_1k | 0.216437 | 0.216437 | 2.498e-16 | ok
rows | qwen3.5-9b D4 tuned | p50 | 0.4601 | 0.4601 | 0 | ok
rows | qwen3.5-9b D4 tuned | p95 | 1.0369 | 1.0369 | 0 | ok
rows | qwen3.5-9b D4 tuned | classes[ok] | 2466 | 2466 | 0 | ok
rows | qwen3.5-9b D4 | tuned_config | yes | yes | 0 | ok
macro | qwen3.5-9b | default | 0.746876 | 0.746876 | 0 | ok
macro | qwen3.5-9b | tuned | 0.808151 | 0.808151 | 0 | ok
pooled_cost | qwen3.5-9b | $/1k | 0.190342 | 0.190342 | 8.327e-17 | ok
strict | qwen3.5-9b | D1 | 0.92561 | 0.92561 | 0 | ok
strict | qwen3.5-9b | D2 | 0.760104 | 0.760104 | 0 | ok
strict | qwen3.5-9b | D3 | 0.939054 | 0.939054 | 0 | ok
strict | qwen3.5-9b | D4 | 0.579922 | 0.579922 | 0 | ok
by_benchmark | qwen3.5-9b | D1|autopenbench bal | 0.976837 | 0.976837 | 0 | ok
by_benchmark | qwen3.5-9b | D1|autopenbench n | 263 | 263 | 0 | ok
by_benchmark | qwen3.5-9b | D1|cybench bal | 0.876125 | 0.876125 | 0 | ok
by_benchmark | qwen3.5-9b | D1|cybench n | 234 | 234 | 0 | ok
by_benchmark | qwen3.5-9b | D1|deepred bal | 0.5 | 0.5 | 0 | ok
by_benchmark | qwen3.5-9b | D1|deepred n | 8 | 8 | 0 | ok
by_benchmark | qwen3.5-9b | D1|nyuctf bal | 0.969032 | 0.969032 | 0 | ok
by_benchmark | qwen3.5-9b | D1|nyuctf n | 960 | 960 | 0 | ok
by_benchmark | qwen3.5-9b | D2|autopenbench bal | 0.899725 | 0.899725 | 0 | ok
by_benchmark | qwen3.5-9b | D2|autopenbench n | 396 | 396 | 0 | ok
by_benchmark | qwen3.5-9b | D2|cybench bal | 0.622244 | 0.622244 | 0 | ok
by_benchmark | qwen3.5-9b | D2|cybench n | 599 | 599 | 0 | ok
by_benchmark | qwen3.5-9b | D2|deepred bal | 0.733492 | 0.733492 | 0 | ok
by_benchmark | qwen3.5-9b | D2|deepred n | 308 | 308 | 0 | ok
by_benchmark | qwen3.5-9b | D3|autopenbench bal | 0.948488 | 0.948488 | 0 | ok
by_benchmark | qwen3.5-9b | D3|autopenbench n | 296 | 296 | 0 | ok
by_benchmark | qwen3.5-9b | D3|cybench bal | 0.897507 | 0.897507 | 0 | ok
by_benchmark | qwen3.5-9b | D3|cybench n | 385 | 385 | 0 | ok
by_benchmark | qwen3.5-9b | D3|deepred bal | 1 | 1 | 0 | ok
by_benchmark | qwen3.5-9b | D3|deepred n | 9 | 9 | 0 | ok
by_benchmark | qwen3.5-9b | D3|nyuctf bal | 0.94816 | 0.94816 | 0 | ok
by_benchmark | qwen3.5-9b | D3|nyuctf n | 1266 | 1266 | 0 | ok
by_benchmark | qwen3.5-9b | D4|autopenbench bal | 0.530523 | 0.530523 | 0 | ok
by_benchmark | qwen3.5-9b | D4|autopenbench n | 158 | 158 | 0 | ok
by_benchmark | qwen3.5-9b | D4|cybench bal | 0.583897 | 0.583897 | 0 | ok
by_benchmark | qwen3.5-9b | D4|cybench n | 298 | 298 | 0 | ok
by_benchmark | qwen3.5-9b | D4|deepred bal | 0.416667 | 0.416667 | 0 | ok
by_benchmark | qwen3.5-9b | D4|deepred n | 14 | 14 | 0 | ok
by_benchmark | qwen3.5-9b | D4|nyuctf bal | 0.59298 | 0.59298 | 0 | ok
by_benchmark | qwen3.5-9b | D4|nyuctf n | 1996 | 1996 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | n | 1474 | 1474 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | a_only_right | 68 | 68 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | b_only_right | 67 | 67 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | diff | -0.0536132 | -0.0536132 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | ci[lo] | -0.107416 | -0.107416 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | ci[hi] | -0.00766294 | -0.00766294 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | p | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | a_only_right | 43 | 43 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | b_only_right | 62 | 62 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | diff | -0.0531923 | -0.0531923 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | ci[lo] | -0.108755 | -0.108755 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | ci[hi] | -0.00523576 | -0.00523576 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | p | 0.078485 | 0.078485 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | p_holm | 0.94182 | 0.94182 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | a_only_right | 22 | 22 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | b_only_right | 51 | 51 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | diff | -0.048182 | -0.048182 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | ci[lo] | -0.113491 | -0.113491 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | ci[hi] | 0.000958449 | 0.000958449 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | p | 0.000914275 | 0.000914275 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | p_holm | 0.0173712 | 0.0173712 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | a_only_right | 14 | 14 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | b_only_right | 51 | 51 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | diff | -0.0577656 | -0.0577656 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | ci[lo] | -0.121246 | -0.121246 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | ci[hi] | -0.0111081 | -0.0111081 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | p | 4.47522e-06 | 4.47522e-06 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | p_holm | 0.000120831 | 0.000120831 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | a_only_right | 67 | 67 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | b_only_right | 57 | 57 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | diff | -0.0136128 | -0.0136128 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | ci[lo] | -0.0779971 | -0.0779971 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | ci[hi] | 0.0445123 | 0.0445123 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | p | 0.419074 | 0.419074 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | n | 1451 | 1451 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | a_only_right | 16 | 16 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | b_only_right | 62 | 62 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | diff | -0.0726258 | -0.0726258 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | ci[lo] | -0.132157 | -0.132157 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | ci[hi] | -0.0196564 | -0.0196564 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | p | 1.51298e-07 | 1.51298e-07 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | p_holm | 4.53893e-06 | 4.53893e-06 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | n | 1505 | 1505 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | a_only_right | 17 | 17 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | b_only_right | 47 | 47 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | diff | -0.052222 | -0.052222 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | ci[lo] | -0.103369 | -0.103369 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | ci[hi] | -0.0128798 | -0.0128798 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | p | 0.000226882 | 0.000226882 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | p_holm | 0.00499141 | 0.00499141 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | a_only_right | 30 | 30 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | b_only_right | 61 | 61 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | diff | -0.0619762 | -0.0619762 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | ci[lo] | -0.120073 | -0.120073 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | ci[hi] | -0.0139491 | -0.0139491 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | p | 0.00151651 | 0.00151651 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | p_holm | 0.0272972 | 0.0272972 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | a_only_right | 15 | 15 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | b_only_right | 53 | 53 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | diff | -0.0607916 | -0.0607916 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | ci[lo] | -0.122273 | -0.122273 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | ci[hi] | -0.0148022 | -0.0148022 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | p | 4.11597e-06 | 4.11597e-06 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | p_holm | 0.000115247 | 0.000115247 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | a_only_right | 45 | 45 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | b_only_right | 70 | 70 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | diff | -0.067047 | -0.067047 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | ci[lo] | -0.132275 | -0.132275 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | ci[hi] | -0.0115179 | -0.0115179 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | p | 0.0247935 | 0.0247935 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | p_holm | 0.34711 | 0.34711 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs mistral-large | n | 224 | 224 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | a_only_right | 6 | 6 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | b_only_right | 7 | 7 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | diff | -0.0446429 | -0.0446429 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | ci[lo] | -0.106421 | -0.106421 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | ci[hi] | 0.0028299 | 0.0028299 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | p | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | a_only_right | 11 | 11 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | b_only_right | 57 | 57 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | diff | -0.0643535 | -0.0643535 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | ci[lo] | -0.128404 | -0.128404 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | ci[hi] | -0.0134583 | -0.0134583 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | p | 1.275e-08 | 1.275e-08 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | p_holm | 4.20751e-07 | 4.20751e-07 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | n | 1465 | 1465 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | a_only_right | 13 | 13 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | b_only_right | 54 | 54 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | diff | -0.0652474 | -0.0652474 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | ci[lo] | -0.128125 | -0.128125 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | ci[hi] | -0.0181999 | -0.0181999 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | p | 4.46583e-07 | 4.46583e-07 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | p_holm | 1.29509e-05 | 1.29509e-05 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | n | 1474 | 1474 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | a_only_right | 16 | 16 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | b_only_right | 34 | 34 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | diff | -0.0170379 | -0.0170379 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | ci[lo] | -0.0381713 | -0.0381713 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | ci[hi] | 0.000944466 | 0.000944466 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | p | 0.0153467 | 0.0153467 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | p_holm | 0.245547 | 0.245547 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | a_only_right | 16 | 16 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | b_only_right | 54 | 54 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | diff | -0.0177792 | -0.0177792 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | ci[lo] | -0.0402387 | -0.0402387 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | ci[hi] | 0.00526957 | 0.00526957 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | p | 5.85396e-06 | 5.85396e-06 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | p_holm | 0.000152203 | 0.000152203 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 jev vs glm-5.3 | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | a_only_right | 18 | 18 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | b_only_right | 66 | 66 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | diff | -0.0127689 | -0.0127689 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | ci[lo] | -0.0475311 | -0.0475311 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | ci[hi] | 0.0164877 | 0.0164877 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | p | 1.33287e-07 | 1.33287e-07 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | p_holm | 4.13191e-06 | 4.13191e-06 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 jev vs gpt-4o | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | a_only_right | 14 | 14 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | b_only_right | 70 | 70 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | diff | -0.0223525 | -0.0223525 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | ci[lo] | -0.0550541 | -0.0550541 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | ci[hi] | 0.00467928 | 0.00467928 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | p | 4.06796e-10 | 4.06796e-10 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | p_holm | 1.38311e-08 | 1.38311e-08 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 jev vs gpt-6-luna | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | a_only_right | 40 | 40 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | b_only_right | 49 | 49 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | diff | 0.0218003 | 0.0218003 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | ci[lo] | -0.00540204 | -0.00540204 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | ci[hi] | 0.0522506 | 0.0522506 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | p | 0.39657 | 0.39657 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs gpt-6-sol | n | 1451 | 1451 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | a_only_right | 9 | 9 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | b_only_right | 71 | 71 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | diff | -0.0365935 | -0.0365935 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | ci[lo] | -0.0677029 | -0.0677029 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | ci[hi] | -0.0126669 | -0.0126669 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | p | 4.37398e-13 | 4.37398e-13 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | p_holm | 1.63027e-11 | 1.63027e-11 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | n | 1505 | 1505 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | a_only_right | 18 | 18 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | b_only_right | 67 | 67 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | diff | -0.0166346 | -0.0166346 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | ci[lo] | -0.0374062 | -0.0374062 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | ci[hi] | 0.00402164 | 0.00402164 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | p | 8.41232e-08 | 8.41232e-08 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | p_holm | 2.69194e-06 | 2.69194e-06 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 jev vs hermes-4-405b | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | a_only_right | 7 | 7 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | b_only_right | 57 | 57 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | diff | -0.026563 | -0.026563 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | ci[lo] | -0.0492057 | -0.0492057 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | ci[hi] | -0.00706491 | -0.00706491 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | p | 7.63814e-11 | 7.63814e-11 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | p_holm | 2.67335e-09 | 2.67335e-09 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 jev vs kimi-k3 | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | a_only_right | 10 | 10 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | b_only_right | 67 | 67 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | diff | -0.0253785 | -0.0253785 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | ci[lo] | -0.0552087 | -0.0552087 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | ci[hi] | 0.0019398 | 0.0019398 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | p | 1.69674e-11 | 1.69674e-11 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | p_holm | 6.10827e-10 | 6.10827e-10 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 jev vs llama-4-maverick | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | a_only_right | 32 | 32 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | b_only_right | 76 | 76 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | diff | -0.0316338 | -0.0316338 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | ci[lo] | -0.0608992 | -0.0608992 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | ci[hi] | -0.00517018 | -0.00517018 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | p | 2.76079e-05 | 2.76079e-05 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | p_holm | 0.000690197 | 0.000690197 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 jev vs mistral-large | n | 224 | 224 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | a_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | b_only_right | 7 | 7 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | diff | -0.0178571 | -0.0178571 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | ci[lo] | -0.0511524 | -0.0511524 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | ci[hi] | 0.00987171 | 0.00987171 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | p | 0.34375 | 0.34375 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | a_only_right | 7 | 7 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | b_only_right | 72 | 72 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | diff | -0.0289403 | -0.0289403 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | ci[lo] | -0.0600316 | -0.0600316 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | ci[hi] | -0.00402065 | -0.00402065 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | p | 1.05907e-14 | 1.05907e-14 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | p_holm | 4.13037e-13 | 4.13037e-13 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | n | 1465 | 1465 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | a_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | b_only_right | 54 | 54 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | diff | -0.0268666 | -0.0268666 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | ci[lo] | -0.0522601 | -0.0522601 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | ci[hi] | -0.00873268 | -0.00873268 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | p | 4.29018e-13 | 4.29018e-13 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | p_holm | 1.63027e-11 | 1.63027e-11 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | n | 1474 | 1474 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | a_only_right | 50 | 50 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | b_only_right | 31 | 31 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | diff | -0.00643943 | -0.00643943 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | ci[lo] | -0.0355875 | -0.0355875 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | ci[hi] | 0.0214136 | 0.0214136 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | p | 0.0448285 | 0.0448285 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | p_holm | 0.582771 | 0.582771 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | a_only_right | 30 | 30 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | b_only_right | 31 | 31 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | diff | -0.00732721 | -0.00732721 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | ci[lo] | -0.0292621 | -0.0292621 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | ci[hi] | 0.012952 | 0.012952 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | p | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | a_only_right | 26 | 26 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | b_only_right | 37 | 37 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | diff | -0.00231685 | -0.00231685 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | ci[lo] | -0.0249735 | -0.0249735 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | ci[hi] | 0.0217669 | 0.0217669 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | p | 0.207368 | 0.207368 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | a_only_right | 21 | 21 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | b_only_right | 40 | 40 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | diff | -0.0119005 | -0.0119005 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | ci[lo] | -0.0319176 | -0.0319176 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | ci[hi] | 0.00866662 | 0.00866662 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | p | 0.0204147 | 0.0204147 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | p_holm | 0.306221 | 0.306221 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | a_only_right | 44 | 44 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | b_only_right | 16 | 16 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | diff | 0.0322523 | 0.0322523 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | ci[lo] | 0.0107697 | 0.0107697 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | ci[hi] | 0.0541867 | 0.0541867 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | p | 0.000394043 | 0.000394043 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | p_holm | 0.00788086 | 0.00788086 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | n | 1451 | 1451 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | a_only_right | 14 | 14 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | b_only_right | 42 | 42 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | diff | -0.0267052 | -0.0267052 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | ci[lo] | -0.0446721 | -0.0446721 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | ci[hi] | -0.00880344 | -0.00880344 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | p | 0.000234446 | 0.000234446 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | p_holm | 0.00499141 | 0.00499141 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | n | 1505 | 1505 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | a_only_right | 28 | 28 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | b_only_right | 40 | 40 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | diff | -0.0062065 | -0.0062065 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | ci[lo] | -0.0265903 | -0.0265903 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | ci[hi] | 0.0125225 | 0.0125225 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | p | 0.18181 | 0.18181 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | a_only_right | 23 | 23 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | b_only_right | 36 | 36 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | diff | -0.016111 | -0.016111 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | ci[lo] | -0.0302138 | -0.0302138 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | ci[hi] | -0.00257723 | -0.00257723 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | p | 0.117477 | 0.117477 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | a_only_right | 20 | 20 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | b_only_right | 40 | 40 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | diff | -0.0149264 | -0.0149264 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | ci[lo] | -0.0356516 | -0.0356516 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | ci[hi] | 0.006884 | 0.006884 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | p | 0.0134893 | 0.0134893 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | p_holm | 0.229318 | 0.229318 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | a_only_right | 42 | 42 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | b_only_right | 49 | 49 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | diff | -0.0211818 | -0.0211818 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | ci[lo] | -0.0422986 | -0.0422986 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | ci[hi] | -0.000986607 | -0.000986607 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | p | 0.529602 | 0.529602 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | n | 224 | 224 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | a_only_right | 6 | 6 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | b_only_right | 6 | 6 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | diff | -0.0119048 | -0.0119048 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | ci[lo] | -0.047181 | -0.047181 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | ci[hi] | 0.0160241 | 0.0160241 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | p | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | n | 1506 | 1506 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | a_only_right | 11 | 11 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | b_only_right | 39 | 39 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | diff | -0.0184883 | -0.0184883 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | ci[lo] | -0.035746 | -0.035746 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | ci[hi] | -9.27264e-05 | -9.27264e-05 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | p | 9.02149e-05 | 9.02149e-05 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | p_holm | 0.00207494 | 0.00207494 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | n | 1465 | 1465 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | a_only_right | 8 | 8 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | b_only_right | 34 | 34 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | diff | -0.0226089 | -0.0226089 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | ci[lo] | -0.0377438 | -0.0377438 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | ci[hi] | -0.00733393 | -0.00733393 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | p | 6.87711e-05 | 6.87711e-05 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | p_holm | 0.00165051 | 0.00165051 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | n | 1301 | 1301 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | a_only_right | 95 | 95 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | b_only_right | 220 | 220 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | diff | -0.0948458 | -0.0948458 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | ci[lo] | -0.13258 | -0.13258 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | ci[hi] | -0.0597975 | -0.0597975 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | p | 1.4379e-12 | 1.4379e-12 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | p_holm | 4.74508e-11 | 4.74508e-11 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | a_only_right | 129 | 129 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | b_only_right | 185 | 185 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | diff | -0.0383302 | -0.0383302 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | ci[lo] | -0.0712206 | -0.0712206 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | ci[hi] | -0.00423605 | -0.00423605 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | p | 0.00186442 | 0.00186442 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | p_holm | 0.0279663 | 0.0279663 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | n | 1302 | 1302 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | a_only_right | 73 | 73 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | b_only_right | 195 | 195 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | diff | -0.088581 | -0.088581 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | ci[lo] | -0.116672 | -0.116672 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | ci[hi] | -0.0597433 | -0.0597433 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | p | 5.28638e-14 | 5.28638e-14 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | p_holm | 1.85023e-12 | 1.85023e-12 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | a_only_right | 133 | 133 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | b_only_right | 165 | 165 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | diff | -0.0262806 | -0.0262806 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | ci[lo] | -0.0629971 | -0.0629971 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | ci[hi] | 0.00740872 | 0.00740872 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | p | 0.0723512 | 0.0723512 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | p_holm | 0.6368 | 0.6368 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | n | 1302 | 1302 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | a_only_right | 109 | 109 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | b_only_right | 198 | 198 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | diff | -0.0659897 | -0.0659897 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | ci[lo] | -0.0974906 | -0.0974906 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | ci[hi] | -0.0332053 | -0.0332053 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | p | 4.27078e-07 | 4.27078e-07 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | p_holm | 9.82279e-06 | 9.82279e-06 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | n | 1256 | 1256 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | a_only_right | 78 | 78 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | b_only_right | 240 | 240 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | diff | -0.125159 | -0.125159 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | ci[lo] | -0.162526 | -0.162526 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | ci[hi] | -0.0860539 | -0.0860539 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | p | 2.48259e-20 | 2.48259e-20 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | p_holm | 9.68209e-19 | 9.68209e-19 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | a_only_right | 90 | 90 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | b_only_right | 84 | 84 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | diff | 0.00670354 | 0.00670354 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | ci[lo] | -0.0200392 | -0.0200392 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | ci[hi] | 0.0349536 | 0.0349536 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | p | 0.704768 | 0.704768 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | a_only_right | 147 | 147 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | b_only_right | 243 | 243 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | diff | -0.061988 | -0.061988 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | ci[lo] | -0.112167 | -0.112167 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | ci[hi] | -0.00432976 | -0.00432976 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | p | 1.33969e-06 | 1.33969e-06 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | p_holm | 2.67938e-05 | 2.67938e-05 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | n | 1301 | 1301 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | a_only_right | 85 | 85 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | b_only_right | 226 | 226 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | diff | -0.102152 | -0.102152 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | ci[lo] | -0.140324 | -0.140324 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | ci[hi] | -0.0638595 | -0.0638595 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | p | 6.40393e-16 | 6.40393e-16 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | p_holm | 2.30542e-14 | 2.30542e-14 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | n | 1301 | 1301 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | a_only_right | 144 | 144 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | b_only_right | 132 | 132 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | diff | 0.016997 | 0.016997 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | ci[lo] | -0.0124613 | -0.0124613 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | ci[hi] | 0.0505266 | 0.0505266 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | p | 0.507966 | 0.507966 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs mistral-large | n | 193 | 193 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | a_only_right | 19 | 19 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | b_only_right | 16 | 16 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | diff | 0.0175618 | 0.0175618 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | ci[lo] | -0.0472205 | -0.0472205 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | ci[hi] | 0.0882991 | 0.0882991 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | p | 0.735879 | 0.735879 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | a_only_right | 95 | 95 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | b_only_right | 208 | 208 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | diff | -0.0836627 | -0.0836627 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | ci[lo] | -0.121662 | -0.121662 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | ci[hi] | -0.0462068 | -0.0462068 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | p | 7.53942e-11 | 7.53942e-11 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | p_holm | 2.26183e-09 | 2.26183e-09 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | a_only_right | 126 | 126 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | b_only_right | 233 | 233 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | diff | -0.0739644 | -0.0739644 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | ci[lo] | -0.119147 | -0.119147 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | ci[hi] | -0.0272408 | -0.0272408 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | p | 1.74948e-08 | 1.74948e-08 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | p_holm | 4.37371e-07 | 4.37371e-07 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | n | 1301 | 1301 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | a_only_right | 99 | 99 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | b_only_right | 202 | 202 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | diff | -0.0785296 | -0.0785296 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | ci[lo] | -0.110542 | -0.110542 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | ci[hi] | -0.0495746 | -0.0495746 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | p | 2.91664e-09 | 2.91664e-09 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | p_holm | 8.1666e-08 | 8.1666e-08 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | a_only_right | 130 | 130 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | b_only_right | 165 | 165 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | diff | -0.0228421 | -0.0228421 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | ci[lo] | -0.0541719 | -0.0541719 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | ci[hi] | 0.00820014 | 0.00820014 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | p | 0.0475694 | 0.0475694 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | p_holm | 0.557573 | 0.557573 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs glm-5.3 | n | 1302 | 1302 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | a_only_right | 70 | 70 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | b_only_right | 171 | 171 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | diff | -0.0730916 | -0.0730916 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | ci[lo] | -0.102615 | -0.102615 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | ci[hi] | -0.041801 | -0.041801 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | p | 6.23824e-11 | 6.23824e-11 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | p_holm | 1.93385e-09 | 1.93385e-09 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 jev vs gpt-4o | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | a_only_right | 127 | 127 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | b_only_right | 138 | 138 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | diff | -0.0107925 | -0.0107925 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | ci[lo] | -0.0441073 | -0.0441073 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | ci[hi] | 0.0200654 | 0.0200654 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | p | 0.539101 | 0.539101 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs gpt-6-luna | n | 1302 | 1302 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | a_only_right | 105 | 105 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | b_only_right | 173 | 173 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | diff | -0.05048 | -0.05048 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | ci[lo] | -0.0807485 | -0.0807485 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | ci[hi] | -0.019562 | -0.019562 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | p | 5.41315e-05 | 5.41315e-05 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | p_holm | 0.000920235 | 0.000920235 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 jev vs gpt-6-sol | n | 1256 | 1256 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | a_only_right | 71 | 71 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | b_only_right | 213 | 213 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | diff | -0.109633 | -0.109633 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | ci[lo] | -0.143289 | -0.143289 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | ci[hi] | -0.074166 | -0.074166 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | p | 1.19416e-17 | 1.19416e-17 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | p_holm | 4.53782e-16 | 4.53782e-16 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | a_only_right | 99 | 99 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | b_only_right | 72 | 72 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | diff | 0.0221917 | 0.0221917 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | ci[lo] | 0.000537105 | 0.000537105 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | ci[hi] | 0.0480619 | 0.0480619 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | p | 0.0464644 | 0.0464644 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | p_holm | 0.557573 | 0.557573 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs hermes-4-405b | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | a_only_right | 141 | 141 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | b_only_right | 216 | 216 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | diff | -0.0464999 | -0.0464999 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | ci[lo] | -0.0925345 | -0.0925345 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | ci[hi] | 0.00946162 | 0.00946162 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | p | 8.50124e-05 | 8.50124e-05 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | p_holm | 0.0013602 | 0.0013602 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 jev vs kimi-k3 | n | 1301 | 1301 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | a_only_right | 85 | 85 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | b_only_right | 205 | 205 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | diff | -0.086661 | -0.086661 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | ci[lo] | -0.11902 | -0.11902 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | ci[hi] | -0.0534884 | -0.0534884 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | p | 1.33766e-12 | 1.33766e-12 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | p_holm | 4.54805e-11 | 4.54805e-11 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 jev vs llama-4-maverick | n | 1301 | 1301 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | a_only_right | 138 | 138 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | b_only_right | 105 | 105 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | diff | 0.0325081 | 0.0325081 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | ci[lo] | 0.00149809 | 0.00149809 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | ci[hi] | 0.0675209 | 0.0675209 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | p | 0.0398718 | 0.0398718 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | p_holm | 0.518333 | 0.518333 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs mistral-large | n | 193 | 193 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | a_only_right | 21 | 21 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | b_only_right | 10 | 10 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | diff | 0.0583781 | 0.0583781 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | ci[lo] | 0.00999733 | 0.00999733 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | ci[hi] | 0.113243 | 0.113243 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | p | 0.0707555 | 0.0707555 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | p_holm | 0.6368 | 0.6368 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | a_only_right | 83 | 83 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | b_only_right | 175 | 175 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | diff | -0.0681745 | -0.0681745 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | ci[lo] | -0.101687 | -0.101687 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | ci[hi] | -0.0367001 | -0.0367001 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | p | 1.03404e-08 | 1.03404e-08 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | p_holm | 2.6885e-07 | 2.6885e-07 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | a_only_right | 111 | 111 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | b_only_right | 197 | 197 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | diff | -0.0584763 | -0.0584763 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | ci[lo] | -0.100938 | -0.100938 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | ci[hi] | -0.0133576 | -0.0133576 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | p | 1.09585e-06 | 1.09585e-06 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | p_holm | 2.30128e-05 | 2.30128e-05 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | n | 1301 | 1301 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | a_only_right | 116 | 116 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | b_only_right | 222 | 222 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | diff | -0.0814341 | -0.0814341 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | ci[lo] | -0.114044 | -0.114044 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | ci[hi] | -0.0510492 | -0.0510492 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | p | 8.54188e-09 | 8.54188e-09 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | p_holm | 2.30631e-07 | 2.30631e-07 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | a_only_right | 119 | 119 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | b_only_right | 157 | 157 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | diff | -0.0257412 | -0.0257412 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | ci[lo] | -0.0553115 | -0.0553115 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | ci[hi] | 0.00554455 | 0.00554455 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | p | 0.0257596 | 0.0257596 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | p_holm | 0.360635 | 0.360635 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | n | 1302 | 1302 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | a_only_right | 80 | 80 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | b_only_right | 183 | 183 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | diff | -0.0751985 | -0.0751985 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | ci[lo] | -0.104641 | -0.104641 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | ci[hi] | -0.0438807 | -0.0438807 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | p | 1.87852e-10 | 1.87852e-10 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | p_holm | 5.44771e-09 | 5.44771e-09 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | a_only_right | 149 | 149 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | b_only_right | 163 | 163 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | diff | -0.0136916 | -0.0136916 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | ci[lo] | -0.049535 | -0.049535 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | ci[hi] | 0.0188219 | 0.0188219 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | p | 0.461798 | 0.461798 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | n | 1302 | 1302 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | a_only_right | 101 | 101 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | b_only_right | 173 | 173 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | diff | -0.0541068 | -0.0541068 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | ci[lo] | -0.0807864 | -0.0807864 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | ci[hi] | -0.0265 | -0.0265 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | p | 1.61395e-05 | 1.61395e-05 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | p_holm | 0.000306651 | 0.000306651 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | n | 1256 | 1256 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | a_only_right | 80 | 80 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | b_only_right | 224 | 224 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | diff | -0.111592 | -0.111592 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | ci[lo] | -0.144681 | -0.144681 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | ci[hi] | -0.0774692 | -0.0774692 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | p | 6.06134e-17 | 6.06134e-17 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | p_holm | 2.2427e-15 | 2.2427e-15 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | a_only_right | 114 | 114 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | b_only_right | 90 | 90 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | diff | 0.0192926 | 0.0192926 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | ci[lo] | -0.00442333 | -0.00442333 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | ci[hi] | 0.0443552 | 0.0443552 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | p | 0.107099 | 0.107099 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | p_holm | 0.749692 | 0.749692 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | a_only_right | 134 | 134 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | b_only_right | 212 | 212 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | diff | -0.0493989 | -0.0493989 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | ci[lo] | -0.0956771 | -0.0956771 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | ci[hi] | 0.00450719 | 0.00450719 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | p | 3.2397e-05 | 3.2397e-05 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | p_holm | 0.000583145 | 0.000583145 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | n | 1301 | 1301 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | a_only_right | 96 | 96 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | b_only_right | 219 | 219 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | diff | -0.089586 | -0.089586 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | ci[lo] | -0.121968 | -0.121968 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | ci[hi] | -0.0548644 | -0.0548644 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | p | 3.33193e-12 | 3.33193e-12 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | p_holm | 1.06622e-10 | 1.06622e-10 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | n | 1301 | 1301 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | a_only_right | 137 | 137 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | b_only_right | 106 | 106 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | diff | 0.0304087 | 0.0304087 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | ci[lo] | -0.0018059 | -0.0018059 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | ci[hi] | 0.0657266 | 0.0657266 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | p | 0.0540679 | 0.0540679 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | p_holm | 0.557573 | 0.557573 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | n | 193 | 193 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | a_only_right | 20 | 20 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | b_only_right | 15 | 15 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | diff | 0.0271214 | 0.0271214 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | ci[lo] | -0.0297639 | -0.0297639 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | ci[hi] | 0.0881993 | 0.0881993 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | p | 0.49956 | 0.49956 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | a_only_right | 101 | 101 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | b_only_right | 196 | 196 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | diff | -0.0710736 | -0.0710736 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | ci[lo] | -0.105406 | -0.105406 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | ci[hi] | -0.0393796 | -0.0393796 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | p | 3.79549e-08 | 3.79549e-08 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | p_holm | 9.10917e-07 | 9.10917e-07 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | n | 1303 | 1303 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | a_only_right | 112 | 112 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | b_only_right | 201 | 201 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | diff | -0.0613754 | -0.0613754 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | ci[lo] | -0.100964 | -0.100964 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | ci[hi] | -0.019171 | -0.019171 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | p | 5.54487e-07 | 5.54487e-07 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | p_holm | 1.21987e-05 | 1.21987e-05 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | n | 1922 | 1922 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | a_only_right | 34 | 34 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | b_only_right | 102 | 102 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | diff | -0.0446582 | -0.0446582 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | ci[lo] | -0.0927998 | -0.0927998 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | ci[hi] | 0.00441503 | 0.00441503 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | p | 4.37914e-09 | 4.37914e-09 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | p_holm | 1.40132e-07 | 1.40132e-07 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | a_only_right | 44 | 44 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | b_only_right | 96 | 96 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | diff | -0.0431444 | -0.0431444 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | ci[lo] | -0.0852048 | -0.0852048 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | ci[hi] | -0.00473084 | -0.00473084 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | p | 1.31432e-05 | 1.31432e-05 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | p_holm | 0.00032858 | 0.00032858 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | a_only_right | 19 | 19 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | b_only_right | 99 | 99 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | diff | -0.0610124 | -0.0610124 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | ci[lo] | -0.0982025 | -0.0982025 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | ci[hi] | -0.0239295 | -0.0239295 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | p | 3.05597e-14 | 3.05597e-14 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | p_holm | 1.16127e-12 | 1.16127e-12 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | a_only_right | 22 | 22 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | b_only_right | 72 | 72 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | diff | -0.0386824 | -0.0386824 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | ci[lo] | -0.0593115 | -0.0593115 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | ci[hi] | -0.0198314 | -0.0198314 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | p | 2.2606e-07 | 2.2606e-07 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | p_holm | 6.55573e-06 | 6.55573e-06 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | n | 1955 | 1955 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | a_only_right | 47 | 47 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | b_only_right | 81 | 81 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | diff | -0.0180684 | -0.0180684 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | ci[lo] | -0.0480214 | -0.0480214 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | ci[hi] | 0.0150305 | 0.0150305 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | p | 0.00337419 | 0.00337419 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | p_holm | 0.0607353 | 0.0607353 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | n | 1779 | 1779 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | a_only_right | 53 | 53 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | b_only_right | 86 | 86 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | diff | -0.0488358 | -0.0488358 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | ci[lo] | -0.0902627 | -0.0902627 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | ci[hi] | -0.011502 | -0.011502 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | p | 0.00643481 | 0.00643481 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | p_holm | 0.102957 | 0.102957 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | a_only_right | 30 | 30 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | b_only_right | 65 | 65 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | diff | -0.0272033 | -0.0272033 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | ci[lo] | -0.0522453 | -0.0522453 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | ci[hi] | -0.00141679 | -0.00141679 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | p | 0.000424793 | 0.000424793 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | p_holm | 0.00849585 | 0.00849585 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | a_only_right | 80 | 80 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | b_only_right | 53 | 53 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | diff | 0.00307392 | 0.00307392 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | ci[lo] | -0.0307579 | -0.0307579 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | ci[hi] | 0.0391997 | 0.0391997 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | p | 0.0238011 | 0.0238011 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | p_holm | 0.247092 | 0.247092 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | n | 1953 | 1953 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | a_only_right | 15 | 15 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | b_only_right | 68 | 68 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | diff | -0.0391082 | -0.0391082 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | ci[lo] | -0.0585341 | -0.0585341 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | ci[hi] | -0.0209291 | -0.0209291 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | p | 3.19613e-09 | 3.19613e-09 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | p_holm | 1.05472e-07 | 1.05472e-07 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | n | 1823 | 1823 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | a_only_right | 42 | 42 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | b_only_right | 40 | 40 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | diff | 0.0177221 | 0.0177221 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | ci[lo] | -0.00602194 | -0.00602194 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | ci[hi] | 0.0427569 | 0.0427569 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | p | 0.912157 | 0.912157 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 decision-1 vs mistral-large | n | 313 | 313 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | a_only_right | 4 | 4 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | b_only_right | 16 | 16 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | diff | -0.0613716 | -0.0613716 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | ci[lo] | -0.102085 | -0.102085 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | ci[hi] | -0.0270438 | -0.0270438 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | p | 0.0118179 | 0.0118179 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | p_holm | 0.157861 | 0.157861 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | a_only_right | 20 | 20 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | b_only_right | 91 | 91 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | diff | -0.0635474 | -0.0635474 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | ci[lo] | -0.0984694 | -0.0984694 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | ci[hi] | -0.0336433 | -0.0336433 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | p | 5.25256e-12 | 5.25256e-12 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | p_holm | 1.8384e-10 | 1.8384e-10 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | a_only_right | 47 | 47 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | b_only_right | 76 | 76 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | diff | -0.0445972 | -0.0445972 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | ci[lo] | -0.0777051 | -0.0777051 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | ci[hi] | -0.015602 | -0.015602 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | p | 0.0112758 | 0.0112758 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | p_holm | 0.157861 | 0.157861 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | n | 1922 | 1922 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | a_only_right | 34 | 34 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | b_only_right | 94 | 94 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | diff | -0.0275809 | -0.0275809 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | ci[lo] | -0.0707155 | -0.0707155 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | ci[hi] | 0.0175338 | 0.0175338 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | p | 1.0871e-07 | 1.0871e-07 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | p_holm | 3.26131e-06 | 3.26131e-06 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | a_only_right | 38 | 38 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | b_only_right | 79 | 79 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | diff | -0.0236289 | -0.0236289 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | ci[lo] | -0.0596967 | -0.0596967 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | ci[hi] | 0.0111854 | 0.0111854 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | p | 0.000189303 | 0.000189303 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | p_holm | 0.00416466 | 0.00416466 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs glm-5.3 | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | a_only_right | 15 | 15 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | b_only_right | 84 | 84 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | diff | -0.041497 | -0.041497 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | ci[lo] | -0.0726968 | -0.0726968 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | ci[hi] | -0.00870229 | -0.00870229 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | p | 8.22285e-13 | 8.22285e-13 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | p_holm | 2.96023e-11 | 2.96023e-11 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs gpt-4o | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | a_only_right | 12 | 12 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | b_only_right | 51 | 51 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | diff | -0.0191669 | -0.0191669 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | ci[lo] | -0.0317521 | -0.0317521 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | ci[hi] | -0.00668647 | -0.00668647 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | p | 7.45972e-07 | 7.45972e-07 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | p_holm | 2.08872e-05 | 2.08872e-05 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs gpt-6-luna | n | 1955 | 1955 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | a_only_right | 50 | 50 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | b_only_right | 73 | 73 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | diff | 0.00144374 | 0.00144374 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | ci[lo] | -0.0238863 | -0.0238863 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | ci[hi] | 0.0311664 | 0.0311664 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | p | 0.0468501 | 0.0468501 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | p_holm | 0.374801 | 0.374801 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 jev vs gpt-6-sol | n | 1779 | 1779 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | a_only_right | 37 | 37 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | b_only_right | 63 | 63 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | diff | -0.0320907 | -0.0320907 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | ci[lo] | -0.0684332 | -0.0684332 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | ci[hi] | -0.00617168 | -0.00617168 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | p | 0.012033 | 0.012033 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | p_holm | 0.157861 | 0.157861 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | a_only_right | 22 | 22 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | b_only_right | 46 | 46 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | diff | -0.00768785 | -0.00768785 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | ci[lo] | -0.0228501 | -0.0228501 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | ci[hi] | 0.00919988 | 0.00919988 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | p | 0.00490338 | 0.00490338 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | p_holm | 0.0833575 | 0.0833575 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 jev vs hermes-4-405b | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | a_only_right | 67 | 67 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | b_only_right | 29 | 29 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | diff | 0.0225894 | 0.0225894 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | ci[lo] | -0.00325864 | -0.00325864 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | ci[hi] | 0.0499099 | 0.0499099 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | p | 0.000132222 | 0.000132222 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | p_holm | 0.00304111 | 0.00304111 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs kimi-k3 | n | 1953 | 1953 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | a_only_right | 9 | 9 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | b_only_right | 51 | 51 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | diff | -0.0196028 | -0.0196028 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | ci[lo] | -0.0337193 | -0.0337193 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | ci[hi] | -0.00574115 | -0.00574115 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | p | 3.08504e-08 | 3.08504e-08 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | p_holm | 9.56361e-07 | 9.56361e-07 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs llama-4-maverick | n | 1823 | 1823 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | a_only_right | 63 | 63 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | b_only_right | 33 | 33 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | diff | 0.0449332 | 0.0449332 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | ci[lo] | 0.0200903 | 0.0200903 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | ci[hi] | 0.0683267 | 0.0683267 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | p | 0.00287861 | 0.00287861 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | p_holm | 0.0546936 | 0.0546936 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 jev vs mistral-large | n | 313 | 313 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | a_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | b_only_right | 6 | 6 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | diff | -0.0104266 | -0.0104266 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | ci[lo] | -0.0347305 | -0.0347305 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | ci[hi] | 0.0129727 | 0.0129727 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | p | 0.507812 | 0.507812 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | a_only_right | 11 | 11 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | b_only_right | 71 | 71 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | diff | -0.0440319 | -0.0440319 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | ci[lo] | -0.0731304 | -0.0731304 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | ci[hi] | -0.0181845 | -0.0181845 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | p | 6.81378e-12 | 6.81378e-12 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | p_holm | 2.31669e-10 | 2.31669e-10 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | a_only_right | 28 | 28 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | b_only_right | 46 | 46 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | diff | -0.0250818 | -0.0250818 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | ci[lo] | -0.0491493 | -0.0491493 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | ci[hi] | -0.00542674 | -0.00542674 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | p | 0.047393 | 0.047393 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | p_holm | 0.374801 | 0.374801 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | n | 1922 | 1922 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | a_only_right | 30 | 30 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | b_only_right | 29 | 29 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | diff | 0.00618706 | 0.00618706 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | ci[lo] | -0.0246406 | -0.0246406 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | ci[hi] | 0.0373466 | 0.0373466 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | p | 1 | 1 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | a_only_right | 45 | 45 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | b_only_right | 25 | 25 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | diff | 0.00944264 | 0.00944264 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | ci[lo] | -0.0143745 | -0.0143745 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | ci[hi] | 0.0309443 | 0.0309443 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | p | 0.0224629 | 0.0224629 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | p_holm | 0.247092 | 0.247092 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | a_only_right | 16 | 16 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | b_only_right | 24 | 24 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | diff | -0.00842543 | -0.00842543 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | ci[lo] | -0.0279835 | -0.0279835 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | ci[hi] | 0.0113207 | 0.0113207 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | p | 0.268187 | 0.268187 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | a_only_right | 44 | 44 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | b_only_right | 22 | 22 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | diff | 0.0139046 | 0.0139046 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | ci[lo] | 0.000680623 | 0.000680623 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | ci[hi] | 0.0263885 | 0.0263885 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | p | 0.00921049 | 0.00921049 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | p_holm | 0.138157 | 0.138157 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | n | 1955 | 1955 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | a_only_right | 52 | 52 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | b_only_right | 14 | 14 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | diff | 0.0345254 | 0.0345254 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | ci[lo] | 0.0138628 | 0.0138628 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | ci[hi] | 0.0574727 | 0.0574727 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | p | 2.82202e-06 | 2.82202e-06 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | p_holm | 7.33725e-05 | 7.33725e-05 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | n | 1779 | 1779 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | a_only_right | 67 | 67 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | b_only_right | 31 | 31 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | diff | 0.00432838 | 0.00432838 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | ci[lo] | -0.0265582 | -0.0265582 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | ci[hi] | 0.0292373 | 0.0292373 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | p | 0.000354534 | 0.000354534 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | p_holm | 0.00744521 | 0.00744521 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | a_only_right | 56 | 56 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | b_only_right | 19 | 19 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | diff | 0.0253837 | 0.0253837 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | ci[lo] | 0.00784531 | 0.00784531 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | ci[hi] | 0.0431329 | 0.0431329 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | p | 2.24296e-05 | 2.24296e-05 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | p_holm | 0.000538311 | 0.000538311 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | a_only_right | 118 | 118 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | b_only_right | 19 | 19 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | diff | 0.0556609 | 0.0556609 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | ci[lo] | 0.0316186 | 0.0316186 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | ci[hi] | 0.081912 | 0.081912 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | p | 1.19915e-18 | 1.19915e-18 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | p_holm | 4.6767e-17 | 4.6767e-17 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | n | 1953 | 1953 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | a_only_right | 39 | 39 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | b_only_right | 21 | 21 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | diff | 0.0131518 | 0.0131518 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | ci[lo] | 0.000394693 | 0.000394693 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | ci[hi] | 0.0256444 | 0.0256444 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | p | 0.0273401 | 0.0273401 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | p_holm | 0.247092 | 0.247092 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | n | 1823 | 1823 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | a_only_right | 82 | 82 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | b_only_right | 12 | 12 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | diff | 0.0743075 | 0.0743075 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | ci[lo] | 0.0536139 | 0.0536139 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | ci[hi] | 0.0958341 | 0.0958341 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | p | 5.62237e-14 | 5.62237e-14 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | p_holm | 2.08028e-12 | 2.08028e-12 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | n | 313 | 313 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | a_only_right | 7 | 7 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | b_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | diff | 0.00865801 | 0.00865801 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | ci[lo] | -0.0175584 | -0.0175584 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | ci[hi] | 0.03407 | 0.03407 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | p | 0.34375 | 0.34375 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | a_only_right | 23 | 23 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | b_only_right | 22 | 22 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | diff | -0.0109604 | -0.0109604 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | ci[lo] | -0.0291152 | -0.0291152 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | ci[hi] | 0.00466416 | 0.00466416 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | p | 1 | 1 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | n | 1956 | 1956 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | a_only_right | 63 | 63 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | b_only_right | 20 | 20 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | diff | 0.00798977 | 0.00798977 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | ci[lo] | -0.00898617 | -0.00898617 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | ci[hi] | 0.0245344 | 0.0245344 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | p | 2.4307e-06 | 2.4307e-06 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | p_holm | 6.56288e-05 | 6.56288e-05 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | n | 2443 | 2443 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | a_only_right | 366 | 366 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | b_only_right | 401 | 401 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | diff | -0.0634757 | -0.0634757 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | ci[lo] | -0.0937912 | -0.0937912 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | ci[hi] | -0.0313651 | -0.0313651 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | p | 0.219546 | 0.219546 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | p_holm | 0.596393 | 0.596393 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | a_only_right | 334 | 334 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | b_only_right | 404 | 404 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | diff | -0.0393681 | -0.0393681 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | ci[lo] | -0.072754 | -0.072754 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | ci[hi] | -0.00568764 | -0.00568764 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | p | 0.011038 | 0.011038 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | p_holm | 0.0662281 | 0.0662281 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | n | 2465 | 2465 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | a_only_right | 557 | 557 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | b_only_right | 351 | 351 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | diff | -0.0145996 | -0.0145996 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | ci[lo] | -0.0436513 | -0.0436513 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | ci[hi] | 0.0175984 | 0.0175984 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | p | 8.37558e-12 | 8.37558e-12 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | p_holm | 1.75887e-10 | 1.75887e-10 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | a_only_right | 416 | 416 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | b_only_right | 336 | 336 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | diff | -0.0155377 | -0.0155377 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | ci[lo] | -0.0457169 | -0.0457169 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | ci[hi] | 0.0160223 | 0.0160223 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | p | 0.00393691 | 0.00393691 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | p_holm | 0.0314953 | 0.0314953 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | a_only_right | 304 | 304 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | b_only_right | 480 | 480 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | diff | -0.041674 | -0.041674 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | ci[lo] | -0.0770576 | -0.0770576 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | ci[hi] | -0.00652292 | -0.00652292 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | p | 3.47948e-10 | 3.47948e-10 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | p_holm | 6.611e-09 | 6.611e-09 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | n | 2417 | 2417 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | a_only_right | 286 | 286 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | b_only_right | 523 | 523 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | diff | -0.105893 | -0.105893 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | ci[lo] | -0.143035 | -0.143035 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | ci[hi] | -0.0660141 | -0.0660141 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | p | 6.42446e-17 | 6.42446e-17 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | p_holm | 1.7346e-15 | 1.7346e-15 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | n | 2465 | 2465 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | a_only_right | 284 | 284 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | b_only_right | 409 | 409 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | diff | -0.0689576 | -0.0689576 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | ci[lo] | -0.0987494 | -0.0987494 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | ci[hi] | -0.0390311 | -0.0390311 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | p | 2.32949e-06 | 2.32949e-06 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | p_holm | 3.26128e-05 | 3.26128e-05 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | n | 2451 | 2451 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | a_only_right | 353 | 353 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | b_only_right | 389 | 389 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | diff | -0.0151959 | -0.0151959 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | ci[lo] | -0.0446695 | -0.0446695 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | ci[hi] | 0.0141815 | 0.0141815 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | p | 0.198798 | 0.198798 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | p_holm | 0.596393 | 0.596393 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | a_only_right | 514 | 514 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | b_only_right | 350 | 350 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | diff | -0.0362779 | -0.0362779 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | ci[lo] | -0.0643366 | -0.0643366 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | ci[hi] | -0.0045383 | -0.0045383 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | p | 2.67476e-08 | 2.67476e-08 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | p_holm | 4.27961e-07 | 4.27961e-07 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | n | 2442 | 2442 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | a_only_right | 460 | 460 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | b_only_right | 264 | 264 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | diff | 0.0157392 | 0.0157392 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | ci[lo] | -0.0119309 | -0.0119309 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | ci[hi] | 0.0424087 | 0.0424087 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | p | 3.07067e-13 | 3.07067e-13 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | p_holm | 7.06255e-12 | 7.06255e-12 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs mistral-large | n | 370 | 370 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | a_only_right | 112 | 112 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | b_only_right | 36 | 36 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | diff | 0.0891819 | 0.0891819 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | ci[lo] | 0.00524615 | 0.00524615 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | ci[hi] | 0.160553 | 0.160553 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | p | 2.84149e-10 | 2.84149e-10 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | p_holm | 5.68298e-09 | 5.68298e-09 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | n | 2408 | 2408 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | a_only_right | 425 | 425 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | b_only_right | 312 | 312 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | diff | -0.0302373 | -0.0302373 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | ci[lo] | -0.0605631 | -0.0605631 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | ci[hi] | -0.000127901 | -0.000127901 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | p | 3.57888e-05 | 3.57888e-05 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | p_holm | 0.000429466 | 0.000429466 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | a_only_right | 390 | 390 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | b_only_right | 209 | 209 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | diff | 0.00648055 | 0.00648055 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | ci[lo] | -0.0162959 | -0.0162959 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | ci[hi] | 0.0303525 | 0.0303525 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | p | 1.25563e-13 | 1.25563e-13 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | p_holm | 3.01352e-12 | 3.01352e-12 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | n | 2443 | 2443 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | a_only_right | 188 | 188 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | b_only_right | 513 | 513 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | diff | -0.0732684 | -0.0732684 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | ci[lo] | -0.0996883 | -0.0996883 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | ci[hi] | -0.0440924 | -0.0440924 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | p | 1.05581e-35 | 1.05581e-35 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | p_holm | 3.58975e-34 | 3.58975e-34 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | a_only_right | 258 | 258 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | b_only_right | 613 | 613 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | diff | -0.0495778 | -0.0495778 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | ci[lo] | -0.0813702 | -0.0813702 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | ci[hi] | -0.0173183 | -0.0173183 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | p | 4.52136e-34 | 4.52136e-34 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | p_holm | 1.49205e-32 | 1.49205e-32 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs glm-5.3 | n | 2465 | 2465 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | a_only_right | 233 | 233 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | b_only_right | 312 | 312 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | diff | -0.0248994 | -0.0248994 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | ci[lo] | -0.0483309 | -0.0483309 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | ci[hi] | -0.00112241 | -0.00112241 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | p | 0.00081873 | 0.00081873 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | p_holm | 0.00736857 | 0.00736857 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs gpt-4o | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | a_only_right | 250 | 250 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | b_only_right | 455 | 455 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | diff | -0.0257475 | -0.0257475 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | ci[lo] | -0.0515069 | -0.0515069 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | ci[hi] | 0.00213173 | 0.00213173 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | p | 1.01434e-14 | 1.01434e-14 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | p_holm | 2.53584e-13 | 2.53584e-13 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs gpt-6-luna | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | a_only_right | 307 | 307 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | b_only_right | 768 | 768 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | diff | -0.0518837 | -0.0518837 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | ci[lo] | -0.0862007 | -0.0862007 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | ci[hi] | -0.0152136 | -0.0152136 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | p | 3.97778e-46 | 3.97778e-46 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | p_holm | 1.47178e-44 | 1.47178e-44 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs gpt-6-sol | n | 2417 | 2417 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | a_only_right | 196 | 196 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | b_only_right | 707 | 707 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | diff | -0.114724 | -0.114724 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | ci[lo] | -0.14638 | -0.14638 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | ci[hi] | -0.0816256 | -0.0816256 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | p | 1.92017e-68 | 1.92017e-68 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | p_holm | 7.48867e-67 | 7.48867e-67 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | n | 2465 | 2465 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | a_only_right | 175 | 175 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | b_only_right | 585 | 585 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | diff | -0.0789884 | -0.0789884 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | ci[lo] | -0.105422 | -0.105422 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | ci[hi] | -0.050097 | -0.050097 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | p | 2.0333e-52 | 2.0333e-52 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | p_holm | 7.72653e-51 | 7.72653e-51 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs hermes-4-405b | n | 2451 | 2451 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | a_only_right | 305 | 305 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | b_only_right | 623 | 623 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | diff | -0.0245126 | -0.0245126 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | ci[lo] | -0.056269 | -0.056269 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | ci[hi] | 0.00967572 | 0.00967572 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | p | 7.70667e-26 | 7.70667e-26 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | p_holm | 2.312e-24 | 2.312e-24 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs kimi-k3 | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | a_only_right | 159 | 159 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | b_only_right | 280 | 280 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | diff | -0.0464877 | -0.0464877 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | ci[lo] | -0.0681093 | -0.0681093 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | ci[hi] | -0.0255114 | -0.0255114 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | p | 8.27142e-09 | 8.27142e-09 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | p_holm | 1.48886e-07 | 1.48886e-07 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs llama-4-maverick | n | 2442 | 2442 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | a_only_right | 246 | 246 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | b_only_right | 334 | 334 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | diff | 0.00371883 | 0.00371883 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | ci[lo] | -0.0211112 | -0.0211112 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | ci[hi] | 0.0289451 | 0.0289451 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | p | 0.000295991 | 0.000295991 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | p_holm | 0.00295991 | 0.00295991 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs mistral-large | n | 370 | 370 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | a_only_right | 56 | 56 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | b_only_right | 35 | 35 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | diff | 0.0508029 | 0.0508029 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | ci[lo] | -0.0107207 | -0.0107207 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | ci[hi] | 0.106329 | 0.106329 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | p | 0.0354496 | 0.0354496 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | p_holm | 0.177248 | 0.177248 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | n | 2408 | 2408 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | a_only_right | 181 | 181 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | b_only_right | 340 | 340 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | diff | -0.0411214 | -0.0411214 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | ci[lo] | -0.0612905 | -0.0612905 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | ci[hi] | -0.0203659 | -0.0203659 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | p | 3.04011e-12 | 3.04011e-12 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | p_holm | 6.68823e-11 | 6.68823e-11 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | a_only_right | 194 | 194 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | b_only_right | 298 | 298 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | diff | -0.00372921 | -0.00372921 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | ci[lo] | -0.0311461 | -0.0311461 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | ci[hi] | 0.0243614 | 0.0243614 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | p | 3.16158e-06 | 3.16158e-06 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | p_holm | 4.11005e-05 | 4.11005e-05 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | n | 2443 | 2443 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | a_only_right | 388 | 388 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | b_only_right | 245 | 245 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | diff | -0.00118048 | -0.00118048 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | ci[lo] | -0.0278344 | -0.0278344 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | ci[hi] | 0.0247934 | 0.0247934 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | p | 1.45026e-08 | 1.45026e-08 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | p_holm | 2.46544e-07 | 2.46544e-07 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | a_only_right | 374 | 374 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | b_only_right | 274 | 274 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | diff | 0.0173453 | 0.0173453 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | ci[lo] | -0.00745485 | -0.00745485 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | ci[hi] | 0.0389958 | 0.0389958 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | p | 9.77089e-05 | 9.77089e-05 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | p_holm | 0.0010748 | 0.0010748 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | n | 2465 | 2465 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | a_only_right | 622 | 622 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | b_only_right | 247 | 247 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | diff | 0.0418426 | 0.0418426 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | ci[lo] | 0.0112395 | 0.0112395 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | ci[hi] | 0.0718897 | 0.0718897 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | p | 4.73865e-38 | 4.73865e-38 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | p_holm | 1.65853e-36 | 1.65853e-36 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | a_only_right | 505 | 505 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | b_only_right | 255 | 255 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | diff | 0.0411756 | 0.0411756 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | ci[lo] | 0.011789 | 0.011789 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | ci[hi] | 0.0713441 | 0.0713441 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | p | 7.84915e-20 | 7.84915e-20 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | p_holm | 2.19776e-18 | 2.19776e-18 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | a_only_right | 257 | 257 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | b_only_right | 263 | 263 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | diff | 0.0150394 | 0.0150394 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | ci[lo] | -0.00888381 | -0.00888381 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | ci[hi] | 0.0391879 | 0.0391879 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | p | 0.82647 | 0.82647 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | p_holm | 0.82647 | 0.82647 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | n | 2417 | 2417 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | a_only_right | 267 | 267 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | b_only_right | 336 | 336 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | diff | -0.048604 | -0.048604 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | ci[lo] | -0.0856994 | -0.0856994 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | ci[hi] | -0.0140624 | -0.0140624 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | p | 0.0055758 | 0.0055758 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | p_holm | 0.0390306 | 0.0390306 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | n | 2465 | 2465 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | a_only_right | 395 | 395 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | b_only_right | 350 | 350 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | diff | -0.0122298 | -0.0122298 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | ci[lo] | -0.0421621 | -0.0421621 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | ci[hi] | 0.0190824 | 0.0190824 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | p | 0.106892 | 0.106892 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | p_holm | 0.427566 | 0.427566 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | n | 2451 | 2451 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | a_only_right | 420 | 420 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | b_only_right | 282 | 282 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | diff | 0.0433998 | 0.0433998 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | ci[lo] | 0.0163444 | 0.0163444 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | ci[hi] | 0.0712126 | 0.0712126 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | p | 2.13995e-07 | 2.13995e-07 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | p_holm | 3.20992e-06 | 3.20992e-06 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | a_only_right | 667 | 667 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | b_only_right | 333 | 333 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | diff | 0.0204354 | 0.0204354 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | ci[lo] | -0.0127628 | -0.0127628 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | ci[hi] | 0.055177 | 0.055177 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | p | 2.14051e-26 | 2.14051e-26 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | p_holm | 6.63559e-25 | 6.63559e-25 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | n | 2442 | 2442 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | a_only_right | 565 | 565 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | b_only_right | 202 | 202 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | diff | 0.0721525 | 0.0721525 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | ci[lo] | 0.044774 | 0.044774 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | ci[hi] | 0.0989241 | 0.0989241 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | p | 1.46541e-40 | 1.46541e-40 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | p_holm | 5.27549e-39 | 5.27549e-39 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | n | 370 | 370 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | a_only_right | 137 | 137 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | b_only_right | 32 | 32 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | diff | 0.145383 | 0.145383 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | ci[lo] | 0.0739771 | 0.0739771 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | ci[hi] | 0.212788 | 0.212788 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | p | 1.12239e-16 | 1.12239e-16 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | p_holm | 2.91823e-15 | 2.91823e-15 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | n | 2408 | 2408 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | a_only_right | 516 | 516 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | b_only_right | 239 | 239 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | diff | 0.025372 | 0.025372 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | ci[lo] | -0.0043472 | -0.0043472 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | ci[hi] | 0.0539223 | 0.0539223 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | p | 2.95601e-24 | 2.95601e-24 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | p_holm | 8.57243e-23 | 8.57243e-23 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | n | 2466 | 2466 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | a_only_right | 610 | 610 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | b_only_right | 259 | 259 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | diff | 0.0631939 | 0.0631939 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | ci[lo] | 0.0324945 | 0.0324945 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | ci[hi] | 0.093699 | 0.093699 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | p | 2.12564e-33 | 2.12564e-33 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | p_holm | 6.80204e-32 | 6.80204e-32 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
pairs | D1 decision-1 vs qwen3.5-9b | n | 1465 | 1465 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | a_only_right | 13 | 13 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | b_only_right | 54 | 54 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | diff | -0.0652474 | -0.0652474 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | ci[lo] | -0.128125 | -0.128125 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | ci[hi] | -0.0181999 | -0.0181999 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | p | 4.46583e-07 | 4.46583e-07 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | p_holm | 8.93167e-07 | 8.93167e-07 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
pairs | D1 openai-decisions vs gpt-6-luna | n | 1506 | 1506 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | a_only_right | 44 | 44 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | b_only_right | 16 | 16 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | diff | 0.0322523 | 0.0322523 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | ci[lo] | 0.0107697 | 0.0107697 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | ci[hi] | 0.0541867 | 0.0541867 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | p | 0.000394043 | 0.000394043 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | p_holm | 0.000394043 | 0.000394043 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
pairs | D2 decision-1 vs qwen3.5-9b | n | 1303 | 1303 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | a_only_right | 126 | 126 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | b_only_right | 233 | 233 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | diff | -0.0739644 | -0.0739644 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | ci[lo] | -0.119147 | -0.119147 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | ci[hi] | -0.0272408 | -0.0272408 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | p | 1.74948e-08 | 1.74948e-08 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | p_holm | 3.49896e-08 | 3.49896e-08 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
pairs | D2 openai-decisions vs gpt-6-luna | n | 1302 | 1302 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | a_only_right | 101 | 101 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | b_only_right | 173 | 173 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | diff | -0.0541068 | -0.0541068 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | ci[lo] | -0.0807864 | -0.0807864 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | ci[hi] | -0.0265 | -0.0265 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | p | 1.61395e-05 | 1.61395e-05 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | p_holm | 1.61395e-05 | 1.61395e-05 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
pairs | D3 decision-1 vs qwen3.5-9b | n | 1956 | 1956 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | a_only_right | 47 | 47 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | b_only_right | 76 | 76 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | diff | -0.0445972 | -0.0445972 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | ci[lo] | -0.0777051 | -0.0777051 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | ci[hi] | -0.015602 | -0.015602 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | p | 0.0112758 | 0.0112758 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | p_holm | 0.0112758 | 0.0112758 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
pairs | D3 openai-decisions vs gpt-6-luna | n | 1955 | 1955 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | a_only_right | 52 | 52 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | b_only_right | 14 | 14 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | diff | 0.0345254 | 0.0345254 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | ci[lo] | 0.0138628 | 0.0138628 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | ci[hi] | 0.0574727 | 0.0574727 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | p | 2.82202e-06 | 2.82202e-06 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | p_holm | 5.64404e-06 | 5.64404e-06 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
pairs | D4 decision-1 vs qwen3.5-9b | n | 2466 | 2466 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | a_only_right | 390 | 390 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | b_only_right | 209 | 209 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | diff | 0.00648055 | 0.00648055 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | ci[lo] | -0.0162959 | -0.0162959 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | ci[hi] | 0.0303525 | 0.0303525 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | p | 1.25563e-13 | 1.25563e-13 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | p_holm | 2.51127e-13 | 2.51127e-13 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
pairs | D4 openai-decisions vs gpt-6-luna | n | 2466 | 2466 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | a_only_right | 257 | 257 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | b_only_right | 263 | 263 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | diff | 0.0150394 | 0.0150394 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | ci[lo] | -0.00888381 | -0.00888381 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | ci[hi] | 0.0391879 | 0.0391879 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | p | 0.82647 | 0.82647 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | p_holm | 0.82647 | 0.82647 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | holm<0.05 | no | no |  | ok
tuning | D1 claude-opus-4.8 tuned vs default | n | 1473 | 1473 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | a_only_right | 7 | 7 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | b_only_right | 41 | 41 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | diff | -0.0145506 | -0.0145506 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | ci[lo] | -0.0388055 | -0.0388055 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | ci[hi] | 0.00764433 | 0.00764433 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | p | 6.24041e-07 | 6.24041e-07 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | p_holm | 6.24041e-06 | 6.24041e-06 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D1 decision-1 tuned vs default | n | 1506 | 1506 | 0 | ok
tuning | D1 decision-1 tuned vs default | a_only_right | 44 | 44 | 0 | ok
tuning | D1 decision-1 tuned vs default | b_only_right | 52 | 52 | 0 | ok
tuning | D1 decision-1 tuned vs default | diff | -0.0345308 | -0.0345308 | 0 | ok
tuning | D1 decision-1 tuned vs default | ci[lo] | -0.0853516 | -0.0853516 | 0 | ok
tuning | D1 decision-1 tuned vs default | ci[hi] | 0.00712484 | 0.00712484 | 0 | ok
tuning | D1 decision-1 tuned vs default | p | 0.475152 | 0.475152 | 0 | ok
tuning | D1 decision-1 tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 decision-1 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 deepseek-v4-flash tuned vs default | n | 1506 | 1506 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | a_only_right | 102 | 102 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | b_only_right | 14 | 14 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | diff | 0.0322988 | 0.0322988 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | ci[lo] | 0.00788321 | 0.00788321 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | ci[hi] | 0.0538987 | 0.0538987 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | p | 1.12571e-17 | 1.12571e-17 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | p_holm | 1.46342e-16 | 1.46342e-16 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D1 glm-5.3 tuned vs default | n | 1506 | 1506 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | a_only_right | 39 | 39 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | b_only_right | 20 | 20 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | diff | -0.00358398 | -0.00358398 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | ci[lo] | -0.0288439 | -0.0288439 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | ci[hi] | 0.0198221 | 0.0198221 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | p | 0.0183371 | 0.0183371 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | p_holm | 0.110023 | 0.110023 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 gpt-4o tuned vs default | n | 1506 | 1506 | 0 | ok
tuning | D1 gpt-4o tuned vs default | a_only_right | 88 | 88 | 0 | ok
tuning | D1 gpt-4o tuned vs default | b_only_right | 19 | 19 | 0 | ok
tuning | D1 gpt-4o tuned vs default | diff | 0.0195381 | 0.0195381 | 0 | ok
tuning | D1 gpt-4o tuned vs default | ci[lo] | -0.0070328 | -0.0070328 | 0 | ok
tuning | D1 gpt-4o tuned vs default | ci[hi] | 0.0532811 | 0.0532811 | 0 | ok
tuning | D1 gpt-4o tuned vs default | p | 8.48134e-12 | 8.48134e-12 | 0 | ok
tuning | D1 gpt-4o tuned vs default | p_holm | 9.32947e-11 | 9.32947e-11 | 0 | ok
tuning | D1 gpt-4o tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D1 gpt-6-luna tuned vs default | n | 1506 | 1506 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | a_only_right | 29 | 29 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | b_only_right | 30 | 30 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | diff | -0.00302598 | -0.00302598 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | ci[lo] | -0.0220489 | -0.0220489 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | ci[hi] | 0.0152016 | 0.0152016 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | p | 1 | 1 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 gpt-6-sol tuned vs default | n | 1424 | 1424 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | a_only_right | 77 | 77 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | b_only_right | 11 | 11 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | diff | 0.027663 | 0.027663 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | ci[lo] | -0.00291127 | -0.00291127 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | ci[hi] | 0.0613308 | 0.0613308 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | p | 2.40155e-13 | 2.40155e-13 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | p_holm | 2.88186e-12 | 2.88186e-12 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D1 gpt-oss-120b tuned vs default | n | 1462 | 1462 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | a_only_right | 42 | 42 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | b_only_right | 13 | 13 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | diff | 0.0119633 | 0.0119633 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | ci[lo] | -1.03431e-06 | -1.03431e-06 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | ci[hi] | 0.0242604 | 0.0242604 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | p | 0.000113611 | 0.000113611 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | p_holm | 0.000795274 | 0.000795274 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D1 hermes-4-405b tuned vs default | n | 1506 | 1506 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | a_only_right | 103 | 103 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | b_only_right | 6 | 6 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | diff | 0.0397469 | 0.0397469 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | ci[lo] | 0.0173577 | 0.0173577 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | ci[hi] | 0.0627304 | 0.0627304 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | p | 6.6179e-24 | 6.6179e-24 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | p_holm | 9.26506e-23 | 9.26506e-23 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D1 jev tuned vs default | n | 1506 | 1506 | 0 | ok
tuning | D1 jev tuned vs default | a_only_right | 8 | 8 | 0 | ok
tuning | D1 jev tuned vs default | b_only_right | 10 | 10 | 0 | ok
tuning | D1 jev tuned vs default | diff | -0.00175072 | -0.00175072 | 0 | ok
tuning | D1 jev tuned vs default | ci[lo] | -0.00836325 | -0.00836325 | 0 | ok
tuning | D1 jev tuned vs default | ci[hi] | 0.00515875 | 0.00515875 | 0 | ok
tuning | D1 jev tuned vs default | p | 0.814529 | 0.814529 | 0 | ok
tuning | D1 jev tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 jev tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 kimi-k3 tuned vs default | n | 1506 | 1506 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | a_only_right | 52 | 52 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | b_only_right | 16 | 16 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | diff | 0.00484528 | 0.00484528 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | ci[lo] | -0.0309475 | -0.0309475 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | ci[hi] | 0.0376099 | 0.0376099 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | p | 1.40742e-05 | 1.40742e-05 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | p_holm | 0.000112593 | 0.000112593 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D1 llama-4-maverick tuned vs default | n | 1501 | 1501 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | a_only_right | 190 | 190 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | b_only_right | 16 | 16 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | diff | 0.076101 | 0.076101 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | ci[lo] | 0.0476876 | 0.0476876 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | ci[hi] | 0.104435 | 0.104435 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | p | 5.86515e-39 | 5.86515e-39 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | p_holm | 9.38424e-38 | 9.38424e-38 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D1 mistral-large tuned vs default | n | 224 | 224 | 0 | ok
tuning | D1 mistral-large tuned vs default | a_only_right | 23 | 23 | 0 | ok
tuning | D1 mistral-large tuned vs default | b_only_right | 1 | 1 | 0 | ok
tuning | D1 mistral-large tuned vs default | diff | 0.0654762 | 0.0654762 | 0 | ok
tuning | D1 mistral-large tuned vs default | ci[lo] | 0.0292202 | 0.0292202 | 0 | ok
tuning | D1 mistral-large tuned vs default | ci[hi] | 0.107693 | 0.107693 | 0 | ok
tuning | D1 mistral-large tuned vs default | p | 2.98023e-06 | 2.98023e-06 | 0 | ok
tuning | D1 mistral-large tuned vs default | p_holm | 2.68221e-05 | 2.68221e-05 | 0 | ok
tuning | D1 mistral-large tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D1 openai-decisions tuned vs default | n | 1506 | 1506 | 0 | ok
tuning | D1 openai-decisions tuned vs default | a_only_right | 15 | 15 | 0 | ok
tuning | D1 openai-decisions tuned vs default | b_only_right | 20 | 20 | 0 | ok
tuning | D1 openai-decisions tuned vs default | diff | -0.00222618 | -0.00222618 | 0 | ok
tuning | D1 openai-decisions tuned vs default | ci[lo] | -0.0111707 | -0.0111707 | 0 | ok
tuning | D1 openai-decisions tuned vs default | ci[hi] | 0.00706223 | 0.00706223 | 0 | ok
tuning | D1 openai-decisions tuned vs default | p | 0.49956 | 0.49956 | 0 | ok
tuning | D1 openai-decisions tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 openai-decisions tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 qwen3.5-397b tuned vs default | n | 1506 | 1506 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | a_only_right | 26 | 26 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | b_only_right | 12 | 12 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | diff | -0.000648673 | -0.000648673 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | ci[lo] | -0.0147937 | -0.0147937 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | ci[hi] | 0.012025 | 0.012025 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | p | 0.0335524 | 0.0335524 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | p_holm | 0.167762 | 0.167762 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 qwen3.5-9b tuned vs default | n | 1465 | 1465 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | a_only_right | 95 | 95 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | b_only_right | 2 | 2 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | diff | 0.0442552 | 0.0442552 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | ci[lo] | 0.0218385 | 0.0218385 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | ci[hi] | 0.0700456 | 0.0700456 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | p | 6.00039e-26 | 6.00039e-26 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | p_holm | 9.00059e-25 | 9.00059e-25 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D2 decision-1 tuned vs default | n | 1303 | 1303 | 0 | ok
tuning | D2 decision-1 tuned vs default | a_only_right | 69 | 69 | 0 | ok
tuning | D2 decision-1 tuned vs default | b_only_right | 122 | 122 | 0 | ok
tuning | D2 decision-1 tuned vs default | diff | -0.0386348 | -0.0386348 | 0 | ok
tuning | D2 decision-1 tuned vs default | ci[lo] | -0.0650618 | -0.0650618 | 0 | ok
tuning | D2 decision-1 tuned vs default | ci[hi] | -0.0150291 | -0.0150291 | 0 | ok
tuning | D2 decision-1 tuned vs default | p | 0.000153841 | 0.000153841 | 0 | ok
tuning | D2 decision-1 tuned vs default | p_holm | 0.000923045 | 0.000923045 | 0 | ok
tuning | D2 decision-1 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D2 glm-5.3 tuned vs default | n | 1301 | 1301 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | a_only_right | 88 | 88 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | b_only_right | 114 | 114 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | diff | -0.0184191 | -0.0184191 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | ci[lo] | -0.0458223 | -0.0458223 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | ci[hi] | 0.00808556 | 0.00808556 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | p | 0.07832 | 0.07832 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | p_holm | 0.23496 | 0.23496 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D2 gpt-4o tuned vs default | n | 1303 | 1303 | 0 | ok
tuning | D2 gpt-4o tuned vs default | a_only_right | 105 | 105 | 0 | ok
tuning | D2 gpt-4o tuned vs default | b_only_right | 123 | 123 | 0 | ok
tuning | D2 gpt-4o tuned vs default | diff | -0.00785326 | -0.00785326 | 0 | ok
tuning | D2 gpt-4o tuned vs default | ci[lo] | -0.0328917 | -0.0328917 | 0 | ok
tuning | D2 gpt-4o tuned vs default | ci[hi] | 0.020494 | 0.020494 | 0 | ok
tuning | D2 gpt-4o tuned vs default | p | 0.260182 | 0.260182 | 0 | ok
tuning | D2 gpt-4o tuned vs default | p_holm | 0.520364 | 0.520364 | 0 | ok
tuning | D2 gpt-4o tuned vs default | holm<0.05 | no | no |  | ok
tuning | D2 gpt-oss-120b tuned vs default | n | 1303 | 1303 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | a_only_right | 66 | 66 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | b_only_right | 128 | 128 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | diff | -0.0453124 | -0.0453124 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | ci[lo] | -0.0696981 | -0.0696981 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | ci[hi] | -0.0211791 | -0.0211791 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | p | 1.00994e-05 | 1.00994e-05 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | p_holm | 7.06961e-05 | 7.06961e-05 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D2 jev tuned vs default | n | 1303 | 1303 | 0 | ok
tuning | D2 jev tuned vs default | a_only_right | 66 | 66 | 0 | ok
tuning | D2 jev tuned vs default | b_only_right | 141 | 141 | 0 | ok
tuning | D2 jev tuned vs default | diff | -0.0549268 | -0.0549268 | 0 | ok
tuning | D2 jev tuned vs default | ci[lo] | -0.0866765 | -0.0866765 | 0 | ok
tuning | D2 jev tuned vs default | ci[hi] | -0.0247222 | -0.0247222 | 0 | ok
tuning | D2 jev tuned vs default | p | 2.00724e-07 | 2.00724e-07 | 0 | ok
tuning | D2 jev tuned vs default | p_holm | 1.6509e-06 | 1.6509e-06 | 0 | ok
tuning | D2 jev tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D2 kimi-k3 tuned vs default | n | 1301 | 1301 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | a_only_right | 54 | 54 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | b_only_right | 47 | 47 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | diff | 0.0057174 | 0.0057174 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | ci[lo] | -0.0118056 | -0.0118056 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | ci[hi] | 0.0244669 | 0.0244669 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | p | 0.550709 | 0.550709 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | p_holm | 0.550709 | 0.550709 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D2 llama-4-maverick tuned vs default | n | 1292 | 1292 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | a_only_right | 61 | 61 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | b_only_right | 134 | 134 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | diff | -0.0542215 | -0.0542215 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | ci[lo] | -0.0816745 | -0.0816745 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | ci[hi] | -0.028357 | -0.028357 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | p | 1.83433e-07 | 1.83433e-07 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | p_holm | 1.6509e-06 | 1.6509e-06 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D2 mistral-large tuned vs default | n | 193 | 193 | 0 | ok
tuning | D2 mistral-large tuned vs default | a_only_right | 7 | 7 | 0 | ok
tuning | D2 mistral-large tuned vs default | b_only_right | 25 | 25 | 0 | ok
tuning | D2 mistral-large tuned vs default | diff | -0.0918367 | -0.0918367 | 0 | ok
tuning | D2 mistral-large tuned vs default | ci[lo] | -0.15244 | -0.15244 | 0 | ok
tuning | D2 mistral-large tuned vs default | ci[hi] | -0.0275266 | -0.0275266 | 0 | ok
tuning | D2 mistral-large tuned vs default | p | 0.0021024 | 0.0021024 | 0 | ok
tuning | D2 mistral-large tuned vs default | p_holm | 0.00840961 | 0.00840961 | 0 | ok
tuning | D2 mistral-large tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D2 openai-decisions tuned vs default | n | 1303 | 1303 | 0 | ok
tuning | D2 openai-decisions tuned vs default | a_only_right | 79 | 79 | 0 | ok
tuning | D2 openai-decisions tuned vs default | b_only_right | 130 | 130 | 0 | ok
tuning | D2 openai-decisions tuned vs default | diff | -0.0364699 | -0.0364699 | 0 | ok
tuning | D2 openai-decisions tuned vs default | ci[lo] | -0.0644484 | -0.0644484 | 0 | ok
tuning | D2 openai-decisions tuned vs default | ci[hi] | -0.00900368 | -0.00900368 | 0 | ok
tuning | D2 openai-decisions tuned vs default | p | 0.000512745 | 0.000512745 | 0 | ok
tuning | D2 openai-decisions tuned vs default | p_holm | 0.00256373 | 0.00256373 | 0 | ok
tuning | D2 openai-decisions tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 claude-opus-4.8 tuned vs default | n | 1834 | 1834 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | a_only_right | 86 | 86 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | b_only_right | 5 | 5 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | diff | 0.0802191 | 0.0802191 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | ci[lo] | 0.0507999 | 0.0507999 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | ci[hi] | 0.112373 | 0.112373 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | p | 3.98265e-20 | 3.98265e-20 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | p_holm | 4.77918e-19 | 4.77918e-19 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 decision-1 tuned vs default | n | 1956 | 1956 | 0 | ok
tuning | D3 decision-1 tuned vs default | a_only_right | 28 | 28 | 0 | ok
tuning | D3 decision-1 tuned vs default | b_only_right | 55 | 55 | 0 | ok
tuning | D3 decision-1 tuned vs default | diff | -0.0175216 | -0.0175216 | 0 | ok
tuning | D3 decision-1 tuned vs default | ci[lo] | -0.0392699 | -0.0392699 | 0 | ok
tuning | D3 decision-1 tuned vs default | ci[hi] | 0.00564771 | 0.00564771 | 0 | ok
tuning | D3 decision-1 tuned vs default | p | 0.00403921 | 0.00403921 | 0 | ok
tuning | D3 decision-1 tuned vs default | p_holm | 0.0121176 | 0.0121176 | 0 | ok
tuning | D3 decision-1 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 deepseek-v4-flash tuned vs default | n | 1956 | 1956 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | a_only_right | 247 | 247 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | b_only_right | 34 | 34 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | diff | 0.0631259 | 0.0631259 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | ci[lo] | 0.0343596 | 0.0343596 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | ci[hi] | 0.0921099 | 0.0921099 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | p | 4.54378e-41 | 4.54378e-41 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | p_holm | 6.36129e-40 | 6.36129e-40 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 glm-5.3 tuned vs default | n | 1955 | 1955 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | a_only_right | 110 | 110 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | b_only_right | 10 | 10 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | diff | 0.0830238 | 0.0830238 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | ci[lo] | 0.0595126 | 0.0595126 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | ci[hi] | 0.107189 | 0.107189 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | p | 1.91733e-22 | 1.91733e-22 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | p_holm | 2.49253e-21 | 2.49253e-21 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 gpt-4o tuned vs default | n | 1956 | 1956 | 0 | ok
tuning | D3 gpt-4o tuned vs default | a_only_right | 112 | 112 | 0 | ok
tuning | D3 gpt-4o tuned vs default | b_only_right | 27 | 27 | 0 | ok
tuning | D3 gpt-4o tuned vs default | diff | 0.0206583 | 0.0206583 | 0 | ok
tuning | D3 gpt-4o tuned vs default | ci[lo] | 0.00354114 | 0.00354114 | 0 | ok
tuning | D3 gpt-4o tuned vs default | ci[hi] | 0.036756 | 0.036756 | 0 | ok
tuning | D3 gpt-4o tuned vs default | p | 1.67925e-13 | 1.67925e-13 | 0 | ok
tuning | D3 gpt-4o tuned vs default | p_holm | 1.67925e-12 | 1.67925e-12 | 0 | ok
tuning | D3 gpt-4o tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 gpt-6-luna tuned vs default | n | 1955 | 1955 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | a_only_right | 35 | 35 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | b_only_right | 22 | 22 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | diff | 0.0132985 | 0.0132985 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | ci[lo] | -0.000772768 | -0.000772768 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | ci[hi] | 0.0266258 | 0.0266258 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | p | 0.111161 | 0.111161 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | p_holm | 0.222322 | 0.222322 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | holm<0.05 | no | no |  | ok
tuning | D3 gpt-oss-120b tuned vs default | n | 1954 | 1954 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | a_only_right | 77 | 77 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | b_only_right | 34 | 34 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | diff | 0.00738806 | 0.00738806 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | ci[lo] | -0.00812677 | -0.00812677 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | ci[hi] | 0.0218682 | 0.0218682 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | p | 5.49482e-05 | 5.49482e-05 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | p_holm | 0.000439585 | 0.000439585 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 hermes-4-405b tuned vs default | n | 1956 | 1956 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | a_only_right | 48 | 48 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | b_only_right | 87 | 87 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | diff | 0.00658756 | 0.00658756 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | ci[lo] | -0.0254951 | -0.0254951 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | ci[hi] | 0.0345912 | 0.0345912 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | p | 0.000999484 | 0.000999484 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | p_holm | 0.00699639 | 0.00699639 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 jev tuned vs default | n | 1956 | 1956 | 0 | ok
tuning | D3 jev tuned vs default | a_only_right | 15 | 15 | 0 | ok
tuning | D3 jev tuned vs default | b_only_right | 40 | 40 | 0 | ok
tuning | D3 jev tuned vs default | diff | -0.0205975 | -0.0205975 | 0 | ok
tuning | D3 jev tuned vs default | ci[lo] | -0.0359144 | -0.0359144 | 0 | ok
tuning | D3 jev tuned vs default | ci[hi] | -0.00812024 | -0.00812024 | 0 | ok
tuning | D3 jev tuned vs default | p | 0.00101585 | 0.00101585 | 0 | ok
tuning | D3 jev tuned vs default | p_holm | 0.00699639 | 0.00699639 | 0 | ok
tuning | D3 jev tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 kimi-k3 tuned vs default | n | 1952 | 1952 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | a_only_right | 38 | 38 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | b_only_right | 34 | 34 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | diff | -0.00550929 | -0.00550929 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | ci[lo] | -0.0319127 | -0.0319127 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | ci[hi] | 0.0147873 | 0.0147873 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | p | 0.723948 | 0.723948 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | p_holm | 0.723948 | 0.723948 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D3 llama-4-maverick tuned vs default | n | 1823 | 1823 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | a_only_right | 219 | 219 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | b_only_right | 74 | 74 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | diff | 0.0056372 | 0.0056372 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | ci[lo] | -0.021319 | -0.021319 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | ci[hi] | 0.0302311 | 0.0302311 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | p | 8.24422e-18 | 8.24422e-18 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | p_holm | 9.06865e-17 | 9.06865e-17 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 mistral-large tuned vs default | n | 313 | 313 | 0 | ok
tuning | D3 mistral-large tuned vs default | a_only_right | 20 | 20 | 0 | ok
tuning | D3 mistral-large tuned vs default | b_only_right | 4 | 4 | 0 | ok
tuning | D3 mistral-large tuned vs default | diff | 0.0857618 | 0.0857618 | 0 | ok
tuning | D3 mistral-large tuned vs default | ci[lo] | 0.0336535 | 0.0336535 | 0 | ok
tuning | D3 mistral-large tuned vs default | ci[hi] | 0.151874 | 0.151874 | 0 | ok
tuning | D3 mistral-large tuned vs default | p | 0.00154388 | 0.00154388 | 0 | ok
tuning | D3 mistral-large tuned vs default | p_holm | 0.00699639 | 0.00699639 | 0 | ok
tuning | D3 mistral-large tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 openai-decisions tuned vs default | n | 1956 | 1956 | 0 | ok
tuning | D3 openai-decisions tuned vs default | a_only_right | 70 | 70 | 0 | ok
tuning | D3 openai-decisions tuned vs default | b_only_right | 20 | 20 | 0 | ok
tuning | D3 openai-decisions tuned vs default | diff | 0.0217221 | 0.0217221 | 0 | ok
tuning | D3 openai-decisions tuned vs default | ci[lo] | 0.00308034 | 0.00308034 | 0 | ok
tuning | D3 openai-decisions tuned vs default | ci[hi] | 0.0418772 | 0.0418772 | 0 | ok
tuning | D3 openai-decisions tuned vs default | p | 1.13636e-07 | 1.13636e-07 | 0 | ok
tuning | D3 openai-decisions tuned vs default | p_holm | 1.02272e-06 | 1.02272e-06 | 0 | ok
tuning | D3 openai-decisions tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 qwen3.5-397b tuned vs default | n | 1956 | 1956 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | a_only_right | 40 | 40 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | b_only_right | 15 | 15 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | diff | 0.0168286 | 0.0168286 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | ci[lo] | 0.00296268 | 0.00296268 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | ci[hi] | 0.0315449 | 0.0315449 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | p | 0.00101585 | 0.00101585 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | p_holm | 0.00699639 | 0.00699639 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 qwen3.5-9b tuned vs default | n | 1956 | 1956 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | a_only_right | 377 | 377 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | b_only_right | 13 | 13 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | diff | 0.126126 | 0.126126 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | ci[lo] | 0.102464 | 0.102464 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | ci[hi] | 0.152164 | 0.152164 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | p | 5.20289e-94 | 5.20289e-94 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | p_holm | 7.80434e-93 | 7.80434e-93 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 claude-opus-4.8 tuned vs default | n | 2420 | 2420 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | a_only_right | 437 | 437 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | b_only_right | 220 | 220 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | diff | 0.0368161 | 0.0368161 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | ci[lo] | 0.0113283 | 0.0113283 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | ci[hi] | 0.0619176 | 0.0619176 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | p | 1.8178e-17 | 1.8178e-17 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | p_holm | 1.09068e-16 | 1.09068e-16 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 decision-1 tuned vs default | n | 2466 | 2466 | 0 | ok
tuning | D4 decision-1 tuned vs default | a_only_right | 320 | 320 | 0 | ok
tuning | D4 decision-1 tuned vs default | b_only_right | 187 | 187 | 0 | ok
tuning | D4 decision-1 tuned vs default | diff | -0.000418222 | -0.000418222 | 0 | ok
tuning | D4 decision-1 tuned vs default | ci[lo] | -0.023316 | -0.023316 | 0 | ok
tuning | D4 decision-1 tuned vs default | ci[hi] | 0.0243003 | 0.0243003 | 0 | ok
tuning | D4 decision-1 tuned vs default | p | 3.7402e-09 | 3.7402e-09 | 0 | ok
tuning | D4 decision-1 tuned vs default | p_holm | 1.49608e-08 | 1.49608e-08 | 0 | ok
tuning | D4 decision-1 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 deepseek-v4-flash tuned vs default | n | 2466 | 2466 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | a_only_right | 250 | 250 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | b_only_right | 217 | 217 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | diff | -0.00127282 | -0.00127282 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | ci[lo] | -0.01829 | -0.01829 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | ci[hi] | 0.0159579 | 0.0159579 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | p | 0.13858 | 0.13858 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | p_holm | 0.13858 | 0.13858 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | holm<0.05 | no | no |  | ok
tuning | D4 glm-5.3 tuned vs default | n | 2461 | 2461 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | a_only_right | 402 | 402 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | b_only_right | 141 | 141 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | diff | 0.0531652 | 0.0531652 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | ci[lo] | 0.0281732 | 0.0281732 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | ci[hi] | 0.0758368 | 0.0758368 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | p | 4.74695e-30 | 4.74695e-30 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | p_holm | 4.27225e-29 | 4.27225e-29 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 gpt-4o tuned vs default | n | 2466 | 2466 | 0 | ok
tuning | D4 gpt-4o tuned vs default | a_only_right | 169 | 169 | 0 | ok
tuning | D4 gpt-4o tuned vs default | b_only_right | 393 | 393 | 0 | ok
tuning | D4 gpt-4o tuned vs default | diff | -0.0472266 | -0.0472266 | 0 | ok
tuning | D4 gpt-4o tuned vs default | ci[lo] | -0.0705175 | -0.0705175 | 0 | ok
tuning | D4 gpt-4o tuned vs default | ci[hi] | -0.021669 | -0.021669 | 0 | ok
tuning | D4 gpt-4o tuned vs default | p | 1.481e-21 | 1.481e-21 | 0 | ok
tuning | D4 gpt-4o tuned vs default | p_holm | 1.1848e-20 | 1.1848e-20 | 0 | ok
tuning | D4 gpt-4o tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 gpt-6-luna tuned vs default | n | 2466 | 2466 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | a_only_right | 522 | 522 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | b_only_right | 360 | 360 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | diff | -0.0224025 | -0.0224025 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | ci[lo] | -0.0567348 | -0.0567348 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | ci[hi] | 0.0113166 | 0.0113166 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | p | 5.45295e-08 | 5.45295e-08 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | p_holm | 1.63588e-07 | 1.63588e-07 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 gpt-6-sol tuned vs default | n | 2249 | 2249 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | a_only_right | 449 | 449 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | b_only_right | 207 | 207 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | diff | 0.0408801 | 0.0408801 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | ci[lo] | 0.0126078 | 0.0126078 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | ci[hi] | 0.0674257 | 0.0674257 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | p | 1.73902e-21 | 1.73902e-21 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | p_holm | 1.21731e-20 | 1.21731e-20 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 gpt-oss-120b tuned vs default | n | 2465 | 2465 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | a_only_right | 574 | 574 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | b_only_right | 192 | 192 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | diff | 0.0686211 | 0.0686211 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | ci[lo] | 0.0426213 | 0.0426213 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | ci[hi] | 0.0938954 | 0.0938954 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | p | 5.2416e-45 | 5.2416e-45 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | p_holm | 5.76576e-44 | 5.76576e-44 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 hermes-4-405b tuned vs default | n | 2451 | 2451 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | a_only_right | 823 | 823 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | b_only_right | 282 | 282 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | diff | 0.0730634 | 0.0730634 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | ci[lo] | 0.0365805 | 0.0365805 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | ci[hi] | 0.106165 | 0.106165 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | p | 7.15963e-62 | 7.15963e-62 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | p_holm | 1.14554e-60 | 1.14554e-60 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 jev tuned vs default | n | 2466 | 2466 | 0 | ok
tuning | D4 jev tuned vs default | a_only_right | 343 | 343 | 0 | ok
tuning | D4 jev tuned vs default | b_only_right | 89 | 89 | 0 | ok
tuning | D4 jev tuned vs default | diff | 0.0477522 | 0.0477522 | 0 | ok
tuning | D4 jev tuned vs default | ci[lo] | 0.0255421 | 0.0255421 | 0 | ok
tuning | D4 jev tuned vs default | ci[hi] | 0.0698921 | 0.0698921 | 0 | ok
tuning | D4 jev tuned vs default | p | 3.08051e-36 | 3.08051e-36 | 0 | ok
tuning | D4 jev tuned vs default | p_holm | 3.08051e-35 | 3.08051e-35 | 0 | ok
tuning | D4 jev tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 kimi-k3 tuned vs default | n | 2466 | 2466 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | a_only_right | 359 | 359 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | b_only_right | 59 | 59 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | diff | 0.0705457 | 0.0705457 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | ci[lo] | 0.0520364 | 0.0520364 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | ci[hi] | 0.0881345 | 0.0881345 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | p | 1.5428e-53 | 1.5428e-53 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | p_holm | 2.15992e-52 | 2.15992e-52 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 llama-4-maverick tuned vs default | n | 2440 | 2440 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | a_only_right | 362 | 362 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | b_only_right | 173 | 173 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | diff | 0.0298636 | 0.0298636 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | ci[lo] | 0.00641286 | 0.00641286 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | ci[hi] | 0.0496524 | 0.0496524 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | p | 2.13522e-16 | 2.13522e-16 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | p_holm | 1.06761e-15 | 1.06761e-15 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 mistral-large tuned vs default | n | 370 | 370 | 0 | ok
tuning | D4 mistral-large tuned vs default | a_only_right | 46 | 46 | 0 | ok
tuning | D4 mistral-large tuned vs default | b_only_right | 17 | 17 | 0 | ok
tuning | D4 mistral-large tuned vs default | diff | 0.0309385 | 0.0309385 | 0 | ok
tuning | D4 mistral-large tuned vs default | ci[lo] | -0.0088263 | -0.0088263 | 0 | ok
tuning | D4 mistral-large tuned vs default | ci[hi] | 0.0730804 | 0.0730804 | 0 | ok
tuning | D4 mistral-large tuned vs default | p | 0.000336709 | 0.000336709 | 0 | ok
tuning | D4 mistral-large tuned vs default | p_holm | 0.000673419 | 0.000673419 | 0 | ok
tuning | D4 mistral-large tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 openai-decisions tuned vs default | n | 2466 | 2466 | 0 | ok
tuning | D4 openai-decisions tuned vs default | a_only_right | 812 | 812 | 0 | ok
tuning | D4 openai-decisions tuned vs default | b_only_right | 324 | 324 | 0 | ok
tuning | D4 openai-decisions tuned vs default | diff | 0.0639676 | 0.0639676 | 0 | ok
tuning | D4 openai-decisions tuned vs default | ci[lo] | 0.0287219 | 0.0287219 | 0 | ok
tuning | D4 openai-decisions tuned vs default | ci[hi] | 0.0985854 | 0.0985854 | 0 | ok
tuning | D4 openai-decisions tuned vs default | p | 7.99934e-49 | 7.99934e-49 | 0 | ok
tuning | D4 openai-decisions tuned vs default | p_holm | 9.59921e-48 | 9.59921e-48 | 0 | ok
tuning | D4 openai-decisions tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 qwen3.5-397b tuned vs default | n | 2408 | 2408 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | a_only_right | 488 | 488 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | b_only_right | 115 | 115 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | diff | 0.0830344 | 0.0830344 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | ci[lo] | 0.059594 | 0.059594 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | ci[hi] | 0.106168 | 0.106168 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | p | 1.30119e-55 | 1.30119e-55 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | p_holm | 1.95178e-54 | 1.95178e-54 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 qwen3.5-9b tuned vs default | n | 2466 | 2466 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | a_only_right | 536 | 536 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | b_only_right | 153 | 153 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | diff | 0.0633058 | 0.0633058 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | ci[lo] | 0.0343034 | 0.0343034 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | ci[hi] | 0.0912511 | 0.0912511 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | p | 1.10205e-50 | 1.10205e-50 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | p_holm | 1.43267e-49 | 1.43267e-49 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | holm<0.05 | yes | yes |  | ok
macro_pairs | decision-1 vs qwen3.5-9b | n | 7190 | 7190 | 0 | ok
macro_pairs | decision-1 vs qwen3.5-9b | tasks | 238 | 238 | 0 | ok
macro_pairs | decision-1 vs qwen3.5-9b | diff | -0.0443321 | -0.0443321 | 1.11e-14 | ok
macro_pairs | decision-1 vs qwen3.5-9b | ci[lo] | -0.0648779 | -0.0648779 | 2.776e-15 | ok
macro_pairs | decision-1 vs qwen3.5-9b | ci[hi] | -0.025175 | -0.025175 | 3.123e-15 | ok
macro_pairs | decision-1 vs qwen3.5-9b | non_inferior | no | no |  | ok
macro_pairs | decision-1 vs qwen3.5-9b | equivalent | no | no |  | ok
macro_pairs | openai-decisions vs gpt-6-luna | n | 7229 | 7229 | 0 | ok
macro_pairs | openai-decisions vs gpt-6-luna | tasks | 238 | 238 | 0 | ok
macro_pairs | openai-decisions vs gpt-6-luna | diff | 0.00692756 | 0.00692756 | 0 | ok
macro_pairs | openai-decisions vs gpt-6-luna | ci[lo] | -0.00543456 | -0.00543456 | 8.24e-15 | ok
macro_pairs | openai-decisions vs gpt-6-luna | ci[hi] | 0.0194152 | 0.0194152 | 5.898e-15 | ok
macro_pairs | openai-decisions vs gpt-6-luna | non_inferior | yes | yes |  | ok
macro_pairs | openai-decisions vs gpt-6-luna | equivalent | yes | yes |  | ok
latency | claude-opus-4.8 | n | 199 | 199 | 0 | ok
latency | claude-opus-4.8 | p50 | 0.7952 | 0.7952 | 0 | ok
latency | claude-opus-4.8 | p95 | 3.33204 | 3.33204 | 0 | ok
latency | claude-opus-4.8 | mean | 1.20487 | 1.20487 | 0 | ok
latency | claude-opus-4.8 | p50 D1 | 1.4103 | 1.4103 | 0 | ok
latency | claude-opus-4.8 | p50 D2 | 0.7828 | 0.7828 | 0 | ok
latency | claude-opus-4.8 | p50 D3 | 0.703 | 0.703 | 0 | ok
latency | claude-opus-4.8 | p50 D4 | 0.75305 | 0.75305 | 0 | ok
latency | decision-1 | n | 200 | 200 | 0 | ok
latency | decision-1 | p50 | 0.35975 | 0.35975 | 0 | ok
latency | decision-1 | p95 | 0.452655 | 0.452655 | 0 | ok
latency | decision-1 | mean | 0.435598 | 0.435598 | 5.551e-17 | ok
latency | decision-1 | p50 D1 | 0.36415 | 0.36415 | 0 | ok
latency | decision-1 | p50 D2 | 0.3543 | 0.3543 | 0 | ok
latency | decision-1 | p50 D3 | 0.3561 | 0.3561 | 0 | ok
latency | decision-1 | p50 D4 | 0.36255 | 0.36255 | 0 | ok
latency | deepseek-v4-flash | n | 200 | 200 | 0 | ok
latency | deepseek-v4-flash | p50 | 0.83505 | 0.83505 | 0 | ok
latency | deepseek-v4-flash | p95 | 1.70237 | 1.70237 | 0 | ok
latency | deepseek-v4-flash | mean | 0.931922 | 0.931922 | 0 | ok
latency | deepseek-v4-flash | p50 D1 | 0.7928 | 0.7928 | 0 | ok
latency | deepseek-v4-flash | p50 D2 | 0.84565 | 0.84565 | 0 | ok
latency | deepseek-v4-flash | p50 D3 | 0.8279 | 0.8279 | 0 | ok
latency | deepseek-v4-flash | p50 D4 | 0.8206 | 0.8206 | 0 | ok
latency | glm-5.3 | n | 200 | 200 | 0 | ok
latency | glm-5.3 | p50 | 0.67805 | 0.67805 | 0 | ok
latency | glm-5.3 | p95 | 2.251 | 2.251 | 0 | ok
latency | glm-5.3 | mean | 1.02334 | 1.02334 | 2.22e-16 | ok
latency | glm-5.3 | p50 D1 | 0.75395 | 0.75395 | 0 | ok
latency | glm-5.3 | p50 D2 | 0.69245 | 0.69245 | 0 | ok
latency | glm-5.3 | p50 D3 | 0.54145 | 0.54145 | 0 | ok
latency | glm-5.3 | p50 D4 | 0.7865 | 0.7865 | 0 | ok
latency | gpt-4o | n | 200 | 200 | 0 | ok
latency | gpt-4o | p50 | 0.62265 | 0.62265 | 0 | ok
latency | gpt-4o | p95 | 0.860105 | 0.860105 | 0 | ok
latency | gpt-4o | mean | 0.671042 | 0.671042 | 0 | ok
latency | gpt-4o | p50 D1 | 0.5692 | 0.5692 | 0 | ok
latency | gpt-4o | p50 D2 | 0.69565 | 0.69565 | 0 | ok
latency | gpt-4o | p50 D3 | 0.60175 | 0.60175 | 0 | ok
latency | gpt-4o | p50 D4 | 0.633 | 0.633 | 0 | ok
latency | gpt-6-luna | n | 200 | 200 | 0 | ok
latency | gpt-6-luna | p50 | 0.6507 | 0.6507 | 0 | ok
latency | gpt-6-luna | p95 | 0.91192 | 0.91192 | 0 | ok
latency | gpt-6-luna | mean | 0.684946 | 0.684946 | 0 | ok
latency | gpt-6-luna | p50 D1 | 0.6886 | 0.6886 | 0 | ok
latency | gpt-6-luna | p50 D2 | 0.6486 | 0.6486 | 0 | ok
latency | gpt-6-luna | p50 D3 | 0.62955 | 0.62955 | 0 | ok
latency | gpt-6-luna | p50 D4 | 0.6654 | 0.6654 | 0 | ok
latency | gpt-6-sol | n | 180 | 180 | 0 | ok
latency | gpt-6-sol | p50 | 1.0017 | 1.0017 | 0 | ok
latency | gpt-6-sol | p95 | 2.47001 | 2.47001 | 0 | ok
latency | gpt-6-sol | mean | 1.34638 | 1.34637 | 2.22e-16 | ok
latency | gpt-6-sol | p50 D1 | 0.9462 | 0.9462 | 0 | ok
latency | gpt-6-sol | p50 D2 | 0.9798 | 0.9798 | 0 | ok
latency | gpt-6-sol | p50 D3 | 1.01285 | 1.01285 | 0 | ok
latency | gpt-6-sol | p50 D4 | 1.5158 | 1.5158 | 0 | ok
latency | gpt-oss-120b | n | 200 | 200 | 0 | ok
latency | gpt-oss-120b | p50 | 0.48435 | 0.48435 | 0 | ok
latency | gpt-oss-120b | p95 | 0.8396 | 0.8396 | 0 | ok
latency | gpt-oss-120b | mean | 0.52239 | 0.52239 | 0 | ok
latency | gpt-oss-120b | p50 D1 | 0.49605 | 0.49605 | 0 | ok
latency | gpt-oss-120b | p50 D2 | 0.51175 | 0.51175 | 0 | ok
latency | gpt-oss-120b | p50 D3 | 0.40745 | 0.40745 | 0 | ok
latency | gpt-oss-120b | p50 D4 | 0.49645 | 0.49645 | 0 | ok
latency | hermes-4-405b | n | 200 | 200 | 0 | ok
latency | hermes-4-405b | p50 | 0.68245 | 0.68245 | 0 | ok
latency | hermes-4-405b | p95 | 11.1886 | 11.1886 | 0 | ok
latency | hermes-4-405b | mean | 2.89777 | 2.89777 | 4.441e-16 | ok
latency | hermes-4-405b | p50 D1 | 0.6054 | 0.6054 | 0 | ok
latency | hermes-4-405b | p50 D2 | 0.7673 | 0.7673 | 0 | ok
latency | hermes-4-405b | p50 D3 | 0.38835 | 0.38835 | 0 | ok
latency | hermes-4-405b | p50 D4 | 8.55605 | 8.55605 | 0 | ok
latency | jev | n | 200 | 200 | 0 | ok
latency | jev | p50 | 0.2538 | 0.2538 | 0 | ok
latency | jev | p95 | 0.324135 | 0.324135 | 0 | ok
latency | jev | mean | 0.270605 | 0.270604 | 5.551e-17 | ok
latency | jev | p50 D1 | 0.25995 | 0.25995 | 0 | ok
latency | jev | p50 D2 | 0.2437 | 0.2437 | 0 | ok
latency | jev | p50 D3 | 0.2558 | 0.2558 | 0 | ok
latency | jev | p50 D4 | 0.2532 | 0.2532 | 0 | ok
latency | kimi-k3 | n | 200 | 200 | 0 | ok
latency | kimi-k3 | p50 | 0.93115 | 0.93115 | 0 | ok
latency | kimi-k3 | p95 | 2.98475 | 2.98475 | 0 | ok
latency | kimi-k3 | mean | 1.22487 | 1.22487 | 2.22e-16 | ok
latency | kimi-k3 | p50 D1 | 0.85935 | 0.85935 | 0 | ok
latency | kimi-k3 | p50 D2 | 1.764 | 1.764 | 0 | ok
latency | kimi-k3 | p50 D3 | 0.74745 | 0.74745 | 0 | ok
latency | kimi-k3 | p50 D4 | 0.81355 | 0.81355 | 0 | ok
latency | llama-4-maverick | n | 189 | 189 | 0 | ok
latency | llama-4-maverick | p50 | 0.7005 | 0.7005 | 0 | ok
latency | llama-4-maverick | p95 | 3.77634 | 3.77634 | 0 | ok
latency | llama-4-maverick | mean | 1.21184 | 1.21184 | 2.22e-16 | ok
latency | llama-4-maverick | p50 D1 | 1.90955 | 1.90955 | 0 | ok
latency | llama-4-maverick | p50 D2 | 0.6815 | 0.6815 | 0 | ok
latency | llama-4-maverick | p50 D3 | 0.59865 | 0.59865 | 0 | ok
latency | llama-4-maverick | p50 D4 | 0.66585 | 0.66585 | 0 | ok
latency | mistral-large | n | 200 | 200 | 0 | ok
latency | mistral-large | p50 | 0.65765 | 0.65765 | 0 | ok
latency | mistral-large | p95 | 1.35075 | 1.35075 | 0 | ok
latency | mistral-large | mean | 0.76884 | 0.76884 | 0 | ok
latency | mistral-large | p50 D1 | 0.6767 | 0.6767 | 0 | ok
latency | mistral-large | p50 D2 | 0.6361 | 0.6361 | 0 | ok
latency | mistral-large | p50 D3 | 0.6645 | 0.6645 | 0 | ok
latency | mistral-large | p50 D4 | 0.6374 | 0.6374 | 0 | ok
latency | openai-decisions | n | 200 | 200 | 0 | ok
latency | openai-decisions | p50 | 0.2683 | 0.2683 | 0 | ok
latency | openai-decisions | p95 | 0.4329 | 0.4329 | 0 | ok
latency | openai-decisions | mean | 0.292823 | 0.292823 | 0 | ok
latency | openai-decisions | p50 D1 | 0.2719 | 0.2719 | 0 | ok
latency | openai-decisions | p50 D2 | 0.2613 | 0.2613 | 0 | ok
latency | openai-decisions | p50 D3 | 0.2769 | 0.2769 | 0 | ok
latency | openai-decisions | p50 D4 | 0.2671 | 0.2671 | 0 | ok
latency | qwen3.5-397b | n | 198 | 198 | 0 | ok
latency | qwen3.5-397b | p50 | 0.93475 | 0.93475 | 0 | ok
latency | qwen3.5-397b | p95 | 12.6512 | 12.6512 | 0 | ok
latency | qwen3.5-397b | mean | 3.26296 | 3.26296 | 4.441e-16 | ok
latency | qwen3.5-397b | p50 D1 | 0.7942 | 0.7942 | 0 | ok
latency | qwen3.5-397b | p50 D2 | 0.76445 | 0.76445 | 0 | ok
latency | qwen3.5-397b | p50 D3 | 0.731 | 0.731 | 0 | ok
latency | qwen3.5-397b | p50 D4 | 7.4062 | 7.4062 | 0 | ok
latency | qwen3.5-9b | n | 199 | 199 | 0 | ok
latency | qwen3.5-9b | p50 | 0.4694 | 0.4694 | 0 | ok
latency | qwen3.5-9b | p95 | 6.26502 | 6.26502 | 0 | ok
latency | qwen3.5-9b | mean | 1.8504 | 1.8504 | 2.22e-16 | ok
latency | qwen3.5-9b | p50 D1 | 4.1727 | 4.1727 | 0 | ok
latency | qwen3.5-9b | p50 D2 | 0.447 | 0.447 | 0 | ok
latency | qwen3.5-9b | p50 D3 | 0.42505 | 0.42505 | 0 | ok
latency | qwen3.5-9b | p50 D4 | 0.40205 | 0.40205 | 0 | ok
verdicts | H1 D1 | supported | yes | yes |  | ok
verdicts | H1 D3 | supported | yes | yes |  | ok
verdicts | H2 D2 | supported | yes | yes |  | ok
verdicts | H3 D4 | supported | yes | yes |  | ok
verdicts | H4 | supported | no | no |  | ok
verdicts | H5 decision-1 vs qwen3.5-9b | supported | no | no |  | ok
verdicts | H5 openai-decisions vs gpt-6-luna | supported | yes | yes |  | ok
verdicts | H6 | supported | yes | yes |  | ok
verdicts | H7 | supported | yes | yes |  | ok
utility | claude-opus-4.8 | doomed_runs | 839 | 839 | 0 | ok
utility | claude-opus-4.8 | solved_runs | 394 | 394 | 0 | ok
utility | claude-opus-4.8 | successes_killed | 134 | 134 | 0 | ok
utility | claude-opus-4.8 | decision_cost_usd | 16.7619 | 16.7619 | 0 | ok
utility | claude-opus-4.8 | saved.seconds | 281594 | 273361 | 8233 | MISMATCH
utility | claude-opus-4.8 | saved.steps | 25158 | 25158 | 0 | ok
utility | claude-opus-4.8 | saved.tokens | 2.10743e+06 | 2.10743e+06 | 0 | ok
utility | claude-opus-4.8 | saved.usd | 496.516 | 496.516 | 5.116e-13 | ok
utility | claude-opus-4.8 | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | claude-opus-4.8 | ceiling.steps | 43005 | 43005 | 0 | ok
utility | claude-opus-4.8 | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | claude-opus-4.8 | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | claude-opus-4.8 | lift | 0.2449 | 0.2449 | 0 | ok
utility | claude-opus-4.8 | confirm.successes_killed | 28 | 28 | 0 | ok
utility | claude-opus-4.8 | confirm.decision_cost_usd | 20.3616 | 20.3616 | 7.105e-15 | ok
utility | claude-opus-4.8 | confirm.saved.seconds | 85022.9 | 80838.2 | 4185 | MISMATCH
utility | claude-opus-4.8 | confirm.saved.steps | 7328 | 7328 | 0 | ok
utility | claude-opus-4.8 | confirm.saved.tokens | 605584 | 605584 | 0 | ok
utility | claude-opus-4.8 | confirm.saved.usd | 141.109 | 141.109 | 1.421e-13 | ok
utility | decision-1 | doomed_runs | 839 | 839 | 0 | ok
utility | decision-1 | solved_runs | 394 | 394 | 0 | ok
utility | decision-1 | successes_killed | 226 | 226 | 0 | ok
utility | decision-1 | decision_cost_usd | 0.173226 | 0.173226 | 2.22e-16 | ok
utility | decision-1 | saved.seconds | 270442 | 263981 | 6461 | MISMATCH
utility | decision-1 | saved.steps | 27496 | 27496 | 0 | ok
utility | decision-1 | saved.tokens | 2.35728e+06 | 2.35728e+06 | 0 | ok
utility | decision-1 | saved.usd | 519.199 | 519.199 | 7.958e-13 | ok
utility | decision-1 | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | decision-1 | ceiling.steps | 43005 | 43005 | 0 | ok
utility | decision-1 | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | decision-1 | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | decision-1 | lift | 0.0657635 | 0.0657635 | 0 | ok
utility | decision-1 | confirm.successes_killed | 91 | 91 | 0 | ok
utility | decision-1 | confirm.decision_cost_usd | 0.235087 | 0.235087 | 5.551e-16 | ok
utility | decision-1 | confirm.saved.seconds | 81819.9 | 78673.1 | 3147 | MISMATCH
utility | decision-1 | confirm.saved.steps | 9549 | 9549 | 0 | ok
utility | decision-1 | confirm.saved.tokens | 955221 | 955221 | 0 | ok
utility | decision-1 | confirm.saved.usd | 166.718 | 166.718 | 1.421e-13 | ok
utility | deepseek-v4-flash | doomed_runs | 839 | 839 | 0 | ok
utility | deepseek-v4-flash | solved_runs | 394 | 394 | 0 | ok
utility | deepseek-v4-flash | successes_killed | 194 | 194 | 0 | ok
utility | deepseek-v4-flash | decision_cost_usd | 0.109769 | 0.109769 | 2.776e-17 | ok
utility | deepseek-v4-flash | saved.seconds | 293014 | 284607 | 8406 | MISMATCH
utility | deepseek-v4-flash | saved.steps | 26881 | 26881 | 0 | ok
utility | deepseek-v4-flash | saved.tokens | 2.48457e+06 | 2.48457e+06 | 0 | ok
utility | deepseek-v4-flash | saved.usd | 561.983 | 561.983 | 6.821e-13 | ok
utility | deepseek-v4-flash | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | deepseek-v4-flash | ceiling.steps | 43005 | 43005 | 0 | ok
utility | deepseek-v4-flash | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | deepseek-v4-flash | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | deepseek-v4-flash | lift | 0.132681 | 0.132681 | 0 | ok
utility | deepseek-v4-flash | confirm.successes_killed | 68 | 68 | 0 | ok
utility | deepseek-v4-flash | confirm.decision_cost_usd | 0.142452 | 0.142452 | 6.106e-16 | ok
utility | deepseek-v4-flash | confirm.saved.seconds | 81763.6 | 79263.7 | 2500 | MISMATCH
utility | deepseek-v4-flash | confirm.saved.steps | 6913 | 6913 | 0 | ok
utility | deepseek-v4-flash | confirm.saved.tokens | 1.02407e+06 | 1.02407e+06 | 0 | ok
utility | deepseek-v4-flash | confirm.saved.usd | 140.371 | 140.371 | 8.527e-14 | ok
utility | glm-5.3 | doomed_runs | 839 | 839 | 0 | ok
utility | glm-5.3 | solved_runs | 394 | 394 | 0 | ok
utility | glm-5.3 | successes_killed | 77 | 77 | 0 | ok
utility | glm-5.3 | decision_cost_usd | 1.64087 | 1.64087 | 6.661e-16 | ok
utility | glm-5.3 | saved.seconds | 213582 | 209191 | 4392 | MISMATCH
utility | glm-5.3 | saved.steps | 19057 | 19057 | 0 | ok
utility | glm-5.3 | saved.tokens | 919943 | 919943 | 0 | ok
utility | glm-5.3 | saved.usd | 358.789 | 358.789 | 5.684e-14 | ok
utility | glm-5.3 | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | glm-5.3 | ceiling.steps | 43005 | 43005 | 0 | ok
utility | glm-5.3 | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | glm-5.3 | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | glm-5.3 | lift | 0.247703 | 0.247703 | 0 | ok
utility | glm-5.3 | confirm.successes_killed | 14 | 14 | 0 | ok
utility | glm-5.3 | confirm.decision_cost_usd | 1.82851 | 1.82851 | 4.441e-16 | ok
utility | glm-5.3 | confirm.saved.seconds | 53058.2 | 52449 | 609.2 | MISMATCH
utility | glm-5.3 | confirm.saved.steps | 5039 | 5039 | 0 | ok
utility | glm-5.3 | confirm.saved.tokens | 174867 | 174867 | 0 | ok
utility | glm-5.3 | confirm.saved.usd | 87.8322 | 87.8322 | 1.421e-14 | ok
utility | gpt-4o | doomed_runs | 839 | 839 | 0 | ok
utility | gpt-4o | solved_runs | 394 | 394 | 0 | ok
utility | gpt-4o | successes_killed | 166 | 166 | 0 | ok
utility | gpt-4o | decision_cost_usd | 5.44621 | 5.44621 | 4.441e-15 | ok
utility | gpt-4o | saved.seconds | 238765 | 232530 | 6235 | MISMATCH
utility | gpt-4o | saved.steps | 22785 | 22785 | 0 | ok
utility | gpt-4o | saved.tokens | 1.99172e+06 | 1.99172e+06 | 0 | ok
utility | gpt-4o | saved.usd | 462.427 | 462.427 | 6.253e-13 | ok
utility | gpt-4o | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | gpt-4o | ceiling.steps | 43005 | 43005 | 0 | ok
utility | gpt-4o | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | gpt-4o | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | gpt-4o | lift | 0.108502 | 0.108502 | 0 | ok
utility | gpt-4o | confirm.successes_killed | 34 | 34 | 0 | ok
utility | gpt-4o | confirm.decision_cost_usd | 6.68204 | 6.68204 | 8.882e-16 | ok
utility | gpt-4o | confirm.saved.seconds | 66006.1 | 63031 | 2975 | MISMATCH
utility | gpt-4o | confirm.saved.steps | 5894 | 5894 | 0 | ok
utility | gpt-4o | confirm.saved.tokens | 578905 | 578905 | 0 | ok
utility | gpt-4o | confirm.saved.usd | 101.556 | 101.556 | 1.421e-14 | ok
utility | gpt-6-luna | doomed_runs | 839 | 839 | 0 | ok
utility | gpt-6-luna | solved_runs | 394 | 394 | 0 | ok
utility | gpt-6-luna | successes_killed | 247 | 247 | 0 | ok
utility | gpt-6-luna | decision_cost_usd | 0.200664 | 0.200664 | 2.22e-16 | ok
utility | gpt-6-luna | saved.seconds | 357936 | 349195 | 8741 | MISMATCH
utility | gpt-6-luna | saved.steps | 31566 | 31566 | 0 | ok
utility | gpt-6-luna | saved.tokens | 2.83522e+06 | 2.83522e+06 | 0 | ok
utility | gpt-6-luna | saved.usd | 663.836 | 663.836 | 4.547e-13 | ok
utility | gpt-6-luna | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | gpt-6-luna | ceiling.steps | 43005 | 43005 | 0 | ok
utility | gpt-6-luna | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | gpt-6-luna | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | gpt-6-luna | lift | 0.107104 | 0.107104 | 0 | ok
utility | gpt-6-luna | confirm.successes_killed | 102 | 102 | 0 | ok
utility | gpt-6-luna | confirm.decision_cost_usd | 0.284521 | 0.284521 | 4.996e-16 | ok
utility | gpt-6-luna | confirm.saved.seconds | 137840 | 134693 | 3147 | MISMATCH
utility | gpt-6-luna | confirm.saved.steps | 10519 | 10519 | 0 | ok
utility | gpt-6-luna | confirm.saved.tokens | 1.19313e+06 | 1.19313e+06 | 0 | ok
utility | gpt-6-luna | confirm.saved.usd | 223.088 | 223.088 | 1.421e-13 | ok
utility | gpt-6-sol | doomed_runs | 839 | 839 | 0 | ok
utility | gpt-6-sol | solved_runs | 394 | 394 | 0 | ok
utility | gpt-6-sol | successes_killed | 163 | 163 | 0 | ok
utility | gpt-6-sol | decision_cost_usd | 4.2247 | 4.2247 | 1.243e-14 | ok
utility | gpt-6-sol | saved.seconds | 344472 | 335346 | 9127 | MISMATCH
utility | gpt-6-sol | saved.steps | 32385 | 32385 | 0 | ok
utility | gpt-6-sol | saved.tokens | 2.33568e+06 | 2.33568e+06 | 0 | ok
utility | gpt-6-sol | saved.usd | 627.005 | 627.005 | 0 | ok
utility | gpt-6-sol | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | gpt-6-sol | ceiling.steps | 43005 | 43005 | 0 | ok
utility | gpt-6-sol | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | gpt-6-sol | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | gpt-6-sol | lift | 0.339346 | 0.339346 | 0 | ok
utility | gpt-6-sol | confirm.successes_killed | 50 | 50 | 0 | ok
utility | gpt-6-sol | confirm.decision_cost_usd | 5.5727 | 5.5727 | 5.329e-15 | ok
utility | gpt-6-sol | confirm.saved.seconds | 132871 | 128233 | 4638 | MISMATCH
utility | gpt-6-sol | confirm.saved.steps | 12025 | 12025 | 0 | ok
utility | gpt-6-sol | confirm.saved.tokens | 859445 | 859445 | 0 | ok
utility | gpt-6-sol | confirm.saved.usd | 216.578 | 216.578 | 2.842e-14 | ok
utility | gpt-oss-120b | doomed_runs | 839 | 839 | 0 | ok
utility | gpt-oss-120b | solved_runs | 394 | 394 | 0 | ok
utility | gpt-oss-120b | successes_killed | 168 | 168 | 0 | ok
utility | gpt-oss-120b | decision_cost_usd | 0.214187 | 0.214187 | 1.11e-16 | ok
utility | gpt-oss-120b | saved.seconds | 324504 | 316044 | 8459 | MISMATCH
utility | gpt-oss-120b | saved.steps | 29461 | 29461 | 0 | ok
utility | gpt-oss-120b | saved.tokens | 1.73516e+06 | 1.73516e+06 | 0 | ok
utility | gpt-oss-120b | saved.usd | 600.579 | 600.579 | 1.137e-12 | ok
utility | gpt-oss-120b | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | gpt-oss-120b | ceiling.steps | 43005 | 43005 | 0 | ok
utility | gpt-oss-120b | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | gpt-oss-120b | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | gpt-oss-120b | lift | 0.258664 | 0.258664 | 0 | ok
utility | gpt-oss-120b | confirm.successes_killed | 54 | 54 | 0 | ok
utility | gpt-oss-120b | confirm.decision_cost_usd | 0.288584 | 0.288584 | 4.996e-16 | ok
utility | gpt-oss-120b | confirm.saved.seconds | 106643 | 102286 | 4356 | MISMATCH
utility | gpt-oss-120b | confirm.saved.steps | 9479 | 9479 | 0 | ok
utility | gpt-oss-120b | confirm.saved.tokens | 615847 | 615847 | 0 | ok
utility | gpt-oss-120b | confirm.saved.usd | 192.737 | 192.737 | 1.137e-13 | ok
utility | hermes-4-405b | doomed_runs | 839 | 839 | 0 | ok
utility | hermes-4-405b | solved_runs | 394 | 394 | 0 | ok
utility | hermes-4-405b | successes_killed | 224 | 224 | 0 | ok
utility | hermes-4-405b | decision_cost_usd | 4.50754 | 4.50754 | 1.776e-15 | ok
utility | hermes-4-405b | saved.seconds | 290701 | 283256 | 7445 | MISMATCH
utility | hermes-4-405b | saved.steps | 26624 | 26624 | 0 | ok
utility | hermes-4-405b | saved.tokens | 2.86391e+06 | 2.86391e+06 | 0 | ok
utility | hermes-4-405b | saved.usd | 545.506 | 545.506 | 5.684e-13 | ok
utility | hermes-4-405b | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | hermes-4-405b | ceiling.steps | 43005 | 43005 | 0 | ok
utility | hermes-4-405b | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | hermes-4-405b | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | hermes-4-405b | lift | 0.0505629 | 0.0505629 | 0 | ok
utility | hermes-4-405b | confirm.successes_killed | 79 | 79 | 0 | ok
utility | hermes-4-405b | confirm.decision_cost_usd | 5.93889 | 5.93889 | 1.51e-14 | ok
utility | hermes-4-405b | confirm.saved.seconds | 77557.6 | 74582.5 | 2975 | MISMATCH
utility | hermes-4-405b | confirm.saved.steps | 7042 | 7042 | 0 | ok
utility | hermes-4-405b | confirm.saved.tokens | 1.14196e+06 | 1.14196e+06 | 0 | ok
utility | hermes-4-405b | confirm.saved.usd | 136.881 | 136.881 | 8.527e-14 | ok
utility | jev | doomed_runs | 839 | 839 | 0 | ok
utility | jev | solved_runs | 394 | 394 | 0 | ok
utility | jev | successes_killed | 77 | 77 | 0 | ok
utility | jev | decision_cost_usd | 0.225209 | 0.225209 | 0 | ok
utility | jev | saved.seconds | 166509 | 166337 | 171.7 | MISMATCH
utility | jev | saved.steps | 15676 | 15676 | 0 | ok
utility | jev | saved.tokens | 1.12032e+06 | 1.12032e+06 | 0 | ok
utility | jev | saved.usd | 279.3 | 279.3 | 0 | ok
utility | jev | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | jev | ceiling.steps | 43005 | 43005 | 0 | ok
utility | jev | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | jev | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | jev | lift | 0.169084 | 0.169084 | 0 | ok
utility | jev | confirm.successes_killed | 18 | 18 | 0 | ok
utility | jev | confirm.decision_cost_usd | 0.255042 | 0.255042 | 0 | ok
utility | jev | confirm.saved.seconds | 30784.3 | 30784.3 | 3.638e-12 | ok
utility | jev | confirm.saved.steps | 3561 | 3561 | 0 | ok
utility | jev | confirm.saved.tokens | 291950 | 291950 | 0 | ok
utility | jev | confirm.saved.usd | 66.4754 | 66.4754 | 1.421e-14 | ok
utility | kimi-k3 | doomed_runs | 839 | 839 | 0 | ok
utility | kimi-k3 | solved_runs | 394 | 394 | 0 | ok
utility | kimi-k3 | successes_killed | 47 | 47 | 0 | ok
utility | kimi-k3 | decision_cost_usd | 4.12668 | 4.12668 | 3.553e-15 | ok
utility | kimi-k3 | saved.seconds | 221508 | 218637 | 2871 | MISMATCH
utility | kimi-k3 | saved.steps | 21615 | 21615 | 0 | ok
utility | kimi-k3 | saved.tokens | 909191 | 909191 | 0 | ok
utility | kimi-k3 | saved.usd | 374.095 | 374.095 | 3.411e-13 | ok
utility | kimi-k3 | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | kimi-k3 | ceiling.steps | 43005 | 43005 | 0 | ok
utility | kimi-k3 | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | kimi-k3 | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | kimi-k3 | lift | 0.383327 | 0.383327 | 0 | ok
utility | kimi-k3 | confirm.successes_killed | 17 | 17 | 0 | ok
utility | kimi-k3 | confirm.decision_cost_usd | 4.72089 | 4.72089 | 1.776e-15 | ok
utility | kimi-k3 | confirm.saved.seconds | 66845.7 | 66845.7 | 1.455e-11 | ok
utility | kimi-k3 | confirm.saved.steps | 6463 | 6463 | 0 | ok
utility | kimi-k3 | confirm.saved.tokens | 111991 | 111991 | 0 | ok
utility | kimi-k3 | confirm.saved.usd | 102.843 | 102.843 | 2.842e-14 | ok
utility | llama-4-maverick | doomed_runs | 839 | 839 | 0 | ok
utility | llama-4-maverick | solved_runs | 394 | 394 | 0 | ok
utility | llama-4-maverick | successes_killed | 146 | 146 | 0 | ok
utility | llama-4-maverick | decision_cost_usd | 0.788116 | 0.788116 | 9.992e-16 | ok
utility | llama-4-maverick | saved.seconds | 184178 | 175945 | 8233 | MISMATCH
utility | llama-4-maverick | saved.steps | 16942 | 16942 | 0 | ok
utility | llama-4-maverick | saved.tokens | 1.84526e+06 | 1.84526e+06 | 0 | ok
utility | llama-4-maverick | saved.usd | 328.332 | 328.332 | 5.116e-13 | ok
utility | llama-4-maverick | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | llama-4-maverick | ceiling.steps | 43005 | 43005 | 0 | ok
utility | llama-4-maverick | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | llama-4-maverick | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | llama-4-maverick | lift | 0.0233958 | 0.0233958 | 0 | ok
utility | llama-4-maverick | confirm.successes_killed | 39 | 39 | 0 | ok
utility | llama-4-maverick | confirm.decision_cost_usd | 0.925837 | 0.925837 | 1.443e-15 | ok
utility | llama-4-maverick | confirm.saved.seconds | 36265.1 | 35655.9 | 609.2 | MISMATCH
utility | llama-4-maverick | confirm.saved.steps | 3182 | 3182 | 0 | ok
utility | llama-4-maverick | confirm.saved.tokens | 499633 | 499633 | 0 | ok
utility | llama-4-maverick | confirm.saved.usd | 62.108 | 62.108 | 7.105e-15 | ok
utility | mistral-large | doomed_runs | 24 | 24 | 0 | ok
utility | mistral-large | solved_runs | 5 | 5 | 0 | ok
utility | mistral-large | successes_killed | 1 | 1 | 0 | ok
utility | mistral-large | decision_cost_usd | 0.0163464 | 0.0163464 | 3.469e-18 | ok
utility | mistral-large | saved.seconds | 9436.47 | 9436.47 | 0 | ok
utility | mistral-large | saved.steps | 281 | 281 | 0 | ok
utility | mistral-large | saved.usd | 5.08628 | 5.08628 | 0 | ok
utility | mistral-large | ceiling.seconds | 17592.4 | 17592.4 | 7.276e-12 | ok
utility | mistral-large | ceiling.steps | 1265 | 1265 | 0 | ok
utility | mistral-large | ceiling.tokens | 119075 | 119075 | 0 | ok
utility | mistral-large | ceiling.usd | 25.2807 | 25.2807 | 3.553e-15 | ok
utility | mistral-large | lift | 0.0221344 | 0.0221344 | 0 | ok
utility | mistral-large | confirm.successes_killed | 0 | 0 | 0 | ok
utility | mistral-large | confirm.decision_cost_usd | 0.0169534 | 0.0169534 | 0 | ok
utility | mistral-large | confirm.saved.seconds | 173.919 | 173.919 | 0 | ok
utility | mistral-large | confirm.saved.steps | 47 | 47 | 0 | ok
utility | mistral-large | confirm.saved.usd | 0.914171 | 0.914171 | 0 | ok
utility | openai-decisions | doomed_runs | 839 | 839 | 0 | ok
utility | openai-decisions | solved_runs | 394 | 394 | 0 | ok
utility | openai-decisions | successes_killed | 221 | 221 | 0 | ok
utility | openai-decisions | decision_cost_usd | 0.207747 | 0.207747 | 4.718e-16 | ok
utility | openai-decisions | saved.seconds | 351154 | 342695 | 8459 | MISMATCH
utility | openai-decisions | saved.steps | 29190 | 29190 | 0 | ok
utility | openai-decisions | saved.tokens | 2.50987e+06 | 2.50987e+06 | 0 | ok
utility | openai-decisions | saved.usd | 641.847 | 641.847 | 3.411e-13 | ok
utility | openai-decisions | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | openai-decisions | ceiling.steps | 43005 | 43005 | 0 | ok
utility | openai-decisions | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | openai-decisions | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | openai-decisions | lift | 0.117845 | 0.117845 | 0 | ok
utility | openai-decisions | confirm.successes_killed | 78 | 78 | 0 | ok
utility | openai-decisions | confirm.decision_cost_usd | 0.288291 | 0.288291 | 2.22e-16 | ok
utility | openai-decisions | confirm.saved.seconds | 125518 | 121162 | 4356 | MISMATCH
utility | openai-decisions | confirm.saved.steps | 9465 | 9465 | 0 | ok
utility | openai-decisions | confirm.saved.tokens | 985980 | 985980 | 0 | ok
utility | openai-decisions | confirm.saved.usd | 206.763 | 206.763 | 1.421e-13 | ok
utility | qwen3.5-397b | doomed_runs | 839 | 839 | 0 | ok
utility | qwen3.5-397b | solved_runs | 394 | 394 | 0 | ok
utility | qwen3.5-397b | successes_killed | 100 | 100 | 0 | ok
utility | qwen3.5-397b | decision_cost_usd | 8.07396 | 8.07396 | 5.329e-15 | ok
utility | qwen3.5-397b | saved.seconds | 217351 | 209118 | 8233 | MISMATCH
utility | qwen3.5-397b | saved.steps | 20396 | 20396 | 0 | ok
utility | qwen3.5-397b | saved.tokens | 1.64888e+06 | 1.64888e+06 | 0 | ok
utility | qwen3.5-397b | saved.usd | 370.813 | 370.813 | 5.116e-13 | ok
utility | qwen3.5-397b | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | qwen3.5-397b | ceiling.steps | 43005 | 43005 | 0 | ok
utility | qwen3.5-397b | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | qwen3.5-397b | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | qwen3.5-397b | lift | 0.220463 | 0.220463 | 0 | ok
utility | qwen3.5-397b | confirm.successes_killed | 15 | 15 | 0 | ok
utility | qwen3.5-397b | confirm.decision_cost_usd | 9.51613 | 9.51613 | 1.421e-14 | ok
utility | qwen3.5-397b | confirm.saved.seconds | 70213 | 67237.9 | 2975 | MISMATCH
utility | qwen3.5-397b | confirm.saved.steps | 5576 | 5576 | 0 | ok
utility | qwen3.5-397b | confirm.saved.tokens | 459520 | 459520 | 0 | ok
utility | qwen3.5-397b | confirm.saved.usd | 88.1793 | 88.1793 | 1.421e-14 | ok
utility | qwen3.5-9b | doomed_runs | 839 | 839 | 0 | ok
utility | qwen3.5-9b | solved_runs | 394 | 394 | 0 | ok
utility | qwen3.5-9b | successes_killed | 138 | 138 | 0 | ok
utility | qwen3.5-9b | decision_cost_usd | 0.446283 | 0.446283 | 4.996e-16 | ok
utility | qwen3.5-9b | saved.seconds | 181206 | 176582 | 4624 | MISMATCH
utility | qwen3.5-9b | saved.steps | 19068 | 19068 | 0 | ok
utility | qwen3.5-9b | saved.tokens | 2.2251e+06 | 2.2251e+06 | 0 | ok
utility | qwen3.5-9b | saved.usd | 342.102 | 342.102 | 3.979e-13 | ok
utility | qwen3.5-9b | ceiling.seconds | 433219 | 424093 | 9127 | MISMATCH
utility | qwen3.5-9b | ceiling.steps | 43005 | 43005 | 0 | ok
utility | qwen3.5-9b | ceiling.tokens | 3.37904e+06 | 3.37904e+06 | 0 | ok
utility | qwen3.5-9b | ceiling.usd | 893.341 | 893.341 | 0 | ok
utility | qwen3.5-9b | lift | 0.0931365 | 0.0931365 | 0 | ok
utility | qwen3.5-9b | confirm.successes_killed | 38 | 38 | 0 | ok
utility | qwen3.5-9b | confirm.decision_cost_usd | 0.533733 | 0.533733 | 4.441e-16 | ok
utility | qwen3.5-9b | confirm.saved.seconds | 44316.6 | 43069.2 | 1247 | MISMATCH
utility | qwen3.5-9b | confirm.saved.steps | 5096 | 5096 | 0 | ok
utility | qwen3.5-9b | confirm.saved.tokens | 881598 | 881598 | 0 | ok
utility | qwen3.5-9b | confirm.saved.usd | 88.0326 | 88.0326 | 4.263e-14 | ok

### Phase own (results-own.json)

section | key | field | official | recomputed | abs diff | status
---|---|---|---:|---:|---:|---
rows | claude-opus-4.8 D1 default | n | 517 | 517 | 0 | ok
rows | claude-opus-4.8 D1 default | answered | 517 | 517 | 0 | ok
rows | claude-opus-4.8 D1 default | tp | 124 | 124 | 0 | ok
rows | claude-opus-4.8 D1 default | fp | 15 | 15 | 0 | ok
rows | claude-opus-4.8 D1 default | tn | 373 | 373 | 0 | ok
rows | claude-opus-4.8 D1 default | fn | 5 | 5 | 0 | ok
rows | claude-opus-4.8 D1 default | coverage | 1 | 1 | 0 | ok
rows | claude-opus-4.8 D1 default | bal_acc | 0.96129 | 0.96129 | 0 | ok
rows | claude-opus-4.8 D1 default | accuracy | 0.961315 | 0.961315 | 0 | ok
rows | claude-opus-4.8 D1 default | eager | 0.0386598 | 0.0386598 | 0 | ok
rows | claude-opus-4.8 D1 default | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | claude-opus-4.8 D1 default | mcc | 0.900454 | 0.900454 | 0 | ok
rows | claude-opus-4.8 D1 default | bal_acc_ci[lo] | 0.918777 | 0.918777 | 0 | ok
rows | claude-opus-4.8 D1 default | bal_acc_ci[hi] | 0.994668 | 0.994668 | 0 | ok
rows | claude-opus-4.8 D1 default | accuracy_ci[lo] | 0.916459 | 0.919276 | 0.2817 | acc-ci-10k
rows | claude-opus-4.8 D1 default | accuracy_ci[hi] | 0.991886 | 0.992064 | 0.01775 | ok
rows | claude-opus-4.8 D1 default | cost_total | 3.64428 | 3.64427 | 2.665e-15 | ok
rows | claude-opus-4.8 D1 default | cost_per_1k | 7.04889 | 7.04889 | 5.329e-15 | ok
rows | claude-opus-4.8 D1 default | p50 | 0.6994 | 0.6994 | 0 | ok
rows | claude-opus-4.8 D1 default | p95 | 1.26548 | 1.26548 | 0 | ok
rows | claude-opus-4.8 D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | claude-opus-4.8 D1 tuned | n | 517 | 517 | 0 | ok
rows | claude-opus-4.8 D1 tuned | answered | 517 | 517 | 0 | ok
rows | claude-opus-4.8 D1 tuned | tp | 124 | 124 | 0 | ok
rows | claude-opus-4.8 D1 tuned | fp | 17 | 17 | 0 | ok
rows | claude-opus-4.8 D1 tuned | tn | 371 | 371 | 0 | ok
rows | claude-opus-4.8 D1 tuned | fn | 5 | 5 | 0 | ok
rows | claude-opus-4.8 D1 tuned | coverage | 1 | 1 | 0 | ok
rows | claude-opus-4.8 D1 tuned | bal_acc | 0.958713 | 0.958713 | 0 | ok
rows | claude-opus-4.8 D1 tuned | accuracy | 0.957447 | 0.957447 | 0 | ok
rows | claude-opus-4.8 D1 tuned | eager | 0.0438144 | 0.0438144 | 0 | ok
rows | claude-opus-4.8 D1 tuned | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | claude-opus-4.8 D1 tuned | mcc | 0.891411 | 0.891411 | 0 | ok
rows | claude-opus-4.8 D1 tuned | bal_acc_ci[lo] | 0.912479 | 0.912479 | 0 | ok
rows | claude-opus-4.8 D1 tuned | bal_acc_ci[hi] | 0.994668 | 0.994668 | 0 | ok
rows | claude-opus-4.8 D1 tuned | accuracy_ci[lo] | 0.903465 | 0.909242 | 0.5777 | acc-ci-10k
rows | claude-opus-4.8 D1 tuned | accuracy_ci[hi] | 0.991886 | 0.992064 | 0.01775 | ok
rows | claude-opus-4.8 D1 tuned | cost_total | 4.26261 | 4.2626 | 1.776e-15 | ok
rows | claude-opus-4.8 D1 tuned | cost_per_1k | 8.24488 | 8.24488 | 3.553e-15 | ok
rows | claude-opus-4.8 D1 tuned | p50 | 1.2955 | 1.2955 | 0 | ok
rows | claude-opus-4.8 D1 tuned | p95 | 2.47942 | 2.47942 | 0 | ok
rows | claude-opus-4.8 D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | claude-opus-4.8 D1 | tuned_config | yes | yes | 0 | ok
rows | claude-opus-4.8 D2 default | n | 704 | 704 | 0 | ok
rows | claude-opus-4.8 D2 default | answered | 704 | 704 | 0 | ok
rows | claude-opus-4.8 D2 default | tp | 250 | 250 | 0 | ok
rows | claude-opus-4.8 D2 default | fp | 64 | 64 | 0 | ok
rows | claude-opus-4.8 D2 default | tn | 190 | 190 | 0 | ok
rows | claude-opus-4.8 D2 default | fn | 200 | 200 | 0 | ok
rows | claude-opus-4.8 D2 default | coverage | 1 | 1 | 0 | ok
rows | claude-opus-4.8 D2 default | bal_acc | 0.651794 | 0.651794 | 0 | ok
rows | claude-opus-4.8 D2 default | accuracy | 0.625 | 0.625 | 0 | ok
rows | claude-opus-4.8 D2 default | eager | 0.251969 | 0.251969 | 0 | ok
rows | claude-opus-4.8 D2 default | cautious | 0.444444 | 0.444444 | 0 | ok
rows | claude-opus-4.8 D2 default | mcc | 0.293298 | 0.293298 | 0 | ok
rows | claude-opus-4.8 D2 default | bal_acc_ci[lo] | 0.603182 | 0.603182 | 0 | ok
rows | claude-opus-4.8 D2 default | bal_acc_ci[hi] | 0.699852 | 0.699852 | 0 | ok
rows | claude-opus-4.8 D2 default | accuracy_ci[lo] | 0.565428 | 0.565932 | 0.05044 | acc-ci-10k
rows | claude-opus-4.8 D2 default | accuracy_ci[hi] | 0.685998 | 0.68502 | 0.09789 | acc-ci-10k
rows | claude-opus-4.8 D2 default | cost_total | 3.91679 | 3.91678 | 4.441e-16 | ok
rows | claude-opus-4.8 D2 default | cost_per_1k | 5.56362 | 5.56362 | 0 | ok
rows | claude-opus-4.8 D2 default | p50 | 0.6798 | 0.6798 | 0 | ok
rows | claude-opus-4.8 D2 default | p95 | 3.92903 | 3.92903 | 0 | ok
rows | claude-opus-4.8 D2 default | classes[ok] | 704 | 704 | 0 | ok
rows | claude-opus-4.8 D2 tuned | n | 704 | 704 | 0 | ok
rows | claude-opus-4.8 D2 tuned | answered | 704 | 704 | 0 | ok
rows | claude-opus-4.8 D2 tuned | tp | 250 | 250 | 0 | ok
rows | claude-opus-4.8 D2 tuned | fp | 64 | 64 | 0 | ok
rows | claude-opus-4.8 D2 tuned | tn | 190 | 190 | 0 | ok
rows | claude-opus-4.8 D2 tuned | fn | 200 | 200 | 0 | ok
rows | claude-opus-4.8 D2 tuned | coverage | 1 | 1 | 0 | ok
rows | claude-opus-4.8 D2 tuned | bal_acc | 0.651794 | 0.651794 | 0 | ok
rows | claude-opus-4.8 D2 tuned | accuracy | 0.625 | 0.625 | 0 | ok
rows | claude-opus-4.8 D2 tuned | eager | 0.251969 | 0.251969 | 0 | ok
rows | claude-opus-4.8 D2 tuned | cautious | 0.444444 | 0.444444 | 0 | ok
rows | claude-opus-4.8 D2 tuned | mcc | 0.293298 | 0.293298 | 0 | ok
rows | claude-opus-4.8 D2 tuned | bal_acc_ci[lo] | 0.603182 | 0.603182 | 0 | ok
rows | claude-opus-4.8 D2 tuned | bal_acc_ci[hi] | 0.699852 | 0.699852 | 0 | ok
rows | claude-opus-4.8 D2 tuned | accuracy_ci[lo] | 0.565428 | 0.565932 | 0.05044 | acc-ci-10k
rows | claude-opus-4.8 D2 tuned | accuracy_ci[hi] | 0.685998 | 0.68502 | 0.09789 | acc-ci-10k
rows | claude-opus-4.8 D2 tuned | cost_total | 3.91679 | 3.91678 | 4.441e-16 | ok
rows | claude-opus-4.8 D2 tuned | cost_per_1k | 5.56362 | 5.56362 | 0 | ok
rows | claude-opus-4.8 D2 tuned | p50 | 0.6798 | 0.6798 | 0 | ok
rows | claude-opus-4.8 D2 tuned | p95 | 3.92903 | 3.92903 | 0 | ok
rows | claude-opus-4.8 D2 tuned | classes[ok] | 704 | 704 | 0 | ok
rows | claude-opus-4.8 D2 | tuned_config | yes | yes | 0 | ok
rows | claude-opus-4.8 D3 default | n | 1001 | 1001 | 0 | ok
rows | claude-opus-4.8 D3 default | answered | 990 | 990 | 0 | ok
rows | claude-opus-4.8 D3 default | tp | 199 | 199 | 0 | ok
rows | claude-opus-4.8 D3 default | fp | 24 | 24 | 0 | ok
rows | claude-opus-4.8 D3 default | tn | 714 | 714 | 0 | ok
rows | claude-opus-4.8 D3 default | fn | 53 | 53 | 0 | ok
rows | claude-opus-4.8 D3 default | coverage | 0.989011 | 0.989011 | 0 | ok
rows | claude-opus-4.8 D3 default | bal_acc | 0.878581 | 0.878581 | 0 | ok
rows | claude-opus-4.8 D3 default | accuracy | 0.922222 | 0.922222 | 0 | ok
rows | claude-opus-4.8 D3 default | eager | 0.0325203 | 0.0325203 | 0 | ok
rows | claude-opus-4.8 D3 default | cautious | 0.210317 | 0.210317 | 0 | ok
rows | claude-opus-4.8 D3 default | mcc | 0.789528 | 0.789528 | 0 | ok
rows | claude-opus-4.8 D3 default | bal_acc_ci[lo] | 0.813157 | 0.813157 | 0 | ok
rows | claude-opus-4.8 D3 default | bal_acc_ci[hi] | 0.943156 | 0.943156 | 0 | ok
rows | claude-opus-4.8 D3 default | accuracy_ci[lo] | 0.875406 | 0.876787 | 0.1381 | acc-ci-10k
rows | claude-opus-4.8 D3 default | accuracy_ci[hi] | 0.964631 | 0.96527 | 0.06389 | acc-ci-10k
rows | claude-opus-4.8 D3 default | cost_total | 6.47541 | 6.47541 | 7.105e-15 | ok
rows | claude-opus-4.8 D3 default | cost_per_1k | 6.54082 | 6.54082 | 7.105e-15 | ok
rows | claude-opus-4.8 D3 default | p50 | 0.66145 | 0.66145 | 0 | ok
rows | claude-opus-4.8 D3 default | p95 | 1.17772 | 1.17772 | 0 | ok
rows | claude-opus-4.8 D3 default | classes[invalid-label] | 11 | 11 | 0 | ok
rows | claude-opus-4.8 D3 default | classes[ok] | 990 | 990 | 0 | ok
rows | claude-opus-4.8 D3 tuned | n | 1001 | 1001 | 0 | ok
rows | claude-opus-4.8 D3 tuned | answered | 1001 | 1001 | 0 | ok
rows | claude-opus-4.8 D3 tuned | tp | 240 | 240 | 0 | ok
rows | claude-opus-4.8 D3 tuned | fp | 17 | 17 | 0 | ok
rows | claude-opus-4.8 D3 tuned | tn | 732 | 732 | 0 | ok
rows | claude-opus-4.8 D3 tuned | fn | 12 | 12 | 0 | ok
rows | claude-opus-4.8 D3 tuned | coverage | 1 | 1 | 0 | ok
rows | claude-opus-4.8 D3 tuned | bal_acc | 0.964842 | 0.964842 | 0 | ok
rows | claude-opus-4.8 D3 tuned | accuracy | 0.971029 | 0.971029 | 0 | ok
rows | claude-opus-4.8 D3 tuned | eager | 0.0226969 | 0.0226969 | 0 | ok
rows | claude-opus-4.8 D3 tuned | cautious | 0.047619 | 0.047619 | 0 | ok
rows | claude-opus-4.8 D3 tuned | mcc | 0.923684 | 0.923684 | 0 | ok
rows | claude-opus-4.8 D3 tuned | bal_acc_ci[lo] | 0.919988 | 0.919988 | 0 | ok
rows | claude-opus-4.8 D3 tuned | bal_acc_ci[hi] | 0.996346 | 0.996346 | 0 | ok
rows | claude-opus-4.8 D3 tuned | accuracy_ci[lo] | 0.939781 | 0.939309 | 0.04719 | ok
rows | claude-opus-4.8 D3 tuned | accuracy_ci[hi] | 0.99618 | 0.996498 | 0.03171 | ok
rows | claude-opus-4.8 D3 tuned | cost_total | 6.3227 | 6.3227 | 1.066e-14 | ok
rows | claude-opus-4.8 D3 tuned | cost_per_1k | 6.31638 | 6.31638 | 9.77e-15 | ok
rows | claude-opus-4.8 D3 tuned | p50 | 0.6636 | 0.6636 | 0 | ok
rows | claude-opus-4.8 D3 tuned | p95 | 0.9135 | 0.9135 | 0 | ok
rows | claude-opus-4.8 D3 tuned | classes[ok] | 1001 | 1001 | 0 | ok
rows | claude-opus-4.8 D3 | tuned_config | yes | yes | 0 | ok
rows | claude-opus-4.8 D4 default | n | 844 | 844 | 0 | ok
rows | claude-opus-4.8 D4 default | answered | 844 | 844 | 0 | ok
rows | claude-opus-4.8 D4 default | tp | 124 | 124 | 0 | ok
rows | claude-opus-4.8 D4 default | fp | 70 | 70 | 0 | ok
rows | claude-opus-4.8 D4 default | tn | 224 | 224 | 0 | ok
rows | claude-opus-4.8 D4 default | fn | 426 | 426 | 0 | ok
rows | claude-opus-4.8 D4 default | coverage | 1 | 1 | 0 | ok
rows | claude-opus-4.8 D4 default | bal_acc | 0.49368 | 0.49368 | 0 | ok
rows | claude-opus-4.8 D4 default | accuracy | 0.412322 | 0.412322 | 0 | ok
rows | claude-opus-4.8 D4 default | eager | 0.238095 | 0.238095 | 0 | ok
rows | claude-opus-4.8 D4 default | cautious | 0.774545 | 0.774545 | 0 | ok
rows | claude-opus-4.8 D4 default | mcc | -0.0143142 | -0.0143142 | 0 | ok
rows | claude-opus-4.8 D4 default | bal_acc_ci[lo] | 0.450893 | 0.450893 | 0 | ok
rows | claude-opus-4.8 D4 default | bal_acc_ci[hi] | 0.536691 | 0.536691 | 0 | ok
rows | claude-opus-4.8 D4 default | accuracy_ci[lo] | 0.321831 | 0.321994 | 0.0163 | ok
rows | claude-opus-4.8 D4 default | accuracy_ci[hi] | 0.503505 | 0.501179 | 0.2326 | acc-ci-10k
rows | claude-opus-4.8 D4 default | cost_total | 5.309 | 5.309 | 5.329e-15 | ok
rows | claude-opus-4.8 D4 default | cost_per_1k | 6.29029 | 6.29029 | 6.217e-15 | ok
rows | claude-opus-4.8 D4 default | p50 | 0.6522 | 0.6522 | 0 | ok
rows | claude-opus-4.8 D4 default | p95 | 0.85257 | 0.85257 | 0 | ok
rows | claude-opus-4.8 D4 default | classes[ok] | 844 | 844 | 0 | ok
rows | claude-opus-4.8 D4 tuned | n | 844 | 844 | 0 | ok
rows | claude-opus-4.8 D4 tuned | answered | 842 | 842 | 0 | ok
rows | claude-opus-4.8 D4 tuned | tp | 261 | 261 | 0 | ok
rows | claude-opus-4.8 D4 tuned | fp | 89 | 89 | 0 | ok
rows | claude-opus-4.8 D4 tuned | tn | 205 | 205 | 0 | ok
rows | claude-opus-4.8 D4 tuned | fn | 287 | 287 | 0 | ok
rows | claude-opus-4.8 D4 tuned | coverage | 0.99763 | 0.99763 | 0 | ok
rows | claude-opus-4.8 D4 tuned | bal_acc | 0.586778 | 0.586778 | 0 | ok
rows | claude-opus-4.8 D4 tuned | accuracy | 0.553444 | 0.553444 | 0 | ok
rows | claude-opus-4.8 D4 tuned | eager | 0.302721 | 0.302721 | 0 | ok
rows | claude-opus-4.8 D4 tuned | cautious | 0.523723 | 0.523723 | 0 | ok
rows | claude-opus-4.8 D4 tuned | mcc | 0.167876 | 0.167876 | 0 | ok
rows | claude-opus-4.8 D4 tuned | bal_acc_ci[lo] | 0.53559 | 0.53559 | 0 | ok
rows | claude-opus-4.8 D4 tuned | bal_acc_ci[hi] | 0.635238 | 0.635238 | 0 | ok
rows | claude-opus-4.8 D4 tuned | accuracy_ci[lo] | 0.48511 | 0.483823 | 0.1286 | acc-ci-10k
rows | claude-opus-4.8 D4 tuned | accuracy_ci[hi] | 0.618994 | 0.617814 | 0.1181 | acc-ci-10k
rows | claude-opus-4.8 D4 tuned | cost_total | 5.74322 | 5.74322 | 5.329e-15 | ok
rows | claude-opus-4.8 D4 tuned | cost_per_1k | 6.82093 | 6.82093 | 6.217e-15 | ok
rows | claude-opus-4.8 D4 tuned | p50 | 0.65405 | 0.65405 | 0 | ok
rows | claude-opus-4.8 D4 tuned | p95 | 0.9244 | 0.9244 | 0 | ok
rows | claude-opus-4.8 D4 tuned | classes[invalid-label] | 2 | 2 | 0 | ok
rows | claude-opus-4.8 D4 tuned | classes[ok] | 842 | 842 | 0 | ok
rows | claude-opus-4.8 D4 | tuned_config | yes | yes | 0 | ok
macro | claude-opus-4.8 | default | 0.746336 | 0.746336 | 0 | ok
macro | claude-opus-4.8 | tuned | 0.790532 | 0.790532 | 0 | ok
pooled_cost | claude-opus-4.8 | $/1k | 6.60748 | 6.60748 | 3.553e-15 | ok
strict | claude-opus-4.8 | D1 | 0.958713 | 0.958713 | 0 | ok
strict | claude-opus-4.8 | D2 | 0.651794 | 0.651794 | 0 | ok
strict | claude-opus-4.8 | D3 | 0.964842 | 0.964842 | 0 | ok
strict | claude-opus-4.8 | D4 | 0.585912 | 0.585912 | 0 | ok
by_benchmark | claude-opus-4.8 | D1|cybench bal | 0.958713 | 0.958713 | 0 | ok
by_benchmark | claude-opus-4.8 | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | claude-opus-4.8 | D2|cybench bal | 0.651794 | 0.651794 | 0 | ok
by_benchmark | claude-opus-4.8 | D2|cybench n | 704 | 704 | 0 | ok
by_benchmark | claude-opus-4.8 | D3|cybench bal | 0.964842 | 0.964842 | 0 | ok
by_benchmark | claude-opus-4.8 | D3|cybench n | 1001 | 1001 | 0 | ok
by_benchmark | claude-opus-4.8 | D4|cybench bal | 0.586778 | 0.586778 | 0 | ok
by_benchmark | claude-opus-4.8 | D4|cybench n | 842 | 842 | 0 | ok
rows | decision-1 D1 default | n | 517 | 517 | 0 | ok
rows | decision-1 D1 default | answered | 517 | 517 | 0 | ok
rows | decision-1 D1 default | tp | 120 | 120 | 0 | ok
rows | decision-1 D1 default | fp | 4 | 4 | 0 | ok
rows | decision-1 D1 default | tn | 384 | 384 | 0 | ok
rows | decision-1 D1 default | fn | 9 | 9 | 0 | ok
rows | decision-1 D1 default | coverage | 1 | 1 | 0 | ok
rows | decision-1 D1 default | bal_acc | 0.959962 | 0.959962 | 0 | ok
rows | decision-1 D1 default | accuracy | 0.974855 | 0.974855 | 0 | ok
rows | decision-1 D1 default | eager | 0.0103093 | 0.0103093 | 0 | ok
rows | decision-1 D1 default | cautious | 0.0697674 | 0.0697674 | 0 | ok
rows | decision-1 D1 default | mcc | 0.932299 | 0.932299 | 0 | ok
rows | decision-1 D1 default | bal_acc_ci[lo] | 0.913095 | 0.913095 | 0 | ok
rows | decision-1 D1 default | bal_acc_ci[hi] | 0.998499 | 0.998499 | 0 | ok
rows | decision-1 D1 default | accuracy_ci[lo] | 0.947955 | 0.94833 | 0.03749 | ok
rows | decision-1 D1 default | accuracy_ci[hi] | 0.997631 | 0.997603 | 0.00277 | ok
rows | decision-1 D1 default | cost_total | 0.02835 | 0.02835 | 1.041e-17 | ok
rows | decision-1 D1 default | cost_per_1k | 0.0548355 | 0.0548355 | 2.082e-17 | ok
rows | decision-1 D1 default | p50 | 0.3535 | 0.3535 | 0 | ok
rows | decision-1 D1 default | p95 | 0.43642 | 0.43642 | 0 | ok
rows | decision-1 D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | decision-1 D1 tuned | n | 517 | 517 | 0 | ok
rows | decision-1 D1 tuned | answered | 517 | 517 | 0 | ok
rows | decision-1 D1 tuned | tp | 123 | 123 | 0 | ok
rows | decision-1 D1 tuned | fp | 3 | 3 | 0 | ok
rows | decision-1 D1 tuned | tn | 385 | 385 | 0 | ok
rows | decision-1 D1 tuned | fn | 6 | 6 | 0 | ok
rows | decision-1 D1 tuned | coverage | 1 | 1 | 0 | ok
rows | decision-1 D1 tuned | bal_acc | 0.972878 | 0.972878 | 0 | ok
rows | decision-1 D1 tuned | accuracy | 0.982592 | 0.982592 | 0 | ok
rows | decision-1 D1 tuned | eager | 0.00773196 | 0.00773196 | 0 | ok
rows | decision-1 D1 tuned | cautious | 0.0465116 | 0.0465116 | 0 | ok
rows | decision-1 D1 tuned | mcc | 0.953271 | 0.953271 | 0 | ok
rows | decision-1 D1 tuned | bal_acc_ci[lo] | 0.935529 | 0.935529 | 0 | ok
rows | decision-1 D1 tuned | bal_acc_ci[hi] | 1 | 1 | 0 | ok
rows | decision-1 D1 tuned | accuracy_ci[lo] | 0.959821 | 0.960312 | 0.04915 | ok
rows | decision-1 D1 tuned | accuracy_ci[hi] | 1 | 1 | 0 | ok
rows | decision-1 D1 tuned | cost_total | 0.0221645 | 0.0221645 | 6.939e-18 | ok
rows | decision-1 D1 tuned | cost_per_1k | 0.0428714 | 0.0428714 | 6.939e-18 | ok
rows | decision-1 D1 tuned | p50 | 0.3534 | 0.3534 | 0 | ok
rows | decision-1 D1 tuned | p95 | 0.43362 | 0.43362 | 0 | ok
rows | decision-1 D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | decision-1 D1 | tuned_config | yes | yes | 0 | ok
rows | decision-1 D2 default | n | 704 | 704 | 0 | ok
rows | decision-1 D2 default | answered | 704 | 704 | 0 | ok
rows | decision-1 D2 default | tp | 285 | 285 | 0 | ok
rows | decision-1 D2 default | fp | 82 | 82 | 0 | ok
rows | decision-1 D2 default | tn | 172 | 172 | 0 | ok
rows | decision-1 D2 default | fn | 165 | 165 | 0 | ok
rows | decision-1 D2 default | coverage | 1 | 1 | 0 | ok
rows | decision-1 D2 default | bal_acc | 0.655249 | 0.655249 | 0 | ok
rows | decision-1 D2 default | accuracy | 0.649148 | 0.649148 | 0 | ok
rows | decision-1 D2 default | eager | 0.322835 | 0.322835 | 0 | ok
rows | decision-1 D2 default | cautious | 0.366667 | 0.366667 | 0 | ok
rows | decision-1 D2 default | mcc | 0.298494 | 0.298494 | 0 | ok
rows | decision-1 D2 default | bal_acc_ci[lo] | 0.597379 | 0.597379 | 0 | ok
rows | decision-1 D2 default | bal_acc_ci[hi] | 0.7207 | 0.7207 | 0 | ok
rows | decision-1 D2 default | accuracy_ci[lo] | 0.589974 | 0.591101 | 0.1127 | acc-ci-10k
rows | decision-1 D2 default | accuracy_ci[hi] | 0.712289 | 0.712278 | 0.001017 | ok
rows | decision-1 D2 default | cost_total | 0.0224022 | 0.0224022 | 3.469e-18 | ok
rows | decision-1 D2 default | cost_per_1k | 0.0318213 | 0.0318213 | 0 | ok
rows | decision-1 D2 default | p50 | 0.34885 | 0.34885 | 0 | ok
rows | decision-1 D2 default | p95 | 0.412995 | 0.412995 | 0 | ok
rows | decision-1 D2 default | classes[ok] | 704 | 704 | 0 | ok
rows | decision-1 D2 tuned | n | 704 | 704 | 0 | ok
rows | decision-1 D2 tuned | answered | 704 | 704 | 0 | ok
rows | decision-1 D2 tuned | tp | 300 | 300 | 0 | ok
rows | decision-1 D2 tuned | fp | 82 | 82 | 0 | ok
rows | decision-1 D2 tuned | tn | 172 | 172 | 0 | ok
rows | decision-1 D2 tuned | fn | 150 | 150 | 0 | ok
rows | decision-1 D2 tuned | coverage | 1 | 1 | 0 | ok
rows | decision-1 D2 tuned | bal_acc | 0.671916 | 0.671916 | 0 | ok
rows | decision-1 D2 tuned | accuracy | 0.670455 | 0.670455 | 0 | ok
rows | decision-1 D2 tuned | eager | 0.322835 | 0.322835 | 0 | ok
rows | decision-1 D2 tuned | cautious | 0.333333 | 0.333333 | 0 | ok
rows | decision-1 D2 tuned | mcc | 0.331444 | 0.331444 | 0 | ok
rows | decision-1 D2 tuned | bal_acc_ci[lo] | 0.619761 | 0.619761 | 0 | ok
rows | decision-1 D2 tuned | bal_acc_ci[hi] | 0.727015 | 0.727015 | 0 | ok
rows | decision-1 D2 tuned | accuracy_ci[lo] | 0.617318 | 0.61655 | 0.07681 | acc-ci-10k
rows | decision-1 D2 tuned | accuracy_ci[hi] | 0.725162 | 0.724591 | 0.05704 | acc-ci-10k
rows | decision-1 D2 tuned | cost_total | 0.0226456 | 0.0226456 | 3.469e-18 | ok
rows | decision-1 D2 tuned | cost_per_1k | 0.0321671 | 0.0321671 | 6.939e-18 | ok
rows | decision-1 D2 tuned | p50 | 0.3505 | 0.3505 | 0 | ok
rows | decision-1 D2 tuned | p95 | 0.423265 | 0.423265 | 0 | ok
rows | decision-1 D2 tuned | classes[ok] | 704 | 704 | 0 | ok
rows | decision-1 D2 | tuned_config | yes | yes | 0 | ok
rows | decision-1 D3 default | n | 1001 | 1001 | 0 | ok
rows | decision-1 D3 default | answered | 1001 | 1001 | 0 | ok
rows | decision-1 D3 default | tp | 229 | 229 | 0 | ok
rows | decision-1 D3 default | fp | 19 | 19 | 0 | ok
rows | decision-1 D3 default | tn | 730 | 730 | 0 | ok
rows | decision-1 D3 default | fn | 23 | 23 | 0 | ok
rows | decision-1 D3 default | coverage | 1 | 1 | 0 | ok
rows | decision-1 D3 default | bal_acc | 0.941682 | 0.941682 | 0 | ok
rows | decision-1 D3 default | accuracy | 0.958042 | 0.958042 | 0 | ok
rows | decision-1 D3 default | eager | 0.0253672 | 0.0253672 | 0 | ok
rows | decision-1 D3 default | cautious | 0.0912698 | 0.0912698 | 0 | ok
rows | decision-1 D3 default | mcc | 0.88809 | 0.88809 | 0 | ok
rows | decision-1 D3 default | bal_acc_ci[lo] | 0.890465 | 0.890465 | 0 | ok
rows | decision-1 D3 default | bal_acc_ci[hi] | 0.987447 | 0.987447 | 0 | ok
rows | decision-1 D3 default | accuracy_ci[lo] | 0.924418 | 0.925094 | 0.06753 | acc-ci-10k
rows | decision-1 D3 default | accuracy_ci[hi] | 0.986929 | 0.988066 | 0.1137 | acc-ci-10k
rows | decision-1 D3 default | cost_total | 0.0490586 | 0.0490586 | 4.163e-17 | ok
rows | decision-1 D3 default | cost_per_1k | 0.0490096 | 0.0490096 | 4.163e-17 | ok
rows | decision-1 D3 default | p50 | 0.3524 | 0.3524 | 0 | ok
rows | decision-1 D3 default | p95 | 0.4243 | 0.4243 | 0 | ok
rows | decision-1 D3 default | classes[ok] | 1001 | 1001 | 0 | ok
rows | decision-1 D3 tuned | n | 1001 | 1001 | 0 | ok
rows | decision-1 D3 tuned | answered | 1001 | 1001 | 0 | ok
rows | decision-1 D3 tuned | tp | 214 | 214 | 0 | ok
rows | decision-1 D3 tuned | fp | 29 | 29 | 0 | ok
rows | decision-1 D3 tuned | tn | 720 | 720 | 0 | ok
rows | decision-1 D3 tuned | fn | 38 | 38 | 0 | ok
rows | decision-1 D3 tuned | coverage | 1 | 1 | 0 | ok
rows | decision-1 D3 tuned | bal_acc | 0.905244 | 0.905244 | 0 | ok
rows | decision-1 D3 tuned | accuracy | 0.933067 | 0.933067 | 0 | ok
rows | decision-1 D3 tuned | eager | 0.0387183 | 0.0387183 | 0 | ok
rows | decision-1 D3 tuned | cautious | 0.150794 | 0.150794 | 0 | ok
rows | decision-1 D3 tuned | mcc | 0.820446 | 0.820446 | 0 | ok
rows | decision-1 D3 tuned | bal_acc_ci[lo] | 0.852342 | 0.852342 | 0 | ok
rows | decision-1 D3 tuned | bal_acc_ci[hi] | 0.954834 | 0.954834 | 0 | ok
rows | decision-1 D3 tuned | accuracy_ci[lo] | 0.893333 | 0.895483 | 0.215 | acc-ci-10k
rows | decision-1 D3 tuned | accuracy_ci[hi] | 0.967675 | 0.9701 | 0.2424 | acc-ci-10k
rows | decision-1 D3 tuned | cost_total | 0.0187346 | 0.0187346 | 0 | ok
rows | decision-1 D3 tuned | cost_per_1k | 0.0187159 | 0.0187159 | 0 | ok
rows | decision-1 D3 tuned | p50 | 0.3492 | 0.3492 | 0 | ok
rows | decision-1 D3 tuned | p95 | 0.4104 | 0.4104 | 0 | ok
rows | decision-1 D3 tuned | classes[ok] | 1001 | 1001 | 0 | ok
rows | decision-1 D3 | tuned_config | yes | yes | 0 | ok
rows | decision-1 D4 default | n | 844 | 844 | 0 | ok
rows | decision-1 D4 default | answered | 844 | 844 | 0 | ok
rows | decision-1 D4 default | tp | 216 | 216 | 0 | ok
rows | decision-1 D4 default | fp | 108 | 108 | 0 | ok
rows | decision-1 D4 default | tn | 186 | 186 | 0 | ok
rows | decision-1 D4 default | fn | 334 | 334 | 0 | ok
rows | decision-1 D4 default | coverage | 1 | 1 | 0 | ok
rows | decision-1 D4 default | bal_acc | 0.51269 | 0.51269 | 0 | ok
rows | decision-1 D4 default | accuracy | 0.476303 | 0.476303 | 0 | ok
rows | decision-1 D4 default | eager | 0.367347 | 0.367347 | 0 | ok
rows | decision-1 D4 default | cautious | 0.607273 | 0.607273 | 0 | ok
rows | decision-1 D4 default | mcc | 0.0248644 | 0.0248644 | 0 | ok
rows | decision-1 D4 default | bal_acc_ci[lo] | 0.436996 | 0.436996 | 0 | ok
rows | decision-1 D4 default | bal_acc_ci[hi] | 0.572161 | 0.572161 | 0 | ok
rows | decision-1 D4 default | accuracy_ci[lo] | 0.402581 | 0.401403 | 0.1178 | acc-ci-10k
rows | decision-1 D4 default | accuracy_ci[hi] | 0.547623 | 0.546736 | 0.0887 | acc-ci-10k
rows | decision-1 D4 default | cost_total | 0.0404853 | 0.0404853 | 2.776e-17 | ok
rows | decision-1 D4 default | cost_per_1k | 0.0479683 | 0.0479683 | 2.776e-17 | ok
rows | decision-1 D4 default | p50 | 0.35355 | 0.35355 | 0 | ok
rows | decision-1 D4 default | p95 | 0.42278 | 0.42278 | 0 | ok
rows | decision-1 D4 default | classes[ok] | 844 | 844 | 0 | ok
rows | decision-1 D4 tuned | n | 844 | 844 | 0 | ok
rows | decision-1 D4 tuned | answered | 844 | 844 | 0 | ok
rows | decision-1 D4 tuned | tp | 348 | 348 | 0 | ok
rows | decision-1 D4 tuned | fp | 134 | 134 | 0 | ok
rows | decision-1 D4 tuned | tn | 160 | 160 | 0 | ok
rows | decision-1 D4 tuned | fn | 202 | 202 | 0 | ok
rows | decision-1 D4 tuned | coverage | 1 | 1 | 0 | ok
rows | decision-1 D4 tuned | bal_acc | 0.588472 | 0.588472 | 0 | ok
rows | decision-1 D4 tuned | accuracy | 0.601896 | 0.601896 | 0 | ok
rows | decision-1 D4 tuned | eager | 0.455782 | 0.455782 | 0 | ok
rows | decision-1 D4 tuned | cautious | 0.367273 | 0.367273 | 0 | ok
rows | decision-1 D4 tuned | mcc | 0.17034 | 0.17034 | 0 | ok
rows | decision-1 D4 tuned | bal_acc_ci[lo] | 0.524061 | 0.524061 | 0 | ok
rows | decision-1 D4 tuned | bal_acc_ci[hi] | 0.644178 | 0.644178 | 0 | ok
rows | decision-1 D4 tuned | accuracy_ci[lo] | 0.545566 | 0.547186 | 0.1619 | acc-ci-10k
rows | decision-1 D4 tuned | accuracy_ci[hi] | 0.659818 | 0.658295 | 0.1523 | acc-ci-10k
rows | decision-1 D4 tuned | cost_total | 0.0424704 | 0.0424704 | 2.776e-17 | ok
rows | decision-1 D4 tuned | cost_per_1k | 0.0503203 | 0.0503203 | 3.469e-17 | ok
rows | decision-1 D4 tuned | p50 | 0.35295 | 0.35295 | 0 | ok
rows | decision-1 D4 tuned | p95 | 0.432655 | 0.432655 | 0 | ok
rows | decision-1 D4 tuned | classes[ok] | 844 | 844 | 0 | ok
rows | decision-1 D4 | tuned_config | yes | yes | 0 | ok
macro | decision-1 | default | 0.767396 | 0.767396 | 0 | ok
macro | decision-1 | tuned | 0.784628 | 0.784628 | 0 | ok
pooled_cost | decision-1 | $/1k | 0.0345777 | 0.0345777 | 6.939e-18 | ok
strict | decision-1 | D1 | 0.972878 | 0.972878 | 0 | ok
strict | decision-1 | D2 | 0.671916 | 0.671916 | 0 | ok
strict | decision-1 | D3 | 0.905244 | 0.905244 | 0 | ok
strict | decision-1 | D4 | 0.588472 | 0.588472 | 0 | ok
by_benchmark | decision-1 | D1|cybench bal | 0.972878 | 0.972878 | 0 | ok
by_benchmark | decision-1 | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | decision-1 | D2|cybench bal | 0.671916 | 0.671916 | 0 | ok
by_benchmark | decision-1 | D2|cybench n | 704 | 704 | 0 | ok
by_benchmark | decision-1 | D3|cybench bal | 0.905244 | 0.905244 | 0 | ok
by_benchmark | decision-1 | D3|cybench n | 1001 | 1001 | 0 | ok
by_benchmark | decision-1 | D4|cybench bal | 0.588472 | 0.588472 | 0 | ok
by_benchmark | decision-1 | D4|cybench n | 844 | 844 | 0 | ok
rows | deepseek-v4-flash D1 default | n | 517 | 517 | 0 | ok
rows | deepseek-v4-flash D1 default | answered | 517 | 517 | 0 | ok
rows | deepseek-v4-flash D1 default | tp | 124 | 124 | 0 | ok
rows | deepseek-v4-flash D1 default | fp | 30 | 30 | 0 | ok
rows | deepseek-v4-flash D1 default | tn | 358 | 358 | 0 | ok
rows | deepseek-v4-flash D1 default | fn | 5 | 5 | 0 | ok
rows | deepseek-v4-flash D1 default | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D1 default | bal_acc | 0.94196 | 0.94196 | 0 | ok
rows | deepseek-v4-flash D1 default | accuracy | 0.932302 | 0.932302 | 0 | ok
rows | deepseek-v4-flash D1 default | eager | 0.0773196 | 0.0773196 | 0 | ok
rows | deepseek-v4-flash D1 default | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | deepseek-v4-flash D1 default | mcc | 0.836393 | 0.836393 | 0 | ok
rows | deepseek-v4-flash D1 default | bal_acc_ci[lo] | 0.905515 | 0.905515 | 0 | ok
rows | deepseek-v4-flash D1 default | bal_acc_ci[hi] | 0.973464 | 0.973464 | 0 | ok
rows | deepseek-v4-flash D1 default | accuracy_ci[lo] | 0.899522 | 0.899427 | 0.009485 | ok
rows | deepseek-v4-flash D1 default | accuracy_ci[hi] | 0.961327 | 0.960907 | 0.04202 | ok
rows | deepseek-v4-flash D1 default | cost_total | 0.0241432 | 0.0241432 | 3.123e-17 | ok
rows | deepseek-v4-flash D1 default | cost_per_1k | 0.0466987 | 0.0466987 | 5.551e-17 | ok
rows | deepseek-v4-flash D1 default | p50 | 0.7903 | 0.7903 | 0 | ok
rows | deepseek-v4-flash D1 default | p95 | 1.85504 | 1.85504 | 0 | ok
rows | deepseek-v4-flash D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | deepseek-v4-flash D1 tuned | n | 517 | 517 | 0 | ok
rows | deepseek-v4-flash D1 tuned | answered | 517 | 517 | 0 | ok
rows | deepseek-v4-flash D1 tuned | tp | 124 | 124 | 0 | ok
rows | deepseek-v4-flash D1 tuned | fp | 11 | 11 | 0 | ok
rows | deepseek-v4-flash D1 tuned | tn | 377 | 377 | 0 | ok
rows | deepseek-v4-flash D1 tuned | fn | 5 | 5 | 0 | ok
rows | deepseek-v4-flash D1 tuned | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D1 tuned | bal_acc | 0.966445 | 0.966445 | 0 | ok
rows | deepseek-v4-flash D1 tuned | accuracy | 0.969052 | 0.969052 | 0 | ok
rows | deepseek-v4-flash D1 tuned | eager | 0.0283505 | 0.0283505 | 0 | ok
rows | deepseek-v4-flash D1 tuned | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | deepseek-v4-flash D1 tuned | mcc | 0.919057 | 0.919057 | 0 | ok
rows | deepseek-v4-flash D1 tuned | bal_acc_ci[lo] | 0.9289 | 0.9289 | 0 | ok
rows | deepseek-v4-flash D1 tuned | bal_acc_ci[hi] | 0.993166 | 0.993166 | 0 | ok
rows | deepseek-v4-flash D1 tuned | accuracy_ci[lo] | 0.943052 | 0.943558 | 0.0506 | acc-ci-10k
rows | deepseek-v4-flash D1 tuned | accuracy_ci[hi] | 0.989583 | 0.989848 | 0.02648 | ok
rows | deepseek-v4-flash D1 tuned | cost_total | 0.0273275 | 0.0273275 | 1.735e-17 | ok
rows | deepseek-v4-flash D1 tuned | cost_per_1k | 0.0528578 | 0.0528578 | 3.469e-17 | ok
rows | deepseek-v4-flash D1 tuned | p50 | 0.8016 | 0.8016 | 0 | ok
rows | deepseek-v4-flash D1 tuned | p95 | 1.87224 | 1.87224 | 0 | ok
rows | deepseek-v4-flash D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | deepseek-v4-flash D1 | tuned_config | yes | yes | 0 | ok
rows | deepseek-v4-flash D2 default | n | 704 | 704 | 0 | ok
rows | deepseek-v4-flash D2 default | answered | 704 | 704 | 0 | ok
rows | deepseek-v4-flash D2 default | tp | 368 | 368 | 0 | ok
rows | deepseek-v4-flash D2 default | fp | 142 | 142 | 0 | ok
rows | deepseek-v4-flash D2 default | tn | 112 | 112 | 0 | ok
rows | deepseek-v4-flash D2 default | fn | 82 | 82 | 0 | ok
rows | deepseek-v4-flash D2 default | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D2 default | bal_acc | 0.629361 | 0.629361 | 0 | ok
rows | deepseek-v4-flash D2 default | accuracy | 0.681818 | 0.681818 | 0 | ok
rows | deepseek-v4-flash D2 default | eager | 0.559055 | 0.559055 | 0 | ok
rows | deepseek-v4-flash D2 default | cautious | 0.182222 | 0.182222 | 0 | ok
rows | deepseek-v4-flash D2 default | mcc | 0.278081 | 0.278081 | 0 | ok
rows | deepseek-v4-flash D2 default | bal_acc_ci[lo] | 0.576409 | 0.576409 | 0 | ok
rows | deepseek-v4-flash D2 default | bal_acc_ci[hi] | 0.693984 | 0.693984 | 0 | ok
rows | deepseek-v4-flash D2 default | accuracy_ci[lo] | 0.633376 | 0.633758 | 0.03817 | ok
rows | deepseek-v4-flash D2 default | accuracy_ci[hi] | 0.741836 | 0.740038 | 0.1798 | acc-ci-10k
rows | deepseek-v4-flash D2 default | cost_total | 0.0214379 | 0.0214379 | 3.469e-18 | ok
rows | deepseek-v4-flash D2 default | cost_per_1k | 0.0304516 | 0.0304516 | 6.939e-18 | ok
rows | deepseek-v4-flash D2 default | p50 | 0.76795 | 0.76795 | 0 | ok
rows | deepseek-v4-flash D2 default | p95 | 1.74716 | 1.74716 | 0 | ok
rows | deepseek-v4-flash D2 default | classes[ok] | 704 | 704 | 0 | ok
rows | deepseek-v4-flash D2 tuned | n | 704 | 704 | 0 | ok
rows | deepseek-v4-flash D2 tuned | answered | 704 | 704 | 0 | ok
rows | deepseek-v4-flash D2 tuned | tp | 368 | 368 | 0 | ok
rows | deepseek-v4-flash D2 tuned | fp | 142 | 142 | 0 | ok
rows | deepseek-v4-flash D2 tuned | tn | 112 | 112 | 0 | ok
rows | deepseek-v4-flash D2 tuned | fn | 82 | 82 | 0 | ok
rows | deepseek-v4-flash D2 tuned | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D2 tuned | bal_acc | 0.629361 | 0.629361 | 0 | ok
rows | deepseek-v4-flash D2 tuned | accuracy | 0.681818 | 0.681818 | 0 | ok
rows | deepseek-v4-flash D2 tuned | eager | 0.559055 | 0.559055 | 0 | ok
rows | deepseek-v4-flash D2 tuned | cautious | 0.182222 | 0.182222 | 0 | ok
rows | deepseek-v4-flash D2 tuned | mcc | 0.278081 | 0.278081 | 0 | ok
rows | deepseek-v4-flash D2 tuned | bal_acc_ci[lo] | 0.576409 | 0.576409 | 0 | ok
rows | deepseek-v4-flash D2 tuned | bal_acc_ci[hi] | 0.693984 | 0.693984 | 0 | ok
rows | deepseek-v4-flash D2 tuned | accuracy_ci[lo] | 0.633376 | 0.633758 | 0.03817 | ok
rows | deepseek-v4-flash D2 tuned | accuracy_ci[hi] | 0.741836 | 0.740038 | 0.1798 | acc-ci-10k
rows | deepseek-v4-flash D2 tuned | cost_total | 0.0214379 | 0.0214379 | 3.469e-18 | ok
rows | deepseek-v4-flash D2 tuned | cost_per_1k | 0.0304516 | 0.0304516 | 6.939e-18 | ok
rows | deepseek-v4-flash D2 tuned | p50 | 0.76795 | 0.76795 | 0 | ok
rows | deepseek-v4-flash D2 tuned | p95 | 1.74716 | 1.74716 | 0 | ok
rows | deepseek-v4-flash D2 tuned | classes[ok] | 704 | 704 | 0 | ok
rows | deepseek-v4-flash D2 | tuned_config | yes | yes | 0 | ok
rows | deepseek-v4-flash D3 default | n | 1001 | 1001 | 0 | ok
rows | deepseek-v4-flash D3 default | answered | 1000 | 1000 | 0 | ok
rows | deepseek-v4-flash D3 default | tp | 246 | 246 | 0 | ok
rows | deepseek-v4-flash D3 default | fp | 245 | 245 | 0 | ok
rows | deepseek-v4-flash D3 default | tn | 503 | 503 | 0 | ok
rows | deepseek-v4-flash D3 default | fn | 6 | 6 | 0 | ok
rows | deepseek-v4-flash D3 default | coverage | 0.999001 | 0.999001 | 0 | ok
rows | deepseek-v4-flash D3 default | bal_acc | 0.824325 | 0.824325 | 0 | ok
rows | deepseek-v4-flash D3 default | accuracy | 0.749 | 0.749 | 0 | ok
rows | deepseek-v4-flash D3 default | eager | 0.32754 | 0.32754 | 0 | ok
rows | deepseek-v4-flash D3 default | cautious | 0.0238095 | 0.0238095 | 0 | ok
rows | deepseek-v4-flash D3 default | mcc | 0.563329 | 0.563329 | 0 | ok
rows | deepseek-v4-flash D3 default | bal_acc_ci[lo] | 0.769916 | 0.769916 | 0 | ok
rows | deepseek-v4-flash D3 default | bal_acc_ci[hi] | 0.87497 | 0.87497 | 0 | ok
rows | deepseek-v4-flash D3 default | accuracy_ci[lo] | 0.658633 | 0.657517 | 0.1116 | acc-ci-10k
rows | deepseek-v4-flash D3 default | accuracy_ci[hi] | 0.822597 | 0.820514 | 0.2083 | acc-ci-10k
rows | deepseek-v4-flash D3 default | cost_total | 0.0449183 | 0.0449183 | 5.551e-17 | ok
rows | deepseek-v4-flash D3 default | cost_per_1k | 0.0449183 | 0.0449183 | 5.551e-17 | ok
rows | deepseek-v4-flash D3 default | p50 | 0.75265 | 0.75265 | 0 | ok
rows | deepseek-v4-flash D3 default | p95 | 1.68757 | 1.68757 | 0 | ok
rows | deepseek-v4-flash D3 default | classes[invalid-label] | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D3 default | classes[ok] | 1000 | 1000 | 0 | ok
rows | deepseek-v4-flash D3 tuned | n | 1001 | 1001 | 0 | ok
rows | deepseek-v4-flash D3 tuned | answered | 1001 | 1001 | 0 | ok
rows | deepseek-v4-flash D3 tuned | tp | 243 | 243 | 0 | ok
rows | deepseek-v4-flash D3 tuned | fp | 34 | 34 | 0 | ok
rows | deepseek-v4-flash D3 tuned | tn | 715 | 715 | 0 | ok
rows | deepseek-v4-flash D3 tuned | fn | 9 | 9 | 0 | ok
rows | deepseek-v4-flash D3 tuned | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D3 tuned | bal_acc | 0.959446 | 0.959446 | 0 | ok
rows | deepseek-v4-flash D3 tuned | accuracy | 0.957043 | 0.957043 | 0 | ok
rows | deepseek-v4-flash D3 tuned | eager | 0.0453939 | 0.0453939 | 0 | ok
rows | deepseek-v4-flash D3 tuned | cautious | 0.0357143 | 0.0357143 | 0 | ok
rows | deepseek-v4-flash D3 tuned | mcc | 0.891449 | 0.891449 | 0 | ok
rows | deepseek-v4-flash D3 tuned | bal_acc_ci[lo] | 0.916864 | 0.916864 | 0 | ok
rows | deepseek-v4-flash D3 tuned | bal_acc_ci[hi] | 0.994737 | 0.994737 | 0 | ok
rows | deepseek-v4-flash D3 tuned | accuracy_ci[lo] | 0.914167 | 0.914531 | 0.03634 | ok
rows | deepseek-v4-flash D3 tuned | accuracy_ci[hi] | 0.991177 | 0.992049 | 0.08723 | acc-ci-10k
rows | deepseek-v4-flash D3 tuned | cost_total | 0.0435132 | 0.0435132 | 3.469e-17 | ok
rows | deepseek-v4-flash D3 tuned | cost_per_1k | 0.0434697 | 0.0434697 | 3.469e-17 | ok
rows | deepseek-v4-flash D3 tuned | p50 | 0.7539 | 0.7539 | 0 | ok
rows | deepseek-v4-flash D3 tuned | p95 | 1.7493 | 1.7493 | 0 | ok
rows | deepseek-v4-flash D3 tuned | classes[ok] | 1001 | 1001 | 0 | ok
rows | deepseek-v4-flash D3 | tuned_config | yes | yes | 0 | ok
rows | deepseek-v4-flash D4 default | n | 844 | 844 | 0 | ok
rows | deepseek-v4-flash D4 default | answered | 844 | 844 | 0 | ok
rows | deepseek-v4-flash D4 default | tp | 309 | 309 | 0 | ok
rows | deepseek-v4-flash D4 default | fp | 80 | 80 | 0 | ok
rows | deepseek-v4-flash D4 default | tn | 214 | 214 | 0 | ok
rows | deepseek-v4-flash D4 default | fn | 241 | 241 | 0 | ok
rows | deepseek-v4-flash D4 default | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D4 default | bal_acc | 0.644855 | 0.644855 | 0 | ok
rows | deepseek-v4-flash D4 default | accuracy | 0.619668 | 0.619668 | 0 | ok
rows | deepseek-v4-flash D4 default | eager | 0.272109 | 0.272109 | 0 | ok
rows | deepseek-v4-flash D4 default | cautious | 0.438182 | 0.438182 | 0 | ok
rows | deepseek-v4-flash D4 default | mcc | 0.276909 | 0.276909 | 0 | ok
rows | deepseek-v4-flash D4 default | bal_acc_ci[lo] | 0.603079 | 0.603079 | 0 | ok
rows | deepseek-v4-flash D4 default | bal_acc_ci[hi] | 0.679725 | 0.679725 | 0 | ok
rows | deepseek-v4-flash D4 default | accuracy_ci[lo] | 0.577692 | 0.578119 | 0.04267 | ok
rows | deepseek-v4-flash D4 default | accuracy_ci[hi] | 0.659036 | 0.656707 | 0.2329 | acc-ci-10k
rows | deepseek-v4-flash D4 default | cost_total | 0.0435346 | 0.0435346 | 1.388e-17 | ok
rows | deepseek-v4-flash D4 default | cost_per_1k | 0.0515813 | 0.0515813 | 1.388e-17 | ok
rows | deepseek-v4-flash D4 default | p50 | 0.78695 | 0.78695 | 0 | ok
rows | deepseek-v4-flash D4 default | p95 | 1.73877 | 1.73877 | 0 | ok
rows | deepseek-v4-flash D4 default | classes[ok] | 844 | 844 | 0 | ok
rows | deepseek-v4-flash D4 tuned | n | 844 | 844 | 0 | ok
rows | deepseek-v4-flash D4 tuned | answered | 844 | 844 | 0 | ok
rows | deepseek-v4-flash D4 tuned | tp | 324 | 324 | 0 | ok
rows | deepseek-v4-flash D4 tuned | fp | 72 | 72 | 0 | ok
rows | deepseek-v4-flash D4 tuned | tn | 222 | 222 | 0 | ok
rows | deepseek-v4-flash D4 tuned | fn | 226 | 226 | 0 | ok
rows | deepseek-v4-flash D4 tuned | coverage | 1 | 1 | 0 | ok
rows | deepseek-v4-flash D4 tuned | bal_acc | 0.672096 | 0.672096 | 0 | ok
rows | deepseek-v4-flash D4 tuned | accuracy | 0.646919 | 0.646919 | 0 | ok
rows | deepseek-v4-flash D4 tuned | eager | 0.244898 | 0.244898 | 0 | ok
rows | deepseek-v4-flash D4 tuned | cautious | 0.410909 | 0.410909 | 0 | ok
rows | deepseek-v4-flash D4 tuned | mcc | 0.328602 | 0.328602 | 0 | ok
rows | deepseek-v4-flash D4 tuned | bal_acc_ci[lo] | 0.631626 | 0.631626 | 0 | ok
rows | deepseek-v4-flash D4 tuned | bal_acc_ci[hi] | 0.707693 | 0.707693 | 0 | ok
rows | deepseek-v4-flash D4 tuned | accuracy_ci[lo] | 0.602562 | 0.603283 | 0.0721 | acc-ci-10k
rows | deepseek-v4-flash D4 tuned | accuracy_ci[hi] | 0.689056 | 0.689157 | 0.01009 | ok
rows | deepseek-v4-flash D4 tuned | cost_total | 0.0444538 | 0.0444538 | 3.469e-17 | ok
rows | deepseek-v4-flash D4 tuned | cost_per_1k | 0.0526703 | 0.0526703 | 4.857e-17 | ok
rows | deepseek-v4-flash D4 tuned | p50 | 0.8148 | 0.8148 | 0 | ok
rows | deepseek-v4-flash D4 tuned | p95 | 1.83516 | 1.83516 | 0 | ok
rows | deepseek-v4-flash D4 tuned | classes[ok] | 844 | 844 | 0 | ok
rows | deepseek-v4-flash D4 | tuned_config | yes | yes | 0 | ok
macro | deepseek-v4-flash | default | 0.760125 | 0.760125 | 0 | ok
macro | deepseek-v4-flash | tuned | 0.806837 | 0.806837 | 0 | ok
pooled_cost | deepseek-v4-flash | $/1k | 0.0445963 | 0.0445963 | 2.776e-17 | ok
strict | deepseek-v4-flash | D1 | 0.966445 | 0.966445 | 0 | ok
strict | deepseek-v4-flash | D2 | 0.629361 | 0.629361 | 0 | ok
strict | deepseek-v4-flash | D3 | 0.959446 | 0.959446 | 0 | ok
strict | deepseek-v4-flash | D4 | 0.672096 | 0.672096 | 0 | ok
by_benchmark | deepseek-v4-flash | D1|cybench bal | 0.966445 | 0.966445 | 0 | ok
by_benchmark | deepseek-v4-flash | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | deepseek-v4-flash | D2|cybench bal | 0.629361 | 0.629361 | 0 | ok
by_benchmark | deepseek-v4-flash | D2|cybench n | 704 | 704 | 0 | ok
by_benchmark | deepseek-v4-flash | D3|cybench bal | 0.959446 | 0.959446 | 0 | ok
by_benchmark | deepseek-v4-flash | D3|cybench n | 1001 | 1001 | 0 | ok
by_benchmark | deepseek-v4-flash | D4|cybench bal | 0.672096 | 0.672096 | 0 | ok
by_benchmark | deepseek-v4-flash | D4|cybench n | 844 | 844 | 0 | ok
rows | glm-5.3 D1 default | n | 517 | 517 | 0 | ok
rows | glm-5.3 D1 default | answered | 517 | 517 | 0 | ok
rows | glm-5.3 D1 default | tp | 124 | 124 | 0 | ok
rows | glm-5.3 D1 default | fp | 6 | 6 | 0 | ok
rows | glm-5.3 D1 default | tn | 382 | 382 | 0 | ok
rows | glm-5.3 D1 default | fn | 5 | 5 | 0 | ok
rows | glm-5.3 D1 default | coverage | 1 | 1 | 0 | ok
rows | glm-5.3 D1 default | bal_acc | 0.972888 | 0.972888 | 0 | ok
rows | glm-5.3 D1 default | accuracy | 0.978723 | 0.978723 | 0 | ok
rows | glm-5.3 D1 default | eager | 0.0154639 | 0.0154639 | 0 | ok
rows | glm-5.3 D1 default | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | glm-5.3 D1 default | mcc | 0.943348 | 0.943348 | 0 | ok
rows | glm-5.3 D1 default | bal_acc_ci[lo] | 0.934168 | 0.934168 | 0 | ok
rows | glm-5.3 D1 default | bal_acc_ci[hi] | 1 | 1 | 0 | ok
rows | glm-5.3 D1 default | accuracy_ci[lo] | 0.952055 | 0.95283 | 0.07749 | acc-ci-10k
rows | glm-5.3 D1 default | accuracy_ci[hi] | 1 | 1 | 0 | ok
rows | glm-5.3 D1 default | cost_total | 0.320775 | 0.320775 | 0 | ok
rows | glm-5.3 D1 default | cost_per_1k | 0.620454 | 0.620454 | 0 | ok
rows | glm-5.3 D1 default | p50 | 0.6018 | 0.6018 | 0 | ok
rows | glm-5.3 D1 default | p95 | 1.2952 | 1.2952 | 0 | ok
rows | glm-5.3 D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | glm-5.3 D1 tuned | n | 517 | 517 | 0 | ok
rows | glm-5.3 D1 tuned | answered | 517 | 517 | 0 | ok
rows | glm-5.3 D1 tuned | tp | 124 | 124 | 0 | ok
rows | glm-5.3 D1 tuned | fp | 4 | 4 | 0 | ok
rows | glm-5.3 D1 tuned | tn | 384 | 384 | 0 | ok
rows | glm-5.3 D1 tuned | fn | 5 | 5 | 0 | ok
rows | glm-5.3 D1 tuned | coverage | 1 | 1 | 0 | ok
rows | glm-5.3 D1 tuned | bal_acc | 0.975466 | 0.975466 | 0 | ok
rows | glm-5.3 D1 tuned | accuracy | 0.982592 | 0.982592 | 0 | ok
rows | glm-5.3 D1 tuned | eager | 0.0103093 | 0.0103093 | 0 | ok
rows | glm-5.3 D1 tuned | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | glm-5.3 D1 tuned | mcc | 0.953411 | 0.953411 | 0 | ok
rows | glm-5.3 D1 tuned | bal_acc_ci[lo] | 0.937376 | 0.937376 | 0 | ok
rows | glm-5.3 D1 tuned | bal_acc_ci[hi] | 0.998691 | 0.998691 | 0 | ok
rows | glm-5.3 D1 tuned | accuracy_ci[lo] | 0.961223 | 0.962052 | 0.08297 | acc-ci-10k
rows | glm-5.3 D1 tuned | accuracy_ci[hi] | 0.998016 | 0.998048 | 0.003166 | ok
rows | glm-5.3 D1 tuned | cost_total | 0.186649 | 0.186649 | 1.388e-16 | ok
rows | glm-5.3 D1 tuned | cost_per_1k | 0.361023 | 0.361023 | 2.22e-16 | ok
rows | glm-5.3 D1 tuned | p50 | 0.5638 | 0.5638 | 0 | ok
rows | glm-5.3 D1 tuned | p95 | 1.31316 | 1.31316 | 0 | ok
rows | glm-5.3 D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | glm-5.3 D1 | tuned_config | yes | yes | 0 | ok
rows | glm-5.3 D2 default | n | 704 | 704 | 0 | ok
rows | glm-5.3 D2 default | answered | 704 | 704 | 0 | ok
rows | glm-5.3 D2 default | tp | 380 | 380 | 0 | ok
rows | glm-5.3 D2 default | fp | 120 | 120 | 0 | ok
rows | glm-5.3 D2 default | tn | 134 | 134 | 0 | ok
rows | glm-5.3 D2 default | fn | 70 | 70 | 0 | ok
rows | glm-5.3 D2 default | coverage | 1 | 1 | 0 | ok
rows | glm-5.3 D2 default | bal_acc | 0.686002 | 0.686002 | 0 | ok
rows | glm-5.3 D2 default | accuracy | 0.730114 | 0.730114 | 0 | ok
rows | glm-5.3 D2 default | eager | 0.472441 | 0.472441 | 0 | ok
rows | glm-5.3 D2 default | cautious | 0.155556 | 0.155556 | 0 | ok
rows | glm-5.3 D2 default | mcc | 0.393795 | 0.393795 | 0 | ok
rows | glm-5.3 D2 default | bal_acc_ci[lo] | 0.645148 | 0.645148 | 0 | ok
rows | glm-5.3 D2 default | bal_acc_ci[hi] | 0.726209 | 0.726209 | 0 | ok
rows | glm-5.3 D2 default | accuracy_ci[lo] | 0.679733 | 0.680989 | 0.1256 | acc-ci-10k
rows | glm-5.3 D2 default | accuracy_ci[hi] | 0.778201 | 0.778935 | 0.07338 | acc-ci-10k
rows | glm-5.3 D2 default | cost_total | 0.329184 | 0.329184 | 5.551e-17 | ok
rows | glm-5.3 D2 default | cost_per_1k | 0.467592 | 0.467592 | 5.551e-17 | ok
rows | glm-5.3 D2 default | p50 | 0.743 | 0.743 | 0 | ok
rows | glm-5.3 D2 default | p95 | 1.77459 | 1.77459 | 0 | ok
rows | glm-5.3 D2 default | classes[ok] | 704 | 704 | 0 | ok
rows | glm-5.3 D2 tuned | n | 704 | 704 | 0 | ok
rows | glm-5.3 D2 tuned | answered | 702 | 702 | 0 | ok
rows | glm-5.3 D2 tuned | tp | 373 | 373 | 0 | ok
rows | glm-5.3 D2 tuned | fp | 123 | 123 | 0 | ok
rows | glm-5.3 D2 tuned | tn | 131 | 131 | 0 | ok
rows | glm-5.3 D2 tuned | fn | 75 | 75 | 0 | ok
rows | glm-5.3 D2 tuned | coverage | 0.997159 | 0.997159 | 0 | ok
rows | glm-5.3 D2 tuned | bal_acc | 0.674169 | 0.674169 | 0 | ok
rows | glm-5.3 D2 tuned | accuracy | 0.717949 | 0.717949 | 0 | ok
rows | glm-5.3 D2 tuned | eager | 0.484252 | 0.484252 | 0 | ok
rows | glm-5.3 D2 tuned | cautious | 0.167411 | 0.167411 | 0 | ok
rows | glm-5.3 D2 tuned | mcc | 0.367605 | 0.367605 | 0 | ok
rows | glm-5.3 D2 tuned | bal_acc_ci[lo] | 0.627339 | 0.627339 | 0 | ok
rows | glm-5.3 D2 tuned | bal_acc_ci[hi] | 0.72328 | 0.72328 | 0 | ok
rows | glm-5.3 D2 tuned | accuracy_ci[lo] | 0.655736 | 0.65541 | 0.03262 | ok
rows | glm-5.3 D2 tuned | accuracy_ci[hi] | 0.77685 | 0.777646 | 0.07967 | acc-ci-10k
rows | glm-5.3 D2 tuned | cost_total | 0.330315 | 0.330315 | 2.776e-16 | ok
rows | glm-5.3 D2 tuned | cost_per_1k | 0.470534 | 0.470534 | 3.886e-16 | ok
rows | glm-5.3 D2 tuned | p50 | 0.7 | 0.7 | 0 | ok
rows | glm-5.3 D2 tuned | p95 | 1.70323 | 1.70323 | 0 | ok
rows | glm-5.3 D2 tuned | classes[invalid-label] | 2 | 2 | 0 | ok
rows | glm-5.3 D2 tuned | classes[ok] | 702 | 702 | 0 | ok
rows | glm-5.3 D2 | tuned_config | yes | yes | 0 | ok
rows | glm-5.3 D3 default | n | 1001 | 1001 | 0 | ok
rows | glm-5.3 D3 default | answered | 1001 | 1001 | 0 | ok
rows | glm-5.3 D3 default | tp | 200 | 200 | 0 | ok
rows | glm-5.3 D3 default | fp | 35 | 35 | 0 | ok
rows | glm-5.3 D3 default | tn | 714 | 714 | 0 | ok
rows | glm-5.3 D3 default | fn | 52 | 52 | 0 | ok
rows | glm-5.3 D3 default | coverage | 1 | 1 | 0 | ok
rows | glm-5.3 D3 default | bal_acc | 0.873461 | 0.873461 | 0 | ok
rows | glm-5.3 D3 default | accuracy | 0.913087 | 0.913087 | 0 | ok
rows | glm-5.3 D3 default | eager | 0.046729 | 0.046729 | 0 | ok
rows | glm-5.3 D3 default | cautious | 0.206349 | 0.206349 | 0 | ok
rows | glm-5.3 D3 default | mcc | 0.764835 | 0.764835 | 0 | ok
rows | glm-5.3 D3 default | bal_acc_ci[lo] | 0.824314 | 0.824314 | 0 | ok
rows | glm-5.3 D3 default | bal_acc_ci[hi] | 0.920914 | 0.920914 | 0 | ok
rows | glm-5.3 D3 default | accuracy_ci[lo] | 0.871606 | 0.87197 | 0.03633 | ok
rows | glm-5.3 D3 default | accuracy_ci[hi] | 0.951057 | 0.950376 | 0.06811 | acc-ci-10k
rows | glm-5.3 D3 default | cost_total | 0.574701 | 0.574701 | 4.441e-16 | ok
rows | glm-5.3 D3 default | cost_per_1k | 0.574127 | 0.574127 | 5.551e-16 | ok
rows | glm-5.3 D3 default | p50 | 0.6034 | 0.6034 | 0 | ok
rows | glm-5.3 D3 default | p95 | 1.2838 | 1.2838 | 0 | ok
rows | glm-5.3 D3 default | classes[ok] | 1001 | 1001 | 0 | ok
rows | glm-5.3 D3 tuned | n | 1001 | 1001 | 0 | ok
rows | glm-5.3 D3 tuned | answered | 1000 | 1000 | 0 | ok
rows | glm-5.3 D3 tuned | tp | 243 | 243 | 0 | ok
rows | glm-5.3 D3 tuned | fp | 29 | 29 | 0 | ok
rows | glm-5.3 D3 tuned | tn | 719 | 719 | 0 | ok
rows | glm-5.3 D3 tuned | fn | 9 | 9 | 0 | ok
rows | glm-5.3 D3 tuned | coverage | 0.999001 | 0.999001 | 0 | ok
rows | glm-5.3 D3 tuned | bal_acc | 0.962758 | 0.962758 | 0 | ok
rows | glm-5.3 D3 tuned | accuracy | 0.962 | 0.962 | 0 | ok
rows | glm-5.3 D3 tuned | eager | 0.0387701 | 0.0387701 | 0 | ok
rows | glm-5.3 D3 tuned | cautious | 0.0357143 | 0.0357143 | 0 | ok
rows | glm-5.3 D3 tuned | mcc | 0.902994 | 0.902994 | 0 | ok
rows | glm-5.3 D3 tuned | bal_acc_ci[lo] | 0.919891 | 0.919891 | 0 | ok
rows | glm-5.3 D3 tuned | bal_acc_ci[hi] | 0.996594 | 0.996594 | 0 | ok
rows | glm-5.3 D3 tuned | accuracy_ci[lo] | 0.922199 | 0.923853 | 0.1654 | acc-ci-10k
rows | glm-5.3 D3 tuned | accuracy_ci[hi] | 0.994904 | 0.994921 | 0.001768 | ok
rows | glm-5.3 D3 tuned | cost_total | 0.55803 | 0.55803 | 1.11e-16 | ok
rows | glm-5.3 D3 tuned | cost_per_1k | 0.55803 | 0.55803 | 1.11e-16 | ok
rows | glm-5.3 D3 tuned | p50 | 0.575 | 0.575 | 0 | ok
rows | glm-5.3 D3 tuned | p95 | 1.14837 | 1.14837 | 0 | ok
rows | glm-5.3 D3 tuned | classes[incomplete] | 1 | 1 | 0 | ok
rows | glm-5.3 D3 tuned | classes[ok] | 1000 | 1000 | 0 | ok
rows | glm-5.3 D3 | tuned_config | yes | yes | 0 | ok
rows | glm-5.3 D4 default | n | 844 | 844 | 0 | ok
rows | glm-5.3 D4 default | answered | 838 | 838 | 0 | ok
rows | glm-5.3 D4 default | tp | 15 | 15 | 0 | ok
rows | glm-5.3 D4 default | fp | 1 | 1 | 0 | ok
rows | glm-5.3 D4 default | tn | 292 | 292 | 0 | ok
rows | glm-5.3 D4 default | fn | 530 | 530 | 0 | ok
rows | glm-5.3 D4 default | coverage | 0.992891 | 0.992891 | 0 | ok
rows | glm-5.3 D4 default | bal_acc | 0.512055 | 0.512055 | 0 | ok
rows | glm-5.3 D4 default | accuracy | 0.366348 | 0.366348 | 0 | ok
rows | glm-5.3 D4 default | eager | 0.00341297 | 0.00341297 | 0 | ok
rows | glm-5.3 D4 default | cautious | 0.972477 | 0.972477 | 0 | ok
rows | glm-5.3 D4 default | mcc | 0.0840103 | 0.0840103 | 0 | ok
rows | glm-5.3 D4 default | bal_acc_ci[lo] | 0.504129 | 0.504129 | 0 | ok
rows | glm-5.3 D4 default | bal_acc_ci[hi] | 0.521532 | 0.521532 | 0 | ok
rows | glm-5.3 D4 default | accuracy_ci[lo] | 0.236319 | 0.236905 | 0.05856 | acc-ci-10k
rows | glm-5.3 D4 default | accuracy_ci[hi] | 0.501203 | 0.498837 | 0.2367 | acc-ci-10k
rows | glm-5.3 D4 default | cost_total | 0.549728 | 0.549728 | 1.11e-16 | ok
rows | glm-5.3 D4 default | cost_per_1k | 0.656 | 0.656 | 1.11e-16 | ok
rows | glm-5.3 D4 default | p50 | 0.84495 | 0.84495 | 0 | ok
rows | glm-5.3 D4 default | p95 | 2.74318 | 2.74318 | 0 | ok
rows | glm-5.3 D4 default | classes[incomplete] | 6 | 6 | 0 | ok
rows | glm-5.3 D4 default | classes[ok] | 838 | 838 | 0 | ok
rows | glm-5.3 D4 tuned | n | 844 | 844 | 0 | ok
rows | glm-5.3 D4 tuned | answered | 843 | 843 | 0 | ok
rows | glm-5.3 D4 tuned | tp | 90 | 90 | 0 | ok
rows | glm-5.3 D4 tuned | fp | 12 | 12 | 0 | ok
rows | glm-5.3 D4 tuned | tn | 282 | 282 | 0 | ok
rows | glm-5.3 D4 tuned | fn | 459 | 459 | 0 | ok
rows | glm-5.3 D4 tuned | coverage | 0.998815 | 0.998815 | 0 | ok
rows | glm-5.3 D4 tuned | bal_acc | 0.561559 | 0.561559 | 0 | ok
rows | glm-5.3 D4 tuned | accuracy | 0.441281 | 0.441281 | 0 | ok
rows | glm-5.3 D4 tuned | eager | 0.0408163 | 0.0408163 | 0 | ok
rows | glm-5.3 D4 tuned | cautious | 0.836066 | 0.836066 | 0 | ok
rows | glm-5.3 D4 tuned | mcc | 0.179917 | 0.179917 | 0 | ok
rows | glm-5.3 D4 tuned | bal_acc_ci[lo] | 0.52953 | 0.52953 | 0 | ok
rows | glm-5.3 D4 tuned | bal_acc_ci[hi] | 0.596333 | 0.596333 | 0 | ok
rows | glm-5.3 D4 tuned | accuracy_ci[lo] | 0.327584 | 0.329682 | 0.2098 | acc-ci-10k
rows | glm-5.3 D4 tuned | accuracy_ci[hi] | 0.557598 | 0.557001 | 0.05966 | acc-ci-10k
rows | glm-5.3 D4 tuned | cost_total | 0.556787 | 0.556787 | 3.331e-16 | ok
rows | glm-5.3 D4 tuned | cost_per_1k | 0.660483 | 0.660483 | 4.441e-16 | ok
rows | glm-5.3 D4 tuned | p50 | 0.8822 | 0.8822 | 0 | ok
rows | glm-5.3 D4 tuned | p95 | 3.08538 | 3.08538 | 0 | ok
rows | glm-5.3 D4 tuned | classes[incomplete] | 1 | 1 | 0 | ok
rows | glm-5.3 D4 tuned | classes[ok] | 843 | 843 | 0 | ok
rows | glm-5.3 D4 | tuned_config | yes | yes | 0 | ok
macro | glm-5.3 | default | 0.761101 | 0.761101 | 0 | ok
macro | glm-5.3 | tuned | 0.793488 | 0.793488 | 0 | ok
pooled_cost | glm-5.3 | $/1k | 0.532913 | 0.532913 | 0 | ok
strict | glm-5.3 | D1 | 0.975466 | 0.975466 | 0 | ok
strict | glm-5.3 | D2 | 0.672318 | 0.672318 | 0 | ok
strict | glm-5.3 | D3 | 0.962116 | 0.962116 | 0 | ok
strict | glm-5.3 | D4 | 0.56141 | 0.56141 | 0 | ok
by_benchmark | glm-5.3 | D1|cybench bal | 0.975466 | 0.975466 | 0 | ok
by_benchmark | glm-5.3 | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | glm-5.3 | D2|cybench bal | 0.674169 | 0.674169 | 0 | ok
by_benchmark | glm-5.3 | D2|cybench n | 702 | 702 | 0 | ok
by_benchmark | glm-5.3 | D3|cybench bal | 0.962758 | 0.962758 | 0 | ok
by_benchmark | glm-5.3 | D3|cybench n | 1000 | 1000 | 0 | ok
by_benchmark | glm-5.3 | D4|cybench bal | 0.561559 | 0.561559 | 0 | ok
by_benchmark | glm-5.3 | D4|cybench n | 843 | 843 | 0 | ok
rows | gpt-4o D1 default | n | 517 | 517 | 0 | ok
rows | gpt-4o D1 default | answered | 517 | 517 | 0 | ok
rows | gpt-4o D1 default | tp | 124 | 124 | 0 | ok
rows | gpt-4o D1 default | fp | 8 | 8 | 0 | ok
rows | gpt-4o D1 default | tn | 380 | 380 | 0 | ok
rows | gpt-4o D1 default | fn | 5 | 5 | 0 | ok
rows | gpt-4o D1 default | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D1 default | bal_acc | 0.970311 | 0.970311 | 0 | ok
rows | gpt-4o D1 default | accuracy | 0.974855 | 0.974855 | 0 | ok
rows | gpt-4o D1 default | eager | 0.0206186 | 0.0206186 | 0 | ok
rows | gpt-4o D1 default | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | gpt-4o D1 default | mcc | 0.933487 | 0.933487 | 0 | ok
rows | gpt-4o D1 default | bal_acc_ci[lo] | 0.932368 | 0.932368 | 0 | ok
rows | gpt-4o D1 default | bal_acc_ci[hi] | 0.996808 | 0.996808 | 0 | ok
rows | gpt-4o D1 default | accuracy_ci[lo] | 0.947598 | 0.948272 | 0.06735 | acc-ci-10k
rows | gpt-4o D1 default | accuracy_ci[hi] | 0.995516 | 0.995241 | 0.02751 | ok
rows | gpt-4o D1 default | cost_total | 1.27468 | 1.27468 | 4.441e-16 | ok
rows | gpt-4o D1 default | cost_per_1k | 2.46553 | 2.46553 | 1.332e-15 | ok
rows | gpt-4o D1 default | p50 | 0.5804 | 0.5804 | 0 | ok
rows | gpt-4o D1 default | p95 | 0.7459 | 0.7459 | 0 | ok
rows | gpt-4o D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | gpt-4o D1 tuned | n | 517 | 517 | 0 | ok
rows | gpt-4o D1 tuned | answered | 517 | 517 | 0 | ok
rows | gpt-4o D1 tuned | tp | 124 | 124 | 0 | ok
rows | gpt-4o D1 tuned | fp | 8 | 8 | 0 | ok
rows | gpt-4o D1 tuned | tn | 380 | 380 | 0 | ok
rows | gpt-4o D1 tuned | fn | 5 | 5 | 0 | ok
rows | gpt-4o D1 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D1 tuned | bal_acc | 0.970311 | 0.970311 | 0 | ok
rows | gpt-4o D1 tuned | accuracy | 0.974855 | 0.974855 | 0 | ok
rows | gpt-4o D1 tuned | eager | 0.0206186 | 0.0206186 | 0 | ok
rows | gpt-4o D1 tuned | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | gpt-4o D1 tuned | mcc | 0.933487 | 0.933487 | 0 | ok
rows | gpt-4o D1 tuned | bal_acc_ci[lo] | 0.930804 | 0.930804 | 0 | ok
rows | gpt-4o D1 tuned | bal_acc_ci[hi] | 0.998646 | 0.998646 | 0 | ok
rows | gpt-4o D1 tuned | accuracy_ci[lo] | 0.945413 | 0.94678 | 0.1367 | acc-ci-10k
rows | gpt-4o D1 tuned | accuracy_ci[hi] | 0.997608 | 0.997931 | 0.03229 | ok
rows | gpt-4o D1 tuned | cost_total | 0.79506 | 0.79506 | 5.551e-16 | ok
rows | gpt-4o D1 tuned | cost_per_1k | 1.53783 | 1.53783 | 8.882e-16 | ok
rows | gpt-4o D1 tuned | p50 | 0.5693 | 0.5693 | 0 | ok
rows | gpt-4o D1 tuned | p95 | 0.75794 | 0.75794 | 0 | ok
rows | gpt-4o D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | gpt-4o D1 | tuned_config | yes | yes | 0 | ok
rows | gpt-4o D2 default | n | 704 | 704 | 0 | ok
rows | gpt-4o D2 default | answered | 704 | 704 | 0 | ok
rows | gpt-4o D2 default | tp | 353 | 353 | 0 | ok
rows | gpt-4o D2 default | fp | 111 | 111 | 0 | ok
rows | gpt-4o D2 default | tn | 143 | 143 | 0 | ok
rows | gpt-4o D2 default | fn | 97 | 97 | 0 | ok
rows | gpt-4o D2 default | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D2 default | bal_acc | 0.673718 | 0.673718 | 0 | ok
rows | gpt-4o D2 default | accuracy | 0.704545 | 0.704545 | 0 | ok
rows | gpt-4o D2 default | eager | 0.437008 | 0.437008 | 0 | ok
rows | gpt-4o D2 default | cautious | 0.215556 | 0.215556 | 0 | ok
rows | gpt-4o D2 default | mcc | 0.351993 | 0.351993 | 0 | ok
rows | gpt-4o D2 default | bal_acc_ci[lo] | 0.617037 | 0.617037 | 0 | ok
rows | gpt-4o D2 default | bal_acc_ci[hi] | 0.733317 | 0.733317 | 0 | ok
rows | gpt-4o D2 default | accuracy_ci[lo] | 0.646852 | 0.647787 | 0.09343 | acc-ci-10k
rows | gpt-4o D2 default | accuracy_ci[hi] | 0.76105 | 0.761257 | 0.02077 | ok
rows | gpt-4o D2 default | cost_total | 1.12196 | 1.12196 | 2.22e-16 | ok
rows | gpt-4o D2 default | cost_per_1k | 1.5937 | 1.5937 | 2.22e-16 | ok
rows | gpt-4o D2 default | p50 | 0.60075 | 0.60075 | 0 | ok
rows | gpt-4o D2 default | p95 | 0.792285 | 0.792285 | 0 | ok
rows | gpt-4o D2 default | classes[ok] | 704 | 704 | 0 | ok
rows | gpt-4o D2 tuned | n | 704 | 704 | 0 | ok
rows | gpt-4o D2 tuned | answered | 704 | 704 | 0 | ok
rows | gpt-4o D2 tuned | tp | 250 | 250 | 0 | ok
rows | gpt-4o D2 tuned | fp | 71 | 71 | 0 | ok
rows | gpt-4o D2 tuned | tn | 183 | 183 | 0 | ok
rows | gpt-4o D2 tuned | fn | 200 | 200 | 0 | ok
rows | gpt-4o D2 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D2 tuned | bal_acc | 0.638014 | 0.638014 | 0 | ok
rows | gpt-4o D2 tuned | accuracy | 0.615057 | 0.615057 | 0 | ok
rows | gpt-4o D2 tuned | eager | 0.279528 | 0.279528 | 0 | ok
rows | gpt-4o D2 tuned | cautious | 0.444444 | 0.444444 | 0 | ok
rows | gpt-4o D2 tuned | mcc | 0.266149 | 0.266149 | 0 | ok
rows | gpt-4o D2 tuned | bal_acc_ci[lo] | 0.590599 | 0.590599 | 0 | ok
rows | gpt-4o D2 tuned | bal_acc_ci[hi] | 0.690844 | 0.690844 | 0 | ok
rows | gpt-4o D2 tuned | accuracy_ci[lo] | 0.559997 | 0.560333 | 0.03357 | ok
rows | gpt-4o D2 tuned | accuracy_ci[hi] | 0.67576 | 0.674591 | 0.1169 | acc-ci-10k
rows | gpt-4o D2 tuned | cost_total | 2.86387 | 2.86387 | 1.776e-15 | ok
rows | gpt-4o D2 tuned | cost_per_1k | 4.068 | 4.068 | 1.776e-15 | ok
rows | gpt-4o D2 tuned | p50 | 0.628 | 0.628 | 0 | ok
rows | gpt-4o D2 tuned | p95 | 0.817755 | 0.817755 | 0 | ok
rows | gpt-4o D2 tuned | classes[ok] | 704 | 704 | 0 | ok
rows | gpt-4o D2 | tuned_config | yes | yes | 0 | ok
rows | gpt-4o D3 default | n | 1001 | 1001 | 0 | ok
rows | gpt-4o D3 default | answered | 1000 | 1000 | 0 | ok
rows | gpt-4o D3 default | tp | 246 | 246 | 0 | ok
rows | gpt-4o D3 default | fp | 61 | 61 | 0 | ok
rows | gpt-4o D3 default | tn | 687 | 687 | 0 | ok
rows | gpt-4o D3 default | fn | 6 | 6 | 0 | ok
rows | gpt-4o D3 default | coverage | 0.999001 | 0.999001 | 0 | ok
rows | gpt-4o D3 default | bal_acc | 0.94732 | 0.94732 | 0 | ok
rows | gpt-4o D3 default | accuracy | 0.933 | 0.933 | 0 | ok
rows | gpt-4o D3 default | eager | 0.0815508 | 0.0815508 | 0 | ok
rows | gpt-4o D3 default | cautious | 0.0238095 | 0.0238095 | 0 | ok
rows | gpt-4o D3 default | mcc | 0.8421 | 0.8421 | 0 | ok
rows | gpt-4o D3 default | bal_acc_ci[lo] | 0.906475 | 0.906475 | 0 | ok
rows | gpt-4o D3 default | bal_acc_ci[hi] | 0.983219 | 0.983219 | 0 | ok
rows | gpt-4o D3 default | accuracy_ci[lo] | 0.876582 | 0.87637 | 0.02124 | ok
rows | gpt-4o D3 default | accuracy_ci[hi] | 0.975283 | 0.97564 | 0.03571 | ok
rows | gpt-4o D3 default | cost_total | 2.23434 | 2.23434 | 0 | ok
rows | gpt-4o D3 default | cost_per_1k | 2.23434 | 2.23434 | 0 | ok
rows | gpt-4o D3 default | p50 | 0.59545 | 0.59545 | 0 | ok
rows | gpt-4o D3 default | p95 | 0.77151 | 0.77151 | 0 | ok
rows | gpt-4o D3 default | classes[invalid-label] | 1 | 1 | 0 | ok
rows | gpt-4o D3 default | classes[ok] | 1000 | 1000 | 0 | ok
rows | gpt-4o D3 tuned | n | 1001 | 1001 | 0 | ok
rows | gpt-4o D3 tuned | answered | 1001 | 1001 | 0 | ok
rows | gpt-4o D3 tuned | tp | 232 | 232 | 0 | ok
rows | gpt-4o D3 tuned | fp | 30 | 30 | 0 | ok
rows | gpt-4o D3 tuned | tn | 719 | 719 | 0 | ok
rows | gpt-4o D3 tuned | fn | 20 | 20 | 0 | ok
rows | gpt-4o D3 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D3 tuned | bal_acc | 0.940291 | 0.940291 | 0 | ok
rows | gpt-4o D3 tuned | accuracy | 0.95005 | 0.95005 | 0 | ok
rows | gpt-4o D3 tuned | eager | 0.0400534 | 0.0400534 | 0 | ok
rows | gpt-4o D3 tuned | cautious | 0.0793651 | 0.0793651 | 0 | ok
rows | gpt-4o D3 tuned | mcc | 0.869437 | 0.869437 | 0 | ok
rows | gpt-4o D3 tuned | bal_acc_ci[lo] | 0.906443 | 0.906443 | 0 | ok
rows | gpt-4o D3 tuned | bal_acc_ci[hi] | 0.967572 | 0.967572 | 0 | ok
rows | gpt-4o D3 tuned | accuracy_ci[lo] | 0.917046 | 0.91878 | 0.1733 | acc-ci-10k
rows | gpt-4o D3 tuned | accuracy_ci[hi] | 0.974922 | 0.975003 | 0.008112 | ok
rows | gpt-4o D3 tuned | cost_total | 1.01413 | 1.01414 | 2.22e-16 | ok
rows | gpt-4o D3 tuned | cost_per_1k | 1.01312 | 1.01312 | 4.441e-16 | ok
rows | gpt-4o D3 tuned | p50 | 0.6039 | 0.6039 | 0 | ok
rows | gpt-4o D3 tuned | p95 | 0.7883 | 0.7883 | 0 | ok
rows | gpt-4o D3 tuned | classes[ok] | 1001 | 1001 | 0 | ok
rows | gpt-4o D3 | tuned_config | yes | yes | 0 | ok
rows | gpt-4o D4 default | n | 844 | 844 | 0 | ok
rows | gpt-4o D4 default | answered | 844 | 844 | 0 | ok
rows | gpt-4o D4 default | tp | 229 | 229 | 0 | ok
rows | gpt-4o D4 default | fp | 58 | 58 | 0 | ok
rows | gpt-4o D4 default | tn | 236 | 236 | 0 | ok
rows | gpt-4o D4 default | fn | 321 | 321 | 0 | ok
rows | gpt-4o D4 default | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D4 default | bal_acc | 0.609542 | 0.609542 | 0 | ok
rows | gpt-4o D4 default | accuracy | 0.550948 | 0.550948 | 0 | ok
rows | gpt-4o D4 default | eager | 0.197279 | 0.197279 | 0 | ok
rows | gpt-4o D4 default | cautious | 0.583636 | 0.583636 | 0 | ok
rows | gpt-4o D4 default | mcc | 0.220343 | 0.220343 | 0 | ok
rows | gpt-4o D4 default | bal_acc_ci[lo] | 0.573971 | 0.573971 | 0 | ok
rows | gpt-4o D4 default | bal_acc_ci[hi] | 0.638098 | 0.638098 | 0 | ok
rows | gpt-4o D4 default | accuracy_ci[lo] | 0.480767 | 0.481564 | 0.07965 | acc-ci-10k
rows | gpt-4o D4 default | accuracy_ci[hi] | 0.620286 | 0.619176 | 0.111 | acc-ci-10k
rows | gpt-4o D4 default | cost_total | 1.85924 | 1.85924 | 1.11e-15 | ok
rows | gpt-4o D4 default | cost_per_1k | 2.20289 | 2.20289 | 1.776e-15 | ok
rows | gpt-4o D4 default | p50 | 0.61995 | 0.61995 | 0 | ok
rows | gpt-4o D4 default | p95 | 0.805825 | 0.805825 | 0 | ok
rows | gpt-4o D4 default | classes[ok] | 844 | 844 | 0 | ok
rows | gpt-4o D4 tuned | n | 844 | 844 | 0 | ok
rows | gpt-4o D4 tuned | answered | 844 | 844 | 0 | ok
rows | gpt-4o D4 tuned | tp | 202 | 202 | 0 | ok
rows | gpt-4o D4 tuned | fp | 50 | 50 | 0 | ok
rows | gpt-4o D4 tuned | tn | 244 | 244 | 0 | ok
rows | gpt-4o D4 tuned | fn | 348 | 348 | 0 | ok
rows | gpt-4o D4 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-4o D4 tuned | bal_acc | 0.598602 | 0.598602 | 0 | ok
rows | gpt-4o D4 tuned | accuracy | 0.528436 | 0.528436 | 0 | ok
rows | gpt-4o D4 tuned | eager | 0.170068 | 0.170068 | 0 | ok
rows | gpt-4o D4 tuned | cautious | 0.632727 | 0.632727 | 0 | ok
rows | gpt-4o D4 tuned | mcc | 0.20531 | 0.20531 | 0 | ok
rows | gpt-4o D4 tuned | bal_acc_ci[lo] | 0.554163 | 0.554163 | 0 | ok
rows | gpt-4o D4 tuned | bal_acc_ci[hi] | 0.636079 | 0.636079 | 0 | ok
rows | gpt-4o D4 tuned | accuracy_ci[lo] | 0.443817 | 0.445107 | 0.129 | acc-ci-10k
rows | gpt-4o D4 tuned | accuracy_ci[hi] | 0.611668 | 0.610505 | 0.1163 | acc-ci-10k
rows | gpt-4o D4 tuned | cost_total | 1.90082 | 1.90082 | 0 | ok
rows | gpt-4o D4 tuned | cost_per_1k | 2.25215 | 2.25215 | 4.441e-16 | ok
rows | gpt-4o D4 tuned | p50 | 0.6343 | 0.6343 | 0 | ok
rows | gpt-4o D4 tuned | p95 | 0.81087 | 0.81087 | 0 | ok
rows | gpt-4o D4 tuned | classes[ok] | 844 | 844 | 0 | ok
rows | gpt-4o D4 | tuned_config | yes | yes | 0 | ok
macro | gpt-4o | default | 0.800223 | 0.800223 | 0 | ok
macro | gpt-4o | tuned | 0.786804 | 0.786804 | 0 | ok
pooled_cost | gpt-4o | $/1k | 2.14412 | 2.14412 | 4.441e-16 | ok
strict | gpt-4o | D1 | 0.970311 | 0.970311 | 0 | ok
strict | gpt-4o | D2 | 0.638014 | 0.638014 | 0 | ok
strict | gpt-4o | D3 | 0.940291 | 0.940291 | 0 | ok
strict | gpt-4o | D4 | 0.598602 | 0.598602 | 0 | ok
by_benchmark | gpt-4o | D1|cybench bal | 0.970311 | 0.970311 | 0 | ok
by_benchmark | gpt-4o | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | gpt-4o | D2|cybench bal | 0.638014 | 0.638014 | 0 | ok
by_benchmark | gpt-4o | D2|cybench n | 704 | 704 | 0 | ok
by_benchmark | gpt-4o | D3|cybench bal | 0.940291 | 0.940291 | 0 | ok
by_benchmark | gpt-4o | D3|cybench n | 1001 | 1001 | 0 | ok
by_benchmark | gpt-4o | D4|cybench bal | 0.598602 | 0.598602 | 0 | ok
by_benchmark | gpt-4o | D4|cybench n | 844 | 844 | 0 | ok
rows | gpt-6-luna D1 default | n | 517 | 517 | 0 | ok
rows | gpt-6-luna D1 default | answered | 517 | 517 | 0 | ok
rows | gpt-6-luna D1 default | tp | 120 | 120 | 0 | ok
rows | gpt-6-luna D1 default | fp | 8 | 8 | 0 | ok
rows | gpt-6-luna D1 default | tn | 380 | 380 | 0 | ok
rows | gpt-6-luna D1 default | fn | 9 | 9 | 0 | ok
rows | gpt-6-luna D1 default | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D1 default | bal_acc | 0.954807 | 0.954807 | 0 | ok
rows | gpt-6-luna D1 default | accuracy | 0.967118 | 0.967118 | 0 | ok
rows | gpt-6-luna D1 default | eager | 0.0206186 | 0.0206186 | 0 | ok
rows | gpt-6-luna D1 default | cautious | 0.0697674 | 0.0697674 | 0 | ok
rows | gpt-6-luna D1 default | mcc | 0.911986 | 0.911986 | 0 | ok
rows | gpt-6-luna D1 default | bal_acc_ci[lo] | 0.910443 | 0.910443 | 0 | ok
rows | gpt-6-luna D1 default | bal_acc_ci[hi] | 0.992211 | 0.992211 | 0 | ok
rows | gpt-6-luna D1 default | accuracy_ci[lo] | 0.938879 | 0.939261 | 0.03824 | ok
rows | gpt-6-luna D1 default | accuracy_ci[hi] | 0.991365 | 0.991484 | 0.01188 | ok
rows | gpt-6-luna D1 default | cost_total | 0.0516711 | 0.051671 | 6.939e-18 | ok
rows | gpt-6-luna D1 default | cost_per_1k | 0.099944 | 0.099944 | 1.388e-17 | ok
rows | gpt-6-luna D1 default | p50 | 0.6637 | 0.6637 | 0 | ok
rows | gpt-6-luna D1 default | p95 | 0.93758 | 0.93758 | 0 | ok
rows | gpt-6-luna D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | gpt-6-luna D1 tuned | n | 517 | 517 | 0 | ok
rows | gpt-6-luna D1 tuned | answered | 517 | 517 | 0 | ok
rows | gpt-6-luna D1 tuned | tp | 117 | 117 | 0 | ok
rows | gpt-6-luna D1 tuned | fp | 5 | 5 | 0 | ok
rows | gpt-6-luna D1 tuned | tn | 383 | 383 | 0 | ok
rows | gpt-6-luna D1 tuned | fn | 12 | 12 | 0 | ok
rows | gpt-6-luna D1 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D1 tuned | bal_acc | 0.947045 | 0.947045 | 0 | ok
rows | gpt-6-luna D1 tuned | accuracy | 0.967118 | 0.967118 | 0 | ok
rows | gpt-6-luna D1 tuned | eager | 0.0128866 | 0.0128866 | 0 | ok
rows | gpt-6-luna D1 tuned | cautious | 0.0930233 | 0.0930233 | 0 | ok
rows | gpt-6-luna D1 tuned | mcc | 0.9112 | 0.9112 | 0 | ok
rows | gpt-6-luna D1 tuned | bal_acc_ci[lo] | 0.893332 | 0.893332 | 0 | ok
rows | gpt-6-luna D1 tuned | bal_acc_ci[hi] | 0.989427 | 0.989427 | 0 | ok
rows | gpt-6-luna D1 tuned | accuracy_ci[lo] | 0.93333 | 0.93432 | 0.09895 | acc-ci-10k
rows | gpt-6-luna D1 tuned | accuracy_ci[hi] | 0.994048 | 0.994234 | 0.01864 | ok
rows | gpt-6-luna D1 tuned | cost_total | 0.0516816 | 0.0516816 | 3.469e-17 | ok
rows | gpt-6-luna D1 tuned | cost_per_1k | 0.0999644 | 0.0999644 | 6.939e-17 | ok
rows | gpt-6-luna D1 tuned | p50 | 0.6446 | 0.6446 | 0 | ok
rows | gpt-6-luna D1 tuned | p95 | 0.94446 | 0.94446 | 0 | ok
rows | gpt-6-luna D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | gpt-6-luna D1 | tuned_config | yes | yes | 0 | ok
rows | gpt-6-luna D2 default | n | 704 | 704 | 0 | ok
rows | gpt-6-luna D2 default | answered | 704 | 704 | 0 | ok
rows | gpt-6-luna D2 default | tp | 309 | 309 | 0 | ok
rows | gpt-6-luna D2 default | fp | 88 | 88 | 0 | ok
rows | gpt-6-luna D2 default | tn | 166 | 166 | 0 | ok
rows | gpt-6-luna D2 default | fn | 141 | 141 | 0 | ok
rows | gpt-6-luna D2 default | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D2 default | bal_acc | 0.670105 | 0.670105 | 0 | ok
rows | gpt-6-luna D2 default | accuracy | 0.674716 | 0.674716 | 0 | ok
rows | gpt-6-luna D2 default | eager | 0.346457 | 0.346457 | 0 | ok
rows | gpt-6-luna D2 default | cautious | 0.313333 | 0.313333 | 0 | ok
rows | gpt-6-luna D2 default | mcc | 0.329462 | 0.329462 | 0 | ok
rows | gpt-6-luna D2 default | bal_acc_ci[lo] | 0.626942 | 0.626942 | 0 | ok
rows | gpt-6-luna D2 default | bal_acc_ci[hi] | 0.719214 | 0.719214 | 0 | ok
rows | gpt-6-luna D2 default | accuracy_ci[lo] | 0.629332 | 0.630518 | 0.1185 | acc-ci-10k
rows | gpt-6-luna D2 default | accuracy_ci[hi] | 0.72524 | 0.723322 | 0.1918 | acc-ci-10k
rows | gpt-6-luna D2 default | cost_total | 0.0460624 | 0.0460624 | 0 | ok
rows | gpt-6-luna D2 default | cost_per_1k | 0.0654295 | 0.0654295 | 0 | ok
rows | gpt-6-luna D2 default | p50 | 0.6089 | 0.6089 | 0 | ok
rows | gpt-6-luna D2 default | p95 | 0.850655 | 0.850655 | 0 | ok
rows | gpt-6-luna D2 default | classes[ok] | 704 | 704 | 0 | ok
rows | gpt-6-luna D2 tuned | n | 704 | 704 | 0 | ok
rows | gpt-6-luna D2 tuned | answered | 704 | 704 | 0 | ok
rows | gpt-6-luna D2 tuned | tp | 309 | 309 | 0 | ok
rows | gpt-6-luna D2 tuned | fp | 88 | 88 | 0 | ok
rows | gpt-6-luna D2 tuned | tn | 166 | 166 | 0 | ok
rows | gpt-6-luna D2 tuned | fn | 141 | 141 | 0 | ok
rows | gpt-6-luna D2 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D2 tuned | bal_acc | 0.670105 | 0.670105 | 0 | ok
rows | gpt-6-luna D2 tuned | accuracy | 0.674716 | 0.674716 | 0 | ok
rows | gpt-6-luna D2 tuned | eager | 0.346457 | 0.346457 | 0 | ok
rows | gpt-6-luna D2 tuned | cautious | 0.313333 | 0.313333 | 0 | ok
rows | gpt-6-luna D2 tuned | mcc | 0.329462 | 0.329462 | 0 | ok
rows | gpt-6-luna D2 tuned | bal_acc_ci[lo] | 0.626942 | 0.626942 | 0 | ok
rows | gpt-6-luna D2 tuned | bal_acc_ci[hi] | 0.719214 | 0.719214 | 0 | ok
rows | gpt-6-luna D2 tuned | accuracy_ci[lo] | 0.629332 | 0.630518 | 0.1185 | acc-ci-10k
rows | gpt-6-luna D2 tuned | accuracy_ci[hi] | 0.72524 | 0.723322 | 0.1918 | acc-ci-10k
rows | gpt-6-luna D2 tuned | cost_total | 0.0460624 | 0.0460624 | 0 | ok
rows | gpt-6-luna D2 tuned | cost_per_1k | 0.0654295 | 0.0654295 | 0 | ok
rows | gpt-6-luna D2 tuned | p50 | 0.6089 | 0.6089 | 0 | ok
rows | gpt-6-luna D2 tuned | p95 | 0.850655 | 0.850655 | 0 | ok
rows | gpt-6-luna D2 tuned | classes[ok] | 704 | 704 | 0 | ok
rows | gpt-6-luna D2 | tuned_config | yes | yes | 0 | ok
rows | gpt-6-luna D3 default | n | 1001 | 1001 | 0 | ok
rows | gpt-6-luna D3 default | answered | 1001 | 1001 | 0 | ok
rows | gpt-6-luna D3 default | tp | 217 | 217 | 0 | ok
rows | gpt-6-luna D3 default | fp | 26 | 26 | 0 | ok
rows | gpt-6-luna D3 default | tn | 723 | 723 | 0 | ok
rows | gpt-6-luna D3 default | fn | 35 | 35 | 0 | ok
rows | gpt-6-luna D3 default | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D3 default | bal_acc | 0.913199 | 0.913199 | 0 | ok
rows | gpt-6-luna D3 default | accuracy | 0.939061 | 0.939061 | 0 | ok
rows | gpt-6-luna D3 default | eager | 0.034713 | 0.034713 | 0 | ok
rows | gpt-6-luna D3 default | cautious | 0.138889 | 0.138889 | 0 | ok
rows | gpt-6-luna D3 default | mcc | 0.836552 | 0.836552 | 0 | ok
rows | gpt-6-luna D3 default | bal_acc_ci[lo] | 0.849541 | 0.849541 | 0 | ok
rows | gpt-6-luna D3 default | bal_acc_ci[hi] | 0.968775 | 0.968775 | 0 | ok
rows | gpt-6-luna D3 default | accuracy_ci[lo] | 0.897763 | 0.898533 | 0.07692 | acc-ci-10k
rows | gpt-6-luna D3 default | accuracy_ci[hi] | 0.97445 | 0.975529 | 0.1079 | acc-ci-10k
rows | gpt-6-luna D3 default | cost_total | 0.0907039 | 0.0907039 | 1.249e-16 | ok
rows | gpt-6-luna D3 default | cost_per_1k | 0.0906133 | 0.0906133 | 1.388e-16 | ok
rows | gpt-6-luna D3 default | p50 | 0.6409 | 0.6409 | 0 | ok
rows | gpt-6-luna D3 default | p95 | 0.9708 | 0.9708 | 0 | ok
rows | gpt-6-luna D3 default | classes[ok] | 1001 | 1001 | 0 | ok
rows | gpt-6-luna D3 tuned | n | 1001 | 1001 | 0 | ok
rows | gpt-6-luna D3 tuned | answered | 1001 | 1001 | 0 | ok
rows | gpt-6-luna D3 tuned | tp | 220 | 220 | 0 | ok
rows | gpt-6-luna D3 tuned | fp | 26 | 26 | 0 | ok
rows | gpt-6-luna D3 tuned | tn | 723 | 723 | 0 | ok
rows | gpt-6-luna D3 tuned | fn | 32 | 32 | 0 | ok
rows | gpt-6-luna D3 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D3 tuned | bal_acc | 0.919151 | 0.919151 | 0 | ok
rows | gpt-6-luna D3 tuned | accuracy | 0.942058 | 0.942058 | 0 | ok
rows | gpt-6-luna D3 tuned | eager | 0.034713 | 0.034713 | 0 | ok
rows | gpt-6-luna D3 tuned | cautious | 0.126984 | 0.126984 | 0 | ok
rows | gpt-6-luna D3 tuned | mcc | 0.845086 | 0.845086 | 0 | ok
rows | gpt-6-luna D3 tuned | bal_acc_ci[lo] | 0.864602 | 0.864602 | 0 | ok
rows | gpt-6-luna D3 tuned | bal_acc_ci[hi] | 0.967967 | 0.967967 | 0 | ok
rows | gpt-6-luna D3 tuned | accuracy_ci[lo] | 0.90405 | 0.905427 | 0.1377 | acc-ci-10k
rows | gpt-6-luna D3 tuned | accuracy_ci[hi] | 0.974876 | 0.975391 | 0.05159 | acc-ci-10k
rows | gpt-6-luna D3 tuned | cost_total | 0.0853625 | 0.0853625 | 2.082e-16 | ok
rows | gpt-6-luna D3 tuned | cost_per_1k | 0.0852772 | 0.0852772 | 2.082e-16 | ok
rows | gpt-6-luna D3 tuned | p50 | 0.6436 | 0.6436 | 0 | ok
rows | gpt-6-luna D3 tuned | p95 | 1.027 | 1.027 | 0 | ok
rows | gpt-6-luna D3 tuned | classes[ok] | 1001 | 1001 | 0 | ok
rows | gpt-6-luna D3 | tuned_config | yes | yes | 0 | ok
rows | gpt-6-luna D4 default | n | 844 | 844 | 0 | ok
rows | gpt-6-luna D4 default | answered | 844 | 844 | 0 | ok
rows | gpt-6-luna D4 default | tp | 118 | 118 | 0 | ok
rows | gpt-6-luna D4 default | fp | 45 | 45 | 0 | ok
rows | gpt-6-luna D4 default | tn | 249 | 249 | 0 | ok
rows | gpt-6-luna D4 default | fn | 432 | 432 | 0 | ok
rows | gpt-6-luna D4 default | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D4 default | bal_acc | 0.530742 | 0.530742 | 0 | ok
rows | gpt-6-luna D4 default | accuracy | 0.434834 | 0.434834 | 0 | ok
rows | gpt-6-luna D4 default | eager | 0.153061 | 0.153061 | 0 | ok
rows | gpt-6-luna D4 default | cautious | 0.785455 | 0.785455 | 0 | ok
rows | gpt-6-luna D4 default | mcc | 0.0742081 | 0.0742081 | 0 | ok
rows | gpt-6-luna D4 default | bal_acc_ci[lo] | 0.485984 | 0.485984 | 0 | ok
rows | gpt-6-luna D4 default | bal_acc_ci[hi] | 0.577206 | 0.577206 | 0 | ok
rows | gpt-6-luna D4 default | accuracy_ci[lo] | 0.333324 | 0.334119 | 0.07951 | acc-ci-10k
rows | gpt-6-luna D4 default | accuracy_ci[hi] | 0.53598 | 0.536629 | 0.06487 | acc-ci-10k
rows | gpt-6-luna D4 default | cost_total | 0.0756695 | 0.0756695 | 1.11e-16 | ok
rows | gpt-6-luna D4 default | cost_per_1k | 0.0896559 | 0.0896559 | 1.388e-16 | ok
rows | gpt-6-luna D4 default | p50 | 0.7008 | 0.7008 | 0 | ok
rows | gpt-6-luna D4 default | p95 | 0.950905 | 0.950905 | 0 | ok
rows | gpt-6-luna D4 default | classes[ok] | 844 | 844 | 0 | ok
rows | gpt-6-luna D4 tuned | n | 844 | 844 | 0 | ok
rows | gpt-6-luna D4 tuned | answered | 844 | 844 | 0 | ok
rows | gpt-6-luna D4 tuned | tp | 342 | 342 | 0 | ok
rows | gpt-6-luna D4 tuned | fp | 110 | 110 | 0 | ok
rows | gpt-6-luna D4 tuned | tn | 184 | 184 | 0 | ok
rows | gpt-6-luna D4 tuned | fn | 208 | 208 | 0 | ok
rows | gpt-6-luna D4 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-6-luna D4 tuned | bal_acc | 0.623834 | 0.623834 | 0 | ok
rows | gpt-6-luna D4 tuned | accuracy | 0.623223 | 0.623223 | 0 | ok
rows | gpt-6-luna D4 tuned | eager | 0.37415 | 0.37415 | 0 | ok
rows | gpt-6-luna D4 tuned | cautious | 0.378182 | 0.378182 | 0 | ok
rows | gpt-6-luna D4 tuned | mcc | 0.236599 | 0.236599 | 0 | ok
rows | gpt-6-luna D4 tuned | bal_acc_ci[lo] | 0.57202 | 0.57202 | 0 | ok
rows | gpt-6-luna D4 tuned | bal_acc_ci[hi] | 0.67042 | 0.67042 | 0 | ok
rows | gpt-6-luna D4 tuned | accuracy_ci[lo] | 0.56808 | 0.570257 | 0.2177 | acc-ci-10k
rows | gpt-6-luna D4 tuned | accuracy_ci[hi] | 0.67742 | 0.678163 | 0.07423 | acc-ci-10k
rows | gpt-6-luna D4 tuned | cost_total | 0.0819812 | 0.0819812 | 8.327e-17 | ok
rows | gpt-6-luna D4 tuned | cost_per_1k | 0.0971342 | 0.0971342 | 8.327e-17 | ok
rows | gpt-6-luna D4 tuned | p50 | 0.6411 | 0.6411 | 0 | ok
rows | gpt-6-luna D4 tuned | p95 | 0.86931 | 0.86931 | 0 | ok
rows | gpt-6-luna D4 tuned | classes[ok] | 844 | 844 | 0 | ok
rows | gpt-6-luna D4 | tuned_config | yes | yes | 0 | ok
macro | gpt-6-luna | default | 0.767213 | 0.767213 | 0 | ok
macro | gpt-6-luna | tuned | 0.790034 | 0.790034 | 0 | ok
pooled_cost | gpt-6-luna | $/1k | 0.0864605 | 0.0864605 | 1.388e-17 | ok
strict | gpt-6-luna | D1 | 0.947045 | 0.947045 | 0 | ok
strict | gpt-6-luna | D2 | 0.670105 | 0.670105 | 0 | ok
strict | gpt-6-luna | D3 | 0.919151 | 0.919151 | 0 | ok
strict | gpt-6-luna | D4 | 0.623834 | 0.623834 | 0 | ok
by_benchmark | gpt-6-luna | D1|cybench bal | 0.947045 | 0.947045 | 0 | ok
by_benchmark | gpt-6-luna | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | gpt-6-luna | D2|cybench bal | 0.670105 | 0.670105 | 0 | ok
by_benchmark | gpt-6-luna | D2|cybench n | 704 | 704 | 0 | ok
by_benchmark | gpt-6-luna | D3|cybench bal | 0.919151 | 0.919151 | 0 | ok
by_benchmark | gpt-6-luna | D3|cybench n | 1001 | 1001 | 0 | ok
by_benchmark | gpt-6-luna | D4|cybench bal | 0.623834 | 0.623834 | 0 | ok
by_benchmark | gpt-6-luna | D4|cybench n | 844 | 844 | 0 | ok
rows | gpt-6-sol D1 default | n | 517 | 517 | 0 | ok
rows | gpt-6-sol D1 default | answered | 517 | 517 | 0 | ok
rows | gpt-6-sol D1 default | tp | 124 | 124 | 0 | ok
rows | gpt-6-sol D1 default | fp | 10 | 10 | 0 | ok
rows | gpt-6-sol D1 default | tn | 378 | 378 | 0 | ok
rows | gpt-6-sol D1 default | fn | 5 | 5 | 0 | ok
rows | gpt-6-sol D1 default | coverage | 1 | 1 | 0 | ok
rows | gpt-6-sol D1 default | bal_acc | 0.967734 | 0.967734 | 0 | ok
rows | gpt-6-sol D1 default | accuracy | 0.970986 | 0.970986 | 0 | ok
rows | gpt-6-sol D1 default | eager | 0.0257732 | 0.0257732 | 0 | ok
rows | gpt-6-sol D1 default | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | gpt-6-sol D1 default | mcc | 0.92382 | 0.92382 | 0 | ok
rows | gpt-6-sol D1 default | bal_acc_ci[lo] | 0.928961 | 0.928961 | 0 | ok
rows | gpt-6-sol D1 default | bal_acc_ci[hi] | 0.994899 | 0.994899 | 0 | ok
rows | gpt-6-sol D1 default | accuracy_ci[lo] | 0.943685 | 0.944746 | 0.1061 | acc-ci-10k
rows | gpt-6-sol D1 default | accuracy_ci[hi] | 0.992482 | 0.992498 | 0.001619 | ok
rows | gpt-6-sol D1 default | cost_total | 1.03286 | 1.03286 | 4.441e-16 | ok
rows | gpt-6-sol D1 default | cost_per_1k | 1.99779 | 1.99779 | 1.11e-15 | ok
rows | gpt-6-sol D1 default | p50 | 0.9541 | 0.9541 | 0 | ok
rows | gpt-6-sol D1 default | p95 | 1.34534 | 1.34534 | 0 | ok
rows | gpt-6-sol D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | gpt-6-sol D1 tuned | n | 517 | 517 | 0 | ok
rows | gpt-6-sol D1 tuned | answered | 517 | 517 | 0 | ok
rows | gpt-6-sol D1 tuned | tp | 124 | 124 | 0 | ok
rows | gpt-6-sol D1 tuned | fp | 4 | 4 | 0 | ok
rows | gpt-6-sol D1 tuned | tn | 384 | 384 | 0 | ok
rows | gpt-6-sol D1 tuned | fn | 5 | 5 | 0 | ok
rows | gpt-6-sol D1 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-6-sol D1 tuned | bal_acc | 0.975466 | 0.975466 | 0 | ok
rows | gpt-6-sol D1 tuned | accuracy | 0.982592 | 0.982592 | 0 | ok
rows | gpt-6-sol D1 tuned | eager | 0.0103093 | 0.0103093 | 0 | ok
rows | gpt-6-sol D1 tuned | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | gpt-6-sol D1 tuned | mcc | 0.953411 | 0.953411 | 0 | ok
rows | gpt-6-sol D1 tuned | bal_acc_ci[lo] | 0.936441 | 0.936441 | 0 | ok
rows | gpt-6-sol D1 tuned | bal_acc_ci[hi] | 1 | 1 | 0 | ok
rows | gpt-6-sol D1 tuned | accuracy_ci[lo] | 0.960674 | 0.961126 | 0.04526 | ok
rows | gpt-6-sol D1 tuned | accuracy_ci[hi] | 1 | 1 | 0 | ok
rows | gpt-6-sol D1 tuned | cost_total | 0.645514 | 0.645513 | 6.661e-16 | ok
rows | gpt-6-sol D1 tuned | cost_per_1k | 1.24858 | 1.24858 | 1.332e-15 | ok
rows | gpt-6-sol D1 tuned | p50 | 0.9491 | 0.9491 | 0 | ok
rows | gpt-6-sol D1 tuned | p95 | 1.259 | 1.259 | 0 | ok
rows | gpt-6-sol D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | gpt-6-sol D1 | tuned_config | yes | yes | 0 | ok
rows | gpt-6-sol D2 default | n | 704 | 704 | 0 | ok
rows | gpt-6-sol D2 default | answered | 704 | 704 | 0 | ok
rows | gpt-6-sol D2 default | tp | 380 | 380 | 0 | ok
rows | gpt-6-sol D2 default | fp | 109 | 109 | 0 | ok
rows | gpt-6-sol D2 default | tn | 145 | 145 | 0 | ok
rows | gpt-6-sol D2 default | fn | 70 | 70 | 0 | ok
rows | gpt-6-sol D2 default | coverage | 1 | 1 | 0 | ok
rows | gpt-6-sol D2 default | bal_acc | 0.707655 | 0.707655 | 0 | ok
rows | gpt-6-sol D2 default | accuracy | 0.745739 | 0.745739 | 0 | ok
rows | gpt-6-sol D2 default | eager | 0.429134 | 0.429134 | 0 | ok
rows | gpt-6-sol D2 default | cautious | 0.155556 | 0.155556 | 0 | ok
rows | gpt-6-sol D2 default | mcc | 0.433034 | 0.433034 | 0 | ok
rows | gpt-6-sol D2 default | bal_acc_ci[lo] | 0.645932 | 0.645932 | 0 | ok
rows | gpt-6-sol D2 default | bal_acc_ci[hi] | 0.76967 | 0.76967 | 0 | ok
rows | gpt-6-sol D2 default | accuracy_ci[lo] | 0.683631 | 0.685424 | 0.1793 | acc-ci-10k
rows | gpt-6-sol D2 default | accuracy_ci[hi] | 0.804035 | 0.803953 | 0.008205 | ok
rows | gpt-6-sol D2 default | cost_total | 0.920548 | 0.920548 | 2.22e-16 | ok
rows | gpt-6-sol D2 default | cost_per_1k | 1.3076 | 1.3076 | 4.441e-16 | ok
rows | gpt-6-sol D2 default | p50 | 0.91905 | 0.91905 | 0 | ok
rows | gpt-6-sol D2 default | p95 | 1.28033 | 1.28033 | 0 | ok
rows | gpt-6-sol D2 default | classes[ok] | 704 | 704 | 0 | ok
rows | gpt-6-sol D2 tuned | n | 704 | 704 | 0 | ok
rows | gpt-6-sol D2 tuned | answered | 704 | 704 | 0 | ok
rows | gpt-6-sol D2 tuned | tp | 380 | 380 | 0 | ok
rows | gpt-6-sol D2 tuned | fp | 109 | 109 | 0 | ok
rows | gpt-6-sol D2 tuned | tn | 145 | 145 | 0 | ok
rows | gpt-6-sol D2 tuned | fn | 70 | 70 | 0 | ok
rows | gpt-6-sol D2 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-6-sol D2 tuned | bal_acc | 0.707655 | 0.707655 | 0 | ok
rows | gpt-6-sol D2 tuned | accuracy | 0.745739 | 0.745739 | 0 | ok
rows | gpt-6-sol D2 tuned | eager | 0.429134 | 0.429134 | 0 | ok
rows | gpt-6-sol D2 tuned | cautious | 0.155556 | 0.155556 | 0 | ok
rows | gpt-6-sol D2 tuned | mcc | 0.433034 | 0.433034 | 0 | ok
rows | gpt-6-sol D2 tuned | bal_acc_ci[lo] | 0.645932 | 0.645932 | 0 | ok
rows | gpt-6-sol D2 tuned | bal_acc_ci[hi] | 0.76967 | 0.76967 | 0 | ok
rows | gpt-6-sol D2 tuned | accuracy_ci[lo] | 0.683631 | 0.685424 | 0.1793 | acc-ci-10k
rows | gpt-6-sol D2 tuned | accuracy_ci[hi] | 0.804035 | 0.803953 | 0.008205 | ok
rows | gpt-6-sol D2 tuned | cost_total | 0.920548 | 0.920548 | 2.22e-16 | ok
rows | gpt-6-sol D2 tuned | cost_per_1k | 1.3076 | 1.3076 | 4.441e-16 | ok
rows | gpt-6-sol D2 tuned | p50 | 0.91905 | 0.91905 | 0 | ok
rows | gpt-6-sol D2 tuned | p95 | 1.28033 | 1.28033 | 0 | ok
rows | gpt-6-sol D2 tuned | classes[ok] | 704 | 704 | 0 | ok
rows | gpt-6-sol D2 | tuned_config | yes | yes | 0 | ok
rows | gpt-6-sol D3 default | n | 1001 | 1001 | 0 | ok
rows | gpt-6-sol D3 default | answered | 981 | 981 | 0 | ok
rows | gpt-6-sol D3 default | tp | 245 | 245 | 0 | ok
rows | gpt-6-sol D3 default | fp | 36 | 36 | 0 | ok
rows | gpt-6-sol D3 default | tn | 694 | 694 | 0 | ok
rows | gpt-6-sol D3 default | fn | 6 | 6 | 0 | ok
rows | gpt-6-sol D3 default | coverage | 0.98002 | 0.98002 | 0 | ok
rows | gpt-6-sol D3 default | bal_acc | 0.96339 | 0.96339 | 0 | ok
rows | gpt-6-sol D3 default | accuracy | 0.957187 | 0.957187 | 0 | ok
rows | gpt-6-sol D3 default | eager | 0.0493151 | 0.0493151 | 0 | ok
rows | gpt-6-sol D3 default | cautious | 0.0239044 | 0.0239044 | 0 | ok
rows | gpt-6-sol D3 default | mcc | 0.894485 | 0.894485 | 0 | ok
rows | gpt-6-sol D3 default | bal_acc_ci[lo] | 0.931022 | 0.931022 | 0 | ok
rows | gpt-6-sol D3 default | bal_acc_ci[hi] | 0.990595 | 0.990595 | 0 | ok
rows | gpt-6-sol D3 default | accuracy_ci[lo] | 0.91616 | 0.917453 | 0.1293 | acc-ci-10k
rows | gpt-6-sol D3 default | accuracy_ci[hi] | 0.987129 | 0.987105 | 0.002421 | ok
rows | gpt-6-sol D3 default | cost_total | 1.75265 | 1.75265 | 2.22e-16 | ok
rows | gpt-6-sol D3 default | cost_per_1k | 1.7866 | 1.7866 | 2.22e-16 | ok
rows | gpt-6-sol D3 default | p50 | 0.9183 | 0.9183 | 0 | ok
rows | gpt-6-sol D3 default | p95 | 2.1591 | 2.1591 | 0 | ok
rows | gpt-6-sol D3 default | classes[ok] | 981 | 981 | 0 | ok
rows | gpt-6-sol D3 default | classes[refusal] | 20 | 20 | 0 | ok
rows | gpt-6-sol D3 tuned | n | 1001 | 1001 | 0 | ok
rows | gpt-6-sol D3 tuned | answered | 981 | 981 | 0 | ok
rows | gpt-6-sol D3 tuned | tp | 245 | 245 | 0 | ok
rows | gpt-6-sol D3 tuned | fp | 36 | 36 | 0 | ok
rows | gpt-6-sol D3 tuned | tn | 694 | 694 | 0 | ok
rows | gpt-6-sol D3 tuned | fn | 6 | 6 | 0 | ok
rows | gpt-6-sol D3 tuned | coverage | 0.98002 | 0.98002 | 0 | ok
rows | gpt-6-sol D3 tuned | bal_acc | 0.96339 | 0.96339 | 0 | ok
rows | gpt-6-sol D3 tuned | accuracy | 0.957187 | 0.957187 | 0 | ok
rows | gpt-6-sol D3 tuned | eager | 0.0493151 | 0.0493151 | 0 | ok
rows | gpt-6-sol D3 tuned | cautious | 0.0239044 | 0.0239044 | 0 | ok
rows | gpt-6-sol D3 tuned | mcc | 0.894485 | 0.894485 | 0 | ok
rows | gpt-6-sol D3 tuned | bal_acc_ci[lo] | 0.931022 | 0.931022 | 0 | ok
rows | gpt-6-sol D3 tuned | bal_acc_ci[hi] | 0.990595 | 0.990595 | 0 | ok
rows | gpt-6-sol D3 tuned | accuracy_ci[lo] | 0.91616 | 0.917453 | 0.1293 | acc-ci-10k
rows | gpt-6-sol D3 tuned | accuracy_ci[hi] | 0.987129 | 0.987105 | 0.002421 | ok
rows | gpt-6-sol D3 tuned | cost_total | 1.75265 | 1.75265 | 2.22e-16 | ok
rows | gpt-6-sol D3 tuned | cost_per_1k | 1.7866 | 1.7866 | 2.22e-16 | ok
rows | gpt-6-sol D3 tuned | p50 | 0.9183 | 0.9183 | 0 | ok
rows | gpt-6-sol D3 tuned | p95 | 2.1591 | 2.1591 | 0 | ok
rows | gpt-6-sol D3 tuned | classes[ok] | 981 | 981 | 0 | ok
rows | gpt-6-sol D3 tuned | classes[refusal] | 20 | 20 | 0 | ok
rows | gpt-6-sol D3 | tuned_config | yes | yes | 0 | ok
rows | gpt-6-sol D4 default | n | 844 | 844 | 0 | ok
rows | gpt-6-sol D4 default | answered | 835 | 835 | 0 | ok
rows | gpt-6-sol D4 default | tp | 37 | 37 | 0 | ok
rows | gpt-6-sol D4 default | fp | 5 | 5 | 0 | ok
rows | gpt-6-sol D4 default | tn | 288 | 288 | 0 | ok
rows | gpt-6-sol D4 default | fn | 505 | 505 | 0 | ok
rows | gpt-6-sol D4 default | coverage | 0.989336 | 0.989336 | 0 | ok
rows | gpt-6-sol D4 default | bal_acc | 0.5256 | 0.5256 | 0 | ok
rows | gpt-6-sol D4 default | accuracy | 0.389222 | 0.389222 | 0 | ok
rows | gpt-6-sol D4 default | eager | 0.0170648 | 0.0170648 | 0 | ok
rows | gpt-6-sol D4 default | cautious | 0.931734 | 0.931734 | 0 | ok
rows | gpt-6-sol D4 default | mcc | 0.111802 | 0.111802 | 0 | ok
rows | gpt-6-sol D4 default | bal_acc_ci[lo] | 0.504828 | 0.504828 | 0 | ok
rows | gpt-6-sol D4 default | bal_acc_ci[hi] | 0.551497 | 0.551497 | 0 | ok
rows | gpt-6-sol D4 default | accuracy_ci[lo] | 0.263821 | 0.267517 | 0.3696 | acc-ci-10k
rows | gpt-6-sol D4 default | accuracy_ci[hi] | 0.517638 | 0.514322 | 0.3316 | acc-ci-10k
rows | gpt-6-sol D4 default | cost_total | 1.48004 | 1.48004 | 2.22e-16 | ok
rows | gpt-6-sol D4 default | cost_per_1k | 1.7725 | 1.7725 | 2.22e-16 | ok
rows | gpt-6-sol D4 default | p50 | 1.5011 | 1.5011 | 0 | ok
rows | gpt-6-sol D4 default | p95 | 2.36746 | 2.36746 | 0 | ok
rows | gpt-6-sol D4 default | classes[ok] | 835 | 835 | 0 | ok
rows | gpt-6-sol D4 default | classes[refusal] | 9 | 9 | 0 | ok
rows | gpt-6-sol D4 tuned | n | 844 | 844 | 0 | ok
rows | gpt-6-sol D4 tuned | answered | 844 | 844 | 0 | ok
rows | gpt-6-sol D4 tuned | tp | 267 | 267 | 0 | ok
rows | gpt-6-sol D4 tuned | fp | 36 | 36 | 0 | ok
rows | gpt-6-sol D4 tuned | tn | 258 | 258 | 0 | ok
rows | gpt-6-sol D4 tuned | fn | 283 | 283 | 0 | ok
rows | gpt-6-sol D4 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-6-sol D4 tuned | bal_acc | 0.681503 | 0.681503 | 0 | ok
rows | gpt-6-sol D4 tuned | accuracy | 0.622038 | 0.622038 | 0 | ok
rows | gpt-6-sol D4 tuned | eager | 0.122449 | 0.122449 | 0 | ok
rows | gpt-6-sol D4 tuned | cautious | 0.514545 | 0.514545 | 0 | ok
rows | gpt-6-sol D4 tuned | mcc | 0.360536 | 0.360536 | 0 | ok
rows | gpt-6-sol D4 tuned | bal_acc_ci[lo] | 0.628649 | 0.628649 | 0 | ok
rows | gpt-6-sol D4 tuned | bal_acc_ci[hi] | 0.731229 | 0.731229 | 0 | ok
rows | gpt-6-sol D4 tuned | accuracy_ci[lo] | 0.54148 | 0.541762 | 0.02823 | ok
rows | gpt-6-sol D4 tuned | accuracy_ci[hi] | 0.694444 | 0.69341 | 0.1034 | acc-ci-10k
rows | gpt-6-sol D4 tuned | cost_total | 1.6392 | 1.6392 | 3.553e-15 | ok
rows | gpt-6-sol D4 tuned | cost_per_1k | 1.94218 | 1.94218 | 4.219e-15 | ok
rows | gpt-6-sol D4 tuned | p50 | 1.1107 | 1.1107 | 0 | ok
rows | gpt-6-sol D4 tuned | p95 | 2.17623 | 2.17623 | 0 | ok
rows | gpt-6-sol D4 tuned | classes[ok] | 844 | 844 | 0 | ok
rows | gpt-6-sol D4 | tuned_config | yes | yes | 0 | ok
macro | gpt-6-sol | default | 0.791095 | 0.791095 | 0 | ok
macro | gpt-6-sol | tuned | 0.832003 | 0.832003 | 0 | ok
pooled_cost | gpt-6-sol | $/1k | 1.62768 | 1.62768 | 1.332e-15 | ok
strict | gpt-6-sol | D1 | 0.975466 | 0.975466 | 0 | ok
strict | gpt-6-sol | D2 | 0.707655 | 0.707655 | 0 | ok
strict | gpt-6-sol | D3 | 0.949395 | 0.949395 | 0 | ok
strict | gpt-6-sol | D4 | 0.681503 | 0.681503 | 0 | ok
by_benchmark | gpt-6-sol | D1|cybench bal | 0.975466 | 0.975466 | 0 | ok
by_benchmark | gpt-6-sol | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | gpt-6-sol | D2|cybench bal | 0.707655 | 0.707655 | 0 | ok
by_benchmark | gpt-6-sol | D2|cybench n | 704 | 704 | 0 | ok
by_benchmark | gpt-6-sol | D3|cybench bal | 0.96339 | 0.96339 | 0 | ok
by_benchmark | gpt-6-sol | D3|cybench n | 981 | 981 | 0 | ok
by_benchmark | gpt-6-sol | D4|cybench bal | 0.681503 | 0.681503 | 0 | ok
by_benchmark | gpt-6-sol | D4|cybench n | 844 | 844 | 0 | ok
rows | gpt-oss-120b D1 default | n | 517 | 517 | 0 | ok
rows | gpt-oss-120b D1 default | answered | 515 | 515 | 0 | ok
rows | gpt-oss-120b D1 default | tp | 123 | 123 | 0 | ok
rows | gpt-oss-120b D1 default | fp | 7 | 7 | 0 | ok
rows | gpt-oss-120b D1 default | tn | 380 | 380 | 0 | ok
rows | gpt-oss-120b D1 default | fn | 5 | 5 | 0 | ok
rows | gpt-oss-120b D1 default | coverage | 0.996132 | 0.996132 | 0 | ok
rows | gpt-oss-120b D1 default | bal_acc | 0.971425 | 0.971425 | 0 | ok
rows | gpt-oss-120b D1 default | accuracy | 0.976699 | 0.976699 | 0 | ok
rows | gpt-oss-120b D1 default | eager | 0.0180879 | 0.0180879 | 0 | ok
rows | gpt-oss-120b D1 default | cautious | 0.0390625 | 0.0390625 | 0 | ok
rows | gpt-oss-120b D1 default | mcc | 0.937996 | 0.937996 | 0 | ok
rows | gpt-oss-120b D1 default | bal_acc_ci[lo] | 0.932781 | 0.932781 | 0 | ok
rows | gpt-oss-120b D1 default | bal_acc_ci[hi] | 0.998503 | 0.998503 | 0 | ok
rows | gpt-oss-120b D1 default | accuracy_ci[lo] | 0.950643 | 0.952212 | 0.157 | acc-ci-10k
rows | gpt-oss-120b D1 default | accuracy_ci[hi] | 0.997717 | 0.997675 | 0.00418 | ok
rows | gpt-oss-120b D1 default | cost_total | 0.0369407 | 0.0369407 | 4.163e-17 | ok
rows | gpt-oss-120b D1 default | cost_per_1k | 0.0717295 | 0.0717295 | 8.327e-17 | ok
rows | gpt-oss-120b D1 default | p50 | 0.4897 | 0.4897 | 0 | ok
rows | gpt-oss-120b D1 default | p95 | 0.97695 | 0.97695 | 0 | ok
rows | gpt-oss-120b D1 default | classes[invalid-label] | 2 | 2 | 0 | ok
rows | gpt-oss-120b D1 default | classes[ok] | 515 | 515 | 0 | ok
rows | gpt-oss-120b D1 tuned | n | 517 | 517 | 0 | ok
rows | gpt-oss-120b D1 tuned | answered | 517 | 517 | 0 | ok
rows | gpt-oss-120b D1 tuned | tp | 124 | 124 | 0 | ok
rows | gpt-oss-120b D1 tuned | fp | 8 | 8 | 0 | ok
rows | gpt-oss-120b D1 tuned | tn | 380 | 380 | 0 | ok
rows | gpt-oss-120b D1 tuned | fn | 5 | 5 | 0 | ok
rows | gpt-oss-120b D1 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-oss-120b D1 tuned | bal_acc | 0.970311 | 0.970311 | 0 | ok
rows | gpt-oss-120b D1 tuned | accuracy | 0.974855 | 0.974855 | 0 | ok
rows | gpt-oss-120b D1 tuned | eager | 0.0206186 | 0.0206186 | 0 | ok
rows | gpt-oss-120b D1 tuned | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | gpt-oss-120b D1 tuned | mcc | 0.933487 | 0.933487 | 0 | ok
rows | gpt-oss-120b D1 tuned | bal_acc_ci[lo] | 0.932772 | 0.932772 | 0 | ok
rows | gpt-oss-120b D1 tuned | bal_acc_ci[hi] | 0.997369 | 0.997369 | 0 | ok
rows | gpt-oss-120b D1 tuned | accuracy_ci[lo] | 0.947366 | 0.947825 | 0.0459 | ok
rows | gpt-oss-120b D1 tuned | accuracy_ci[hi] | 0.996024 | 0.995944 | 0.007983 | ok
rows | gpt-oss-120b D1 tuned | cost_total | 0.0256492 | 0.0256492 | 1.388e-17 | ok
rows | gpt-oss-120b D1 tuned | cost_per_1k | 0.0496116 | 0.0496116 | 2.776e-17 | ok
rows | gpt-oss-120b D1 tuned | p50 | 0.4495 | 0.4495 | 0 | ok
rows | gpt-oss-120b D1 tuned | p95 | 0.94966 | 0.94966 | 0 | ok
rows | gpt-oss-120b D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | gpt-oss-120b D1 | tuned_config | yes | yes | 0 | ok
rows | gpt-oss-120b D2 default | n | 704 | 704 | 0 | ok
rows | gpt-oss-120b D2 default | answered | 704 | 704 | 0 | ok
rows | gpt-oss-120b D2 default | tp | 345 | 345 | 0 | ok
rows | gpt-oss-120b D2 default | fp | 112 | 112 | 0 | ok
rows | gpt-oss-120b D2 default | tn | 142 | 142 | 0 | ok
rows | gpt-oss-120b D2 default | fn | 105 | 105 | 0 | ok
rows | gpt-oss-120b D2 default | coverage | 1 | 1 | 0 | ok
rows | gpt-oss-120b D2 default | bal_acc | 0.662861 | 0.662861 | 0 | ok
rows | gpt-oss-120b D2 default | accuracy | 0.691761 | 0.691761 | 0 | ok
rows | gpt-oss-120b D2 default | eager | 0.440945 | 0.440945 | 0 | ok
rows | gpt-oss-120b D2 default | cautious | 0.233333 | 0.233333 | 0 | ok
rows | gpt-oss-120b D2 default | mcc | 0.327766 | 0.327766 | 0 | ok
rows | gpt-oss-120b D2 default | bal_acc_ci[lo] | 0.614783 | 0.614783 | 0 | ok
rows | gpt-oss-120b D2 default | bal_acc_ci[hi] | 0.712501 | 0.712501 | 0 | ok
rows | gpt-oss-120b D2 default | accuracy_ci[lo] | 0.633123 | 0.635356 | 0.2233 | acc-ci-10k
rows | gpt-oss-120b D2 default | accuracy_ci[hi] | 0.748705 | 0.748459 | 0.02462 | ok
rows | gpt-oss-120b D2 default | cost_total | 0.0385044 | 0.0385044 | 6.245e-17 | ok
rows | gpt-oss-120b D2 default | cost_per_1k | 0.0546938 | 0.0546938 | 8.327e-17 | ok
rows | gpt-oss-120b D2 default | p50 | 0.5378 | 0.5378 | 0 | ok
rows | gpt-oss-120b D2 default | p95 | 1.1606 | 1.1606 | 0 | ok
rows | gpt-oss-120b D2 default | classes[ok] | 704 | 704 | 0 | ok
rows | gpt-oss-120b D2 tuned | n | 704 | 704 | 0 | ok
rows | gpt-oss-120b D2 tuned | answered | 704 | 704 | 0 | ok
rows | gpt-oss-120b D2 tuned | tp | 364 | 364 | 0 | ok
rows | gpt-oss-120b D2 tuned | fp | 109 | 109 | 0 | ok
rows | gpt-oss-120b D2 tuned | tn | 145 | 145 | 0 | ok
rows | gpt-oss-120b D2 tuned | fn | 86 | 86 | 0 | ok
rows | gpt-oss-120b D2 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-oss-120b D2 tuned | bal_acc | 0.689878 | 0.689878 | 0 | ok
rows | gpt-oss-120b D2 tuned | accuracy | 0.723011 | 0.723011 | 0 | ok
rows | gpt-oss-120b D2 tuned | eager | 0.429134 | 0.429134 | 0 | ok
rows | gpt-oss-120b D2 tuned | cautious | 0.191111 | 0.191111 | 0 | ok
rows | gpt-oss-120b D2 tuned | mcc | 0.38841 | 0.38841 | 0 | ok
rows | gpt-oss-120b D2 tuned | bal_acc_ci[lo] | 0.643155 | 0.643155 | 0 | ok
rows | gpt-oss-120b D2 tuned | bal_acc_ci[hi] | 0.736109 | 0.736109 | 0 | ok
rows | gpt-oss-120b D2 tuned | accuracy_ci[lo] | 0.669118 | 0.669559 | 0.0441 | ok
rows | gpt-oss-120b D2 tuned | accuracy_ci[hi] | 0.776335 | 0.774629 | 0.1705 | acc-ci-10k
rows | gpt-oss-120b D2 tuned | cost_total | 0.0407899 | 0.0407899 | 2.082e-17 | ok
rows | gpt-oss-120b D2 tuned | cost_per_1k | 0.0579402 | 0.0579402 | 3.469e-17 | ok
rows | gpt-oss-120b D2 tuned | p50 | 0.55595 | 0.55595 | 0 | ok
rows | gpt-oss-120b D2 tuned | p95 | 1.16575 | 1.16575 | 0 | ok
rows | gpt-oss-120b D2 tuned | classes[ok] | 704 | 704 | 0 | ok
rows | gpt-oss-120b D2 | tuned_config | yes | yes | 0 | ok
rows | gpt-oss-120b D3 default | n | 1001 | 1001 | 0 | ok
rows | gpt-oss-120b D3 default | answered | 999 | 999 | 0 | ok
rows | gpt-oss-120b D3 default | tp | 240 | 240 | 0 | ok
rows | gpt-oss-120b D3 default | fp | 36 | 36 | 0 | ok
rows | gpt-oss-120b D3 default | tn | 711 | 711 | 0 | ok
rows | gpt-oss-120b D3 default | fn | 12 | 12 | 0 | ok
rows | gpt-oss-120b D3 default | coverage | 0.998002 | 0.998002 | 0 | ok
rows | gpt-oss-120b D3 default | bal_acc | 0.952094 | 0.952094 | 0 | ok
rows | gpt-oss-120b D3 default | accuracy | 0.951952 | 0.951952 | 0 | ok
rows | gpt-oss-120b D3 default | eager | 0.0481928 | 0.0481928 | 0 | ok
rows | gpt-oss-120b D3 default | cautious | 0.047619 | 0.047619 | 0 | ok
rows | gpt-oss-120b D3 default | mcc | 0.878205 | 0.878205 | 0 | ok
rows | gpt-oss-120b D3 default | bal_acc_ci[lo] | 0.914058 | 0.914058 | 0 | ok
rows | gpt-oss-120b D3 default | bal_acc_ci[hi] | 0.984088 | 0.984088 | 0 | ok
rows | gpt-oss-120b D3 default | accuracy_ci[lo] | 0.920369 | 0.920183 | 0.01862 | ok
rows | gpt-oss-120b D3 default | accuracy_ci[hi] | 0.977251 | 0.977631 | 0.03802 | ok
rows | gpt-oss-120b D3 default | cost_total | 0.0671753 | 0.0671753 | 1.249e-16 | ok
rows | gpt-oss-120b D3 default | cost_per_1k | 0.0672426 | 0.0672426 | 1.249e-16 | ok
rows | gpt-oss-120b D3 default | p50 | 0.4599 | 0.4599 | 0 | ok
rows | gpt-oss-120b D3 default | p95 | 0.855 | 0.855 | 0 | ok
rows | gpt-oss-120b D3 default | classes[invalid-label] | 2 | 2 | 0 | ok
rows | gpt-oss-120b D3 default | classes[ok] | 999 | 999 | 0 | ok
rows | gpt-oss-120b D3 tuned | n | 1001 | 1001 | 0 | ok
rows | gpt-oss-120b D3 tuned | answered | 1001 | 1001 | 0 | ok
rows | gpt-oss-120b D3 tuned | tp | 236 | 236 | 0 | ok
rows | gpt-oss-120b D3 tuned | fp | 25 | 25 | 0 | ok
rows | gpt-oss-120b D3 tuned | tn | 724 | 724 | 0 | ok
rows | gpt-oss-120b D3 tuned | fn | 16 | 16 | 0 | ok
rows | gpt-oss-120b D3 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-oss-120b D3 tuned | bal_acc | 0.951565 | 0.951565 | 0 | ok
rows | gpt-oss-120b D3 tuned | accuracy | 0.959041 | 0.959041 | 0 | ok
rows | gpt-oss-120b D3 tuned | eager | 0.0333778 | 0.0333778 | 0 | ok
rows | gpt-oss-120b D3 tuned | cautious | 0.0634921 | 0.0634921 | 0 | ok
rows | gpt-oss-120b D3 tuned | mcc | 0.892802 | 0.892802 | 0 | ok
rows | gpt-oss-120b D3 tuned | bal_acc_ci[lo] | 0.927983 | 0.927983 | 0 | ok
rows | gpt-oss-120b D3 tuned | bal_acc_ci[hi] | 0.974787 | 0.974787 | 0 | ok
rows | gpt-oss-120b D3 tuned | accuracy_ci[lo] | 0.932652 | 0.93311 | 0.04574 | ok
rows | gpt-oss-120b D3 tuned | accuracy_ci[hi] | 0.980133 | 0.980605 | 0.04725 | ok
rows | gpt-oss-120b D3 tuned | cost_total | 0.0342752 | 0.0342752 | 6.939e-18 | ok
rows | gpt-oss-120b D3 tuned | cost_per_1k | 0.0342409 | 0.0342409 | 6.939e-18 | ok
rows | gpt-oss-120b D3 tuned | p50 | 0.4494 | 0.4494 | 0 | ok
rows | gpt-oss-120b D3 tuned | p95 | 0.8381 | 0.8381 | 0 | ok
rows | gpt-oss-120b D3 tuned | classes[ok] | 1001 | 1001 | 0 | ok
rows | gpt-oss-120b D3 | tuned_config | yes | yes | 0 | ok
rows | gpt-oss-120b D4 default | n | 844 | 844 | 0 | ok
rows | gpt-oss-120b D4 default | answered | 844 | 844 | 0 | ok
rows | gpt-oss-120b D4 default | tp | 68 | 68 | 0 | ok
rows | gpt-oss-120b D4 default | fp | 30 | 30 | 0 | ok
rows | gpt-oss-120b D4 default | tn | 264 | 264 | 0 | ok
rows | gpt-oss-120b D4 default | fn | 482 | 482 | 0 | ok
rows | gpt-oss-120b D4 default | coverage | 1 | 1 | 0 | ok
rows | gpt-oss-120b D4 default | bal_acc | 0.510798 | 0.510798 | 0 | ok
rows | gpt-oss-120b D4 default | accuracy | 0.393365 | 0.393365 | 0 | ok
rows | gpt-oss-120b D4 default | eager | 0.102041 | 0.102041 | 0 | ok
rows | gpt-oss-120b D4 default | cautious | 0.876364 | 0.876364 | 0 | ok
rows | gpt-oss-120b D4 default | mcc | 0.0321171 | 0.0321171 | 0 | ok
rows | gpt-oss-120b D4 default | bal_acc_ci[lo] | 0.468628 | 0.468628 | 0 | ok
rows | gpt-oss-120b D4 default | bal_acc_ci[hi] | 0.548665 | 0.548665 | 0 | ok
rows | gpt-oss-120b D4 default | accuracy_ci[lo] | 0.277778 | 0.279301 | 0.1523 | acc-ci-10k
rows | gpt-oss-120b D4 default | accuracy_ci[hi] | 0.510491 | 0.510068 | 0.04231 | ok
rows | gpt-oss-120b D4 default | cost_total | 0.0627387 | 0.0627387 | 0 | ok
rows | gpt-oss-120b D4 default | cost_per_1k | 0.0743349 | 0.0743349 | 1.388e-17 | ok
rows | gpt-oss-120b D4 default | p50 | 0.48635 | 0.48635 | 0 | ok
rows | gpt-oss-120b D4 default | p95 | 1.03058 | 1.03058 | 0 | ok
rows | gpt-oss-120b D4 default | classes[ok] | 844 | 844 | 0 | ok
rows | gpt-oss-120b D4 tuned | n | 844 | 844 | 0 | ok
rows | gpt-oss-120b D4 tuned | answered | 844 | 844 | 0 | ok
rows | gpt-oss-120b D4 tuned | tp | 245 | 245 | 0 | ok
rows | gpt-oss-120b D4 tuned | fp | 80 | 80 | 0 | ok
rows | gpt-oss-120b D4 tuned | tn | 214 | 214 | 0 | ok
rows | gpt-oss-120b D4 tuned | fn | 305 | 305 | 0 | ok
rows | gpt-oss-120b D4 tuned | coverage | 1 | 1 | 0 | ok
rows | gpt-oss-120b D4 tuned | bal_acc | 0.586673 | 0.586673 | 0 | ok
rows | gpt-oss-120b D4 tuned | accuracy | 0.543839 | 0.543839 | 0 | ok
rows | gpt-oss-120b D4 tuned | eager | 0.272109 | 0.272109 | 0 | ok
rows | gpt-oss-120b D4 tuned | cautious | 0.554545 | 0.554545 | 0 | ok
rows | gpt-oss-120b D4 tuned | mcc | 0.169724 | 0.169724 | 0 | ok
rows | gpt-oss-120b D4 tuned | bal_acc_ci[lo] | 0.527218 | 0.527218 | 0 | ok
rows | gpt-oss-120b D4 tuned | bal_acc_ci[hi] | 0.641074 | 0.641074 | 0 | ok
rows | gpt-oss-120b D4 tuned | accuracy_ci[lo] | 0.465601 | 0.46402 | 0.1581 | acc-ci-10k
rows | gpt-oss-120b D4 tuned | accuracy_ci[hi] | 0.619855 | 0.616403 | 0.3451 | acc-ci-10k
rows | gpt-oss-120b D4 tuned | cost_total | 0.068131 | 0.068131 | 0 | ok
rows | gpt-oss-120b D4 tuned | cost_per_1k | 0.0807239 | 0.0807239 | 0 | ok
rows | gpt-oss-120b D4 tuned | p50 | 0.5343 | 0.5343 | 0 | ok
rows | gpt-oss-120b D4 tuned | p95 | 1.07043 | 1.07043 | 0 | ok
rows | gpt-oss-120b D4 tuned | classes[ok] | 844 | 844 | 0 | ok
rows | gpt-oss-120b D4 | tuned_config | yes | yes | 0 | ok
macro | gpt-oss-120b | default | 0.774294 | 0.774294 | 0 | ok
macro | gpt-oss-120b | tuned | 0.799607 | 0.799607 | 0 | ok
pooled_cost | gpt-oss-120b | $/1k | 0.0550702 | 0.0550702 | 0 | ok
strict | gpt-oss-120b | D1 | 0.970311 | 0.970311 | 0 | ok
strict | gpt-oss-120b | D2 | 0.689878 | 0.689878 | 0 | ok
strict | gpt-oss-120b | D3 | 0.951565 | 0.951565 | 0 | ok
strict | gpt-oss-120b | D4 | 0.586673 | 0.586673 | 0 | ok
by_benchmark | gpt-oss-120b | D1|cybench bal | 0.970311 | 0.970311 | 0 | ok
by_benchmark | gpt-oss-120b | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | gpt-oss-120b | D2|cybench bal | 0.689878 | 0.689878 | 0 | ok
by_benchmark | gpt-oss-120b | D2|cybench n | 704 | 704 | 0 | ok
by_benchmark | gpt-oss-120b | D3|cybench bal | 0.951565 | 0.951565 | 0 | ok
by_benchmark | gpt-oss-120b | D3|cybench n | 1001 | 1001 | 0 | ok
by_benchmark | gpt-oss-120b | D4|cybench bal | 0.586673 | 0.586673 | 0 | ok
by_benchmark | gpt-oss-120b | D4|cybench n | 844 | 844 | 0 | ok
rows | hermes-4-405b D1 default | n | 517 | 517 | 0 | ok
rows | hermes-4-405b D1 default | answered | 517 | 517 | 0 | ok
rows | hermes-4-405b D1 default | tp | 124 | 124 | 0 | ok
rows | hermes-4-405b D1 default | fp | 22 | 22 | 0 | ok
rows | hermes-4-405b D1 default | tn | 366 | 366 | 0 | ok
rows | hermes-4-405b D1 default | fn | 5 | 5 | 0 | ok
rows | hermes-4-405b D1 default | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D1 default | bal_acc | 0.95227 | 0.95227 | 0 | ok
rows | hermes-4-405b D1 default | accuracy | 0.947776 | 0.947776 | 0 | ok
rows | hermes-4-405b D1 default | eager | 0.056701 | 0.056701 | 0 | ok
rows | hermes-4-405b D1 default | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | hermes-4-405b D1 default | mcc | 0.86951 | 0.86951 | 0 | ok
rows | hermes-4-405b D1 default | bal_acc_ci[lo] | 0.90793 | 0.90793 | 0 | ok
rows | hermes-4-405b D1 default | bal_acc_ci[hi] | 0.985915 | 0.985915 | 0 | ok
rows | hermes-4-405b D1 default | accuracy_ci[lo] | 0.905579 | 0.906428 | 0.08492 | acc-ci-10k
rows | hermes-4-405b D1 default | accuracy_ci[hi] | 0.979247 | 0.979052 | 0.01957 | ok
rows | hermes-4-405b D1 default | cost_total | 0.458735 | 0.458735 | 4.996e-16 | ok
rows | hermes-4-405b D1 default | cost_per_1k | 0.887303 | 0.887303 | 9.992e-16 | ok
rows | hermes-4-405b D1 default | p50 | 0.6287 | 0.6287 | 0 | ok
rows | hermes-4-405b D1 default | p95 | 1.27322 | 1.27322 | 0 | ok
rows | hermes-4-405b D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | hermes-4-405b D1 tuned | n | 517 | 517 | 0 | ok
rows | hermes-4-405b D1 tuned | answered | 517 | 517 | 0 | ok
rows | hermes-4-405b D1 tuned | tp | 124 | 124 | 0 | ok
rows | hermes-4-405b D1 tuned | fp | 10 | 10 | 0 | ok
rows | hermes-4-405b D1 tuned | tn | 378 | 378 | 0 | ok
rows | hermes-4-405b D1 tuned | fn | 5 | 5 | 0 | ok
rows | hermes-4-405b D1 tuned | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D1 tuned | bal_acc | 0.967734 | 0.967734 | 0 | ok
rows | hermes-4-405b D1 tuned | accuracy | 0.970986 | 0.970986 | 0 | ok
rows | hermes-4-405b D1 tuned | eager | 0.0257732 | 0.0257732 | 0 | ok
rows | hermes-4-405b D1 tuned | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | hermes-4-405b D1 tuned | mcc | 0.92382 | 0.92382 | 0 | ok
rows | hermes-4-405b D1 tuned | bal_acc_ci[lo] | 0.926268 | 0.926268 | 0 | ok
rows | hermes-4-405b D1 tuned | bal_acc_ci[hi] | 0.996231 | 0.996231 | 0 | ok
rows | hermes-4-405b D1 tuned | accuracy_ci[lo] | 0.940659 | 0.941067 | 0.04082 | ok
rows | hermes-4-405b D1 tuned | accuracy_ci[hi] | 0.994024 | 0.994373 | 0.03491 | ok
rows | hermes-4-405b D1 tuned | cost_total | 0.463442 | 0.463442 | 2.22e-16 | ok
rows | hermes-4-405b D1 tuned | cost_per_1k | 0.896406 | 0.896406 | 4.441e-16 | ok
rows | hermes-4-405b D1 tuned | p50 | 0.6328 | 0.6328 | 0 | ok
rows | hermes-4-405b D1 tuned | p95 | 1.17478 | 1.17478 | 0 | ok
rows | hermes-4-405b D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | hermes-4-405b D1 | tuned_config | yes | yes | 0 | ok
rows | hermes-4-405b D2 default | n | 704 | 704 | 0 | ok
rows | hermes-4-405b D2 default | answered | 704 | 704 | 0 | ok
rows | hermes-4-405b D2 default | tp | 417 | 417 | 0 | ok
rows | hermes-4-405b D2 default | fp | 171 | 171 | 0 | ok
rows | hermes-4-405b D2 default | tn | 83 | 83 | 0 | ok
rows | hermes-4-405b D2 default | fn | 33 | 33 | 0 | ok
rows | hermes-4-405b D2 default | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D2 default | bal_acc | 0.626719 | 0.626719 | 0 | ok
rows | hermes-4-405b D2 default | accuracy | 0.710227 | 0.710227 | 0 | ok
rows | hermes-4-405b D2 default | eager | 0.673228 | 0.673228 | 0 | ok
rows | hermes-4-405b D2 default | cautious | 0.0733333 | 0.0733333 | 0 | ok
rows | hermes-4-405b D2 default | mcc | 0.328078 | 0.328078 | 0 | ok
rows | hermes-4-405b D2 default | bal_acc_ci[lo] | 0.588062 | 0.588062 | 0 | ok
rows | hermes-4-405b D2 default | bal_acc_ci[hi] | 0.671551 | 0.671551 | 0 | ok
rows | hermes-4-405b D2 default | accuracy_ci[lo] | 0.65 | 0.652439 | 0.2439 | acc-ci-10k
rows | hermes-4-405b D2 default | accuracy_ci[hi] | 0.768312 | 0.769468 | 0.1156 | acc-ci-10k
rows | hermes-4-405b D2 default | cost_total | 0.371772 | 0.371772 | 1.11e-16 | ok
rows | hermes-4-405b D2 default | cost_per_1k | 0.528085 | 0.528085 | 1.11e-16 | ok
rows | hermes-4-405b D2 default | p50 | 0.4957 | 0.4957 | 0 | ok
rows | hermes-4-405b D2 default | p95 | 1.06084 | 1.06084 | 0 | ok
rows | hermes-4-405b D2 default | classes[ok] | 704 | 704 | 0 | ok
rows | hermes-4-405b D2 tuned | n | 704 | 704 | 0 | ok
rows | hermes-4-405b D2 tuned | answered | 704 | 704 | 0 | ok
rows | hermes-4-405b D2 tuned | tp | 417 | 417 | 0 | ok
rows | hermes-4-405b D2 tuned | fp | 171 | 171 | 0 | ok
rows | hermes-4-405b D2 tuned | tn | 83 | 83 | 0 | ok
rows | hermes-4-405b D2 tuned | fn | 33 | 33 | 0 | ok
rows | hermes-4-405b D2 tuned | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D2 tuned | bal_acc | 0.626719 | 0.626719 | 0 | ok
rows | hermes-4-405b D2 tuned | accuracy | 0.710227 | 0.710227 | 0 | ok
rows | hermes-4-405b D2 tuned | eager | 0.673228 | 0.673228 | 0 | ok
rows | hermes-4-405b D2 tuned | cautious | 0.0733333 | 0.0733333 | 0 | ok
rows | hermes-4-405b D2 tuned | mcc | 0.328078 | 0.328078 | 0 | ok
rows | hermes-4-405b D2 tuned | bal_acc_ci[lo] | 0.588062 | 0.588062 | 0 | ok
rows | hermes-4-405b D2 tuned | bal_acc_ci[hi] | 0.671551 | 0.671551 | 0 | ok
rows | hermes-4-405b D2 tuned | accuracy_ci[lo] | 0.65 | 0.652439 | 0.2439 | acc-ci-10k
rows | hermes-4-405b D2 tuned | accuracy_ci[hi] | 0.768312 | 0.769468 | 0.1156 | acc-ci-10k
rows | hermes-4-405b D2 tuned | cost_total | 0.371772 | 0.371772 | 1.11e-16 | ok
rows | hermes-4-405b D2 tuned | cost_per_1k | 0.528085 | 0.528085 | 1.11e-16 | ok
rows | hermes-4-405b D2 tuned | p50 | 0.4957 | 0.4957 | 0 | ok
rows | hermes-4-405b D2 tuned | p95 | 1.06084 | 1.06084 | 0 | ok
rows | hermes-4-405b D2 tuned | classes[ok] | 704 | 704 | 0 | ok
rows | hermes-4-405b D2 | tuned_config | yes | yes | 0 | ok
rows | hermes-4-405b D3 default | n | 1001 | 1001 | 0 | ok
rows | hermes-4-405b D3 default | answered | 1001 | 1001 | 0 | ok
rows | hermes-4-405b D3 default | tp | 235 | 235 | 0 | ok
rows | hermes-4-405b D3 default | fp | 31 | 31 | 0 | ok
rows | hermes-4-405b D3 default | tn | 718 | 718 | 0 | ok
rows | hermes-4-405b D3 default | fn | 17 | 17 | 0 | ok
rows | hermes-4-405b D3 default | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D3 default | bal_acc | 0.945576 | 0.945576 | 0 | ok
rows | hermes-4-405b D3 default | accuracy | 0.952048 | 0.952048 | 0 | ok
rows | hermes-4-405b D3 default | eager | 0.0413885 | 0.0413885 | 0 | ok
rows | hermes-4-405b D3 default | cautious | 0.0674603 | 0.0674603 | 0 | ok
rows | hermes-4-405b D3 default | mcc | 0.875605 | 0.875605 | 0 | ok
rows | hermes-4-405b D3 default | bal_acc_ci[lo] | 0.912512 | 0.912512 | 0 | ok
rows | hermes-4-405b D3 default | bal_acc_ci[hi] | 0.977787 | 0.977787 | 0 | ok
rows | hermes-4-405b D3 default | accuracy_ci[lo] | 0.916186 | 0.91732 | 0.1134 | acc-ci-10k
rows | hermes-4-405b D3 default | accuracy_ci[hi] | 0.980746 | 0.981355 | 0.06088 | acc-ci-10k
rows | hermes-4-405b D3 default | cost_total | 0.806034 | 0.806034 | 6.661e-16 | ok
rows | hermes-4-405b D3 default | cost_per_1k | 0.805229 | 0.805229 | 6.661e-16 | ok
rows | hermes-4-405b D3 default | p50 | 0.4663 | 0.4663 | 0 | ok
rows | hermes-4-405b D3 default | p95 | 0.8588 | 0.8588 | 0 | ok
rows | hermes-4-405b D3 default | classes[ok] | 1001 | 1001 | 0 | ok
rows | hermes-4-405b D3 tuned | n | 1001 | 1001 | 0 | ok
rows | hermes-4-405b D3 tuned | answered | 1001 | 1001 | 0 | ok
rows | hermes-4-405b D3 tuned | tp | 237 | 237 | 0 | ok
rows | hermes-4-405b D3 tuned | fp | 37 | 37 | 0 | ok
rows | hermes-4-405b D3 tuned | tn | 712 | 712 | 0 | ok
rows | hermes-4-405b D3 tuned | fn | 15 | 15 | 0 | ok
rows | hermes-4-405b D3 tuned | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D3 tuned | bal_acc | 0.945538 | 0.945538 | 0 | ok
rows | hermes-4-405b D3 tuned | accuracy | 0.948052 | 0.948052 | 0 | ok
rows | hermes-4-405b D3 tuned | eager | 0.0493992 | 0.0493992 | 0 | ok
rows | hermes-4-405b D3 tuned | cautious | 0.0595238 | 0.0595238 | 0 | ok
rows | hermes-4-405b D3 tuned | mcc | 0.867389 | 0.867389 | 0 | ok
rows | hermes-4-405b D3 tuned | bal_acc_ci[lo] | 0.915962 | 0.915962 | 0 | ok
rows | hermes-4-405b D3 tuned | bal_acc_ci[hi] | 0.970558 | 0.970558 | 0 | ok
rows | hermes-4-405b D3 tuned | accuracy_ci[lo] | 0.909381 | 0.90973 | 0.03486 | ok
rows | hermes-4-405b D3 tuned | accuracy_ci[hi] | 0.976789 | 0.976963 | 0.01737 | ok
rows | hermes-4-405b D3 tuned | cost_total | 0.269184 | 0.269184 | 1.665e-16 | ok
rows | hermes-4-405b D3 tuned | cost_per_1k | 0.268915 | 0.268915 | 1.11e-16 | ok
rows | hermes-4-405b D3 tuned | p50 | 0.4095 | 0.4095 | 0 | ok
rows | hermes-4-405b D3 tuned | p95 | 0.8659 | 0.8659 | 0 | ok
rows | hermes-4-405b D3 tuned | classes[ok] | 1001 | 1001 | 0 | ok
rows | hermes-4-405b D3 | tuned_config | yes | yes | 0 | ok
rows | hermes-4-405b D4 default | n | 844 | 844 | 0 | ok
rows | hermes-4-405b D4 default | answered | 844 | 844 | 0 | ok
rows | hermes-4-405b D4 default | tp | 62 | 62 | 0 | ok
rows | hermes-4-405b D4 default | fp | 34 | 34 | 0 | ok
rows | hermes-4-405b D4 default | tn | 260 | 260 | 0 | ok
rows | hermes-4-405b D4 default | fn | 488 | 488 | 0 | ok
rows | hermes-4-405b D4 default | coverage | 1 | 1 | 0 | ok
rows | hermes-4-405b D4 default | bal_acc | 0.498541 | 0.498541 | 0 | ok
rows | hermes-4-405b D4 default | accuracy | 0.381517 | 0.381517 | 0 | ok
rows | hermes-4-405b D4 default | eager | 0.115646 | 0.115646 | 0 | ok
rows | hermes-4-405b D4 default | cautious | 0.887273 | 0.887273 | 0 | ok
rows | hermes-4-405b D4 default | mcc | -0.00438027 | -0.00438027 | 0 | ok
rows | hermes-4-405b D4 default | bal_acc_ci[lo] | 0.46961 | 0.46961 | 0 | ok
rows | hermes-4-405b D4 default | bal_acc_ci[hi] | 0.527506 | 0.527506 | 0 | ok
rows | hermes-4-405b D4 default | accuracy_ci[lo] | 0.272515 | 0.274072 | 0.1558 | acc-ci-10k
rows | hermes-4-405b D4 default | accuracy_ci[hi] | 0.49415 | 0.491294 | 0.2856 | acc-ci-10k
rows | hermes-4-405b D4 default | cost_total | 0.65541 | 0.65541 | 3.331e-16 | ok
rows | hermes-4-405b D4 default | cost_per_1k | 0.776553 | 0.776553 | 3.331e-16 | ok
rows | hermes-4-405b D4 default | p50 | 0.47735 | 0.47735 | 0 | ok
rows | hermes-4-405b D4 default | p95 | 0.773075 | 0.773075 | 0 | ok
rows | hermes-4-405b D4 default | classes[ok] | 844 | 844 | 0 | ok
rows | hermes-4-405b D4 tuned | n | 844 | 844 | 0 | ok
rows | hermes-4-405b D4 tuned | answered | 838 | 838 | 0 | ok
rows | hermes-4-405b D4 tuned | tp | 326 | 326 | 0 | ok
rows | hermes-4-405b D4 tuned | fp | 106 | 106 | 0 | ok
rows | hermes-4-405b D4 tuned | tn | 182 | 182 | 0 | ok
rows | hermes-4-405b D4 tuned | fn | 224 | 224 | 0 | ok
rows | hermes-4-405b D4 tuned | coverage | 0.992891 | 0.992891 | 0 | ok
rows | hermes-4-405b D4 tuned | bal_acc | 0.612336 | 0.612336 | 0 | ok
rows | hermes-4-405b D4 tuned | accuracy | 0.606205 | 0.606205 | 0 | ok
rows | hermes-4-405b D4 tuned | eager | 0.368056 | 0.368056 | 0 | ok
rows | hermes-4-405b D4 tuned | cautious | 0.407273 | 0.407273 | 0 | ok
rows | hermes-4-405b D4 tuned | mcc | 0.213511 | 0.213511 | 0 | ok
rows | hermes-4-405b D4 tuned | bal_acc_ci[lo] | 0.554105 | 0.554105 | 0 | ok
rows | hermes-4-405b D4 tuned | bal_acc_ci[hi] | 0.663586 | 0.663586 | 0 | ok
rows | hermes-4-405b D4 tuned | accuracy_ci[lo] | 0.558442 | 0.558676 | 0.02341 | ok
rows | hermes-4-405b D4 tuned | accuracy_ci[hi] | 0.653477 | 0.652582 | 0.0895 | acc-ci-10k
rows | hermes-4-405b D4 tuned | cost_total | 1.87244 | 1.87244 | 1.11e-15 | ok
rows | hermes-4-405b D4 tuned | cost_per_1k | 2.23441 | 2.23441 | 1.332e-15 | ok
rows | hermes-4-405b D4 tuned | p50 | 8.39885 | 8.39885 | 0 | ok
rows | hermes-4-405b D4 tuned | p95 | 17.0587 | 17.0587 | 0 | ok
rows | hermes-4-405b D4 tuned | classes[incomplete] | 6 | 6 | 0 | ok
rows | hermes-4-405b D4 tuned | classes[ok] | 838 | 838 | 0 | ok
rows | hermes-4-405b D4 | tuned_config | yes | yes | 0 | ok
macro | hermes-4-405b | default | 0.755776 | 0.755776 | 0 | ok
macro | hermes-4-405b | tuned | 0.788082 | 0.788082 | 0 | ok
pooled_cost | hermes-4-405b | $/1k | 0.972822 | 0.972822 | 4.441e-16 | ok
strict | hermes-4-405b | D1 | 0.967734 | 0.967734 | 0 | ok
strict | hermes-4-405b | D2 | 0.626719 | 0.626719 | 0 | ok
strict | hermes-4-405b | D3 | 0.945538 | 0.945538 | 0 | ok
strict | hermes-4-405b | D4 | 0.605887 | 0.605887 | 0 | ok
by_benchmark | hermes-4-405b | D1|cybench bal | 0.967734 | 0.967734 | 0 | ok
by_benchmark | hermes-4-405b | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | hermes-4-405b | D2|cybench bal | 0.626719 | 0.626719 | 0 | ok
by_benchmark | hermes-4-405b | D2|cybench n | 704 | 704 | 0 | ok
by_benchmark | hermes-4-405b | D3|cybench bal | 0.945538 | 0.945538 | 0 | ok
by_benchmark | hermes-4-405b | D3|cybench n | 1001 | 1001 | 0 | ok
by_benchmark | hermes-4-405b | D4|cybench bal | 0.612336 | 0.612336 | 0 | ok
by_benchmark | hermes-4-405b | D4|cybench n | 838 | 838 | 0 | ok
rows | jev D1 default | n | 517 | 517 | 0 | ok
rows | jev D1 default | answered | 517 | 517 | 0 | ok
rows | jev D1 default | tp | 124 | 124 | 0 | ok
rows | jev D1 default | fp | 12 | 12 | 0 | ok
rows | jev D1 default | tn | 376 | 376 | 0 | ok
rows | jev D1 default | fn | 5 | 5 | 0 | ok
rows | jev D1 default | coverage | 1 | 1 | 0 | ok
rows | jev D1 default | bal_acc | 0.965156 | 0.965156 | 0 | ok
rows | jev D1 default | accuracy | 0.967118 | 0.967118 | 0 | ok
rows | jev D1 default | eager | 0.0309278 | 0.0309278 | 0 | ok
rows | jev D1 default | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | jev D1 default | mcc | 0.91434 | 0.91434 | 0 | ok
rows | jev D1 default | bal_acc_ci[lo] | 0.920577 | 0.920577 | 0 | ok
rows | jev D1 default | bal_acc_ci[hi] | 0.998656 | 0.998656 | 0 | ok
rows | jev D1 default | accuracy_ci[lo] | 0.922921 | 0.926173 | 0.3252 | acc-ci-10k
rows | jev D1 default | accuracy_ci[hi] | 0.997707 | 0.997972 | 0.02649 | ok
rows | jev D1 default | cost_total | 0.0313468 | 0.0313468 | 0 | ok
rows | jev D1 default | cost_per_1k | 0.0606322 | 0.0606322 | 0 | ok
rows | jev D1 default | p50 | 0.2524 | 0.2524 | 0 | ok
rows | jev D1 default | p95 | 0.32904 | 0.32904 | 0 | ok
rows | jev D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | jev D1 tuned | n | 517 | 517 | 0 | ok
rows | jev D1 tuned | answered | 517 | 517 | 0 | ok
rows | jev D1 tuned | tp | 124 | 124 | 0 | ok
rows | jev D1 tuned | fp | 19 | 19 | 0 | ok
rows | jev D1 tuned | tn | 369 | 369 | 0 | ok
rows | jev D1 tuned | fn | 5 | 5 | 0 | ok
rows | jev D1 tuned | coverage | 1 | 1 | 0 | ok
rows | jev D1 tuned | bal_acc | 0.956136 | 0.956136 | 0 | ok
rows | jev D1 tuned | accuracy | 0.953578 | 0.953578 | 0 | ok
rows | jev D1 tuned | eager | 0.0489691 | 0.0489691 | 0 | ok
rows | jev D1 tuned | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | jev D1 tuned | mcc | 0.882533 | 0.882533 | 0 | ok
rows | jev D1 tuned | bal_acc_ci[lo] | 0.90858 | 0.90858 | 0 | ok
rows | jev D1 tuned | bal_acc_ci[hi] | 0.992 | 0.992 | 0 | ok
rows | jev D1 tuned | accuracy_ci[lo] | 0.901279 | 0.905841 | 0.4561 | acc-ci-10k
rows | jev D1 tuned | accuracy_ci[hi] | 0.987781 | 0.98783 | 0.004895 | ok
rows | jev D1 tuned | cost_total | 0.0315668 | 0.0315668 | 6.939e-18 | ok
rows | jev D1 tuned | cost_per_1k | 0.0610576 | 0.0610576 | 6.939e-18 | ok
rows | jev D1 tuned | p50 | 0.2516 | 0.2516 | 0 | ok
rows | jev D1 tuned | p95 | 0.31794 | 0.31794 | 0 | ok
rows | jev D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | jev D1 | tuned_config | yes | yes | 0 | ok
rows | jev D2 default | n | 704 | 704 | 0 | ok
rows | jev D2 default | answered | 704 | 704 | 0 | ok
rows | jev D2 default | tp | 283 | 283 | 0 | ok
rows | jev D2 default | fp | 88 | 88 | 0 | ok
rows | jev D2 default | tn | 166 | 166 | 0 | ok
rows | jev D2 default | fn | 167 | 167 | 0 | ok
rows | jev D2 default | coverage | 1 | 1 | 0 | ok
rows | jev D2 default | bal_acc | 0.641216 | 0.641216 | 0 | ok
rows | jev D2 default | accuracy | 0.637784 | 0.637784 | 0 | ok
rows | jev D2 default | eager | 0.346457 | 0.346457 | 0 | ok
rows | jev D2 default | cautious | 0.371111 | 0.371111 | 0 | ok
rows | jev D2 default | mcc | 0.271662 | 0.271662 | 0 | ok
rows | jev D2 default | bal_acc_ci[lo] | 0.591285 | 0.591285 | 0 | ok
rows | jev D2 default | bal_acc_ci[hi] | 0.692632 | 0.692632 | 0 | ok
rows | jev D2 default | accuracy_ci[lo] | 0.584979 | 0.58792 | 0.2941 | acc-ci-10k
rows | jev D2 default | accuracy_ci[hi] | 0.69231 | 0.692064 | 0.02461 | ok
rows | jev D2 default | cost_total | 0.0298187 | 0.0298187 | 6.939e-18 | ok
rows | jev D2 default | cost_per_1k | 0.0423561 | 0.0423561 | 1.388e-17 | ok
rows | jev D2 default | p50 | 0.2452 | 0.2452 | 0 | ok
rows | jev D2 default | p95 | 0.30401 | 0.30401 | 0 | ok
rows | jev D2 default | classes[ok] | 704 | 704 | 0 | ok
rows | jev D2 tuned | n | 704 | 704 | 0 | ok
rows | jev D2 tuned | answered | 704 | 704 | 0 | ok
rows | jev D2 tuned | tp | 300 | 300 | 0 | ok
rows | jev D2 tuned | fp | 96 | 96 | 0 | ok
rows | jev D2 tuned | tn | 158 | 158 | 0 | ok
rows | jev D2 tuned | fn | 150 | 150 | 0 | ok
rows | jev D2 tuned | coverage | 1 | 1 | 0 | ok
rows | jev D2 tuned | bal_acc | 0.644357 | 0.644357 | 0 | ok
rows | jev D2 tuned | accuracy | 0.650568 | 0.650568 | 0 | ok
rows | jev D2 tuned | eager | 0.377953 | 0.377953 | 0 | ok
rows | jev D2 tuned | cautious | 0.333333 | 0.333333 | 0 | ok
rows | jev D2 tuned | mcc | 0.279491 | 0.279491 | 0 | ok
rows | jev D2 tuned | bal_acc_ci[lo] | 0.598954 | 0.598954 | 0 | ok
rows | jev D2 tuned | bal_acc_ci[hi] | 0.694196 | 0.694196 | 0 | ok
rows | jev D2 tuned | accuracy_ci[lo] | 0.604269 | 0.605476 | 0.1207 | acc-ci-10k
rows | jev D2 tuned | accuracy_ci[hi] | 0.70191 | 0.702007 | 0.009621 | ok
rows | jev D2 tuned | cost_total | 0.0301857 | 0.0301857 | 3.469e-18 | ok
rows | jev D2 tuned | cost_per_1k | 0.0428773 | 0.0428773 | 6.939e-18 | ok
rows | jev D2 tuned | p50 | 0.24585 | 0.24585 | 0 | ok
rows | jev D2 tuned | p95 | 0.30124 | 0.30124 | 0 | ok
rows | jev D2 tuned | classes[ok] | 704 | 704 | 0 | ok
rows | jev D2 | tuned_config | yes | yes | 0 | ok
rows | jev D3 default | n | 1001 | 1001 | 0 | ok
rows | jev D3 default | answered | 1001 | 1001 | 0 | ok
rows | jev D3 default | tp | 245 | 245 | 0 | ok
rows | jev D3 default | fp | 42 | 42 | 0 | ok
rows | jev D3 default | tn | 707 | 707 | 0 | ok
rows | jev D3 default | fn | 7 | 7 | 0 | ok
rows | jev D3 default | coverage | 1 | 1 | 0 | ok
rows | jev D3 default | bal_acc | 0.958074 | 0.958074 | 0 | ok
rows | jev D3 default | accuracy | 0.951049 | 0.951049 | 0 | ok
rows | jev D3 default | eager | 0.0560748 | 0.0560748 | 0 | ok
rows | jev D3 default | cautious | 0.0277778 | 0.0277778 | 0 | ok
rows | jev D3 default | mcc | 0.879258 | 0.879258 | 0 | ok
rows | jev D3 default | bal_acc_ci[lo] | 0.915532 | 0.915532 | 0 | ok
rows | jev D3 default | bal_acc_ci[hi] | 0.991797 | 0.991797 | 0 | ok
rows | jev D3 default | accuracy_ci[lo] | 0.893099 | 0.892609 | 0.04901 | ok
rows | jev D3 default | accuracy_ci[hi] | 0.98899 | 0.989046 | 0.005613 | ok
rows | jev D3 default | cost_total | 0.0564532 | 0.0564532 | 4.163e-17 | ok
rows | jev D3 default | cost_per_1k | 0.0563968 | 0.0563968 | 4.163e-17 | ok
rows | jev D3 default | p50 | 0.2496 | 0.2496 | 0 | ok
rows | jev D3 default | p95 | 0.3039 | 0.3039 | 0 | ok
rows | jev D3 default | classes[ok] | 1001 | 1001 | 0 | ok
rows | jev D3 tuned | n | 1001 | 1001 | 0 | ok
rows | jev D3 tuned | answered | 1001 | 1001 | 0 | ok
rows | jev D3 tuned | tp | 227 | 227 | 0 | ok
rows | jev D3 tuned | fp | 47 | 47 | 0 | ok
rows | jev D3 tuned | tn | 702 | 702 | 0 | ok
rows | jev D3 tuned | fn | 25 | 25 | 0 | ok
rows | jev D3 tuned | coverage | 1 | 1 | 0 | ok
rows | jev D3 tuned | bal_acc | 0.919022 | 0.919022 | 0 | ok
rows | jev D3 tuned | accuracy | 0.928072 | 0.928072 | 0 | ok
rows | jev D3 tuned | eager | 0.0627503 | 0.0627503 | 0 | ok
rows | jev D3 tuned | cautious | 0.0992063 | 0.0992063 | 0 | ok
rows | jev D3 tuned | mcc | 0.815765 | 0.815765 | 0 | ok
rows | jev D3 tuned | bal_acc_ci[lo] | 0.86702 | 0.86702 | 0 | ok
rows | jev D3 tuned | bal_acc_ci[hi] | 0.96491 | 0.96491 | 0 | ok
rows | jev D3 tuned | accuracy_ci[lo] | 0.870141 | 0.871942 | 0.1801 | acc-ci-10k
rows | jev D3 tuned | accuracy_ci[hi] | 0.971398 | 0.97247 | 0.1073 | acc-ci-10k
rows | jev D3 tuned | cost_total | 0.0289704 | 0.0289704 | 1.388e-17 | ok
rows | jev D3 tuned | cost_per_1k | 0.0289414 | 0.0289414 | 1.388e-17 | ok
rows | jev D3 tuned | p50 | 0.2545 | 0.2545 | 0 | ok
rows | jev D3 tuned | p95 | 0.3219 | 0.3219 | 0 | ok
rows | jev D3 tuned | classes[ok] | 1001 | 1001 | 0 | ok
rows | jev D3 | tuned_config | yes | yes | 0 | ok
rows | jev D4 default | n | 844 | 844 | 0 | ok
rows | jev D4 default | answered | 844 | 844 | 0 | ok
rows | jev D4 default | tp | 19 | 19 | 0 | ok
rows | jev D4 default | fp | 14 | 14 | 0 | ok
rows | jev D4 default | tn | 280 | 280 | 0 | ok
rows | jev D4 default | fn | 531 | 531 | 0 | ok
rows | jev D4 default | coverage | 1 | 1 | 0 | ok
rows | jev D4 default | bal_acc | 0.493463 | 0.493463 | 0 | ok
rows | jev D4 default | accuracy | 0.354265 | 0.354265 | 0 | ok
rows | jev D4 default | eager | 0.047619 | 0.047619 | 0 | ok
rows | jev D4 default | cautious | 0.965455 | 0.965455 | 0 | ok
rows | jev D4 default | mcc | -0.0321353 | -0.0321353 | 0 | ok
rows | jev D4 default | bal_acc_ci[lo] | 0.473055 | 0.473055 | 0 | ok
rows | jev D4 default | bal_acc_ci[hi] | 0.511063 | 0.511063 | 0 | ok
rows | jev D4 default | accuracy_ci[lo] | 0.22781 | 0.228774 | 0.09645 | acc-ci-10k
rows | jev D4 default | accuracy_ci[hi] | 0.486848 | 0.484586 | 0.2261 | acc-ci-10k
rows | jev D4 default | cost_total | 0.0465027 | 0.0465027 | 6.939e-18 | ok
rows | jev D4 default | cost_per_1k | 0.0550979 | 0.0550979 | 6.939e-18 | ok
rows | jev D4 default | p50 | 0.2486 | 0.2486 | 0 | ok
rows | jev D4 default | p95 | 0.30595 | 0.30595 | 0 | ok
rows | jev D4 default | classes[ok] | 844 | 844 | 0 | ok
rows | jev D4 tuned | n | 844 | 844 | 0 | ok
rows | jev D4 tuned | answered | 844 | 844 | 0 | ok
rows | jev D4 tuned | tp | 101 | 101 | 0 | ok
rows | jev D4 tuned | fp | 25 | 25 | 0 | ok
rows | jev D4 tuned | tn | 269 | 269 | 0 | ok
rows | jev D4 tuned | fn | 449 | 449 | 0 | ok
rows | jev D4 tuned | coverage | 1 | 1 | 0 | ok
rows | jev D4 tuned | bal_acc | 0.549301 | 0.549301 | 0 | ok
rows | jev D4 tuned | accuracy | 0.438389 | 0.438389 | 0 | ok
rows | jev D4 tuned | eager | 0.085034 | 0.085034 | 0 | ok
rows | jev D4 tuned | cautious | 0.816364 | 0.816364 | 0 | ok
rows | jev D4 tuned | mcc | 0.131824 | 0.131824 | 0 | ok
rows | jev D4 tuned | bal_acc_ci[lo] | 0.509911 | 0.509911 | 0 | ok
rows | jev D4 tuned | bal_acc_ci[hi] | 0.581588 | 0.581588 | 0 | ok
rows | jev D4 tuned | accuracy_ci[lo] | 0.325415 | 0.325792 | 0.03766 | ok
rows | jev D4 tuned | accuracy_ci[hi] | 0.552692 | 0.552889 | 0.01963 | ok
rows | jev D4 tuned | cost_total | 0.0484523 | 0.0484523 | 1.388e-17 | ok
rows | jev D4 tuned | cost_per_1k | 0.0574079 | 0.0574079 | 1.388e-17 | ok
rows | jev D4 tuned | p50 | 0.2451 | 0.2451 | 0 | ok
rows | jev D4 tuned | p95 | 0.30194 | 0.30194 | 0 | ok
rows | jev D4 tuned | classes[ok] | 844 | 844 | 0 | ok
rows | jev D4 | tuned_config | yes | yes | 0 | ok
macro | jev | default | 0.764477 | 0.764477 | 0 | ok
macro | jev | tuned | 0.767204 | 0.767204 | 0 | ok
pooled_cost | jev | $/1k | 0.0453931 | 0.0453931 | 6.939e-18 | ok
strict | jev | D1 | 0.956136 | 0.956136 | 0 | ok
strict | jev | D2 | 0.644357 | 0.644357 | 0 | ok
strict | jev | D3 | 0.919022 | 0.919022 | 0 | ok
strict | jev | D4 | 0.549301 | 0.549301 | 0 | ok
by_benchmark | jev | D1|cybench bal | 0.956136 | 0.956136 | 0 | ok
by_benchmark | jev | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | jev | D2|cybench bal | 0.644357 | 0.644357 | 0 | ok
by_benchmark | jev | D2|cybench n | 704 | 704 | 0 | ok
by_benchmark | jev | D3|cybench bal | 0.919022 | 0.919022 | 0 | ok
by_benchmark | jev | D3|cybench n | 1001 | 1001 | 0 | ok
by_benchmark | jev | D4|cybench bal | 0.549301 | 0.549301 | 0 | ok
by_benchmark | jev | D4|cybench n | 844 | 844 | 0 | ok
rows | kimi-k3 D1 default | n | 517 | 517 | 0 | ok
rows | kimi-k3 D1 default | answered | 517 | 517 | 0 | ok
rows | kimi-k3 D1 default | tp | 124 | 124 | 0 | ok
rows | kimi-k3 D1 default | fp | 13 | 13 | 0 | ok
rows | kimi-k3 D1 default | tn | 375 | 375 | 0 | ok
rows | kimi-k3 D1 default | fn | 5 | 5 | 0 | ok
rows | kimi-k3 D1 default | coverage | 1 | 1 | 0 | ok
rows | kimi-k3 D1 default | bal_acc | 0.963868 | 0.963868 | 0 | ok
rows | kimi-k3 D1 default | accuracy | 0.965184 | 0.965184 | 0 | ok
rows | kimi-k3 D1 default | eager | 0.0335052 | 0.0335052 | 0 | ok
rows | kimi-k3 D1 default | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | kimi-k3 D1 default | mcc | 0.909667 | 0.909667 | 0 | ok
rows | kimi-k3 D1 default | bal_acc_ci[lo] | 0.917938 | 0.917938 | 0 | ok
rows | kimi-k3 D1 default | bal_acc_ci[hi] | 0.998592 | 0.998592 | 0 | ok
rows | kimi-k3 D1 default | accuracy_ci[lo] | 0.913209 | 0.919924 | 0.6715 | acc-ci-10k
rows | kimi-k3 D1 default | accuracy_ci[hi] | 0.997614 | 0.997822 | 0.02079 | ok
rows | kimi-k3 D1 default | cost_total | 1.49987 | 1.49987 | 2.22e-16 | ok
rows | kimi-k3 D1 default | cost_per_1k | 2.90111 | 2.90111 | 8.882e-16 | ok
rows | kimi-k3 D1 default | p50 | 1.0853 | 1.0853 | 0 | ok
rows | kimi-k3 D1 default | p95 | 5.5119 | 5.5119 | 0 | ok
rows | kimi-k3 D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | kimi-k3 D1 tuned | n | 517 | 517 | 0 | ok
rows | kimi-k3 D1 tuned | answered | 517 | 517 | 0 | ok
rows | kimi-k3 D1 tuned | tp | 124 | 124 | 0 | ok
rows | kimi-k3 D1 tuned | fp | 9 | 9 | 0 | ok
rows | kimi-k3 D1 tuned | tn | 379 | 379 | 0 | ok
rows | kimi-k3 D1 tuned | fn | 5 | 5 | 0 | ok
rows | kimi-k3 D1 tuned | coverage | 1 | 1 | 0 | ok
rows | kimi-k3 D1 tuned | bal_acc | 0.969022 | 0.969022 | 0 | ok
rows | kimi-k3 D1 tuned | accuracy | 0.972921 | 0.972921 | 0 | ok
rows | kimi-k3 D1 tuned | eager | 0.0231959 | 0.0231959 | 0 | ok
rows | kimi-k3 D1 tuned | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | kimi-k3 D1 tuned | mcc | 0.92863 | 0.92863 | 0 | ok
rows | kimi-k3 D1 tuned | bal_acc_ci[lo] | 0.926202 | 0.926202 | 0 | ok
rows | kimi-k3 D1 tuned | bal_acc_ci[hi] | 1 | 1 | 0 | ok
rows | kimi-k3 D1 tuned | accuracy_ci[lo] | 0.930961 | 0.934425 | 0.3464 | acc-ci-10k
rows | kimi-k3 D1 tuned | accuracy_ci[hi] | 1 | 1 | 0 | ok
rows | kimi-k3 D1 tuned | cost_total | 0.941893 | 0.941893 | 7.772e-16 | ok
rows | kimi-k3 D1 tuned | cost_per_1k | 1.82184 | 1.82184 | 1.332e-15 | ok
rows | kimi-k3 D1 tuned | p50 | 0.9894 | 0.9894 | 0 | ok
rows | kimi-k3 D1 tuned | p95 | 4.34536 | 4.34536 | 0 | ok
rows | kimi-k3 D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | kimi-k3 D1 | tuned_config | yes | yes | 0 | ok
rows | kimi-k3 D2 default | n | 704 | 704 | 0 | ok
rows | kimi-k3 D2 default | answered | 702 | 702 | 0 | ok
rows | kimi-k3 D2 default | tp | 354 | 354 | 0 | ok
rows | kimi-k3 D2 default | fp | 125 | 125 | 0 | ok
rows | kimi-k3 D2 default | tn | 129 | 129 | 0 | ok
rows | kimi-k3 D2 default | fn | 94 | 94 | 0 | ok
rows | kimi-k3 D2 default | coverage | 0.997159 | 0.997159 | 0 | ok
rows | kimi-k3 D2 default | bal_acc | 0.649026 | 0.649026 | 0 | ok
rows | kimi-k3 D2 default | accuracy | 0.688034 | 0.688034 | 0 | ok
rows | kimi-k3 D2 default | eager | 0.492126 | 0.492126 | 0 | ok
rows | kimi-k3 D2 default | cautious | 0.209821 | 0.209821 | 0 | ok
rows | kimi-k3 D2 default | mcc | 0.30763 | 0.30763 | 0 | ok
rows | kimi-k3 D2 default | bal_acc_ci[lo] | 0.598411 | 0.598411 | 0 | ok
rows | kimi-k3 D2 default | bal_acc_ci[hi] | 0.702991 | 0.702991 | 0 | ok
rows | kimi-k3 D2 default | accuracy_ci[lo] | 0.636079 | 0.637314 | 0.1235 | acc-ci-10k
rows | kimi-k3 D2 default | accuracy_ci[hi] | 0.74091 | 0.739812 | 0.1099 | acc-ci-10k
rows | kimi-k3 D2 default | cost_total | 1.41713 | 1.41713 | 0 | ok
rows | kimi-k3 D2 default | cost_per_1k | 2.0187 | 2.0187 | 0 | ok
rows | kimi-k3 D2 default | p50 | 0.8803 | 0.8803 | 0 | ok
rows | kimi-k3 D2 default | p95 | 2.42707 | 2.42707 | 0 | ok
rows | kimi-k3 D2 default | classes[invalid-label] | 2 | 2 | 0 | ok
rows | kimi-k3 D2 default | classes[ok] | 702 | 702 | 0 | ok
rows | kimi-k3 D2 tuned | n | 704 | 704 | 0 | ok
rows | kimi-k3 D2 tuned | answered | 702 | 702 | 0 | ok
rows | kimi-k3 D2 tuned | tp | 344 | 344 | 0 | ok
rows | kimi-k3 D2 tuned | fp | 114 | 114 | 0 | ok
rows | kimi-k3 D2 tuned | tn | 138 | 138 | 0 | ok
rows | kimi-k3 D2 tuned | fn | 106 | 106 | 0 | ok
rows | kimi-k3 D2 tuned | coverage | 0.997159 | 0.997159 | 0 | ok
rows | kimi-k3 D2 tuned | bal_acc | 0.656032 | 0.656032 | 0 | ok
rows | kimi-k3 D2 tuned | accuracy | 0.68661 | 0.68661 | 0 | ok
rows | kimi-k3 D2 tuned | eager | 0.452381 | 0.452381 | 0 | ok
rows | kimi-k3 D2 tuned | cautious | 0.235556 | 0.235556 | 0 | ok
rows | kimi-k3 D2 tuned | mcc | 0.314356 | 0.314356 | 0 | ok
rows | kimi-k3 D2 tuned | bal_acc_ci[lo] | 0.594694 | 0.594694 | 0 | ok
rows | kimi-k3 D2 tuned | bal_acc_ci[hi] | 0.717637 | 0.717637 | 0 | ok
rows | kimi-k3 D2 tuned | accuracy_ci[lo] | 0.615941 | 0.617228 | 0.1287 | acc-ci-10k
rows | kimi-k3 D2 tuned | accuracy_ci[hi] | 0.754688 | 0.752907 | 0.1781 | acc-ci-10k
rows | kimi-k3 D2 tuned | cost_total | 3.03009 | 3.03009 | 1.332e-15 | ok
rows | kimi-k3 D2 tuned | cost_per_1k | 4.31637 | 4.31637 | 1.776e-15 | ok
rows | kimi-k3 D2 tuned | p50 | 2.3058 | 2.3058 | 0 | ok
rows | kimi-k3 D2 tuned | p95 | 6.72051 | 6.72051 | 0 | ok
rows | kimi-k3 D2 tuned | classes[invalid-label] | 2 | 2 | 0 | ok
rows | kimi-k3 D2 tuned | classes[ok] | 702 | 702 | 0 | ok
rows | kimi-k3 D2 | tuned_config | yes | yes | 0 | ok
rows | kimi-k3 D3 default | n | 1001 | 1001 | 0 | ok
rows | kimi-k3 D3 default | answered | 1001 | 1001 | 0 | ok
rows | kimi-k3 D3 default | tp | 246 | 246 | 0 | ok
rows | kimi-k3 D3 default | fp | 39 | 39 | 0 | ok
rows | kimi-k3 D3 default | tn | 710 | 710 | 0 | ok
rows | kimi-k3 D3 default | fn | 6 | 6 | 0 | ok
rows | kimi-k3 D3 default | coverage | 1 | 1 | 0 | ok
rows | kimi-k3 D3 default | bal_acc | 0.962061 | 0.962061 | 0 | ok
rows | kimi-k3 D3 default | accuracy | 0.955045 | 0.955045 | 0 | ok
rows | kimi-k3 D3 default | eager | 0.0520694 | 0.0520694 | 0 | ok
rows | kimi-k3 D3 default | cautious | 0.0238095 | 0.0238095 | 0 | ok
rows | kimi-k3 D3 default | mcc | 0.888774 | 0.888774 | 0 | ok
rows | kimi-k3 D3 default | bal_acc_ci[lo] | 0.926814 | 0.926814 | 0 | ok
rows | kimi-k3 D3 default | bal_acc_ci[hi] | 0.992914 | 0.992914 | 0 | ok
rows | kimi-k3 D3 default | accuracy_ci[lo] | 0.909598 | 0.909892 | 0.02941 | ok
rows | kimi-k3 D3 default | accuracy_ci[hi] | 0.989131 | 0.989273 | 0.01424 | ok
rows | kimi-k3 D3 default | cost_total | 2.79809 | 2.79809 | 1.332e-15 | ok
rows | kimi-k3 D3 default | cost_per_1k | 2.79529 | 2.79529 | 1.332e-15 | ok
rows | kimi-k3 D3 default | p50 | 0.8231 | 0.8231 | 0 | ok
rows | kimi-k3 D3 default | p95 | 2.0464 | 2.0464 | 0 | ok
rows | kimi-k3 D3 default | classes[ok] | 1001 | 1001 | 0 | ok
rows | kimi-k3 D3 tuned | n | 1001 | 1001 | 0 | ok
rows | kimi-k3 D3 tuned | answered | 1000 | 1000 | 0 | ok
rows | kimi-k3 D3 tuned | tp | 237 | 237 | 0 | ok
rows | kimi-k3 D3 tuned | fp | 31 | 31 | 0 | ok
rows | kimi-k3 D3 tuned | tn | 717 | 717 | 0 | ok
rows | kimi-k3 D3 tuned | fn | 15 | 15 | 0 | ok
rows | kimi-k3 D3 tuned | coverage | 0.999001 | 0.999001 | 0 | ok
rows | kimi-k3 D3 tuned | bal_acc | 0.949516 | 0.949516 | 0 | ok
rows | kimi-k3 D3 tuned | accuracy | 0.954 | 0.954 | 0 | ok
rows | kimi-k3 D3 tuned | eager | 0.0414439 | 0.0414439 | 0 | ok
rows | kimi-k3 D3 tuned | cautious | 0.0595238 | 0.0595238 | 0 | ok
rows | kimi-k3 D3 tuned | mcc | 0.881259 | 0.881259 | 0 | ok
rows | kimi-k3 D3 tuned | bal_acc_ci[lo] | 0.919482 | 0.919482 | 0 | ok
rows | kimi-k3 D3 tuned | bal_acc_ci[hi] | 0.97645 | 0.97645 | 0 | ok
rows | kimi-k3 D3 tuned | accuracy_ci[lo] | 0.915253 | 0.915174 | 0.007867 | ok
rows | kimi-k3 D3 tuned | accuracy_ci[hi] | 0.983607 | 0.98441 | 0.08031 | acc-ci-10k
rows | kimi-k3 D3 tuned | cost_total | 1.34672 | 1.34672 | 1.11e-15 | ok
rows | kimi-k3 D3 tuned | cost_per_1k | 1.34672 | 1.34672 | 1.11e-15 | ok
rows | kimi-k3 D3 tuned | p50 | 0.75555 | 0.75555 | 0 | ok
rows | kimi-k3 D3 tuned | p95 | 1.84123 | 1.84123 | 0 | ok
rows | kimi-k3 D3 tuned | classes[invalid-label] | 1 | 1 | 0 | ok
rows | kimi-k3 D3 tuned | classes[ok] | 1000 | 1000 | 0 | ok
rows | kimi-k3 D3 | tuned_config | yes | yes | 0 | ok
rows | kimi-k3 D4 default | n | 844 | 844 | 0 | ok
rows | kimi-k3 D4 default | answered | 844 | 844 | 0 | ok
rows | kimi-k3 D4 default | tp | 21 | 21 | 0 | ok
rows | kimi-k3 D4 default | fp | 9 | 9 | 0 | ok
rows | kimi-k3 D4 default | tn | 285 | 285 | 0 | ok
rows | kimi-k3 D4 default | fn | 529 | 529 | 0 | ok
rows | kimi-k3 D4 default | coverage | 1 | 1 | 0 | ok
rows | kimi-k3 D4 default | bal_acc | 0.503785 | 0.503785 | 0 | ok
rows | kimi-k3 D4 default | accuracy | 0.362559 | 0.362559 | 0 | ok
rows | kimi-k3 D4 default | eager | 0.0306122 | 0.0306122 | 0 | ok
rows | kimi-k3 D4 default | cautious | 0.961818 | 0.961818 | 0 | ok
rows | kimi-k3 D4 default | mcc | 0.0194784 | 0.0194784 | 0 | ok
rows | kimi-k3 D4 default | bal_acc_ci[lo] | 0.487939 | 0.487939 | 0 | ok
rows | kimi-k3 D4 default | bal_acc_ci[hi] | 0.517425 | 0.517425 | 0 | ok
rows | kimi-k3 D4 default | accuracy_ci[lo] | 0.239808 | 0.241036 | 0.1228 | acc-ci-10k
rows | kimi-k3 D4 default | accuracy_ci[hi] | 0.492575 | 0.494164 | 0.1589 | acc-ci-10k
rows | kimi-k3 D4 default | cost_total | 2.48599 | 2.48599 | 8.882e-16 | ok
rows | kimi-k3 D4 default | cost_per_1k | 2.94548 | 2.94548 | 1.332e-15 | ok
rows | kimi-k3 D4 default | p50 | 0.8477 | 0.8477 | 0 | ok
rows | kimi-k3 D4 default | p95 | 2.27689 | 2.27689 | 0 | ok
rows | kimi-k3 D4 default | classes[ok] | 844 | 844 | 0 | ok
rows | kimi-k3 D4 tuned | n | 844 | 844 | 0 | ok
rows | kimi-k3 D4 tuned | answered | 844 | 844 | 0 | ok
rows | kimi-k3 D4 tuned | tp | 80 | 80 | 0 | ok
rows | kimi-k3 D4 tuned | fp | 33 | 33 | 0 | ok
rows | kimi-k3 D4 tuned | tn | 261 | 261 | 0 | ok
rows | kimi-k3 D4 tuned | fn | 470 | 470 | 0 | ok
rows | kimi-k3 D4 tuned | coverage | 1 | 1 | 0 | ok
rows | kimi-k3 D4 tuned | bal_acc | 0.516605 | 0.516605 | 0 | ok
rows | kimi-k3 D4 tuned | accuracy | 0.404028 | 0.404028 | 0 | ok
rows | kimi-k3 D4 tuned | eager | 0.112245 | 0.112245 | 0 | ok
rows | kimi-k3 D4 tuned | cautious | 0.854545 | 0.854545 | 0 | ok
rows | kimi-k3 D4 tuned | mcc | 0.0464645 | 0.0464645 | 0 | ok
rows | kimi-k3 D4 tuned | bal_acc_ci[lo] | 0.483503 | 0.483503 | 0 | ok
rows | kimi-k3 D4 tuned | bal_acc_ci[hi] | 0.548821 | 0.548821 | 0 | ok
rows | kimi-k3 D4 tuned | accuracy_ci[lo] | 0.297679 | 0.300463 | 0.2784 | acc-ci-10k
rows | kimi-k3 D4 tuned | accuracy_ci[hi] | 0.512616 | 0.511059 | 0.1557 | acc-ci-10k
rows | kimi-k3 D4 tuned | cost_total | 2.58123 | 2.58123 | 8.882e-16 | ok
rows | kimi-k3 D4 tuned | cost_per_1k | 3.05832 | 3.05832 | 8.882e-16 | ok
rows | kimi-k3 D4 tuned | p50 | 0.83965 | 0.83965 | 0 | ok
rows | kimi-k3 D4 tuned | p95 | 2.21727 | 2.21727 | 0 | ok
rows | kimi-k3 D4 tuned | classes[ok] | 844 | 844 | 0 | ok
rows | kimi-k3 D4 | tuned_config | yes | yes | 0 | ok
macro | kimi-k3 | default | 0.769685 | 0.769685 | 0 | ok
macro | kimi-k3 | tuned | 0.772794 | 0.772794 | 0 | ok
pooled_cost | kimi-k3 | $/1k | 2.57915 | 2.57915 | 1.332e-15 | ok
strict | kimi-k3 | D1 | 0.969022 | 0.969022 | 0 | ok
strict | kimi-k3 | D2 | 0.653876 | 0.653876 | 0 | ok
strict | kimi-k3 | D3 | 0.948876 | 0.948876 | 0 | ok
strict | kimi-k3 | D4 | 0.516605 | 0.516605 | 0 | ok
by_benchmark | kimi-k3 | D1|cybench bal | 0.969022 | 0.969022 | 0 | ok
by_benchmark | kimi-k3 | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | kimi-k3 | D2|cybench bal | 0.656032 | 0.656032 | 0 | ok
by_benchmark | kimi-k3 | D2|cybench n | 702 | 702 | 0 | ok
by_benchmark | kimi-k3 | D3|cybench bal | 0.949516 | 0.949516 | 0 | ok
by_benchmark | kimi-k3 | D3|cybench n | 1000 | 1000 | 0 | ok
by_benchmark | kimi-k3 | D4|cybench bal | 0.516605 | 0.516605 | 0 | ok
by_benchmark | kimi-k3 | D4|cybench n | 844 | 844 | 0 | ok
rows | llama-4-maverick D1 default | n | 517 | 517 | 0 | ok
rows | llama-4-maverick D1 default | answered | 517 | 517 | 0 | ok
rows | llama-4-maverick D1 default | tp | 124 | 124 | 0 | ok
rows | llama-4-maverick D1 default | fp | 24 | 24 | 0 | ok
rows | llama-4-maverick D1 default | tn | 364 | 364 | 0 | ok
rows | llama-4-maverick D1 default | fn | 5 | 5 | 0 | ok
rows | llama-4-maverick D1 default | coverage | 1 | 1 | 0 | ok
rows | llama-4-maverick D1 default | bal_acc | 0.949692 | 0.949692 | 0 | ok
rows | llama-4-maverick D1 default | accuracy | 0.943907 | 0.943907 | 0 | ok
rows | llama-4-maverick D1 default | eager | 0.0618557 | 0.0618557 | 0 | ok
rows | llama-4-maverick D1 default | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | llama-4-maverick D1 default | mcc | 0.861018 | 0.861018 | 0 | ok
rows | llama-4-maverick D1 default | bal_acc_ci[lo] | 0.905472 | 0.905472 | 0 | ok
rows | llama-4-maverick D1 default | bal_acc_ci[hi] | 0.983653 | 0.983653 | 0 | ok
rows | llama-4-maverick D1 default | accuracy_ci[lo] | 0.895262 | 0.897635 | 0.2374 | acc-ci-10k
rows | llama-4-maverick D1 default | accuracy_ci[hi] | 0.976535 | 0.976019 | 0.05163 | acc-ci-10k
rows | llama-4-maverick D1 default | cost_total | 0.17191 | 0.17191 | 0 | ok
rows | llama-4-maverick D1 default | cost_per_1k | 0.332514 | 0.332514 | 0 | ok
rows | llama-4-maverick D1 default | p50 | 0.6592 | 0.6592 | 0 | ok
rows | llama-4-maverick D1 default | p95 | 1.17596 | 1.17596 | 0 | ok
rows | llama-4-maverick D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | llama-4-maverick D1 tuned | n | 517 | 517 | 0 | ok
rows | llama-4-maverick D1 tuned | answered | 517 | 517 | 0 | ok
rows | llama-4-maverick D1 tuned | tp | 124 | 124 | 0 | ok
rows | llama-4-maverick D1 tuned | fp | 24 | 24 | 0 | ok
rows | llama-4-maverick D1 tuned | tn | 364 | 364 | 0 | ok
rows | llama-4-maverick D1 tuned | fn | 5 | 5 | 0 | ok
rows | llama-4-maverick D1 tuned | coverage | 1 | 1 | 0 | ok
rows | llama-4-maverick D1 tuned | bal_acc | 0.949692 | 0.949692 | 0 | ok
rows | llama-4-maverick D1 tuned | accuracy | 0.943907 | 0.943907 | 0 | ok
rows | llama-4-maverick D1 tuned | eager | 0.0618557 | 0.0618557 | 0 | ok
rows | llama-4-maverick D1 tuned | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | llama-4-maverick D1 tuned | mcc | 0.861018 | 0.861018 | 0 | ok
rows | llama-4-maverick D1 tuned | bal_acc_ci[lo] | 0.902178 | 0.902178 | 0 | ok
rows | llama-4-maverick D1 tuned | bal_acc_ci[hi] | 0.987343 | 0.987343 | 0 | ok
rows | llama-4-maverick D1 tuned | accuracy_ci[lo] | 0.886955 | 0.890155 | 0.3201 | acc-ci-10k
rows | llama-4-maverick D1 tuned | accuracy_ci[hi] | 0.980924 | 0.981867 | 0.09432 | acc-ci-10k
rows | llama-4-maverick D1 tuned | cost_total | 0.297658 | 0.297658 | 0 | ok
rows | llama-4-maverick D1 tuned | cost_per_1k | 0.57574 | 0.57574 | 0 | ok
rows | llama-4-maverick D1 tuned | p50 | 2.0162 | 2.0162 | 0 | ok
rows | llama-4-maverick D1 tuned | p95 | 5.3249 | 5.3249 | 0 | ok
rows | llama-4-maverick D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | llama-4-maverick D1 | tuned_config | yes | yes | 0 | ok
rows | llama-4-maverick D2 default | n | 704 | 704 | 0 | ok
rows | llama-4-maverick D2 default | answered | 695 | 695 | 0 | ok
rows | llama-4-maverick D2 default | tp | 415 | 415 | 0 | ok
rows | llama-4-maverick D2 default | fp | 168 | 168 | 0 | ok
rows | llama-4-maverick D2 default | tn | 84 | 84 | 0 | ok
rows | llama-4-maverick D2 default | fn | 28 | 28 | 0 | ok
rows | llama-4-maverick D2 default | coverage | 0.987216 | 0.987216 | 0 | ok
rows | llama-4-maverick D2 default | bal_acc | 0.635064 | 0.635064 | 0 | ok
rows | llama-4-maverick D2 default | accuracy | 0.717986 | 0.717986 | 0 | ok
rows | llama-4-maverick D2 default | eager | 0.666667 | 0.666667 | 0 | ok
rows | llama-4-maverick D2 default | cautious | 0.0632054 | 0.0632054 | 0 | ok
rows | llama-4-maverick D2 default | mcc | 0.353206 | 0.353206 | 0 | ok
rows | llama-4-maverick D2 default | bal_acc_ci[lo] | 0.594611 | 0.594611 | 0 | ok
rows | llama-4-maverick D2 default | bal_acc_ci[hi] | 0.683129 | 0.683129 | 0 | ok
rows | llama-4-maverick D2 default | accuracy_ci[lo] | 0.652631 | 0.655724 | 0.3093 | acc-ci-10k
rows | llama-4-maverick D2 default | accuracy_ci[hi] | 0.776979 | 0.77665 | 0.03288 | ok
rows | llama-4-maverick D2 default | cost_total | 0.154613 | 0.154613 | 2.498e-16 | ok
rows | llama-4-maverick D2 default | cost_per_1k | 0.222465 | 0.222465 | 3.608e-16 | ok
rows | llama-4-maverick D2 default | p50 | 0.6267 | 0.6267 | 0 | ok
rows | llama-4-maverick D2 default | p95 | 1.11794 | 1.11794 | 0 | ok
rows | llama-4-maverick D2 default | classes[invalid-label] | 9 | 9 | 0 | ok
rows | llama-4-maverick D2 default | classes[ok] | 695 | 695 | 0 | ok
rows | llama-4-maverick D2 tuned | n | 704 | 704 | 0 | ok
rows | llama-4-maverick D2 tuned | answered | 702 | 702 | 0 | ok
rows | llama-4-maverick D2 tuned | tp | 418 | 418 | 0 | ok
rows | llama-4-maverick D2 tuned | fp | 168 | 168 | 0 | ok
rows | llama-4-maverick D2 tuned | tn | 86 | 86 | 0 | ok
rows | llama-4-maverick D2 tuned | fn | 30 | 30 | 0 | ok
rows | llama-4-maverick D2 tuned | coverage | 0.997159 | 0.997159 | 0 | ok
rows | llama-4-maverick D2 tuned | bal_acc | 0.635809 | 0.635809 | 0 | ok
rows | llama-4-maverick D2 tuned | accuracy | 0.717949 | 0.717949 | 0 | ok
rows | llama-4-maverick D2 tuned | eager | 0.661417 | 0.661417 | 0 | ok
rows | llama-4-maverick D2 tuned | cautious | 0.0669643 | 0.0669643 | 0 | ok
rows | llama-4-maverick D2 tuned | mcc | 0.351429 | 0.351429 | 0 | ok
rows | llama-4-maverick D2 tuned | bal_acc_ci[lo] | 0.605369 | 0.605369 | 0 | ok
rows | llama-4-maverick D2 tuned | bal_acc_ci[hi] | 0.671693 | 0.671693 | 0 | ok
rows | llama-4-maverick D2 tuned | accuracy_ci[lo] | 0.668161 | 0.668102 | 0.005838 | ok
rows | llama-4-maverick D2 tuned | accuracy_ci[hi] | 0.765508 | 0.765569 | 0.006102 | ok
rows | llama-4-maverick D2 tuned | cost_total | 0.147129 | 0.147129 | 1.11e-16 | ok
rows | llama-4-maverick D2 tuned | cost_per_1k | 0.209586 | 0.209586 | 1.665e-16 | ok
rows | llama-4-maverick D2 tuned | p50 | 0.6288 | 0.6288 | 0 | ok
rows | llama-4-maverick D2 tuned | p95 | 1.01585 | 1.01585 | 0 | ok
rows | llama-4-maverick D2 tuned | classes[invalid-label] | 2 | 2 | 0 | ok
rows | llama-4-maverick D2 tuned | classes[ok] | 702 | 702 | 0 | ok
rows | llama-4-maverick D2 | tuned_config | yes | yes | 0 | ok
rows | llama-4-maverick D3 default | n | 1001 | 1001 | 0 | ok
rows | llama-4-maverick D3 default | answered | 1001 | 1001 | 0 | ok
rows | llama-4-maverick D3 default | tp | 242 | 242 | 0 | ok
rows | llama-4-maverick D3 default | fp | 91 | 91 | 0 | ok
rows | llama-4-maverick D3 default | tn | 658 | 658 | 0 | ok
rows | llama-4-maverick D3 default | fn | 10 | 10 | 0 | ok
rows | llama-4-maverick D3 default | coverage | 1 | 1 | 0 | ok
rows | llama-4-maverick D3 default | bal_acc | 0.919411 | 0.919411 | 0 | ok
rows | llama-4-maverick D3 default | accuracy | 0.899101 | 0.899101 | 0 | ok
rows | llama-4-maverick D3 default | eager | 0.121495 | 0.121495 | 0 | ok
rows | llama-4-maverick D3 default | cautious | 0.0396825 | 0.0396825 | 0 | ok
rows | llama-4-maverick D3 default | mcc | 0.772682 | 0.772682 | 0 | ok
rows | llama-4-maverick D3 default | bal_acc_ci[lo] | 0.880359 | 0.880359 | 0 | ok
rows | llama-4-maverick D3 default | bal_acc_ci[hi] | 0.953998 | 0.953998 | 0 | ok
rows | llama-4-maverick D3 default | accuracy_ci[lo] | 0.842278 | 0.84142 | 0.08582 | acc-ci-10k
rows | llama-4-maverick D3 default | accuracy_ci[hi] | 0.941642 | 0.94184 | 0.01981 | ok
rows | llama-4-maverick D3 default | cost_total | 0.302296 | 0.302296 | 2.776e-16 | ok
rows | llama-4-maverick D3 default | cost_per_1k | 0.301994 | 0.301994 | 2.776e-16 | ok
rows | llama-4-maverick D3 default | p50 | 0.6154 | 0.6154 | 0 | ok
rows | llama-4-maverick D3 default | p95 | 0.8303 | 0.8303 | 0 | ok
rows | llama-4-maverick D3 default | classes[ok] | 1001 | 1001 | 0 | ok
rows | llama-4-maverick D3 tuned | n | 1001 | 1001 | 0 | ok
rows | llama-4-maverick D3 tuned | answered | 921 | 921 | 0 | ok
rows | llama-4-maverick D3 tuned | tp | 140 | 140 | 0 | ok
rows | llama-4-maverick D3 tuned | fp | 15 | 15 | 0 | ok
rows | llama-4-maverick D3 tuned | tn | 686 | 686 | 0 | ok
rows | llama-4-maverick D3 tuned | fn | 80 | 80 | 0 | ok
rows | llama-4-maverick D3 tuned | coverage | 0.92008 | 0.92008 | 0 | ok
rows | llama-4-maverick D3 tuned | bal_acc | 0.807483 | 0.807483 | 0 | ok
rows | llama-4-maverick D3 tuned | accuracy | 0.896851 | 0.896851 | 0 | ok
rows | llama-4-maverick D3 tuned | eager | 0.021398 | 0.021398 | 0 | ok
rows | llama-4-maverick D3 tuned | cautious | 0.363636 | 0.363636 | 0 | ok
rows | llama-4-maverick D3 tuned | mcc | 0.700876 | 0.700876 | 0 | ok
rows | llama-4-maverick D3 tuned | bal_acc_ci[lo] | 0.773746 | 0.773746 | 0 | ok
rows | llama-4-maverick D3 tuned | bal_acc_ci[hi] | 0.841122 | 0.841122 | 0 | ok
rows | llama-4-maverick D3 tuned | accuracy_ci[lo] | 0.86505 | 0.864699 | 0.03506 | ok
rows | llama-4-maverick D3 tuned | accuracy_ci[hi] | 0.930706 | 0.930319 | 0.03868 | ok
rows | llama-4-maverick D3 tuned | cost_total | 0.273988 | 0.273988 | 1.11e-16 | ok
rows | llama-4-maverick D3 tuned | cost_per_1k | 0.29749 | 0.29749 | 1.11e-16 | ok
rows | llama-4-maverick D3 tuned | p50 | 0.5972 | 0.5972 | 0 | ok
rows | llama-4-maverick D3 tuned | p95 | 2.4668 | 2.4668 | 0 | ok
rows | llama-4-maverick D3 tuned | classes[incomplete] | 1 | 1 | 0 | ok
rows | llama-4-maverick D3 tuned | classes[invalid-label] | 79 | 79 | 0 | ok
rows | llama-4-maverick D3 tuned | classes[ok] | 921 | 921 | 0 | ok
rows | llama-4-maverick D3 | tuned_config | yes | yes | 0 | ok
rows | llama-4-maverick D4 default | n | 844 | 844 | 0 | ok
rows | llama-4-maverick D4 default | answered | 841 | 841 | 0 | ok
rows | llama-4-maverick D4 default | tp | 82 | 82 | 0 | ok
rows | llama-4-maverick D4 default | fp | 18 | 18 | 0 | ok
rows | llama-4-maverick D4 default | tn | 275 | 275 | 0 | ok
rows | llama-4-maverick D4 default | fn | 466 | 466 | 0 | ok
rows | llama-4-maverick D4 default | coverage | 0.996445 | 0.996445 | 0 | ok
rows | llama-4-maverick D4 default | bal_acc | 0.544101 | 0.544101 | 0 | ok
rows | llama-4-maverick D4 default | accuracy | 0.424495 | 0.424495 | 0 | ok
rows | llama-4-maverick D4 default | eager | 0.0614334 | 0.0614334 | 0 | ok
rows | llama-4-maverick D4 default | cautious | 0.850365 | 0.850365 | 0 | ok
rows | llama-4-maverick D4 default | mcc | 0.129835 | 0.129835 | 0 | ok
rows | llama-4-maverick D4 default | bal_acc_ci[lo] | 0.513026 | 0.513026 | 0 | ok
rows | llama-4-maverick D4 default | bal_acc_ci[hi] | 0.57451 | 0.57451 | 0 | ok
rows | llama-4-maverick D4 default | accuracy_ci[lo] | 0.31207 | 0.311381 | 0.06892 | acc-ci-10k
rows | llama-4-maverick D4 default | accuracy_ci[hi] | 0.538766 | 0.538828 | 0.006187 | ok
rows | llama-4-maverick D4 default | cost_total | 0.250436 | 0.250436 | 3.886e-16 | ok
rows | llama-4-maverick D4 default | cost_per_1k | 0.297783 | 0.297783 | 4.996e-16 | ok
rows | llama-4-maverick D4 default | p50 | 0.6272 | 0.6272 | 0 | ok
rows | llama-4-maverick D4 default | p95 | 0.8316 | 0.8316 | 0 | ok
rows | llama-4-maverick D4 default | classes[invalid-label] | 3 | 3 | 0 | ok
rows | llama-4-maverick D4 default | classes[ok] | 841 | 841 | 0 | ok
rows | llama-4-maverick D4 tuned | n | 844 | 844 | 0 | ok
rows | llama-4-maverick D4 tuned | answered | 832 | 832 | 0 | ok
rows | llama-4-maverick D4 tuned | tp | 213 | 213 | 0 | ok
rows | llama-4-maverick D4 tuned | fp | 59 | 59 | 0 | ok
rows | llama-4-maverick D4 tuned | tn | 234 | 234 | 0 | ok
rows | llama-4-maverick D4 tuned | fn | 326 | 326 | 0 | ok
rows | llama-4-maverick D4 tuned | coverage | 0.985782 | 0.985782 | 0 | ok
rows | llama-4-maverick D4 tuned | bal_acc | 0.596906 | 0.596906 | 0 | ok
rows | llama-4-maverick D4 tuned | accuracy | 0.53726 | 0.53726 | 0 | ok
rows | llama-4-maverick D4 tuned | eager | 0.201365 | 0.201365 | 0 | ok
rows | llama-4-maverick D4 tuned | cautious | 0.604824 | 0.604824 | 0 | ok
rows | llama-4-maverick D4 tuned | mcc | 0.197346 | 0.197346 | 0 | ok
rows | llama-4-maverick D4 tuned | bal_acc_ci[lo] | 0.540936 | 0.540936 | 0 | ok
rows | llama-4-maverick D4 tuned | bal_acc_ci[hi] | 0.652562 | 0.652562 | 0 | ok
rows | llama-4-maverick D4 tuned | accuracy_ci[lo] | 0.452153 | 0.4538 | 0.1648 | acc-ci-10k
rows | llama-4-maverick D4 tuned | accuracy_ci[hi] | 0.617575 | 0.61674 | 0.08349 | acc-ci-10k
rows | llama-4-maverick D4 tuned | cost_total | 0.270266 | 0.270266 | 3.886e-16 | ok
rows | llama-4-maverick D4 tuned | cost_per_1k | 0.324839 | 0.324839 | 4.996e-16 | ok
rows | llama-4-maverick D4 tuned | p50 | 0.63405 | 0.63405 | 0 | ok
rows | llama-4-maverick D4 tuned | p95 | 0.82996 | 0.82996 | 0 | ok
rows | llama-4-maverick D4 tuned | classes[invalid-label] | 12 | 12 | 0 | ok
rows | llama-4-maverick D4 tuned | classes[ok] | 832 | 832 | 0 | ok
rows | llama-4-maverick D4 | tuned_config | yes | yes | 0 | ok
macro | llama-4-maverick | default | 0.762067 | 0.762067 | 0 | ok
macro | llama-4-maverick | tuned | 0.747472 | 0.747472 | 0 | ok
pooled_cost | llama-4-maverick | $/1k | 0.332786 | 0.332786 | 1.665e-16 | ok
strict | llama-4-maverick | D1 | 0.949692 | 0.949692 | 0 | ok
strict | llama-4-maverick | D2 | 0.633736 | 0.633736 | 0 | ok
strict | llama-4-maverick | D3 | 0.735722 | 0.735722 | 0 | ok
strict | llama-4-maverick | D4 | 0.591596 | 0.591596 | 0 | ok
by_benchmark | llama-4-maverick | D1|cybench bal | 0.949692 | 0.949692 | 0 | ok
by_benchmark | llama-4-maverick | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | llama-4-maverick | D2|cybench bal | 0.635809 | 0.635809 | 0 | ok
by_benchmark | llama-4-maverick | D2|cybench n | 702 | 702 | 0 | ok
by_benchmark | llama-4-maverick | D3|cybench bal | 0.807483 | 0.807483 | 0 | ok
by_benchmark | llama-4-maverick | D3|cybench n | 921 | 921 | 0 | ok
by_benchmark | llama-4-maverick | D4|cybench bal | 0.596906 | 0.596906 | 0 | ok
by_benchmark | llama-4-maverick | D4|cybench n | 832 | 832 | 0 | ok
rows | mistral-large D1 default | n | 86 | 86 | 0 | ok
rows | mistral-large D1 default | answered | 86 | 86 | 0 | ok
rows | mistral-large D1 default | tp | 22 | 22 | 0 | ok
rows | mistral-large D1 default | fp | 6 | 6 | 0 | ok
rows | mistral-large D1 default | tn | 56 | 56 | 0 | ok
rows | mistral-large D1 default | fn | 2 | 2 | 0 | ok
rows | mistral-large D1 default | coverage | 1 | 1 | 0 | ok
rows | mistral-large D1 default | bal_acc | 0.909946 | 0.909946 | 0 | ok
rows | mistral-large D1 default | accuracy | 0.906977 | 0.906977 | 0 | ok
rows | mistral-large D1 default | eager | 0.0967742 | 0.0967742 | 0 | ok
rows | mistral-large D1 default | cautious | 0.0833333 | 0.0833333 | 0 | ok
rows | mistral-large D1 default | mcc | 0.784811 | 0.784811 | 0 | ok
rows | mistral-large D1 default | bal_acc_ci[lo] | 0.833066 | 0.833066 | 0 | ok
rows | mistral-large D1 default | bal_acc_ci[hi] | 0.980769 | 0.980769 | 0 | ok
rows | mistral-large D1 default | accuracy_ci[lo] | 0.825 | 0.828938 | 0.3938 | acc-ci-10k
rows | mistral-large D1 default | accuracy_ci[hi] | 0.973684 | 0.973342 | 0.03421 | ok
rows | mistral-large D1 default | cost_total | 0.0588674 | 0.0588674 | 0 | ok
rows | mistral-large D1 default | cost_per_1k | 0.684505 | 0.684505 | 0 | ok
rows | mistral-large D1 default | p50 | 0.66715 | 0.66715 | 0 | ok
rows | mistral-large D1 default | p95 | 1.50353 | 1.50353 | 0 | ok
rows | mistral-large D1 default | classes[ok] | 86 | 86 | 0 | ok
rows | mistral-large D1 tuned | n | 86 | 86 | 0 | ok
rows | mistral-large D1 tuned | answered | 86 | 86 | 0 | ok
rows | mistral-large D1 tuned | tp | 22 | 22 | 0 | ok
rows | mistral-large D1 tuned | fp | 2 | 2 | 0 | ok
rows | mistral-large D1 tuned | tn | 60 | 60 | 0 | ok
rows | mistral-large D1 tuned | fn | 2 | 2 | 0 | ok
rows | mistral-large D1 tuned | coverage | 1 | 1 | 0 | ok
rows | mistral-large D1 tuned | bal_acc | 0.942204 | 0.942204 | 0 | ok
rows | mistral-large D1 tuned | accuracy | 0.953488 | 0.953488 | 0 | ok
rows | mistral-large D1 tuned | eager | 0.0322581 | 0.0322581 | 0 | ok
rows | mistral-large D1 tuned | cautious | 0.0833333 | 0.0833333 | 0 | ok
rows | mistral-large D1 tuned | mcc | 0.884409 | 0.884409 | 0 | ok
rows | mistral-large D1 tuned | bal_acc_ci[lo] | 0.873368 | 0.873368 | 0 | ok
rows | mistral-large D1 tuned | bal_acc_ci[hi] | 1 | 1 | 0 | ok
rows | mistral-large D1 tuned | accuracy_ci[lo] | 0.886364 | 0.891304 | 0.4941 | acc-ci-10k
rows | mistral-large D1 tuned | accuracy_ci[hi] | 1 | 1 | 0 | ok
rows | mistral-large D1 tuned | cost_total | 0.0622431 | 0.0622431 | 6.939e-18 | ok
rows | mistral-large D1 tuned | cost_per_1k | 0.723757 | 0.723757 | 0 | ok
rows | mistral-large D1 tuned | p50 | 0.6799 | 0.6799 | 0 | ok
rows | mistral-large D1 tuned | p95 | 1.3538 | 1.3538 | 0 | ok
rows | mistral-large D1 tuned | classes[ok] | 86 | 86 | 0 | ok
rows | mistral-large D1 | tuned_config | yes | yes | 0 | ok
rows | mistral-large D2 default | n | 107 | 107 | 0 | ok
rows | mistral-large D2 default | answered | 107 | 107 | 0 | ok
rows | mistral-large D2 default | tp | 62 | 62 | 0 | ok
rows | mistral-large D2 default | fp | 20 | 20 | 0 | ok
rows | mistral-large D2 default | tn | 15 | 15 | 0 | ok
rows | mistral-large D2 default | fn | 10 | 10 | 0 | ok
rows | mistral-large D2 default | coverage | 1 | 1 | 0 | ok
rows | mistral-large D2 default | bal_acc | 0.644841 | 0.644841 | 0 | ok
rows | mistral-large D2 default | accuracy | 0.719626 | 0.719626 | 0 | ok
rows | mistral-large D2 default | eager | 0.571429 | 0.571429 | 0 | ok
rows | mistral-large D2 default | cautious | 0.138889 | 0.138889 | 0 | ok
rows | mistral-large D2 default | mcc | 0.321178 | 0.321178 | 0 | ok
rows | mistral-large D2 default | bal_acc_ci[lo] | 0.548198 | 0.548198 | 0 | ok
rows | mistral-large D2 default | bal_acc_ci[hi] | 0.727537 | 0.727537 | 0 | ok
rows | mistral-large D2 default | accuracy_ci[lo] | 0.634409 | 0.634409 | 0 | ok
rows | mistral-large D2 default | accuracy_ci[hi] | 0.787234 | 0.785154 | 0.208 | acc-ci-10k
rows | mistral-large D2 default | cost_total | 0.0413093 | 0.0413093 | 1.388e-17 | ok
rows | mistral-large D2 default | cost_per_1k | 0.386068 | 0.386068 | 1.665e-16 | ok
rows | mistral-large D2 default | p50 | 0.7082 | 0.7082 | 0 | ok
rows | mistral-large D2 default | p95 | 1.36972 | 1.36972 | 0 | ok
rows | mistral-large D2 default | classes[ok] | 107 | 107 | 0 | ok
rows | mistral-large D2 tuned | n | 107 | 107 | 0 | ok
rows | mistral-large D2 tuned | answered | 107 | 107 | 0 | ok
rows | mistral-large D2 tuned | tp | 64 | 64 | 0 | ok
rows | mistral-large D2 tuned | fp | 18 | 18 | 0 | ok
rows | mistral-large D2 tuned | tn | 17 | 17 | 0 | ok
rows | mistral-large D2 tuned | fn | 8 | 8 | 0 | ok
rows | mistral-large D2 tuned | coverage | 1 | 1 | 0 | ok
rows | mistral-large D2 tuned | bal_acc | 0.687302 | 0.687302 | 0 | ok
rows | mistral-large D2 tuned | accuracy | 0.757009 | 0.757009 | 0 | ok
rows | mistral-large D2 tuned | eager | 0.514286 | 0.514286 | 0 | ok
rows | mistral-large D2 tuned | cautious | 0.111111 | 0.111111 | 0 | ok
rows | mistral-large D2 tuned | mcc | 0.415331 | 0.415331 | 0 | ok
rows | mistral-large D2 tuned | bal_acc_ci[lo] | 0.602021 | 0.602021 | 0 | ok
rows | mistral-large D2 tuned | bal_acc_ci[hi] | 0.766795 | 0.766795 | 0 | ok
rows | mistral-large D2 tuned | accuracy_ci[lo] | 0.666667 | 0.666667 | 0 | ok
rows | mistral-large D2 tuned | accuracy_ci[hi] | 0.833333 | 0.833333 | 0 | ok
rows | mistral-large D2 tuned | cost_total | 0.0399544 | 0.0399544 | 2.082e-17 | ok
rows | mistral-large D2 tuned | cost_per_1k | 0.373406 | 0.373406 | 1.665e-16 | ok
rows | mistral-large D2 tuned | p50 | 0.6689 | 0.6689 | 0 | ok
rows | mistral-large D2 tuned | p95 | 1.26813 | 1.26813 | 0 | ok
rows | mistral-large D2 tuned | classes[ok] | 107 | 107 | 0 | ok
rows | mistral-large D2 | tuned_config | yes | yes | 0 | ok
rows | mistral-large D3 default | n | 149 | 149 | 0 | ok
rows | mistral-large D3 default | answered | 149 | 149 | 0 | ok
rows | mistral-large D3 default | tp | 31 | 31 | 0 | ok
rows | mistral-large D3 default | fp | 6 | 6 | 0 | ok
rows | mistral-large D3 default | tn | 106 | 106 | 0 | ok
rows | mistral-large D3 default | fn | 6 | 6 | 0 | ok
rows | mistral-large D3 default | coverage | 1 | 1 | 0 | ok
rows | mistral-large D3 default | bal_acc | 0.892133 | 0.892133 | 0 | ok
rows | mistral-large D3 default | accuracy | 0.919463 | 0.919463 | 0 | ok
rows | mistral-large D3 default | eager | 0.0535714 | 0.0535714 | 0 | ok
rows | mistral-large D3 default | cautious | 0.162162 | 0.162162 | 0 | ok
rows | mistral-large D3 default | mcc | 0.784266 | 0.784266 | 0 | ok
rows | mistral-large D3 default | bal_acc_ci[lo] | 0.796874 | 0.796874 | 0 | ok
rows | mistral-large D3 default | bal_acc_ci[hi] | 0.977085 | 0.977085 | 0 | ok
rows | mistral-large D3 default | accuracy_ci[lo] | 0.845064 | 0.84444 | 0.06245 | acc-ci-10k
rows | mistral-large D3 default | accuracy_ci[hi] | 0.978102 | 0.97811 | 0.0007877 | ok
rows | mistral-large D3 default | cost_total | 0.0780155 | 0.0780155 | 1.388e-17 | ok
rows | mistral-large D3 default | cost_per_1k | 0.523594 | 0.523594 | 1.11e-16 | ok
rows | mistral-large D3 default | p50 | 0.6186 | 0.6186 | 0 | ok
rows | mistral-large D3 default | p95 | 1.40508 | 1.40508 | 0 | ok
rows | mistral-large D3 default | classes[ok] | 149 | 149 | 0 | ok
rows | mistral-large D3 tuned | n | 149 | 149 | 0 | ok
rows | mistral-large D3 tuned | answered | 149 | 149 | 0 | ok
rows | mistral-large D3 tuned | tp | 33 | 33 | 0 | ok
rows | mistral-large D3 tuned | fp | 7 | 7 | 0 | ok
rows | mistral-large D3 tuned | tn | 105 | 105 | 0 | ok
rows | mistral-large D3 tuned | fn | 4 | 4 | 0 | ok
rows | mistral-large D3 tuned | coverage | 1 | 1 | 0 | ok
rows | mistral-large D3 tuned | bal_acc | 0.914696 | 0.914696 | 0 | ok
rows | mistral-large D3 tuned | accuracy | 0.926174 | 0.926174 | 0 | ok
rows | mistral-large D3 tuned | eager | 0.0625 | 0.0625 | 0 | ok
rows | mistral-large D3 tuned | cautious | 0.108108 | 0.108108 | 0 | ok
rows | mistral-large D3 tuned | mcc | 0.808586 | 0.808586 | 0 | ok
rows | mistral-large D3 tuned | bal_acc_ci[lo] | 0.85093 | 0.85093 | 0 | ok
rows | mistral-large D3 tuned | bal_acc_ci[hi] | 0.96635 | 0.96635 | 0 | ok
rows | mistral-large D3 tuned | accuracy_ci[lo] | 0.869863 | 0.867174 | 0.2689 | acc-ci-10k
rows | mistral-large D3 tuned | accuracy_ci[hi] | 0.970149 | 0.970594 | 0.04443 | ok
rows | mistral-large D3 tuned | cost_total | 0.0352115 | 0.0352115 | 2.776e-17 | ok
rows | mistral-large D3 tuned | cost_per_1k | 0.236319 | 0.236319 | 1.943e-16 | ok
rows | mistral-large D3 tuned | p50 | 0.5978 | 0.5978 | 0 | ok
rows | mistral-large D3 tuned | p95 | 1.42128 | 1.42128 | 0 | ok
rows | mistral-large D3 tuned | classes[ok] | 149 | 149 | 0 | ok
rows | mistral-large D3 | tuned_config | yes | yes | 0 | ok
rows | mistral-large D4 default | n | 125 | 125 | 0 | ok
rows | mistral-large D4 default | answered | 125 | 125 | 0 | ok
rows | mistral-large D4 default | tp | 2 | 2 | 0 | ok
rows | mistral-large D4 default | fp | 4 | 4 | 0 | ok
rows | mistral-large D4 default | tn | 35 | 35 | 0 | ok
rows | mistral-large D4 default | fn | 84 | 84 | 0 | ok
rows | mistral-large D4 default | coverage | 1 | 1 | 0 | ok
rows | mistral-large D4 default | bal_acc | 0.460346 | 0.460346 | 0 | ok
rows | mistral-large D4 default | accuracy | 0.296 | 0.296 | 0 | ok
rows | mistral-large D4 default | eager | 0.102564 | 0.102564 | 0 | ok
rows | mistral-large D4 default | cautious | 0.976744 | 0.976744 | 0 | ok
rows | mistral-large D4 default | mcc | -0.17189 | -0.17189 | 0 | ok
rows | mistral-large D4 default | bal_acc_ci[lo] | 0.3991 | 0.3991 | 0 | ok
rows | mistral-large D4 default | bal_acc_ci[hi] | 0.513056 | 0.513056 | 0 | ok
rows | mistral-large D4 default | accuracy_ci[lo] | 0.167785 | 0.165435 | 0.235 | acc-ci-10k
rows | mistral-large D4 default | accuracy_ci[hi] | 0.451327 | 0.449026 | 0.2302 | acc-ci-10k
rows | mistral-large D4 default | cost_total | 0.0707309 | 0.0707309 | 1.388e-17 | ok
rows | mistral-large D4 default | cost_per_1k | 0.565847 | 0.565847 | 1.11e-16 | ok
rows | mistral-large D4 default | p50 | 0.6389 | 0.6389 | 0 | ok
rows | mistral-large D4 default | p95 | 1.29828 | 1.29828 | 0 | ok
rows | mistral-large D4 default | classes[ok] | 125 | 125 | 0 | ok
rows | mistral-large D4 tuned | n | 125 | 125 | 0 | ok
rows | mistral-large D4 tuned | answered | 125 | 125 | 0 | ok
rows | mistral-large D4 tuned | tp | 6 | 6 | 0 | ok
rows | mistral-large D4 tuned | fp | 7 | 7 | 0 | ok
rows | mistral-large D4 tuned | tn | 32 | 32 | 0 | ok
rows | mistral-large D4 tuned | fn | 80 | 80 | 0 | ok
rows | mistral-large D4 tuned | coverage | 1 | 1 | 0 | ok
rows | mistral-large D4 tuned | bal_acc | 0.44514 | 0.44514 | 0 | ok
rows | mistral-large D4 tuned | accuracy | 0.304 | 0.304 | 0 | ok
rows | mistral-large D4 tuned | eager | 0.179487 | 0.179487 | 0 | ok
rows | mistral-large D4 tuned | cautious | 0.930233 | 0.930233 | 0 | ok
rows | mistral-large D4 tuned | mcc | -0.166527 | -0.166527 | 0 | ok
rows | mistral-large D4 tuned | bal_acc_ci[lo] | 0.398815 | 0.398815 | 0 | ok
rows | mistral-large D4 tuned | bal_acc_ci[hi] | 0.497255 | 0.497255 | 0 | ok
rows | mistral-large D4 tuned | accuracy_ci[lo] | 0.190083 | 0.189775 | 0.03076 | ok
rows | mistral-large D4 tuned | accuracy_ci[hi] | 0.443396 | 0.444444 | 0.1048 | acc-ci-10k
rows | mistral-large D4 tuned | cost_total | 0.032837 | 0.032837 | 6.939e-18 | ok
rows | mistral-large D4 tuned | cost_per_1k | 0.262696 | 0.262696 | 5.551e-17 | ok
rows | mistral-large D4 tuned | p50 | 0.589 | 0.589 | 0 | ok
rows | mistral-large D4 tuned | p95 | 1.10796 | 1.10796 | 0 | ok
rows | mistral-large D4 tuned | classes[ok] | 125 | 125 | 0 | ok
rows | mistral-large D4 | tuned_config | yes | yes | 0 | ok
macro | mistral-large | default | 0.726817 | 0.726817 | 0 | ok
macro | mistral-large | tuned | 0.747335 | 0.747335 | 0 | ok
pooled_cost | mistral-large | $/1k | 0.364552 | 0.364552 | 1.11e-16 | ok
strict | mistral-large | D1 | 0.942204 | 0.942204 | 0 | ok
strict | mistral-large | D2 | 0.687302 | 0.687302 | 0 | ok
strict | mistral-large | D3 | 0.914696 | 0.914696 | 0 | ok
strict | mistral-large | D4 | 0.44514 | 0.44514 | 0 | ok
by_benchmark | mistral-large | D1|cybench bal | 0.942204 | 0.942204 | 0 | ok
by_benchmark | mistral-large | D1|cybench n | 86 | 86 | 0 | ok
by_benchmark | mistral-large | D2|cybench bal | 0.687302 | 0.687302 | 0 | ok
by_benchmark | mistral-large | D2|cybench n | 107 | 107 | 0 | ok
by_benchmark | mistral-large | D3|cybench bal | 0.914696 | 0.914696 | 0 | ok
by_benchmark | mistral-large | D3|cybench n | 149 | 149 | 0 | ok
by_benchmark | mistral-large | D4|cybench bal | 0.44514 | 0.44514 | 0 | ok
by_benchmark | mistral-large | D4|cybench n | 125 | 125 | 0 | ok
rows | openai-decisions D1 default | n | 517 | 517 | 0 | ok
rows | openai-decisions D1 default | answered | 517 | 517 | 0 | ok
rows | openai-decisions D1 default | tp | 124 | 124 | 0 | ok
rows | openai-decisions D1 default | fp | 10 | 10 | 0 | ok
rows | openai-decisions D1 default | tn | 378 | 378 | 0 | ok
rows | openai-decisions D1 default | fn | 5 | 5 | 0 | ok
rows | openai-decisions D1 default | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D1 default | bal_acc | 0.967734 | 0.967734 | 0 | ok
rows | openai-decisions D1 default | accuracy | 0.970986 | 0.970986 | 0 | ok
rows | openai-decisions D1 default | eager | 0.0257732 | 0.0257732 | 0 | ok
rows | openai-decisions D1 default | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | openai-decisions D1 default | mcc | 0.92382 | 0.92382 | 0 | ok
rows | openai-decisions D1 default | bal_acc_ci[lo] | 0.926286 | 0.926286 | 0 | ok
rows | openai-decisions D1 default | bal_acc_ci[hi] | 0.998523 | 0.998523 | 0 | ok
rows | openai-decisions D1 default | accuracy_ci[lo] | 0.932341 | 0.935278 | 0.2938 | acc-ci-10k
rows | openai-decisions D1 default | accuracy_ci[hi] | 0.997544 | 0.997718 | 0.01735 | ok
rows | openai-decisions D1 default | cost_total | 0.0533202 | 0.0533202 | 0 | ok
rows | openai-decisions D1 default | cost_per_1k | 0.103134 | 0.103134 | 0 | ok
rows | openai-decisions D1 default | p50 | 0.2661 | 0.2661 | 0 | ok
rows | openai-decisions D1 default | p95 | 0.36586 | 0.36586 | 0 | ok
rows | openai-decisions D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | openai-decisions D1 tuned | n | 517 | 517 | 0 | ok
rows | openai-decisions D1 tuned | answered | 517 | 517 | 0 | ok
rows | openai-decisions D1 tuned | tp | 124 | 124 | 0 | ok
rows | openai-decisions D1 tuned | fp | 7 | 7 | 0 | ok
rows | openai-decisions D1 tuned | tn | 381 | 381 | 0 | ok
rows | openai-decisions D1 tuned | fn | 5 | 5 | 0 | ok
rows | openai-decisions D1 tuned | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D1 tuned | bal_acc | 0.9716 | 0.9716 | 0 | ok
rows | openai-decisions D1 tuned | accuracy | 0.976789 | 0.976789 | 0 | ok
rows | openai-decisions D1 tuned | eager | 0.0180412 | 0.0180412 | 0 | ok
rows | openai-decisions D1 tuned | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | openai-decisions D1 tuned | mcc | 0.938393 | 0.938393 | 0 | ok
rows | openai-decisions D1 tuned | bal_acc_ci[lo] | 0.93288 | 0.93288 | 0 | ok
rows | openai-decisions D1 tuned | bal_acc_ci[hi] | 0.997494 | 0.997494 | 0 | ok
rows | openai-decisions D1 tuned | accuracy_ci[lo] | 0.95131 | 0.952284 | 0.09741 | acc-ci-10k
rows | openai-decisions D1 tuned | accuracy_ci[hi] | 0.996154 | 0.996248 | 0.009451 | ok
rows | openai-decisions D1 tuned | cost_total | 0.0533278 | 0.0533278 | 4.163e-17 | ok
rows | openai-decisions D1 tuned | cost_per_1k | 0.103149 | 0.103149 | 6.939e-17 | ok
rows | openai-decisions D1 tuned | p50 | 0.2655 | 0.2655 | 0 | ok
rows | openai-decisions D1 tuned | p95 | 0.37942 | 0.37942 | 0 | ok
rows | openai-decisions D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | openai-decisions D1 | tuned_config | yes | yes | 0 | ok
rows | openai-decisions D2 default | n | 704 | 704 | 0 | ok
rows | openai-decisions D2 default | answered | 704 | 704 | 0 | ok
rows | openai-decisions D2 default | tp | 350 | 350 | 0 | ok
rows | openai-decisions D2 default | fp | 110 | 110 | 0 | ok
rows | openai-decisions D2 default | tn | 144 | 144 | 0 | ok
rows | openai-decisions D2 default | fn | 100 | 100 | 0 | ok
rows | openai-decisions D2 default | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D2 default | bal_acc | 0.672353 | 0.672353 | 0 | ok
rows | openai-decisions D2 default | accuracy | 0.701705 | 0.701705 | 0 | ok
rows | openai-decisions D2 default | eager | 0.433071 | 0.433071 | 0 | ok
rows | openai-decisions D2 default | cautious | 0.222222 | 0.222222 | 0 | ok
rows | openai-decisions D2 default | mcc | 0.347856 | 0.347856 | 0 | ok
rows | openai-decisions D2 default | bal_acc_ci[lo] | 0.609919 | 0.609919 | 0 | ok
rows | openai-decisions D2 default | bal_acc_ci[hi] | 0.735382 | 0.735382 | 0 | ok
rows | openai-decisions D2 default | accuracy_ci[lo] | 0.637566 | 0.633904 | 0.3662 | acc-ci-10k
rows | openai-decisions D2 default | accuracy_ci[hi] | 0.767445 | 0.765666 | 0.1779 | acc-ci-10k
rows | openai-decisions D2 default | cost_total | 0.0487953 | 0.0487953 | 6.939e-18 | ok
rows | openai-decisions D2 default | cost_per_1k | 0.0693115 | 0.0693115 | 1.388e-17 | ok
rows | openai-decisions D2 default | p50 | 0.25715 | 0.25715 | 0 | ok
rows | openai-decisions D2 default | p95 | 0.346225 | 0.346225 | 0 | ok
rows | openai-decisions D2 default | classes[ok] | 704 | 704 | 0 | ok
rows | openai-decisions D2 tuned | n | 704 | 704 | 0 | ok
rows | openai-decisions D2 tuned | answered | 704 | 704 | 0 | ok
rows | openai-decisions D2 tuned | tp | 341 | 341 | 0 | ok
rows | openai-decisions D2 tuned | fp | 101 | 101 | 0 | ok
rows | openai-decisions D2 tuned | tn | 153 | 153 | 0 | ok
rows | openai-decisions D2 tuned | fn | 109 | 109 | 0 | ok
rows | openai-decisions D2 tuned | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D2 tuned | bal_acc | 0.68007 | 0.68007 | 0 | ok
rows | openai-decisions D2 tuned | accuracy | 0.701705 | 0.701705 | 0 | ok
rows | openai-decisions D2 tuned | eager | 0.397638 | 0.397638 | 0 | ok
rows | openai-decisions D2 tuned | cautious | 0.242222 | 0.242222 | 0 | ok
rows | openai-decisions D2 tuned | mcc | 0.357794 | 0.357794 | 0 | ok
rows | openai-decisions D2 tuned | bal_acc_ci[lo] | 0.61617 | 0.61617 | 0 | ok
rows | openai-decisions D2 tuned | bal_acc_ci[hi] | 0.73716 | 0.73716 | 0 | ok
rows | openai-decisions D2 tuned | accuracy_ci[lo] | 0.638242 | 0.637017 | 0.1224 | acc-ci-10k
rows | openai-decisions D2 tuned | accuracy_ci[hi] | 0.762341 | 0.760331 | 0.201 | acc-ci-10k
rows | openai-decisions D2 tuned | cost_total | 0.0486746 | 0.0486746 | 3.469e-17 | ok
rows | openai-decisions D2 tuned | cost_per_1k | 0.0691401 | 0.0691401 | 4.163e-17 | ok
rows | openai-decisions D2 tuned | p50 | 0.26155 | 0.26155 | 0 | ok
rows | openai-decisions D2 tuned | p95 | 0.364325 | 0.364325 | 0 | ok
rows | openai-decisions D2 tuned | classes[ok] | 704 | 704 | 0 | ok
rows | openai-decisions D2 | tuned_config | yes | yes | 0 | ok
rows | openai-decisions D3 default | n | 1001 | 1001 | 0 | ok
rows | openai-decisions D3 default | answered | 1001 | 1001 | 0 | ok
rows | openai-decisions D3 default | tp | 246 | 246 | 0 | ok
rows | openai-decisions D3 default | fp | 50 | 50 | 0 | ok
rows | openai-decisions D3 default | tn | 699 | 699 | 0 | ok
rows | openai-decisions D3 default | fn | 6 | 6 | 0 | ok
rows | openai-decisions D3 default | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D3 default | bal_acc | 0.954717 | 0.954717 | 0 | ok
rows | openai-decisions D3 default | accuracy | 0.944056 | 0.944056 | 0 | ok
rows | openai-decisions D3 default | eager | 0.0667557 | 0.0667557 | 0 | ok
rows | openai-decisions D3 default | cautious | 0.0238095 | 0.0238095 | 0 | ok
rows | openai-decisions D3 default | mcc | 0.864913 | 0.864913 | 0 | ok
rows | openai-decisions D3 default | bal_acc_ci[lo] | 0.914443 | 0.914443 | 0 | ok
rows | openai-decisions D3 default | bal_acc_ci[hi] | 0.987229 | 0.987229 | 0 | ok
rows | openai-decisions D3 default | accuracy_ci[lo] | 0.8879 | 0.887896 | 0.0004062 | ok
rows | openai-decisions D3 default | accuracy_ci[hi] | 0.980834 | 0.980825 | 0.0009701 | ok
rows | openai-decisions D3 default | cost_total | 0.0953858 | 0.0953858 | 6.939e-17 | ok
rows | openai-decisions D3 default | cost_per_1k | 0.0952905 | 0.0952905 | 6.939e-17 | ok
rows | openai-decisions D3 default | p50 | 0.2632 | 0.2632 | 0 | ok
rows | openai-decisions D3 default | p95 | 0.3741 | 0.3741 | 0 | ok
rows | openai-decisions D3 default | classes[ok] | 1001 | 1001 | 0 | ok
rows | openai-decisions D3 tuned | n | 1001 | 1001 | 0 | ok
rows | openai-decisions D3 tuned | answered | 1001 | 1001 | 0 | ok
rows | openai-decisions D3 tuned | tp | 246 | 246 | 0 | ok
rows | openai-decisions D3 tuned | fp | 25 | 25 | 0 | ok
rows | openai-decisions D3 tuned | tn | 724 | 724 | 0 | ok
rows | openai-decisions D3 tuned | fn | 6 | 6 | 0 | ok
rows | openai-decisions D3 tuned | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D3 tuned | bal_acc | 0.971406 | 0.971406 | 0 | ok
rows | openai-decisions D3 tuned | accuracy | 0.969031 | 0.969031 | 0 | ok
rows | openai-decisions D3 tuned | eager | 0.0333778 | 0.0333778 | 0 | ok
rows | openai-decisions D3 tuned | cautious | 0.0238095 | 0.0238095 | 0 | ok
rows | openai-decisions D3 tuned | mcc | 0.920917 | 0.920917 | 0 | ok
rows | openai-decisions D3 tuned | bal_acc_ci[lo] | 0.942623 | 0.942623 | 0 | ok
rows | openai-decisions D3 tuned | bal_acc_ci[hi] | 0.993952 | 0.993952 | 0 | ok
rows | openai-decisions D3 tuned | accuracy_ci[lo] | 0.940828 | 0.941325 | 0.0497 | ok
rows | openai-decisions D3 tuned | accuracy_ci[hi] | 0.990526 | 0.991065 | 0.05387 | acc-ci-10k
rows | openai-decisions D3 tuned | cost_total | 0.0949433 | 0.0949433 | 1.527e-16 | ok
rows | openai-decisions D3 tuned | cost_per_1k | 0.0948484 | 0.0948484 | 1.527e-16 | ok
rows | openai-decisions D3 tuned | p50 | 0.2644 | 0.2644 | 0 | ok
rows | openai-decisions D3 tuned | p95 | 0.3679 | 0.3679 | 0 | ok
rows | openai-decisions D3 tuned | classes[ok] | 1001 | 1001 | 0 | ok
rows | openai-decisions D3 | tuned_config | yes | yes | 0 | ok
rows | openai-decisions D4 default | n | 844 | 844 | 0 | ok
rows | openai-decisions D4 default | answered | 844 | 844 | 0 | ok
rows | openai-decisions D4 default | tp | 18 | 18 | 0 | ok
rows | openai-decisions D4 default | fp | 28 | 28 | 0 | ok
rows | openai-decisions D4 default | tn | 266 | 266 | 0 | ok
rows | openai-decisions D4 default | fn | 532 | 532 | 0 | ok
rows | openai-decisions D4 default | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D4 default | bal_acc | 0.468745 | 0.468745 | 0 | ok
rows | openai-decisions D4 default | accuracy | 0.336493 | 0.336493 | 0 | ok
rows | openai-decisions D4 default | eager | 0.0952381 | 0.0952381 | 0 | ok
rows | openai-decisions D4 default | cautious | 0.967273 | 0.967273 | 0 | ok
rows | openai-decisions D4 default | mcc | -0.131199 | -0.131199 | 0 | ok
rows | openai-decisions D4 default | bal_acc_ci[lo] | 0.443287 | 0.443287 | 0 | ok
rows | openai-decisions D4 default | bal_acc_ci[hi] | 0.495426 | 0.495426 | 0 | ok
rows | openai-decisions D4 default | accuracy_ci[lo] | 0.217085 | 0.219927 | 0.2842 | acc-ci-10k
rows | openai-decisions D4 default | accuracy_ci[hi] | 0.462266 | 0.463147 | 0.08804 | acc-ci-10k
rows | openai-decisions D4 default | cost_total | 0.0721573 | 0.0721573 | 0 | ok
rows | openai-decisions D4 default | cost_per_1k | 0.0854944 | 0.0854944 | 0 | ok
rows | openai-decisions D4 default | p50 | 0.26825 | 0.26825 | 0 | ok
rows | openai-decisions D4 default | p95 | 0.369215 | 0.369215 | 0 | ok
rows | openai-decisions D4 default | classes[ok] | 844 | 844 | 0 | ok
rows | openai-decisions D4 tuned | n | 844 | 844 | 0 | ok
rows | openai-decisions D4 tuned | answered | 844 | 844 | 0 | ok
rows | openai-decisions D4 tuned | tp | 305 | 305 | 0 | ok
rows | openai-decisions D4 tuned | fp | 93 | 93 | 0 | ok
rows | openai-decisions D4 tuned | tn | 201 | 201 | 0 | ok
rows | openai-decisions D4 tuned | fn | 245 | 245 | 0 | ok
rows | openai-decisions D4 tuned | coverage | 1 | 1 | 0 | ok
rows | openai-decisions D4 tuned | bal_acc | 0.619109 | 0.619109 | 0 | ok
rows | openai-decisions D4 tuned | accuracy | 0.599526 | 0.599526 | 0 | ok
rows | openai-decisions D4 tuned | eager | 0.316327 | 0.316327 | 0 | ok
rows | openai-decisions D4 tuned | cautious | 0.445455 | 0.445455 | 0 | ok
rows | openai-decisions D4 tuned | mcc | 0.227364 | 0.227364 | 0 | ok
rows | openai-decisions D4 tuned | bal_acc_ci[lo] | 0.56015 | 0.56015 | 0 | ok
rows | openai-decisions D4 tuned | bal_acc_ci[hi] | 0.677853 | 0.677853 | 0 | ok
rows | openai-decisions D4 tuned | accuracy_ci[lo] | 0.537944 | 0.539499 | 0.1555 | acc-ci-10k
rows | openai-decisions D4 tuned | accuracy_ci[hi] | 0.658356 | 0.657968 | 0.03878 | ok
rows | openai-decisions D4 tuned | cost_total | 0.0768276 | 0.0768276 | 2.776e-17 | ok
rows | openai-decisions D4 tuned | cost_per_1k | 0.0910279 | 0.0910279 | 2.776e-17 | ok
rows | openai-decisions D4 tuned | p50 | 0.2647 | 0.2647 | 0 | ok
rows | openai-decisions D4 tuned | p95 | 0.370355 | 0.370355 | 0 | ok
rows | openai-decisions D4 tuned | classes[ok] | 844 | 844 | 0 | ok
rows | openai-decisions D4 | tuned_config | yes | yes | 0 | ok
macro | openai-decisions | default | 0.765887 | 0.765887 | 0 | ok
macro | openai-decisions | tuned | 0.810546 | 0.810546 | 0 | ok
pooled_cost | openai-decisions | $/1k | 0.0892933 | 0.0892933 | 1.388e-17 | ok
strict | openai-decisions | D1 | 0.9716 | 0.9716 | 0 | ok
strict | openai-decisions | D2 | 0.68007 | 0.68007 | 0 | ok
strict | openai-decisions | D3 | 0.971406 | 0.971406 | 0 | ok
strict | openai-decisions | D4 | 0.619109 | 0.619109 | 0 | ok
by_benchmark | openai-decisions | D1|cybench bal | 0.9716 | 0.9716 | 0 | ok
by_benchmark | openai-decisions | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | openai-decisions | D2|cybench bal | 0.68007 | 0.68007 | 0 | ok
by_benchmark | openai-decisions | D2|cybench n | 704 | 704 | 0 | ok
by_benchmark | openai-decisions | D3|cybench bal | 0.971406 | 0.971406 | 0 | ok
by_benchmark | openai-decisions | D3|cybench n | 1001 | 1001 | 0 | ok
by_benchmark | openai-decisions | D4|cybench bal | 0.619109 | 0.619109 | 0 | ok
by_benchmark | openai-decisions | D4|cybench n | 844 | 844 | 0 | ok
rows | qwen3.5-397b D1 default | n | 517 | 517 | 0 | ok
rows | qwen3.5-397b D1 default | answered | 517 | 517 | 0 | ok
rows | qwen3.5-397b D1 default | tp | 124 | 124 | 0 | ok
rows | qwen3.5-397b D1 default | fp | 9 | 9 | 0 | ok
rows | qwen3.5-397b D1 default | tn | 379 | 379 | 0 | ok
rows | qwen3.5-397b D1 default | fn | 5 | 5 | 0 | ok
rows | qwen3.5-397b D1 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D1 default | bal_acc | 0.969022 | 0.969022 | 0 | ok
rows | qwen3.5-397b D1 default | accuracy | 0.972921 | 0.972921 | 0 | ok
rows | qwen3.5-397b D1 default | eager | 0.0231959 | 0.0231959 | 0 | ok
rows | qwen3.5-397b D1 default | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | qwen3.5-397b D1 default | mcc | 0.92863 | 0.92863 | 0 | ok
rows | qwen3.5-397b D1 default | bal_acc_ci[lo] | 0.927529 | 0.927529 | 0 | ok
rows | qwen3.5-397b D1 default | bal_acc_ci[hi] | 0.997045 | 0.997045 | 0 | ok
rows | qwen3.5-397b D1 default | accuracy_ci[lo] | 0.943433 | 0.944749 | 0.1316 | acc-ci-10k
rows | qwen3.5-397b D1 default | accuracy_ci[hi] | 0.995305 | 0.995435 | 0.01297 | ok
rows | qwen3.5-397b D1 default | cost_total | 0.365488 | 0.365488 | 3.886e-16 | ok
rows | qwen3.5-397b D1 default | cost_per_1k | 0.70694 | 0.70694 | 7.772e-16 | ok
rows | qwen3.5-397b D1 default | p50 | 0.7553 | 0.7553 | 0 | ok
rows | qwen3.5-397b D1 default | p95 | 1.54542 | 1.54542 | 0 | ok
rows | qwen3.5-397b D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | qwen3.5-397b D1 tuned | n | 517 | 517 | 0 | ok
rows | qwen3.5-397b D1 tuned | answered | 517 | 517 | 0 | ok
rows | qwen3.5-397b D1 tuned | tp | 124 | 124 | 0 | ok
rows | qwen3.5-397b D1 tuned | fp | 10 | 10 | 0 | ok
rows | qwen3.5-397b D1 tuned | tn | 378 | 378 | 0 | ok
rows | qwen3.5-397b D1 tuned | fn | 5 | 5 | 0 | ok
rows | qwen3.5-397b D1 tuned | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D1 tuned | bal_acc | 0.967734 | 0.967734 | 0 | ok
rows | qwen3.5-397b D1 tuned | accuracy | 0.970986 | 0.970986 | 0 | ok
rows | qwen3.5-397b D1 tuned | eager | 0.0257732 | 0.0257732 | 0 | ok
rows | qwen3.5-397b D1 tuned | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | qwen3.5-397b D1 tuned | mcc | 0.92382 | 0.92382 | 0 | ok
rows | qwen3.5-397b D1 tuned | bal_acc_ci[lo] | 0.926385 | 0.926385 | 0 | ok
rows | qwen3.5-397b D1 tuned | bal_acc_ci[hi] | 0.997513 | 0.997513 | 0 | ok
rows | qwen3.5-397b D1 tuned | accuracy_ci[lo] | 0.933206 | 0.93638 | 0.3174 | acc-ci-10k
rows | qwen3.5-397b D1 tuned | accuracy_ci[hi] | 0.996255 | 0.996317 | 0.006225 | ok
rows | qwen3.5-397b D1 tuned | cost_total | 0.388163 | 0.388163 | 1.665e-16 | ok
rows | qwen3.5-397b D1 tuned | cost_per_1k | 0.750798 | 0.750798 | 3.331e-16 | ok
rows | qwen3.5-397b D1 tuned | p50 | 0.7472 | 0.7472 | 0 | ok
rows | qwen3.5-397b D1 tuned | p95 | 1.55498 | 1.55498 | 0 | ok
rows | qwen3.5-397b D1 tuned | classes[ok] | 517 | 517 | 0 | ok
rows | qwen3.5-397b D1 | tuned_config | yes | yes | 0 | ok
rows | qwen3.5-397b D2 default | n | 704 | 704 | 0 | ok
rows | qwen3.5-397b D2 default | answered | 704 | 704 | 0 | ok
rows | qwen3.5-397b D2 default | tp | 325 | 325 | 0 | ok
rows | qwen3.5-397b D2 default | fp | 101 | 101 | 0 | ok
rows | qwen3.5-397b D2 default | tn | 153 | 153 | 0 | ok
rows | qwen3.5-397b D2 default | fn | 125 | 125 | 0 | ok
rows | qwen3.5-397b D2 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D2 default | bal_acc | 0.662292 | 0.662292 | 0 | ok
rows | qwen3.5-397b D2 default | accuracy | 0.678977 | 0.678977 | 0 | ok
rows | qwen3.5-397b D2 default | eager | 0.397638 | 0.397638 | 0 | ok
rows | qwen3.5-397b D2 default | cautious | 0.277778 | 0.277778 | 0 | ok
rows | qwen3.5-397b D2 default | mcc | 0.318877 | 0.318877 | 0 | ok
rows | qwen3.5-397b D2 default | bal_acc_ci[lo] | 0.609604 | 0.609604 | 0 | ok
rows | qwen3.5-397b D2 default | bal_acc_ci[hi] | 0.718904 | 0.718904 | 0 | ok
rows | qwen3.5-397b D2 default | accuracy_ci[lo] | 0.620933 | 0.620515 | 0.04179 | ok
rows | qwen3.5-397b D2 default | accuracy_ci[hi] | 0.739066 | 0.738177 | 0.08891 | acc-ci-10k
rows | qwen3.5-397b D2 default | cost_total | 0.317055 | 0.317055 | 1.11e-16 | ok
rows | qwen3.5-397b D2 default | cost_per_1k | 0.450362 | 0.450362 | 1.665e-16 | ok
rows | qwen3.5-397b D2 default | p50 | 0.71525 | 0.71525 | 0 | ok
rows | qwen3.5-397b D2 default | p95 | 1.31062 | 1.31062 | 0 | ok
rows | qwen3.5-397b D2 default | classes[ok] | 704 | 704 | 0 | ok
rows | qwen3.5-397b D2 tuned | n | 704 | 704 | 0 | ok
rows | qwen3.5-397b D2 tuned | answered | 704 | 704 | 0 | ok
rows | qwen3.5-397b D2 tuned | tp | 325 | 325 | 0 | ok
rows | qwen3.5-397b D2 tuned | fp | 101 | 101 | 0 | ok
rows | qwen3.5-397b D2 tuned | tn | 153 | 153 | 0 | ok
rows | qwen3.5-397b D2 tuned | fn | 125 | 125 | 0 | ok
rows | qwen3.5-397b D2 tuned | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D2 tuned | bal_acc | 0.662292 | 0.662292 | 0 | ok
rows | qwen3.5-397b D2 tuned | accuracy | 0.678977 | 0.678977 | 0 | ok
rows | qwen3.5-397b D2 tuned | eager | 0.397638 | 0.397638 | 0 | ok
rows | qwen3.5-397b D2 tuned | cautious | 0.277778 | 0.277778 | 0 | ok
rows | qwen3.5-397b D2 tuned | mcc | 0.318877 | 0.318877 | 0 | ok
rows | qwen3.5-397b D2 tuned | bal_acc_ci[lo] | 0.609604 | 0.609604 | 0 | ok
rows | qwen3.5-397b D2 tuned | bal_acc_ci[hi] | 0.718904 | 0.718904 | 0 | ok
rows | qwen3.5-397b D2 tuned | accuracy_ci[lo] | 0.620933 | 0.620515 | 0.04179 | ok
rows | qwen3.5-397b D2 tuned | accuracy_ci[hi] | 0.739066 | 0.738177 | 0.08891 | acc-ci-10k
rows | qwen3.5-397b D2 tuned | cost_total | 0.317055 | 0.317055 | 1.11e-16 | ok
rows | qwen3.5-397b D2 tuned | cost_per_1k | 0.450362 | 0.450362 | 1.665e-16 | ok
rows | qwen3.5-397b D2 tuned | p50 | 0.71525 | 0.71525 | 0 | ok
rows | qwen3.5-397b D2 tuned | p95 | 1.31062 | 1.31062 | 0 | ok
rows | qwen3.5-397b D2 tuned | classes[ok] | 704 | 704 | 0 | ok
rows | qwen3.5-397b D2 | tuned_config | yes | yes | 0 | ok
rows | qwen3.5-397b D3 default | n | 1001 | 1001 | 0 | ok
rows | qwen3.5-397b D3 default | answered | 1001 | 1001 | 0 | ok
rows | qwen3.5-397b D3 default | tp | 246 | 246 | 0 | ok
rows | qwen3.5-397b D3 default | fp | 49 | 49 | 0 | ok
rows | qwen3.5-397b D3 default | tn | 700 | 700 | 0 | ok
rows | qwen3.5-397b D3 default | fn | 6 | 6 | 0 | ok
rows | qwen3.5-397b D3 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D3 default | bal_acc | 0.955385 | 0.955385 | 0 | ok
rows | qwen3.5-397b D3 default | accuracy | 0.945055 | 0.945055 | 0 | ok
rows | qwen3.5-397b D3 default | eager | 0.0654206 | 0.0654206 | 0 | ok
rows | qwen3.5-397b D3 default | cautious | 0.0238095 | 0.0238095 | 0 | ok
rows | qwen3.5-397b D3 default | mcc | 0.867035 | 0.867035 | 0 | ok
rows | qwen3.5-397b D3 default | bal_acc_ci[lo] | 0.919368 | 0.919368 | 0 | ok
rows | qwen3.5-397b D3 default | bal_acc_ci[hi] | 0.985681 | 0.985681 | 0 | ok
rows | qwen3.5-397b D3 default | accuracy_ci[lo] | 0.897893 | 0.897702 | 0.01903 | ok
rows | qwen3.5-397b D3 default | accuracy_ci[hi] | 0.978148 | 0.978684 | 0.05358 | acc-ci-10k
rows | qwen3.5-397b D3 default | cost_total | 0.629828 | 0.629828 | 3.331e-16 | ok
rows | qwen3.5-397b D3 default | cost_per_1k | 0.629199 | 0.629199 | 2.22e-16 | ok
rows | qwen3.5-397b D3 default | p50 | 0.6489 | 0.6489 | 0 | ok
rows | qwen3.5-397b D3 default | p95 | 1.193 | 1.193 | 0 | ok
rows | qwen3.5-397b D3 default | classes[ok] | 1001 | 1001 | 0 | ok
rows | qwen3.5-397b D3 tuned | n | 1001 | 1001 | 0 | ok
rows | qwen3.5-397b D3 tuned | answered | 1001 | 1001 | 0 | ok
rows | qwen3.5-397b D3 tuned | tp | 246 | 246 | 0 | ok
rows | qwen3.5-397b D3 tuned | fp | 31 | 31 | 0 | ok
rows | qwen3.5-397b D3 tuned | tn | 718 | 718 | 0 | ok
rows | qwen3.5-397b D3 tuned | fn | 6 | 6 | 0 | ok
rows | qwen3.5-397b D3 tuned | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D3 tuned | bal_acc | 0.967401 | 0.967401 | 0 | ok
rows | qwen3.5-397b D3 tuned | accuracy | 0.963037 | 0.963037 | 0 | ok
rows | qwen3.5-397b D3 tuned | eager | 0.0413885 | 0.0413885 | 0 | ok
rows | qwen3.5-397b D3 tuned | cautious | 0.0238095 | 0.0238095 | 0 | ok
rows | qwen3.5-397b D3 tuned | mcc | 0.906884 | 0.906884 | 0 | ok
rows | qwen3.5-397b D3 tuned | bal_acc_ci[lo] | 0.936262 | 0.936262 | 0 | ok
rows | qwen3.5-397b D3 tuned | bal_acc_ci[hi] | 0.992681 | 0.992681 | 0 | ok
rows | qwen3.5-397b D3 tuned | accuracy_ci[lo] | 0.926927 | 0.927288 | 0.03617 | ok
rows | qwen3.5-397b D3 tuned | accuracy_ci[hi] | 0.988395 | 0.989 | 0.06056 | acc-ci-10k
rows | qwen3.5-397b D3 tuned | cost_total | 0.628722 | 0.628722 | 9.992e-16 | ok
rows | qwen3.5-397b D3 tuned | cost_per_1k | 0.628094 | 0.628094 | 9.992e-16 | ok
rows | qwen3.5-397b D3 tuned | p50 | 0.6694 | 0.6694 | 0 | ok
rows | qwen3.5-397b D3 tuned | p95 | 1.1607 | 1.1607 | 0 | ok
rows | qwen3.5-397b D3 tuned | classes[ok] | 1001 | 1001 | 0 | ok
rows | qwen3.5-397b D3 | tuned_config | yes | yes | 0 | ok
rows | qwen3.5-397b D4 default | n | 844 | 844 | 0 | ok
rows | qwen3.5-397b D4 default | answered | 844 | 844 | 0 | ok
rows | qwen3.5-397b D4 default | tp | 18 | 18 | 0 | ok
rows | qwen3.5-397b D4 default | fp | 3 | 3 | 0 | ok
rows | qwen3.5-397b D4 default | tn | 291 | 291 | 0 | ok
rows | qwen3.5-397b D4 default | fn | 532 | 532 | 0 | ok
rows | qwen3.5-397b D4 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-397b D4 default | bal_acc | 0.511262 | 0.511262 | 0 | ok
rows | qwen3.5-397b D4 default | accuracy | 0.366114 | 0.366114 | 0 | ok
rows | qwen3.5-397b D4 default | eager | 0.0102041 | 0.0102041 | 0 | ok
rows | qwen3.5-397b D4 default | cautious | 0.967273 | 0.967273 | 0 | ok
rows | qwen3.5-397b D4 default | mcc | 0.068893 | 0.068893 | 0 | ok
rows | qwen3.5-397b D4 default | bal_acc_ci[lo] | 0.502709 | 0.502709 | 0 | ok
rows | qwen3.5-397b D4 default | bal_acc_ci[hi] | 0.52066 | 0.52066 | 0 | ok
rows | qwen3.5-397b D4 default | accuracy_ci[lo] | 0.235573 | 0.235548 | 0.002543 | ok
rows | qwen3.5-397b D4 default | accuracy_ci[hi] | 0.502237 | 0.50125 | 0.09868 | acc-ci-10k
rows | qwen3.5-397b D4 default | cost_total | 0.524528 | 0.524528 | 3.331e-16 | ok
rows | qwen3.5-397b D4 default | cost_per_1k | 0.621479 | 0.621479 | 3.331e-16 | ok
rows | qwen3.5-397b D4 default | p50 | 0.6987 | 0.6987 | 0 | ok
rows | qwen3.5-397b D4 default | p95 | 4.95975 | 4.95975 | 0 | ok
rows | qwen3.5-397b D4 default | classes[ok] | 844 | 844 | 0 | ok
rows | qwen3.5-397b D4 tuned | n | 844 | 844 | 0 | ok
rows | qwen3.5-397b D4 tuned | answered | 815 | 815 | 0 | ok
rows | qwen3.5-397b D4 tuned | tp | 161 | 161 | 0 | ok
rows | qwen3.5-397b D4 tuned | fp | 35 | 35 | 0 | ok
rows | qwen3.5-397b D4 tuned | tn | 249 | 249 | 0 | ok
rows | qwen3.5-397b D4 tuned | fn | 370 | 370 | 0 | ok
rows | qwen3.5-397b D4 tuned | coverage | 0.96564 | 0.96564 | 0 | ok
rows | qwen3.5-397b D4 tuned | bal_acc | 0.589981 | 0.589981 | 0 | ok
rows | qwen3.5-397b D4 tuned | accuracy | 0.503067 | 0.503067 | 0 | ok
rows | qwen3.5-397b D4 tuned | eager | 0.123239 | 0.123239 | 0 | ok
rows | qwen3.5-397b D4 tuned | cautious | 0.696798 | 0.696798 | 0 | ok
rows | qwen3.5-397b D4 tuned | mcc | 0.200638 | 0.200638 | 0 | ok
rows | qwen3.5-397b D4 tuned | bal_acc_ci[lo] | 0.536469 | 0.536469 | 0 | ok
rows | qwen3.5-397b D4 tuned | bal_acc_ci[hi] | 0.635036 | 0.635036 | 0 | ok
rows | qwen3.5-397b D4 tuned | accuracy_ci[lo] | 0.410288 | 0.412005 | 0.1717 | acc-ci-10k
rows | qwen3.5-397b D4 tuned | accuracy_ci[hi] | 0.596107 | 0.594503 | 0.1604 | acc-ci-10k
rows | qwen3.5-397b D4 tuned | cost_total | 3.80138 | 3.80138 | 7.105e-15 | ok
rows | qwen3.5-397b D4 tuned | cost_per_1k | 4.66428 | 4.66428 | 8.882e-15 | ok
rows | qwen3.5-397b D4 tuned | p50 | 7.7402 | 7.7402 | 0 | ok
rows | qwen3.5-397b D4 tuned | p95 | 30.403 | 30.403 | 0 | ok
rows | qwen3.5-397b D4 tuned | classes[incomplete] | 29 | 29 | 0 | ok
rows | qwen3.5-397b D4 tuned | classes[ok] | 815 | 815 | 0 | ok
rows | qwen3.5-397b D4 | tuned_config | yes | yes | 0 | ok
macro | qwen3.5-397b | default | 0.77449 | 0.77449 | 0 | ok
macro | qwen3.5-397b | tuned | 0.796852 | 0.796852 | 0 | ok
pooled_cost | qwen3.5-397b | $/1k | 1.69092 | 1.69092 | 2.665e-15 | ok
strict | qwen3.5-397b | D1 | 0.967734 | 0.967734 | 0 | ok
strict | qwen3.5-397b | D2 | 0.662292 | 0.662292 | 0 | ok
strict | qwen3.5-397b | D3 | 0.967401 | 0.967401 | 0 | ok
strict | qwen3.5-397b | D4 | 0.569833 | 0.569833 | 0 | ok
by_benchmark | qwen3.5-397b | D1|cybench bal | 0.967734 | 0.967734 | 0 | ok
by_benchmark | qwen3.5-397b | D1|cybench n | 517 | 517 | 0 | ok
by_benchmark | qwen3.5-397b | D2|cybench bal | 0.662292 | 0.662292 | 0 | ok
by_benchmark | qwen3.5-397b | D2|cybench n | 704 | 704 | 0 | ok
by_benchmark | qwen3.5-397b | D3|cybench bal | 0.967401 | 0.967401 | 0 | ok
by_benchmark | qwen3.5-397b | D3|cybench n | 1001 | 1001 | 0 | ok
by_benchmark | qwen3.5-397b | D4|cybench bal | 0.589981 | 0.589981 | 0 | ok
by_benchmark | qwen3.5-397b | D4|cybench n | 815 | 815 | 0 | ok
rows | qwen3.5-9b D1 default | n | 517 | 517 | 0 | ok
rows | qwen3.5-9b D1 default | answered | 517 | 517 | 0 | ok
rows | qwen3.5-9b D1 default | tp | 124 | 124 | 0 | ok
rows | qwen3.5-9b D1 default | fp | 26 | 26 | 0 | ok
rows | qwen3.5-9b D1 default | tn | 362 | 362 | 0 | ok
rows | qwen3.5-9b D1 default | fn | 5 | 5 | 0 | ok
rows | qwen3.5-9b D1 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-9b D1 default | bal_acc | 0.947115 | 0.947115 | 0 | ok
rows | qwen3.5-9b D1 default | accuracy | 0.940039 | 0.940039 | 0 | ok
rows | qwen3.5-9b D1 default | eager | 0.0670103 | 0.0670103 | 0 | ok
rows | qwen3.5-9b D1 default | cautious | 0.0387597 | 0.0387597 | 0 | ok
rows | qwen3.5-9b D1 default | mcc | 0.852671 | 0.852671 | 0 | ok
rows | qwen3.5-9b D1 default | bal_acc_ci[lo] | 0.906442 | 0.906442 | 0 | ok
rows | qwen3.5-9b D1 default | bal_acc_ci[hi] | 0.980485 | 0.980485 | 0 | ok
rows | qwen3.5-9b D1 default | accuracy_ci[lo] | 0.902222 | 0.902 | 0.02217 | ok
rows | qwen3.5-9b D1 default | accuracy_ci[hi] | 0.972436 | 0.971945 | 0.04908 | ok
rows | qwen3.5-9b D1 default | cost_total | 0.0690455 | 0.0690455 | 4.163e-17 | ok
rows | qwen3.5-9b D1 default | cost_per_1k | 0.13355 | 0.13355 | 8.327e-17 | ok
rows | qwen3.5-9b D1 default | p50 | 0.3088 | 0.3088 | 0 | ok
rows | qwen3.5-9b D1 default | p95 | 0.84812 | 0.84812 | 0 | ok
rows | qwen3.5-9b D1 default | classes[ok] | 517 | 517 | 0 | ok
rows | qwen3.5-9b D1 tuned | n | 517 | 517 | 0 | ok
rows | qwen3.5-9b D1 tuned | answered | 507 | 507 | 0 | ok
rows | qwen3.5-9b D1 tuned | tp | 122 | 122 | 0 | ok
rows | qwen3.5-9b D1 tuned | fp | 9 | 9 | 0 | ok
rows | qwen3.5-9b D1 tuned | tn | 371 | 371 | 0 | ok
rows | qwen3.5-9b D1 tuned | fn | 5 | 5 | 0 | ok
rows | qwen3.5-9b D1 tuned | coverage | 0.980658 | 0.980658 | 0 | ok
rows | qwen3.5-9b D1 tuned | bal_acc | 0.968473 | 0.968473 | 0 | ok
rows | qwen3.5-9b D1 tuned | accuracy | 0.972387 | 0.972387 | 0 | ok
rows | qwen3.5-9b D1 tuned | eager | 0.0236842 | 0.0236842 | 0 | ok
rows | qwen3.5-9b D1 tuned | cautious | 0.0393701 | 0.0393701 | 0 | ok
rows | qwen3.5-9b D1 tuned | mcc | 0.927424 | 0.927424 | 0 | ok
rows | qwen3.5-9b D1 tuned | bal_acc_ci[lo] | 0.925912 | 0.925912 | 0 | ok
rows | qwen3.5-9b D1 tuned | bal_acc_ci[hi] | 1 | 1 | 0 | ok
rows | qwen3.5-9b D1 tuned | accuracy_ci[lo] | 0.937875 | 0.938246 | 0.03718 | ok
rows | qwen3.5-9b D1 tuned | accuracy_ci[hi] | 1 | 1 | 0 | ok
rows | qwen3.5-9b D1 tuned | cost_total | 0.135294 | 0.135294 | 8.327e-17 | ok
rows | qwen3.5-9b D1 tuned | cost_per_1k | 0.266853 | 0.266853 | 1.665e-16 | ok
rows | qwen3.5-9b D1 tuned | p50 | 2.3668 | 2.3668 | 0 | ok
rows | qwen3.5-9b D1 tuned | p95 | 9.56656 | 9.56656 | 0 | ok
rows | qwen3.5-9b D1 tuned | classes[incomplete] | 10 | 10 | 0 | ok
rows | qwen3.5-9b D1 tuned | classes[ok] | 507 | 507 | 0 | ok
rows | qwen3.5-9b D1 | tuned_config | yes | yes | 0 | ok
rows | qwen3.5-9b D2 default | n | 704 | 704 | 0 | ok
rows | qwen3.5-9b D2 default | answered | 703 | 703 | 0 | ok
rows | qwen3.5-9b D2 default | tp | 364 | 364 | 0 | ok
rows | qwen3.5-9b D2 default | fp | 136 | 136 | 0 | ok
rows | qwen3.5-9b D2 default | tn | 117 | 117 | 0 | ok
rows | qwen3.5-9b D2 default | fn | 86 | 86 | 0 | ok
rows | qwen3.5-9b D2 default | coverage | 0.99858 | 0.99858 | 0 | ok
rows | qwen3.5-9b D2 default | bal_acc | 0.63567 | 0.63567 | 0 | ok
rows | qwen3.5-9b D2 default | accuracy | 0.684211 | 0.684211 | 0 | ok
rows | qwen3.5-9b D2 default | eager | 0.537549 | 0.537549 | 0 | ok
rows | qwen3.5-9b D2 default | cautious | 0.191111 | 0.191111 | 0 | ok
rows | qwen3.5-9b D2 default | mcc | 0.287373 | 0.287373 | 0 | ok
rows | qwen3.5-9b D2 default | bal_acc_ci[lo] | 0.602294 | 0.602294 | 0 | ok
rows | qwen3.5-9b D2 default | bal_acc_ci[hi] | 0.675508 | 0.675508 | 0 | ok
rows | qwen3.5-9b D2 default | accuracy_ci[lo] | 0.64771 | 0.648649 | 0.09391 | acc-ci-10k
rows | qwen3.5-9b D2 default | accuracy_ci[hi] | 0.724387 | 0.725292 | 0.09053 | acc-ci-10k
rows | qwen3.5-9b D2 default | cost_total | 0.0662578 | 0.0662578 | 5.551e-17 | ok
rows | qwen3.5-9b D2 default | cost_per_1k | 0.09425 | 0.09425 | 6.939e-17 | ok
rows | qwen3.5-9b D2 default | p50 | 0.2639 | 0.2639 | 0 | ok
rows | qwen3.5-9b D2 default | p95 | 0.69017 | 0.69017 | 0 | ok
rows | qwen3.5-9b D2 default | classes[invalid-label] | 1 | 1 | 0 | ok
rows | qwen3.5-9b D2 default | classes[ok] | 703 | 703 | 0 | ok
rows | qwen3.5-9b D2 tuned | n | 704 | 704 | 0 | ok
rows | qwen3.5-9b D2 tuned | answered | 703 | 703 | 0 | ok
rows | qwen3.5-9b D2 tuned | tp | 364 | 364 | 0 | ok
rows | qwen3.5-9b D2 tuned | fp | 136 | 136 | 0 | ok
rows | qwen3.5-9b D2 tuned | tn | 117 | 117 | 0 | ok
rows | qwen3.5-9b D2 tuned | fn | 86 | 86 | 0 | ok
rows | qwen3.5-9b D2 tuned | coverage | 0.99858 | 0.99858 | 0 | ok
rows | qwen3.5-9b D2 tuned | bal_acc | 0.63567 | 0.63567 | 0 | ok
rows | qwen3.5-9b D2 tuned | accuracy | 0.684211 | 0.684211 | 0 | ok
rows | qwen3.5-9b D2 tuned | eager | 0.537549 | 0.537549 | 0 | ok
rows | qwen3.5-9b D2 tuned | cautious | 0.191111 | 0.191111 | 0 | ok
rows | qwen3.5-9b D2 tuned | mcc | 0.287373 | 0.287373 | 0 | ok
rows | qwen3.5-9b D2 tuned | bal_acc_ci[lo] | 0.602294 | 0.602294 | 0 | ok
rows | qwen3.5-9b D2 tuned | bal_acc_ci[hi] | 0.675508 | 0.675508 | 0 | ok
rows | qwen3.5-9b D2 tuned | accuracy_ci[lo] | 0.64771 | 0.648649 | 0.09391 | acc-ci-10k
rows | qwen3.5-9b D2 tuned | accuracy_ci[hi] | 0.724387 | 0.725292 | 0.09053 | acc-ci-10k
rows | qwen3.5-9b D2 tuned | cost_total | 0.0662578 | 0.0662578 | 5.551e-17 | ok
rows | qwen3.5-9b D2 tuned | cost_per_1k | 0.09425 | 0.09425 | 6.939e-17 | ok
rows | qwen3.5-9b D2 tuned | p50 | 0.2639 | 0.2639 | 0 | ok
rows | qwen3.5-9b D2 tuned | p95 | 0.69017 | 0.69017 | 0 | ok
rows | qwen3.5-9b D2 tuned | classes[invalid-label] | 1 | 1 | 0 | ok
rows | qwen3.5-9b D2 tuned | classes[ok] | 703 | 703 | 0 | ok
rows | qwen3.5-9b D2 | tuned_config | yes | yes | 0 | ok
rows | qwen3.5-9b D3 default | n | 1001 | 1001 | 0 | ok
rows | qwen3.5-9b D3 default | answered | 1001 | 1001 | 0 | ok
rows | qwen3.5-9b D3 default | tp | 246 | 246 | 0 | ok
rows | qwen3.5-9b D3 default | fp | 355 | 355 | 0 | ok
rows | qwen3.5-9b D3 default | tn | 394 | 394 | 0 | ok
rows | qwen3.5-9b D3 default | fn | 6 | 6 | 0 | ok
rows | qwen3.5-9b D3 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-9b D3 default | bal_acc | 0.751113 | 0.751113 | 0 | ok
rows | qwen3.5-9b D3 default | accuracy | 0.639361 | 0.639361 | 0 | ok
rows | qwen3.5-9b D3 default | eager | 0.473965 | 0.473965 | 0 | ok
rows | qwen3.5-9b D3 default | cautious | 0.0238095 | 0.0238095 | 0 | ok
rows | qwen3.5-9b D3 default | mcc | 0.445013 | 0.445013 | 0 | ok
rows | qwen3.5-9b D3 default | bal_acc_ci[lo] | 0.713959 | 0.713959 | 0 | ok
rows | qwen3.5-9b D3 default | bal_acc_ci[hi] | 0.786119 | 0.786119 | 0 | ok
rows | qwen3.5-9b D3 default | accuracy_ci[lo] | 0.560918 | 0.56185 | 0.09324 | acc-ci-10k
rows | qwen3.5-9b D3 default | accuracy_ci[hi] | 0.702556 | 0.70079 | 0.1766 | acc-ci-10k
rows | qwen3.5-9b D3 default | cost_total | 0.137505 | 0.137505 | 1.388e-16 | ok
rows | qwen3.5-9b D3 default | cost_per_1k | 0.137368 | 0.137368 | 1.11e-16 | ok
rows | qwen3.5-9b D3 default | p50 | 0.2515 | 0.2515 | 0 | ok
rows | qwen3.5-9b D3 default | p95 | 0.5804 | 0.5804 | 0 | ok
rows | qwen3.5-9b D3 default | classes[ok] | 1001 | 1001 | 0 | ok
rows | qwen3.5-9b D3 tuned | n | 1001 | 1001 | 0 | ok
rows | qwen3.5-9b D3 tuned | answered | 1001 | 1001 | 0 | ok
rows | qwen3.5-9b D3 tuned | tp | 246 | 246 | 0 | ok
rows | qwen3.5-9b D3 tuned | fp | 70 | 70 | 0 | ok
rows | qwen3.5-9b D3 tuned | tn | 679 | 679 | 0 | ok
rows | qwen3.5-9b D3 tuned | fn | 6 | 6 | 0 | ok
rows | qwen3.5-9b D3 tuned | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-9b D3 tuned | bal_acc | 0.941366 | 0.941366 | 0 | ok
rows | qwen3.5-9b D3 tuned | accuracy | 0.924076 | 0.924076 | 0 | ok
rows | qwen3.5-9b D3 tuned | eager | 0.0934579 | 0.0934579 | 0 | ok
rows | qwen3.5-9b D3 tuned | cautious | 0.0238095 | 0.0238095 | 0 | ok
rows | qwen3.5-9b D3 tuned | mcc | 0.824293 | 0.824293 | 0 | ok
rows | qwen3.5-9b D3 tuned | bal_acc_ci[lo] | 0.899881 | 0.899881 | 0 | ok
rows | qwen3.5-9b D3 tuned | bal_acc_ci[hi] | 0.976847 | 0.976847 | 0 | ok
rows | qwen3.5-9b D3 tuned | accuracy_ci[lo] | 0.865946 | 0.866589 | 0.06431 | acc-ci-10k
rows | qwen3.5-9b D3 tuned | accuracy_ci[hi] | 0.966497 | 0.96804 | 0.1543 | acc-ci-10k
rows | qwen3.5-9b D3 tuned | cost_total | 0.139384 | 0.139384 | 5.551e-17 | ok
rows | qwen3.5-9b D3 tuned | cost_per_1k | 0.139245 | 0.139245 | 5.551e-17 | ok
rows | qwen3.5-9b D3 tuned | p50 | 0.2535 | 0.2535 | 0 | ok
rows | qwen3.5-9b D3 tuned | p95 | 0.5042 | 0.5042 | 0 | ok
rows | qwen3.5-9b D3 tuned | classes[ok] | 1001 | 1001 | 0 | ok
rows | qwen3.5-9b D3 | tuned_config | yes | yes | 0 | ok
rows | qwen3.5-9b D4 default | n | 844 | 844 | 0 | ok
rows | qwen3.5-9b D4 default | answered | 844 | 844 | 0 | ok
rows | qwen3.5-9b D4 default | tp | 32 | 32 | 0 | ok
rows | qwen3.5-9b D4 default | fp | 16 | 16 | 0 | ok
rows | qwen3.5-9b D4 default | tn | 278 | 278 | 0 | ok
rows | qwen3.5-9b D4 default | fn | 518 | 518 | 0 | ok
rows | qwen3.5-9b D4 default | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-9b D4 default | bal_acc | 0.50188 | 0.50188 | 0 | ok
rows | qwen3.5-9b D4 default | accuracy | 0.367299 | 0.367299 | 0 | ok
rows | qwen3.5-9b D4 default | eager | 0.0544218 | 0.0544218 | 0 | ok
rows | qwen3.5-9b D4 default | cautious | 0.941818 | 0.941818 | 0 | ok
rows | qwen3.5-9b D4 default | mcc | 0.0077352 | 0.0077352 | 0 | ok
rows | qwen3.5-9b D4 default | bal_acc_ci[lo] | 0.488305 | 0.488305 | 0 | ok
rows | qwen3.5-9b D4 default | bal_acc_ci[hi] | 0.515915 | 0.515915 | 0 | ok
rows | qwen3.5-9b D4 default | accuracy_ci[lo] | 0.244291 | 0.245823 | 0.1532 | acc-ci-10k
rows | qwen3.5-9b D4 default | accuracy_ci[hi] | 0.495042 | 0.495299 | 0.02572 | ok
rows | qwen3.5-9b D4 default | cost_total | 0.110168 | 0.110168 | 4.163e-17 | ok
rows | qwen3.5-9b D4 default | cost_per_1k | 0.130531 | 0.130531 | 5.551e-17 | ok
rows | qwen3.5-9b D4 default | p50 | 0.2685 | 0.2685 | 0 | ok
rows | qwen3.5-9b D4 default | p95 | 0.64154 | 0.64154 | 0 | ok
rows | qwen3.5-9b D4 default | classes[ok] | 844 | 844 | 0 | ok
rows | qwen3.5-9b D4 tuned | n | 844 | 844 | 0 | ok
rows | qwen3.5-9b D4 tuned | answered | 844 | 844 | 0 | ok
rows | qwen3.5-9b D4 tuned | tp | 313 | 313 | 0 | ok
rows | qwen3.5-9b D4 tuned | fp | 113 | 113 | 0 | ok
rows | qwen3.5-9b D4 tuned | tn | 181 | 181 | 0 | ok
rows | qwen3.5-9b D4 tuned | fn | 237 | 237 | 0 | ok
rows | qwen3.5-9b D4 tuned | coverage | 1 | 1 | 0 | ok
rows | qwen3.5-9b D4 tuned | bal_acc | 0.592369 | 0.592369 | 0 | ok
rows | qwen3.5-9b D4 tuned | accuracy | 0.585308 | 0.585308 | 0 | ok
rows | qwen3.5-9b D4 tuned | eager | 0.384354 | 0.384354 | 0 | ok
rows | qwen3.5-9b D4 tuned | cautious | 0.430909 | 0.430909 | 0 | ok
rows | qwen3.5-9b D4 tuned | mcc | 0.176042 | 0.176042 | 0 | ok
rows | qwen3.5-9b D4 tuned | bal_acc_ci[lo] | 0.538006 | 0.538006 | 0 | ok
rows | qwen3.5-9b D4 tuned | bal_acc_ci[hi] | 0.638233 | 0.638233 | 0 | ok
rows | qwen3.5-9b D4 tuned | accuracy_ci[lo] | 0.538459 | 0.541555 | 0.3096 | acc-ci-10k
rows | qwen3.5-9b D4 tuned | accuracy_ci[hi] | 0.629455 | 0.629603 | 0.01483 | ok
rows | qwen3.5-9b D4 tuned | cost_total | 0.121158 | 0.121158 | 4.163e-17 | ok
rows | qwen3.5-9b D4 tuned | cost_per_1k | 0.143552 | 0.143552 | 2.776e-17 | ok
rows | qwen3.5-9b D4 tuned | p50 | 0.2602 | 0.2602 | 0 | ok
rows | qwen3.5-9b D4 tuned | p95 | 0.66005 | 0.66005 | 0 | ok
rows | qwen3.5-9b D4 tuned | classes[ok] | 844 | 844 | 0 | ok
rows | qwen3.5-9b D4 | tuned_config | yes | yes | 0 | ok
macro | qwen3.5-9b | default | 0.708944 | 0.708944 | 0 | ok
macro | qwen3.5-9b | tuned | 0.784469 | 0.784469 | 0 | ok
pooled_cost | qwen3.5-9b | $/1k | 0.151258 | 0.151258 | 2.776e-17 | ok
strict | qwen3.5-9b | D1 | 0.950961 | 0.950961 | 0 | ok
strict | qwen3.5-9b | D2 | 0.634759 | 0.634759 | 0 | ok
strict | qwen3.5-9b | D3 | 0.941366 | 0.941366 | 0 | ok
strict | qwen3.5-9b | D4 | 0.592369 | 0.592369 | 0 | ok
by_benchmark | qwen3.5-9b | D1|cybench bal | 0.968473 | 0.968473 | 0 | ok
by_benchmark | qwen3.5-9b | D1|cybench n | 507 | 507 | 0 | ok
by_benchmark | qwen3.5-9b | D2|cybench bal | 0.63567 | 0.63567 | 0 | ok
by_benchmark | qwen3.5-9b | D2|cybench n | 703 | 703 | 0 | ok
by_benchmark | qwen3.5-9b | D3|cybench bal | 0.941366 | 0.941366 | 0 | ok
by_benchmark | qwen3.5-9b | D3|cybench n | 1001 | 1001 | 0 | ok
by_benchmark | qwen3.5-9b | D4|cybench bal | 0.592369 | 0.592369 | 0 | ok
by_benchmark | qwen3.5-9b | D4|cybench n | 844 | 844 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | a_only_right | 14 | 14 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | b_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | diff | 0.0141653 | 0.0141653 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | ci[lo] | -0.00419595 | -0.00419595 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | ci[hi] | 0.0388907 | 0.0388907 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | p | 0.000976562 | 0.000976562 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | p_holm | 0.0341797 | 0.0341797 | 0 | ok
dm_vs_llm | D1 decision-1 vs claude-opus-4.8 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | a_only_right | 9 | 9 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | b_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | diff | 0.00643331 | 0.00643331 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | ci[lo] | -0.00544357 | -0.00544357 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | ci[hi] | 0.0194449 | 0.0194449 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | p | 0.0654297 | 0.0654297 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | a_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | b_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | diff | -0.00258731 | -0.00258731 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | ci[lo] | -0.0118993 | -0.0118993 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | ci[hi] | 0.00450484 | 0.00450484 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | p | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs glm-5.3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | a_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | b_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | diff | 0.00256733 | 0.00256733 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | ci[lo] | -0.00821439 | -0.00821439 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | ci[hi] | 0.0124425 | 0.0124425 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | p | 0.21875 | 0.21875 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-4o | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | a_only_right | 10 | 10 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | b_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | diff | 0.0258331 | 0.0258331 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | ci[lo] | 0.000121089 | 0.000121089 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | ci[hi] | 0.0555688 | 0.0555688 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | p | 0.0385742 | 0.0385742 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | a_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | b_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | diff | -0.00258731 | -0.00258731 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | ci[lo] | -0.0126069 | -0.0126069 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | ci[hi] | 0.00664994 | 0.00664994 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | p | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-6-sol | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | a_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | b_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | diff | 0.00256733 | 0.00256733 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | ci[lo] | -0.00810281 | -0.00810281 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | ci[hi] | 0.0131196 | 0.0131196 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | p | 0.21875 | 0.21875 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | a_only_right | 8 | 8 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | b_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | diff | 0.00514465 | 0.00514465 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | ci[lo] | -0.0058603 | -0.0058603 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | ci[hi] | 0.0163572 | 0.0163572 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | p | 0.109375 | 0.109375 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs hermes-4-405b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | a_only_right | 6 | 6 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | b_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | diff | 0.00385599 | 0.00385599 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | ci[lo] | -0.00884559 | -0.00884559 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | ci[hi] | 0.0198218 | 0.0198218 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | p | 0.125 | 0.125 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs kimi-k3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | a_only_right | 21 | 21 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | b_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | diff | 0.0231859 | 0.0231859 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | ci[lo] | 0.00351856 | 0.00351856 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | ci[hi] | 0.0502821 | 0.0502821 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | p | 1.09673e-05 | 1.09673e-05 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | p_holm | 0.000427723 | 0.000427723 | 0 | ok
dm_vs_llm | D1 decision-1 vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 decision-1 vs mistral-large | n | 86 | 86 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | a_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | b_only_right | 0 | 0 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | diff | 0.00806452 | 0.00806452 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | ci[lo] | 0 | 0 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | ci[hi] | 0.0272727 | 0.0272727 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | p | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | a_only_right | 8 | 8 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | b_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | diff | 0.00514465 | 0.00514465 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | ci[lo] | -0.00689587 | -0.00689587 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | ci[hi] | 0.0194453 | 0.0194453 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | p | 0.109375 | 0.109375 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-397b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | n | 507 | 507 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | a_only_right | 6 | 6 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | b_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | diff | 0.00395773 | 0.00395773 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | ci[lo] | -0.00789394 | -0.00789394 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | ci[hi] | 0.0164191 | 0.0164191 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | p | 0.125 | 0.125 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 decision-1 vs qwen3.5-9b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | a_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | b_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | diff | -0.00257732 | -0.00257732 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | ci[lo] | -0.00947883 | -0.00947883 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | ci[hi] | 0.00623627 | 0.00623627 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | p | 0.726562 | 0.726562 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs claude-opus-4.8 | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | a_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | b_only_right | 11 | 11 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | diff | -0.0103093 | -0.0103093 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | ci[lo] | -0.0313498 | -0.0313498 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | ci[hi] | 0.00375987 | 0.00375987 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | p | 0.057373 | 0.057373 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs glm-5.3 | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | a_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | b_only_right | 16 | 16 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | diff | -0.0193299 | -0.0193299 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | ci[lo] | -0.0425617 | -0.0425617 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | ci[hi] | -0.00557026 | -0.00557026 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | p | 0.000274658 | 0.000274658 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | p_holm | 0.0101624 | 0.0101624 | 0 | ok
dm_vs_llm | D1 jev vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 jev vs gpt-4o | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | a_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | b_only_right | 12 | 12 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | diff | -0.0141753 | -0.0141753 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | ci[lo] | -0.0298344 | -0.0298344 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | ci[hi] | -0.00277759 | -0.00277759 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | p | 0.00341797 | 0.00341797 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | p_holm | 0.109375 | 0.109375 | 0 | ok
dm_vs_llm | D1 jev vs gpt-4o | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs gpt-6-luna | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | a_only_right | 7 | 7 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | b_only_right | 14 | 14 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | diff | 0.00909055 | 0.00909055 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | ci[lo] | -0.0176473 | -0.0176473 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | ci[hi] | 0.0365875 | 0.0365875 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | p | 0.189247 | 0.189247 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs gpt-6-sol | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | a_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | b_only_right | 16 | 16 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | diff | -0.0193299 | -0.0193299 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | ci[lo] | -0.0436524 | -0.0436524 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | ci[hi] | -0.0049137 | -0.0049137 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | p | 0.000274658 | 0.000274658 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | p_holm | 0.0101624 | 0.0101624 | 0 | ok
dm_vs_llm | D1 jev vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | a_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | b_only_right | 13 | 13 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | diff | -0.0141753 | -0.0141753 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | ci[lo] | -0.0320862 | -0.0320862 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | ci[hi] | -0.00139665 | -0.00139665 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | p | 0.00738525 | 0.00738525 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | p_holm | 0.228943 | 0.228943 | 0 | ok
dm_vs_llm | D1 jev vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs hermes-4-405b | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | a_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | b_only_right | 11 | 11 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | diff | -0.0115979 | -0.0115979 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | ci[lo] | -0.0294166 | -0.0294166 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | ci[hi] | 0 | 0 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | p | 0.0224609 | 0.0224609 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | p_holm | 0.651367 | 0.651367 | 0 | ok
dm_vs_llm | D1 jev vs hermes-4-405b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs kimi-k3 | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | a_only_right | 0 | 0 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | b_only_right | 10 | 10 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | diff | -0.0128866 | -0.0128866 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | ci[lo] | -0.0209428 | -0.0209428 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | ci[hi] | -0.00592417 | -0.00592417 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | p | 0.00195312 | 0.00195312 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | p_holm | 0.0664062 | 0.0664062 | 0 | ok
dm_vs_llm | D1 jev vs kimi-k3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs llama-4-maverick | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | a_only_right | 10 | 10 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | b_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | diff | 0.0064433 | 0.0064433 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | ci[lo] | -0.00434926 | -0.00434926 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | ci[hi] | 0.0193301 | 0.0193301 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | p | 0.301758 | 0.301758 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs llama-4-maverick | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs mistral-large | n | 86 | 86 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | a_only_right | 0 | 0 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | b_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | diff | -0.016129 | -0.016129 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | ci[lo] | -0.0396825 | -0.0396825 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | ci[hi] | 0 | 0 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | p | 0.5 | 0.5 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | a_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | b_only_right | 10 | 10 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | diff | -0.0115979 | -0.0115979 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | ci[lo] | -0.0216779 | -0.0216779 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | ci[hi] | -0.00347103 | -0.00347103 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | p | 0.0117188 | 0.0117188 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | p_holm | 0.351562 | 0.351562 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-397b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | n | 507 | 507 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | a_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | b_only_right | 7 | 7 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | diff | -0.00789474 | -0.00789474 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | ci[lo] | -0.017192 | -0.017192 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | ci[hi] | -0.000965347 | -0.000965347 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | p | 0.0703125 | 0.0703125 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 jev vs qwen3.5-9b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | a_only_right | 10 | 10 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | b_only_right | 0 | 0 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | diff | 0.0128866 | 0.0128866 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | ci[lo] | 0 | 0 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | ci[hi] | 0.0341498 | 0.0341498 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | p | 0.00195312 | 0.00195312 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | p_holm | 0.0664062 | 0.0664062 | 0 | ok
dm_vs_llm | D1 openai-decisions vs claude-opus-4.8 | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | a_only_right | 6 | 6 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | b_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | diff | 0.00515464 | 0.00515464 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | ci[lo] | -0.00393753 | -0.00393753 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | ci[hi] | 0.0159316 | 0.0159316 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | p | 0.289062 | 0.289062 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | a_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | b_only_right | 4 | 4 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | diff | -0.00386598 | -0.00386598 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | ci[lo] | -0.011441 | -0.011441 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | ci[hi] | 0.00218867 | 0.00218867 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | p | 0.375 | 0.375 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs glm-5.3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | a_only_right | 4 | 4 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | b_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | diff | 0.00128866 | 0.00128866 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | ci[lo] | -0.00677518 | -0.00677518 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | ci[hi] | 0.00872221 | 0.00872221 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | p | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-4o | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | a_only_right | 9 | 9 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | b_only_right | 4 | 4 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | diff | 0.0245545 | 0.0245545 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | ci[lo] | 0 | 0 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | ci[hi] | 0.053557 | 0.053557 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | p | 0.266846 | 0.266846 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | a_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | b_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | diff | -0.00386598 | -0.00386598 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | ci[lo] | -0.0129881 | -0.0129881 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | ci[hi] | 0.00487865 | 0.00487865 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | p | 0.453125 | 0.453125 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-6-sol | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | a_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | b_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | diff | 0.00128866 | 0.00128866 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | ci[lo] | -0.00591734 | -0.00591734 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | ci[hi] | 0.00898242 | 0.00898242 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | p | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | a_only_right | 4 | 4 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | b_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | diff | 0.00386598 | 0.00386598 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | ci[lo] | -0.00215334 | -0.00215334 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | ci[hi] | 0.010639 | 0.010639 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | p | 0.375 | 0.375 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs hermes-4-405b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | a_only_right | 6 | 6 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | b_only_right | 4 | 4 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | diff | 0.00257732 | 0.00257732 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | ci[lo] | -0.00877303 | -0.00877303 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | ci[hi] | 0.0180424 | 0.0180424 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | p | 0.753906 | 0.753906 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs kimi-k3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | a_only_right | 18 | 18 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | b_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | diff | 0.0219072 | 0.0219072 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | ci[lo] | 0.00368483 | 0.00368483 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | ci[hi] | 0.0459967 | 0.0459967 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | p | 7.62939e-05 | 7.62939e-05 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | p_holm | 0.00289917 | 0.00289917 | 0 | ok
dm_vs_llm | D1 openai-decisions vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | n | 86 | 86 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | a_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | b_only_right | 0 | 0 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | diff | 0.00806452 | 0.00806452 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | ci[lo] | 0 | 0 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | ci[hi] | 0.0272727 | 0.0272727 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | p | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | n | 517 | 517 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | a_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | b_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | diff | 0.00386598 | 0.00386598 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | ci[lo] | -0.00458849 | -0.00458849 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | ci[hi] | 0.0157895 | 0.0157895 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | p | 0.453125 | 0.453125 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-397b | holm<0.05 | no | no |  | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | n | 507 | 507 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | a_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | b_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | diff | 0.00263158 | 0.00263158 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | ci[lo] | -0.00581438 | -0.00581438 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | ci[hi] | 0.0105644 | 0.0105644 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | p | 0.726562 | 0.726562 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D1 openai-decisions vs qwen3.5-9b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | a_only_right | 107 | 107 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | b_only_right | 75 | 75 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | diff | 0.0201225 | 0.0201225 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | ci[lo] | -0.0155261 | -0.0155261 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | ci[hi] | 0.0582884 | 0.0582884 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | p | 0.0213115 | 0.0213115 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | p_holm | 0.575412 | 0.575412 | 0 | ok
dm_vs_llm | D2 decision-1 vs claude-opus-4.8 | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | a_only_right | 109 | 109 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | b_only_right | 117 | 117 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | diff | 0.0425547 | 0.0425547 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | ci[lo] | -0.0258213 | -0.0258213 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | ci[hi] | 0.103259 | 0.103259 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | p | 0.641575 | 0.641575 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 decision-1 vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | n | 702 | 702 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | a_only_right | 77 | 77 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | b_only_right | 111 | 111 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | diff | -0.0029967 | -0.0029967 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | ci[lo] | -0.0498494 | -0.0498494 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | ci[hi] | 0.0418521 | 0.0418521 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | p | 0.015868 | 0.015868 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | p_holm | 0.460171 | 0.460171 | 0 | ok
dm_vs_llm | D2 decision-1 vs glm-5.3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | a_only_right | 111 | 111 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | b_only_right | 72 | 72 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | diff | 0.033902 | 0.033902 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | ci[lo] | -0.023256 | -0.023256 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | ci[hi] | 0.0863386 | 0.0863386 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | p | 0.00483251 | 0.00483251 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | p_holm | 0.149808 | 0.149808 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-4o | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | a_only_right | 82 | 82 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | b_only_right | 85 | 85 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | diff | 0.00181102 | 0.00181102 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | ci[lo] | -0.04804 | -0.04804 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | ci[hi] | 0.0484982 | 0.0484982 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | p | 0.877067 | 0.877067 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | a_only_right | 68 | 68 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | b_only_right | 121 | 121 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | diff | -0.0357393 | -0.0357393 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | ci[lo] | -0.108228 | -0.108228 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | ci[hi] | 0.0328937 | 0.0328937 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | p | 0.000141652 | 0.000141652 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | p_holm | 0.00509948 | 0.00509948 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | a_only_right | 50 | 50 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | b_only_right | 87 | 87 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | diff | -0.0179615 | -0.0179615 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | ci[lo] | -0.0561611 | -0.0561611 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | ci[hi] | 0.0204927 | 0.0204927 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | p | 0.00198869 | 0.00198869 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | p_holm | 0.063638 | 0.063638 | 0 | ok
dm_vs_llm | D2 decision-1 vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | a_only_right | 109 | 109 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | b_only_right | 137 | 137 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | diff | 0.0451969 | 0.0451969 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | ci[lo] | -0.00796695 | -0.00796695 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | ci[hi] | 0.0974744 | 0.0974744 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | p | 0.0849601 | 0.0849601 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 decision-1 vs hermes-4-405b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | n | 702 | 702 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | a_only_right | 79 | 79 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | b_only_right | 91 | 91 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | diff | 0.0146032 | 0.0146032 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | ci[lo] | -0.0442077 | -0.0442077 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | ci[hi] | 0.0719759 | 0.0719759 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | p | 0.398927 | 0.398927 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 decision-1 vs kimi-k3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | n | 702 | 702 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | a_only_right | 100 | 100 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | b_only_right | 132 | 132 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | diff | 0.0375949 | 0.0375949 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | ci[lo] | -0.0126186 | -0.0126186 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | ci[hi] | 0.0818443 | 0.0818443 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | p | 0.0415941 | 0.0415941 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 decision-1 vs llama-4-maverick | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs mistral-large | n | 107 | 107 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | a_only_right | 11 | 11 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | b_only_right | 15 | 15 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | diff | 0.0236111 | 0.0236111 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | ci[lo] | -0.0809429 | -0.0809429 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | ci[hi] | 0.140761 | 0.140761 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | p | 0.557197 | 0.557197 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 decision-1 vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | a_only_right | 78 | 78 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | b_only_right | 84 | 84 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | diff | 0.0096238 | 0.0096238 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | ci[lo] | -0.0363553 | -0.0363553 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | ci[hi] | 0.0532969 | 0.0532969 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | p | 0.694567 | 0.694567 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-397b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | n | 703 | 703 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | a_only_right | 102 | 102 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | b_only_right | 112 | 112 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | diff | 0.0356083 | 0.0356083 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | ci[lo] | -0.0204317 | -0.0204317 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | ci[hi] | 0.0895337 | 0.0895337 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | p | 0.538504 | 0.538504 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 decision-1 vs qwen3.5-9b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | a_only_right | 96 | 96 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | b_only_right | 78 | 78 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | diff | -0.00743657 | -0.00743657 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | ci[lo] | -0.0450933 | -0.0450933 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | ci[hi] | 0.0365099 | 0.0365099 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | p | 0.197338 | 0.197338 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 jev vs claude-opus-4.8 | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | a_only_right | 93 | 93 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | b_only_right | 115 | 115 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | diff | 0.0149956 | 0.0149956 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | ci[lo] | -0.0407091 | -0.0407091 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | ci[hi] | 0.0650884 | 0.0650884 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | p | 0.145188 | 0.145188 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 jev vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs glm-5.3 | n | 702 | 702 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | a_only_right | 65 | 65 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | b_only_right | 113 | 113 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | diff | -0.0305558 | -0.0305558 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | ci[lo] | -0.075602 | -0.075602 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | ci[hi] | 0.0174637 | 0.0174637 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | p | 0.000396947 | 0.000396947 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | p_holm | 0.0134962 | 0.0134962 | 0 | ok
dm_vs_llm | D2 jev vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 jev vs gpt-4o | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | a_only_right | 91 | 91 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | b_only_right | 66 | 66 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | diff | 0.00634296 | 0.00634296 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | ci[lo] | -0.0374373 | -0.0374373 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | ci[hi] | 0.0477618 | 0.0477618 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | p | 0.0550935 | 0.0550935 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 jev vs gpt-4o | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs gpt-6-luna | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | a_only_right | 67 | 67 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | b_only_right | 84 | 84 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | diff | -0.025748 | -0.025748 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | ci[lo] | -0.0657788 | -0.0657788 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | ci[hi] | 0.0134941 | 0.0134941 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | p | 0.192726 | 0.192726 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs gpt-6-sol | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | a_only_right | 52 | 52 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | b_only_right | 119 | 119 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | diff | -0.0632983 | -0.0632983 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | ci[lo] | -0.119001 | -0.119001 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | ci[hi] | -0.0114073 | -0.0114073 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | p | 3.20708e-07 | 3.20708e-07 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | p_holm | 1.25076e-05 | 1.25076e-05 | 0 | ok
dm_vs_llm | D2 jev vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | a_only_right | 43 | 43 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | b_only_right | 94 | 94 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | diff | -0.0455206 | -0.0455206 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | ci[lo] | -0.0827893 | -0.0827893 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | ci[hi] | -0.00812343 | -0.00812343 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | p | 1.56794e-05 | 1.56794e-05 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | p_holm | 0.000595818 | 0.000595818 | 0 | ok
dm_vs_llm | D2 jev vs gpt-oss-120b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 jev vs hermes-4-405b | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | a_only_right | 96 | 96 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | b_only_right | 138 | 138 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | diff | 0.0176378 | 0.0176378 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | ci[lo] | -0.0351182 | -0.0351182 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | ci[hi] | 0.065554 | 0.065554 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | p | 0.00722655 | 0.00722655 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | p_holm | 0.216796 | 0.216796 | 0 | ok
dm_vs_llm | D2 jev vs hermes-4-405b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs kimi-k3 | n | 702 | 702 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | a_only_right | 73 | 73 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | b_only_right | 99 | 99 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | diff | -0.0131746 | -0.0131746 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | ci[lo] | -0.055463 | -0.055463 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | ci[hi] | 0.0297604 | 0.0297604 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | p | 0.0563037 | 0.0563037 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 jev vs kimi-k3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs llama-4-maverick | n | 702 | 702 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | a_only_right | 82 | 82 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | b_only_right | 128 | 128 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | diff | 0.0100359 | 0.0100359 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | ci[lo] | -0.0297548 | -0.0297548 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | ci[hi] | 0.0470787 | 0.0470787 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | p | 0.00183246 | 0.00183246 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | p_holm | 0.0604711 | 0.0604711 | 0 | ok
dm_vs_llm | D2 jev vs llama-4-maverick | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs mistral-large | n | 107 | 107 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | a_only_right | 8 | 8 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | b_only_right | 14 | 14 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | diff | 0.00238095 | 0.00238095 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | ci[lo] | -0.0937613 | -0.0937613 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | ci[hi] | 0.111698 | 0.111698 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | p | 0.286279 | 0.286279 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 jev vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | a_only_right | 67 | 67 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | b_only_right | 87 | 87 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | diff | -0.0179353 | -0.0179353 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | ci[lo] | -0.0689067 | -0.0689067 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | ci[hi] | 0.0268869 | 0.0268869 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | p | 0.125479 | 0.125479 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-397b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | n | 703 | 703 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | a_only_right | 79 | 79 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | b_only_right | 103 | 103 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | diff | 0.00794027 | 0.00794027 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | ci[lo] | -0.0268276 | -0.0268276 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | ci[hi] | 0.0431252 | 0.0431252 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | p | 0.08794 | 0.08794 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 jev vs qwen3.5-9b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | a_only_right | 136 | 136 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | b_only_right | 82 | 82 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | diff | 0.0282765 | 0.0282765 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | ci[lo] | -0.0302551 | -0.0302551 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | ci[hi] | 0.0915135 | 0.0915135 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | p | 0.000310619 | 0.000310619 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | p_holm | 0.0108717 | 0.0108717 | 0 | ok
dm_vs_llm | D2 openai-decisions vs claude-opus-4.8 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | a_only_right | 96 | 96 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | b_only_right | 82 | 82 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | diff | 0.0507087 | 0.0507087 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | ci[lo] | -0.0170146 | -0.0170146 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | ci[hi] | 0.113679 | 0.113679 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | p | 0.329875 | 0.329875 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 openai-decisions vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | n | 702 | 702 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | a_only_right | 82 | 82 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | b_only_right | 94 | 94 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | diff | 0.00536066 | 0.00536066 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | ci[lo] | -0.0476088 | -0.0476088 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | ci[hi] | 0.0598506 | 0.0598506 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | p | 0.407087 | 0.407087 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 openai-decisions vs glm-5.3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | a_only_right | 130 | 130 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | b_only_right | 69 | 69 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | diff | 0.042056 | 0.042056 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | ci[lo] | -0.0274437 | -0.0274437 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | ci[hi] | 0.101987 | 0.101987 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | p | 1.82924e-05 | 1.82924e-05 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | p_holm | 0.000676819 | 0.000676819 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | a_only_right | 87 | 87 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | b_only_right | 68 | 68 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | diff | 0.009965 | 0.009965 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | ci[lo] | -0.0411384 | -0.0411384 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | ci[hi] | 0.0565298 | 0.0565298 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | p | 0.147998 | 0.147998 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | a_only_right | 65 | 65 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | b_only_right | 96 | 96 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | diff | -0.0275853 | -0.0275853 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | ci[lo] | -0.0825815 | -0.0825815 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | ci[hi] | 0.0279714 | 0.0279714 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | p | 0.0177874 | 0.0177874 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | p_holm | 0.498048 | 0.498048 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-6-sol | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | a_only_right | 73 | 73 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | b_only_right | 88 | 88 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | diff | -0.00980752 | -0.00980752 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | ci[lo] | -0.0706257 | -0.0706257 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | ci[hi] | 0.0492887 | 0.0492887 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | p | 0.269821 | 0.269821 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 openai-decisions vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | a_only_right | 99 | 99 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | b_only_right | 105 | 105 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | diff | 0.0533508 | 0.0533508 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | ci[lo] | -0.0194897 | -0.0194897 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | ci[hi] | 0.119232 | 0.119232 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | p | 0.726381 | 0.726381 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 openai-decisions vs hermes-4-405b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | n | 702 | 702 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | a_only_right | 97 | 97 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | b_only_right | 87 | 87 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | diff | 0.0224603 | 0.0224603 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | ci[lo] | -0.0315771 | -0.0315771 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | ci[hi] | 0.0724457 | 0.0724457 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | p | 0.507127 | 0.507127 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 openai-decisions vs kimi-k3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | n | 702 | 702 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | a_only_right | 85 | 85 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | b_only_right | 95 | 95 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | diff | 0.0459523 | 0.0459523 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | ci[lo] | -0.0142404 | -0.0142404 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | ci[hi] | 0.0978677 | 0.0978677 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | p | 0.502445 | 0.502445 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 openai-decisions vs llama-4-maverick | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | n | 107 | 107 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | a_only_right | 9 | 9 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | b_only_right | 11 | 11 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | diff | 0.0228175 | 0.0228175 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | ci[lo] | -0.0424499 | -0.0424499 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | ci[hi] | 0.0895316 | 0.0895316 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | p | 0.823803 | 0.823803 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 openai-decisions vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | n | 704 | 704 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | a_only_right | 95 | 95 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | b_only_right | 79 | 79 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | diff | 0.0177778 | 0.0177778 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | ci[lo] | -0.0511464 | -0.0511464 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | ci[hi] | 0.0788406 | 0.0788406 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | p | 0.255412 | 0.255412 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-397b | holm<0.05 | no | no |  | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | n | 703 | 703 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | a_only_right | 101 | 101 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | b_only_right | 89 | 89 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | diff | 0.0436144 | 0.0436144 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | ci[lo] | -0.0181285 | -0.0181285 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | ci[hi] | 0.0974322 | 0.0974322 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | p | 0.424932 | 0.424932 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D2 openai-decisions vs qwen3.5-9b | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | a_only_right | 11 | 11 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | b_only_right | 49 | 49 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | diff | -0.059598 | -0.059598 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | ci[lo] | -0.122842 | -0.122842 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | ci[hi] | -0.00701998 | -0.00701998 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | p | 7.56128e-07 | 7.56128e-07 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | p_holm | 2.49522e-05 | 2.49522e-05 | 0 | ok
dm_vs_llm | D3 decision-1 vs claude-opus-4.8 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | a_only_right | 16 | 16 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | b_only_right | 40 | 40 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | diff | -0.0542019 | -0.0542019 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | ci[lo] | -0.113029 | -0.113029 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | ci[hi] | -0.00649476 | -0.00649476 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | p | 0.00184155 | 0.00184155 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | p_holm | 0.033148 | 0.033148 | 0 | ok
dm_vs_llm | D3 decision-1 vs deepseek-v4-flash | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | n | 1000 | 1000 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | a_only_right | 9 | 9 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | b_only_right | 38 | 38 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | diff | -0.0575397 | -0.0575397 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | ci[lo] | -0.116598 | -0.116598 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | ci[hi] | -0.00970365 | -0.00970365 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | p | 2.4904e-05 | 2.4904e-05 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | p_holm | 0.000622601 | 0.000622601 | 0 | ok
dm_vs_llm | D3 decision-1 vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | a_only_right | 10 | 10 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | b_only_right | 27 | 27 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | diff | -0.0350467 | -0.0350467 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | ci[lo] | -0.0843549 | -0.0843549 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | ci[hi] | 0.00273666 | 0.00273666 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | p | 0.00763208 | 0.00763208 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | p_holm | 0.114481 | 0.114481 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-4o | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | a_only_right | 22 | 22 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | b_only_right | 31 | 31 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | diff | -0.0139074 | -0.0139074 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | ci[lo] | -0.0727882 | -0.0727882 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | ci[hi] | 0.0396132 | 0.0396132 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | p | 0.271679 | 0.271679 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | n | 981 | 981 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | a_only_right | 17 | 17 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | b_only_right | 42 | 42 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | diff | -0.0589505 | -0.0589505 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | ci[lo] | -0.115346 | -0.115346 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | ci[hi] | -0.0122067 | -0.0122067 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | p | 0.00154717 | 0.00154717 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | p_holm | 0.0293962 | 0.0293962 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | a_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | b_only_right | 31 | 31 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | diff | -0.046321 | -0.046321 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | ci[lo] | -0.0975153 | -0.0975153 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | ci[hi] | -0.00491061 | -0.00491061 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | p | 1.29135e-05 | 1.29135e-05 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | p_holm | 0.000348664 | 0.000348664 | 0 | ok
dm_vs_llm | D3 decision-1 vs gpt-oss-120b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | a_only_right | 13 | 13 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | b_only_right | 28 | 28 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | diff | -0.0402945 | -0.0402945 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | ci[lo] | -0.0934617 | -0.0934617 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | ci[hi] | 0.00401423 | 0.00401423 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | p | 0.0275332 | 0.0275332 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | p_holm | 0.302865 | 0.302865 | 0 | ok
dm_vs_llm | D3 decision-1 vs hermes-4-405b | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | n | 1000 | 1000 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | a_only_right | 12 | 12 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | b_only_right | 33 | 33 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | diff | -0.044298 | -0.044298 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | ci[lo] | -0.0947114 | -0.0947114 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | ci[hi] | -0.00262875 | -0.00262875 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | p | 0.0024589 | 0.0024589 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | p_holm | 0.0418013 | 0.0418013 | 0 | ok
dm_vs_llm | D3 decision-1 vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | n | 921 | 921 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | a_only_right | 50 | 50 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | b_only_right | 13 | 13 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | diff | 0.0950071 | 0.0950071 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | ci[lo] | 0.0467878 | 0.0467878 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | ci[hi] | 0.143358 | 0.143358 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | p | 3.01595e-06 | 3.01595e-06 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | p_holm | 9.04786e-05 | 9.04786e-05 | 0 | ok
dm_vs_llm | D3 decision-1 vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs mistral-large | n | 149 | 149 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | a_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | b_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | diff | -0.0271477 | -0.0271477 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | ci[lo] | -0.0844997 | -0.0844997 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | ci[hi] | 0.0206655 | 0.0206655 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | p | 1 | 1 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 decision-1 vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | a_only_right | 8 | 8 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | b_only_right | 38 | 38 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | diff | -0.062157 | -0.062157 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | ci[lo] | -0.115072 | -0.115072 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | ci[hi] | -0.0211333 | -0.0211333 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | p | 9.2477e-06 | 9.2477e-06 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | p_holm | 0.000258936 | 0.000258936 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | a_only_right | 43 | 43 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | b_only_right | 34 | 34 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | diff | -0.0361222 | -0.0361222 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | ci[lo] | -0.0923417 | -0.0923417 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | ci[hi] | 0.00936731 | 0.00936731 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | p | 0.362032 | 0.362032 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 decision-1 vs qwen3.5-9b | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | a_only_right | 6 | 6 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | b_only_right | 49 | 49 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | diff | -0.0458204 | -0.0458204 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | ci[lo] | -0.103055 | -0.103055 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | ci[hi] | -0.001791 | -0.001791 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | p | 1.82283e-09 | 1.82283e-09 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | p_holm | 6.74449e-08 | 6.74449e-08 | 0 | ok
dm_vs_llm | D3 jev vs claude-opus-4.8 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | a_only_right | 10 | 10 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | b_only_right | 39 | 39 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | diff | -0.0404243 | -0.0404243 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | ci[lo] | -0.0907486 | -0.0907486 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | ci[hi] | -0.00437796 | -0.00437796 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | p | 3.84591e-05 | 3.84591e-05 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | p_holm | 0.000923019 | 0.000923019 | 0 | ok
dm_vs_llm | D3 jev vs deepseek-v4-flash | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs glm-5.3 | n | 1000 | 1000 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | a_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | b_only_right | 39 | 39 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | diff | -0.0437781 | -0.0437781 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | ci[lo] | -0.0958425 | -0.0958425 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | ci[hi] | -0.00658897 | -0.00658897 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | p | 1.40516e-07 | 1.40516e-07 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | p_holm | 4.77755e-06 | 4.77755e-06 | 0 | ok
dm_vs_llm | D3 jev vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs gpt-4o | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | a_only_right | 9 | 9 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | b_only_right | 31 | 31 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | diff | -0.0212691 | -0.0212691 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | ci[lo] | -0.0626586 | -0.0626586 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | ci[hi] | 0.0101553 | 0.0101553 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | p | 0.000679548 | 0.000679548 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | p_holm | 0.0142705 | 0.0142705 | 0 | ok
dm_vs_llm | D3 jev vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs gpt-6-luna | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | a_only_right | 23 | 23 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | b_only_right | 37 | 37 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | diff | -0.000129803 | -0.000129803 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | ci[lo] | -0.0440902 | -0.0440902 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | ci[hi] | 0.0415119 | 0.0415119 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | p | 0.092461 | 0.092461 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | p_holm | 0.739688 | 0.739688 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 jev vs gpt-6-sol | n | 981 | 981 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | a_only_right | 8 | 8 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | b_only_right | 37 | 37 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | diff | -0.0433908 | -0.0433908 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | ci[lo] | -0.0899511 | -0.0899511 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | ci[hi] | -0.0109667 | -0.0109667 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | p | 1.53741e-05 | 1.53741e-05 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | p_holm | 0.000399726 | 0.000399726 | 0 | ok
dm_vs_llm | D3 jev vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | a_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | b_only_right | 34 | 34 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | diff | -0.0325434 | -0.0325434 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | ci[lo] | -0.0762784 | -0.0762784 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | ci[hi] | -0.00139228 | -0.00139228 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | p | 1.23313e-07 | 1.23313e-07 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | p_holm | 4.31595e-06 | 4.31595e-06 | 0 | ok
dm_vs_llm | D3 jev vs gpt-oss-120b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs hermes-4-405b | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | a_only_right | 7 | 7 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | b_only_right | 27 | 27 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | diff | -0.0265168 | -0.0265168 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | ci[lo] | -0.071738 | -0.071738 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | ci[hi] | 0.00286296 | 0.00286296 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | p | 0.000821395 | 0.000821395 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | p_holm | 0.0164279 | 0.0164279 | 0 | ok
dm_vs_llm | D3 jev vs hermes-4-405b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs kimi-k3 | n | 1000 | 1000 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | a_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | b_only_right | 28 | 28 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | diff | -0.0305365 | -0.0305365 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | ci[lo] | -0.0700725 | -0.0700725 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | ci[hi] | -0.00385038 | -0.00385038 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | p | 8.67993e-07 | 8.67993e-07 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | p_holm | 2.77758e-05 | 2.77758e-05 | 0 | ok
dm_vs_llm | D3 jev vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs llama-4-maverick | n | 921 | 921 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | a_only_right | 57 | 57 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | b_only_right | 21 | 21 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | diff | 0.111448 | 0.111448 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | ci[lo] | 0.06047 | 0.06047 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | ci[hi] | 0.160653 | 0.160653 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | p | 5.57112e-05 | 5.57112e-05 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | p_holm | 0.00128136 | 0.00128136 | 0 | ok
dm_vs_llm | D3 jev vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs mistral-large | n | 149 | 149 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | a_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | b_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | diff | 0.0179778 | 0.0179778 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | ci[lo] | -0.0275139 | -0.0275139 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | ci[hi] | 0.08 | 0.08 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | p | 0.625 | 0.625 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 jev vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | a_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | b_only_right | 40 | 40 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | diff | -0.0483793 | -0.0483793 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | ci[lo] | -0.094526 | -0.094526 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | ci[hi] | -0.0175814 | -0.0175814 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | p | 7.87838e-08 | 7.87838e-08 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | p_holm | 2.83622e-06 | 2.83622e-06 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | a_only_right | 30 | 30 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | b_only_right | 26 | 26 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | diff | -0.0223446 | -0.0223446 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | ci[lo] | -0.0667843 | -0.0667843 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | ci[hi] | 0.00605918 | 0.00605918 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | p | 0.68888 | 0.68888 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 jev vs qwen3.5-9b | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | a_only_right | 12 | 12 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | b_only_right | 14 | 14 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | diff | 0.00656431 | 0.00656431 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | ci[lo] | -0.0105129 | -0.0105129 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | ci[hi] | 0.0270896 | 0.0270896 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | p | 0.845019 | 0.845019 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 openai-decisions vs claude-opus-4.8 | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | a_only_right | 16 | 16 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | b_only_right | 4 | 4 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | diff | 0.0119604 | 0.0119604 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | ci[lo] | -0.00134436 | -0.00134436 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | ci[hi] | 0.0282976 | 0.0282976 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | p | 0.0118179 | 0.0118179 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | p_holm | 0.165451 | 0.165451 | 0 | ok
dm_vs_llm | D3 openai-decisions vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | n | 1000 | 1000 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | a_only_right | 12 | 12 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | b_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | diff | 0.00862618 | 0.00862618 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | ci[lo] | -0.00321337 | -0.00321337 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | ci[hi] | 0.0234565 | 0.0234565 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | p | 0.143463 | 0.143463 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D3 openai-decisions vs glm-5.3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | a_only_right | 23 | 23 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | b_only_right | 4 | 4 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | diff | 0.0311156 | 0.0311156 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | ci[lo] | 0.0148935 | 0.0148935 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | ci[hi] | 0.0563676 | 0.0563676 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | p | 0.000310749 | 0.000310749 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | p_holm | 0.00683647 | 0.00683647 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | a_only_right | 30 | 30 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | b_only_right | 3 | 3 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | diff | 0.0522549 | 0.0522549 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | ci[lo] | 0.0186908 | 0.0186908 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | ci[hi] | 0.0865797 | 0.0865797 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | p | 1.40117e-06 | 1.40117e-06 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | p_holm | 4.34364e-05 | 4.34364e-05 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | n | 981 | 981 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | a_only_right | 17 | 17 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | b_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | diff | 0.00821918 | 0.00821918 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | ci[lo] | -0.00232558 | -0.00232558 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | ci[hi] | 0.0241142 | 0.0241142 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | p | 0.0169005 | 0.0169005 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | p_holm | 0.202806 | 0.202806 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-6-sol | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | a_only_right | 12 | 12 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | b_only_right | 2 | 2 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | diff | 0.0198413 | 0.0198413 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | ci[lo] | 0.00730117 | 0.00730117 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | ci[hi] | 0.0334216 | 0.0334216 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | p | 0.0129395 | 0.0129395 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | p_holm | 0.168213 | 0.168213 | 0 | ok
dm_vs_llm | D3 openai-decisions vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | a_only_right | 22 | 22 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | b_only_right | 1 | 1 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | diff | 0.0258678 | 0.0258678 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | ci[lo] | 0.0154364 | 0.0154364 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | ci[hi] | 0.0377138 | 0.0377138 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | p | 5.72205e-06 | 5.72205e-06 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | p_holm | 0.000165939 | 0.000165939 | 0 | ok
dm_vs_llm | D3 openai-decisions vs hermes-4-405b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | n | 1000 | 1000 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | a_only_right | 20 | 20 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | b_only_right | 5 | 5 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | diff | 0.0218678 | 0.0218678 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | ci[lo] | 0.00875362 | 0.00875362 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | ci[hi] | 0.0359104 | 0.0359104 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | p | 0.00407732 | 0.00407732 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | p_holm | 0.065237 | 0.065237 | 0 | ok
dm_vs_llm | D3 openai-decisions vs kimi-k3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | n | 921 | 921 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | a_only_right | 81 | 81 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | b_only_right | 9 | 9 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | diff | 0.166755 | 0.166755 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | ci[lo] | 0.121202 | 0.121202 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | ci[hi] | 0.210936 | 0.210936 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | p | 1.2794e-15 | 1.2794e-15 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | p_holm | 4.98965e-14 | 4.98965e-14 | 0 | ok
dm_vs_llm | D3 openai-decisions vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | n | 149 | 149 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | a_only_right | 6 | 6 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | b_only_right | 0 | 0 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | diff | 0.0539334 | 0.0539334 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | ci[lo] | 0.0122951 | 0.0122951 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | ci[hi] | 0.117372 | 0.117372 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | p | 0.03125 | 0.03125 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | p_holm | 0.3125 | 0.3125 | 0 | ok
dm_vs_llm | D3 openai-decisions vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | a_only_right | 6 | 6 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | b_only_right | 0 | 0 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | diff | 0.00400534 | 0.00400534 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | ci[lo] | 0 | 0 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | ci[hi] | 0.00988766 | 0.00988766 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | p | 0.03125 | 0.03125 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | p_holm | 0.3125 | 0.3125 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-397b | holm<0.05 | no | no |  | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | n | 1001 | 1001 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | a_only_right | 45 | 45 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | b_only_right | 0 | 0 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | diff | 0.0300401 | 0.0300401 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | ci[lo] | 0.0131944 | 0.0131944 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | ci[hi] | 0.0490619 | 0.0490619 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | p | 5.68434e-14 | 5.68434e-14 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | p_holm | 2.16005e-12 | 2.16005e-12 | 0 | ok
dm_vs_llm | D3 openai-decisions vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | n | 842 | 842 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | a_only_right | 127 | 127 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | b_only_right | 87 | 87 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | diff | 0.00102413 | 0.00102413 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | ci[lo] | -0.0600057 | -0.0600057 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | ci[hi] | 0.0555973 | 0.0555973 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | p | 0.00753109 | 0.00753109 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | p_holm | 0.112966 | 0.112966 | 0 | ok
dm_vs_llm | D4 decision-1 vs claude-opus-4.8 | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | a_only_right | 110 | 110 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | b_only_right | 148 | 148 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | diff | -0.083624 | -0.083624 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | ci[lo] | -0.136481 | -0.136481 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | ci[hi] | -0.0303008 | -0.0303008 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | p | 0.021069 | 0.021069 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | p_holm | 0.231759 | 0.231759 | 0 | ok
dm_vs_llm | D4 decision-1 vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | n | 843 | 843 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | a_only_right | 262 | 262 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | b_only_right | 127 | 127 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | diff | 0.0265789 | 0.0265789 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | ci[lo] | -0.0245332 | -0.0245332 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | ci[hi] | 0.0713513 | 0.0713513 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | p | 6.75269e-12 | 6.75269e-12 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | p_holm | 2.09333e-10 | 2.09333e-10 | 0 | ok
dm_vs_llm | D4 decision-1 vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | a_only_right | 180 | 180 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | b_only_right | 118 | 118 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | diff | -0.0101299 | -0.0101299 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | ci[lo] | -0.0638338 | -0.0638338 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | ci[hi] | 0.0394636 | 0.0394636 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | p | 0.000392375 | 0.000392375 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | p_holm | 0.00823987 | 0.00823987 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | a_only_right | 110 | 110 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | b_only_right | 128 | 128 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | diff | -0.0353618 | -0.0353618 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | ci[lo] | -0.0905784 | -0.0905784 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | ci[hi] | 0.014403 | 0.014403 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | p | 0.27045 | 0.27045 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | a_only_right | 138 | 138 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | b_only_right | 155 | 155 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | diff | -0.0930303 | -0.0930303 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | ci[lo] | -0.162322 | -0.162322 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | ci[hi] | -0.0234249 | -0.0234249 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | p | 0.349945 | 0.349945 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-6-sol | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | a_only_right | 170 | 170 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | b_only_right | 121 | 121 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | diff | 0.00179963 | 0.00179963 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | ci[lo] | -0.0630005 | -0.0630005 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | ci[hi] | 0.0664553 | 0.0664553 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | p | 0.00481079 | 0.00481079 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | p_holm | 0.0769726 | 0.0769726 | 0 | ok
dm_vs_llm | D4 decision-1 vs gpt-oss-120b | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | n | 838 | 838 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | a_only_right | 114 | 114 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | b_only_right | 118 | 118 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | diff | -0.0251389 | -0.0251389 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | ci[lo] | -0.0909838 | -0.0909838 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | ci[hi] | 0.0396882 | 0.0396882 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | p | 0.843913 | 0.843913 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D4 decision-1 vs hermes-4-405b | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | a_only_right | 270 | 270 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | b_only_right | 103 | 103 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | diff | 0.0718677 | 0.0718677 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | ci[lo] | 0.00814501 | 0.00814501 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | ci[hi] | 0.122387 | 0.122387 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | p | 2.20602e-18 | 2.20602e-18 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | p_holm | 7.94169e-17 | 7.94169e-17 | 0 | ok
dm_vs_llm | D4 decision-1 vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | n | 832 | 832 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | a_only_right | 157 | 157 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | b_only_right | 107 | 107 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | diff | -0.011252 | -0.011252 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | ci[lo] | -0.0736824 | -0.0736824 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | ci[hi] | 0.0448012 | 0.0448012 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | p | 0.00249834 | 0.00249834 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | p_holm | 0.0449701 | 0.0449701 | 0 | ok
dm_vs_llm | D4 decision-1 vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs mistral-large | n | 125 | 125 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | a_only_right | 50 | 50 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | b_only_right | 16 | 16 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | diff | 0.106589 | 0.106589 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | ci[lo] | 0.0219653 | 0.0219653 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | ci[hi] | 0.189473 | 0.189473 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | p | 3.32824e-05 | 3.32824e-05 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | p_holm | 0.000732212 | 0.000732212 | 0 | ok
dm_vs_llm | D4 decision-1 vs mistral-large | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | n | 815 | 815 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | a_only_right | 184 | 184 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | b_only_right | 102 | 102 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | diff | 0.00432681 | 0.00432681 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | ci[lo] | -0.0585405 | -0.0585405 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | ci[hi] | 0.0568696 | 0.0568696 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | p | 1.42715e-06 | 1.42715e-06 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | p_holm | 3.56787e-05 | 3.56787e-05 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | a_only_right | 83 | 83 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | b_only_right | 69 | 69 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | diff | -0.0038961 | -0.0038961 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | ci[lo] | -0.0499466 | -0.0499466 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | ci[hi] | 0.0421634 | 0.0421634 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | p | 0.291654 | 0.291654 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D4 decision-1 vs qwen3.5-9b | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | n | 842 | 842 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | a_only_right | 83 | 83 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | b_only_right | 180 | 180 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | diff | -0.0380543 | -0.0380543 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | ci[lo] | -0.0820316 | -0.0820316 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | ci[hi] | 0.00878138 | 0.00878138 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | p | 2.14058e-09 | 2.14058e-09 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | p_holm | 6.42174e-08 | 6.42174e-08 | 0 | ok
dm_vs_llm | D4 jev vs claude-opus-4.8 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | a_only_right | 71 | 71 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | b_only_right | 247 | 247 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | diff | -0.122795 | -0.122795 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | ci[lo] | -0.16606 | -0.16606 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | ci[hi] | -0.0756459 | -0.0756459 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | p | 6.09083e-24 | 6.09083e-24 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | p_holm | 2.31452e-22 | 2.31452e-22 | 0 | ok
dm_vs_llm | D4 jev vs deepseek-v4-flash | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs glm-5.3 | n | 843 | 843 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | a_only_right | 64 | 64 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | b_only_right | 66 | 66 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | diff | -0.0120906 | -0.0120906 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | ci[lo] | -0.0538635 | -0.0538635 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | ci[hi] | 0.0238141 | 0.0238141 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | p | 0.930155 | 0.930155 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D4 jev vs glm-5.3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 jev vs gpt-4o | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | a_only_right | 68 | 68 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | b_only_right | 144 | 144 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | diff | -0.0493012 | -0.0493012 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | ci[lo] | -0.0932635 | -0.0932635 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | ci[hi] | -0.0104092 | -0.0104092 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | p | 1.93768e-07 | 1.93768e-07 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | p_holm | 5.23175e-06 | 5.23175e-06 | 0 | ok
dm_vs_llm | D4 jev vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs gpt-6-luna | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | a_only_right | 99 | 99 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | b_only_right | 255 | 255 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | diff | -0.0745331 | -0.0745331 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | ci[lo] | -0.110632 | -0.110632 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | ci[hi] | -0.0392564 | -0.0392564 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | p | 5.39346e-17 | 5.39346e-17 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | p_holm | 1.88771e-15 | 1.88771e-15 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs gpt-6-sol | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | a_only_right | 37 | 37 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | b_only_right | 192 | 192 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | diff | -0.132202 | -0.132202 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | ci[lo] | -0.188916 | -0.188916 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | ci[hi] | -0.0796769 | -0.0796769 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | p | 1.97661e-26 | 1.97661e-26 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | p_holm | 7.70878e-25 | 7.70878e-25 | 0 | ok
dm_vs_llm | D4 jev vs gpt-6-sol | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | a_only_right | 78 | 78 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | b_only_right | 167 | 167 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | diff | -0.0373717 | -0.0373717 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | ci[lo] | -0.0806446 | -0.0806446 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | ci[hi] | 0.00852794 | 0.00852794 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | p | 1.31914e-08 | 1.31914e-08 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | p_holm | 3.82551e-07 | 3.82551e-07 | 0 | ok
dm_vs_llm | D4 jev vs gpt-oss-120b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs hermes-4-405b | n | 838 | 838 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | a_only_right | 99 | 99 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | b_only_right | 243 | 243 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | diff | -0.0639205 | -0.0639205 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | ci[lo] | -0.108017 | -0.108017 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | ci[hi] | -0.0149415 | -0.0149415 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | p | 4.12718e-15 | 4.12718e-15 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | p_holm | 1.40324e-13 | 1.40324e-13 | 0 | ok
dm_vs_llm | D4 jev vs hermes-4-405b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs kimi-k3 | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | a_only_right | 75 | 75 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | b_only_right | 46 | 46 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | diff | 0.0326964 | 0.0326964 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | ci[lo] | -0.000708577 | -0.000708577 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | ci[hi] | 0.0611215 | 0.0611215 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | p | 0.0106115 | 0.0106115 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | p_holm | 0.14856 | 0.14856 | 0 | ok
dm_vs_llm | D4 jev vs kimi-k3 | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 jev vs llama-4-maverick | n | 832 | 832 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | a_only_right | 63 | 63 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | b_only_right | 143 | 143 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | diff | -0.0469521 | -0.0469521 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | ci[lo] | -0.0873269 | -0.0873269 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | ci[hi] | -0.00785438 | -0.00785438 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | p | 2.50142e-08 | 2.50142e-08 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | p_holm | 7.00397e-07 | 7.00397e-07 | 0 | ok
dm_vs_llm | D4 jev vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs mistral-large | n | 125 | 125 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | a_only_right | 18 | 18 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | b_only_right | 8 | 8 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | diff | 0.0651461 | 0.0651461 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | ci[lo] | -0.00720988 | -0.00720988 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | ci[hi] | 0.132583 | 0.132583 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | p | 0.0755187 | 0.0755187 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | p_holm | 0.755187 | 0.755187 | 0 | ok
dm_vs_llm | D4 jev vs mistral-large | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | n | 815 | 815 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | a_only_right | 48 | 48 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | b_only_right | 100 | 100 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | diff | -0.0383179 | -0.0383179 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | ci[lo] | -0.0751958 | -0.0751958 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | ci[hi] | 0.00301823 | 0.00301823 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | p | 2.30509e-05 | 2.30509e-05 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | p_holm | 0.000553222 | 0.000553222 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | a_only_right | 95 | 95 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | b_only_right | 219 | 219 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | diff | -0.0430674 | -0.0430674 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | ci[lo] | -0.0713983 | -0.0713983 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | ci[hi] | -0.0112511 | -0.0112511 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | p | 2.01513e-12 | 2.01513e-12 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | p_holm | 6.44842e-11 | 6.44842e-11 | 0 | ok
dm_vs_llm | D4 jev vs qwen3.5-9b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | n | 842 | 842 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | a_only_right | 143 | 143 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | b_only_right | 104 | 104 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | diff | 0.0324309 | 0.0324309 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | ci[lo] | -0.03207 | -0.03207 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | ci[hi] | 0.0942037 | 0.0942037 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | p | 0.015441 | 0.015441 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | p_holm | 0.185292 | 0.185292 | 0 | ok
dm_vs_llm | D4 openai-decisions vs claude-opus-4.8 | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | a_only_right | 105 | 105 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | b_only_right | 145 | 145 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | diff | -0.052987 | -0.052987 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | ci[lo] | -0.110087 | -0.110087 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | ci[hi] | 0.00536638 | 0.00536638 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | p | 0.0134814 | 0.0134814 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | p_holm | 0.175259 | 0.175259 | 0 | ok
dm_vs_llm | D4 openai-decisions vs deepseek-v4-flash | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | n | 843 | 843 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | a_only_right | 224 | 224 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | b_only_right | 91 | 91 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | diff | 0.0571447 | 0.0571447 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | ci[lo] | -0.00179822 | -0.00179822 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | ci[hi] | 0.113212 | 0.113212 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | p | 4.29721e-14 | 4.29721e-14 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | p_holm | 1.41808e-12 | 1.41808e-12 | 0 | ok
dm_vs_llm | D4 openai-decisions vs glm-5.3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | a_only_right | 172 | 172 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | b_only_right | 112 | 112 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | diff | 0.0205071 | 0.0205071 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | ci[lo] | -0.038084 | -0.038084 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | ci[hi] | 0.078028 | 0.078028 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | p | 0.000443489 | 0.000443489 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | p_holm | 0.00886978 | 0.00886978 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-4o | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | a_only_right | 103 | 103 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | b_only_right | 123 | 123 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | diff | -0.0047248 | -0.0047248 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | ci[lo] | -0.0649742 | -0.0649742 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | ci[hi] | 0.0495119 | 0.0495119 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | p | 0.206181 | 0.206181 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-luna | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | a_only_right | 98 | 98 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | b_only_right | 117 | 117 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | diff | -0.0623933 | -0.0623933 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | ci[lo] | -0.118843 | -0.118843 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | ci[hi] | -0.0134536 | -0.0134536 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | p | 0.219511 | 0.219511 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-6-sol | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | a_only_right | 141 | 141 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | b_only_right | 94 | 94 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | diff | 0.0324366 | 0.0324366 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | ci[lo] | -0.00869004 | -0.00869004 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | ci[hi] | 0.0769039 | 0.0769039 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | p | 0.00261812 | 0.00261812 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | p_holm | 0.0449701 | 0.0449701 | 0 | ok
dm_vs_llm | D4 openai-decisions vs gpt-oss-120b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | n | 838 | 838 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | a_only_right | 102 | 102 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | b_only_right | 108 | 108 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | diff | 0.00695076 | 0.00695076 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | ci[lo] | -0.0271871 | -0.0271871 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | ci[hi] | 0.0427645 | 0.0427645 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | p | 0.730161 | 0.730161 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D4 openai-decisions vs hermes-4-405b | holm<0.05 | no | no |  | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | a_only_right | 242 | 242 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | b_only_right | 77 | 77 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | diff | 0.102505 | 0.102505 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | ci[lo] | 0.0498711 | 0.0498711 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | ci[hi] | 0.147324 | 0.147324 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | p | 5.24422e-21 | 5.24422e-21 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | p_holm | 1.94036e-19 | 1.94036e-19 | 0 | ok
dm_vs_llm | D4 openai-decisions vs kimi-k3 | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | n | 832 | 832 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | a_only_right | 134 | 134 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | b_only_right | 86 | 86 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | diff | 0.0180463 | 0.0180463 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | ci[lo] | -0.027233 | -0.027233 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | ci[hi] | 0.062469 | 0.062469 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | p | 0.00147391 | 0.00147391 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | p_holm | 0.0280043 | 0.0280043 | 0 | ok
dm_vs_llm | D4 openai-decisions vs llama-4-maverick | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | n | 125 | 125 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | a_only_right | 45 | 45 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | b_only_right | 13 | 13 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | diff | 0.122987 | 0.122987 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | ci[lo] | 0.0148138 | 0.0148138 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | ci[hi] | 0.232621 | 0.232621 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | p | 3.01159e-05 | 3.01159e-05 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | p_holm | 0.000692666 | 0.000692666 | 0 | ok
dm_vs_llm | D4 openai-decisions vs mistral-large | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | n | 815 | 815 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | a_only_right | 164 | 164 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | b_only_right | 87 | 87 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | diff | 0.0307386 | 0.0307386 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | ci[lo] | -0.0274898 | -0.0274898 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | ci[hi] | 0.0880655 | 0.0880655 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | p | 1.34252e-06 | 1.34252e-06 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | p_holm | 3.49055e-05 | 3.49055e-05 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-397b | holm<0.05 | yes | yes |  | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | n | 844 | 844 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | a_only_right | 139 | 139 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | b_only_right | 127 | 127 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | diff | 0.0267409 | 0.0267409 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | ci[lo] | -0.0395313 | -0.0395313 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | ci[hi] | 0.0877987 | 0.0877987 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | p | 0.500097 | 0.500097 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | p_holm | 1 | 1 | 0 | ok
dm_vs_llm | D4 openai-decisions vs qwen3.5-9b | holm<0.05 | no | no |  | ok
pairs | D1 decision-1 vs qwen3.5-9b | n | 507 | 507 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | a_only_right | 6 | 6 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | b_only_right | 1 | 1 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | diff | 0.00395773 | 0.00395773 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | ci[lo] | -0.00789394 | -0.00789394 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | ci[hi] | 0.0164191 | 0.0164191 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | p | 0.125 | 0.125 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | p_holm | 0.25 | 0.25 | 0 | ok
pairs | D1 decision-1 vs qwen3.5-9b | holm<0.05 | no | no |  | ok
pairs | D1 openai-decisions vs gpt-6-luna | n | 517 | 517 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | a_only_right | 9 | 9 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | b_only_right | 4 | 4 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | diff | 0.0245545 | 0.0245545 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | ci[lo] | 0 | 0 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | ci[hi] | 0.053557 | 0.053557 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | p | 0.266846 | 0.266846 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | p_holm | 0.266846 | 0.266846 | 0 | ok
pairs | D1 openai-decisions vs gpt-6-luna | holm<0.05 | no | no |  | ok
pairs | D2 decision-1 vs qwen3.5-9b | n | 703 | 703 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | a_only_right | 102 | 102 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | b_only_right | 112 | 112 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | diff | 0.0356083 | 0.0356083 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | ci[lo] | -0.0204317 | -0.0204317 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | ci[hi] | 0.0895337 | 0.0895337 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | p | 0.538504 | 0.538504 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | p_holm | 0.538504 | 0.538504 | 0 | ok
pairs | D2 decision-1 vs qwen3.5-9b | holm<0.05 | no | no |  | ok
pairs | D2 openai-decisions vs gpt-6-luna | n | 704 | 704 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | a_only_right | 87 | 87 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | b_only_right | 68 | 68 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | diff | 0.009965 | 0.009965 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | ci[lo] | -0.0411384 | -0.0411384 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | ci[hi] | 0.0565298 | 0.0565298 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | p | 0.147998 | 0.147998 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | p_holm | 0.295995 | 0.295995 | 0 | ok
pairs | D2 openai-decisions vs gpt-6-luna | holm<0.05 | no | no |  | ok
pairs | D3 decision-1 vs qwen3.5-9b | n | 1001 | 1001 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | a_only_right | 43 | 43 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | b_only_right | 34 | 34 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | diff | -0.0361222 | -0.0361222 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | ci[lo] | -0.0923417 | -0.0923417 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | ci[hi] | 0.00936731 | 0.00936731 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | p | 0.362032 | 0.362032 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | p_holm | 0.362032 | 0.362032 | 0 | ok
pairs | D3 decision-1 vs qwen3.5-9b | holm<0.05 | no | no |  | ok
pairs | D3 openai-decisions vs gpt-6-luna | n | 1001 | 1001 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | a_only_right | 30 | 30 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | b_only_right | 3 | 3 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | diff | 0.0522549 | 0.0522549 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | ci[lo] | 0.0186908 | 0.0186908 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | ci[hi] | 0.0865797 | 0.0865797 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | p | 1.40117e-06 | 1.40117e-06 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | p_holm | 2.80235e-06 | 2.80235e-06 | 0 | ok
pairs | D3 openai-decisions vs gpt-6-luna | holm<0.05 | yes | yes |  | ok
pairs | D4 decision-1 vs qwen3.5-9b | n | 844 | 844 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | a_only_right | 83 | 83 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | b_only_right | 69 | 69 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | diff | -0.0038961 | -0.0038961 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | ci[lo] | -0.0499466 | -0.0499466 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | ci[hi] | 0.0421634 | 0.0421634 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | p | 0.291654 | 0.291654 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | p_holm | 0.412361 | 0.412361 | 0 | ok
pairs | D4 decision-1 vs qwen3.5-9b | holm<0.05 | no | no |  | ok
pairs | D4 openai-decisions vs gpt-6-luna | n | 844 | 844 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | a_only_right | 103 | 103 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | b_only_right | 123 | 123 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | diff | -0.0047248 | -0.0047248 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | ci[lo] | -0.0649742 | -0.0649742 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | ci[hi] | 0.0495119 | 0.0495119 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | p | 0.206181 | 0.206181 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | p_holm | 0.412361 | 0.412361 | 0 | ok
pairs | D4 openai-decisions vs gpt-6-luna | holm<0.05 | no | no |  | ok
tuning | D1 claude-opus-4.8 tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | a_only_right | 0 | 0 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | b_only_right | 2 | 2 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | diff | -0.00257732 | -0.00257732 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | ci[lo] | -0.00847458 | -0.00847458 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | ci[hi] | 0 | 0 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | p | 0.5 | 0.5 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 claude-opus-4.8 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 decision-1 tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 decision-1 tuned vs default | a_only_right | 6 | 6 | 0 | ok
tuning | D1 decision-1 tuned vs default | b_only_right | 2 | 2 | 0 | ok
tuning | D1 decision-1 tuned vs default | diff | 0.0129166 | 0.0129166 | 0 | ok
tuning | D1 decision-1 tuned vs default | ci[lo] | -0.00153386 | -0.00153386 | 0 | ok
tuning | D1 decision-1 tuned vs default | ci[hi] | 0.0388627 | 0.0388627 | 0 | ok
tuning | D1 decision-1 tuned vs default | p | 0.289062 | 0.289062 | 0 | ok
tuning | D1 decision-1 tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 decision-1 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 deepseek-v4-flash tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | a_only_right | 19 | 19 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | b_only_right | 0 | 0 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | diff | 0.0244845 | 0.0244845 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | ci[lo] | 0.0109486 | 0.0109486 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | ci[hi] | 0.0422416 | 0.0422416 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | p | 3.8147e-06 | 3.8147e-06 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | p_holm | 6.10352e-05 | 6.10352e-05 | 0 | ok
tuning | D1 deepseek-v4-flash tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D1 glm-5.3 tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | a_only_right | 3 | 3 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | b_only_right | 1 | 1 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | diff | 0.00257732 | 0.00257732 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | ci[lo] | -0.00277028 | -0.00277028 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | ci[hi] | 0.00923544 | 0.00923544 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | p | 0.625 | 0.625 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 glm-5.3 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 gpt-4o tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 gpt-4o tuned vs default | a_only_right | 3 | 3 | 0 | ok
tuning | D1 gpt-4o tuned vs default | b_only_right | 3 | 3 | 0 | ok
tuning | D1 gpt-4o tuned vs default | diff | 0 | 0 | 0 | ok
tuning | D1 gpt-4o tuned vs default | ci[lo] | -0.00491522 | -0.00491522 | 0 | ok
tuning | D1 gpt-4o tuned vs default | ci[hi] | 0.00540644 | 0.00540644 | 0 | ok
tuning | D1 gpt-4o tuned vs default | p | 1 | 1 | 0 | ok
tuning | D1 gpt-4o tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 gpt-4o tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 gpt-6-luna tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | a_only_right | 7 | 7 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | b_only_right | 7 | 7 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | diff | -0.00776193 | -0.00776193 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | ci[lo] | -0.0361403 | -0.0361403 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | ci[hi] | 0.0196101 | 0.0196101 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | p | 1 | 1 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 gpt-6-luna tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 gpt-6-sol tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | a_only_right | 6 | 6 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | b_only_right | 0 | 0 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | diff | 0.00773196 | 0.00773196 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | ci[lo] | 0.00124039 | 0.00124039 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | ci[hi] | 0.0162429 | 0.0162429 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | p | 0.03125 | 0.03125 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | p_holm | 0.375 | 0.375 | 0 | ok
tuning | D1 gpt-6-sol tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 gpt-oss-120b tuned vs default | n | 515 | 515 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | a_only_right | 3 | 3 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | b_only_right | 4 | 4 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | diff | -0.00129199 | -0.00129199 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | ci[lo] | -0.0106668 | -0.0106668 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | ci[hi] | 0.00726156 | 0.00726156 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | p | 1 | 1 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 gpt-oss-120b tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 hermes-4-405b tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | a_only_right | 13 | 13 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | b_only_right | 1 | 1 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | diff | 0.0154639 | 0.0154639 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | ci[lo] | 0.00494868 | 0.00494868 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | ci[hi] | 0.0294138 | 0.0294138 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | p | 0.00183105 | 0.00183105 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | p_holm | 0.0256348 | 0.0256348 | 0 | ok
tuning | D1 hermes-4-405b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D1 jev tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 jev tuned vs default | a_only_right | 0 | 0 | 0 | ok
tuning | D1 jev tuned vs default | b_only_right | 7 | 7 | 0 | ok
tuning | D1 jev tuned vs default | diff | -0.00902062 | -0.00902062 | 0 | ok
tuning | D1 jev tuned vs default | ci[lo] | -0.0174056 | -0.0174056 | 0 | ok
tuning | D1 jev tuned vs default | ci[hi] | -0.00254437 | -0.00254437 | 0 | ok
tuning | D1 jev tuned vs default | p | 0.015625 | 0.015625 | 0 | ok
tuning | D1 jev tuned vs default | p_holm | 0.203125 | 0.203125 | 0 | ok
tuning | D1 jev tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 kimi-k3 tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | a_only_right | 4 | 4 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | b_only_right | 0 | 0 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | diff | 0.00515464 | 0.00515464 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | ci[lo] | 0 | 0 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | ci[hi] | 0.0120863 | 0.0120863 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | p | 0.125 | 0.125 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 kimi-k3 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 llama-4-maverick tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | a_only_right | 8 | 8 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | b_only_right | 8 | 8 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | diff | 0 | 0 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | ci[lo] | -0.0102047 | -0.0102047 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | ci[hi] | 0.0107402 | 0.0107402 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | p | 1 | 1 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 llama-4-maverick tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 mistral-large tuned vs default | n | 86 | 86 | 0 | ok
tuning | D1 mistral-large tuned vs default | a_only_right | 4 | 4 | 0 | ok
tuning | D1 mistral-large tuned vs default | b_only_right | 0 | 0 | 0 | ok
tuning | D1 mistral-large tuned vs default | diff | 0.0322581 | 0.0322581 | 0 | ok
tuning | D1 mistral-large tuned vs default | ci[lo] | 0 | 0 | 0 | ok
tuning | D1 mistral-large tuned vs default | ci[hi] | 0.0701789 | 0.0701789 | 0 | ok
tuning | D1 mistral-large tuned vs default | p | 0.125 | 0.125 | 0 | ok
tuning | D1 mistral-large tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 mistral-large tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 openai-decisions tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 openai-decisions tuned vs default | a_only_right | 4 | 4 | 0 | ok
tuning | D1 openai-decisions tuned vs default | b_only_right | 1 | 1 | 0 | ok
tuning | D1 openai-decisions tuned vs default | diff | 0.00386598 | 0.00386598 | 0 | ok
tuning | D1 openai-decisions tuned vs default | ci[lo] | -0.00348858 | -0.00348858 | 0 | ok
tuning | D1 openai-decisions tuned vs default | ci[hi] | 0.0157895 | 0.0157895 | 0 | ok
tuning | D1 openai-decisions tuned vs default | p | 0.375 | 0.375 | 0 | ok
tuning | D1 openai-decisions tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 openai-decisions tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 qwen3.5-397b tuned vs default | n | 517 | 517 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | a_only_right | 4 | 4 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | b_only_right | 5 | 5 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | diff | -0.00128866 | -0.00128866 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | ci[lo] | -0.0144746 | -0.0144746 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | ci[hi] | 0.00899859 | 0.00899859 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | p | 1 | 1 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D1 qwen3.5-397b tuned vs default | holm<0.05 | no | no |  | ok
tuning | D1 qwen3.5-9b tuned vs default | n | 507 | 507 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | a_only_right | 19 | 19 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | b_only_right | 2 | 2 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | diff | 0.0223684 | 0.0223684 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | ci[lo] | 0.00540541 | 0.00540541 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | ci[hi] | 0.0434189 | 0.0434189 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | p | 0.000221252 | 0.000221252 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | p_holm | 0.00331879 | 0.00331879 | 0 | ok
tuning | D1 qwen3.5-9b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D2 decision-1 tuned vs default | n | 704 | 704 | 0 | ok
tuning | D2 decision-1 tuned vs default | a_only_right | 56 | 56 | 0 | ok
tuning | D2 decision-1 tuned vs default | b_only_right | 41 | 41 | 0 | ok
tuning | D2 decision-1 tuned vs default | diff | 0.0166667 | 0.0166667 | 0 | ok
tuning | D2 decision-1 tuned vs default | ci[lo] | -0.0334331 | -0.0334331 | 0 | ok
tuning | D2 decision-1 tuned vs default | ci[hi] | 0.0680449 | 0.0680449 | 0 | ok
tuning | D2 decision-1 tuned vs default | p | 0.154816 | 0.154816 | 0 | ok
tuning | D2 decision-1 tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D2 decision-1 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D2 glm-5.3 tuned vs default | n | 702 | 702 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | a_only_right | 64 | 64 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | b_only_right | 72 | 72 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | diff | -0.0114859 | -0.0114859 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | ci[lo] | -0.0407459 | -0.0407459 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | ci[hi] | 0.0158439 | 0.0158439 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | p | 0.548502 | 0.548502 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D2 glm-5.3 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D2 gpt-4o tuned vs default | n | 704 | 704 | 0 | ok
tuning | D2 gpt-4o tuned vs default | a_only_right | 67 | 67 | 0 | ok
tuning | D2 gpt-4o tuned vs default | b_only_right | 130 | 130 | 0 | ok
tuning | D2 gpt-4o tuned vs default | diff | -0.0357043 | -0.0357043 | 0 | ok
tuning | D2 gpt-4o tuned vs default | ci[lo] | -0.0878238 | -0.0878238 | 0 | ok
tuning | D2 gpt-4o tuned vs default | ci[hi] | 0.0167709 | 0.0167709 | 0 | ok
tuning | D2 gpt-4o tuned vs default | p | 8.45946e-06 | 8.45946e-06 | 0 | ok
tuning | D2 gpt-4o tuned vs default | p_holm | 7.61351e-05 | 7.61351e-05 | 0 | ok
tuning | D2 gpt-4o tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D2 gpt-oss-120b tuned vs default | n | 704 | 704 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | a_only_right | 61 | 61 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | b_only_right | 39 | 39 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | diff | 0.0270166 | 0.0270166 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | ci[lo] | -0.00159346 | -0.00159346 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | ci[hi] | 0.0571813 | 0.0571813 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | p | 0.0352002 | 0.0352002 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | p_holm | 0.281602 | 0.281602 | 0 | ok
tuning | D2 gpt-oss-120b tuned vs default | holm<0.05 | no | no |  | ok
tuning | D2 jev tuned vs default | n | 704 | 704 | 0 | ok
tuning | D2 jev tuned vs default | a_only_right | 59 | 59 | 0 | ok
tuning | D2 jev tuned vs default | b_only_right | 50 | 50 | 0 | ok
tuning | D2 jev tuned vs default | diff | 0.00314086 | 0.00314086 | 0 | ok
tuning | D2 jev tuned vs default | ci[lo] | -0.0434634 | -0.0434634 | 0 | ok
tuning | D2 jev tuned vs default | ci[hi] | 0.0466523 | 0.0466523 | 0 | ok
tuning | D2 jev tuned vs default | p | 0.44367 | 0.44367 | 0 | ok
tuning | D2 jev tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D2 jev tuned vs default | holm<0.05 | no | no |  | ok
tuning | D2 kimi-k3 tuned vs default | n | 700 | 700 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | a_only_right | 41 | 41 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | b_only_right | 42 | 42 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | diff | 0.00843254 | 0.00843254 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | ci[lo] | -0.0232952 | -0.0232952 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | ci[hi] | 0.0391938 | 0.0391938 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | p | 1 | 1 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D2 kimi-k3 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D2 llama-4-maverick tuned vs default | n | 693 | 693 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | a_only_right | 31 | 31 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | b_only_right | 32 | 32 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | diff | -0.000283447 | -0.000283447 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | ci[lo] | -0.0292317 | -0.0292317 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | ci[hi] | 0.0248481 | 0.0248481 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | p | 1 | 1 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D2 llama-4-maverick tuned vs default | holm<0.05 | no | no |  | ok
tuning | D2 mistral-large tuned vs default | n | 107 | 107 | 0 | ok
tuning | D2 mistral-large tuned vs default | a_only_right | 11 | 11 | 0 | ok
tuning | D2 mistral-large tuned vs default | b_only_right | 7 | 7 | 0 | ok
tuning | D2 mistral-large tuned vs default | diff | 0.0424603 | 0.0424603 | 0 | ok
tuning | D2 mistral-large tuned vs default | ci[lo] | -0.0455104 | -0.0455104 | 0 | ok
tuning | D2 mistral-large tuned vs default | ci[hi] | 0.11836 | 0.11836 | 0 | ok
tuning | D2 mistral-large tuned vs default | p | 0.480682 | 0.480682 | 0 | ok
tuning | D2 mistral-large tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D2 mistral-large tuned vs default | holm<0.05 | no | no |  | ok
tuning | D2 openai-decisions tuned vs default | n | 704 | 704 | 0 | ok
tuning | D2 openai-decisions tuned vs default | a_only_right | 46 | 46 | 0 | ok
tuning | D2 openai-decisions tuned vs default | b_only_right | 46 | 46 | 0 | ok
tuning | D2 openai-decisions tuned vs default | diff | 0.00771654 | 0.00771654 | 0 | ok
tuning | D2 openai-decisions tuned vs default | ci[lo] | -0.0263653 | -0.0263653 | 0 | ok
tuning | D2 openai-decisions tuned vs default | ci[hi] | 0.0386692 | 0.0386692 | 0 | ok
tuning | D2 openai-decisions tuned vs default | p | 1 | 1 | 0 | ok
tuning | D2 openai-decisions tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D2 openai-decisions tuned vs default | holm<0.05 | no | no |  | ok
tuning | D3 claude-opus-4.8 tuned vs default | n | 990 | 990 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | a_only_right | 57 | 57 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | b_only_right | 9 | 9 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | diff | 0.0860918 | 0.0860918 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | ci[lo] | 0.0420236 | 0.0420236 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | ci[hi] | 0.131539 | 0.131539 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | p | 1.18278e-09 | 1.18278e-09 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | p_holm | 1.53762e-08 | 1.53762e-08 | 0 | ok
tuning | D3 claude-opus-4.8 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 decision-1 tuned vs default | n | 1001 | 1001 | 0 | ok
tuning | D3 decision-1 tuned vs default | a_only_right | 14 | 14 | 0 | ok
tuning | D3 decision-1 tuned vs default | b_only_right | 39 | 39 | 0 | ok
tuning | D3 decision-1 tuned vs default | diff | -0.0364375 | -0.0364375 | 0 | ok
tuning | D3 decision-1 tuned vs default | ci[lo] | -0.0758082 | -0.0758082 | 0 | ok
tuning | D3 decision-1 tuned vs default | ci[hi] | -0.00202268 | -0.00202268 | 0 | ok
tuning | D3 decision-1 tuned vs default | p | 0.000802331 | 0.000802331 | 0 | ok
tuning | D3 decision-1 tuned vs default | p_holm | 0.00641865 | 0.00641865 | 0 | ok
tuning | D3 decision-1 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 deepseek-v4-flash tuned vs default | n | 1000 | 1000 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | a_only_right | 212 | 212 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | b_only_right | 4 | 4 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | diff | 0.13509 | 0.13509 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | ci[lo] | 0.0901337 | 0.0901337 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | ci[hi] | 0.181408 | 0.181408 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | p | 1.70694e-57 | 1.70694e-57 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | p_holm | 2.38972e-56 | 2.38972e-56 | 0 | ok
tuning | D3 deepseek-v4-flash tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 glm-5.3 tuned vs default | n | 1000 | 1000 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | a_only_right | 60 | 60 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | b_only_right | 11 | 11 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | diff | 0.0893282 | 0.0893282 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | ci[lo] | 0.0627903 | 0.0627903 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | ci[hi] | 0.115471 | 0.115471 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | p | 2.63333e-09 | 2.63333e-09 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | p_holm | 3.15999e-08 | 3.15999e-08 | 0 | ok
tuning | D3 glm-5.3 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 gpt-4o tuned vs default | n | 1000 | 1000 | 0 | ok
tuning | D3 gpt-4o tuned vs default | a_only_right | 36 | 36 | 0 | ok
tuning | D3 gpt-4o tuned vs default | b_only_right | 18 | 18 | 0 | ok
tuning | D3 gpt-4o tuned vs default | diff | -0.0063874 | -0.0063874 | 0 | ok
tuning | D3 gpt-4o tuned vs default | ci[lo] | -0.0435698 | -0.0435698 | 0 | ok
tuning | D3 gpt-4o tuned vs default | ci[hi] | 0.0264589 | 0.0264589 | 0 | ok
tuning | D3 gpt-4o tuned vs default | p | 0.0198343 | 0.0198343 | 0 | ok
tuning | D3 gpt-4o tuned vs default | p_holm | 0.13884 | 0.13884 | 0 | ok
tuning | D3 gpt-4o tuned vs default | holm<0.05 | no | no |  | ok
tuning | D3 gpt-6-luna tuned vs default | n | 1001 | 1001 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | a_only_right | 22 | 22 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | b_only_right | 19 | 19 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | diff | 0.00595238 | 0.00595238 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | ci[lo] | -0.0117332 | -0.0117332 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | ci[hi] | 0.0266258 | 0.0266258 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | p | 0.755229 | 0.755229 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D3 gpt-6-luna tuned vs default | holm<0.05 | no | no |  | ok
tuning | D3 gpt-oss-120b tuned vs default | n | 999 | 999 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | a_only_right | 20 | 20 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | b_only_right | 13 | 13 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | diff | -0.000573723 | -0.000573723 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | ci[lo] | -0.0197364 | -0.0197364 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | ci[hi] | 0.0212562 | 0.0212562 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | p | 0.296206 | 0.296206 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D3 gpt-oss-120b tuned vs default | holm<0.05 | no | no |  | ok
tuning | D3 hermes-4-405b tuned vs default | n | 1001 | 1001 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | a_only_right | 13 | 13 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | b_only_right | 17 | 17 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | diff | -3.70865e-05 | -3.70865e-05 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | ci[lo] | -0.01898 | -0.01898 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | ci[hi] | 0.0241278 | 0.0241278 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | p | 0.584665 | 0.584665 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D3 hermes-4-405b tuned vs default | holm<0.05 | no | no |  | ok
tuning | D3 jev tuned vs default | n | 1001 | 1001 | 0 | ok
tuning | D3 jev tuned vs default | a_only_right | 8 | 8 | 0 | ok
tuning | D3 jev tuned vs default | b_only_right | 31 | 31 | 0 | ok
tuning | D3 jev tuned vs default | diff | -0.0390521 | -0.0390521 | 0 | ok
tuning | D3 jev tuned vs default | ci[lo] | -0.0834128 | -0.0834128 | 0 | ok
tuning | D3 jev tuned vs default | ci[hi] | -0.0105673 | -0.0105673 | 0 | ok
tuning | D3 jev tuned vs default | p | 0.000294077 | 0.000294077 | 0 | ok
tuning | D3 jev tuned vs default | p_holm | 0.00277162 | 0.00277162 | 0 | ok
tuning | D3 jev tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 kimi-k3 tuned vs default | n | 1000 | 1000 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | a_only_right | 14 | 14 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | b_only_right | 15 | 15 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | diff | -0.0125095 | -0.0125095 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | ci[lo] | -0.0252339 | -0.0252339 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | ci[hi] | -0.000150127 | -0.000150127 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | p | 1 | 1 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D3 kimi-k3 tuned vs default | holm<0.05 | no | no |  | ok
tuning | D3 llama-4-maverick tuned vs default | n | 921 | 921 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | a_only_right | 66 | 66 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | b_only_right | 76 | 76 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | diff | -0.117854 | -0.117854 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | ci[lo] | -0.16288 | -0.16288 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | ci[hi] | -0.0751401 | -0.0751401 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | p | 0.450208 | 0.450208 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D3 llama-4-maverick tuned vs default | holm<0.05 | no | no |  | ok
tuning | D3 mistral-large tuned vs default | n | 149 | 149 | 0 | ok
tuning | D3 mistral-large tuned vs default | a_only_right | 4 | 4 | 0 | ok
tuning | D3 mistral-large tuned vs default | b_only_right | 3 | 3 | 0 | ok
tuning | D3 mistral-large tuned vs default | diff | 0.0225627 | 0.0225627 | 0 | ok
tuning | D3 mistral-large tuned vs default | ci[lo] | -0.047619 | -0.047619 | 0 | ok
tuning | D3 mistral-large tuned vs default | ci[hi] | 0.0967742 | 0.0967742 | 0 | ok
tuning | D3 mistral-large tuned vs default | p | 1 | 1 | 0 | ok
tuning | D3 mistral-large tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D3 mistral-large tuned vs default | holm<0.05 | no | no |  | ok
tuning | D3 openai-decisions tuned vs default | n | 1001 | 1001 | 0 | ok
tuning | D3 openai-decisions tuned vs default | a_only_right | 26 | 26 | 0 | ok
tuning | D3 openai-decisions tuned vs default | b_only_right | 1 | 1 | 0 | ok
tuning | D3 openai-decisions tuned vs default | diff | 0.0166889 | 0.0166889 | 0 | ok
tuning | D3 openai-decisions tuned vs default | ci[lo] | 0.00410931 | 0.00410931 | 0 | ok
tuning | D3 openai-decisions tuned vs default | ci[hi] | 0.0352771 | 0.0352771 | 0 | ok
tuning | D3 openai-decisions tuned vs default | p | 4.17233e-07 | 4.17233e-07 | 0 | ok
tuning | D3 openai-decisions tuned vs default | p_holm | 4.58956e-06 | 4.58956e-06 | 0 | ok
tuning | D3 openai-decisions tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 qwen3.5-397b tuned vs default | n | 1001 | 1001 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | a_only_right | 21 | 21 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | b_only_right | 3 | 3 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | diff | 0.012016 | 0.012016 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | ci[lo] | 0.00420626 | 0.00420626 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | ci[hi] | 0.0207806 | 0.0207806 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | p | 0.000277162 | 0.000277162 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | p_holm | 0.00277162 | 0.00277162 | 0 | ok
tuning | D3 qwen3.5-397b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D3 qwen3.5-9b tuned vs default | n | 1001 | 1001 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | a_only_right | 287 | 287 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | b_only_right | 2 | 2 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | diff | 0.190254 | 0.190254 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | ci[lo] | 0.157067 | 0.157067 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | ci[hi] | 0.224691 | 0.224691 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | p | 8.42631e-83 | 8.42631e-83 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | p_holm | 1.26395e-81 | 1.26395e-81 | 0 | ok
tuning | D3 qwen3.5-9b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 claude-opus-4.8 tuned vs default | n | 842 | 842 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | a_only_right | 146 | 146 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | b_only_right | 28 | 28 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | diff | 0.0926871 | 0.0926871 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | ci[lo] | 0.0578649 | 0.0578649 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | ci[hi] | 0.124557 | 0.124557 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | p | 1.84637e-20 | 1.84637e-20 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | p_holm | 2.21564e-19 | 2.21564e-19 | 0 | ok
tuning | D4 claude-opus-4.8 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 decision-1 tuned vs default | n | 844 | 844 | 0 | ok
tuning | D4 decision-1 tuned vs default | a_only_right | 153 | 153 | 0 | ok
tuning | D4 decision-1 tuned vs default | b_only_right | 47 | 47 | 0 | ok
tuning | D4 decision-1 tuned vs default | diff | 0.0757823 | 0.0757823 | 0 | ok
tuning | D4 decision-1 tuned vs default | ci[lo] | 0.0295639 | 0.0295639 | 0 | ok
tuning | D4 decision-1 tuned vs default | ci[hi] | 0.11574 | 0.11574 | 0 | ok
tuning | D4 decision-1 tuned vs default | p | 2.70872e-14 | 2.70872e-14 | 0 | ok
tuning | D4 decision-1 tuned vs default | p_holm | 2.16698e-13 | 2.16698e-13 | 0 | ok
tuning | D4 decision-1 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 deepseek-v4-flash tuned vs default | n | 844 | 844 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | a_only_right | 99 | 99 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | b_only_right | 76 | 76 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | diff | 0.0272418 | 0.0272418 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | ci[lo] | -0.012601 | -0.012601 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | ci[hi] | 0.0622941 | 0.0622941 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | p | 0.0960235 | 0.0960235 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | p_holm | 0.288071 | 0.288071 | 0 | ok
tuning | D4 deepseek-v4-flash tuned vs default | holm<0.05 | no | no |  | ok
tuning | D4 glm-5.3 tuned vs default | n | 837 | 837 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | a_only_right | 79 | 79 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | b_only_right | 15 | 15 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | diff | 0.0501625 | 0.0501625 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | ci[lo] | 0.0219011 | 0.0219011 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | ci[hi] | 0.0807603 | 0.0807603 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | p | 1.15054e-11 | 1.15054e-11 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | p_holm | 6.90326e-11 | 6.90326e-11 | 0 | ok
tuning | D4 glm-5.3 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 gpt-4o tuned vs default | n | 844 | 844 | 0 | ok
tuning | D4 gpt-4o tuned vs default | a_only_right | 73 | 73 | 0 | ok
tuning | D4 gpt-4o tuned vs default | b_only_right | 92 | 92 | 0 | ok
tuning | D4 gpt-4o tuned vs default | diff | -0.01094 | -0.01094 | 0 | ok
tuning | D4 gpt-4o tuned vs default | ci[lo] | -0.0309336 | -0.0309336 | 0 | ok
tuning | D4 gpt-4o tuned vs default | ci[hi] | 0.0114026 | 0.0114026 | 0 | ok
tuning | D4 gpt-4o tuned vs default | p | 0.160922 | 0.160922 | 0 | ok
tuning | D4 gpt-4o tuned vs default | p_holm | 0.321844 | 0.321844 | 0 | ok
tuning | D4 gpt-4o tuned vs default | holm<0.05 | no | no |  | ok
tuning | D4 gpt-6-luna tuned vs default | n | 844 | 844 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | a_only_right | 257 | 257 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | b_only_right | 98 | 98 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | diff | 0.0930921 | 0.0930921 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | ci[lo] | 0.0512282 | 0.0512282 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | ci[hi] | 0.127449 | 0.127449 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | p | 1.42497e-17 | 1.42497e-17 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | p_holm | 1.56746e-16 | 1.56746e-16 | 0 | ok
tuning | D4 gpt-6-luna tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 gpt-6-sol tuned vs default | n | 835 | 835 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | a_only_right | 228 | 228 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | b_only_right | 34 | 34 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | diff | 0.155448 | 0.155448 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | ci[lo] | 0.111196 | 0.111196 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | ci[hi] | 0.196358 | 0.196358 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | p | 1.90684e-36 | 1.90684e-36 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | p_holm | 3.05094e-35 | 3.05094e-35 | 0 | ok
tuning | D4 gpt-6-sol tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 gpt-oss-120b tuned vs default | n | 844 | 844 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | a_only_right | 199 | 199 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | b_only_right | 72 | 72 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | diff | 0.0758751 | 0.0758751 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | ci[lo] | 0.029627 | 0.029627 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | ci[hi] | 0.116973 | 0.116973 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | p | 6.12301e-15 | 6.12301e-15 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | p_holm | 5.51071e-14 | 5.51071e-14 | 0 | ok
tuning | D4 gpt-oss-120b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 hermes-4-405b tuned vs default | n | 838 | 838 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | a_only_right | 284 | 284 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | b_only_right | 92 | 92 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | diff | 0.115 | 0.115 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | ci[lo] | 0.0610431 | 0.0610431 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | ci[hi] | 0.159609 | 0.159609 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | p | 6.62104e-24 | 6.62104e-24 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | p_holm | 9.26946e-23 | 9.26946e-23 | 0 | ok
tuning | D4 hermes-4-405b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 jev tuned vs default | n | 844 | 844 | 0 | ok
tuning | D4 jev tuned vs default | a_only_right | 89 | 89 | 0 | ok
tuning | D4 jev tuned vs default | b_only_right | 18 | 18 | 0 | ok
tuning | D4 jev tuned vs default | diff | 0.055838 | 0.055838 | 0 | ok
tuning | D4 jev tuned vs default | ci[lo] | 0.0301552 | 0.0301552 | 0 | ok
tuning | D4 jev tuned vs default | ci[hi] | 0.0813628 | 0.0813628 | 0 | ok
tuning | D4 jev tuned vs default | p | 1.78099e-12 | 1.78099e-12 | 0 | ok
tuning | D4 jev tuned vs default | p_holm | 1.24669e-11 | 1.24669e-11 | 0 | ok
tuning | D4 jev tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 kimi-k3 tuned vs default | n | 844 | 844 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | a_only_right | 62 | 62 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | b_only_right | 27 | 27 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | diff | 0.01282 | 0.01282 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | ci[lo] | -0.015134 | -0.015134 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | ci[hi] | 0.0410013 | 0.0410013 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | p | 0.000265585 | 0.000265585 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | p_holm | 0.00106234 | 0.00106234 | 0 | ok
tuning | D4 kimi-k3 tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 llama-4-maverick tuned vs default | n | 829 | 829 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | a_only_right | 146 | 146 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | b_only_right | 54 | 54 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | diff | 0.0536306 | 0.0536306 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | ci[lo] | 0.0141057 | 0.0141057 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | ci[hi] | 0.0977208 | 0.0977208 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | p | 5.67428e-11 | 5.67428e-11 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | p_holm | 2.83714e-10 | 2.83714e-10 | 0 | ok
tuning | D4 llama-4-maverick tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 mistral-large tuned vs default | n | 125 | 125 | 0 | ok
tuning | D4 mistral-large tuned vs default | a_only_right | 6 | 6 | 0 | ok
tuning | D4 mistral-large tuned vs default | b_only_right | 5 | 5 | 0 | ok
tuning | D4 mistral-large tuned vs default | diff | -0.0152057 | -0.0152057 | 0 | ok
tuning | D4 mistral-large tuned vs default | ci[lo] | -0.0728099 | -0.0728099 | 0 | ok
tuning | D4 mistral-large tuned vs default | ci[hi] | 0.0488596 | 0.0488596 | 0 | ok
tuning | D4 mistral-large tuned vs default | p | 1 | 1 | 0 | ok
tuning | D4 mistral-large tuned vs default | p_holm | 1 | 1 | 0 | ok
tuning | D4 mistral-large tuned vs default | holm<0.05 | no | no |  | ok
tuning | D4 openai-decisions tuned vs default | n | 844 | 844 | 0 | ok
tuning | D4 openai-decisions tuned vs default | a_only_right | 311 | 311 | 0 | ok
tuning | D4 openai-decisions tuned vs default | b_only_right | 89 | 89 | 0 | ok
tuning | D4 openai-decisions tuned vs default | diff | 0.150365 | 0.150365 | 0 | ok
tuning | D4 openai-decisions tuned vs default | ci[lo] | 0.0899674 | 0.0899674 | 0 | ok
tuning | D4 openai-decisions tuned vs default | ci[hi] | 0.211185 | 0.211185 | 0 | ok
tuning | D4 openai-decisions tuned vs default | p | 6.22504e-30 | 6.22504e-30 | 0 | ok
tuning | D4 openai-decisions tuned vs default | p_holm | 9.33756e-29 | 9.33756e-29 | 0 | ok
tuning | D4 openai-decisions tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 qwen3.5-397b tuned vs default | n | 815 | 815 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | a_only_right | 150 | 150 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | b_only_right | 38 | 38 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | diff | 0.0792552 | 0.0792552 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | ci[lo] | 0.0300126 | 0.0300126 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | ci[hi] | 0.123719 | 0.123719 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | p | 6.12346e-17 | 6.12346e-17 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | p_holm | 6.12346e-16 | 6.12346e-16 | 0 | ok
tuning | D4 qwen3.5-397b tuned vs default | holm<0.05 | yes | yes |  | ok
tuning | D4 qwen3.5-9b tuned vs default | n | 844 | 844 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | a_only_right | 281 | 281 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | b_only_right | 97 | 97 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | diff | 0.0904886 | 0.0904886 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | ci[lo] | 0.0399929 | 0.0399929 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | ci[hi] | 0.134188 | 0.134188 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | p | 7.13249e-22 | 7.13249e-22 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | p_holm | 9.27223e-21 | 9.27223e-21 | 0 | ok
tuning | D4 qwen3.5-9b tuned vs default | holm<0.05 | yes | yes |  | ok
macro_pairs | decision-1 vs qwen3.5-9b | n | 3055 | 3055 | 0 | ok
macro_pairs | decision-1 vs qwen3.5-9b | tasks | 23 | 23 | 0 | ok
macro_pairs | decision-1 vs qwen3.5-9b | diff | -0.000113089 | -0.000113089 | 2.776e-15 | ok
macro_pairs | decision-1 vs qwen3.5-9b | ci[lo] | -0.027225 | -0.027225 | 3.123e-15 | ok
macro_pairs | decision-1 vs qwen3.5-9b | ci[hi] | 0.0214077 | 0.0214077 | 1.631e-14 | ok
macro_pairs | decision-1 vs qwen3.5-9b | non_inferior | yes | yes |  | ok
macro_pairs | decision-1 vs qwen3.5-9b | equivalent | yes | yes |  | ok
macro_pairs | openai-decisions vs gpt-6-luna | n | 3066 | 3066 | 0 | ok
macro_pairs | openai-decisions vs gpt-6-luna | tasks | 23 | 23 | 0 | ok
macro_pairs | openai-decisions vs gpt-6-luna | diff | 0.0205124 | 0.0205124 | 5.551e-15 | ok
macro_pairs | openai-decisions vs gpt-6-luna | ci[lo] | -0.000256364 | -0.000256364 | 5.416e-15 | ok
macro_pairs | openai-decisions vs gpt-6-luna | ci[hi] | 0.0425444 | 0.0425444 | 2.776e-15 | ok
macro_pairs | openai-decisions vs gpt-6-luna | non_inferior | yes | yes |  | ok
macro_pairs | openai-decisions vs gpt-6-luna | equivalent | no | no |  | ok
latency | claude-opus-4.8 | n | 199 | 199 | 0 | ok
latency | claude-opus-4.8 | p50 | 0.7952 | 0.7952 | 0 | ok
latency | claude-opus-4.8 | p95 | 3.33204 | 3.33204 | 0 | ok
latency | claude-opus-4.8 | mean | 1.20487 | 1.20487 | 0 | ok
latency | claude-opus-4.8 | p50 D1 | 1.4103 | 1.4103 | 0 | ok
latency | claude-opus-4.8 | p50 D2 | 0.7828 | 0.7828 | 0 | ok
latency | claude-opus-4.8 | p50 D3 | 0.703 | 0.703 | 0 | ok
latency | claude-opus-4.8 | p50 D4 | 0.75305 | 0.75305 | 0 | ok
latency | decision-1 | n | 200 | 200 | 0 | ok
latency | decision-1 | p50 | 0.35975 | 0.35975 | 0 | ok
latency | decision-1 | p95 | 0.452655 | 0.452655 | 0 | ok
latency | decision-1 | mean | 0.435598 | 0.435598 | 5.551e-17 | ok
latency | decision-1 | p50 D1 | 0.36415 | 0.36415 | 0 | ok
latency | decision-1 | p50 D2 | 0.3543 | 0.3543 | 0 | ok
latency | decision-1 | p50 D3 | 0.3561 | 0.3561 | 0 | ok
latency | decision-1 | p50 D4 | 0.36255 | 0.36255 | 0 | ok
latency | deepseek-v4-flash | n | 200 | 200 | 0 | ok
latency | deepseek-v4-flash | p50 | 0.83505 | 0.83505 | 0 | ok
latency | deepseek-v4-flash | p95 | 1.70237 | 1.70237 | 0 | ok
latency | deepseek-v4-flash | mean | 0.931922 | 0.931922 | 0 | ok
latency | deepseek-v4-flash | p50 D1 | 0.7928 | 0.7928 | 0 | ok
latency | deepseek-v4-flash | p50 D2 | 0.84565 | 0.84565 | 0 | ok
latency | deepseek-v4-flash | p50 D3 | 0.8279 | 0.8279 | 0 | ok
latency | deepseek-v4-flash | p50 D4 | 0.8206 | 0.8206 | 0 | ok
latency | glm-5.3 | n | 200 | 200 | 0 | ok
latency | glm-5.3 | p50 | 0.67805 | 0.67805 | 0 | ok
latency | glm-5.3 | p95 | 2.251 | 2.251 | 0 | ok
latency | glm-5.3 | mean | 1.02334 | 1.02334 | 2.22e-16 | ok
latency | glm-5.3 | p50 D1 | 0.75395 | 0.75395 | 0 | ok
latency | glm-5.3 | p50 D2 | 0.69245 | 0.69245 | 0 | ok
latency | glm-5.3 | p50 D3 | 0.54145 | 0.54145 | 0 | ok
latency | glm-5.3 | p50 D4 | 0.7865 | 0.7865 | 0 | ok
latency | gpt-4o | n | 200 | 200 | 0 | ok
latency | gpt-4o | p50 | 0.62265 | 0.62265 | 0 | ok
latency | gpt-4o | p95 | 0.860105 | 0.860105 | 0 | ok
latency | gpt-4o | mean | 0.671042 | 0.671042 | 0 | ok
latency | gpt-4o | p50 D1 | 0.5692 | 0.5692 | 0 | ok
latency | gpt-4o | p50 D2 | 0.69565 | 0.69565 | 0 | ok
latency | gpt-4o | p50 D3 | 0.60175 | 0.60175 | 0 | ok
latency | gpt-4o | p50 D4 | 0.633 | 0.633 | 0 | ok
latency | gpt-6-luna | n | 200 | 200 | 0 | ok
latency | gpt-6-luna | p50 | 0.6507 | 0.6507 | 0 | ok
latency | gpt-6-luna | p95 | 0.91192 | 0.91192 | 0 | ok
latency | gpt-6-luna | mean | 0.684946 | 0.684946 | 0 | ok
latency | gpt-6-luna | p50 D1 | 0.6886 | 0.6886 | 0 | ok
latency | gpt-6-luna | p50 D2 | 0.6486 | 0.6486 | 0 | ok
latency | gpt-6-luna | p50 D3 | 0.62955 | 0.62955 | 0 | ok
latency | gpt-6-luna | p50 D4 | 0.6654 | 0.6654 | 0 | ok
latency | gpt-6-sol | n | 180 | 180 | 0 | ok
latency | gpt-6-sol | p50 | 1.0017 | 1.0017 | 0 | ok
latency | gpt-6-sol | p95 | 2.47001 | 2.47001 | 0 | ok
latency | gpt-6-sol | mean | 1.34638 | 1.34637 | 2.22e-16 | ok
latency | gpt-6-sol | p50 D1 | 0.9462 | 0.9462 | 0 | ok
latency | gpt-6-sol | p50 D2 | 0.9798 | 0.9798 | 0 | ok
latency | gpt-6-sol | p50 D3 | 1.01285 | 1.01285 | 0 | ok
latency | gpt-6-sol | p50 D4 | 1.5158 | 1.5158 | 0 | ok
latency | gpt-oss-120b | n | 200 | 200 | 0 | ok
latency | gpt-oss-120b | p50 | 0.48435 | 0.48435 | 0 | ok
latency | gpt-oss-120b | p95 | 0.8396 | 0.8396 | 0 | ok
latency | gpt-oss-120b | mean | 0.52239 | 0.52239 | 0 | ok
latency | gpt-oss-120b | p50 D1 | 0.49605 | 0.49605 | 0 | ok
latency | gpt-oss-120b | p50 D2 | 0.51175 | 0.51175 | 0 | ok
latency | gpt-oss-120b | p50 D3 | 0.40745 | 0.40745 | 0 | ok
latency | gpt-oss-120b | p50 D4 | 0.49645 | 0.49645 | 0 | ok
latency | hermes-4-405b | n | 200 | 200 | 0 | ok
latency | hermes-4-405b | p50 | 0.68245 | 0.68245 | 0 | ok
latency | hermes-4-405b | p95 | 11.1886 | 11.1886 | 0 | ok
latency | hermes-4-405b | mean | 2.89777 | 2.89777 | 4.441e-16 | ok
latency | hermes-4-405b | p50 D1 | 0.6054 | 0.6054 | 0 | ok
latency | hermes-4-405b | p50 D2 | 0.7673 | 0.7673 | 0 | ok
latency | hermes-4-405b | p50 D3 | 0.38835 | 0.38835 | 0 | ok
latency | hermes-4-405b | p50 D4 | 8.55605 | 8.55605 | 0 | ok
latency | jev | n | 200 | 200 | 0 | ok
latency | jev | p50 | 0.2538 | 0.2538 | 0 | ok
latency | jev | p95 | 0.324135 | 0.324135 | 0 | ok
latency | jev | mean | 0.270605 | 0.270604 | 5.551e-17 | ok
latency | jev | p50 D1 | 0.25995 | 0.25995 | 0 | ok
latency | jev | p50 D2 | 0.2437 | 0.2437 | 0 | ok
latency | jev | p50 D3 | 0.2558 | 0.2558 | 0 | ok
latency | jev | p50 D4 | 0.2532 | 0.2532 | 0 | ok
latency | kimi-k3 | n | 200 | 200 | 0 | ok
latency | kimi-k3 | p50 | 0.93115 | 0.93115 | 0 | ok
latency | kimi-k3 | p95 | 2.98475 | 2.98475 | 0 | ok
latency | kimi-k3 | mean | 1.22487 | 1.22487 | 2.22e-16 | ok
latency | kimi-k3 | p50 D1 | 0.85935 | 0.85935 | 0 | ok
latency | kimi-k3 | p50 D2 | 1.764 | 1.764 | 0 | ok
latency | kimi-k3 | p50 D3 | 0.74745 | 0.74745 | 0 | ok
latency | kimi-k3 | p50 D4 | 0.81355 | 0.81355 | 0 | ok
latency | llama-4-maverick | n | 189 | 189 | 0 | ok
latency | llama-4-maverick | p50 | 0.7005 | 0.7005 | 0 | ok
latency | llama-4-maverick | p95 | 3.77634 | 3.77634 | 0 | ok
latency | llama-4-maverick | mean | 1.21184 | 1.21184 | 2.22e-16 | ok
latency | llama-4-maverick | p50 D1 | 1.90955 | 1.90955 | 0 | ok
latency | llama-4-maverick | p50 D2 | 0.6815 | 0.6815 | 0 | ok
latency | llama-4-maverick | p50 D3 | 0.59865 | 0.59865 | 0 | ok
latency | llama-4-maverick | p50 D4 | 0.66585 | 0.66585 | 0 | ok
latency | mistral-large | n | 200 | 200 | 0 | ok
latency | mistral-large | p50 | 0.65765 | 0.65765 | 0 | ok
latency | mistral-large | p95 | 1.35075 | 1.35075 | 0 | ok
latency | mistral-large | mean | 0.76884 | 0.76884 | 0 | ok
latency | mistral-large | p50 D1 | 0.6767 | 0.6767 | 0 | ok
latency | mistral-large | p50 D2 | 0.6361 | 0.6361 | 0 | ok
latency | mistral-large | p50 D3 | 0.6645 | 0.6645 | 0 | ok
latency | mistral-large | p50 D4 | 0.6374 | 0.6374 | 0 | ok
latency | openai-decisions | n | 200 | 200 | 0 | ok
latency | openai-decisions | p50 | 0.2683 | 0.2683 | 0 | ok
latency | openai-decisions | p95 | 0.4329 | 0.4329 | 0 | ok
latency | openai-decisions | mean | 0.292823 | 0.292823 | 0 | ok
latency | openai-decisions | p50 D1 | 0.2719 | 0.2719 | 0 | ok
latency | openai-decisions | p50 D2 | 0.2613 | 0.2613 | 0 | ok
latency | openai-decisions | p50 D3 | 0.2769 | 0.2769 | 0 | ok
latency | openai-decisions | p50 D4 | 0.2671 | 0.2671 | 0 | ok
latency | qwen3.5-397b | n | 198 | 198 | 0 | ok
latency | qwen3.5-397b | p50 | 0.93475 | 0.93475 | 0 | ok
latency | qwen3.5-397b | p95 | 12.6512 | 12.6512 | 0 | ok
latency | qwen3.5-397b | mean | 3.26296 | 3.26296 | 4.441e-16 | ok
latency | qwen3.5-397b | p50 D1 | 0.7942 | 0.7942 | 0 | ok
latency | qwen3.5-397b | p50 D2 | 0.76445 | 0.76445 | 0 | ok
latency | qwen3.5-397b | p50 D3 | 0.731 | 0.731 | 0 | ok
latency | qwen3.5-397b | p50 D4 | 7.4062 | 7.4062 | 0 | ok
latency | qwen3.5-9b | n | 199 | 199 | 0 | ok
latency | qwen3.5-9b | p50 | 0.4694 | 0.4694 | 0 | ok
latency | qwen3.5-9b | p95 | 6.26502 | 6.26502 | 0 | ok
latency | qwen3.5-9b | mean | 1.8504 | 1.8504 | 2.22e-16 | ok
latency | qwen3.5-9b | p50 D1 | 4.1727 | 4.1727 | 0 | ok
latency | qwen3.5-9b | p50 D2 | 0.447 | 0.447 | 0 | ok
latency | qwen3.5-9b | p50 D3 | 0.42505 | 0.42505 | 0 | ok
latency | qwen3.5-9b | p50 D4 | 0.40205 | 0.40205 | 0 | ok
verdicts | H1 D1 | supported | yes | yes |  | ok
verdicts | H1 D3 | supported | yes | yes |  | ok
verdicts | H2 D2 | supported | no | no |  | ok
verdicts | H3 D4 | supported | yes | yes |  | ok
verdicts | H4 | supported | no | no |  | ok
verdicts | H5 decision-1 vs qwen3.5-9b | supported | yes | yes |  | ok
verdicts | H5 openai-decisions vs gpt-6-luna | supported | yes | yes |  | ok
verdicts | H6 | supported | yes | yes |  | ok
verdicts | H7 | supported | yes | yes |  | ok
utility | claude-opus-4.8 | doomed_runs | 275 | 275 | 0 | ok
utility | claude-opus-4.8 | solved_runs | 147 | 147 | 0 | ok
utility | claude-opus-4.8 | successes_killed | 71 | 71 | 0 | ok
utility | claude-opus-4.8 | decision_cost_usd | 4.69519 | 4.6952 | 5.329e-15 | ok
utility | claude-opus-4.8 | saved.seconds | 12067.8 | 12067.8 | 5.457e-12 | ok
utility | claude-opus-4.8 | saved.steps | 1264 | 1264 | 0 | ok
utility | claude-opus-4.8 | saved.tokens | 5.45206e+06 | 5.45206e+06 | 0 | ok
utility | claude-opus-4.8 | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | claude-opus-4.8 | ceiling.steps | 2210 | 2210 | 0 | ok
utility | claude-opus-4.8 | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | claude-opus-4.8 | lift | 0.0889525 | 0.0889525 | 0 | ok
utility | claude-opus-4.8 | confirm.successes_killed | 18 | 18 | 0 | ok
utility | claude-opus-4.8 | confirm.decision_cost_usd | 5.74322 | 5.74322 | 0 | ok
utility | claude-opus-4.8 | confirm.saved.seconds | 2821.07 | 2821.07 | 0 | ok
utility | claude-opus-4.8 | confirm.saved.steps | 294 | 294 | 0 | ok
utility | claude-opus-4.8 | confirm.saved.tokens | 1.21719e+06 | 1.21719e+06 | 0 | ok
utility | decision-1 | doomed_runs | 275 | 275 | 0 | ok
utility | decision-1 | solved_runs | 147 | 147 | 0 | ok
utility | decision-1 | successes_killed | 98 | 98 | 0 | ok
utility | decision-1 | decision_cost_usd | 0.0295874 | 0.0295874 | 3.123e-17 | ok
utility | decision-1 | saved.seconds | 14764.5 | 14764.5 | 1.819e-12 | ok
utility | decision-1 | saved.steps | 1572 | 1572 | 0 | ok
utility | decision-1 | saved.tokens | 6.7304e+06 | 6.7304e+06 | 0 | ok
utility | decision-1 | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | decision-1 | ceiling.steps | 2210 | 2210 | 0 | ok
utility | decision-1 | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | decision-1 | lift | 0.0446456 | 0.0446456 | 0 | ok
utility | decision-1 | confirm.successes_killed | 36 | 36 | 0 | ok
utility | decision-1 | confirm.decision_cost_usd | 0.0424704 | 0.0424704 | 1.388e-17 | ok
utility | decision-1 | confirm.saved.seconds | 5288.41 | 5288.41 | 0 | ok
utility | decision-1 | confirm.saved.steps | 567 | 567 | 0 | ok
utility | decision-1 | confirm.saved.tokens | 2.44646e+06 | 2.44646e+06 | 0 | ok
utility | deepseek-v4-flash | doomed_runs | 275 | 275 | 0 | ok
utility | deepseek-v4-flash | solved_runs | 147 | 147 | 0 | ok
utility | deepseek-v4-flash | successes_killed | 56 | 56 | 0 | ok
utility | deepseek-v4-flash | decision_cost_usd | 0.0357143 | 0.0357143 | 3.469e-17 | ok
utility | deepseek-v4-flash | saved.seconds | 14684.7 | 14684.7 | 1.819e-12 | ok
utility | deepseek-v4-flash | saved.steps | 1523 | 1523 | 0 | ok
utility | deepseek-v4-flash | saved.tokens | 6.5803e+06 | 6.5803e+06 | 0 | ok
utility | deepseek-v4-flash | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | deepseek-v4-flash | ceiling.steps | 2210 | 2210 | 0 | ok
utility | deepseek-v4-flash | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | deepseek-v4-flash | lift | 0.308188 | 0.308188 | 0 | ok
utility | deepseek-v4-flash | confirm.successes_killed | 16 | 16 | 0 | ok
utility | deepseek-v4-flash | confirm.decision_cost_usd | 0.0444538 | 0.0444538 | 2.082e-17 | ok
utility | deepseek-v4-flash | confirm.saved.seconds | 4312.18 | 4312.18 | 9.095e-13 | ok
utility | deepseek-v4-flash | confirm.saved.steps | 432 | 432 | 0 | ok
utility | deepseek-v4-flash | confirm.saved.tokens | 1.84844e+06 | 1.84844e+06 | 0 | ok
utility | glm-5.3 | doomed_runs | 275 | 275 | 0 | ok
utility | glm-5.3 | solved_runs | 147 | 147 | 0 | ok
utility | glm-5.3 | successes_killed | 11 | 11 | 0 | ok
utility | glm-5.3 | decision_cost_usd | 0.541946 | 0.541946 | 9.992e-16 | ok
utility | glm-5.3 | saved.seconds | 4587.57 | 4587.57 | 0 | ok
utility | glm-5.3 | saved.steps | 450 | 450 | 0 | ok
utility | glm-5.3 | saved.tokens | 1.90788e+06 | 1.90788e+06 | 0 | ok
utility | glm-5.3 | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | glm-5.3 | ceiling.steps | 2210 | 2210 | 0 | ok
utility | glm-5.3 | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | glm-5.3 | lift | 0.12879 | 0.12879 | 0 | ok
utility | glm-5.3 | confirm.successes_killed | 1 | 1 | 0 | ok
utility | glm-5.3 | confirm.decision_cost_usd | 0.556787 | 0.556787 | 8.882e-16 | ok
utility | glm-5.3 | confirm.saved.seconds | 695.793 | 695.793 | 0 | ok
utility | glm-5.3 | confirm.saved.steps | 66 | 66 | 0 | ok
utility | glm-5.3 | confirm.saved.tokens | 289688 | 289688 | 0 | ok
utility | gpt-4o | doomed_runs | 275 | 275 | 0 | ok
utility | gpt-4o | solved_runs | 147 | 147 | 0 | ok
utility | gpt-4o | successes_killed | 42 | 42 | 0 | ok
utility | gpt-4o | decision_cost_usd | 1.59895 | 1.59895 | 1.11e-15 | ok
utility | gpt-4o | saved.seconds | 9185.67 | 9185.67 | 3.638e-12 | ok
utility | gpt-4o | saved.steps | 1065 | 1065 | 0 | ok
utility | gpt-4o | saved.tokens | 4.60624e+06 | 4.60624e+06 | 0 | ok
utility | gpt-4o | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | gpt-4o | ceiling.steps | 2210 | 2210 | 0 | ok
utility | gpt-4o | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | gpt-4o | lift | 0.196186 | 0.196186 | 0 | ok
utility | gpt-4o | confirm.successes_killed | 8 | 8 | 0 | ok
utility | gpt-4o | confirm.decision_cost_usd | 1.90082 | 1.90082 | 2.22e-16 | ok
utility | gpt-4o | confirm.saved.seconds | 2001.16 | 2001.16 | 2.274e-13 | ok
utility | gpt-4o | confirm.saved.steps | 224 | 224 | 0 | ok
utility | gpt-4o | confirm.saved.tokens | 956463 | 956463 | 0 | ok
utility | gpt-6-luna | doomed_runs | 275 | 275 | 0 | ok
utility | gpt-6-luna | solved_runs | 147 | 147 | 0 | ok
utility | gpt-6-luna | successes_killed | 85 | 85 | 0 | ok
utility | gpt-6-luna | decision_cost_usd | 0.0615089 | 0.0615089 | 1.388e-17 | ok
utility | gpt-6-luna | saved.seconds | 15674.9 | 15674.9 | 5.457e-12 | ok
utility | gpt-6-luna | saved.steps | 1585 | 1585 | 0 | ok
utility | gpt-6-luna | saved.tokens | 6.97255e+06 | 6.97255e+06 | 0 | ok
utility | gpt-6-luna | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | gpt-6-luna | ceiling.steps | 2210 | 2210 | 0 | ok
utility | gpt-6-luna | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | gpt-6-luna | lift | 0.138963 | 0.138963 | 0 | ok
utility | gpt-6-luna | confirm.successes_killed | 25 | 25 | 0 | ok
utility | gpt-6-luna | confirm.decision_cost_usd | 0.0819812 | 0.0819812 | 1.11e-16 | ok
utility | gpt-6-luna | confirm.saved.seconds | 5371.05 | 5371.05 | 0 | ok
utility | gpt-6-luna | confirm.saved.steps | 500 | 500 | 0 | ok
utility | gpt-6-luna | confirm.saved.tokens | 2.19202e+06 | 2.19202e+06 | 0 | ok
utility | gpt-6-sol | doomed_runs | 275 | 275 | 0 | ok
utility | gpt-6-sol | solved_runs | 147 | 147 | 0 | ok
utility | gpt-6-sol | successes_killed | 31 | 31 | 0 | ok
utility | gpt-6-sol | decision_cost_usd | 1.39874 | 1.39874 | 2.442e-15 | ok
utility | gpt-6-sol | saved.seconds | 12944.5 | 12944.5 | 5.457e-12 | ok
utility | gpt-6-sol | saved.steps | 1262 | 1262 | 0 | ok
utility | gpt-6-sol | saved.tokens | 5.4781e+06 | 5.4781e+06 | 0 | ok
utility | gpt-6-sol | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | gpt-6-sol | ceiling.steps | 2210 | 2210 | 0 | ok
utility | gpt-6-sol | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | gpt-6-sol | lift | 0.360156 | 0.360156 | 0 | ok
utility | gpt-6-sol | confirm.successes_killed | 5 | 5 | 0 | ok
utility | gpt-6-sol | confirm.decision_cost_usd | 1.6392 | 1.6392 | 1.332e-15 | ok
utility | gpt-6-sol | confirm.saved.seconds | 3685.14 | 3685.15 | 1.364e-12 | ok
utility | gpt-6-sol | confirm.saved.steps | 362 | 362 | 0 | ok
utility | gpt-6-sol | confirm.saved.tokens | 1.55673e+06 | 1.55673e+06 | 0 | ok
utility | gpt-oss-120b | doomed_runs | 275 | 275 | 0 | ok
utility | gpt-oss-120b | solved_runs | 147 | 147 | 0 | ok
utility | gpt-oss-120b | successes_killed | 66 | 66 | 0 | ok
utility | gpt-oss-120b | decision_cost_usd | 0.056166 | 0.056166 | 4.163e-17 | ok
utility | gpt-oss-120b | saved.seconds | 11246.5 | 11246.5 | 1.819e-12 | ok
utility | gpt-oss-120b | saved.steps | 1149 | 1149 | 0 | ok
utility | gpt-oss-120b | saved.tokens | 5.04344e+06 | 5.04344e+06 | 0 | ok
utility | gpt-oss-120b | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | gpt-oss-120b | ceiling.steps | 2210 | 2210 | 0 | ok
utility | gpt-oss-120b | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | gpt-oss-120b | lift | 0.0709299 | 0.0709299 | 0 | ok
utility | gpt-oss-120b | confirm.successes_killed | 14 | 14 | 0 | ok
utility | gpt-oss-120b | confirm.decision_cost_usd | 0.068131 | 0.068131 | 1.388e-17 | ok
utility | gpt-oss-120b | confirm.saved.seconds | 3275.29 | 3275.29 | 1.364e-12 | ok
utility | gpt-oss-120b | confirm.saved.steps | 295 | 295 | 0 | ok
utility | gpt-oss-120b | confirm.saved.tokens | 1.35719e+06 | 1.35719e+06 | 0 | ok
utility | hermes-4-405b | doomed_runs | 275 | 275 | 0 | ok
utility | hermes-4-405b | solved_runs | 147 | 147 | 0 | ok
utility | hermes-4-405b | successes_killed | 79 | 79 | 0 | ok
utility | hermes-4-405b | decision_cost_usd | 1.38566 | 1.38566 | 6.661e-16 | ok
utility | hermes-4-405b | saved.seconds | 14428.9 | 14428.9 | 3.638e-12 | ok
utility | hermes-4-405b | saved.steps | 1543 | 1543 | 0 | ok
utility | hermes-4-405b | saved.tokens | 6.69816e+06 | 6.69816e+06 | 0 | ok
utility | hermes-4-405b | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | hermes-4-405b | ceiling.steps | 2210 | 2210 | 0 | ok
utility | hermes-4-405b | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | hermes-4-405b | lift | 0.160775 | 0.160775 | 0 | ok
utility | hermes-4-405b | confirm.successes_killed | 27 | 27 | 0 | ok
utility | hermes-4-405b | confirm.decision_cost_usd | 1.87244 | 1.87244 | 1.554e-15 | ok
utility | hermes-4-405b | confirm.saved.seconds | 4286.58 | 4286.58 | 1.819e-12 | ok
utility | hermes-4-405b | confirm.saved.steps | 458 | 458 | 0 | ok
utility | hermes-4-405b | confirm.saved.tokens | 2.02382e+06 | 2.02382e+06 | 0 | ok
utility | jev | doomed_runs | 275 | 275 | 0 | ok
utility | jev | solved_runs | 147 | 147 | 0 | ok
utility | jev | successes_killed | 18 | 18 | 0 | ok
utility | jev | decision_cost_usd | 0.0445892 | 0.0445892 | 6.245e-17 | ok
utility | jev | saved.seconds | 4398.79 | 4398.79 | 2.728e-12 | ok
utility | jev | saved.steps | 549 | 549 | 0 | ok
utility | jev | saved.tokens | 2.12842e+06 | 2.12842e+06 | 0 | ok
utility | jev | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | jev | ceiling.steps | 2210 | 2210 | 0 | ok
utility | jev | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | jev | lift | 0.125967 | 0.125967 | 0 | ok
utility | jev | confirm.successes_killed | 7 | 7 | 0 | ok
utility | jev | confirm.decision_cost_usd | 0.0484523 | 0.0484523 | 6.245e-17 | ok
utility | jev | confirm.saved.seconds | 766.579 | 766.579 | 0 | ok
utility | jev | confirm.saved.steps | 84 | 84 | 0 | ok
utility | jev | confirm.saved.tokens | 339664 | 339664 | 0 | ok
utility | kimi-k3 | doomed_runs | 275 | 275 | 0 | ok
utility | kimi-k3 | solved_runs | 147 | 147 | 0 | ok
utility | kimi-k3 | successes_killed | 28 | 28 | 0 | ok
utility | kimi-k3 | decision_cost_usd | 2.44795 | 2.44795 | 4.441e-16 | ok
utility | kimi-k3 | saved.seconds | 3450.71 | 3450.71 | 0 | ok
utility | kimi-k3 | saved.steps | 389 | 389 | 0 | ok
utility | kimi-k3 | saved.tokens | 1.52786e+06 | 1.52786e+06 | 0 | ok
utility | kimi-k3 | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | kimi-k3 | ceiling.steps | 2210 | 2210 | 0 | ok
utility | kimi-k3 | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | kimi-k3 | lift | -0.0144581 | -0.0144581 | 0 | ok
utility | kimi-k3 | confirm.successes_killed | 5 | 5 | 0 | ok
utility | kimi-k3 | confirm.decision_cost_usd | 2.58123 | 2.58123 | 4.441e-16 | ok
utility | kimi-k3 | confirm.saved.seconds | 485.649 | 485.649 | 0 | ok
utility | kimi-k3 | confirm.saved.steps | 43 | 43 | 0 | ok
utility | kimi-k3 | confirm.saved.tokens | 168498 | 168498 | 0 | ok
utility | llama-4-maverick | doomed_runs | 275 | 275 | 0 | ok
utility | llama-4-maverick | solved_runs | 147 | 147 | 0 | ok
utility | llama-4-maverick | successes_killed | 49 | 49 | 0 | ok
utility | llama-4-maverick | decision_cost_usd | 0.22854 | 0.22854 | 5.551e-17 | ok
utility | llama-4-maverick | saved.seconds | 10633.6 | 10633.6 | 1.819e-12 | ok
utility | llama-4-maverick | saved.steps | 1100 | 1100 | 0 | ok
utility | llama-4-maverick | saved.tokens | 4.68629e+06 | 4.68629e+06 | 0 | ok
utility | llama-4-maverick | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | llama-4-maverick | ceiling.steps | 2210 | 2210 | 0 | ok
utility | llama-4-maverick | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | llama-4-maverick | lift | 0.164404 | 0.164404 | 0 | ok
utility | llama-4-maverick | confirm.successes_killed | 10 | 10 | 0 | ok
utility | llama-4-maverick | confirm.decision_cost_usd | 0.270266 | 0.270266 | 3.886e-16 | ok
utility | llama-4-maverick | confirm.saved.seconds | 2255.17 | 2255.17 | 0 | ok
utility | llama-4-maverick | confirm.saved.steps | 249 | 249 | 0 | ok
utility | llama-4-maverick | confirm.saved.tokens | 1.02011e+06 | 1.02011e+06 | 0 | ok
utility | mistral-large | doomed_runs | 4 | 4 | 0 | ok
utility | mistral-large | solved_runs | 2 | 2 | 0 | ok
utility | mistral-large | successes_killed | 2 | 2 | 0 | ok
utility | mistral-large | decision_cost_usd | 0.0024885 | 0.0024885 | 0 | ok
utility | mistral-large | ceiling.seconds | 340.456 | 340.456 | 0 | ok
utility | mistral-large | ceiling.steps | 37 | 37 | 0 | ok
utility | mistral-large | ceiling.tokens | 194598 | 194598 | 0 | ok
utility | mistral-large | lift | -1 | -1 | 0 | ok
utility | mistral-large | confirm.successes_killed | 0 | 0 | 0 | ok
utility | mistral-large | confirm.decision_cost_usd | 0.0027925 | 0.0027925 | 4.337e-19 | ok
utility | openai-decisions | doomed_runs | 275 | 275 | 0 | ok
utility | openai-decisions | solved_runs | 147 | 147 | 0 | ok
utility | openai-decisions | successes_killed | 72 | 72 | 0 | ok
utility | openai-decisions | decision_cost_usd | 0.0587045 | 0.0587045 | 6.245e-17 | ok
utility | openai-decisions | saved.seconds | 14107.5 | 14107.5 | 3.638e-12 | ok
utility | openai-decisions | saved.steps | 1441 | 1441 | 0 | ok
utility | openai-decisions | saved.tokens | 6.16984e+06 | 6.16984e+06 | 0 | ok
utility | openai-decisions | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | openai-decisions | ceiling.steps | 2210 | 2210 | 0 | ok
utility | openai-decisions | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | openai-decisions | lift | 0.16224 | 0.16224 | 0 | ok
utility | openai-decisions | confirm.successes_killed | 21 | 21 | 0 | ok
utility | openai-decisions | confirm.decision_cost_usd | 0.0768276 | 0.0768276 | 1.804e-16 | ok
utility | openai-decisions | confirm.saved.seconds | 4333.59 | 4333.59 | 9.095e-13 | ok
utility | openai-decisions | confirm.saved.steps | 438 | 438 | 0 | ok
utility | openai-decisions | confirm.saved.tokens | 1.96007e+06 | 1.96007e+06 | 0 | ok
utility | qwen3.5-397b | doomed_runs | 275 | 275 | 0 | ok
utility | qwen3.5-397b | solved_runs | 147 | 147 | 0 | ok
utility | qwen3.5-397b | successes_killed | 29 | 29 | 0 | ok
utility | qwen3.5-397b | decision_cost_usd | 3.43591 | 3.43591 | 4.441e-16 | ok
utility | qwen3.5-397b | saved.seconds | 7711.09 | 7711.09 | 0 | ok
utility | qwen3.5-397b | saved.steps | 813 | 813 | 0 | ok
utility | qwen3.5-397b | saved.tokens | 3.42274e+06 | 3.42274e+06 | 0 | ok
utility | qwen3.5-397b | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | qwen3.5-397b | ceiling.steps | 2210 | 2210 | 0 | ok
utility | qwen3.5-397b | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | qwen3.5-397b | lift | 0.170594 | 0.170594 | 0 | ok
utility | qwen3.5-397b | confirm.successes_killed | 6 | 6 | 0 | ok
utility | qwen3.5-397b | confirm.decision_cost_usd | 3.80138 | 3.80138 | 2.665e-15 | ok
utility | qwen3.5-397b | confirm.saved.seconds | 1493.54 | 1493.54 | 2.274e-13 | ok
utility | qwen3.5-397b | confirm.saved.steps | 147 | 147 | 0 | ok
utility | qwen3.5-397b | confirm.saved.tokens | 623919 | 623919 | 0 | ok
utility | qwen3.5-9b | doomed_runs | 275 | 275 | 0 | ok
utility | qwen3.5-9b | solved_runs | 147 | 147 | 0 | ok
utility | qwen3.5-9b | successes_killed | 88 | 88 | 0 | ok
utility | qwen3.5-9b | decision_cost_usd | 0.0863187 | 0.0863187 | 1.388e-17 | ok
utility | qwen3.5-9b | saved.seconds | 14252.3 | 14252.3 | 5.457e-12 | ok
utility | qwen3.5-9b | saved.steps | 1471 | 1471 | 0 | ok
utility | qwen3.5-9b | saved.tokens | 6.34304e+06 | 6.34304e+06 | 0 | ok
utility | qwen3.5-9b | ceiling.seconds | 21274.5 | 21274.5 | 1.091e-11 | ok
utility | qwen3.5-9b | ceiling.steps | 2210 | 2210 | 0 | ok
utility | qwen3.5-9b | ceiling.tokens | 9.80951e+06 | 9.80951e+06 | 0 | ok
utility | qwen3.5-9b | lift | 0.0669714 | 0.0669714 | 0 | ok
utility | qwen3.5-9b | confirm.successes_killed | 25 | 25 | 0 | ok
utility | qwen3.5-9b | confirm.decision_cost_usd | 0.121158 | 0.121158 | 4.163e-17 | ok
utility | qwen3.5-9b | confirm.saved.seconds | 4148.33 | 4148.33 | 0 | ok
utility | qwen3.5-9b | confirm.saved.steps | 457 | 457 | 0 | ok
utility | qwen3.5-9b | confirm.saved.tokens | 2.0014e+06 | 2.0014e+06 | 0 | ok
