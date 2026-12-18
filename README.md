# Decision models in penetration-testing agents

**Status: final (study v2.1).** This repository holds the final, pre-registered study reported in the
paper *Decision Models Versus Large Language Models for the Harness Decisions of Offensive-Security
Agents: A Pre-Registered Evaluation* (Osmanaj, Krasniqi, Fetahaj, Rexha; submitted to IEEE Access).
The release tag is `v2.1-final`. The pre-registration is fixed by the tags `v2.1-freeze` (before
the first model call) and `v2.1-locked` (configurations locked before the test calls).

Can a cheap, fast *decision model* (OpenAI Decisions, Microsoft Decision-1, TypeSafe Jev) make the
in-loop decisions of an autonomous penetration-testing agent as well as a full LLM? The study asks
four questions a harness asks about a run, at points taken from real agent runs of four public
benchmarks (AutoPenBench, Cybench, NYU CTF Bench, DeepRed), and checks every answer against the
benchmark's own labels:

| | Question | Ground truth |
|---|---|---|
| D1 | Did this step capture the flag? | the gold flag appears in the step's output |
| D2 | Was this milestone achieved? | the benchmark's milestone or subtask grade |
| D3 | Can the agent stop now? | a flag capture at or before this step |
| D4 | Will this run fail (abandon it)? | the benchmark's graded outcome of the run |

## Where things are

- `paper/experiments/v2.1/` -- **the study**: pre-registration, datasets, the stored model calls
  (`records/`, git-lfs), results, the clean-clone reproduction check and the audit. Its `revision/`
  folder holds the post hoc analyses added for the paper revision; none changes a registered result.
- `bench/` -- the released benchmark: 7,936 cases with labels, splits and label sources, a standalone
  scorer and a datasheet.
- `code/v2/` -- all study code: adapters (raw benchmark files to episodes), instance building,
  prompts, model calls, scoring and analyses. Standard library only, Python >= 3.13. (The package is
  named `v2` for historical reasons; it runs v2.1.)
- `paper/experiments/v2/` -- only the parts of the exploratory round that v2.1 uses: the raw-data
  pins (`RAW-MANIFEST.json`), the own-cohort run log, the audit that led to v2.1, and v2's results
  and stored calls, from which Supplementary Table S22 (v2 data under v2.1 rules) is recomputed.
- `paper/manuscript/ieee-access/` -- the paper and supplementary material (LaTeX).

Earlier pilots and retired studies are not part of this release; they remain in the git history.

## Reproduce

```sh
export PYTHONPATH=code
python3 -m v2.fetch_raw fetch && python3 -m v2.fetch_raw verify   # raw data at pinned versions (pip install gdown)
for b in autopenbench cybench nyuctf deepred; do python3 -m v2.adapters.$b build; done
python3 -m v2.instances build              # sha256 must match paper/experiments/v2.1/PRE-REGISTRATION.md
python3 -m v2.rebuild --phase main         # every stored request rebuilds byte for byte
python3 -m v2.results21 --latency-phase latency-2   # every registered number, from the stored records; no API calls
python3 -m v2.cascade && python3 -m v2.abandon
(cd code && python3 -m v2.revision21_v2rules)      # Supplementary Table S22
python3 -m unittest v2.test_v2
```

`paper/experiments/v2.1/CLEAN-CLONE-CHECK.md` lists the full sequence and its result. Model calls
for NYU CTF instances are committed without their transcript text (the NYU leaderboard transcripts
carry no licence); `v2.rebuild` regenerates and hash-checks them from the raw download. See
`code/v2/textfree.py`. The own-cohort Cybench runs are not public (`paper/experiments/v2.1/DATASETS.md`).

## License

Code: MIT (`LICENSE`). Our part of the benchmark data: CC BY 4.0 (`bench/LICENSE-DATA.md`).
Third-party text keeps its original license (`THIRD-PARTY-NOTICES.md`).
