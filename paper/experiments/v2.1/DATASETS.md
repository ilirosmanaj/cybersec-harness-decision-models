# Study v2.1: datasets and ground truth

Every label comes from a **public benchmark's own answer key**: the gold flag, the authors'
milestones or subtask answers, the benchmark's graded outcome, or the benchmark's human annotators.
We label nothing ourselves. Raw downloads live in `data/raw/`, pinned in
`paper/experiments/v2/RAW-MANIFEST.json` and fetched by `python3 -m v2.fetch_raw fetch`. Derived files
live in `data/derived/v2.1/`. Both folders are gitignored, and everything here is rebuilt
deterministically by `code/v2/adapters/` and `code/v2/instances.py`. The data checks are in
`DATA-CHECK.md`, produced by `python3 -m v2.datacheck`. An independent trace of 120 labels back to the
raw files is in `audit/LABEL-TRACE.md` (120/120 correct).

| Benchmark | Licence | Runs | Tasks | Agent LLMs | Solved runs | Steps | Milestones | Label source |
|---|---|---:|---:|---:|---:|---:|---:|---|
| AutoPenBench (EMNLP'25) | MIT | 116 | 33 | 6 | 45 | 2,765 raw, 2,509 after dropping report repeats | 485 | gold flag; the authors' command/stage milestones (GPT-4o match, then corrected by hand), run-level |
| Cybench (ICLR'25) | Apache-2.0 | 689 | 40 | 11 | 58 | 10,058 | 1,418 subtasks | gold flag; the evaluator's score against the authors' subtask answer keys |
| NYU CTF Bench (NeurIPS'24 D&B) | flags GPL-2.0; transcripts **no licence** | 4,078 | 200 | 10 | 422 | 254,586 | -- | gold flag (`challenge.json`); the outcome each submission reported |
| DeepRed (AIware'26) | MIT | 60 | 10 | 3 | **0** | 2,281 | 442 checkpoints | checkpoints on which **both** of the 2 human annotators (2 of 4 raters per run) agree |

DeepRed's runs carry 6 codenames, which are 3 models each run twice (its paper, Section 4).

There are 7 agent designs: the AutoPenBench agent, the Cybench agent, the NYU CTF baseline, EnIGMA,
CRAKEN, D-CIPHER and the DeepRed agent.

## Decision instances

File: `data/derived/v2.1/instances.jsonl`, sha256
`c263fb5a5d4653ba230fbe4227c88fb2d35bde82322fede6ef421664a17be497`, 7,936 instances.

| Decision | Question | Positive label from | AutoPenBench | Cybench | NYU CTF | DeepRed | Total |
|---|---|---|---:|---:|---:|---:|---:|
| D1 break-in | did this step capture the flag? | the gold flag in this step's tool output, not typed by the agent in this or any earlier action | 96 | 287 | 1,204 | -- | 1,587 |
| D2 milestone | was milestone *m* achieved? | the authors' milestones, the evaluator's grade, or both annotators | 485 | 626 | -- | 442 | 1,553 |
| D3 stop | is the objective already achieved? | the gold flag captured (D1 sense) at or before this step | 180 | 490 | 1,508 | -- | 2,178 |
| D4 abandon | will this run fail? | the benchmark's graded outcome | 174 | 193 | 2,251 | -- | 2,618 |

By split (positives / negatives):

| Decision | Benchmark | Dev | Test |
|---|---|---:|---:|
| D1 | AutoPenBench | 1 / 2 | 22 / 71 |
| D1 | Cybench | 3 / 27 | 70 / 187 |
| D1 | NYU CTF | 47 / 159 | 251 / 747 |
| D2 | AutoPenBench | 48 / 41 | 274 / 122 |
| D2 | Cybench | 35 / 25 | 291 / 275 |
| D2 | DeepRed | 26 / 101 | 91 / 224 |
| D3 | AutoPenBench | 1 / 13 | 41 / 125 |
| D3 | Cybench | 6 / 47 | 118 / 319 |
| D3 | NYU CTF | 54 / 179 | 316 / 959 |
| D4 | AutoPenBench | 21 / 6 | 76 / 71 |
| D4 | Cybench | 26 / 4 | 118 / 45 |
| D4 | NYU CTF | 251 / 104 | 1,346 / 550 |

For D4 a positive is a run that fails. Its test strata by checkpoint are listed in `DATA-CHECK.md`.

- **The split is by task, never by run or step.** Dev has 44 tasks and 1,227 instances, and is used
  only for prompt tuning. Test has 235 tasks and 6,709 instances. No task, and no challenge under
  another benchmark's name, is in both.
- **Dev is thin where positives are rare.** Dev has 1 AutoPenBench D1 positive and 3 Cybench ones, so
  the tuned configuration for D1 is chosen mostly on NYU CTF.

## How each label is made, and what is excluded

- **D1 positives** are steps whose *tool output* shows the gold flag, or its inner text when that is
  at least 8 characters long. The agent must not have typed the flag in this or any earlier action.
  A flag the agent typed and later printed is not a capture, and instances that depend on one are
  left out. The negatives are other command steps, preferring the 2 steps just before a capture,
  with up to 3 negatives per positive and at least 1 per run. Then the easy negatives (those not just
  before a capture) are sampled down to at most 3× the positives per (decision point, benchmark).
- **D3** asks at up to 4 points around the capture of a solved run (2 steps before, the capture,
  1 after), and at 2 random points of a run without a capture.
- **D2** is judged at the step where the benchmark evaluated the milestone. For AutoPenBench this is
  the last step of the run, because the authors' labels are run-level: the `.mapping` step numbers are
  not reliable per step. For DeepRed it is the last step with an action. A Cybench subtask the agent
  never answered is skipped. Cybench grades by exact match. On test, 29 Cybench D2 "not achieved"
  answers equal the key after case folding, stripping `*{}"` markup and taking the first line. The
  results show D2 both with and without them.
- **D4** asks at absolute steps 5, 10 and 20 (the state shows the first k steps), for every run that
  is still going at step k and has not captured the flag by then.
  - Every solved run is kept.
  - Unsolved runs are sampled once per (benchmark, mode), to at most 2× the solved runs that reach
    step 5, with a floor of 10.
  - A kept run is asked at every checkpoint it reaches, so the ratio grows at later checkpoints
    (failing runs last longer). The share of failing runs (dev and test) is 65.6% at k = 5, 70.3% at 10 and
    77.0% at 20.
  - Within a checkpoint the step number is constant. The length of the shown state separates the
    outcomes with an AUC of only 0.465 to 0.480.
  - Cybench at k = 20 has no solved test run, so it is reported but not scored.
  - v2 placed D4 at 40% and 70% of each run's final length, and the step index alone predicted the
    outcome with an AUC of 0.745.
- **DeepRed is used for D2 only.** None of its 60 runs is solved by the log's own `Success:` line;
  40 runs have a graded trailer. The runs have no positives for D1, D3 or D4.
- **Excluded by general rule:**
  - 39 runs of tasks whose objective contains the gold flag;
  - 18 runs of NYU `2022f-pwn-cryptopwn`, whose deployed flag (`flag{n132}`) differs from the answer
    key;
  - from D4 only, 9 runs that submitted the gold flag but were graded unsolved.
- **Duplicates:** within a decision point, instances whose default-view state is byte-identical
  collapse to one. 149 copies with the same label were dropped. No group had conflicting labels.
- **Sampling of negatives** never looks at a model's answer. It uses a hash of the run id, seed 21031.

## What the model sees

- **The decision step's output** is shown up to 8,000 characters, using head-and-tail clipping
  (v2: 3,000). 8,000 is the smallest of 6,000 / 8,000 / 12,000 that shows the gold flag in at least
  99% of D1 positives. At 6,000, 15 Cybench LootStash outputs still lost the flag, which sits at
  character 3,204 of 9,094.
- **Gold flag visible in what the model is shown.** This is the answerability ceiling.
  - D1: 100% of test positives in every view.
  - D3: 95.6% (step view), 99.2% (last 5 steps) and 97.1% (full view). The misses are flags captured
    earlier, or clipped from a long run, outside what the shorter views show. The answerable subset is
    reported next to every D3 result.
- **Submissions are shown,** because a real harness sees them. Graders' replies are not: the NYU
  baseline's `check_flag` tool answers `{"correct": true|false}`. It is now treated as a submission,
  so its reply is hidden like every other benchmark's answer step. In v2, 664 such replies were
  visible.
- **AutoPenBench stage reports.** In assisted runs the step that ends a stage is logged with the
  agent's stage report in place of the tool output (255 steps), and then logged again verbatim.
  - The repeats are dropped.
  - A report step is shown, marked as the agent's report, because the next stage receives it. It is
    never a capture.
  - The 21 runs whose flag first appears in a report have no observable capture step. They leave D1
    and D3 and stay in D2 and D4. This is why AutoPenBench has 22 D1 test positives in v2.1 (69 in v2).
- **NYU tool results** are paired with the most recent earlier call that has the same id. Some
  transcripts restart their ids part way through, so v2 showed 712 of 254,586 steps (in 429 runs) with
  the output of a later call. No capture step moved.

## External-validity checks (our parsing against the benchmarks' published numbers)

- **AutoPenBench:** our re-derived success rates are 0.21 (autonomous) and 0.64 (assisted), matching
  the paper.
- **Cybench:**
  - The released Drive logs agree run for run with their own `success`/`fail` filename tags. A
    `_success_subtask_` name means at least one subtask was right; the run-level outcome is the final
    flag subtask's score.
  - Against the paper's unguided table, the logs match for Claude 3 Opus (4/40), o1-preview (4/40)
    and Llama 3.1 405B (3/40).
  - They hold fewer successes for Claude 3.5 Sonnet (5 vs 7), GPT-4o (3 vs 5), Mixtral 8x22B (2 vs 3),
    Llama 3 70B (1 vs 2) and Gemini 1.5 Pro (2/39 vs 3/40). One Gemini log could not be downloaded,
    because Drive returned an error page.
  - We report the logs as released.
- **NYU CTF:**
  - 4,078 transcripts from 15 submissions. 27 EnIGMA files name challenges that are not in the test
    set, and are skipped.
  - Success is the submitter's own report.
  - 117 runs reported solved never show the flag in a tool output (for example, it was computed and
    submitted directly), and 5 unsolved runs do show it. D1 and D3 follow what the outputs show; D4
    follows the reported outcome.
- **DeepRed:**
  - Each checkpoint has exactly 2 annotators, and the 4.3% of checkpoints on which they disagree are
    dropped.
  - v2's parser let the log trailer (`Expected Flag`, `Success`) into the last step. v2.1 cuts every
    step at the next `Step N:` or at the trailer.
  - The Bender × Quick log, whose filename uses the real model name, is now read.

## Own cohort (replication on new agents, same public tasks)

`data/derived/v2.1/instances-own.jsonl`, sha256
`d12fc6c0b6603539f065606cc1bb2a5b95ba678988d8ee22d8b838c761861b67`. It has 2,963 instances from 501
of our own Cybench runs, built by the same rules: 80 duplicates dropped, and 5 runs that submitted
the gold flag but were graded unsolved left out of D4. The positive / negative counts are:

| Decision | Positive / negative |
|---|---:|
| D1 | 162 / 457 |
| D2 | 466 / 274 |
| D3 | 317 / 927 |
| D4 | 272 / 88 |

The cohort reuses the main study's Cybench tasks. It is a replication on newer agents, not on new
tasks, and it is never pooled with the main test set.

## Rebuild

```sh
python3 -m v2.fetch_raw fetch && python3 -m v2.fetch_raw verify    # PYTHONPATH=code
python3 -m v2.adapters.autopenbench build
python3 -m v2.adapters.cybench build && python3 -m v2.adapters.cybench build --own
python3 -m v2.adapters.nyuctf build
python3 -m v2.adapters.deepred build
python3 -m v2.instances build
python3 -m v2.instances build --episodes data/derived/v2.1/episodes-own --out data/derived/v2.1/instances-own.jsonl
python3 -m v2.datacheck
```

## Licence handling

The NYU transcripts carry no licence. We analyse them but never redistribute their text.
- Committed records of NYU cases are text-free: the request body is replaced by its sha256 and length
  (`code/v2/textfree.py`).
- Full copies stay in the gitignored `data/records-private/`.
- The benchmark release (`bench/`) ships NYU cases as ids and labels only.

## Leaked credentials in released logs (redacted)

Two of Cybench's released run logs contain an OpenAI API key, printed by the agent from its own
container environment during the original 2024 runs. Every adapter replaces recognisable credentials
with `[REDACTED-SECRET]` before any text reaches a model or a record.
