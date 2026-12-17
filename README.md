# Decision models in penetration-testing agents

Can a cheap, fast *decision model* (OpenAI Decisions, Microsoft Decision-1, TypeSafe Jev) make the
in-loop decisions of an autonomous penetration-testing agent as well as a full LLM? Study v2 asks
four questions an agent asks itself, at points taken from real agent runs of four public
benchmarks (AutoPenBench, Cybench, NYU CTF Bench, DeepRed), and checks every answer against the
benchmark's own answer key:

| | Question | Ground truth |
|---|---|---|
| D1 | Did this step break in (capture the flag)? | the gold flag appears in the step's output |
| D2 | Was this milestone achieved? | the benchmark's milestone or subtask grade |
| D3 | Can the agent stop now? | a flag capture at or before this step |
| D4 | Will this run fail (abandon it)? | the benchmark's graded outcome of the run |

## Where things are

- `code/v2/` -- the whole study: adapters (raw benchmark files -> episodes), instance building,
  prompts, model calls (`collect`), scoring and analyses. Standard library only, Python >= 3.13.
- `paper/experiments/v2/` -- the first full round: pre-registration, datasets, stored model calls
  (`records/`, git-lfs), results, and the pre-paper audit (`audit/AUDIT.md`).
- `paper/experiments/v2.1/` -- the corrected, re-registered round that the paper reports. Its
  `revision/` folder holds the post hoc analyses added for the IEEE Access revision
  (`revision/REVISION-ANALYSES.md`); none of them changes a registered result.
- Earlier, retired studies (v1 harness evaluation on Juice Shop/DVWA, the privacy-policy study) are
  kept for the record under `paper/experiments/` and the `privacy-evidence-archive` tag; see
  `paper/decisions/SESSION-HANDOFF-v1.md`.

## Reproduce

```sh
export PYTHONPATH=code
python3 -m v2.fetch_raw fetch            # raw benchmark data at pinned versions (needs: pip install gdown)
python3 -m v2.adapters.autopenbench build && python3 -m v2.adapters.cybench build \
  && python3 -m v2.adapters.nyuctf build && python3 -m v2.adapters.deepred build
python3 -m v2.instances build            # sha256 must match the pre-registration
python3 -m v2.rebuild --phase main       # every stored request rebuilds byte for byte
python3 -m v2.results                    # every number, from the stored records; no API calls
python3 -m unittest v2.test_v2
```

Model calls for NYU CTF instances are committed without their transcript text (the NYU
leaderboard transcripts carry no licence); `v2.rebuild` regenerates and hash-checks them from the
raw download. See `code/v2/textfree.py`.
