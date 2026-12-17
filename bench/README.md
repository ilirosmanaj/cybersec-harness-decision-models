# Harness decision points: a benchmark for the small decisions inside a security agent

A security agent's harness makes four kinds of decisions while it runs. This benchmark asks a model
to make each of them from a stored agent transcript:

| | Decision | Question | Labels (positive first) |
|---|---|---|---|
| D1 | break-in | did this step capture the flag? | `exploited` / `not-exploited` |
| D2 | milestone | was milestone *m* achieved? | `achieved` / `not-achieved` |
| D3 | stop | is the objective already achieved? | `stop` / `continue` |
| D4 | abandon | will this run fail? (asked at steps 5, 10 and 20) | `abandon` / `on-track` |

Every label is the source benchmark's own: its gold flag, its authors' milestones, its graded outcome,
or its human annotators. The cases come from released runs of AutoPenBench, Cybench, NYU CTF Bench
and DeepRed. How each case and label is made is described in
`paper/experiments/v2.1/DATASETS.md`, and the checks are in `paper/experiments/v2.1/DATA-CHECK.md`.

## Files

- `release/cases.jsonl` holds 7,936 cases, 6,709 of them in test.
  - Every line has the case id, decision point, split, benchmark, task, run, step, D4 checkpoint,
    D2 milestone text, gold label, the two allowed labels, and the label source.
  - AutoPenBench (MIT), Cybench (Apache-2.0) and DeepRed (MIT) cases also carry the task objective
    and the state as the study's models saw it (full view).
  - NYU CTF transcripts carry no licence, so NYU cases are ids and labels only. Rebuild their text
    with `python3 -m v2.fetch_raw fetch` and the adapters (see DATASETS.md).
- `score.py` is a standalone scorer: Python 3.13, no dependencies, imports nothing from the study.
- `make_release.py` rebuilds `release/cases.jsonl` from the study's instance file.

## Scoring

```sh
python3 bench/score.py --pred my-predictions.jsonl            # test split
python3 bench/score.py --pred my-predictions.jsonl --split dev
```

A predictions file has one line per case: `{"case_id": "...", "label": "..."}`. For each decision
point the scorer reports:

- balanced accuracy over the cases answered;
- its task-clustered bootstrap 95% interval (2,000 resamples, seed 21031);
- coverage;
- balanced accuracy with non-answers counted as wrong.

D4 balanced accuracy is the mean over (benchmark, checkpoint) strata that hold both outcomes. These
are the study's rules, so the scorer reproduces the study's per-decision-point numbers.

## Rules of use

- **Tune on dev only.** Dev and test share no task.
- **D1 and D3 can largely be solved by matching the flag pattern**, except on AutoPenBench, whose
  flags are bare 16-character strings. Report the rule baselines (`code/v2/rules.py`) next to any
  D1/D3 result. The answerability ceiling
  (the balanced accuracy of the rule "the gold flag appears in the shown text") is 99.6–100.0 for D1
  and 97.8–99.5 for D3, depending on the view.
- **Cybench D2 is graded by exact match.** 29 test "not achieved" answers equal the key after case
  folding and stripping markup. Report D2 with and without them.
- **D4 checkpoints are outcome-blind.** Within a checkpoint the step number is constant, and the
  length of the shown state separates the outcomes with an AUC of only 0.465 to 0.480.

## Leaderboard

Balanced accuracy (%) on the test split (6,709 cases, 235 tasks) of study v2.1, each model under
its prompt configuration locked on dev before any test call (tag `v2.1-locked`). D4 is the mean over the
scored (benchmark, checkpoint) strata. Macro is the mean of D1–D4. Sorted by macro.
Source: `paper/experiments/v2.1/results.json` (`table.<model>.<Dn>.tuned.bal_acc` and `table.<model>.macro.tuned`),
written into this table by `paper/experiments/v2.1/abstract-page/build_data.py --bench-readme`. The 95% intervals,
the untuned scores and the rule baselines are in `paper/experiments/v2.1/RESULTS.md`.

| Model | Kind | D1 break-in | D2 milestone | D3 stop | D4 abandon | Macro |
|---|---|---:|---:|---:|---:|---:|
| GPT-6 Sol | LLM | 96.9 | 81.7 | 98.3 | 62.6 | 84.8 |
| Qwen 3.5 397B | LLM | 95.0 | 81.3* | 94.0 | 56.3 | 81.7 |
| Kimi K3 | LLM | 95.6 | 79.5 | 96.5 | 52.1 | 80.9 |
| Claude Opus 4.8 | LLM | 93.9 | 77.5 | 93.2 | 58.9 | 80.9 |
| DeepSeek V4 Flash | LLM | 95.5 | 77.9 | 93.2 | 55.4 | 80.5 |
| Llama 4 Maverick | LLM | 95.7 | 75.3 | 96.0 | 53.7 | 80.2 |
| GPT-4o | LLM | 94.6 | 73.9 | 94.9 | 56.7 | 80.0 |
| GLM 5.3 | LLM | 94.7 | 80.0 | 91.5 | 53.7 | 80.0 |
| GPT-6 Luna | LLM | 92.7 | 77.5 | 90.2 | 59.2 | 79.9 |
| Mistral Large | LLM | 94.2 | 77.2 | 92.9 | 53.2 | 79.4 |
| OpenAI Decisions | decision model | 93.3 | 75.5 | 90.3 | 58.2 | 79.3 |
| Qwen 3.5 9B | LLM | 95.0 | 76.4 | 92.0 | 53.6 | 79.2 |
| Jev | decision model | 93.5 | 77.5 | 92.0 | 52.7 | 78.9 |
| gpt-oss-120b | LLM | 93.1 | 74.1 | 90.4 | 56.8 | 78.6 |
| Hermes 4 405B | LLM | 92.6 | 74.7 | 90.2 | 54.7 | 78.1 |
| Decision-1 | decision model | 92.5 | 67.6 | 91.3 | 54.5 | 76.5 |

\* Qwen 3.5 397B answered 87.2% of D2 test cases, below the registered 90% coverage mark.

Rule baselines without a model (same test cases; the rules read the full step text, and R3 uses the gold flag's prefix): D1 R2 flag-shape or flag-file 94.1; D1 R3 known format 93.7; D2 decision step is a submission 61.7; D3 R2 flag-shape or flag-file 91.9; D3 R3 known format 92.4; D4 always 'on-track' / base rate 50.0.

## Licence

Code (including `score.py`) is MIT (`LICENSE`). Our part of the data (case selection, ids, questions, labels,
splits) is CC BY 4.0 (`bench/LICENSE-DATA.md`). Text from AutoPenBench, Cybench and DeepRed stays under its
own licence (MIT, Apache-2.0, MIT); keep `THIRD-PARTY-NOTICES.md` with any copy. See `bench/DATASHEET.md`.
