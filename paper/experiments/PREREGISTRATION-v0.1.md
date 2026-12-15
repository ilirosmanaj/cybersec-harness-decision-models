# Pre-Registration v0.1 — Decision Models in an Offensive-AI Harness

Date: 2026-11-14 · Status: DRAFT (freeze before corpus unblinding) · Basis: ADR-000 Final, Methodology Blueprint v0.1

November 20 amendment. The v2 outputs had been inspected before the retrospective [pilot audit protocol](pilot-audit/PROTOCOL.md) was fixed. The hypotheses below remain proposals for a future study using an independent reference. The [matched documentary protocol](MATCHED-EVIDENCE-DESIGN.md) separately specifies the case-level comparison and its precision target.

## Hypotheses

- H1 (efficiency, RQ(a)): At ≥1 of DP-1/DP-2/DP-5, at least one decision-model arm matches LLM-control agreement with expert labels (within bootstrap CI) at ≥10× lower cost per decision and ≥5× lower p50 latency.
- H2 (superiority probe): At ≥1 DP, a decision-model arm *exceeds* LLM-control agreement with expert labels (CI excludes 0 difference). Falsifying H2 still yields the optimization paper (author-committed, ADR-000).
- H3 (calibration): Decision arms' stated probabilities are better calibrated (lower ECE/Brier) than any probability proxy extractable from the LLM control.
- Null framing: verdicts are reported as error-cost sensitivity curves per DP; no arm is declared globally best.

## Primary metrics (pre-registered)

Per DP: (1) agreement with adjudicated gold; (2) ECE + Brier (probabilistic arms); (3) cost $/decision and p50/p95 latency; (4) winner-vs-cost-ratio curve (FP:FN from 0.1 to 100, log steps).

## Arms

LLM control (PentestGPT Supervisor, Claude backend) · rules baseline (per-DP heuristics, frozen before seeing labels) · OpenAI Decisions `gpt-6-luna` · Microsoft Decision-1 `microsoft/microsoft-decision-1-20261009` · Jev `typesafe/jev-1.14-20261014` (pin dated ids from smoke responses).

## Corpus & labels

Self-generated episodes on known-vulnerable apps/benchmarks (list frozen in blueprint update); decontextualized states; blind independent double labelling (Labeller C, Labeller A, Labeller B; pairwise Cohen κ per DP; third adjudicates). Target: hundreds of instances, per-DP counts fixed after pilot κ.

## Exclusions / integrity

- Instances where labelers + adjudicator cannot agree are reported as ambiguous, excluded from accuracy, retained for calibration-with-uncertainty note.
- Refusals/errors by any arm are results (RQ(b)), never silently retried away; one transport retry max, logged.
- Option order randomized per call for decision arms; wording frozen and published.
- Analysis code: `code/analysis.py` (accuracy/Brier/ECE/cost_sensitivity), self-tested 2026-11-14.
