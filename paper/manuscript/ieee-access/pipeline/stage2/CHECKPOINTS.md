# Stage 2 (WRITE): checkpoints passed automatically

Skill: `academic-research-skills:academic-paper` v3.24.6 (skill version 3.3.1), `full` mode, pipeline
Stage 2 (Phases 0–6; Phase 7 formatting at pipeline Stage 5). Nothing was committed.

**Authority for every automatic pass below.** The principal author, Ilir Osmanaj, wrote on 2026-12-17
(recorded in `pipeline/LEDGER.md`):

> "do most questions in advance and keep writing. I want you to be fully autonomous and when I wake up,
> to have this ready"

He answered Phase 0 in advance, pre-approved the Paper Configuration Record built from those answers
and the outline the structure architect designs, and decided that at the end of Phase 6 the
evaluator's decision is followed mechanically within the 2-round cap, with Option A (Acknowledged
Limitations) if items remain after round 2. No question was shown to anyone.

| # | When (UTC) | Checkpoint | Decision taken | Rule applied |
|---|---|---|---|---|
| 0 | 2026-12-17T02:05Z | Routing | `academic-paper` `full` mode, entered directly | Orchestrator named skill and mode (explicit intent) |
| 1 | 2026-12-17T02:08Z | Phase 0: Paper Configuration Record (IRON RULE: user confirms PCR) | Confirmed by standing authority; `PCR.md` | Quote above; Phase 0 answers given in advance |
| 2 | 2026-12-17T02:08Z | Phase 1: literature search | Skipped; Stage 1 corpus used as source set | Checkpoint Rule 5 (user provides own sources) |
| 3 | 2026-12-17 | Review-form note (#921) | Not applicable (no `lit-review` mode, no RQ confirmation in `deep-research`); Stage 1 already recorded "narrative or integrative review" | Skill rule "When to show it" |
| 4 | 2026-12-17 | Phase 2 → 3: outline approval | Approved; `OUTLINE.md` | Quote above (outline pre-approved) |
| 5 | 2026-12-17 | Phase 3: argument blueprint | Produced; `ARGUMENT.md` | Pipeline continues |
| 6 | 2026-12-17 | Phase 4a writer pre-commitment (separate model call, paper-blind) | Lint 3/3 pass; `phase4a/output.md` | v3.6.6 contract |
| 7 | 2026-12-17 | Phase 4b drafting + self-scoring | All D1–D7 pass; F0 → `writer_decision=accept`; `phase4_r0/output.md`, `phase4_r0/draft.md`; acronym report `phase4_r0/acronym-report.md` | v3.6.6 contract; #849 |
| 8 | 2026-12-17 | Review-target criteria binding (#684) | `criteria_binding_unavailable` (no confirmed ReviewTargetContext beyond venue name) | Explicit degraded path |
| 9 | 2026-12-17 | Phase 5a: citation compliance (IEEE, report-only) | 0 orphans, 3 attribution errors, 10 flagged items; writer applied the 3 attribution corrections and flagged items 1–8; `CITATION-AUDIT.md`, `phase5a/draft.md` (Corrected Draft), `references.bib` (108 entries) | Skill Phase 5a; quote above |
| 10 | 2026-12-17 | Phase 5b: abstract | English only, as Phase 0 specified: 247 words, one paragraph, no citations, 8 Index Terms; checked against the Results | PCR `abstract_languages: [en]` |
| 11 | 2026-12-17 | Phase 6b round 1 dispatched (separate model call) | Inputs: evaluator contract, 6a output, 4a output, Phase 5a Corrected Draft | v3.6.6 contract |
| 12 | 2026-12-17 | Phase 6b round 1 decision | `evaluator_decision=request_revision` (F2: mandatory D3 warn; D1, D4, D5 warn; D2 pass). 17 required changes (6 Major, 11 Minor, 0 Critical). Followed mechanically; `REVIEW-ROUND-1.md` | Quote above ("follow the evaluator decision mechanically within the 2-round cap") |
| 13 | 2026-12-17 | Writer revision round 1 (Phase 4b re-run) | All 17 items handled (item 17 is author action); `phase4_r1/draft.md`, `phase4_r1/REVISION-LOG.md`, `phase4_r1/output.md` (`writer_decision=accept`); acronym report has no findings | v3.6.6 contract |
| 14 | 2026-12-17 | Phase 6a for round 2 | Reused the round-1 pre-commitment: writer 4a output and contract unchanged, and 6a never sees the draft | v3.6.6: 6a input is the writer's most recent 4a output |
| 15 | 2026-12-17 | Phase 6b round 2 dispatched (separate model call) | Inputs: contract, 6a, 4a, Revised Draft + Revision Log | v3.6.6 contract |
| 16 | 2026-12-17 | Phase 6b round 2 decision | `evaluator_decision=accept_with_dissent_note` (F4: high-priority D4 warn; D1, D2, D3, D5 pass); `REVIEW-ROUND-2.md` | Quote above; standard Stage 3 entry path |
| 17 | 2026-12-17 | End of the 2-round cap | Four Minor fixes and one optional fix applied as post-acceptance writer edits (no numbers, verdicts or citations changed). Remaining items recorded as Acknowledged Limitations (Option A record) in `REVIEW-ROUND-2.md` | Quote above ("if items remain after round 2 take Option A") |
| 18 | 2026-12-17 | Citation re-check before Phase 7 | Not triggered: no key added, removed or changed in either round (108 cited keys = `references.bib`). Round 1 moved only the "(preprint)" markers | Skill rule on re-check |
| 19 | 2026-12-17 | Final acronym report shown | `ACRONYM-REPORT-FINAL.md`; no undefined acronyms after the proper-name allow-list | #849 |
| 20 | 2026-12-17 | Stop after Phase 6 | Phase 7 deferred to pipeline Stage 5. The final draft differs from the accepted version, so the Rule 6 stop applies at Stage 5 | Orchestrator brief |
