# Stage 1 (RESEARCH): checkpoints passed automatically

Skill: `academic-research-skills:deep-research` v2.12.1, `full` mode, run as the literature base for an
existing, finished empirical study (study v2.1, tag `v2.1-freeze`). No study file was changed and no
experiment was run.

**Authority for every automatic pass below.** The principal author, Ilir Osmanaj, wrote on 2026-12-17
(recorded in `paper/manuscript/ieee-access/pipeline/LEDGER.md`):

> "do most questions in advance and keep writing. I want you to be fully autonomous and when I wake up,
> to have this ready"

He pre-approved the RQ Brief as framed by the orchestrator, the methodology (a literature review), and
continuing through all deep-research checkpoints. No question was shown to anyone; each decision below
was taken by the rule the orchestrator gave and is logged here.

| # | When | Checkpoint (skill) | Decision taken | Rule applied |
|---|---|---|---|---|
| 0 | 2026-12-17 | Routing (Step 1: explicit intent) | `deep-research` `full` mode, entered directly | Orchestrator named the skill and mode |
| 1 | 2026-12-17 | Phase 1: RQ Brief (`research_question_agent`) | Accepted as framed: the study's own RQ1–RQ6 and H1–H7 are presented; **no new RQs**. See `RQ-BRIEF.md` | Brief fixed by orchestrator; RQs belong to the finished study |
| 2 | 2026-12-17 | Phase 1: Methodology Blueprint (`research_architect_agent`) | Narrative/integrative literature review in 7 topic strands; verification by primary page or DOI | Pre-approved methodology (literature review) |
| 3 | 2026-12-17 | Devil's Advocate Checkpoint 1 (RQ clarity, method fit, scope) | PASS. Scope is bounded to 7 strands that map to Introduction, Related Work and Discussion; the risk that a narrative review over-claims novelty is handled by a search-bounded novelty statement in `SYNTHESIS.md` | Pre-approved; concern logged rather than asked |
| 4 | 2026-12-17 | User confirmation before Phase 2 | Confirmed by standing authority | Quote above |
| 5 | 2026-12-17 | Review-form note (#921) | Not shown. Answer recorded: **"narrative or integrative review"** (background and positioning for an empirical paper, not a systematic review). Continue in current mode | Orchestrator rule: "If the review-form note appears: the answer is 'narrative or integrative review'"; skip condition "author already named a review form" also applies |
| 6 | 2026-12-17 | Phase 2: bibliography and source verification | Four parallel verification blocks (A: T1–T2, B: T3–T4, C: T5, D: T6–T7) plus lead-researcher novelty searches (X). 122 sources verified and retained: 76 core, 46 supplementary. 42 verified but not retained. 12 dropped as unverifiable. Gray zone counted as FAIL (anti-pattern 4). Holm 1979 was dropped by block D and then recovered through its zbMATH record | Iron rules of the brief: primary page or DOI for every entry |
| 7 | 2026-12-17 | Phase 2 deviation: corpus size | The brief targeted about 45–70. Because the decision-model literature (Sep.–Dec. 2026) is dense and decides novelty, it was kept, and entries were split into **core** (76, the set to cite) and **supplementary** (46). Logged rather than asked | Brief: "quality over count"; standing authority |
| 8 | 2026-12-17 | Phase 3: synthesis | `SYNTHESIS.md`, per topic: what is known, how v2.1 differs, usable sentences with citations, closest prior work, search-bounded novelty statement. Every citation key in it resolves in `references.bib` (checked by script) | Brief deliverables |
| 9 | 2026-12-17 | Devil's Advocate Checkpoint 2 (cherry-picking, confirmation bias) | **PASS, with revision.** Counter-evidence is reported, not only support: fine-tuned small models beating LLMs (bucher2024finetuned, against our result); positive mid-run failure prediction (wang2026failfast, ruan2026doomed, liang2026stoploss, against reading D4 as "impossible"); decision models matching or beating LLM judges (subramanian2026tojev, chen2026safetyjudges). **Finding:** the RQ Brief's draft gap point "no study compares decision-model APIs with LLMs as judges" was false. It was rewritten in `RQ-BRIEF.md` § 4 (one revision loop). Not Critical: the study's own RQs and results are unaffected; only the novelty wording changes | Skill checkpoint rule; issue resolved within the loop cap |
| 10 | 2026-12-17 | Phase 4: composition | The deliverable set fixed by the orchestrator (RQ-BRIEF, BIBLIOGRAPHY, references.bib, SYNTHESIS, CHECKPOINTS, SEARCH-LOG) replaces the skill's default APA 7.0 report. References are in IEEE style, as the target venue requires | Orchestrator brief overrides skill default |
| 11 | 2026-12-17 | Phase 5: editorial review (self-run) | MINOR REVISION, applied: (a) a synthesis claim echoing li2026jevjudge's read-off/derive boundary is hedged, because D3 still shows a large LLM lead; (b) all 2026 preprints are marked as preprints; (c) vendor figures are marked as vendor claims; (d) the uncited supplementary entries were given a place in the synthesis | Standing authority: Minor → revise |
| 12 | 2026-12-17 | Phase 5: ethics review (integrity) | **CLEARED.** No fabricated source: every entry carries its verification record, and the unverified Barbosa cascade figures are explicitly marked "do not cite". No personal data was sent in requests. Dual-use: the topic is offensive security, but the deliverables hold no exploit specifics, so this is advisory only. AI disclosure: this literature base was compiled with AI assistance (Claude agents running the ARS deep-research skill), and the paper's AI-use statement must say so | Skill ethics rule; nothing Critical, so no stop |
| 13 | 2026-12-17 | Devil's Advocate Checkpoint 3 (strongest counter-argument, "so what?") | **PASS with acknowledged limitations.** Strongest counter-argument: "decision models vs LLMs is already well studied; this is one more domain." Response: the security-agent setting, answer-key labels, three vendors together, D4, pre-registration and the released benchmark are each missing from prior work (search-bounded). The claim is worded narrowly in `SYNTHESIS.md`. Acknowledged limitations: (i) the novelty check depends on searches that could not reach DBLP, Semantic Scholar or IEEE Xplore directly; (ii) the closest works are unreviewed preprints from the last three months; (iii) vendor pages drift (Decision-1.1, TypeSafe update of Dec. 16) | Loop cap (2) respected; remaining issues listed as limitations |
| 14 | 2026-12-17 | Phase 6: final revision | Done (one loop). Remaining items were handed to Stage 2 in `SYNTHESIS.md` § "Concerns to carry into Stage 2" | — |

Nothing was committed: the orchestrator commits. No file outside
`paper/manuscript/ieee-access/pipeline/stage1/` was changed.
