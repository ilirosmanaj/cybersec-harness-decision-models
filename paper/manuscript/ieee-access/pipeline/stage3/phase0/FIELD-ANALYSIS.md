# Field Analysis Report (Phase 0)

Produced by the field-analyst role (`field_analyst_agent` protocol), run inline in the dispatching session
on 2026-12-17. Manuscript reviewed: `pipeline/stage2_5/draft.md` (sha256
`b8465e510748ab1b1deecccd43ce31db80e7b3c4d35ab5863d5197e10169c35d`), read-only.

## Paper Basic Information
- **Title**: Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A Pre-Registered Evaluation Against Benchmark Answer Keys
- **Abstract length**: about 250 words
- **Full text length**: about 9,100 words of body text (Stage 2 count); 13,824 words by `wc -w` including tables and appendices
- **Number of references**: 108 entries in the supplied `references.bib`; the rendered reference list in the draft is a placeholder (see Coverage)

## Field Analysis

| Dimension | Analysis Result |
|-----------|----------------|
| Primary Discipline | Computer security: evaluation of LLM-based offensive-security (penetration-testing and capture-the-flag) agents |
| Secondary Disciplines | Machine-learning evaluation methodology (pre-registration, clustered inference, model selection); LLM-as-judge and agent monitoring; cost-aware inference (cascades, selective prediction) |
| Research Paradigm | Quantitative research |
| Methodology Type | Comparative empirical benchmark evaluation (statistical modelling of classifier performance against answer-key labels), pre-registered |
| Target Journal Tier | IEEE Access (author-stated target; track: none given; article type: none given). `criteria_binding_unavailable`: no #683 ReviewTargetContext or #684 binding manifest exists for this run, so no venue-criteria binding is applied |
| Paper Maturity | Pre-submission: complete structure, integrity-checked at Stage 2.5; open placeholders remain (affiliation details, repository DOI, rendered reference list) |

## Target Journal

IEEE Access, as stated by the author in the pipeline brief (venue name only). Track: none given. Article type: none given.
`criteria_binding_unavailable`: there is no author-confirmed #683 ReviewTargetContext and no #684 binding manifest, so the
panel runs unbound and every seat discloses `criteria_binding_unavailable`. The Journal-Fit Reviewer uses the journal's
broad remit as the orchestrator relayed it (technical soundness, originality, presentation, relevance to a broad
engineering audience) as reviewer judgement, not as a bound criteria set.

## Coverage

| Part | Status |
|------|--------|
| Front matter (title, authors, affiliations, contact) | read |
| Abstract and Index Terms | read |
| Section I Introduction | read |
| Section II Background and Related Work (A–G) | read |
| Section III Study Design (A–H) | read |
| Section IV Results (A–G) | read |
| Section V Discussion (A–E) | read |
| Section VI Threats to Validity | read |
| Section VII Conclusion | read |
| Data and Code Availability, Ethics, CRediT, Funding, Conflicts, Use of AI Tools | read |
| Rendered reference list | none (the draft holds only the placeholder comment "Generated from references.bib (IEEE style) at Stage 5"; the supplied `references.bib`, 108 entries, was counted, not read entry by entry) |
| Tables I–VII (markdown text tables) | read |
| Tables A1–A2 (Appendices B and C) | read |
| Figures 1–5 (`figures/fig1_ba_ci.pdf` … `fig5_abandon.pdf`) | read (PDFs rendered to PNG in `stage3/work/figures/` and viewed) |
| Embedded images other than Figures 1–5 | none |
| Appendix A Prompts | read |
| Appendix B Per-Benchmark Balanced Accuracy | read |
| Appendix C Models, Identifiers, Prices and Locked Configurations | read |
| Supplementary artifact (`paper/experiments/v2.1/`, Stage 1 literature base) | not a manuscript part; supplied to reviewers as supplementary material; not read in Phase 0 |

No manuscript part is `not read` or `not readable`, so no readable copy is requested. The rendered reference list does not
exist yet in this draft; reviewers may consult `stage2_5/references.bib`.

Manuscript text aimed at the panel: none found. The draft carries author notes in HTML comments (`[VERIFY AFFILIATION]`,
`[VERIFY: repository public at submission ...]`); they are notes to the authors, not directives to reviewers.

