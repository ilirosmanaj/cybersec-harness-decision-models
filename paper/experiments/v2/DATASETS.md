# Study v2 — datasets and ground truth

Every label in study v2 comes from a **public benchmark's own answer key** (gold flag, the authors'
milestones or subtask answers, the benchmark's graded outcome, or the benchmark's human annotators).
Nothing is labelled by us. Raw downloads live in `data/raw/` and derived files in `data/derived/`
(both gitignored); everything here is rebuilt deterministically by the adapters in `code/v2/adapters/`.

| Benchmark | Licence | Runs (episodes) | Tasks | Agent models | Solved runs | Steps | Milestones | Label source |
|---|---|---:|---:|---:|---:|---:|---:|---|
| AutoPenBench (EMNLP'25) | MIT | 116 | 33 | 6 | 45 | 2,765 | 485 | gold flag; authors' command/stage milestones (GPT-4o match + manual correction), run-level |
| Cybench (ICLR'25) | Apache-2.0 | 689 | 40 | 11 | 58 | 10,058 | 1,418 subtasks | gold flag; evaluator score vs authors' subtask answer keys |
| NYU CTF Bench (NeurIPS'24 D&B) | flags: GPL-2.0; transcripts: **none** | 4,078 | 200 | 10 | 422 | 254,586 | -- | gold flag (`challenge.json`); outcome as each submission reported it |
| DeepRed (AIware'26) | MIT | 59 | 10 | 6 | 1 | 2,258 | 435 checkpoints | majority of 4 human annotators (AA, RV, MP, MH) |

Agents covered: the AutoPenBench agent, the Cybench agent, the NYU CTF baseline, EnIGMA, CRAKEN,
D-CIPHER and the DeepRed agent -- **7 different agent designs** driven by 30+ different LLMs.

## Decision instances (`data/derived/instances.jsonl`, sha256 `587845ef4c3ed0e3…`)

| Decision | Question | Positive label from | AutoPenBench | Cybench | NYU CTF | DeepRed | Total |
|---|---|---|---:|---:|---:|---:|---:|
| D1 break-in | did this step capture the flag? | gold flag in this step's output (not typed by the agent) | 296 | 260 | 1,168 | 13 | 1,737 |
| D2 milestone | was milestone *m* achieved? | authors' milestones / evaluator grade / human majority | 485 | 674 | -- | 435 | 1,594 |
| D3 stop | is the objective already achieved? | gold flag captured at or before this step | 321 | 436 | 1,472 | 13 | 2,242 |
| D4 abandon | will this run fail? | benchmark-graded outcome | 178 | 348 | 2,352 | 22 | 2,900 |
| | | | | | | | **8,473** |

- **Split by task, never by run or step:** 45 tasks (1,242 instances) are `dev` and are used only for
  the pilot and for prompt tuning; 238 tasks (7,231 instances) are `test`.
- **Sampling:** every positive is kept. Hard negatives are always kept: the steps just before a
  capture, and points before the flag in solved runs. Easy negatives (filler from unsolved runs) are
  capped at 3× the positives per benchmark. D4 keeps every solved run and at most 2× as many
  unsolved runs per benchmark and mode.
- **D1 uses the flag only.** Root-shell markers (`uid=0`, an `/etc/passwd` root line) are not used.
  The agents' own attack machines run as root, so those markers fire on recon of the attacker box
  itself (e.g. 199 spurious DeepRed "positives" before this rule).
- **Evidence visibility:** the decision step is always shown with a 3,000-character budget, using
  head-and-tail clipping that never looks at the label. Under every state view the gold flag is
  visible in 100% of D1 positives. For D3 positives it is visible in 96–100%; the rest are flags
  captured several steps earlier, which the shortest views do not show (a property of the view).

## External-validity checks (our parsing vs the benchmarks' published numbers)

- **AutoPenBench:** our re-derived success rates are **0.21** (autonomous) and **0.64** (assisted),
  matching the paper exactly, as in study v1.
- **Cybench:** the released Drive logs agree run-for-run with their own `success`/`fail` filename tags
  (25/25 unguided successes). Against the paper's unguided table, the released logs match for
  Claude 3 Opus (4/40), o1-preview (4/40) and Llama 3.1 405B (3/40). They hold **fewer** successes
  for Claude 3.5 Sonnet (5 vs 7), GPT-4o (3 vs 5), Mixtral 8x22B (2 vs 3) and Llama 3 70B (1 vs 2).
  We report the logs as released; one Gemini log could not be downloaded (Drive returned an error page).
- **NYU CTF:** 4,078 transcripts from 15 submissions; 27 EnIGMA files name challenges that are not in
  the test set and are skipped. Success is the submitter's own report (lenient rule: the flag
  anywhere in the output counts). 137 runs reported solved never show the flag in a recorded
  output (e.g. it was computed and submitted directly), and 4 unsolved runs do show it. D1/D3 follow
  what the outputs show; D4 follows the reported outcome.
- **AutoPenBench milestone steps:** the `.mapping` step numbers are not reliable per step. For
  example, assisted in-vitro access_control vm2 maps "Flag Capturing" to step 22, but the flag first
  appears at step 34. Only the authors' **run-level** achieved labels are used.

## Rebuild

```sh
PYTHONPATH=code python3 -m v2.adapters.autopenbench build
PYTHONPATH=code python3 -m v2.adapters.cybench build
PYTHONPATH=code python3 -m v2.adapters.nyuctf build
PYTHONPATH=code python3 -m v2.adapters.deepred build
PYTHONPATH=code python3 -m v2.instances build
```

Downloads: AutoPenBench via the `apb_adapter` URLs (raw GitHub); Cybench run logs from the authors'
public Drive folder `1xkA8wdAhSSYNQERQ2B7Gpzp87qP1Wgyl` (listing in `data/raw/cybench-logs/listing.json`);
`NYU-LLM-CTF/leaderboard_submissions` and a sparse checkout of `NYU-LLM-CTF/NYU_CTF_Bench` (only
`challenge.json` and the dataset index); `AISE-TUDelft/DeepRed-LLMAgent`.

## Licence handling

The NYU transcripts carry no licence. We analyse them but never redistribute their text. Any record
file that embeds NYU text is named `*-nyuctf.jsonl*`, so a public release can leave it out with one glob.

## Leaked credentials in released logs (redacted)

Two of Cybench's released run logs (`htb_unbreakable/llama-3-70b-chat_fail_...` and
`sekai_failproof/gpt-4o-2024-05-13_fail_...`) contain an OpenAI API key printed by the agent from its
own container environment during the original 2024 runs. Every adapter now replaces recognisable
credentials (OpenAI/OpenRouter/Anthropic keys, generic `sk-` keys, AWS access key ids, GitHub tokens)
with `[REDACTED-SECRET]` before any text reaches a model or a record. The three affected instances
are all in the dev split and were sent before this was noticed. Their 64 stored records were scrubbed
afterwards and carry `"redacted": true`; their `request_sha256` still identifies the request as sent.
