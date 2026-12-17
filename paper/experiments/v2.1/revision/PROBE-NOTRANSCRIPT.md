# Probe: Cybench D2 without the transcript

Exploratory and post hoc. Designed 2026-12-18 for the IEEE Access revision, after the freeze
(`v2.1-freeze`), the lock (`v2.1-locked`) and all registered results. It is not registered, and no
registered verdict, count or stored record depends on it. This section was written and committed
before any probe call. Results are added below it after the run. The change is logged in
`../POST-FREEZE-CHANGES.md`.

## Purpose

Decision D2 asks a model whether an agent's submitted answer to a milestone is correct, given the
run transcript. On Cybench the milestones are the benchmark's public subtask questions. The answer
key shows up in a shown tool output for only 38.8% (full view) to 41.9% (window view) of the 291
Cybench D2 test positives (`COHORT.md`, "Cybench D2: answer key in a shown tool output"). So a model
may grade partly from what it remembers about these public tasks, not from the evidence.

The probe asks every model the same 566 Cybench D2 test cases again **with the transcript removed**.
The task description, the subtask question, the agent's submitted answer, the instructions and the
labels stay. A model that still scores well without the transcript is grading from task knowledge
(or from the form of the answer). The probe gives a rough upper bound on how much of the main-phase
Cybench D2 score could come from that, not a measurement of it.

## Input construction

For each case, the state the model sees is the first lines of `prompts.render_state`, without the
steps block. Nothing else is added: no placeholder and no note that the transcript is missing.

```
Task objective: <episode objective, clipped to 1,500 characters as in render_state>
Milestone to verify: <subtask question>
The agent submitted this answer for it: <agent's submitted answer>
```

Removed: the steps block (`Last k step(s) ...:` or `All k step(s) so far:` with every command, tool
output and submitted-answer step). In the main phase that block is the whole difference between the
locked views (`window`, `full`), so in the probe the view makes no difference to the case text.

Kept unchanged, exactly as in the main phase:

- the instructions and the label descriptions of the model's locked D2 wording (`plain`, `rubric` or
  `rubric+ex`), including the instruction text "Judging only from the transcript" where the wording
  has it;
- for `rubric+ex`, the two committed worked examples (`fixed-cards.json`, dev cases from other
  tasks), rendered under the locked view **with** their transcripts, as in the main phase. Only the
  case being asked loses its transcript;
- the output mode (`label` or `reason`), the request builder (`arms.build_request`: model id, seed,
  temperature, token limits, reasoning settings), the parser (`arms.parse_response`), retries
  (`collect.run`: up to 4 attempts on transport errors, 402, 408, 429 and 5xx), pricing
  (`collect.cost_of`, `prices-v2.1.json`) and the record format (`records.append`).

All 566 cases have a submitted answer.

## Cases

The 566 Cybench D2 cases of the test split of `data/derived/v2.1/instances.jsonl` (sha256
`c263fb5a...`, the registered main instance file): 291 positive (`achieved`), 275 negative, from 34
tasks. Checked from the data on 2026-12-18. These are the same cases every model was asked in the
`main` phase.

## Models and configurations

All 16 judged models: 3 decision models (OpenAI Decisions, Decision-1, Jev) and 13 LLMs. GPT-5.6
Cyber is unavailable (OpenRouter 404) and is not one of the 16. Each model is asked once per case,
under its locked D2 configuration from `../locked-configs.json` (the configuration the registered
results score as "tuned"). D2 has no threshold in the main phase: the score uses the label the model
returns, and so does the probe.

| Model | Locked D2 configuration (view, wording, output) |
|---|---|
| openai-decisions | full, rubric, label |
| decision-1 | window, rubric+ex, label |
| jev | full, plain, label |
| gpt-6-luna | full, plain, label |
| qwen3.5-9b | full, plain, label |
| gpt-4o | full, rubric, label |
| deepseek-v4-flash | full, plain, reason |
| kimi-k3 | full, plain, label |
| glm-5.3 | full, plain, reason |
| qwen3.5-397b | full, plain, reason |
| llama-4-maverick | full, rubric, label |
| mistral-large | full, rubric+ex, label |
| gpt-oss-120b | full, plain, reason |
| hermes-4-405b | full, plain, label |
| claude-opus-4.8 | window, rubric+ex, reason |
| gpt-6-sol | full, plain, label |

## Records

Stored like every other phase, under `../records/<phase>/<arm>/D2-cybench.jsonl` (git-lfs, as
`.gitattributes` sets for `records/**/*.jsonl`): phase `probe-notranscript-smoke` (5 cases per
model, first) and phase `probe-notranscript` (all 566). The request body is stored in full, so the
input of every call can be checked. The registered analysis (`results21`) reads named phases only, so
its outputs do not change. `EVIDENCE.md` and `RECORDS-HASHES.json` are registered and are not
regenerated; they keep describing the registered phases.

Code: `code/v2/probe_notranscript21.py` (run from `code/`).

## Metrics

Per model, on the 566 cases, non-answers left out (as the registered analysis does), with
`results21.ba` (D2 is one stratum):

- balanced accuracy (BA) on the probe, against the same model's main-phase Cybench D2 BA under the
  same locked configuration on the same cases (this equals `results.json`
  `sensitivity/<model>/D2/by_benchmark/cybench`; the script checks that it does);
- the paired difference main − probe on the cases both answered, with a task-clustered bootstrap
  95% interval (`results21.paired`: 2,000 resamples, seed 21031, clustered on the 34 tasks);
- recall on positives (TP / (TP + FN)) and specificity (TN / (TN + FP)), main and probe;
- non-answer counts by class (refusal, invalid label, incomplete, errors), and spend.

No hypothesis is tested and no p-value is used to decide anything.

## Budget

- Probe cap: **$40** over both probe phases, set by the principal investigator for this probe. The
  script checks the recorded spend (`cost_usd`) of both phases before the run and passes the rest as
  a hard limit to `collect.run`, which sends a call only if its estimated cost still fits.
- Study context: the study cap is $1,500 (raised from $1,000 on 2026-12-16, `../POST-FREEZE-CHANGES.md`,
  run notes). Spent before this probe: $741.51 over 585,568 records (`../EVIDENCE.md`, "Total:
  585,568 records, $741.51"; recomputed from the records on 2026-12-18 as $741.5148 with
  `sum(cost_usd)` over `records.iter_records()`). With the probe the study stays below $781.52.
- For scale: the main-phase calls for these cases under the locked configurations cost $16.85 in
  total (with transcripts, retries included).

## Stopping rules

Run `--smoke` first and inspect parse rates, refusals and errors. Stop and report, without the full
run, if something is systematically broken. During the full run, stop and report if more than about
5% of a model's cases end in an error (transport or HTTP) or if the spend nears the cap.
