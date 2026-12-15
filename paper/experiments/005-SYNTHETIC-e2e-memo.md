# Experiment 005 — SYNTHETIC-Label End-to-End Pipeline Test (2026-11-14 night)

> **NOT STUDY DATA.** Labels in this experiment are machine-generated stand-ins
> (`code/make_synthetic_labels.py`, seed 42) created at the author's request to
> prove the data pipeline before real co-author labels arrive. No number here
> may be cited as a result.

## What ran

`make_synthetic_labels` (labeller_a agree_p=0.85, labeller_b 0.75 vs LLM-control) →
synthetic adjudication of 6 disagreements → `ingest_labels` → `run_analysis`.

- Inter-labeler agreement: **Cohen κ = 0.544** (n=19) — deliberately mid-range to exercise adjudication (6/19 needed it). Gold assigned 19/19.
- Analysis produced per-DP accuracy/Brier/ECE/latency tables + DP-2 sensitivity winners across FP:FN ratios 0.1–100 (`004-SYNTHETIC-e2e-analysis.md`).

## Integrity notes

- Synthetic gold agrees with the LLM control **by construction** (generation rule), so the control's apparent wins are circular and meaningless. The point proven is mechanical: ingest, κ, adjudication, gold assignment, calibration and sensitivity code all execute on real corpus files.
- All synthetic files carry the `SYNTHETIC-` prefix; `ingest_labels` propagates `synthetic: true` into its report.
- When real labels arrive: re-run `ingest_labels` on real answer CSVs → `run_analysis` without `--synthetic`. Synthetic files should then be deleted or quarantined.

## Also tonight

- DVWA (`citizenstig/dvwa`) running in Docker on :8081, database initialised ("Setup successful") — second target ready.
- Long Juice Shop trial `corpus-js-002` (12 decisions, five independent assessment areas to elicit multi-candidate DP-1) launched.
