> **SUPERSEDED — 2026-11-23.** This Stage-1 document describes the original offensive-harness study
> as first scoped (expert double-labelling, DP-1 as a unit of analysis, platform-efficiency claims, a
> November 2026 deadline). That study was abandoned on 2026-11-21
> ([ADR-000](decisions/ADR-000-grilling-record.md)), and the research then moved through a
> privacy-policy detour before returning to cybersecurity on 2026-11-23 with an external-oracle
> design that removes the dependency on expert labels. This file is retained as a record of the
> original framing; for what is current, see the harness-evaluation gate at
> `paper/experiments/harness-eval/PHASE-0-GATE.md`. Read the rest of this document as history.

# Research Plan Summary — Stage 1 Socratic Output (INSIGHT Collection)

Status: **Scope contract accepted 2026-11-14** · RQ(a)+RQ(b) confirmed, RQ(c) demoted · Harness: PentestGPT · Backends: LLM control, rules, OpenAI Decisions, Microsoft Decision-1 · Venue: IEEE conference first · **Hard deadline ≈ 2026-11-28 (2 weeks)** · Labelers named: Shqiperim Krasniqi, Blerim Rexha, Enver Hamiti (consent pending)
Date: 2026-11-14
Pipeline: ARS `ars-full` → `academic-pipeline` Stage 1 (RESEARCH) → `deep-research` socratic mode (Layers 1–5 complete)
Decision record: [ADR-000](decisions/ADR-000-grilling-record.md)

## Research questions (author's own words)

- **RQ(a)** How much do Decision Models help us improve efficiency of an Offensive AI platform?
- **RQ(b)** What are the drawbacks and use cases of decision models on an offensive AI application?
- **Scoping question (demoted RQ(c))** At which decision points does the gap between off-the-shelf decision models and expert labels indicate headroom that fine-tuning could plausibly close? (Answered from evaluation data; no training in v1. Bridge to candidate Paper 2.)

## Settled direction (all Draft until explicit acceptance)

| Dimension | Position |
|---|---|
| Claim shape | Per-decision-point verdict map, not a blanket "decision models are a must" |
| Primary metric framing | Error-cost terms, published as sensitivity curves over error-cost ratios |
| Headline measures | Efficiency: cheaper hunt, faster hunt (cost per solve, wall-clock), plus per-point decision quality vs ground truth |
| Audience | Offensive-AI harness builders (vendors dropped) |
| Novelty stake | First offensive-security decision-point taxonomy + systematic evaluation of decision models in cybersecurity |
| Harness | One harness, controlled, with vs without decision models (which harness: TBD) |
| Corpus | Self-generated with test harnesses against known-vulnerable apps + available public benchmarks |
| Decision inputs | Decontextualized (endpoint + params + body; no target identity) — faithful to the author's harness design |
| Ground truth | Expert-judgment labels ("an expert would have picked this"), independent double labelling, blind, adjudicated, Cohen's κ reported; two colleagues to recruit; hundreds of decisions |
| Negative-result commitment | Author will publish the honest optimization-only result if accuracy never beats a well-prompted LLM |
| Ethics boundary | Lab/benchmark targets only; beneficiaries are authorized pentest practitioners; study does not attack real applications (verbatim re-confirmation pending) |
| Fine-tuning | Deferred — candidate Paper 2; v1 is evaluation only |

## Known limitations to disclose (from Layer 4)

- Single-harness lineage limits taxonomy generality.
- Decontextualization reduces but does not eliminate benchmark contamination (parameter/payload fingerprinting).
- Decision-model vendor claims (speed/cost/calibration) are unverified vendor assertions until measured; Microsoft Decision-1 awaits primary-source verification.
- Decision-model API access asserted by author, not yet demonstrated in-repo.

## Remaining grill decisions before Stage 1 full research phase

1. RQ(c) resolution + RQ confirmation (this summary).
2. Which single harness (Ares 3.3 coverage-ledger lineage vs minimal clean-room)?
3. Which decision-model backends in v1 (subject to demonstrated access)?
4. Open release: code / labelled dataset / traces — Assail IP boundary?
5. IEEE venue + deadline?
6. Scope-contract verbatim acceptance (incl. ethics boundary) → ADR-000 Draft → Final for settled items.
