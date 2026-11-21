# Stage 1 Synthesis & RQ Brief — ARS Pipeline Deliverable

Date: 2026-11-14 · Pipeline: academic-pipeline Stage 1 (RESEARCH) · Sources: ADR-000 (Final), Research Plan Summary, literature scan, methodology blueprint, experiments 000–005.

## Research questions (author-confirmed)

- **RQ(a)** How much do decision models help improve the efficiency of an offensive-AI platform?
- **RQ(b)** What are the drawbacks and use cases of decision models in an offensive-AI application?
- **Scoping Q (demoted)** Where does the gap to expert labels indicate fine-tuning headroom?

FINER check: Feasible (single harness, lab targets, 5 arms operational) · Interesting (first decision-point-level evaluation in offensive security) · Novel (no located work does this — gap statement in literature scan) · Ethical (lab-only, authorized-practitioner beneficiaries, full-release with dual-use discussion) · Relevant (harness builders paying LLM prices for bounded judgments).

## What Stage 1 established with evidence

1. Decision models are a real, multi-vendor category as of Sep–Oct 2026 (Jev, OpenAI Decisions, Microsoft Decision-1 — primary sources verified); the archives contain probability outputs and timing measurements. Two providers supplied per-call prices. Calibration requires an independently validated reference, and the control lacks matched per-call timing and price. See the [pilot audit](experiments/pilot-audit/RESULTS.md).
2. PentestGPT's current Supervisor/Executor architecture exposes three swappable decision points (DP-1 next-task, DP-2 finish/continue, DP-5 outcome classification) behind strict schemas; DP-1 is rare in practice because the Supervisor serializes work.
3. The full measurement pipeline works end-to-end on real runs: live trials (Juice Shop; a confirmed SQLi auth-bypass among them) → decision instances → 5-arm replay. Synthetic fixtures exercised the label ingestion and analysis code. The real human answer sheets were blank at the November 20 audit.
4. Early (pre-gold) structure: decision arms concur with the LLM on finish/continue but systematically dissent on outcome classification ("progress" vs self-reported "done") — the study's sharpest open question, resolvable only by expert labels.

## Methodology (one paragraph)

Controlled with-vs-without comparison inside one harness via offline replay over logged, decontextualized decision instances scored by all arms, against blind independent double-labelled expert ground truth (κ-reported, adjudicated), reported as per-decision-point verdicts with calibration metrics and error-cost sensitivity curves; small live A/B for end-to-end cost/time. Pre-registered (v0.1, freeze before unblinding).

## Stage 1 → Stage 2 handoff inventory

RQ Brief (this doc) · Methodology Blueprint v0.1 · Bibliography (seed, 5 pillars; CVE-Bench/PentestEval unread) · Synthesis (this doc) · INSIGHT collection (Research Plan Summary + ADR-000). Venue: IEEE conference first; AdvML-Frontiers @ SaTML (Dec 3, 2026) candidate pending author confirmation.
