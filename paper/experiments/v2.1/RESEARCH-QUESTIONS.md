# Study v2.1: research questions and what the data answers

The paper is organised around research questions about **how decision models and LLMs compare** when
they make the in-loop decisions of a penetration-testing agent. The research questions were written
on 2026-12-16, **after** the results were known. They are a way of presenting the evidence, not new
tests. The confirmatory tests are the pre-registered hypotheses H1–H7 (`PRE-REGISTRATION.md`, tag
`v2.1-freeze`). They are unchanged and are reported with their registered verdicts at the end of this
file and in their own section of the paper. Wherever a question compares "the best" decision model
with "the best" LLM, the registered choice is used: the best on **dev**, not on test.

Every number comes from `results.json` (main test set, 6,709 cases), `results-own.json` (own cohort),
`CASCADE.md`, `ABANDON-THRESHOLD.md` and the exploratory `SENSITIVITY.md`. The independent recompute
(`audit/recompute/RECOMPUTE.md`) matched 4,073 of 4,074 values. Balanced accuracy (BA) is in points.
The 16 models are 3 decision models (OpenAI Decisions, Decision-1, Jev) and 13 LLMs, each under the
configuration locked on dev.

## RQ1. How close do decision models come to LLMs, decision by decision?

| Decision | OpenAI Decisions | Decision-1 | Jev | Median LLM | Best LLM (test) | Registered gap: dev-best decision model − dev-best LLM [95% CI] |
|---|---:|---:|---:|---:|---:|---|
| D1 break-in | 93.3 | 92.5 | 93.5 | 94.7 | 96.9 | −2.0 [−5.1, +0.4] (vs DeepSeek V4 Flash) |
| D2 milestone | 75.5 | 67.6 | 77.5 | 77.5 | 81.7 | −4.0 [−6.6, −1.4] (vs Kimi K3) |
| D3 stop | 90.3 | 91.3 | 92.0 | 93.2 | 98.3 | −8.1 [−13.3, −3.5] (vs GPT-6 Sol) |
| D4 abandon | 58.2 | 54.5 | 52.7 | 55.4 | 62.6 | −0.5 [−5.1, +3.5] (vs Claude Opus 4.8) |

- The decision models sit at or below the median LLM on D1–D3: between 1.1 and 2.9 points below it,
  except Jev on D2 (level with it) and Decision-1 on D2 (9.9 below). On D4, OpenAI Decisions is
  2.8 points above the median and Jev 2.6 below.
- The registered best decision model (OpenAI Decisions on every decision point, chosen on dev) ranks
  12th, 11th, 14th and 4th of 16 on D1–D4. Jev, not chosen on dev, ranks 11th, 8th, 9th and 15th.
- After Holm correction over all 156 decision-model-vs-LLM comparisons, 20 differences are significant
  (D1 3, D2 12, D3 4, D4 1), and every one of them favours the LLM.
- Registered tests: H1 (not supported), H2 (not supported). The D1 half of H1 sits on its bar: the
  upper bound is 5.12 with the registered bootstrap seed and falls below 5 under 12 of 20 other seeds
  (exploratory, `SENSITIVITY.md`). H1 needs D1 and D3, and D3's upper bound is 13.0–13.7 under every
  seed, so the verdict does not depend on the seed.

## RQ2. What kind of decision is it, and does that explain the gap?

- **D1 and D3 are largely pattern matching.** A regular expression for the flag's shape or a flag file
  (rule R2) reaches 94.1 on D1 and 91.9 on D3. On D1 it is above every decision model (92.5–93.5); on
  D3 Jev (92.0) is level with it and the other two are below. The best LLMs do better on D3 (up to
  98.3). The answer is visible in the shown text in essentially every case (answerability ceiling
  97.8–100).
- **Caveats on the rules.** The rules read the full step text, while models see the configured view
  of it; the known-format rule R3 (92.4 on D3) also uses the gold flag's prefix, which comes from the
  answer key. The rules are therefore an optimistic reference, not a deployable alternative as stated.
- **D2 needs judgement about the task.** The rule "the decision step is a submission" reaches 61.7;
  models reach 67.6–81.7, and the spread between models is widest here.
- **D4 is near chance for everyone.** Asked at fixed steps 5, 10 and 20, no model's interval goes above
  70 (best 62.6, upper bound 66.9); the base rate is 50 (H3, supported). Runs graded as failures
  can include runs that ended at a step or time budget or by a crash, which the transcript at step 5,
  10 or 20 cannot foresee; this is a limit of the label, not only of the models.

## RQ3. What do decision models cost, and how fast are they?

- **Cost at list price:** the most expensive decision model costs $0.086 per 1,000 decisions, against
  $0.711 for the median LLM: 8.3× cheaper, over all 16 models. The registered bar was 10× (H4, not
  supported). At what the providers billed, over the 12 models whose provider reports a cost
  (10 LLMs, 2 decision models), the ratio is 9.1×.
