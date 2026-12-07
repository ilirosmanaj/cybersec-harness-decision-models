# Search first, model only when needed: combined controllers for D1 and D3 — analysis plan

Exploratory (not part of the pre-registration). Written and committed on 2026-12-07, **before** any
combined controller below was run. It follows `RULE-BASELINES.md`: the free search (R3) matches the
models where the task's flag has a known format and is far behind where it has none (AutoPenBench).

## Controllers

For each model, with its locked (tuned) configuration, at D1 (break-in) and D3 (stop). R3 is the
"known format" rule of `RULE-BASELINES-PLAN.md`, reading the full step text, unchanged.

- **C1 route by format:** if the task's flag has an announced prefix (`HTB{`, `flag{`, ...), answer
  with R3 and call no model. Otherwise ask the model.
- **C2 search, then model:** if R3 fires, answer yes and call no model. Otherwise ask the model.

The answer of a model call is the model's stored final answer on the test split (main phase), so no
new calls are made. When the model gave no valid answer, the controller has no answer for that
question either, as in the main analysis (balanced accuracy over answered questions, coverage
reported).

## Measures (test split, all benchmarks pooled; per benchmark as exploratory)

Per controller, model and decision point:

- balanced accuracy with a 95% task-clustered bootstrap interval (2,000 draws, seed 21031);
- coverage;
- share of questions sent to the model;
- model cost per 1,000 decisions: the stored cost of every attempt on the questions sent to the
  model, divided by the questions answered, times 1,000 (the same definition as `cost_per_1k`).

## Comparisons

Paired on the questions both answered, difference in balanced accuracy with a task-clustered bootstrap
interval and an exact McNemar test, Holm-corrected over all comparisons in this file:

- each controller against the **same model alone**;
- each controller against the **best model alone** at that decision point, the same "best full LLM
  (full sample)" and "best decision model" as in `RULE-BASELINES.md`.

## Also reported

- On our own 2026 Cybench runs (phase `own`). Every own-run task has a flag prefix, so C1 is the
  search alone there; C2 is reported for each model.

## How we will read it

- If C1 with a model reaches the best model alone (difference interval includes or exceeds 0) while
  sending only a fraction of questions to a model, the paper recommends "search first, model only
  when there is no flag format" for D1 and D3, and reports the cost saving.
- C2 shows whether the search adds anything on top of a model when both are used.
- Either way it is exploratory and labelled so.

## Seen before writing this plan

Everything in `RULE-BASELINES.md` (per-benchmark scores of the rules and of OpenAI Decisions,
Qwen3.5-9B, Qwen3.5-397B and Mistral Large). No combined controller had been computed.
