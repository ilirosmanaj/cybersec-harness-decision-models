# Field Analysis Report

## Paper Basic Information
- **Title**: Study v2: decision models vs full LLMs at the decision points of penetration-testing agents (review dossier; no manuscript yet)
- **Abstract length**: none. The dossier has no abstract.
- **Full text length**: about 6,000 words (`DOSSIER.md`)
- **Number of references**: 0 formal references. Benchmarks are named in-line.

## Field Analysis

| Dimension | Analysis Result |
|-----------|----------------|
| Primary Discipline | AI security: evaluation of LLM-based offensive-security agents |
| Secondary Disciplines | Machine-learning evaluation methodology, empirical software engineering (benchmark reuse), statistics (pre-registration, clustered inference) |
| Research Paradigm | Positivist, confirmatory (pre-registered hypotheses), with exploratory follow-ups |
| Methodology Type | Quantitative benchmark study: secondary use of released agent trajectories; paired model comparisons; bootstrap and McNemar inference; cost and latency measurement |
| Target Journal Tier | `criteria_binding_unavailable`. Field-general: top-tier security or ML datasets-and-benchmarks track ambition; maturity below |
| Paper Maturity | Pre-manuscript. A study dossier with an internal audit; no related work, no discussion, no writing |

## Target Journal
`criteria_binding_unavailable`. The user named candidate venues in the request, but none is author-confirmed as the target, so no venue-alignment claim is made.

## Coverage

| Part | Status |
|------|--------|
| §1 Pre-registration (question, frozen inputs, H1–H7, measures, analysis, tuning protocol) | read |
| §2 Datasets and ground truth (benchmark table, decision-instance table, external-validity checks) | read |
| §3 Headline results (hypothesis table, analysis notes) | read |
| §4 Pre-paper audit (verdict, confirmations, findings B-1…S-12, claims table, novelty, not-checked list, work order) | read |
| Tables embedded in §1–§4 | read (Markdown text) |
| Figures | none |
| Embedded images | none |
| Appendices | none |
| Linked detail files (`recompute/DIFF.md`, `labels/LABELS.md`, `code/CODE-REVIEW.md`, `release/RELEASE.md`, `NOVELTY.md`, full `RESULTS.md`) | not read: linked from §4 but not part of the dossier. Supply them if the panel should check the detail behind §4 findings. |

## Reviewer Configuration Cards

### Reviewer Configuration Card #1

**Role**: EIC
**Display role**: Journal-Fit Reviewer
**Identity Description**: Senior AI-security researcher with program-committee and editorial experience on LLM-agent evaluation and benchmark papers.
**Review Focus**:
  1. Check whether the stated research question and contribution are distinct from the prior work summarised in the novelty section [§4 "Novelty in brief"].
  2. Check whether the claims table supports a coherent headline once the downgraded claims are removed [§4 claims table].
  3. Check whether the work's maturity (pre-manuscript, open blockers) allows a submission-ready framing, and what is minimally needed [§4 "Suggested order of work"].
**Will particularly care about**: Whether the remaining verified findings (dataset, cost reality, milestone gap) form a contribution strong enough without the abandon and D4 claims.
**Possible blind spots**: Statistical detail of the bootstrap and multiplicity choices.

### Reviewer Configuration Card #2

**Role**: Peer Reviewer 1
**Display role**: Peer Reviewer 1 (Methodology)
**Identity Description**: Statistician specialising in ML evaluation methodology: pre-registration, clustered resampling, multiple comparisons, and validity of benchmark-derived labels.
**Review Focus**:
  1. Check whether the confirmatory analysis is fully specified at freeze, and how post-freeze operationalisations are handled [§1 Hypotheses and Analysis; §4 B-4, M-1].
  2. Check that the inference (task-clustered bootstrap, McNemar on raw accuracy, Holm families) matches the effect measure and the registered families [§1 Measures and Analysis; §4 M-3, S-2, S-5].
  3. Check the construct validity of each decision point's labels and inputs, including D4 checkpoint placement and the D1/D3 string-matching baseline [§2 instance table and sampling; §4 B-3, M-4–M-6, M-10].
  4. Check the cost and latency measurement protocol and its comparability across providers [§1 Measures; §4 M-9, S-4].
**Will particularly care about**: Whether each hypothesis verdict survives under the registered (rather than post-hoc) reading, with intervals rather than point estimates.
**Possible blind spots**: Security-domain realism of the decision points; venue norms.

### Reviewer Configuration Card #3

**Role**: Peer Reviewer 2
**Display role**: Peer Reviewer 2 (Domain)
**Identity Description**: Offensive-security researcher who builds and benchmarks autonomous pentest and CTF agents, familiar with Cybench, NYU CTF Bench, AutoPenBench and their agents.
**Review Focus**:
  1. Check whether D1–D4 correspond to decisions real pentest agents make, and whether CTF flag capture is an adequate proxy [§1 Question; §2 decision table].
  2. Check the handling of benchmark-specific quirks (released logs vs paper numbers, self-reported NYU outcomes, strict Cybench grading, DeepRed annotation) [§2 external-validity checks; §4 M-4, M-10].
  3. Check whether the replication on fresh 2026 agent runs supports generalisation [§4 claims table, replication row; S-6, S-10].
**Will particularly care about**: Whether results on flag-format CTF tasks transfer to real engagements where there is no flag.
**Possible blind spots**: Statistical inference details.

### Reviewer Configuration Card #4

**Role**: Peer Reviewer 3
**Display role**: Peer Reviewer 3 (Cross-disciplinary / Practical)
**Identity Description**: ML-systems and LLM-operations engineer working on model routing, cascades and cost and latency trade-offs in production agent systems.
**Review Focus**:
  1. Check whether the cost and latency comparison reflects how a practitioner would deploy a decision model vs a cheap open LLM [§1 Measures; §3 H4 row; §4 M-9, S-4].
  2. Check whether offline accuracy is linked to in-loop agent outcomes (the abandon controller, the live-loop gap) [§4 M-8, Novelty in brief].
  3. Check who the study assumes benefits from cheaper agent decisions (agent builders, defenders, attackers), who bears costs (benchmark authors whose data is redistributed, model providers), and how dual use and data licensing are addressed [§4 B-1, B-2, S-11].
**Will particularly care about**: Whether the "decision model" product category is a stable object of study, given versioning and pricing changes.
**Possible blind spots**: Benchmark-specific label construction.

## Stakeholder Coverage

Seat: Card #4 (Peer Reviewer 3, Cross-disciplinary / Practical), Review Focus item 3
Check: Who the study assumes benefits from cheaper agent decisions, who bears costs (benchmark data owners, providers), and how dual use and licensing are addressed [§4 B-1, B-2, S-11]
Competence basis: Production deployment experience with agent systems and their operating costs, plus responsibility for data and provider terms in practice.

## Review Strategy Recommendations
- Mode `methodology-focus` runs a two-seat panel: Card #1 (Journal-Fit) and Card #2 (Methodology). Cards #3 and #4 are configured for completeness and become active only if you switch to a `full` review (five seats, adding Domain, Perspective and the fixed Devil's Advocate).
- The dossier already contains an internal audit (§4). Reviewers should test whether the audit's severity ratings and claim statuses are right, not only restate them.
- Tension to expect: the Journal-Fit Reviewer may see enough contribution in the dataset and the cost result, while Methodology may judge that the open post-freeze issues (B-3, B-4) block confirmatory framing.
