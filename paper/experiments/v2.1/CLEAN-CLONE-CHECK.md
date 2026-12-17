# Study v2.1: clean-clone reproduction check

Run on 2026-12-16/17 (UTC) on a fresh `git clone` of branch `stage1-research-results-pack` at commit
`90df6bd` (the commit that added the v2.1 results), into an empty folder with a new Python 3.13
virtual environment. No file from the working tree was used except the two exceptions listed below.
Scripts, logs and the list of copied Drive logs: `audit/clean-clone/` (`clean21.sh` ran until the Drive stall; `clean21b.sh` resumed it from the verify step).

## Result: pass

| Step | Outcome |
|---|---|
| Raw data fetch (`v2.fetch_raw fetch`) | AutoPenBench files, the four pinned repositories and NYU data fetched from their public sources. Cybench Drive logs: see exception 1. |
| Raw data verify (`v2.fetch_raw verify`) | 0 problems: every repository at its pinned commit, all 249 AutoPenBench files and all 690 Cybench Drive logs equal to their pinned sha256. The Drive hashes were also recomputed by a separate script: 690/690 match. |
| Adapters and instances | `instances.jsonl` sha256 `c263fb5a…be497` and `instances-own.jsonl` sha256 `d12fc6c0…61b67`, both equal to `PRE-REGISTRATION.md`. Per-split label counts equal `DATASETS.md`. |
| Tests | 55 tests, OK (the test count at that commit; 56 now). |
| Request rebuild (`v2.rebuild`) | Every stored request rebuilt byte for byte from the instances and the locked configurations, 0 mismatches: smoke 64, tune 69,287, tune-reason 56,211, main 311,319, abandon-dev 2,472, latency-2 3,228, own 139,727 (582,308 in all). |
| Analyses | `results21` (main and own), `cascade`, `abandon` and the independent recompute rerun from the stored records. |
| Comparison | `git status` in the clone is clean after all of the above: every committed output (RESULTS.md, results.json, RESULTS-OWN.md, results-own.json, CASCADE.md, cascade.json, ABANDON-THRESHOLD.md, the figures, the console logs and the recompute files) was reproduced byte for byte. The independent recompute reports its one known difference (the D2 tie between Jev and OpenAI Decisions for "best decision model"). |

## Exceptions (stated, not hidden)

1. **Cybench Drive logs.** Google Drive throttled the bulk download: after 21 of the 690 logs the
   download stalled for about 90 minutes. The other 669 logs were copied from the working tree's
   `data/raw/` and then checked against the pinned sha256 values in `RAW-MANIFEST.json` (all match), so
   the files used are byte-identical to what Drive serves. Anyone reproducing this should expect the
   Drive download to need several sessions or a Drive API key.
2. **Own-cohort runs** (`data/raw/cybench-own-runs`) are not public and were copied from the working
   tree, as documented in `DATASETS.md`.

## Later commits

The records were made text-free for NYU model output after `90df6bd` (see `POST-FREEZE-CHANGES.md`).
All seven analysis outputs were checked to be byte-identical before and after that change, so this
check also covers the current records.
