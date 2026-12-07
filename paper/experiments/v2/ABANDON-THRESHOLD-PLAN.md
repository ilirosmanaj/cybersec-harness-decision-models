# Confidence-threshold abandon controller — analysis plan

Exploratory (not part of the pre-registration). Written and committed on 2026-12-07, **before** any
threshold, kill rate or saving for this controller was computed.

## Why

The pre-registered controller stops a run at its first `abandon` answer. On the test split it kills
12–63% of the runs that would have succeeded (`RESULTS.md`, early-abandon utility). Several models
return a confidence with each answer. A controller that stops only when that confidence is high might
keep most of the savings while killing far fewer winning runs.

## Models

Only models that return a per-answer confidence:

- **OpenAI Decisions, Microsoft Decision-1, TypeSafe Jev:** the probability the API returns for each
  option.
- **GPT-4o:** the first generated token's top log-probabilities, renormalised over the two labels.
  They are recomputed from the stored raw responses with the corrected parser (`arms._logprob_probs`).
  Before 2026-12-07 the parser let an unlikely token variant (`" on"`) overwrite a near-certain one
  (`"on"`), which inverted many stored GPT-4o probabilities. Labels were never affected.

The other models return no confidence (reasoning models, or OpenRouter without log-probabilities).

## Data

- **Choosing the threshold:** a new phase `abandon-dev` asks all 434 D4 questions of the **dev** split
  (217 runs, 58 of them solved, 43 tasks), once per model, with each model's locked D4 configuration.
- **Evaluation:** the existing `main` phase records for D4 on the **test** split (locked
  configuration). No new test calls.
- **Out-of-distribution check:** the `own` phase records (our own 2026 Cybench runs), same rule.

## Controller

At each checkpoint of a run (40% and 70% of its steps, in order), stop the run if
P(`abandon`) ≥ τ. A non-answer never stops a run.

## Choosing τ (dev only)

The candidate thresholds are every distinct dev confidence value, plus "never stop". Pick the τ that
saves the most doomed-run steps while killing no more than a target share of the solved dev runs.
Ties go to the higher τ.

- **Primary target:** at most 5% of winning runs killed.
- **Secondary target:** at most 10%.

## Reported on test (and on `own`)

Per model and target:

- winning runs killed (count and %);
- doomed-run steps, tokens, seconds and dollars saved, also as a share of the perfect-predictor ceiling;
- the decision calls' cost;
- 95% task-clustered bootstrap intervals (2,000 draws, seed 21031) for the killed and saved shares.

Comparisons:

- the pre-registered first-abandon controller;
- a random controller that stops the same share of runs at their first checkpoint (it saves and
  kills in proportion).

Descriptive only:

- the full trade-off curve on test, saved against killed for every τ;
- the curve's largest saving at ≤5% killed. This is tuned on test and is reported as an upper bound,
  not as a result.

## Seen before writing this plan

While checking which models store confidences, we computed the test-split AUC of the three decision
services' confidences (0.63–0.68) and saw that GPT-4o's stored test probabilities were broken. No
threshold, kill rate or saving for this controller had been computed.
