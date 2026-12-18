# Changes after the `v2.1-freeze` tag

Every change to code or files after the freeze is listed here with its date and reason. None touches
the data, the prompts, the decision rules or the analysis that decides a hypothesis.

| Date | File | Change | Why |
|---|---|---|---|
| 2026-12-15 | `code/v2/collect.py` | With fixed cards on, the worked examples are always read from the frozen main instance file, also when the own-cohort instance file is being asked. | Before the change, the registered `own` phase could not run: `collect` refused any instance file other than the main one. The examples are the same committed ones (`fixed-cards.json`), as in v2, where own-cohort examples also came from the main dev set. |
| 2026-12-16 | `code/v2/records.py` | `http-402` added to `RETRYABLE`. | From 00:07 UTC on 2026-12-16 the OpenRouter account had no credit left, and every OpenRouter call returned HTTP 402 (payment required). A 402 is a fault of our account, not an answer of the model. Before the change, a rerun would have skipped these cases as final and the analysis would have counted them as non-answers (wrong). With the change they are retried, and any still failing at the end is reported as missing, as the registered retry rule says for transient failures. |
| 2026-12-16 | `code/v2/results21.py` | A call counts against the billed figure only if it has usage but no provider-reported cost. | Found on the first analysis run. The registered rule reports billed price "over the models whose provider reports a cost", but the code dropped a model from the billed figure if any of its records lacked a provider cost, including HTTP errors that were never billed (the 402s). That left the billed column empty for every OpenRouter model. Billed price is secondary and descriptive: no verdict uses it (H4 is decided at list price). |
| 2026-12-16 | `code/v2/results21.py` | The own-cohort instance file is accepted when it matches the sha256 registered in PRE-REGISTRATION.md; "best" is then still chosen on the main dev cards. | The registered own-cohort analysis could not run: the check accepted only the main instance file. The own cohort has no dev split, so the dev choice must come from the main dev cards, as for the main analysis. |
| 2026-12-16 | `code/v2/results21.py` | Report only: the cost table prints "n/a" where no billed figure exists (it printed 0.000), and ties for "best" on dev are listed. | Found by the independent recompute. On D2, Jev and OpenAI Decisions tie on dev BA (82.5). No tie rule was registered; the code takes the later name (OpenAI Decisions), and no verdict depends on the choice (H2 compares the best LLM with every decision model). `results.json` is unchanged byte for byte. |
| 2026-12-16 | `code/v2/abandon.py` | Creates the figures folder before writing. | The first run failed because the folder did not exist. |
| 2026-12-16 | `code/v2/textfree.py` | NYU records: every string longer than 40 characters in the model's generated output (`response.body.choices` / `output`) is replaced by a hash placeholder; applied to all stored v2.1 records (118 files) and to the v2 records (84 files), full copies in `data/records-private/`. | Found by the release re-audit: model answers, mostly reasoning outputs, quoted NYU transcript text (about 1,600 records; the longest quote 1,060 words). Labels, the first-token log-probabilities read by `v2.abandon`, usage and error messages are kept. Every analysis output (`RESULTS.md`, `results.json`, `RESULTS-OWN.md`, `results-own.json`, `CASCADE.md`, `cascade.json`, `ABANDON-THRESHOLD.md`) is byte-identical after the change. |
| 2026-12-16 | `code/v2/abandon.py` | The figure caption reads the run counts from the data. | It still carried v2's counts (1,233 runs, 394 winning); v2.1 has 883 runs, 314 winning. |
| 2026-12-16 | `code/v2/sensitivity21.py` (new) | Exploratory sensitivity analyses: the same default prompt for both sides of H5 and H2, and accuracy by OpenRouter host. | Asked for by the methods re-audit. Post hoc and not registered; no verdict uses them. |
| 2026-12-17 | `code/v2/holm_resolution21.py` (new) | Exploratory re-run of the three Holm families with 100,000 resamples and p = 2(b+1)/(B+1); reproduces the registered p-values exactly at B = 2,000 (`HOLM-RESOLUTION.md`). | Asked for by the paper's simulated review (p floor of 0.001 at B = 2,000). Post hoc and not registered; no verdict or registered count changes. |
| 2026-12-18 | `code/v2/probe_notranscript21.py` (new), `code/v2/test_v2.py` (one test added), records phases `probe-notranscript-smoke` and `probe-notranscript` | Exploratory no-transcript probe with **new model calls**: the 566 Cybench D2 test cases asked again of all 16 models under their locked D2 configurations, with the steps block removed (objective, subtask question, submitted answer, instructions, labels and worked examples kept). 9,136 calls (80 smoke + 9,056), $14.44 (cap $40, set by the principal investigator for this probe; study total $741.51 before it). Design committed before any call; results in `revision/PROBE-NOTRANSCRIPT.md`, `revision/probe_notranscript.json`. | Asked for in the IEEE Access revision: the answer key is in a shown tool output for only 38.8-41.9% of Cybench D2 positives, so models may grade from memorised public answers. Post hoc and not registered; no verdict, registered count, result file or stored record of the registered phases changes. `EVIDENCE.md` and `RECORDS-HASHES.json` are not regenerated and describe the registered phases only. |

## Run notes (no code or rule change)

- 2026-12-15: `tune-reason` was started with a per-phase limit of $150 (`--budget 150`), an operator
  setting, not a registered rule. The limit was reached with Qwen 3.5 397B (2,503 calls) and Hermes 4
  405B (379 calls) not yet asked. The phase was resumed for the unfinished models with the phase limit raised to $175 (`--budget` counts the whole phase; a first resume with `--budget 30` stopped at once and made no call),
  so every model has the full tuning grid before the lock (log: `tune-reason-resume.log`).
