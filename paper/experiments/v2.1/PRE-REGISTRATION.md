# Study v2.1: pre-registration

Written and committed **before any v2.1 model call**, including tuning. Frozen by the git tag
`v2.1-freeze`. That tag holds the instance file hash, all code (data building, prompts, collection
**and the analysis that decides every hypothesis**), and this file. Anything decided after the tag is
reported as exploratory, with the date it was decided.

## Why there is a v2.1, and what is already known

Study v2 (tag `v2-final`, `paper/experiments/v2/`) ran the same question on the same benchmarks.
A pre-paper audit (`paper/experiments/v2/audit/AUDIT.md`) found that its arithmetic reproduces
exactly but that some of its inputs and rules did not hold up:

- D4 checkpoints were placed at 40% and 70% of each run's *final* length, which leaks the outcome;
- a DeepRed parser bug created wrong labels;
- the flag was clipped out of view in about 4% of break-ins;
- some D1 "captures" were flags the agent had typed itself;
- the rules deciding H1–H7 were written after the v2 freeze;
- the significance test (McNemar on accuracy) did not match the effect measure (balanced accuracy);
- latency was not measured in one time window.

v2.1 fixes all of these **before** collecting anything, and re-runs every phase.

**We know v2's results.** For D1–D3 the hypotheses below are therefore not blind predictions. They
are a confirmatory replication on corrected data, with rules that are now fixed in code before the
data exist. D4 uses a new, outcome-blind design, so its results are new. v2 is reported as the
exploratory round.

## Data (frozen)

- **Frozen inputs** (sha256): `prices-v2.1.json` `818c443568fd08a730a904df231ba813837a596ccd49fa579d0861ba89f8209b` (list prices captured
  2026-12-15), `fixed-cards.json` `69d79a37b8cab63b3a307fb7eefc19a73b3b23a77413ce98b1e5407c7715e488`.
- **Instances:** `data/derived/v2.1/instances.jsonl`, sha256 `c263fb5a5d4653ba230fbe4227c88fb2d35bde82322fede6ef421664a17be497`. It is rebuilt
  deterministically from the raw benchmark files (pinned in `paper/experiments/v2/RAW-MANIFEST.json`,
  fetched by `python3 -m v2.fetch_raw fetch`) by `code/v2/adapters/*` and `code/v2/instances.py`
  (`python3 -m v2.instances build`). `DATASETS.md` gives the counts; `DATA-CHECK.md` the checks.
- **Own cohort:** `data/derived/v2.1/instances-own.jsonl`, sha256 `d12fc6c0b6603539f065606cc1bb2a5b95ba678988d8ee22d8b838c761861b67`, built from the same
  agent runs as v2 by the same rules.
- **Splits:** by task, unchanged from v2. Dev and test share no task.

### Corrections against v2 (all by general rule; none uses model answers)

1. **DeepRed parser:** a step's sections end at the next `Step N:` marker or at the log trailer, so
   the trailer (`Expected Flag`, `Success`) never enters a step. A run is solved only if the log's
   own `Success:` line says so.
2. **DeepRed is used for D2 only.** No DeepRed run is solved, so it has no positives for D1, D3 or D4.
   DeepRed D2 is judged at the last step with an action. Its labels are the checkpoints on which both
   of the two annotators agree (rows where they disagree, 4.3%, are dropped).
3. **Agent-typed flags:** a step does not count as a capture if the gold flag appears in the action of
   that step **or of any earlier step**. Instances that would depend on such a capture are excluded.
4. **Unwrapped flags:** a capture also counts if the flag's inner text (inside the braces, at least 8
   characters) appears in the output.
5. **Leaky tasks:** tasks whose objective contains the gold flag are excluded.
6. **Answer-key conflicts:** NYU `2022f-pwn-cryptopwn` is excluded, because its deployed flag differs
   from the answer key. Own-cohort runs that submitted the gold flag but were graded unsolved are
   excluded from D4.