- **Latency** (one interleaved window, all 16 models, the same 200 cases each): median 0.25–0.38 s for
  the decision models against 1.34 s for the median LLM, 3.5–5.3× faster; p95 0.48–0.81 s against
  1.27–36.3 s for the LLMs.
- Routed LLM prices can be well above the listed price: some providers billed Kimi K3 at 3.7× and
  GLM 5.3 at 3.1× its list price (see RQ6 on provider routing).

## RQ4. Does the decision wrapper lose accuracy against its own base model?

- As registered (each model under its own locked configuration): OpenAI Decisions vs GPT-6 Luna
  −0.6 points (90% [−2.1, 0.8]), equivalent within ±3; Decision-1 vs Qwen 3.5 9B −2.4 points
  (90% [−3.7, −0.9]), not equivalent. H5 is not supported.
- **The Decision-1 result is driven by its tuned D2 prompt.** The registered tuning rule breaks ties
  within 1 point by a fixed cost order of configuration types, not by measured cost. For Decision-1 on
  D2 it chose a configuration that scored 0.8 points *below* the default on dev, and that fell from
  74.0 to 67.6 on test. With the same default prompt for both models (exploratory, `SENSITIVITY.md`),
  Decision-1 vs Qwen 3.5 9B is +0.9 points (90% [−0.9, +2.5]), inside ±3, and OpenAI Decisions vs
  GPT-6 Luna is −0.6 (90% [−1.9, +0.7]). The registered verdict stands; the paper reports this as a
  defect of the registered tie rule.

## RQ5. Can a decision model and an LLM be combined?

A confidence cascade (`CASCADE.md`, registered as a secondary analysis): the decision model answers
every case, and passes a case to the LLM only when its own probability is below a threshold chosen
on dev.

- **D1:** 21 of 39 cascades stay within 1 point of the LLM alone, most of them while escalating only
  3–5% of cases (6 of the 21 escalate nothing), at a fraction of the cost: Jev + Qwen 3.5 9B reaches
  95.0 (LLM alone 95.0) at $0.043 per 1k instead of $0.186; Jev + GPT-6 Sol reaches 94.8 (Sol alone
  96.9) at $0.072 instead of $1.267.
- **D2:** Jev + GPT-6 Sol escalates 20% and reaches 79.5 (Sol alone 81.7) at about one sixth of Sol's
  cost.
- **D3:** the dev rule rarely escalates (median 0.1% of cases), so most cascades stay at the decision
  model's accuracy (median gain 0.0 points) and do not close the gap to the best LLMs. Only the two
  GPT-6 Sol pairs escalate every case, which is the LLM alone.
- **D4:** cascades escalate a median of 30.2% of cases (8 of 39 pairs more than half), with a median
  gain over the decision model alone of 0.0 points.

## RQ6. How robust are these findings?

- **Own cohort** (our own Cybench runs with newer agents, 2,627 cases). These are new transcripts of
  the **same** public tasks: all 23 own-cohort test tasks are also in the main test set, so this checks
  newer agents, not new tasks or contamination. Under the registered comparison, the dev-best LLM is
  ahead only on D3 (OpenAI Decisions − GPT-6 Sol −7.2 [−14.2, −2.3]); on D2 OpenAI Decisions is
  +1.9 [−3.9, +7.4] against Kimi K3, and on D4 +10.3 [+3.6, +17.1] against Claude Opus 4.8. After
  Holm correction only 2 of 156 comparisons are significant, one each way. The intervals are wide, and
  H3 fails here (OpenAI Decisions' D4 upper bound is 73.1).
- **Prompting:** tuning the prompt on dev helps 15 of 16 models (H6, supported), so every comparison
  above uses each model's tuned configuration; the untuned results are reported too.
- **Error direction:** on D4, 15 of 16 models err on the cautious side (they rarely say "abandon");
  on D2 it is split, 8 of 16 (H7, not supported).
- **Provider routing** (exploratory, `SENSITIVITY.md`). OpenRouter calls were not pinned to one host,
  and 7 of the open LLMs were served by several hosts (up to 31 for GLM 5.3). On each model's main
  host only, balanced accuracy moves by up to 3.9 points (DeepSeek V4 Flash on D4: 55.4 → 59.3); the
  decision models and Claude Opus, Llama 4 Maverick and Hermes 4 each had a single host. Cases were not
  assigned to hosts at random, so this is descriptive.
- **Coverage:** Qwen 3.5 397B answered 87.2% of D2 cases, below the registered 90% mark; it is marked
  wherever it appears.
- **Abandoning runs in practice** (`ABANDON-THRESHOLD.md`). The registered controller, which stops a
  run the first time a model says "abandon", kills 53.8–65.9% of winning runs for OpenAI Decisions,
  Decision-1 and GPT-4o, and 1.3% for Jev, which almost never says "abandon". An exploratory threshold
  chosen on dev to kill at most 5% of winning runs kills 6–9% of winning test runs for the decision
  models and saves 18–21% of what a perfect predictor would save. Better than random stopping, far from
  perfect.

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
