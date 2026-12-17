# Paper Configuration Record (Stage 2, Phase 0)

Built by the orchestrator from the Phase 0 answers the principal author gave in advance, and
pre-approved under his standing authority (see `CHECKPOINTS.md`, item 1).

## Paper Configuration Record

| Parameter | Value |
|-----------|-------|
| **Topic** | Whether commercial decision models (OpenAI Decisions API, Microsoft Decision-1, TypeSafe Jev) can make the in-loop decisions of offensive-security (penetration-testing / CTF) agent harnesses as well as general LLMs, at what cost and latency; study v2.1 |
| **Research Question** | Presented as RQ1–RQ6 (post-hoc presentation, `paper/experiments/v2.1/RESEARCH-QUESTIONS.md`); confirmatory tests are the registered H1–H7 (`PRE-REGISTRATION.md`, tag `v2.1-freeze`). Thesis: on four in-loop decisions labelled by the source benchmarks' own answer keys, three decision APIs sit at or below the median of 13 LLMs, are about 8× cheaper and 3.5–5.3× faster, and are best used as the first stage of a confidence cascade on decisions whose answer is visible in the step; mid-run failure prediction is near chance for every model. |
| **Paper Type** | IMRaD (empirical research article, engineering / computer security) |
| **Discipline** | Computer security; AI evaluation (LLM agents) |
| **Target Journal** | IEEE Access |
| **Citation Format** | IEEE (numeric) |
| **Output Format** | Markdown (this stage); LaTeX at pipeline Stage 5 |
| **Body Language** | EN |
| **Abstract** | EN-only: one paragraph, 150–250 words, no citations; 5–8 Index Terms |
| **Word Count Target** | 9,000 words for the body (±10%: 8,100–9,900), excluding references, tables, figure captions, back matter and appendix |
| **Existing Materials** | Finished study v2.1 (`paper/experiments/v2.1/`, all numbers); Stage 1 verified literature base (`pipeline/stage1/`: RQ-BRIEF, SYNTHESIS, BIBLIOGRAPHY, references.bib with 122 verified entries) |
| **Co-Authors** | 4 authors. Ilir Osmanaj (University of Prishtina, ilir.osmanaj@student.uni-pr.edu, corresponding); Shqiperim Krasniqi (University of Prishtina, shqiperim.krasniqi2@student.uni-pr.edu); Kastriot Fetahaj (Kosova Cyber Team, kastriot.fetahaj@kosova-cyber-team.com); Blerim Rexha (University of Prishtina, blerim.rexha@uni-pr.edu). Affiliations written as "University of Prishtina, Prishtina, Kosovo" and "Kosova Cyber Team, Prishtina, Kosovo", both marked [VERIFY AFFILIATION]. CRediT: Osmanaj conceptualization, methodology, software, investigation, data curation, formal analysis, writing – original draft; Krasniqi validation, writing – review & editing; Fetahaj validation, writing – review & editing; Rexha supervision, conceptualization, writing – review & editing |
| **Funding** | No funding: "This research received no external funding." Conflicts of interest: none declared |
| **Style Profile** | null (style calibration skipped) |
| **Citation Verification** | advisory (mark only, default) |
| **Retraction Policy** | advisory (mark only, default) |
| **Operational Mode** | full (pipeline Stage 2: Phases 0–6; Phase 7 at pipeline Stage 5) |

### Per-section word allocation (from the approved outline; D5 tolerance ±15%)

| Section | Target |
|---|---:|
| I Introduction | 1,000 |
| II Background and Related Work | 1,500 |
| III Study Design | 2,200 |
| IV Results | 2,300 |
| V Discussion | 1,100 |
| VI Threats to Validity | 800 |
| VII Conclusion | 250 |
| **Body total** | **9,150** |

### Notes

- Phase 1 (literature search) is skipped: the Stage 1 corpus is the source set (Checkpoint Rule 5). A
  source may be added only if verified the same way (primary page or DOI).
- Numbers come only from `paper/experiments/v2.1/` files (incl. `abstract-page/data/*.json`), rounded
  once from the unrounded value. Every number is traced in `NUMBERS.md`.
- Novelty wording is bounded by `stage1/RQ-BRIEF.md` § 4 and `SYNTHESIS.md` § "Search-bounded
  novelty statement". The paper must not claim novelty for comparing decision models with LLMs as
  such, for confidence cascades, or for decision models inside agents.
- H1–H7 are reported with their registered verdicts (H3, H6 supported; others not). RQ1–RQ6 are
  labelled post hoc. Sensitivity analyses are labelled exploratory. Post-freeze changes are disclosed.
- Mandatory statements: Data and Code Availability, Ethics, CRediT, Funding, Conflicts of Interest,
  AI-use statement; Limitations section; Appendix (prompts, per-benchmark tables, model list with IDs
  and prices).
- Review target / criteria binding (#684): no author-confirmed `ReviewTargetContext` beyond the venue
  name; the run uses the explicit `criteria_binding_unavailable` path and makes no venue-alignment
  claim beyond IEEE Access format rules (abstract length, Index Terms, IEEE references).
- Domain evidence profile: not run (Step 12 skipped).
