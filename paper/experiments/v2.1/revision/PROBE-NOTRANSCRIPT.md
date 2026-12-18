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

<!-- probe-results:start -->

## Results

Generated by `python3 -m v2.probe_notranscript21 score` from the stored records; numbers also in `probe_notranscript.json`. BA, recall and specificity in %, on answered cases. Main = the registered `main` phase under the same locked configuration (reproduces `results.json` `sensitivity/<model>/D2/by_benchmark/cybench` exactly for every model). Diff = main − probe on cases both answered, task-clustered bootstrap 95% interval (2,000 resamples, seed 21031, 34 tasks).

| Model | Family | Config | Main BA [95% CI] | Probe BA [95% CI] | Diff main − probe [95% CI] (n) | Recall main / probe | Specificity main / probe | Non-answers main / probe | Probe non-answers by class | Probe calls | Probe $ |
|---|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| qwen3.5-397b | llm | full, plain, reason | 72.2 [64.1, 79.8] | 68.9 [58.5, 78.2] | +8.9 [+2.1, +17.1] (205) | 74.1 / 61.0 | 70.4 / 76.8 | 136 / 306 | incomplete 306 | 566 | 6.7577 |
| qwen3.5-9b | llm | full, plain, label | 61.6 [57.1, 66.2] | 65.2 [58.9, 71.4] | -3.5 [-8.9, +2.1] (566) | 82.1 / 66.7 | 41.1 / 63.6 | 0 / 0 | 0 | 566 | 0.0084 |
| glm-5.3 | llm | full, plain, reason | 70.6 [67.2, 74.8] | 64.4 [60.9, 68.7] | +6.2 [+2.6, +9.9] (565) | 89.7 / 91.8 | 51.6 / 37.1 | 1 / 0 | 0 | 566 | 0.1850 |
| kimi-k3 | llm | full, plain, label | 67.4 [61.9, 73.2] | 64.2 [57.8, 70.3] | +2.9 [-3.5, +10.1] (564) | 80.0 / 54.6 | 54.7 / 73.8 | 2 / 0 | 0 | 566 | 0.2865 |
| mistral-large | llm | full, rubric+ex, label | 64.3 [61.4, 67.4] | 62.7 [57.1, 68.5] | +1.6 [-3.8, +7.2] (566) | 96.6 / 63.6 | 32.0 / 61.8 | 0 / 0 | 0 | 566 | 0.1857 |
| gpt-6-sol | llm | full, plain, label | 74.2 [69.3, 79.3] | 62.7 [54.8, 70.1] | +11.5 [+4.4, +18.6] (566) | 88.0 / 52.6 | 60.4 / 72.7 | 0 / 0 | 0 | 566 | 0.2201 |
| hermes-4-405b | llm | full, plain, label | 57.3 [54.0, 61.1] | 62.2 [56.1, 69.0] | -4.9 [-11.0, +0.8] (566) | 92.4 / 68.0 | 22.2 / 56.4 | 0 / 0 | 0 | 566 | 0.0428 |
| gpt-oss-120b | llm | full, plain, reason | 63.3 [59.0, 68.2] | 61.6 [55.4, 67.8] | +1.6 [-4.1, +8.0] (566) | 75.6 / 49.8 | 50.9 / 73.5 | 0 / 0 | 0 | 566 | 0.0198 |
| claude-opus-4.8 | llm | window, rubric+ex, reason | 70.8 [66.2, 75.4] | 61.6 [54.8, 68.2] | +9.2 [+3.1, +15.7] (553) | 78.4 / 44.3 | 63.1 / 78.8 | 12 / 1 | invalid-label 1 | 566 | 6.0625 |
| gpt-4o | llm | full, rubric, label | 63.5 [57.9, 68.8] | 60.8 [54.2, 67.3] | +2.6 [-2.9, +8.6] (566) | 62.5 / 40.9 | 64.4 / 80.7 | 0 / 0 | 0 | 566 | 0.3442 |
| deepseek-v4-flash | llm | full, plain, reason | 68.4 [63.6, 73.6] | 58.7 [53.3, 64.3] | +9.2 [+4.7, +14.5] (543) | 85.7 / 74.2 | 51.1 / 43.3 | 23 / 0 | 0 | 566 | 0.0895 |
| jev | decision | full, plain, label | 65.6 [60.0, 71.1] | 58.5 [50.7, 65.8] | +7.2 [-0.5, +14.9] (566) | 68.7 / 34.4 | 62.5 / 82.5 | 0 / 0 | 0 | 566 | 0.0105 |
| llama-4-maverick | llm | full, rubric, label | 60.8 [57.9, 64.5] | 57.1 [54.0, 61.5] | +3.0 [-2.1, +7.6] (531) | 93.5 / 97.5 | 28.0 / 16.7 | 24 / 12 | invalid-label 12 | 566 | 0.0448 |
| gpt-6-luna | llm | full, plain, label | 70.3 [65.1, 75.7] | 54.5 [48.4, 60.7] | +15.6 [+8.5, +22.7] (565) | 70.1 / 44.0 | 70.4 / 65.1 | 1 / 0 | 0 | 566 | 0.0110 |
| openai-decisions | decision | full, rubric, label | 64.4 [58.9, 70.2] | 51.9 [48.0, 56.8] | +12.4 [+5.4, +20.0] (566) | 61.9 / 14.4 | 66.9 / 89.5 | 0 / 0 | 0 | 566 | 0.0168 |
| decision-1 | decision | window, rubric+ex, label | 65.9 [61.2, 70.7] | 50.1 [48.7, 52.1] | +15.8 [+11.2, +20.4] (566) | 59.5 / 1.7 | 72.4 / 98.5 | 0 / 0 | 0 | 566 | 0.0232 |