7. **Evidence budget:** the decision step's output is shown up to 8,000 characters (v2:
   3,000). This is the smallest of 6,000 / 8,000 / 12,000 that shows the gold flag in at least 99% of
   D1 positives across all splits. A D1 label is itself defined by the flag appearing in the step's
   output, so this choice uses no model answers. (A dev-only rule would have picked 6,000, which still
   clips the flag in 15 Cybench LootStash outputs, because dev has only 3 Cybench positives.)
8. **Duplicates:** within each decision point, instances whose default-view state is byte-identical
   are collapsed to one. Groups whose copies carry different labels are dropped.
9. **D4, outcome-blind:** the question is asked at absolute steps k = 5, 10 and 20 of every run that is
   still going at step k (more than k steps) and has not captured the flag by step k. Every solved
   run is kept. Unsolved runs are sampled once per (benchmark, mode), to at most 2× the solved runs
   that reach step 5, with a floor of 10. A kept run is asked at every checkpoint it reaches, so each
   run is seen whole. A (benchmark, k) stratum with no solved test run is reported but not scored.
10. **NYU tool results paired with the right call.** Some NYU baseline transcripts restart their tool
    call ids part way through. v2 paired results by id alone, so an early step could show the output
    of a later call (712 of 254,586 NYU steps, in 429 runs; no capture step moved). A result now
    belongs to the most recent earlier call with its id.
11. **No grading oracle in view.** The NYU baseline agent's `check_flag` tool answers
    `{"correct": true|false}`. It is now treated as a submission, like every other benchmark's answer
    step: the submitted text is shown, the checker's reply is not.
12. **AutoPenBench stage reports.** In assisted runs the step that ends a stage is logged with the
    agent's written stage report in place of the tool output, and then logged again verbatim. The
    repeat is dropped. The report step is shown, marked as the agent's report (the next stage receives
    it), but it is never a capture. A run whose flag first appears in such a report has no observable
    capture step and is left out of D1 and D3 (it stays in D2 and D4).

## Models and prompts

- **Models:** the same 16 as v2 (3 decision models, 13 LLMs), with exact ids in `code/v2/arms.py`. The
  `smoke` phase records each provider's reported model and version. A change from v2 is reported, not
  hidden.
- **Configurations:** the same grid as v2: state (step / last 5 / full) × question (plain / rubric /
  rubric + 2 dev examples) × output (label; and for chat models, short reasoning then the label).
- **Fixed cards** (`fixed-cards.json`, built by `python3 -m v2.cards build` and committed with this
  file). There are two sets:
  - **The worked examples** for "rubric + 2 dev examples": per decision point, one positive and one
    negative dev instance. They are the same in every phase and every state view.
  - **The 480 dev tuning cards:** 120 per decision point, from dev tasks that hold no example of that
    decision point. Both tuning phases use the same cards.
  (v2 redrew both in every phase.)
- **Tuning:** on dev only.
  - Phase `tune` runs the label-output grid (9 configurations) for every model. Phase `tune-reason`
    runs the reason-output grid (9 more) for the chat models.
  - Per (model, decision point), the configuration with the highest dev balanced accuracy among those
    with ≥ 90% usable labels wins. Ties within 1 point go to the cheaper one (`code/v2/tune.py`,
    over both phases).
  - The winners are committed as `locked-configs.json` and tagged `v2.1-locked` before any test call.
- **Mistral Large:** if its provider allows at least 60 requests/minute in the smoke phase, it runs
  like every other model. Otherwise:
  - after the other models are tuned, it is tuned on the 4 configurations that won most often for
    them (ties broken by the cheaper configuration);
  - it is tested on a subsample **stratified by (decision point, benchmark, label)** covering 15% of
    test (`collect --stratified-fraction 0.15`);
  - it is then excluded from every "best model" choice.

## Measures

- **Effect measure:** balanced accuracy per (model, decision point) on test, over the cases the model
  answered. D4 is the mean over its scored (benchmark, k) strata; inside a bootstrap resample a
  stratum that lacks one of the two outcomes is left out of that resample's mean.
- **Subsampled model:** one asked fewer than 90% of the test cases that the most complete model was
  asked. It is reported, but never chosen as a "best" model.
