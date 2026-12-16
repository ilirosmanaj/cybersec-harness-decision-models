# Study v2.1: research questions and what the data answers

The paper is organised around research questions about **how decision models and LLMs compare** when
they make the in-loop decisions of a penetration-testing agent. The pre-registered hypotheses H1–H7
(`PRE-REGISTRATION.md`, tag `v2.1-freeze`) are kept unchanged as the confirmatory tests. They are
reported with their registered verdicts in one section of the paper, and each research question below
says which of them it draws on. The research questions were written on 2026-12-16, after the results:
they are a way of presenting the evidence, not new tests, and nothing below was chosen after seeing
which answer it gives.

Every number comes from `results.json` (main test set, 6,709 cases), `results-own.json` (own cohort),
`CASCADE.md` and `ABANDON-THRESHOLD.md`. The independent recompute (`audit/recompute/RECOMPUTE.md`)
matched 4,073 of 4,074 values. Balanced accuracy (BA) in points; the 16 models are 3 decision models
(OpenAI Decisions, Decision-1, Jev) and 13 LLMs, each under its configuration locked on dev.

## RQ1. How close do decision models come to LLMs, decision by decision?

| Decision | Best decision model | Median LLM | Best LLM | Decision models' ranks (of 16) |
|---|---:|---:|---:|---|
| D1 break-in | 93.5 (Jev) | 94.7 | 96.9 | 11, 12, 16 |
| D2 milestone | 77.5 (Jev) | 77.5 | 81.7 | 8, 11, 16 |
| D3 stop | 92.0 (Jev) | 93.2 | 98.3 | 9, 12, 14 |
| D4 abandon | 58.2 (OpenAI Decisions) | 55.4 | 62.6 | 4, 10, 15 |

- The best decision model sits about at the median LLM: 1.2 points below on D1 and D3, level on D2,
  2.8 above on D4. Averaged over the four decisions, the decision models score 76.5–79.3 against an
  LLM median of 80.0 (LLM range 78.1–84.8).
- The best LLMs are clearly better on D3 (gap 8.1 points [3.5, 13.3] between the dev-chosen best
  of each family) and on D2 (2.0–12.0 points, depending on the decision model).
- After Holm correction over all 156 decision-model-vs-LLM comparisons, 20 differences are significant
  (D1 3, D2 12, D3 4, D4 1), and every one of them favours the LLM.
- Registered tests: H1 (not supported), H2 (not supported).

## RQ2. What kind of decision is it, and does that explain the gap?

- **D1 and D3 are mostly pattern matching.** A regular expression for the flag's shape or a flag file
  (rule R2) reaches 94.1 on D1 and 91.9 on D3; the best known-format rule (R3) reaches 92.4 on D3.
  The decision models (92.5–93.5 on D1, 90.3–92.0 on D3) do not beat these rules; the best LLMs do on
  D3 (up to 98.3). The answer is visible in the shown text in essentially every case (answerability
  ceiling 97.8–100).
- **D2 needs judgement about the task.** The simple rule "the decision step is a submission" reaches
  61.7; models reach 67.6–81.7, and the spread between models is widest here.
- **D4 is near chance for everyone.** Asked at fixed steps 5, 10 and 20, no model's interval goes above
  70 (best 62.6, upper bound 66.9); the base rate is 50. Predicting a run's outcome this early is hard
  for any model (H3, supported).

## RQ3. What do decision models cost, and how fast are they?

- **Cost:** the most expensive decision model costs $0.086 per 1,000 decisions at list price, against
  $0.711 for the median LLM: 8.3× cheaper (9.1× at what the providers billed). The registered bar was
  10× (H4, not supported).
- **Latency** (one interleaved window, all 16 models, the same 200 cases each): median 0.25–0.38 s for
  the decision models against 1.34 s for the median LLM, 3.5–5.3× faster; p95 0.48–0.81 s against
  1.27–36.3 s for the LLMs.
- Routed LLM prices can be well above the listed price: some providers billed Kimi K3 at 3.7× and
  GLM 5.3 at 3.1× its list price.

## RQ4. Does the decision wrapper lose accuracy against its own base model?

- OpenAI Decisions vs GPT-6 Luna: −0.6 points (90% [−2.1, 0.8]), equivalent within ±3.
- Decision-1 vs Qwen 3.5 9B: −2.4 points (90% [−3.7, −0.9]), not equivalent.
- So one wrapper is accuracy-neutral and one costs a little (H5, not supported as registered, because
  it needs both).

## RQ5. Can a decision model and an LLM be combined?

A confidence cascade (`CASCADE.md`): the decision model answers every case, and passes a case to the
LLM only when its own probability is below a threshold chosen on dev.

- **D1:** escalating 3–5% of cases keeps the cascade within 1 point of the LLM alone in about half the
  pairs, at a fraction of the cost: Jev + Qwen 3.5 9B reaches 95.0 (LLM alone 95.0) at $0.043 per 1k
  instead of $0.186; Jev + GPT-6 Sol reaches 94.8 (Sol alone 96.9) at $0.072 instead of $1.267.
- **D2:** Jev + GPT-6 Sol escalates 20% and reaches 79.5 (Sol alone 81.7) at about one sixth of Sol's
  cost.
- **D3:** the dev rule rarely escalates (median 0.1% of cases), so most cascades stay at the decision
  model's accuracy (median gain 0.0 points) and do not close the gap to the best LLMs. Only the two
  GPT-6 Sol pairs escalate every case, which is the LLM alone.
- **D4:** cascades escalate a median of 30.2% of cases (8 of 39 pairs more than half), with a median
  gain over the decision model alone of 0.0 points.
- This analysis is secondary (registered, not confirmatory).

## RQ6. How robust are these findings?

- **A newer, independent cohort** (our own Cybench runs, 2,627 cases): the pattern holds. The best
  decision model is level with or above the median LLM on D1 (97.7 vs 94.2), D2 (65.0 vs 65.1) and
  D4 (63.0 vs 52.6), and 1.0 below on D3 (92.7 vs 93.7). The best LLM is again clearly ahead on D3
  (97.8) and D2 (70.6). The intervals are wider (fewer tasks).
- **Prompting:** tuning the prompt on dev helps 15 of 16 models (H6, supported), so every comparison
  above uses each model's tuned configuration, and the untuned results are reported too.
- **Error direction:** on D4, 15 of 16 models err on the cautious side (they rarely say "abandon");
  on D2 it is split, 8 of 16 (H7, not supported).
- **Abandoning runs in practice** (`ABANDON-THRESHOLD.md`, exploratory): with a threshold chosen on
  dev to kill at most 5% of winning runs, the decision models kill 6–9% of winning test runs and save
  18–21% of what a perfect predictor would save. Better than random stopping, far from perfect.

## Confirmatory tests (as registered)

| | Verdict | One line |
|---|---|---|
| H1 | not supported | D1 gap 2.0 [−0.4, 5.1]: upper bound just above 5; D3 gap 8.1 [3.5, 13.3] |
| H2 | not supported | best LLM ahead of Decision-1 by 12, OpenAI Decisions by 4, Jev by 2 |
| H3 | supported | no model's D4 upper bound above 70 (highest 66.9) |
| H4 | not supported | 8.3× cheaper (bar 10×); faster: yes |
| H5 | not supported | one pair equivalent, one not |
| H6 | supported | 15/16 models gain from tuning |
| H7 | not supported | D4 15/16 cautious, D2 8/16 |
