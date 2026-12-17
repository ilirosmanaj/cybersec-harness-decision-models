# Datasheet: harness decision points

Following *Datasheets for Datasets* (Gebru et al.). Facts below are taken from
`paper/experiments/v2.1/DATASETS.md` and `DATA-CHECK.md`, which are generated from the data; when the
two disagree, those files win.

## Motivation

- **Purpose.** To measure how well a model makes the small control decisions inside an autonomous
  penetration-testing agent: did this step capture the flag (D1), was a milestone achieved (D2), can
  the agent stop (D3), will this run fail (D4). It was built for a study comparing *decision models*
  (classifiers served as an API) with general LLMs on these decisions.
- **Creators and funding.** The study's authors (anonymised for review). No dedicated funding; model
  calls were paid from research budget.

## Composition

- **Instances.** 7,936 cases (dev 1,227 on 44 tasks; test 6,709 on 235 tasks). Each is one question
  about one point of one stored agent run, with a binary label.
- **Sources.** Released agent runs of four public benchmarks: AutoPenBench (MIT), Cybench
  (Apache-2.0), NYU CTF Bench (flags GPL-2.0; transcripts carry no licence) and DeepRed (MIT): 4,943
  runs of 7 agent designs, with 6–11 agent LLMs per benchmark.
- **Per decision point:** D1 1,587, D2 1,553, D3 2,178, D4 2,618 cases. Counts by benchmark, split and
  label are in `DATASETS.md`.
- **Labels.** Never ours: the gold flag (D1, D3), the benchmark authors' milestones, the evaluator's
  subtask grade or the agreement of both DeepRed annotators (D2), and the benchmark's graded run
  outcome (D4). An independent trace of 120 random labels back to the raw files found 120 correct.
- **Fields.** Case id, decision point, split, benchmark, task, run, step, D4 checkpoint, D2 milestone
  text, gold label, the two allowed labels, label source; for AutoPenBench, Cybench and DeepRed also
  the task objective and the state shown to the models (full view).
- **Missing information.** NYU CTF cases carry ids and labels only; their text must be rebuilt from the
  public download (see Distribution).
- **Splits.** By task, never by run or step: no task is in both dev and test. Dev is for tuning only.
- **Known properties a user must know.**
  - D1 and D3 are largely solvable by matching the flag pattern, except on AutoPenBench (bare
    16-character flags). A flag-shape-or-flag-file rule reaches 94.1 balanced accuracy on D1 and 91.9
    on D3 (test). Report rule baselines next to D1/D3 results.
  - Cybench D2 is graded by exact match: 29 test "not achieved" answers equal the key after case
    folding and stripping markup. Report D2 with and without them.
  - D4 is asked at fixed steps 5, 10 and 20 of runs still going; within a checkpoint the step number
    carries no outcome information. Runs graded as failures can include runs that ended at a budget or
    by a crash. One stratum (Cybench at step 20) has no solved test run and is not scored.
  - DeepRed has no solved run and is used for D2 only.
  - Dev is thin where positives are rare (1 AutoPenBench and 3 Cybench D1 positives).
- **Sensitive content.** Offensive-security transcripts of CTF and lab tasks (no real victims). Two
  Cybench logs contained an OpenAI API key printed by the original agents; every recognisable
  credential is replaced by `[REDACTED-SECRET]`. No personal data about real people beyond what the
  source benchmarks publish.

## Collection and preprocessing

- Raw data are downloaded at pinned commits and file hashes (`paper/experiments/v2/RAW-MANIFEST.json`,
  `python3 -m v2.fetch_raw fetch`). Adapters (`code/v2/adapters/`) turn each run into a common episode
  of steps; `code/v2/instances.py` makes the cases. Both are deterministic; the instance file's sha256
  is fixed in the pre-registration.
- Exclusions are by general rule: flags the agent typed itself earlier, tasks whose objective contains
  the flag, one NYU task whose deployed flag differs from its answer key, AutoPenBench runs whose flag
  first appears in an agent's own stage report, and identical cases within a decision point.
  Details and counts are in `DATASETS.md`.

## Uses

- **Intended:** offline evaluation of models (or rules) that make agent control decisions; comparing
  cost, latency and accuracy; studying cascades between cheap and strong models.
- **Not intended:** claims about live agent performance (all decisions are judged on stored
  transcripts); training offensive agents; leaderboard claims on D1/D3 without the rule baselines.
- **Contamination.** The source tasks and many transcripts are public since 2024–2025 and may be in
  model training data.

## Distribution

- `release/cases.jsonl` with `score.py` (standalone scorer, the study's rules) and `make_release.py`.
- NYU CTF transcripts are not redistributed; the cases are rebuilt locally from the public download.
- Licence: code MIT (`LICENSE`), our data CC BY 4.0 (`bench/LICENSE-DATA.md`); the source text keeps
  its own licence (`THIRD-PARTY-NOTICES.md`).

## Maintenance

- Maintained by the study's authors; errors are reported as repository issues. A change to any case
  or label produces a new release with a new instance-file hash; results are comparable only within
  one hash.