Spend: $14.4371 in total (full probe $14.3086 over 9056 calls; smoke $0.1285 over 80 calls); cap $40.

<!-- probe-results:end -->

Run: 2026-12-18, one pass. The smoke (5 cases per model) parsed cleanly except two `incomplete` from
Qwen 3.5 397B, which matches its main-phase behaviour (136 of 566 `incomplete` there), so the full run
went ahead unchanged. Full run: 9,056 calls (16 × 566), no transport or HTTP errors and no retries.
Non-answers: Qwen 3.5 397B 306 `incomplete` (54%: its hidden reasoning used the whole
4,096-token limit), Llama 4 Maverick 12 and Claude Opus 4.8 1 `invalid-label`. Console log:
`probe-notranscript-run.log` (local only: `*.log` is git-ignored, as for every other phase).

## Reading (exploratory)

Without the transcript, the three decision models drop to near chance (BA 50.1 to 58.5), mostly
because they then rarely answer `achieved` (recall 1.7% to 34.4%). Most LLMs keep a probe BA well
above chance: 54.5 to 65.2 for the 12 LLMs that answered almost every case (GPT-6 Luna lowest). Qwen 3.5 397B's 68.9 is
on 260 answered cases only and should not be compared with the others. Main − probe is positive for
14 of 16 models, and its 95% interval excludes 0 for 8 of them (Qwen 3.5 397B, GLM 5.3, GPT-6 Sol,
Claude Opus 4.8, DeepSeek V4 Flash, GPT-6 Luna, OpenAI Decisions, Decision-1). For Qwen 3.5 9B and
Hermes 4 405B the probe is slightly higher (intervals include 0). So for many LLMs a large part of
the main-phase Cybench D2 score, itself modest (57.3 to 74.2), is reachable from the task
description, the subtask question and the submitted answer alone. That could be remembered answers
to these public tasks, hints in the task description (some objectives name the answer), or the
plausibility of the answer's form. The probe cannot tell these apart, and the probe BA is not an
estimate of how much of the main-phase score comes from memory: the two conditions differ in more
than memory (the instructions still say to judge from a transcript that is not there). It is one
exploratory run on one benchmark, with no hypothesis or registered verdict attached.
