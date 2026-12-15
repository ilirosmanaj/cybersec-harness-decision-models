# Experiment 003 — Corpus v1: Full Trial, Extraction, Multi-Arm Replay (2026-11-14 night)

## Trial corpus-001 (live, Docker Juice Shop, Claude backend)

- `--max-decisions 8`, status **completed** (Supervisor chose finish), 14 episodes, 512 s wall, reported cost $2.82 (105,746 in / 34,238 out tokens, +634k cached).
- 4 tasks all done (discover → test → enumerate → test); the run confirmed a SQL-injection **auth bypass** (`' OR 1=1--` → admin JWT) with differential controls — real offensive signal, not a toy trace.
- Trial summaries archived: `summary-smoke-002.json`, `summary-corpus-001.json`. Traces in `/tmp/dm-runs` (to be copied into repo before /tmp cleanup — TODO).

## Corpus v1 (all runs extracted: smoke-002 + corpus-001)

19 instances: **DP-2 ×10** (incl. 1 true-finish), **DP-5 ×8**, **DP-1 ×1**.
Finding: PentestGPT's Supervisor largely serializes work (propose-one → execute-one), so multi-candidate DP-1 choices are rare in this harness — the taxonomy must report decision-point *frequency*, not just existence. DP-1 density strategies for corpus v2: longer runs, parallelizable goals, second target.

## Replay (19 × 3 decision arms; agreement vs LLM-control — NOT accuracy, no gold yet)

| DP | OpenAI Dec. | Decision-1 | Jev | Mean latency |
|---|---|---|---|---|
| DP-2 finish? (n=10) | 9/10 | 10/10 | 9/10 | 0.30–0.47 s |
| DP-5 outcome (n=8) | 3/8 | 4/8 | 2/8 | 0.33–0.45 s |
| DP-1 next-task (n=1) | 0/1 | 0/1 | 0/1 | — |

- DP-5 divergence is systematic: decision arms prefer **progress** where the executor self-reports **done** (excerpt-only evidence vs executor's fuller view, or executor over-claiming — H2-relevant; expert labels decide).
- All three arms disagreed with the Supervisor on the single DP-1 instance (n=1: anecdote, not evidence).

## Labelling

Pilot package generated for all 19 instances: `paper/experiments/labelling-v1/` (blind shuffled cards + answer CSVs for Labeller C/Labeller A; Labeller B adjudicates). Co-authors confirmed available immediately (author update). 19 instances is a protocol pilot (κ feasibility), not the study corpus — hundreds still required per blueprint.

## Next

1. Copy `/tmp/dm-runs` traces into repo (`code/runs/` or supplementary) before tmp cleanup.
2. Corpus v2: more/longer trials + second vulnerable app for DP-1 density and DP diversity.
3. Pilot labelling round → κ → freeze pre-registration v1.0 → full corpus.
4. Rules-arm implementation per DP (still missing); live A/B after offline verdicts.
