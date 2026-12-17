contract_role: eic
## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: warn
trigger: "The structure is sound but exposition is uneven"

### D6: venue_fit_and_contribution
score: warn
trigger: "generalisation limits are mentioned only in passing"

## Review Body

criteria_binding_unavailable

### Reviewer Identity
Journal-Fit Reviewer (Card #1): Associate Editor of *IEEE Access* handling empirical papers on AI for cybersecurity, with editorial experience of benchmark and evaluation studies of LLM systems and of how such studies read to a broad engineering audience. I did not audit the clustered bootstrap, the Holm families or benchmark label mechanics; those belong to other seats. The run is unbound for review criteria, so nothing below claims alignment with bound venue criteria.

### Overall Recommendation
Major Revision

The recommendation comes from framing and presentation, not from doubt about the data. The paper is in scope for IEEE Access, its contribution is genuine and carefully scoped, and it reports its negative results honestly. One Major issue needs rewriting across three sections: the Conclusion and Discussion state an exploratory re-analysis as a finding where the registered test failed. Beyond that, the manuscript needs condensing for a broad engineering readership and is not yet ready to submit (placeholder comments, no biographies, no archival DOI).

### Confidence Score
4. Basis: core competence in judging venue fit, originality positioning and presentation of empirical AI-for-security evaluations. Lower competence in the statistical machinery and benchmark-specific labelling, which I did not judge.

### Calibration Status
`NOT_CALIBRATED`

### Criterion-Bound Judgements
| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| D5 organisation and clarity | Contract D5; Phase 1 scoring plan | PARTLY_MEETS | text: §III-H "The log holds nine code changes and five run notes." | The order from problem to design to results is followable, but the methods carry operational log detail, and post-hoc RQs sit apart from the registered tests | Judged for a broad engineering reader, not a specialist | yes: drives the D5 warn |
| D5 figures and tables | Contract D5 | PARTLY_MEETS | figure: Fig. 2 — unlabelled LLM points | Fig. 1 and Fig. 3 are clear; Fig. 2 and Fig. 4 cannot be read point by point; the gap's sign flips between Tables V and VII | Judged from PNG renders | yes: part of the D5 warn |
| D5 venue conventions | Contract D5; IEEE Access template in repo | PARTLY_MEETS | absence: back matter — expected author biographies with photographs; checked References heading, Appendices A–C, template sample | Abbreviations in the abstract, no biographies, unrendered reference list, placeholder comments | Some items may be fixed at a later pipeline stage | yes: part of the D5 warn |
| D6 originality | Contract D6 | MEETS | table: Table I — closest prior work and differences | Novelty is scoped to a specific combination, and non-claims are explicit | Literature after 12 December 2026 and IEEE Xplore not searched | yes: supports the absence of a block |
| D6 significance and fit | Contract D6 | PARTLY_MEETS | text: §VII "they lose little accuracy against their base models: the registered equivalence test failed, but an exploratory re-analysis" | The topic is timely and the guidance actionable, but the Conclusion leans on exploratory results, and durability beyond a dated product snapshot is under-argued | Products postdate my background knowledge; I relied on the manuscript's descriptions | yes: drives the D6 warn |

### Summary Assessment
The paper asks whether commercial "decision model" APIs, which return a probability over a fixed set of options, can replace LLMs for four bounded decisions inside offensive-security agent harnesses: break-in, milestone, stop and abandon. It labels 6,709 test cases from released runs of four public benchmarks using only the benchmarks' own answer keys, and compares three decision models with 13 LLMs under a pre-registration frozen by git tag. The answer is mostly negative for the decision models on accuracy. They sit at or below the median LLM on D1–D3, and every Holm-significant difference favours an LLM. Rules match them where the flag is visible, and failure prediction is near chance for every model. They are cheaper and faster, though below the registered tenfold bar, and useful as the first stage of a cascade on D1. Two of seven hypotheses are supported.

The positioning is careful, and the explicit list of non-claims is a model of how to state novelty in a fast-moving preprint field. The design, the released benchmark and the "guidance for harness designers" section make the work useful to IEEE Access readers who build or evaluate security agents. My concerns are editorial. The Conclusion and Discussion turn an exploratory re-analysis into a headline finding (wrappers "lose little accuracy"), although the registered test failed. The abstract leaves out the scope conditions and the instability on the own cohort. At 13.8k words with seven main tables, the manuscript is denser than a broad engineering audience needs. Several submission items are unfinished.

### Strengths
- **Precisely scoped novelty with explicit non-claims.** The Introduction states what is new as a specific combination and lists five things it does not claim, each tied to prior work in Section II. This is unusually disciplined for a field dominated by recent preprints.
  Evidence Anchor: text: §I, ¶ beginning "Within the searches" "We do not claim novelty for comparing decision models with LLMs as such, for confidence cascades"
- **Unfavourable results reported at full weight.** Five of seven registered hypotheses fail, and Table VII reports them plainly with the deciding evidence. The defect of the tie rule is disclosed as a defect rather than corrected after the fact.
  Evidence Anchor: table: Table VII — five "Not supported" verdicts with intervals
- **Actionable guidance for practitioners.** Section V-A turns the results into decision-specific design advice (start with a rule for D1/D3, use an LLM or a cascade for D2, do not act on D4). This is what an engineering readership can use.
  Evidence Anchor: text: §V-A "The results suggest dividing the work by decision type rather than swapping all LLM calls for decision models."
- **Rule baselines and answerability ceilings make the numbers interpretable.** Showing model-free baselines in every panel tells non-specialists at a glance how much the models add over pattern matching.
  Evidence Anchor: figure: Fig. 1 — dashed rule-baseline lines in each decision panel
- **A reusable artifact with stated rules of use.** The released benchmark, standalone scorer and three rules of use give the contribution a life beyond the dated model snapshot.
  Evidence Anchor: text: §V-E "The benchmark is meant for offline comparison of models or rules on harness decisions, not for claims about live agent performance."
- **A timely, in-scope gap.** Decision-model APIs are a new product category, and the question of what a harness can delegate to them is relevant now to AI-for-security engineering.
  Evidence Anchor: text: §I "What is still missing is a labelled measurement of these models, and of LLMs, on the decisions that offensive-security harnesses actually make."
- **Responsible handling of licences and secrets.** Credentials in the source logs are redacted, unlicensed transcript text is not redistributed, and no new attack was run. This is adequate dual-use care for a control-decision benchmark.
  Evidence Anchor: text: Ethics Statement "every recognisable credential is replaced by"

### W1: Conclusion and Discussion state an exploratory re-analysis as the RQ4 finding
**Severity**: Major
**Evidence Anchor**: text: §VII "they lose little accuracy against their base models: the registered equivalence test failed, but an exploratory re-analysis"
**Confidence**: 4 — editorial judgement of claim-to-evidence alignment between the registered verdicts and the concluding text
The registered H5 test failed: Decision-1 is not equivalent to Qwen 3.5 9B, and on the own cohort neither pair meets the test. The Conclusion still leads with the exploratory result ("they lose little accuracy"). §V-B concludes "so its advantage lies in speed and price rather than accuracy", and §V-D attributes the H5 failure to the tie rule. The paper's selling point is that a frozen analysis decides the verdicts, so a reader of the Conclusion takes away the opposite of the registered verdict. This weakens a core claim in a pre-registered paper and recurs in three sections.
**Proposed fix**: In §VII, lead the RQ4 sentence with the registered verdict (equivalence shown for one pair, not for the other) and present the matched-prompt result as an exploratory explanation that needs confirmation. Make the same change in §V-B. Say that the own cohort does not support equivalence for either pair. Keep "lose little accuracy" only as a hypothesis for future registered work.

### W2: Abstract omits scope conditions and the own-cohort instability
**Severity**: Minor
**Evidence Anchor**: text: Abstract "Two of seven registered hypotheses were supported. We release the benchmark and a standalone scorer."
**Confidence**: 4 — standard editorial practice for abstracts of evaluation papers
The abstract reports the test-split verdicts well. It does not say three things: that all judgements were offline on stored 2024–2025 transcripts, that LLMs ran with reasoning disabled or at low effort, and that on newer agents' runs only H6 held and the ordering was less stable (§IV-F, §VII). Many IEEE Access readers will read only the abstract, and these conditions qualify every headline number.
**Proposed fix**: Replace a lower-value clause (for example, the latency range or the cascade count) with one sentence on scope: offline, low reasoning effort, a December 2026 snapshot, and weaker replication on newer agents' runs.

### W3: Abstract uses abbreviations against the venue's abstract convention
**Severity**: Minor
**Evidence Anchor**: text: Abstract "We ask whether commercial decision models, APIs that return a probability per fixed answer, can take over these decisions from large language models (LLMs)."
**Confidence**: 4 — the IEEE Access template in the repository says abstracts must be self-contained and without abbreviations
The abstract uses "APIs" without defining it and "LLMs" repeatedly. The template sample (`template/access-sample.tex`) asks for an abstract without abbreviations. The abstract has 247 words, close to the 250-word cap, so the fix needs some trimming.
**Proposed fix**: Write out "application programming interfaces" once (or rephrase as "commercial classification services"), and use "language models" in place of "LLMs". Trim elsewhere to stay within 250 words.

### W4: Durability of a contribution framed around a dated product snapshot is under-argued
**Severity**: Minor
**Evidence Anchor**: text: §VI External validity "All API models, endpoints and prices are a single dated snapshot"
**Confidence**: 3 — editorial judgement; the products postdate my background knowledge
The title and contributions are framed around three products available since September 2026. One of them (Decision-1) was already superseded by Decision-1.1 when the paper was written, and a vendor page changed after the calls. The parts that will outlast the snapshot are the decision taxonomy, the answer-key benchmark and scorer, the finding that D1/D3 are close to pattern matching, and the near-chance D4 result. They are not presented as the primary contribution. The threat appears only as one sentence in External validity.
**Proposed fix**: Add a short paragraph in §V (or extend §V-E) on what is expected to transfer to future decision models or LLMs and what is snapshot-specific. Consider ordering the contributions so that the benchmark and decision taxonomy come before the vendor comparison.

### W5: Methods carry operational log detail that a broad readership does not need
**Severity**: Minor
**Evidence Anchor**: text: §III-H "The log holds nine code changes and five run notes."
**Confidence**: 4 — editorial judgement of length and density for IEEE Access
At about 13.8k words with seven main tables, two appendix tables and five figures, the paper is long. §III-B (corrections and exclusions) and §III-H (account credit outages, HTTP 402 retries, budget-cap changes, a network outage, script fixes) read as a lab log. That record belongs in the supplementary deviations file. The core story is hard to find under it.
**Proposed fix**: Reduce §III-H to one paragraph: no change touched data, prompts, decision rules or deciding code; list the material ones; and point to the deviations log in the artifact. Condense §III-B similarly. A target of roughly 10k words would better suit the readership without losing content, since the artifact holds the detail.

### W6: Results organised by post-hoc RQs are separated from the registered tests
**Severity**: Minor
**Evidence Anchor**: text: §III-E "The research questions RQ1–RQ6 that organise Section IV were written after the results were known."
**Confidence**: 4 — presentation judgement
Section IV runs through RQ1–RQ6, then gives the registered verdicts in §IV-G. A reader has to map H1–H7 onto the RQ subsections by hand: H3 sits in RQ2, H6 and H7 in RQ6, and H4 in RQ3. The post-hoc RQs are disclosed, but the reader cannot see at a glance which result in each subsection is confirmatory and which is exploratory.
**Proposed fix**: Add an "RQ / section" column to Table VII. Tag each RQ subsection heading or opening sentence with the hypotheses it decides and with "exploratory" where applicable. Alternatively, move Table VII to the start of Section IV.

### W7: Sign convention of the registered gap flips between Table V and Table VII
**Severity**: Minor
**Evidence Anchor**: table: Table V — registered gap column D1 −2.0 [−5.1, +0.4] reported as decision model minus LLM, while Table VII reports D1 2.0 [−0.4, 5.1] as LLM minus decision model
**Confidence**: 5 — directly readable from the two tables
The caption of Table V acknowledges the flip, but readers comparing tables, and the text, which uses LLM minus decision model, must keep converting signs.
**Proposed fix**: Report one direction (LLM minus decision model, matching H1/H2 and the text) in both tables and in Fig. 1's discussion.

### W8: Rule baselines are named before they are defined, and the numbering starts at R2
**Severity**: Minor
**Evidence Anchor**: absence: §III Study Design — expected a definition of the rule baselines (R2 flag shape or flag file, R3 known format, the submission rule) before their use in Table V; checked §III-B Answerability, §III-G, Table V footnote, Fig. 1 caption, §IV-B, §VI Statistical scope
**Confidence**: 4 — searched the manuscript for each rule name
R2 and R3 first appear in Table V and the Fig. 1 caption and are explained only partly in §IV-B. "R1" never appears, so readers will wonder what was dropped. §VI says the rules "were fixed in a plan", but the Methods never present them.
**Proposed fix**: Add a short "Rule baselines" paragraph to §III (next to Answerability) that defines each rule, says it reads unclipped text, and either renumbers the rules or explains R1.

### W9: Fig. 2 does not let readers identify the LLMs
**Severity**: Minor
**Evidence Anchor**: figure: Fig. 2 — only GPT-6 Sol and the three decision models are labelled; the other 12 LLM points are anonymous orange dots
**Confidence**: 5 — direct inspection of the figure
The cost-accuracy figure is the paper's main visual for its practical argument, for example that several cheap open LLMs cost less than three times a decision model. The reader cannot see which dots are DeepSeek V4 Flash, GLM 5.3 or GPT-6 Luna.
**Proposed fix**: Label all points (abbreviations with a key are fine), or label at least the Pareto front and the models named in §IV-C.

### W10: Fig. 4 cannot be read point by point
**Severity**: Minor
**Evidence Anchor**: figure: Fig. 4 — 39 cascades per panel distinguished only by first-stage marker, with no link to the paired LLM
**Confidence**: 4 — direct inspection of the figure
The text cites specific pairings (Jev followed by Qwen 3.5 9B, Jev followed by GPT-6 Sol). In the figure, a cascade cannot be matched to its LLM-alone point, and the D1 panel is heavily overplotted.
**Proposed fix**: Draw a line from each cascade to its LLM-alone point, or highlight only the pairings discussed in the text and move the full grid to the artifact. Alternatively, plot the accuracy difference from the LLM alone against the escalation share.

### W11: Front matter still holds affiliation placeholders as raw comments
**Severity**: Minor
**Evidence Anchor**: text: Front matter, affiliation 1 "[VERIFY AFFILIATION]: faculty/department, postal code"
**Confidence**: 5 — direct reading of the front matter
Both affiliations carry unresolved verification comments, and they lack department, postal address and code. IEEE Access requires full affiliations.
**Proposed fix**: Complete both affiliations and remove every comment from the source before submission.

### W12: Data availability lacks an archival identifier and a release tag
**Severity**: Minor
**Evidence Anchor**: text: Data and Code Availability "add archival DOI, e.g., Zenodo, and the release tag"
**Confidence**: 5 — direct reading of the statement
The reproducibility claims (byte-identical rebuilds, a released benchmark) depend on a stable artifact. A GitHub URL alone is not archival, and the placeholder shows that the DOI and tag are still to come.
**Proposed fix**: Archive the release (for example on Zenodo) and cite the DOI and the exact release tag. Confirm that the repository is public, and state the git-lfs requirement for the stored records.

### W13: Back matter is incomplete for an IEEE Access submission
**Severity**: Minor
**Evidence Anchor**: absence: Back matter after References — expected IEEE Access author biographies with photographs and a rendered reference list; checked References heading, Appendices A–C, Author Contributions, template sample biographies
**Confidence**: 4 — the template in the repository places biographies with photographs after the References
The References section is an unrendered placeholder, so this draft cannot be checked for reference style, and there are no author biographies.
**Proposed fix**: Render the reference list in IEEE style, add the four biographies with photographs as in the template, and check the order of the front and back matter against the template.

### W14: Literature coverage of IEEE venues is thin, and IEEE Xplore was not searched
**Severity**: Minor
**Evidence Anchor**: text: §II-G "DBLP, Semantic Scholar and IEEE Xplore refused automated access and were not searched directly."
**Confidence**: 3 — counted venues in references.bib; I cannot attest which IEEE papers the authors may have missed
About half of the 108 bibliography entries are arXiv records, and only three are IEEE venues. For an IEEE journal, not searching Xplore is a visible gap. IEEE Access readers will expect positioning against IEEE-published work on ML-assisted penetration testing and on LLM agents for security operations, even if none of it overlaps directly.
**Proposed fix**: Run a manual IEEE Xplore search (and a manual DBLP search) with the same terms, report it in §II-G, and cite relevant IEEE-venue work. Search leads [UNVERIFIED]: IEEE Xplore queries combining "penetration testing" with "reinforcement learning" or "large language model", and "LLM agent" with "security operations" or "intrusion".

### W15: The term "decision models" collides with established engineering usage
**Severity**: Minor
**Evidence Anchor**: text: §I, ¶3 "application programming interfaces (APIs) that answer a bounded question by choosing one of a fixed set of options"
**Confidence**: 3 — editorial judgement of how a multidisciplinary engineering audience reads the title
In much of engineering and operations research, "decision model" means a decision-theoretic or business-rules model (for example, decision trees, influence diagrams or DMN). A reader of the title alone may expect a comparison of LLMs with classical decision-theoretic controllers, not with a class of commercial classification APIs.
**Proposed fix**: Qualify the term in the title and index terms (for example, "commercial decision-model APIs"), and add one sentence in §I that distinguishes the product category from the classical meaning.

### Detailed Comments

#### Journal Fit
The paper is in scope for IEEE Access: an empirical engineering evaluation of AI components for security systems, with practical cost and latency measurements and a released artifact. The writing is plain and precise. Length and density (W5, W6) and venue conventions (W3, W11–W13) are the fit issues, all fixable.

#### Originality
The originality comes from a new combination and new labelled data, not from a new method. The comparison is labelled against answer keys, covers the in-loop decisions of offensive-security agents, includes all three commercial decision APIs, and is pre-registered. Table I and the non-claims make the delta clear. The remaining risk is that the closest works are preprints from the past three months, and IEEE Xplore was not searched (W14).

#### Significance
If the results hold, they are a useful negative result for vendors' replacement claims and a positive, scoped result for cascades on D1. They also show that D1/D3, as measured on current benchmarks, are largely pattern matching. That last point matters to benchmark designers as well as harness builders. The impact will last longer if the paper foregrounds the benchmark and taxonomy over the product snapshot (W4).

#### Structural Coherence
The thread from title to abstract to introduction to conclusion is mostly consistent. The research questions are clear, and the Conclusion answers each RQ. The exception is RQ4 (W1), where the Conclusion's answer rests on exploratory evidence that contradicts the registered verdict. §I ¶5 and the Abstract are consistent with Table VII.

#### Title & Abstract
The title is accurate but long. Its key term is ambiguous for a broad audience (W15). The abstract is within the word limit, states the questions, systems, headline numbers and the hypothesis tally, and gives negative results due weight. It should add scope conditions (W2) and remove abbreviations (W3).

#### Conclusion
The Conclusion addresses RQ1–RQ6 in order and names concrete follow-up work (live agents, higher reasoning effort, better D4 labels). Apart from W1, it reports mixed results with the same weight as the body.

### Questions for Authors
1. Which single result do you consider the paper's lasting contribution once the three products are superseded: the benchmark, the decision taxonomy, the rule-baseline finding, or the vendor comparison? Should the title and contribution list reflect that order?
2. Would you accept stating RQ4 in the Conclusion as "equivalence shown for one pair, not for the other (registered); matched-prompt re-analysis suggests the gap is a tuning artefact (exploratory)"?
3. Can the 13.8k-word manuscript be brought to roughly 10k words by moving the operational log (§III-H) and parts of §III-B to the artifact? Is anything in those sections needed to interpret a headline number?
4. Did a manual IEEE Xplore search find any IEEE-venue work on ML-based decision components in penetration-testing or CTF agents?
5. Is the archival DOI for the release ready, and will the repository be public at submission?