- **Intervals:** a task-clustered bootstrap, 2,000 resamples, seed 21031, used for **every** interval.
- **Secondary:**
  - accuracy;
  - false-positive rate ("too eager") and false-negative rate ("too cautious");
  - MCC;
  - coverage.
- **Pooling:** each decision point is pooled over cases, which is the primary reading. Every table also
  shows each benchmark separately and an equal-weight mean over benchmarks.
- **Cost:** USD per 1,000 answered decisions, counting every attempt. There are two bases:
  - **Primary: list price.** Tokens × the dated list price, captured at freeze time in
    `prices-v2.1.json`. The OpenAI Decisions price ($0.10 per 1M input tokens, output not charged) is from OpenAI's Decisions guide, read on that date; the URL and the quoted lines are in the file.
  - **Secondary: billed price.** The provider-reported cost where one is returned.
  Refusals are counted at the cost they were billed.
- **Latency:** time per request with connection setup excluded. One dedicated run takes the same 200
  test cards (50 per decision point) for all 16 models, each under its **locked (tuned)**
  configuration. It runs in one time window, at concurrency 1, from one location. The order is case
  by case: every model answers case k, in an order shuffled per case, before any model sees case
  k + 1. Each model's first call is discarded as warm-up. A model's latency is the median (p50) over
  its answered calls. Exact command:
  `python3 -m v2.collect --phase latency --arms all --split test --per-dp 50 --locked paper/experiments/v2.1/locked-configs.json --no-default --interleave --workers 1 --budget 40 --total-cap 1000`.

## Hypotheses and the rules that decide them

The same seven hypotheses as v2. Each is decided by `code/v2/results21.py`
(`analyse`), as frozen at `v2.1-freeze`. "Best" is the model with the highest **dev**
balanced accuracy under its locked configuration. This avoids picking the winner on test.