## Reviewer Configuration Cards

### Reviewer Configuration Card #1

**Role**: EIC
**Display role**: Journal-Fit Reviewer
**Identity Description**: Associate Editor of *IEEE Access* (the author-stated target) handling empirical papers on AI for cybersecurity, with editorial experience of benchmark and evaluation studies of LLM systems and of how such studies read to a broad engineering audience.
**Review Focus**:
  1. Check whether the novelty statement is scoped accurately against the closest prior work the authors list [§I, paragraph beginning "Within the searches"; §II-G, Table I].
  2. Check whether the Abstract and Conclusion report the mixed and negative results (two of seven hypotheses supported) with the same weight as the body [Abstract; §VII; Table VII].
  3. Check presentation for a broad engineering readership: length, number and density of tables, figure legibility, and the order of RQ-organised results versus registered tests [§III–IV; Tables V–VII, A1–A2; Figs. 1–5].
  4. Check whether a contribution framed around products available since September 2026 and preprints from September to December 2026 stays useful to readers once those products change [§I, third paragraph; §II-D; §VI External validity].
  5. Check submission readiness of the front and back matter: affiliations, availability statement, AI-use statement, and the reference list [front matter; Data and Code Availability; Use of AI Tools; References].
**Will particularly care about**: Whether a reader outside offensive security can tell, from the Abstract and Introduction alone, what was measured, what the answer is, and why it matters to someone building an agent harness.
**Possible blind spots**: Statistical detail of the clustered bootstrap and Holm families; benchmark-specific label mechanics.

### Reviewer Configuration Card #2

**Role**: Peer Reviewer 1
**Display role**: Peer Reviewer 1
**Identity Description**: Statistician working on machine-learning evaluation methodology, specialising in pre-registered confirmatory analyses, cluster-robust resampling inference, multiple-comparison control, and the optimism introduced by selecting models and prompts on development data.
**Review Focus**:
  1. Check whether the task-clustered bootstrap, the paired differences on shared answered cases, and the three Holm families are specified and applied consistently with the claims made from them [§III-E Statistics; Table IV; §IV-A].
  2. Check whether selecting "best" models and configurations on dev (18 versus 9 configurations; few dev positives in some cells; 0.12-point dev margin for the D1 best LLM) can bias the registered gaps and verdicts [§III-D; §IV-F Prompting; §VI Internal validity].
  3. Check the D4 design: outcome-blind checkpoints, sampling of unsolved runs, the stratified balanced-accuracy mean, and whether label predictability is separable from model ability [§III-B "D4 is outcome-blind"; §III-E Measures; §IV-B D4 paragraph].
  4. Check that H1–H7 are decided exactly by the frozen rules, including the borderline H1 bound and the seed check, and that exploratory re-analyses (e.g., matched default prompts for H5) are kept apart from verdicts [Table IV; Table VII; §IV-A; §IV-D].
  5. Check reproducibility affordances: freeze and lock timing, logged post-freeze changes, the clean-clone check, and the independent recomputation, against the supplementary files [§III-E Registration; §III-H; supplementary `paper/experiments/v2.1/`].
  6. Check the cost and latency measurement design (list versus billed basis on different model sets, one latency window at concurrency 1) and the H4 ratio [§III-F; §IV-C].
**Will particularly care about**: Whether every inferential sentence in the Results is backed by the registered analysis or clearly labelled exploratory, and whether the selection procedure leaves the reported gaps interpretable.
**Possible blind spots**: Whether D1–D4 are the decisions practitioners actually face; deployment economics.

### Reviewer Configuration Card #3

