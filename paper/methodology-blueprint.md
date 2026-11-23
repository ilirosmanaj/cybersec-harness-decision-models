> **SUPERSEDED — 2026-11-23.** This Stage-1 document describes the original offensive-harness study
> as first scoped (expert double-labelling, DP-1 as a unit of analysis, platform-efficiency claims, a
> November 2026 deadline). That study was abandoned on 2026-11-21
> ([ADR-000](decisions/ADR-000-grilling-record.md)), and the research then moved through a
> privacy-policy detour before returning to cybersecurity on 2026-11-23 with an external-oracle
> design that removes the dependency on expert labels. This file is retained as a record of the
> original framing; for what is current, see the harness-evaluation gate at
> `paper/experiments/harness-eval/PHASE-0-GATE.md`. Read the rest of this document as history.

# Methodology Blueprint — Stage 1 Deliverable (Draft v0.1)

Date: 2026-11-14 · Basis: ADR-000 (Final scope + amendments), Research Plan Summary
RQs: (a) efficiency gains from decision models in an offensive-AI platform; (b) drawbacks & use cases; scoping: fine-tuning headroom per decision point.

## 1. System under test

PentestGPT autonomous agent (`code/pentestgpt` @ `e8b1bb7`, MIT), Supervisor/Executor architecture.
Smoke L1 passed 2026-11-14: `uv sync` in `pentestgpt_agent/`, **118 tests passed, 1 skipped** (live tests excluded).
Isolation note: upstream runs agents with `SandboxPolicy.FULL_ACCESS` — all live runs in a disposable VM/container against local targets only.

## 2. Decision points in scope (from code inventory)

- **DP-1 Next-task selection** (Supervisor chooses `next_task_id` among READY tasks) — choice question.
- **DP-2 Finish/continue** (Supervisor `finish` flag + evidence basis) — predicate/noul question.
- **DP-5 Execution-outcome classification** (settle executor episode → DONE/FAILED/BLOCKED + progress) — choice question.
- DP-3 kind classification and DP-4/DP-6 only if time permits after DP-1/2/5.

## 3. Arms (per decision point, everything else held constant)

1. **LLM control** — as-shipped Supervisor LLM behavior (recorded from traces).
2. **Rules** — deterministic heuristics we author per DP (e.g., FIFO/dependency-order for DP-1; "finish iff no READY/ACTIVE tasks" for DP-2).
3. **Microsoft Decision-1** (`microsoft/microsoft-decision-1`, OpenRouter Decisions API).
4. **TypeSafe Jev** (`typesafe/jev-1.14`, OpenRouter Decisions API).
5. *(If funded before freeze)* OpenAI Decisions API (`gpt-6-luna`).

## 4. Corpus

- Targets: known-vulnerable apps (e.g., OWASP Juice Shop class) + available benchmark tasks; final list after benchmark-paper reads.
- Generate Supervisor episodes with the LLM control harness; log every DP-1/2/5 decision instance with its **decontextualized state** (as presented to backends) + full trace for labelers.
- Offline replay: all arms score the same logged decision instances (no live divergence), then a smaller live A/B (control vs best decision arm) for end-to-end cost/time per solve.

## 5. Ground truth (labelling protocol)

- Labelers: Shqiperim Krasniqi, Blerim Rexha, Enver Hamiti (consent + authorship terms FIRST).
- Independent double labelling, blind to arm outputs and to each other; disagreements adjudicated by the third labeler.
- Semantics: expert-judgment truth ("an expert would have picked this").
- Report pairwise Cohen's κ per DP; target hundreds of instances total, stratified across DPs (power check before freeze: per-DP counts drive CI width).
- Labelling package: instructions, decision-instance cards (decontextualized state + options), no backend outputs shown.

## 6. Metrics

- Decision quality: agreement with adjudicated expert label; per-class breakdown.
- Calibration (decision arms): reliability diagrams, ECE, Brier score vs expert labels.
- Efficiency (RQ(a)): $ per decision, latency p50/p95 per decision; live A/B: cost + wall-clock per solved target.
- Verdicts: **error-cost sensitivity curves** — winner as a function of FP:FN cost ratio per DP; no single-number claims.
- RQ(b) evidence: refusals/failures, wording-sensitivity probes (option-order randomization), malformed-output rate (expected ~0 for typed APIs — verify), integration friction log.
- Scoping (demoted RQ(c)): per-DP gap between best off-the-shelf arm and expert labels = fine-tuning headroom estimate.

## 7. Statistics

- Bootstrap CIs over decision instances (cluster by target/task); pre-register primary metric per DP before unblinding arm results; version-pin all model ids and snapshot question wordings.

## 8. Schedule (deadline ≈ 2026-11-28)

| Days | Work |
|---|---|
| 1–3 | Lit/venue completion, benchmark reads, harness live smoke (L2) in VM, adapters for DP-1/2/5 |
| 3–6 | Corpus generation; labelling package out (consent Day 1) |
| 6–10 | Labels + adjudication; offline replay all arms; live A/B |
| 10–14 | Analysis, sensitivity curves, ARS Stages 2→2.5→3→4→4.5→5 |

## 9. Open items

- LLM control backend choice for the harness (claude/codex episode runner) + its cost accounting.
- Snapshot decontextualization audit (`_supervisor_prompt` — what target identity leaks).
- OpenAI Decisions pricing + funding; IEEE venue/CFP shortlist; benchmark adoption after reads.