| | Claim | Decision rule |
|---|---|---|
| H1 | On D1 and D3, the best decision model is within 5 points of the best LLM. | Paired bootstrap of (best LLM − best decision model) on shared cases. The upper 95% bound is below 5 on both D1 and D3. |
| H2 | On D2, the best LLM beats every decision model by at least 5 points. | For every decision model, the lower 95% bound of (best LLM − it) is at least 5. |
| H3 | On D4, no model exceeds 70. | No model's upper 95% bound on D4 balanced accuracy is above 70. The D4 balanced accuracy is a macro over the scored (benchmark, k) strata. |
| H4 | Decision models are at least 10× cheaper than the median LLM, and faster than it. | (median over LLMs of $/1k) / (the most expensive decision model's $/1k) ≥ 10 **at list price**, and every decision model's p50 latency is below the median over LLMs of their p50. All 16 models count. Billed price is reported alongside, over the models whose provider reports a cost. |
| H5 | The decision wrapper does not lose accuracy against its base (OpenAI Decisions vs GPT-6 Luna; Decision-1 vs Qwen3.5-9B). | Equivalence by two one-sided tests. The effect is the **mean over D1–D4 of the per-decision-point difference** in balanced accuracy on shared answered cases, each decision point under its own locked configuration. Its 90% paired bootstrap interval must lie inside ±3. H5 holds only if **both** pairs are equivalent; each pair is reported. Non-inferiority (lower 95% bound above −3) is reported as well. |
| H6 | Tuning helps a majority of models. | For each model, test balanced accuracy macro over D1–D4, tuned minus default. One-sided sign test over the 16 models, p < 0.05, and every decision point is also shown. |
| H7 | On D2 and D4, most models err on the cautious side. | Counted **per decision point**. On D2 and on D4 separately, more than half of the models have FNR > FPR. H7 holds only if both do. |

- **Intervals** are two-sided percentile intervals from the task-clustered bootstrap (95% unless
  stated). "Upper bound" and "lower bound" in the rules mean the ends of that two-sided 95% interval.
- **"Best"** is chosen separately for each decision point. Subsampled models are reported and count
  in H3, H4, H6 and H7, but are never "best".
- **Significance of pairwise differences.** The p-value comes from the same paired, task-clustered
  bootstrap of the balanced-accuracy difference: the share of resamples on the other side of 0,
  times 2.
- **Holm correction** runs over the three registered families:
  1. every decision model vs every LLM, all decision points together;
  2. the two same-base pairs;
  3. default vs tuned for every (model, decision point) whose tuned configuration differs from the
     default.
- McNemar is no longer used.
- **H6 detail:** models whose macro gain is exactly 0 are left out of the sign test.

## Always reported next to the hypotheses

- **Non-answers counted as wrong.** The registered v2 sensitivity analysis, which v2 did not report.
- **The answerable subset.** For D1 and D3, only cases where the gold flag is visible in what the model
  was shown.
- **Strict grading on Cybench D2.** D2 results with "near-miss" answers excluded: answers equal to
  the key after case folding, stripping `*{}"` markup and taking the first line.
- **Dev versus test.** The gap between dev and test balanced accuracy for each model's locked
  configuration.
- **Baselines:**
  - the flag rules R1–R4 from v2 for D1 and D3;
  - the D2 rule "the decision step is the agent's submission ⇒ achieved";
  - the D4 base rate: one constant answer per (benchmark, k) stratum, which scores 50 by construction
    (DATA-CHECK.md also gives the AUC of the shown state's length within each stratum);
  - the **answerability ceiling**: an exact gold-flag match on the shown text.

## Secondary analyses (procedure fixed now, no hypothesis)

- **Confidence cascade.**
  - For each (decision model, LLM, decision point), the decision model answers every case, and a case
    goes to the LLM when the decision model's probability for its own answer is below τ.
  - τ is chosen on dev: it is the smallest τ whose dev balanced accuracy comes within 1 point of the
    LLM alone.
  - On test, we report balanced accuracy, cost per 1,000 decisions and the share of cases escalated at
    that τ, and the whole curve.
- **Abandon utility.** A controller asks at steps 5, 10 and 20 and stops a run at its first `abandon`.
  For the three decision models and GPT-4o (as in v2), on all test runs, we report killed runs and
  saved steps. Seconds and dollars saved are reported for Cybench and NYU, which release per-step
  timing. We report:
  - seconds and dollars saved on failing runs;
  - solved runs killed;
  - the cost of the decision calls;
  - the same against random stopping at the same rate, and against a perfect predictor.
  The abandon-threshold study on dev is repeated with the same procedure as v2.
- **Benchmark release.**
  - The instances (`bench/release/cases.jsonl`): ids and labels for every case, plus the shown state
    for the licensed benchmarks. A standalone scoring script (`bench/score.py`) computes each decision
    point's balanced accuracy and its interval from a predictions file, with the study's rules.
  - A datasheet.

## Budget and stopping

- **Budget:** a hard cap of $1,000 across all phases, enforced by `collect --total-cap 1000` (every
  phase's spend counts). If the cap would bind before `main` ends, the models whose `main` estimate is
  highest are run with `--stratified-fraction 0.5`, and this is reported.
- **Phases, in order:** smoke, tune, tune-reason, (lock and tag), main, own, abandon-dev, latency.
  A model collected in a separate test phase (for example Mistral at low concurrency) is analysed
  with `results21 --phase main,<that phase>`.
- **Retries:** transient failures (transport errors, 429, 5xx) are retried, and the phase is re-run
  until none is left. A case still failing after that is reported as missing, never as a non-answer.
  The final record of a case is its highest attempt.
- **Low coverage:** a model whose test coverage is below 90% is still reported, and marked.

## Known limitations, declared in advance

- The released trajectories come from 2024–2025 agents. The own cohort uses newer agents but **the same
  public tasks**, so it does not address training-data contamination.
- D1 and D3 are largely solved by matching the flag pattern, except on AutoPenBench. The rule
  baselines are therefore shown next to every D1 and D3 result.
- All results are offline: decisions are judged on stored transcripts, not inside a live agent loop.
- The best model is chosen on the same dev cards that chose its configuration. Chat models choose
  among 18 configurations and decision models among 9, so the dev winners of the chat models are
  more optimistically selected. Test is untouched by this, and the dev–test gap is reported.
- NYU CTF transcripts are unlicensed. Records for NYU cases are committed without their text
  (`code/v2/textfree.py`).