- 2026-12-15, about 20:55 UTC: a short network outage gave 4–7 transport errors per model in
  `tune-reason`. They were retried, and each of those cases has a later answer.
- 2026-12-16, before the lock and before any test-split call: the budget cap was raised from $1,000
  to $1,500 by the principal investigator. Reason: the dry-run estimate for all registered phases (about $1,040, up to about
  $1,100 depending on the locked setups) exceeded $1,000, and the cap would have stopped the `own`
  phase partway and skipped `abandon-dev` and `latency`. All later phases run with
  `--total-cap 1500`, including the registered latency command. No rule, case set or analysis changes.
- 2026-12-16, 00:07–01:31 UTC: OpenRouter credit ran out during `main`. Every OpenRouter model has
  402 records in `main`, `own`, `abandon-dev` and `latency`; the three OpenAI-direct models were not
  affected. The phases are re-run after the account is topped up. The running total printed by
  `collect` counts the estimate for each call without usage, so the logged "spent" for these phases is
  too high; the cap is checked against the records' `cost_usd` (total v2.1 spend at this point: $432).
- Latency: the registered design measures all 16 models in one interleaved window. The first latency
  run lost 13 models to the 402s, so it is discarded and the whole latency phase is run again for all
  16 models, under the phase name `latency-2`. `latency` stays in the records, unused.
- 2026-12-17, documentation only (found by the paper's integrity check): DATASETS.md, bench/README.md and bench/DATASHEET.md corrected. DeepRed has 3 agent LLMs (6 codenames, each model run twice), not 6; the failing-run shares at k = 5/10/20 cover dev and test, not test only; the state-length AUC range is 0.465 to 0.480. No data, code or result changed.
- 2026-12-17, analyses added for the IEEE Access revision (post hoc, exploratory; no verdict, registered
  count or stored record changes). Each script reuses the registered functions of `results21` by import
  and checks that, with nothing changed, it reproduces the registered values exactly. Summary and
  commands: `revision/REVISION-ANALYSES.md`.
  - `code/v2/revision21_stats.py` -> `revision/STATS.md`, `revision/stats.json`: equivalence tests (TOST)
    of rule R2 against the decision models and of the H1 gaps; non-answers excluded, counted as wrong,
    or given the harness's safe default (H1, H2, H5 and the 156-comparison Holm count); roster and
    cost-matched comparisons; runner-up dev-best sensitivity; simultaneous H3 bounds; a
    benchmark-stratified bootstrap and the thin per-benchmark cells; intervals for the
    harness-prevalence scenarios; D3 on the step-view answerable subset.
  - `code/v2/revision21_dm.py` -> `revision/DM.md`, `revision/dm.json`, `revision/reliability_bins.csv`,
    `revision/cascade_curves.csv`: calibration and discrimination of the decision models'
    probabilities (GPT-4o comparator), dev-tuned operating points, cascade closures recounted
    (without pairings that escalate >= 99%, with Holm within decision, chance bound), saturation cap,
    expected latency, fixed-budget rule, test-retest agreement of the latency re-asks, non-answer
    breakdown, token caps and a lenient re-parse.
  - `code/v2/revision21_cohort.py` -> `revision/COHORT.md`, `revision/cohort.json`,
    `revision/cost_by_decision.csv`: own-cohort description with sources; self-judging in the own
    cohort; Cybench unguided vs subtask-guided runs and D2 answer-key visibility; D4 base rates and
    transcript-free predictors; cost per decision with Pareto sets; case counts per benchmark.
- 2026-12-17, correction to the latency entry above, found by the revision analyses: the first `latency`
  run lost all calls of 12 models to HTTP 402 (each has 200 `http-402` records), not 13; the four
  OpenAI-direct models answered. EVIDENCE.md repeats the 13. No data or result changes. The 3,260
  stored records that `v2.rebuild` does not cover (585,568 - 582,308) are this unused run (3,200) and
  `smoke-mistral-rate` (60).
- 2026-12-17, `code/v2/revision21_cohort.py` found that `paper/experiments/v2/CYBENCH-OWN-RUNS.md`
  still gives the v2 own-cohort counts (3,451 questions, 3,066 test cases); the v2.1 instance file
  has 2,627 test cases, which the paper reports.
- 2026-12-17, `code/v2/revision21_dm.py` found that the OpenAI Decisions API returned an answer of type
  `refusal` for 2 D3 test cases; `arms.parse_response` files them as `invalid-label`. Both are
  non-answers either way, so no balanced accuracy changes; the paper now counts them as refusals.
- 2026-12-17, `code/v2/revision21_v2rules.py` -> `revision/V2-UNDER-V21-RULES.md`, `.json` (post hoc,
  exploratory; asked for by the revision review): the stored v2 data scored under the v2.1 decision rules,
  and the v2.1 data under v2's rules, with v2.1's statistical functions. It reproduces v2 `results.json`
  and `TUNING.md` (526/526 values) and v2.1 `results.json` (563/563) exactly. Deviations (D4 strata
  rebuilt from v2's 40%/70% checkpoints, dev-best ties, v2's price snapshot, v2's latency run) are listed
  in the report. Result: H1 fails under either change alone, H2 changed through the data change
  (corrections, fixed tuning cards and re-tuned configurations; 'data' is everything except the rules),
  H7 only through both; H3 would fail on the v2 data under the v2.1 rule (70.7). No verdict changes.
