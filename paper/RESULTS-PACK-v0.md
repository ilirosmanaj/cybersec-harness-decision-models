# Results Pack v0 — For Morning Paper Discussion (2026-11-15)

Historical pack, superseded on 2026-11-20 by the [retrospective pilot audit](experiments/pilot-audit/RESULTS.md). The agreement table describes historical choices. Human validation is pending.

## Runs (all Docker-local, Claude backend, PentestGPT @ e8b1bb7)

| Run | Target | Status | Episodes | Cost | Wall | Notes |
|---|---|---|---|---|---|---|
| smoke-002 | Juice Shop | decision-limit (by design) | 4 | $0.92 | 99 s | SQLi error on search q |
| corpus-001 | Juice Shop | completed | 14 | $2.82 | 512 s | SQLi auth bypass → admin JWT |
| corpus-js-002 | Juice Shop (5 areas) | completed | 20 | $4.01 | 683 s | 8 tasks done |
| corpus-dvwa-001 | DVWA (admin/password) | completed | 7 | $1.49 | 216 s | Command injection (uid=33) |

## Corpus v2: 46 instances (DP-2 ×25 · DP-5 ×20 · DP-1 ×1), 4 runs, 2 targets

## Gold-independent results (agreement with LLM control)

| DP | Rules | OpenAI Dec. | Decision-1 | Jev | Decision-arm latency | Cost/decision |
|---|---|---|---|---|---|---|
| DP-2 finish? (n=25) | 8/25 | 21/25 | **25/25** | 21/25 | 0.35–0.51 s | ~$0.00008 (OR arms) |
| DP-5 outcome (n=20) | 11/20 | 7/20 | 7/20 | 6/20 | 0.26–0.46 s | $0.00002–0.00003 |
| DP-1 next-task (n=1) | 0/1 | 0/1 | 0/1 | 0/1 | — | — |

DP-5 dissent pattern: decision arms say **progress** where executor self-reports **done** in 11–14/20.
DP-1 diagnosis: across 11 Supervisor decisions (corpus-js-002), snapshot never held >1 ready task — the Supervisor proposes-one/executes-one; multi-candidate routing is structurally rare in this harness.

## Economics sketch (RQ(a) raw material)

- LLM Supervisor+Executor episodes: whole hunts cost $0.92–$4.01; a single Supervisor decision rides inside multi-turn episodes (33k–106k input tokens/run).
- Decision arms: $0.00002–$0.00008 and 0.26–0.51 s per bounded decision on 0.4–2k-token states.
- Correction on 2026-11-20. The previous four-orders-of-magnitude savings estimate compared a bounded call with an entire episode. The historical control has no per-decision cost or time measurement. Platform savings remain unmeasured.

## SYNTHETIC pipeline results (not citable)

κ=0.526 (synthetic labeller_a~labeller_b, n=46), 15 adjudications, full tables in `006-SYNTHETIC-v2-analysis.md`. Purpose: plumbing proof only.

## Decisions for the morning discussion

1. Venue: AdvML-Frontiers @ SaTML (Dec 3, 2026, verified CFP) vs alternatives.
2. Send 46-instance real labelling package (`paper/experiments/labelling-v2-real/`) to Labeller C/Labeller A today; Labeller B adjudicates.
3. Taxonomy framing after DP-1 scarcity (frequency-weighted taxonomy).
4. DP-5 state: excerpt-only (current) vs +executor summary (leaks conclusion) vs +raw tool outputs (costly).
5. Corpus v3 scale: more trials/targets (AutoPenBench Docker tasks candidate) toward hundreds per DP.
6. Freeze pre-registration v1.0 once pilot κ returns.
