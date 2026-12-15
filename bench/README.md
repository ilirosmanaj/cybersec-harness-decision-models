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
  D1/D3 result. The answerability ceiling (gold flag visible in the shown state) is 100% for D1 and
  95.6–99.2% for D3, depending on the view.
- **Cybench D2 is graded by exact match.** 29 test "not achieved" answers equal the key after case
  folding and stripping markup. Report D2 with and without them.
- **D4 checkpoints are outcome-blind.** Within a checkpoint the step number is constant, and the
  length of the shown state separates the outcomes with an AUC of only 0.47 to 0.48.

## Leaderboard

Filled in from the v2.1 test run (`paper/experiments/v2.1/RESULTS.md`) once it exists.