**Role**: Peer Reviewer 2
**Display role**: Peer Reviewer 2
**Identity Description**: Offensive-security researcher who builds and evaluates LLM-based penetration-testing and CTF agents, familiar with CTF benchmark construction and grading (task-level answer keys, subtasks, milestones) and with LLM judges of agent trajectories.
**Review Focus**:
  1. Check whether D1–D4 correspond to decisions that real pentest and CTF harnesses make, and whether the label definitions (gold-flag presence, milestone grades, graded run outcome) capture those decisions [§III-A, Table II; §VI Construct validity].
  2. Check the handling of each benchmark: label sources, exclusions and corrections, NYU self-reported success, the Cybench log discrepancy, and the DeepRed rater labels [§III-B; Table III; §VI Label quality].
  3. Check related-work coverage and accuracy for agent architectures, benchmarks, step judging and mid-run failure prediction, including whether cited findings are represented correctly [§II-A–C, §II-G Table I].
  4. Check whether the guidance for harness designers and the rules for using the released benchmark follow from offline evidence on stored transcripts [§V-A; §V-E].
  5. Check the treatment of contamination for public CTF tasks and writeups [§VI Contamination; §IV-F Own cohort].
**Will particularly care about**: Whether the answer-key labels measure the decision a harness needs (e.g., flag recognition versus progress judgement) and whether benchmark artefacts could drive the rankings.
**Possible blind spots**: Formal properties of the resampling inference; cost modelling beyond list prices.

### Reviewer Configuration Card #4

**Role**: Peer Reviewer 3
**Display role**: Peer Reviewer 3
**Identity Description**: Researcher in cost-aware machine-learning deployment and decision theory (model cascades, routing, selective prediction, cost-sensitive error analysis), with practical background in security-operations tooling and the governance of dual-use security research.
**Review Focus**:
  1. Check whether the cost and latency conclusions carry over to deployment settings: decisions per run, token volumes, provider routing, billed versus list price, and price or version drift [§IV-C; §V-C; §VI External validity].
  2. Check the cascade and abandonment analyses against cost-sensitive decision theory: threshold choice, the asymmetry between a missed stop and an early stop, and whether error costs are quantified or assumed [§III-G; §IV-E; §IV-F Abandoning runs; §V-A].
  3. Check whether the framing and definitions (decision model, balanced accuracy, D1–D4, "cheaper", cascade) are accessible to adjacent-field readers [§I, third and fourth paragraphs; §III-D; §III-E Measures].
  4. Check who the manuscript assumes benefits from cheaper and faster in-loop decisions, who bears the cost, and who is left out, across the guidance, the release and the ethics statement [§V-A; §V-E; Data and Code Availability; Ethics Statement].
  5. Check how vendor dependency and temporal validity (model versioning, the Decision-1.1 successor, shared SDK, one dated price snapshot) bound the practical recommendations [§II-D; §VI External validity; §VI Other].
**Will particularly care about**: Whether the practical recommendations state their cost model and operating assumptions, so a harness designer can tell when they apply.
**Possible blind spots**: Benchmark-specific label mechanics; details of the Holm families.

## Stakeholder Coverage

Seat: Card #4 (Peer Reviewer 3), Review Focus item 4
Check: who the manuscript assumes benefits from cheaper and faster in-loop decisions, who bears the cost, and who is left out, across the guidance, the release and the ethics statement [§V-A; §V-E; Data and Code Availability; Ethics Statement]
Competence basis: the card's identity includes the governance of dual-use security research and security-operations practice, which covers the parties affected by more capable offensive agents and by redistributed benchmark material.

## Review Strategy Recommendations
- The paper is cross-disciplinary (security agents, ML evaluation statistics, cost-aware inference). Coverage: R1 holds the statistics and pre-registration (§III-D–H, §IV), R2 holds the security-agent construct and benchmarks (§II-A–C, §III-A–B, §V-A, §VI), R3 holds deployment economics, decision theory and stakeholders (§IV-C, §IV-E, §V, Ethics).
- Many cited products and preprints date from September to December 2026, possibly after reviewers' background knowledge. Unfamiliarity with a cited item is not evidence that it is wrong; the Stage 1 literature base (`pipeline/stage1/`) records how each source was verified. Reviewers should still check that cited findings are represented as the authors' own records state.
- The study's source files (`paper/experiments/v2.1/`) are the supplementary artifact; reviewers may check manuscript claims against them. `stage2_5/INTEGRITY-REPORT.md` is context only, not evidence of correctness.
- Expected tension: R1 may treat the exploratory re-analyses (H5 matched prompts, seed check, host restriction) as clearly separated, while the DA and R2 may read the Discussion and Conclusion as leaning on them. The synthesizer should check where the exploratory results enter the conclusions.
