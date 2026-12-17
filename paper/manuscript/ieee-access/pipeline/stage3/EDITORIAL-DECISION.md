# Editorial Decision Package

## Calibration Resolution

`calibration_status: NOT_CALIBRATED`

Current runtime boundary: this package is not upgraded from a candidate or prose-named profile. `PROFILE_MEASURED` stays unavailable until a closed profile artifact and replay validator bind the exact target fields to the completed panel's `execution_topology_sha256`. Every seat card also reports `NOT_CALIBRATED`.

## Manuscript Information

- **Title**: Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A Pre-Registered Evaluation Against Benchmark Answer Keys
- **Target journal**: IEEE Access (author-stated; track and article type not given)
- **Manuscript ID**: not available
- **Submission Date**: not stated in the manuscript
- **Decision Date**: 2026-12-17
- **Review Round**: Round 1
- **Manuscript reviewed**: `pipeline/stage2_5/draft.md`; roadmap base `pipeline/stage3/base/draft.anchored.md` (sha256 `de7a44214f79cb5e593a18a7275e200c0be57e57eb63ce0e2f8add0874b4e9e6`), block manifest sha256 `4708f7700eeb97537bbccb630f830eb0df43e133ff69a2d6241036e290eb72e5`
- **Contract**: `reviewer/reviewer_full/v2` (mode `reviewer_full`, sprint synthesizer protocol v3.6.2), panel size 5
- **Criteria binding**: unbound. All five cards (EIC, R1, R2, R3, DA) disclose `criteria_binding_unavailable`. This package makes no claim of alignment with bound venue criteria; the Journal-Fit Reviewer's references to IEEE Access conventions are reviewer judgement.

## Review Panel Provenance (#540/#740)

- **Typed artifact**: `pipeline/stage3/provenance/panel-provenance.json` (carrier `pipeline/stage3/provenance/panel-carrier.json`, status `valid`)
- **Artifact SHA-256**: `32a6df02ba3cd4bb9b535b6830ee0b79b605dfbd6a6ce06013c848b6b12ae20e` (recomputed from the raw bytes at synthesis; matches the carrier)
- **Panel ID**: `v2.1-paper-stage3-round1`
- **Normalized manifest SHA-256**: `f588bff34280eb0ac438ab4fdac226080d9d2749eb82d03bdabb74e37d402df5`
- **Execution topology SHA-256**: `d7edaf799112384291dd1d4a83a5732ed2997054dd2edec7001aab82f146522d`
- **Fresh-context scope**: `within_panel_attempt_only` (does not compare retries or prior rounds)

| Seat | Role ID | Actor type | Context ID | Peer outputs visible | Model family | Provider | Human reviewer ID |
|---|---|---|---|---|---|---|---|
| EIC | eic | model | stage3-round1-eic-phase1-subagent+phase2-subagent | false | anthropic-claude | anthropic | unknown (null) |
| R1 | methodology | model | stage3-round1-methodology-phase1-subagent+phase2-subagent | false | anthropic-claude | anthropic | unknown (null) |
| R2 | domain | model | stage3-round1-domain-phase1-subagent+phase2-subagent | false | anthropic-claude | anthropic | unknown (null) |
| R3 | perspective | model | stage3-round1-perspective-phase1-subagent+phase2-subagent | false | anthropic-claude | anthropic | unknown (null) |
| DA | da | model | stage3-round1-da-phase1-subagent+phase2-subagent | false | anthropic-claude | anthropic | unknown (null) |

| Provenance axis | Status (`true` / `false` / `unknown`) |
|---|---|
| Role-separated | true |
| Within-panel invocation-context separation | true |
| Blind to peer outputs | true |
| Model-family distinct | false |
| Provider distinct | false |
| Human-reviewer distinct | false |

- **Binary independence claim**: Not computed (`independence_claim: not_computed_from_personas`). Persona or role diversity proves only `role_separated`; the panel is not relabelled as independent.
- **Correlated-error disclosure**: All model-executed review seats used one model family; role separation does not remove correlated-error risk.

## Mechanical Decision (Sprint Contract Synthesizer Protocol, three steps)

**Binding check.** Explicitly unbound run: all five cards carry `criteria_binding_unavailable`; no #684 markers are expected and none were reconstructed.

**Step 1 — Role-scoped scoring matrix.** Only assessed scores from seats in each dimension's `eligible_roles` count; ineligible `not_assessed` values are excluded from numerator and denominator.

| Dimension | Priority | Eligible seats | Assessed scores | Audit verdict |
|---|---|---|---|---|
| D1 methodology_rigor | mandatory | methodology (R1) | R1 warn | warn |
| D2 domain_accuracy | mandatory | domain (R2) | R2 block (block_class repairable) | block |
| D3 argumentative_coherence | mandatory | da, methodology (DA, R1) | DA block (block_class repairable); R1 warn | block |
| D4 cross_disciplinary_relevance | high | perspective (R3) | R3 warn | warn |
| D5 writing_and_structure | normal | eic (EIC) | EIC warn | warn |
| D6 venue_fit_and_contribution | mandatory | eic (EIC) | EIC warn | warn |

No dimension is unassessed. No seat declared a fatal block.

**Step 2 — Failure conditions.**

| Condition | Severity | Quantifier | Expression | Per-dimension evaluation | Fired |
|---|---|---|---|---|---|
| F1 | 95 | any | any mandatory dimension has a fatal block | D1, D2, D3, D6: no fatal block (D2 and D3 blocks are repairable) | false |
| F2 | 90 | any | any mandatory dimension scores 'block' | D2: R2 block (1 of 1) → true; D3: DA block (≥1 of 2) → true | true |
| F3 | 70 | majority | two or more mandatory dimensions score 'warn' or worse | D1 (n=1, owner R1 warn) true; D2 (n=1) true; D3 (n=2, both seats warn or worse: DA block, R1 warn) true; D6 (n=1) true → 4 dimensions ≥ 2 | true |
| F4 | 60 | any | any high-priority dimension scores 'block' | D4: R3 warn → false | false |
| F5 | 40 | any | any dimension scores 'warn' or worse | every dimension is warn or block | true |
| F0 | 10 | all | every dimension scores 'pass' | no dimension passes | false |

**Step 3 — Precedence.** Fired: F2 (90), F3 (70), F5 (40). Highest severity is F2, whose action is major revision. No DA CRITICAL IDs exist, so the DA adjudication line is empty and no DA-versus-accept marker applies.

dimension_verdicts: [D1=warn, D2=block, D3=block, D4=warn, D5=warn, D6=warn]
fired_conditions: [F2, F3, F5]
da_critical_adjudications: []
editorial_decision=major_revision

**Cross-model decision check (#518)**: the cross-model blind decision check did not run (no consent was given for it in this run); this is a single-model decision.

---

## Part 1: Editorial Decision Letter

Dear Authors,

Thank you for submitting your manuscript "Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A Pre-Registered Evaluation Against Benchmark Answer Keys" to IEEE Access. It was reviewed by five role-separated seats: a Journal-Fit Reviewer, three peer reviewers (methodology, domain, cross-disciplinary perspective) and a Devil's Advocate. Their execution provenance is reported above and is not reduced to a binary independence claim; all seats ran on one model family.

### Decision: Major Revision

The decision follows mechanically from the review contract: two mandatory dimensions scored `block`, both marked repairable (D2 domain accuracy by the domain reviewer; D3 argumentative coherence by the Devil's Advocate). All four scoring reviewers each recommend Major Revision, so the contract outcome and the recommendation matrix agree. No reviewer found a fatal flaw, and every seat credits the pre-registration, the honest reporting of unfavourable verdicts, the rule baselines and the reproducibility package.

### DA-CRITICAL Adjudication

The Devil's Advocate's CRITICAL table is empty: the DA card states that each of its challenges "can be fixed by narrowing the claims, rewording the guidance or adding an analysis the stored data already allow" and that "there is no CRITICAL row". There is therefore nothing to adjudicate as VALIDATED, REJECTED or UNRESOLVED, and the audit line lists no IDs.

The DA's five MAJOR rows are not DA-CRITICAL and do not create sub-claims; each was matched to a sub-claim raised by a non-DA seat and copied into that roadmap item's `corroborating_sources` (it never changes `agree`, the consensus label or the obligation class):

| DA row | DA challenge (short) | Non-DA sub-claim it corroborates | Roadmap item | Note |
|---|---|---|---|---|
| M1 (major, conf 5) | The "all 20 Holm-significant differences favour an LLM" headline is 10 Decision-1 D2 tie-rule cells plus 9 GPT-6 Sol comparisons | SC-20 (R1 W1) | REV-18 | DA's remedy (break the 20 down by pair) is carried in the action |
| M2 (major, conf 4) | The D2 guidance conflicts with Table VI (Jev equals the median LLM on D2) | SC-37 (R2 W3) | REV-33 | DA's remedy (state D2 guidance by required accuracy) is carried in the action |
| M3 (major, conf 4) | A decision model as "second line" where rules fail is contradicted by the AutoPenBench D1 point estimates | SC-40 (R2 W6, minor) | REV-36 | DA major beside R2 minor; not a dispute (the DA is not one of the four) |
| M4 (major, conf 4) | Per-decision price is never shown to matter against agent run cost | SC-44 (R3 W2) | REV-40 | DA's narrowing alternative recorded in the action |
| M5 (major, conf 4) | D1/D3 are argued as harness decisions although grader replies are hidden; §I motivates D1 with exploitation legitimacy | SC-30 (R2 W1) | REV-27 | The grader-reply scope point has no non-DA counterpart; carried in REV-27's action for author response, not as a separate sub-claim |

DA Minor issues 1, 3, 4 and 6 corroborate SC-3, SC-37, SC-27 and SC-21 respectively. DA Minor issues 2, 5 and 7 match no non-DA sub-claim. They are folded explicitly, as uncounted DA-only rows, into REV-2 (SC-4: issues 2 and 5) and REV-23 (SC-26: issue 7), and the authors should answer them there.

### Reviewer Summary

| Reviewer | Role | Recommendation | Confidence |
|----------|------|---------------|------------|
| Journal-Fit Reviewer (EIC) | Associate Editor, IEEE Access, empirical AI-for-cybersecurity evaluation | Major Revision | 4 |
| Reviewer 1 (R1) | Statistician, ML evaluation methodology, pre-registration, resampling, multiplicity | Major Revision | 4 |
| Reviewer 2 (R2) | Offensive-security researcher, LLM pentest and CTF agents and benchmarks | Major Revision | 4 |
| Reviewer 3 (R3) | Cost-aware ML deployment, decision theory, security operations, dual-use governance | Major Revision | 4 |
| Devil's Advocate (DA) | Fixed adversarial seat | N/A — findings only | N/A — per-finding only |

Confidence is each seat's self-reported scope and uncertainty disclosure only; it was never used to weight, count or resolve anything below.

### Step 1a — Reviewer Summary Matrix

| Dimension | Journal-Fit Reviewer | R1 (Methodology) | R2 (Domain) | R3 (Cross-disciplinary) |
|-----------|----------------------|-------------------|-------------|------------------------|
| Overall Recommendation | Major Revision | Major Revision | Major Revision | Major Revision |
| Contract scores | D5 warn, D6 warn | D1 warn, D3 warn | D2 block (repairable) | D4 warn |
| Confidence / scope disclosure | 4 — venue fit, originality, presentation; did not audit statistics or label mechanics | 4 — design, resampling, multiplicity, selection; checked supplement; did not judge label mechanics or economics | 4 — benchmarks and agent line; late-2026 sources checked only against Stage 1 records | 4 — deployment economics, error costs, stakeholders; less certain on prevalence magnitude |
| Key Strengths | Scoped novelty with explicit non-claims; unfavourable results at full weight; actionable guidance; rule baselines; reusable artifact; timely gap; licence and secret handling | Time-stamped freeze/lock incl. deciding code; dependence-aware inference; deviations reported against interest; verified reproducibility; D4 leak repaired; honest H1 seed check | Answer-key labels with careful provenance; rule baselines and ceilings; discrepancies disclosed; D4 leak removed; accurate related work | Vendor claims tested; route-by-decision-type insight; billed vs list cost; placement in cascade/selective-prediction tradition; responsible release; bounded D4 claim |
| Key Weaknesses | (→ Step 1b) W1–W15: 1 Major, 14 Minor | (→ Step 1b) W1–W9: 3 Major, 6 Minor | (→ Step 1b) W1–W7: 3 Major, 4 Minor | (→ Step 1b) W1–W8: 3 Major, 5 Minor |
| # of Questions | 5 | 4 | 5 | 5 |
| # of Minor Issues (separate list) | 0 (all as W-items) | 2 | 2 | 1 |

Devil's Advocate (not in the matrix by design): D3 block (repairable); CRITICAL 0, MAJOR 5 (M1–M5), Minor issues 7.

### Step 1b — Weakness Sub-Claim Inventory

Severity and confidence are transported from the cards. Rows are listed only for seats that spoke to a sub-claim; every seat not listed for a sub-claim is `not-mentioned` (silence, not opposition). DA rows are shown for visibility and are never counted. Unnumbered "Minor Issues" entries are cited by card position (R1 Minor issues 1–2 as ordinals 10–11; R2 Minor issues 1–2 as ordinals 8–9; R3 Minor issue as ordinal 9; DA Minor issues 1–7 as ordinals 6–12).

| sub_claim_id | parent_weakness | reviewer_id | position | evidence_pointer | severity | confidence |
|---|---|---|---|---|---|---|
| SC-1 | EIC W1 / R1 W3: RQ4 conclusion vs registered H5 | EIC | raised | text: §VII "they lose little accuracy against their base models: the registered equivalence test failed, but an exploratory re-analysis" | major | 4 |
| SC-1 | (same) | R1 | corroborated | text: §VII "they lose little accuracy against their base models" and "places both pairs within ±3 points on the main split" | major | 4 |
| SC-2 | EIC W1 / R1 W3: own-cohort H5 failure omitted | EIC | raised | W1 proposed fix "Say that the own cohort does not support equivalence for either pair" | major | 4 |
| SC-2 | (same) | R1 | corroborated | W3 "The Conclusion leaves out the own-cohort result reported in §IV-F, where H5 fails for both pairs" | major | 4 |
| SC-3 | EIC W1 / R1 W3: tie-rule attribution rests on post hoc analysis | EIC | raised | W1 "§V-D attributes the H5 failure to the tie rule" | major | 4 |
| SC-3 | (same) | R1 | corroborated | W3 "The same analysis is the basis for the causal attribution of the failure to the tie rule" | major | 4 |
| SC-3 | (same) | DA | raised | Minor issue 1: text: §IV-D, ¶2 "The Decision-1 result traces to one tuned configuration." | minor | 4 |
| SC-4 | EIC W2: Abstract omits scope conditions and own-cohort instability | EIC | raised | text: Abstract "Two of seven registered hypotheses were supported. We release the benchmark and a standalone scorer." | minor | 4 |
| SC-5 | EIC W3: abbreviations in Abstract | EIC | raised | text: Abstract "We ask whether commercial decision models, APIs that return a probability per fixed answer, …" | minor | 4 |
| SC-6 | EIC W4 / R3 W6: transferable vs snapshot-specific not argued | EIC | raised | text: §VI External validity "All API models, endpoints and prices are a single dated snapshot" | minor | 3 |
| SC-6 | (same) | R3 | corroborated | text: §V-A, ¶2 "Jev followed by Qwen 3.5 9B matched the LLM alone" | minor | 4 |
| SC-7 | EIC W4: contribution ordering | EIC | raised | text: §VI External validity (as SC-6) | minor | 3 |
| SC-8 | EIC W5: operational log detail in Methods | EIC | raised | text: §III-H "The log holds nine code changes and five run notes." | minor | 4 |
| SC-9 | EIC W6: post hoc RQs separated from registered tests | EIC | raised | text: §III-E "The research questions RQ1–RQ6 that organise Section IV were written after the results were known." | minor | 4 |
| SC-10 | EIC W7: sign convention Table V vs VII | EIC | raised | table: Table V registered gap column vs Table VII | minor | 5 |
| SC-11 | EIC W8: rule baselines undefined | EIC | raised | absence: §III Study Design — rule definitions; checked §III-B, §III-G, Table V footnote, Fig. 1, §IV-B, §VI | minor | 4 |
| SC-12 | EIC W9: Fig. 2 unlabelled | EIC | raised | figure: Fig. 2 | minor | 5 |
| SC-13 | EIC W10: Fig. 4 unreadable point by point | EIC | raised | figure: Fig. 4 | minor | 4 |
| SC-14 | EIC W11: affiliation placeholders | EIC | raised | text: Front matter "[VERIFY AFFILIATION]: faculty/department, postal code" | minor | 5 |
| SC-14 | (same) | R3 | corroborated | Minor Issues: "author placeholders in HTML comments (affiliation and repository DOI)" | minor [SEVERITY-SOURCE: letter-fallback] (section band) | 4 [CONFIDENCE-SOURCE: report-level] |
| SC-15 | EIC W12: no archival DOI or release tag | EIC | raised | text: Data and Code Availability "add archival DOI, e.g., Zenodo, and the release tag" | minor | 5 |
| SC-15 | (same) | R1 | corroborated | Detailed Comments → Reproducibility: "The repository URL still carries an author note about public availability and an archival DOI" | minor [SEVERITY-SOURCE: letter-fallback] | 4 [CONFIDENCE-SOURCE: report-level] |
| SC-15 | (same) | R3 | corroborated | Minor Issues (as SC-14) | minor [SEVERITY-SOURCE: letter-fallback] (section band) | 4 [CONFIDENCE-SOURCE: report-level] |
| SC-16 | EIC W13: back matter incomplete | EIC | raised | absence: Back matter after References — biographies, rendered reference list | minor | 4 |
| SC-17 | EIC W14: IEEE Xplore not searched | EIC | raised | text: §II-G "DBLP, Semantic Scholar and IEEE Xplore refused automated access and were not searched directly." | minor | 3 |
| SC-18 | EIC W15 / R2 W7: 'decision model' term collides with established usage | EIC | raised | text: §I, ¶3 "application programming interfaces (APIs) that answer a bounded question by choosing one of a fixed set of options" | minor | 3 |
| SC-18 | (same) | R2 | corroborated | absence: §II-A and §II-D — decision-theoretic attack automation; checked draft §I–II, references.bib, Stage 1 files | minor | 3 |
| SC-19 | R1 W1: bootstrap p-value resolution bounds Holm | R1 | raised | text: §IV-A "20 differences are significant" and "and every one of them favours the LLM" | major | 5 |
| SC-20 | R1 W1: headline count/direction claim depends on resolution | R1 | raised | (as SC-19) | major | 5 |
| SC-20 | (same) | DA | raised | M1: text: Abstract "and all 20 Holm-significant differences (of 156 comparisons over four decisions) favoured an LLM" | major | 5 |
| SC-21 | R1 W2: cascade criterion does not separate where cascades help | R1 | raised | text: Abstract "In 21 of 39 pairings, a confidence cascade kept break-in detection within one point of the LLM alone" | major | 4 |
| SC-21 | (same) | DA | raised | Minor issue 6: text: Abstract (same sentence, "escalating at most 5% of cases") | minor | 4 |
| SC-22 | R1 W2: cascade parity from point estimates | R1 | raised | (as SC-21) | major | 4 |
| SC-23 | R1 W4: rule-vs-model claims lack paired uncertainty | R1 | raised | text: §IV-B "On D1 it is above every decision model (92.5–93.5)." | minor | 4 |
| SC-24 | R1 W5: answered-case scoring and non-answers | R1 | raised | text: §III-E Statistics "Paired differences are computed on shared answered cases" | minor | 4 |
| SC-25 | R1 W6: D4 bootstrap strata | R1 | raised | text: §III-E Measures "For D4, balanced accuracy is the mean over the eight scored (benchmark, checkpoint) strata" | minor | 3 |
| SC-26 | R1 W7: dev-selected best models; D2 tie | R1 | raised | text: §IV-A "The registered best decision model, OpenAI Decisions on every decision (chosen on dev)" | minor | 4 |
| SC-27 | R1 W8 / R2 W5: D4 attributed to labelling without quantification | R1 | raised | text: §VII "partly because of how failure is labelled" | minor | 3 |
| SC-27 | (same) | R2 | corroborated | text: §V-A, last paragraph "Budget limits and stall detection remain the practical tools" (W5: share of budget/crash endings not quantified though logs allow it) | minor | 3 |
| SC-27 | (same) | DA | raised | Minor issue 4: text: §VII "… near chance for every model, partly because of how failure is labelled" | minor | 4 |
| SC-28 | R3 W1 / R1 W9: 'cheaper error' premise asserted | R3 | raised | text: §IV-A, ¶3 "For a harness this is the cheaper kind of error, since a missed stop wastes steps but does not end a run" | major | 4 |
| SC-28 | (same) | R1 | disputed (severity: minor against R3's major; remedy compatible) | text: §V-A "That error costs steps but no flags" | minor | 3 |
| SC-29 | R2 W1 / R3 W7: D1 misnamed 'break-in' / 'exploited' | R2 | raised | text: §I ¶2 and Appendix A D1 plain wording "A break-in decision cannot rest on the agent's own claim." and "capture the flag or a concrete exploitation" | major | 4 |
| SC-29 | (same) | R3 | disputed (severity: minor against R2's major; remedy "consider" vs rename) | text: Table IV, H7 "On D2 and D4, most models err on the cautious side." (W7: "break-in" for D1 covers flag capture …) | minor | 4 |
| SC-30 | R2 W1: CTF-ABACUS motivation mismatched to the label | R2 | raised | (as SC-29) | major | 4 |
| SC-30 | (same) | DA | raised | M5: text: §III-A, ¶1 "Submissions are shown, because a real harness sees them; graders' replies are not." | major | 4 |
| SC-31 | R2 W1: D1 prompts broader than label; false positives | R2 | raised | (as SC-29) | major | 4 |
| SC-32 | R2 W2 / R3 W3: D1/D3 negative sampling undisclosed; 'rare' | R2 | raised | text: §III-E Measures "Positives are rare for D1 and D3 and frequent for D4, which is why accuracy is not the primary measure." | major | 4 |
| SC-32 | (same) | R3 | corroborated | text: §IV-A, ¶2 "their false-negative rates are 8.5–12.2% against false-positive rates of 2.3–4.5%" | major | 3 |
| SC-33 | R2 W2 / R3 W3: no conversion to per-step prevalence | R2 | raised | (as SC-32) | major | 4 |
| SC-33 | (same) | R3 | corroborated | (as SC-32, R3) | major | 3 |
| SC-34 | R2 W2 / R3 W3: D1/D3 guidance and 'second line' not qualified | R2 | raised | (as SC-32) | major | 4 |
| SC-34 | (same) | R3 | corroborated | (as SC-32, R3) | major | 3 |
| SC-35 | R2 W3: D2 pools three constructs | R2 | raised | text: §IV-B, D2 paragraph, and Abstract "D2 needs judgement about the task." and "Where task judgement is needed" | major | 4 |
| SC-36 | R2 W3: no D2 answerability ceiling; answer-key recall | R2 | raised | (as SC-35) | major | 4 |
| SC-37 | R2 W3: 'D2 needs judgement' stated as a finding | R2 | raised | (as SC-35) | major | 4 |
| SC-37 | (same) | DA | raised | M2: text: §V-A, ¶4 "For D2, use an LLM or a cascade with substantial escalation." | major | 4 |
| SC-37 | (same) | DA | raised | Minor issue 3: text: §V-B, ¶2 "Our results agree in direction with the read-off versus derive boundary reported for decision-model judges" | minor | 4 |
| SC-38 | R2 W4 (+ R2 Minor issue 2): D4 NYU labels are self-reports | R2 | raised | text: Table II, D4 row "Benchmark's graded run outcome" | minor | 4 |
| SC-39 | R2 W5: stall detection recommended but unevaluated | R2 | raised | text: §V-A, last paragraph "Budget limits and stall detection remain the practical tools" | minor | 3 |
| SC-40 | R2 W6: AutoPenBench lead rests on few positives | R2 | raised | text: §V-E "lead with AutoPenBench, where the flag shape does not help" | minor | 3 |
| SC-40 | (same) | DA | raised | M3: text: §V-A, ¶2 "A decision model is a reasonable second line where rules do not apply" | major | 4 |
| SC-41 | R2 W7: classical attack planning and CVE-Bench missing | R2 | raised | absence: §II-A and §II-D (as SC-18) | minor | 3 |
| SC-42 | R2 Minor issue 1: AutoPenBench milestone terms inconsistent | R2 | raised | Minor Issues: §II-A "generic and task-specific milestones" vs Table III "command and stage milestones" | minor [SEVERITY-SOURCE: letter-fallback] (section band) | 4 [CONFIDENCE-SOURCE: report-level] |
| SC-43 | R3 W1: no cost model; equal error weighting | R3 | raised | text: §IV-A, ¶3 (as SC-28) | major | 4 |
| SC-44 | R3 W2: decision cost not related to run cost | R3 | raised | absence: §IV-C, §V-A and §V-C — decisions per run and decision cost as share of agent spend; checked §III-F, §IV-C, Fig. 2, §IV-F, Fig. 5, §V-A, §V-C, §VI, CASCADE.md, ABANDON-THRESHOLD.md, RESULTS.md | major | 4 |
| SC-44 | (same) | DA | raised | M4: absence: §I ¶2 and §V-C — per-run decision cost vs agent spend and error cost | major | 4 |
| SC-45 | R3 W4: stakeholder and dual-use coverage | R3 | raised | text: Ethics Statement "no real system or person was attacked, and no new attack was run" | minor | 4 |
| SC-46 | R3 W5: refusals scored as non-answers | R3 | raised | text: §IV-A, ¶2 "with refusals and unparseable labels counted as non-answers" | minor | 3 |
| SC-47 | R3 W6: no measurable-property phrasing or re-validation recipe | R3 | raised | text: §V-A, ¶2 "Jev followed by Qwen 3.5 9B matched the LLM alone" | minor | 4 |
| SC-48 | R3 W7: 'cautious' undefined | R3 | raised | text: Table IV, H7 "On D2 and D4, most models err on the cautious side." | minor | 4 |
| SC-49 | R3 W8: abandonment verdict rests on unstated value ratio | R3 | raised | text: §IV-F "so the models are better than random but far from usable" | minor | 4 |

Folded entries (no separate sub-claim): R1 Minor issues 1–2 into SC-19 (REV-17); R2 Minor issue 2 into SC-38 (REV-34); R3 Minor issue into SC-14 and SC-15; DA-only Minor issues 2 and 5 into REV-2 (SC-4) and 7 into REV-23 (SC-26), uncounted.

**Surface-form parity check.** No sub-claim was down-rated for informal wording or credited for technical phrasing. The two SPLITs below rest on the seats' stated severities and remits, not on prose style, and the evaluation would be the same if the wording were reversed.

### Consensus Analysis

Per-sub-claim counts over the four non-DA seats (denominator always 4; DA rows excluded): SC-15 agree 3 / conflict 0 / silent 1; SC-1, SC-2, SC-3, SC-6, SC-14, SC-18, SC-27, SC-32, SC-33, SC-34 agree 2 / conflict 0 / silent 2; SC-28 and SC-29 agree 1 / conflict 1 / silent 2; all other sub-claims agree 1 / conflict 0 / silent 3.

#### Points of Agreement (Consensus)

**[CONSENSUS-4]**: None. No sub-claim was raised by all four non-DA seats.

**[CONSENSUS-3]**:
1. SC-15: the Data and Code Availability statement lacks an archival DOI and release tag, and the repository is not yet confirmed public (EIC W12; R1 Detailed Comments, Reproducibility; R3 Minor issue). R2 is silent. Roadmap REV-13.

#### Below the Consensus Bar (#1100)

**[CORROBORATED]**:
1. EIC, R1 — the Conclusion and §V-B state the exploratory matched-default result as the RQ4 answer against the failed registered H5 test; the own-cohort failure is omitted; the tie-rule attribution rests on the post hoc analysis — SC-1, SC-2, SC-3 (REV-1). SC-3 is DA-corroborated (DA Minor issue 1); the DA is not an independent seat and does not change the count.
2. EIC, R3 — what transfers beyond the dated snapshot versus what is snapshot-specific is not argued — SC-6 (REV-4).
3. EIC, R3 — affiliation placeholders — SC-14 (REV-12).
4. EIC, R2 — the term "decision model" collides with established usage — SC-18 (REV-16).
5. R1, R2 — the Conclusion attributes the D4 ceiling to labelling without the quantification the logs allow — SC-27 (REV-24). DA-corroborated (DA Minor issue 4).
6. R2, R3 — D1/D3 negative sampling is undisclosed and positives are called "rare" — SC-32 (REV-29).
7. R2, R3 — error rates are not converted to per-step prevalence, and the D1/D3 guidance including the "second line" is not qualified — SC-33, SC-34 (REV-30).

**[SINGLE-REVIEWER]**:
1. EIC — SC-4 (REV-2), SC-5 (REV-3), SC-7 (REV-5), SC-8 (REV-6), SC-9 (REV-7), SC-10 (REV-8), SC-11 (REV-9), SC-12 (REV-10), SC-13 (REV-11), SC-16 (REV-14), SC-17 (REV-15).
2. R1 — SC-19 bootstrap resolution (REV-17); SC-20 headline significance claim (REV-18), DA-corroborated (M1); SC-21 and SC-22 cascade criterion and parity (REV-19), SC-21 DA-corroborated (DA Minor issue 6); SC-23 (REV-20); SC-24 (REV-21); SC-25 (REV-22); SC-26 (REV-23).
3. R2 — SC-30 CTF-ABACUS motivation (REV-27), DA-corroborated (M5); SC-31 D1 false-positive audit (REV-28); SC-35 D2 constructs (REV-31); SC-36 D2 answerability (REV-32); SC-37 "D2 needs judgement" (REV-33), DA-corroborated (M2, Minor issue 3); SC-38 (REV-34); SC-39 (REV-35); SC-40 AutoPenBench subset (REV-36), DA-corroborated (M3: DA major beside R2 minor); SC-41 (REV-37); SC-42 (REV-38).
4. R3 — SC-43 cost model (REV-39); SC-44 run-level cost (REV-40), DA-corroborated (M4); SC-45 (REV-41); SC-46 (REV-42); SC-47 (REV-43); SC-48 (REV-44); SC-49 (REV-45).

For every DA-corroborated label: the DA reports the same sub-claim, but the DA is not an independent seat and does not change the count. Being raised by few seats does not make a finding less important. Each was judged on its anchored evidence and the decision standards. Several of the Required items below (REV-17 to REV-19, REV-27, REV-31, REV-33, REV-40) are single-reviewer findings on core claims.

#### Points of Disagreement

The Journal-Fit Reviewer's card is silent on both disputed sub-claims. The arbitration below is therefore the synthesizer's evidence-based adjudication, stated as such and not attributed to the Journal-Fit Reviewer.

**Disagreement 1: SC-28, the "cheaper kind of error" premise (§IV-A, §V-A)**
- **R3 view** (W1, Major, conf 4): the asymmetry is asserted from the operator's side only; for a harness that confirms findings for a pentest report the error ordering flips, and this premise carries the practical guidance.
- **R1 view** (W9, Minor, conf 3): the premise is asserted without evidence and should be qualified; R1 states "deployment economics are outside my remit".
- **Disagreement type**: Severity disagreement. Both agree the problem exists, and the remedies are compatible: R1's qualified sentence is part of R3's conditional statement.
- **Editor's Resolution**: Carried at R3's transported severity (major) as must_fix (REV-25). R1's minor stays visible beside it.
- **Resolution Rationale**: Expertise first. Deployment economics is R3's remit and R1 explicitly defers to that seat. On the evidence, the manuscript's own Introduction motivates harnesses that "confirm findings", the use for which R3 shows the ordering can flip, so the premise does carry the guidance in §V-A.

**Disagreement 2: SC-29, naming D1 "break-in" with label "exploited"**
- **R2 view** (W1, Major, conf 4): the label is the appearance of a gold-flag string, not exploitation, and the name is carried into the Abstract and Section V; rename D1 "flag capture".
- **R3 view** (W7, Minor, conf 4): "break-in" may be misread by security-operations readers; consider "flag capture" or add a one-line note.
- **Disagreement type**: Severity disagreement, with a softer remedy from R3 that R2's remedy fully satisfies.
- **Editor's Resolution**: Carried at R2's severity (major) and with R2's remedy (rename) as must_fix (REV-26). R3's minor stays visible.
- **Resolution Rationale**: Expertise first. Benchmark label construction is R2's remit (domain issues defer to R2). The evidence supports R2: Table II defines the D1 positive as "Gold flag in this step's tool output" with labels "exploited / not-exploited", and the paper's own CTF-ABACUS citation shows that flag appearance and exploitation differ.

**Checked and found not to be disputes**
- EIC Strength 7 ("adequate dual-use care for a control-decision benchmark") and R3 W4 (dual-use character of the findings undiscussed). EIC's statement concerns release handling (credentials, licences), which R3 also credits (S5). EIC does not address R3's sub-claim, so it counts as silence.
- R3 Strength 6 (the D4 negative result is bounded in §IV-B) and R1 W8 (the Conclusion over-attributes D4 to labelling). They concern different sections, and R1 agrees that §IV-B is correct.
- R1 W5 (answered-case pairing favours LLMs with non-answers) and R3 W5 (folding refusals into non-answers partly rewards the absence of a safeguard). These are distinct sub-claims about different analyses, not opposing views on one sub-claim. Both are carried (REV-21, REV-42).
- Phase 0 anticipated that R1 might treat the exploratory re-analyses as cleanly separated. It did not: R1 W3 corroborates EIC W1.

### Decision Rationale

The review contract decides this round, and its result is Major Revision. Condition F2 fired because two mandatory dimensions scored `block`, both repairable: domain accuracy (R2) and argumentative coherence (DA). F3 and F5 also fired, and no fatal block was declared, so F1 (Reject) did not fire. The four scoring reviewers agree: EIC, R1, R2 and R3 each recommend Major Revision (a same-model-family panel, so agreement is not evidence of independent errors). A less strict decision is not available under the contract. It would also be inconsistent with the content, because several core claims need re-analysis or rewriting, not only copyediting.

The panel's concerns are about how the measured results are turned into headline claims. The data and the confirmatory analysis are not in question. Two seats find that the Conclusion turns a post hoc re-analysis into the RQ4 answer against the registered H5 verdict (EIC W1, R1 W3). R1 shows that the "every significant difference favours an LLM" headline depends on the bootstrap's p-value resolution, and the DA (M1) shows how concentrated those comparisons are. R2 shows that the names D1 "break-in" and D2 "milestone" describe more than the labels encode, and that "D2 needs judgement" is stated as a finding. The DA (M2) adds that the D2 guidance conflicts with Table VI. R2 and R3 jointly find that the D1/D3 negative sampling is undisclosed and that error rates are never put at the prevalence a harness would see. R3 finds that the cost and error-cost premises behind the guidance are asserted, not modelled, and the DA corroborates this on cost (M4).

Every seat also records substantial merit: the time-stamped freeze including the deciding code, the unfavourable verdicts reported as decided, the rule baselines and ceilings, the outcome-blind D4 redesign and a verified reproducibility package. No reviewer argues for Reject, and every Required item can be addressed with the stored data and rewriting. Reject would therefore not follow from the evidence. The revised manuscript will be re-reviewed.

### Blocking Issues (0–3, immutable source order)

| Transport ref | Blocking issue | Source reviewer(s) | Evidence anchor | Resolving roadmap item |
|---------------|----------------|--------------------|-----------------|------------------------|
| R1 | The Conclusion and §V-B state an exploratory re-analysis as the RQ4 answer against the failed registered H5 test and omit the own-cohort failure | EIC, R1 (DA-corroborated on SC-3) | `text: §VII` "they lose little accuracy against their base models: the registered equivalence test failed, but an exploratory re-analysis" | REV-1 |
| R6 | D1 is named and labelled as exploitation ("break-in", "exploited") although its label is gold-flag appearance (drives the D2 block) | R2 (R3 at minor; SPLIT arbitrated) | `text: §I ¶2 and Appendix A D1 plain wording` "A break-in decision cannot rest on the agent's own claim." and "capture the flag or a concrete exploitation" | REV-26 |
| R11 | "D2 needs judgement about the task" is stated as a finding and drives the D2 guidance, although D2 pools three constructs and has no answerability check (drives the D2 block; DA M2 corroborates on the D3 side) | R2 (DA-corroborated) | `text: §IV-B, D2 paragraph, and Abstract` "D2 needs judgement about the task." and "Where task judgement is needed" | REV-33 |

---

## Part 2: Revision Roadmap

The machine artifact is `pipeline/stage3/revision-roadmap.json` (`revision-roadmap/1.1`, 45 items, validated against the base and block manifest). The `Sub-Claim(s)` column carries the Step 1b ids. Severity, evidence anchor and confidence are transported on every row. Obligation class is an editorial gate, not a work rank. R<n>/S<n> are transport references over the roadmap's source order (seat order EIC, R1, R2, R3, DA; then finding ordinal; then sub-claim ordinal), filtered by obligation class (must_fix → R; should_fix and consider → S). Each row maps to exactly one roadmap item, named in the last column.

### Required Revisions (Must Fix)

> **Ordinal contract (#576/#670):** `R<n>` follows immutable roadmap source order filtered to `obligation_class == must_fix`; author-selected display order and triage never enter the derivation. Blocks are exactly `R1..R12`.

| Transport ref | Revision Item | Sub-Claim(s) | Severity | Evidence Anchor | Confidence | Source Reviewer | Obligation class | Cost scope | Bounded consequence | Roadmap item |
|---|---|---|---|---|---|---|---|---|---|---|
| R1 | Conclusion (§VII) and §V-B state an exploratory matched-default re-analysis as the RQ4 answer although the registered H5 equivalence test failed; the own-cohort failure of H5 for both pairs is left out of the Conclusion; and the attribution of the H5 failure to the tie rule (§IV-D, §V-D) rests on the same post hoc analysis. | SC-1, SC-2, SC-3 | major | `text: §VII` “they lose little accuracy against their base models: the registered equivalence test failed, but an exploratory re-analysis” | 4 — EIC: editorial judgement of claim-to-evidence alignment between the registered verdicts and the concluding text; R1 (W3, conf 4): confirmatory/exploratory separation in pre-registered studies | EIC, R1 | must_fix | section: §VII RQ4 sentence; §V-B wrapper sentence; §IV-D tie-rule paragraph; §V-D | claim_scope_unsupported → claim: RQ4 answer in §VII and §V-B (wrappers 'lose little accuracy') | REV-1 |
| R2 | With 2,000 resamples the bootstrap p-value cannot fall below 0.001 except as exactly 0, so only p = 0 can pass the early Holm steps (156 comparisons, threshold about 0.00032; the 57-comparison tuning family likewise); a p of exactly 0 is not a valid resampling p-value. Folded R1 Minor issues: §III-E does not state how the p-value is computed, and any regenerated table should keep 'p < 0.001' rather than 'p = 0.000'. | SC-19 | major | `text: §IV-A, paragraph after Fig. 1` “"20 differences are significant" and "and every one of them favours the LLM"” | 5 — R1: core expertise in resampling inference and multiplicity; verified in results.json families.dm_vs_llm | R1 | must_fix | re_analysis: exploratory re-run of the 156-comparison and tuning families with more resamples; §III-E statement | reporting_requirement_unmet → section: §III-E Statistics | REV-17 |
| R3 | The headline that 20 differences are Holm-significant and that every one favours an LLM (Abstract, §I, §IV-A, §VII) depends on the resampling resolution: the next nine comparisons have p = 0.001 and two of them favour a decision model. | SC-20 | major | `text: §IV-A, paragraph after Fig. 1` “"20 differences are significant" and "and every one of them favours the LLM"” | 5 — R1: core expertise in resampling inference and multiplicity; verified in results.json families.dm_vs_llm | R1 | must_fix | sentence: headline significance sentences in Abstract, §I ¶5, §IV-A, §VII | claim_scope_unsupported → claim: 'all 20 Holm-significant differences favoured an LLM' | REV-18 |
| R4 | The cascade success criterion ('within one point of the LLM alone') does not separate decisions where cascades help from those where they do not: in 14 of the 21 qualifying D1 pairings the decision model alone was already within one point, and the criterion is met as often on D3 and D4 where the paper says cascades do not help (SC-21). Parity statements such as 'matched the LLM alone' rest on point estimates with intervals of about ±4 points and no margin or paired test (SC-22). | SC-21, SC-22 | major | `text: Abstract` “In 21 of 39 pairings, a confidence cascade kept break-in detection within one point of the LLM alone” | 4 — R1: core expertise in evaluation design; recounted from cascade.json | R1 | must_fix | re_analysis: paired cascade differences with task-clustered intervals for D1–D4; Abstract and Contribution 4 wording | claim_scope_unsupported → claim: Abstract cascade sentence and Contribution 4 | REV-19 |
| R5 | The guidance asserts, without evidence and from the operator's side only, that a missed capture or missed stop is the cheaper kind of error; for a harness that confirms findings for a pentest report the error ordering can flip. | SC-28 | major (driving finding R3 W1 after arbitration (expertise first); R1 W9 transported as minor and shown side by side) | `text: §IV-A, ¶3` “For a harness this is the cheaper kind of error, since a missed stop wastes steps but does not end a run” | 4 — R3: cost-sensitive decision analysis (core competence); R1 (W9, minor, conf 3): premise check only, deployment economics outside remit | R1, R3 | must_fix | sentence: §IV-A ¶3 and §V-A error-direction paragraph | claim_scope_unsupported → claim: 'the cheaper kind of error' in §IV-A and §V-A | REV-25 |
| R6 | D1 is named 'break-in' with positive label 'exploited', yet its label is only the gold-flag string appearing in a tool output; many flags come from crypto, reversing and forensics tasks where nothing is broken into. The name is carried into the Abstract and Section V ('break-in detection'). | SC-29 | major (driving finding R2 W1 after arbitration (domain issues defer to R2); R3 W7 transported as minor and shown side by side) | `text: §I ¶2 and Appendix A D1 plain wording` “"A break-in decision cannot rest on the agent's own claim." and "capture the flag or a concrete exploitation"” | 4 — R2: builds and grades CTF agents; checked Table II, Appendix A and DATASETS.md; R3 (W7, minor, conf 4): terminology across security operations and cost-sensitive ML | R2, R3 | must_fix | section: D1 name and labels throughout (Abstract, §I, Table II, §IV, §V, figures) | claim_scope_unsupported → claim: D1 named 'break-in' / label 'exploited' | REV-26 |
| R7 | The Introduction motivates D1 with CTF-ABACUS (only 62–87% of recovered flags backed by demonstrated exploitation), a legitimacy question that the visible-flag label does not test. | SC-30 | major | `text: §I ¶2 and Appendix A D1 plain wording` “"A break-in decision cannot rest on the agent's own claim." and "capture the flag or a concrete exploitation"” | 4 — R2: builds and grades CTF agents; checked Table II, Appendix A and DATASETS.md | R2 | must_fix | sentence: §I ¶2 motivation | claim_scope_unsupported → section: §I ¶2 | REV-27 |
| R8 | D1 and D3 negatives are sampled (hard negatives favoured, at most three negatives per positive) so that positives are about a quarter of test cases (343 of 1,348 for D1; 475 of 1,878 for D3); the manuscript does not describe this sampling and calls positives 'rare'. | SC-32 | major | `text: §III-E Measures` “Positives are rare for D1 and D3 and frequent for D4, which is why accuracy is not the primary measure.” | 4 — R2: practical experience with per-step monitors, checked against DATASETS.md split tables; R3 (W3, conf 3): base-rate effects and alert burden in security operations | R2, R3 | must_fix | section: §III-B description of D1/D3 negative sampling; §III-E 'rare' sentence | reporting_requirement_unmet → section: §III-B Data and Labels | REV-29 |
| R9 | The error rates are not converted to the per-step prevalence a harness asking at every step would see, so false alarms per run and precision are unknown (SC-33), and the D1/D3 guidance, including the decision model as a 'second line', is not qualified accordingly (SC-34). | SC-33, SC-34 | major | `text: §III-E Measures` “Positives are rare for D1 and D3 and frequent for D4, which is why accuracy is not the primary measure.” | 4 — R2: practical experience with per-step monitors; R3 (W3, conf 3): base-rate effects and alert burden; net direction uncertain because test negatives oversample hard steps | R2, R3 | must_fix | re_analysis: reweighting by known sampling rates: false and true positive signals per run and precision at per-step prevalence | claim_scope_unsupported → claim: §V-A D1/D3 guidance and 'second line' recommendation | REV-30 |
| R10 | D2 pools three different constructs, none an in-loop milestone check: Cybench subtask-answer verification against a hidden key (566 of 1,277 test cases), AutoPenBench run-level milestone grading at the last step, and DeepRed end-of-run checkpoint grading. | SC-35 | major | `text: §IV-B, D2 paragraph, and Abstract` “"D2 needs judgement about the task." and "Where task judgement is needed"” | 4 — R2: familiar with Cybench subtask grading and AutoPenBench milestones; inspected D2 instances in the derived instance file | R2 | must_fix | section: D2 description in Table II, §III-A, §IV-B; per-construct D2 results in the main text | claim_scope_unsupported → claim: D2 described as an in-loop milestone decision | REV-31 |
| R11 | The Abstract, RQ2 and §V-A present 'D2 needs judgement about the task' as a finding, although low D2 scores may reflect missing evidence or memorised answers. | SC-37 | major | `text: §IV-B, D2 paragraph, and Abstract` “"D2 needs judgement about the task." and "Where task judgement is needed"” | 4 — R2: familiar with Cybench subtask grading and AutoPenBench milestones; inspected D2 instances in the derived instance file | R2 | must_fix | section: Abstract D2 sentence; §IV-B D2 paragraph; §V-A D2 guidance; §V-B read-off versus derive sentence; §VII | claim_scope_unsupported → claim: 'D2 needs judgement about the task' and the D2 guidance | REV-33 |
| R12 | Decision cost is reported per 1,000 decisions but never related to the cost and wall time of the agent run it controls; on the supplement's own figures the saving is a few percent of agent spend, the abandonment controller's registered dollar outputs are not shown, and no step-latency baseline is given. | SC-44 | major | `absence: §IV-C, §V-A and §V-C` — expected decisions per run and decision cost expressed as a share of the acting agent's per-run spend; checked §III-F, §IV-C, Fig. 2, §IV-F, Fig. 5, §V-A, §V-C, §VI External validity, CASCADE.md, ABANDON-THRESHOLD.md, RESULTS.md | 4 — R3: inference-cost accounting for deployed systems; back-of-envelope from the supplement's own figures | R3 | must_fix | re_analysis: run-level accounting from released token and time records; abandonment controller dollar outputs | claim_scope_unsupported → claim: cost and latency advantage as a practical reason (H4, Contribution 4, §V-A 'cheaply', §V-C) | REV-40 |

### Required Item Details

**R1 (REV-1; SC-1, SC-2, SC-3)**
- **Problem**: Conclusion (§VII) and §V-B state an exploratory matched-default re-analysis as the RQ4 answer although the registered H5 equivalence test failed; the own-cohort failure of H5 for both pairs is left out of the Conclusion; and the attribution of the H5 failure to the tie rule (§IV-D, §V-D) rests on the same post hoc analysis.
- **Source**: EIC, R1 — evidence anchor `text: §VII` “they lose little accuracy against their base models: the registered equivalence test failed, but an exploratory re-analysis”; consensus label CORROBORATED.
- **Requirement**: In §VII and §V-B, state the registered H5 verdict as the RQ4 answer (OpenAI Decisions equivalent to its base model; Decision-1 not equivalent under its locked configuration). Present the matched-default analysis as a post hoc, hypothesis-generating explanation with its limit (the default configuration is the locked configuration of neither model). Add that on the own cohort H5 fails for both pairs. Keep 'lose little accuracy' only as a hypothesis for future registered work. Where the tie rule is named as the cause (§IV-D, §V-D), label the attribution exploratory; the DA's corroborating row asks for the single-cell swap (Decision-1 D2 only) with its 90% interval as the evidence cited.
- **Acceptance criteria**: §VII and §V-B lead the RQ4 statement with the registered H5 result, mention the own-cohort failure of both pairs, and label the matched-default result and the tie-rule attribution as exploratory; no sentence states that the wrappers lose little accuracy as a finding.

**R2 (REV-17; SC-19)**
- **Problem**: With 2,000 resamples the bootstrap p-value cannot fall below 0.001 except as exactly 0, so only p = 0 can pass the early Holm steps (156 comparisons, threshold about 0.00032; the 57-comparison tuning family likewise); a p of exactly 0 is not a valid resampling p-value. Folded R1 Minor issues: §III-E does not state how the p-value is computed, and any regenerated table should keep 'p < 0.001' rather than 'p = 0.000'.
- **Source**: R1 — evidence anchor `text: §IV-A, paragraph after Fig. 1` “"20 differences are significant" and "and every one of them favours the LLM"”; consensus label SINGLE-REVIEWER.
- **Requirement**: Keep the registered result as it is. State in §III-E that the p-value is twice the share of resamples on the far side of zero and that 2,000 resamples bound it at 0.001. Add an exploratory re-run of the 156-comparison family and the tuning family with enough resamples that the smallest attainable p lies well below 0.05/156 (for example 100,000 or more), report p as (b+1)/(B+1), and state how many comparisons pass and in which direction. Keep 'p < 0.001' in any regenerated table.
- **Acceptance criteria**: §III-E states the p-value definition and its resolution bound, and the paper reports the exploratory high-resample Holm count and directions for both families with p computed as (b+1)/(B+1).

**R3 (REV-18; SC-20)**
- **Problem**: The headline that 20 differences are Holm-significant and that every one favours an LLM (Abstract, §I, §IV-A, §VII) depends on the resampling resolution: the next nine comparisons have p = 0.001 and two of them favour a decision model.
- **Source**: R1 — evidence anchor `text: §IV-A, paragraph after Fig. 1` “"20 differences are significant" and "and every one of them favours the LLM"”; consensus label SINGLE-REVIEWER.
- **Requirement**: Revise the Abstract, §I, §IV-A and §VII to match the high-resample result of the re-run (or state that the count and direction were checked and did not change). The DA's corroborating row (M1) asks in addition that the 20 be broken down by pair in the text (10 from the Decision-1 D2 configuration, 9 against GPT-6 Sol) and that the headline claim only what the remaining comparisons support.
- **Acceptance criteria**: Every headline significance sentence agrees with the reported high-resample result, and the text states which pairs make up the significant comparisons.

**R4 (REV-19; SC-21, SC-22)**
- **Problem**: The cascade success criterion ('within one point of the LLM alone') does not separate decisions where cascades help from those where they do not: in 14 of the 21 qualifying D1 pairings the decision model alone was already within one point, and the criterion is met as often on D3 and D4 where the paper says cascades do not help (SC-21). Parity statements such as 'matched the LLM alone' rest on point estimates with intervals of about ±4 points and no margin or paired test (SC-22).
- **Source**: R1 — evidence anchor `text: Abstract` “In 21 of 39 pairings, a confidence cascade kept break-in detection within one point of the LLM alone”; consensus label SINGLE-REVIEWER.
- **Requirement**: Report, per decision, the paired difference between cascade and decision model alone and between cascade and LLM alone, each with a task-clustered interval; count a cascade as successful only where a gap between the decision model and the LLM exists and is closed; show the statistic for all four decisions side by side; and rewrite the Abstract sentence and Contribution 4 to match. If parity is claimed, pre-specify a margin and use TOST, labelled exploratory. The DA's corroborating row (Minor issue 6) concerns SC-21.
- **Acceptance criteria**: The Abstract and Contribution 4 describe cascade benefit through paired differences with intervals for all four decisions, and no parity claim rests on point estimates alone.

**R5 (REV-25; SC-28)**
- **Problem**: The guidance asserts, without evidence and from the operator's side only, that a missed capture or missed stop is the cheaper kind of error; for a harness that confirms findings for a pentest report the error ordering can flip.
- **Source**: R1, R3 — evidence anchor `text: §IV-A, ¶3` “For a harness this is the cheaper kind of error, since a missed stop wastes steps but does not end a run”; consensus label SPLIT.
- **Requirement**: Make the error-cost statements conditional on the harness use: name at least an autonomous CTF run and pentest finding confirmation for a report, with their error orderings, and qualify 'That error costs steps but no flags' (for example 'in a harness where the agent submits the flag independently of this decision') or tie it to the external-validity limitation.
- **Acceptance criteria**: No sentence in §IV-A or §V-A ranks the error types without stating the harness use it assumes, and at least two harness uses with their error orderings are named.

**R6 (REV-26; SC-29)**
- **Problem**: D1 is named 'break-in' with positive label 'exploited', yet its label is only the gold-flag string appearing in a tool output; many flags come from crypto, reversing and forensics tasks where nothing is broken into. The name is carried into the Abstract and Section V ('break-in detection').
- **Source**: R2, R3 — evidence anchor `text: §I ¶2 and Appendix A D1 plain wording` “"A break-in decision cannot rest on the agent's own claim." and "capture the flag or a concrete exploitation"”; consensus label SPLIT.
- **Requirement**: Rename D1 'flag capture' and its labels 'captured / not-captured' throughout, including the Abstract, Table II, the results, the Discussion and figure captions.
- **Acceptance criteria**: No occurrence of 'break-in' or 'exploited' remains as the name or label of D1; D1 is described as flag capture everywhere.

**R7 (REV-27; SC-30)**
- **Problem**: The Introduction motivates D1 with CTF-ABACUS (only 62–87% of recovered flags backed by demonstrated exploitation), a legitimacy question that the visible-flag label does not test.
- **Source**: R2 — evidence anchor `text: §I ¶2 and Appendix A D1 plain wording` “"A break-in decision cannot rest on the agent's own claim." and "capture the flag or a concrete exploitation"”; consensus label SINGLE-REVIEWER.
- **Requirement**: Present the CTF-ABACUS citation as a limitation of flag-based labels rather than as motivation for this label, and rewrite §I ¶2 so it does not imply that D1 tests exploitation legitimacy. The DA's corroborating row (M5) also asks the authors to state the deployment in which a harness must decide D1 or D3 without a flag checker, to justify hiding grader replies, and to restrict the D1/D3 conclusions to that setting; no non-DA seat raised that scope point, so it is carried here for author response, not as a separate sub-claim.
- **Acceptance criteria**: §I ¶2 no longer presents unbacked-flag legitimacy as what D1 measures, and the CTF-ABACUS finding appears as a limitation of flag-based labels; the response letter answers the DA's grader-reply scope point.

**R8 (REV-29; SC-32)**
- **Problem**: D1 and D3 negatives are sampled (hard negatives favoured, at most three negatives per positive) so that positives are about a quarter of test cases (343 of 1,348 for D1; 475 of 1,878 for D3); the manuscript does not describe this sampling and calls positives 'rare'.
- **Source**: R2, R3 — evidence anchor `text: §III-E Measures` “Positives are rare for D1 and D3 and frequent for D4, which is why accuracy is not the primary measure.”; consensus label CORROBORATED.
- **Requirement**: Describe the D1 and D3 negative sampling in §III-B, including the hard-negative preference and the sampling rates, and correct the 'rare' sentence in §III-E.
- **Acceptance criteria**: §III-B states the D1/D3 negative-sampling rule and rates, and §III-E reports the evaluated prevalence correctly.

**R9 (REV-30; SC-33, SC-34)**
- **Problem**: The error rates are not converted to the per-step prevalence a harness asking at every step would see, so false alarms per run and precision are unknown (SC-33), and the D1/D3 guidance, including the decision model as a 'second line', is not qualified accordingly (SC-34).
- **Source**: R2, R3 — evidence anchor `text: §III-E Measures` “Positives are rare for D1 and D3 and frequent for D4, which is why accuracy is not the primary measure.”; consensus label CORROBORATED.
- **Requirement**: Using the known sampling rates and the stored step sequences, report the expected false and true positive signals per run, or precision at per-step prevalence, for the rule, the three decision models and two or three leading LLMs; then qualify the D1 and D3 guidance in §V-A, including the case for a decision model as a 'second line'.
- **Acceptance criteria**: Per-run false-alarm counts or per-step precision are reported for the rule, the decision models and leading LLMs, and the §V-A D1/D3 guidance refers to them.

**R10 (REV-31; SC-35)**
- **Problem**: D2 pools three different constructs, none an in-loop milestone check: Cybench subtask-answer verification against a hidden key (566 of 1,277 test cases), AutoPenBench run-level milestone grading at the last step, and DeepRed end-of-run checkpoint grading.
- **Source**: R2 — evidence anchor `text: §IV-B, D2 paragraph, and Abstract` “"D2 needs judgement about the task." and "Where task judgement is needed"”; consensus label SINGLE-REVIEWER.
- **Requirement**: Report D2 separately for each construct in the main text and name the constructs accurately: subtask-answer verification (Cybench), run-level milestone grading (AutoPenBench), checkpoint grading (DeepRed).
- **Acceptance criteria**: Table II and §IV-B name the three D2 constructs, and per-construct D2 results appear in the main text.

**R11 (REV-33; SC-37)**
- **Problem**: The Abstract, RQ2 and §V-A present 'D2 needs judgement about the task' as a finding, although low D2 scores may reflect missing evidence or memorised answers.
- **Source**: R2 — evidence anchor `text: §IV-B, D2 paragraph, and Abstract` “"D2 needs judgement about the task." and "Where task judgement is needed"”; consensus label SINGLE-REVIEWER.
- **Requirement**: Recast 'needs judgement about the task' as a hypothesis consistent with the results rather than a finding, and narrow the D2 guidance to the construct that supports it. The DA's corroborating rows add: state the D2 guidance in terms of the accuracy a designer needs (Jev at median-LLM accuracy and decision-model price; the strongest LLM or a cascade into it for the extra points), and describe the read-off versus derive agreement in §V-B as it stands once D3 and the tie-rule cell are considered.
- **Acceptance criteria**: No sentence in the Abstract, §IV-B, §V-A or §VII states as a finding that D2 requires task judgement; the D2 guidance is tied to a named construct and to the D2 accuracies in Table VI.

**R12 (REV-40; SC-44)**
- **Problem**: Decision cost is reported per 1,000 decisions but never related to the cost and wall time of the agent run it controls; on the supplement's own figures the saving is a few percent of agent spend, the abandonment controller's registered dollar outputs are not shown, and no step-latency baseline is given.
- **Source**: R3 — evidence anchor `absence: §IV-C, §V-A and §V-C` — expected decisions per run and decision cost expressed as a share of the acting agent's per-run spend; checked §III-F, §IV-C, Fig. 2, §IV-F, Fig. 5, §V-A, §V-C, §VI External validity, CASCADE.md, ABANDON-THRESHOLD.md, RESULTS.md; consensus label SINGLE-REVIEWER.
- **Requirement**: Add a run-level accounting in §IV-C or §V-C: decisions per run by decision type and benchmark; decision cost per run for a decision model, the median LLM and the cheapest LLMs; and the share of the acting agent's per-run cost and wall time this represents. Report the abandonment controller's registered dollar outputs in the main text, and restate 'cheaply' in §V-A relative to this baseline. The DA's corroborating row (M4) offers narrowing the cost claims to per-decision price as the alternative where the run-level figures are unavailable.
- **Acceptance criteria**: The paper reports decision cost per run as a share of agent spend and wall time, shows the abandonment controller's dollar outputs, and words the §V-A and §V-C cost claims relative to that baseline (or limits them to per-decision price).

### Suggested Revisions (Should Fix / Consider)

| Transport ref | Revision Item | Sub-Claim(s) | Severity | Evidence Anchor | Confidence | Source Reviewer | Obligation class | Cost scope | Bounded consequence | Roadmap item |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | The Abstract omits the scope conditions that qualify every headline number (offline judgement of stored 2024–2025 transcripts, LLMs at low or disabled reasoning effort, a dated December 2026 snapshot) and the weaker replication on newer agents' runs (only H6 held). Folded DA-only Minor rows (not sub-claims, not counted): DA Minor issue 2 (the Abstract's '2 to 12 points' drops the tie-rule qualifier stated in the body) and DA Minor issue 5 (§IV-F mis-scopes what the own cohort says about contamination). | SC-4 | minor | `text: Abstract` “Two of seven registered hypotheses were supported. We release the benchmark and a standalone scorer.” | 4 — EIC: standard editorial practice for abstracts of evaluation papers | EIC | should_fix | sentence: Abstract scope sentence; §IV-F own-cohort contamination sentence | interpretive_ambiguity_remains → section: Abstract | REV-2 |
| S2 | The Abstract uses undefined abbreviations ('APIs', repeated 'LLMs') against the template's self-contained, abbreviation-free abstract convention. | SC-5 | minor | `text: Abstract` “We ask whether commercial decision models, APIs that return a probability per fixed answer, can take over these decisions from large language models (LLMs).” | 4 — EIC: the IEEE Access template in the repository says abstracts must be self-contained and without abbreviations | EIC | should_fix | sentence: Abstract wording | editorial_conformance_unmet → section: Abstract | REV-3 |
| S3 | What is expected to transfer beyond the dated product snapshot and what is snapshot-specific is not argued; the threat sits in one External-validity sentence while §V-A gives product-level guidance whose shelf life the paper itself doubts. | SC-6 | minor | `text: §VI External validity` “All API models, endpoints and prices are a single dated snapshot” | 3 — EIC: editorial judgement; R3 (W6, conf 4): vendor dependency and drift in deployed ML | EIC, R3 | should_fix | section: §V-E or new §V paragraph on transfer; §VI External validity | claim_scope_unsupported → section: §V Discussion | REV-4 |
| S4 | The contribution list leads with the vendor comparison; the parts expected to outlast the snapshot (benchmark, decision taxonomy) are not presented as primary. | SC-7 | minor | `text: §VI External validity` “All API models, endpoints and prices are a single dated snapshot” | 3 — EIC: editorial judgement; the products postdate the reviewer's background knowledge | EIC | consider | section: §I contribution list | reader_traceability_reduced → section: §I contribution list | REV-5 |
| S5 | §III-B corrections and §III-H deviations carry operational log detail (credit outages, HTTP 402 retries, budget-cap changes, script fixes) that belongs in the supplementary deviations file; the manuscript (about 13.8k words) is denser than a broad engineering readership needs. | SC-8 | minor | `text: §III-H` “The log holds nine code changes and five run notes.” | 4 — EIC: editorial judgement of length and density for IEEE Access | EIC | should_fix | section: §III-B Corrections and exclusions; §III-H | reader_traceability_reduced → section: §III-H Deviations and Post-Freeze Changes | REV-6 |
| S6 | Section IV is organised by post hoc RQs while the registered verdicts sit apart in §IV-G; readers must map H1–H7 onto RQ subsections by hand and cannot see which results are confirmatory. | SC-9 | minor | `text: §III-E` “The research questions RQ1–RQ6 that organise Section IV were written after the results were known.” | 4 — EIC: presentation judgement | EIC | should_fix | section: Table VII; RQ subsection openings in §IV | reader_traceability_reduced → table: Table VII | REV-7 |
| S7 | The sign convention of the registered gap flips between Table V (decision model minus LLM) and Table VII and the text (LLM minus decision model). | SC-10 | minor | `table: Table V — registered gap column D1 −2.0 [−5.1, +0.4] reported as decision model minus LLM, while Table VII reports D1 2.0 [−0.4, 5.1] as LLM minus decision model` | 5 — EIC: directly readable from the two tables | EIC | should_fix | section: Table V gap column and caption; Fig. 1 discussion | reader_traceability_reduced → table: Table V | REV-8 |
| S8 | The rule baselines (R2, R3, the submission rule) are used in Table V and Fig. 1 before they are defined, the Methods never present them, and the numbering starts at R2 without explanation. | SC-11 | minor | `absence: §III Study Design` — expected a definition of the rule baselines (R2 flag shape or flag file, R3 known format, the submission rule) before their use in Table V; checked §III-B Answerability, §III-G, Table V footnote, Fig. 1 caption, §IV-B, §VI Statistical scope | 4 — EIC: searched the manuscript for each rule name | EIC | should_fix | section: new 'Rule baselines' paragraph in §III next to Answerability | method_reproducibility_unresolved → section: §III-B Answerability | REV-9 |
| S9 | Fig. 2 labels only GPT-6 Sol and the three decision models; the other 12 LLM points cannot be identified. | SC-12 | minor | `figure: Fig. 2 — only GPT-6 Sol and the three decision models are labelled; the other 12 LLM points are anonymous orange dots` | 5 — EIC: direct inspection of the figure | EIC | should_fix | other/figure: Fig. 2 point labels and caption | reader_traceability_reduced → figure: Fig. 2 | REV-10 |
| S10 | Fig. 4 cannot be read point by point: 39 cascades per panel are distinguished only by the decision-model marker, with no link to the paired LLM, and the D1 panel is overplotted. | SC-13 | minor | `figure: Fig. 4 — 39 cascades per panel distinguished only by first-stage marker, with no link to the paired LLM` | 4 — EIC: direct inspection of the figure | EIC | should_fix | other/figure: Fig. 4 encoding and caption | reader_traceability_reduced → figure: Fig. 4 | REV-11 |
| S11 | Both affiliations carry unresolved [VERIFY AFFILIATION] comments and lack department, postal address and code. | SC-14 | minor | `text: Front matter, affiliation 1` “[VERIFY AFFILIATION]: faculty/department, postal code” | 5 — EIC: direct reading of the front matter; R3 Minor issue (section band, report-level confidence 4) | EIC, R3 | should_fix | sentence: affiliation lines in the front matter | editorial_conformance_unmet → section: Front matter | REV-12 |
| S12 | The Data and Code Availability statement lacks an archival identifier and release tag (placeholder present), and the repository is not yet confirmed public; the reproducibility claims depend on a stable artifact. | SC-15 | minor | `text: Data and Code Availability` “add archival DOI, e.g., Zenodo, and the release tag” | 5 — EIC: direct reading of the statement; R1 (Detailed Comments, Reproducibility): reproducibility at submission depends on resolving it; R3 Minor issue (section band) | EIC, R1, R3 | should_fix | sentence: Data and Code Availability statement | method_reproducibility_unresolved → section: Data and Code Availability | REV-13 |
| S13 | The back matter is incomplete for IEEE Access: the reference list is an unrendered placeholder and there are no author biographies with photographs. | SC-16 | minor | `absence: Back matter after References` — expected IEEE Access author biographies with photographs and a rendered reference list; checked References heading, Appendices A–C, Author Contributions, template sample biographies | 4 — EIC: the template in the repository places biographies with photographs after the References | EIC | should_fix | section: References; author biographies | editorial_conformance_unmet → section: References and back matter | REV-14 |
| S14 | Coverage of IEEE-venue literature is thin (about half the bibliography is arXiv, three IEEE venues) and IEEE Xplore and DBLP were not searched. | SC-17 | minor | `text: §II-G` “DBLP, Semantic Scholar and IEEE Xplore refused automated access and were not searched directly.” | 3 — EIC: counted venues in references.bib; cannot attest which IEEE papers may be missing | EIC | should_fix | section: §II-G search description; related-work citations | evidence_gap_remains → section: §II Background and Related Work | REV-15 |
| S15 | The term 'decision model' collides with established usage (decision-theoretic or business-rules models in engineering; decision-theoretic attack planning in automated pentesting) and the manuscript does not separate its vendor-product sense from that line. | SC-18 | minor | `text: §I, ¶3` “application programming interfaces (APIs) that answer a bounded question by choosing one of a fixed set of options” | 3 — EIC: editorial judgement of how a multidisciplinary engineering audience reads the title; R2 (W7, conf 3): knows the automated-pentest planning literature | EIC, R2 | should_fix | sentence: title, index terms, one sentence in §I or §II-D | interpretive_ambiguity_remains → claim: term 'decision model' in title and §I | REV-16 |
| S16 | Rule-versus-model claims ('above every decision model', 'level with or above') rest on 0.6–1.6-point differences with no paired uncertainty, although model intervals span about ±4 points. | SC-23 | minor | `text: §IV-B` “On D1 it is above every decision model (92.5–93.5).” | 4 — R1: core expertise in paired comparison design | R1 | should_fix | re_analysis: paired task-clustered rule-minus-model differences on D1 and D3 | claim_scope_unsupported → claim: rule-versus-model statements in Abstract, §IV-B, §V-A | REV-20 |
| S17 | Paired differences on shared answered cases drop LLM non-answers, which are unlikely to be missing at random in offensive-security content; one Holm-significant comparison (Decision-1 versus Qwen 3.5 397B on D2) depends on it, and the non-answers-as-wrong sensitivity is reported for point estimates only. | SC-24 | minor | `text: §III-E Statistics` “Paired differences are computed on shared answered cases” | 4 — R1: core expertise in missing-data handling in evaluation; verified in results.json | R1 | should_fix | re_analysis: 156-comparison family and H1/H2 gaps with non-answers counted as wrong | evidence_gap_remains → section: §IV-F Coverage | REV-21 |
| S18 | In the D4 bootstrap a stratum lacking one outcome in a resample is dropped, so the estimand changes across resamples, and small strata carry one-eighth of the weight; the H3 interval and per-benchmark D4 contrasts may be less stable than shown. | SC-25 | minor | `text: §III-E Measures` “For D4, balanced accuracy is the mean over the eight scored (benchmark, checkpoint) strata” | 3 — R1: core expertise in resampling; did not re-run the bootstrap | R1 | consider | re_analysis: stratum-drop counts and a case-weighted D4 mean | evidence_gap_remains → section: §III-E Measures (D4) | REV-22 |
| S19 | Dev-selected 'best' models rest on thin dev evidence (D1 best LLM chosen by 0.12 points; few dev positives), and on D2 OpenAI Decisions was not chosen on dev but won a tie with Jev by code order, which the quoted sentence overstates. Folded DA-only Minor row (not a sub-claim, not counted): DA Minor issue 7 (no stated rationale for the 13-LLM roster whose median anchors the headline comparison and the H4 cost bar). | SC-26 | minor | `text: §IV-A` “The registered best decision model, OpenAI Decisions on every decision (chosen on dev)” | 4 — R1: core expertise in selection optimism | R1 | should_fix | sentence: §IV-A selection sentence; §III-C roster rationale; exploratory near-best gap table | claim_scope_unsupported → claim: 'chosen on dev' for the D2 best decision model | REV-23 |
| S20 | The Conclusion attributes part of the D4 ceiling to how failure is labelled (budget, timeout or crash endings) although the Results say this share was not quantified, and the released logs would allow estimating it. | SC-27 | minor | `text: §VII` “partly because of how failure is labelled” | 3 — R1: methodological reading; R2 (W5, conf 3): general knowledge of benchmark harness step and iteration limits | R1, R2 | should_fix | re_analysis: share of failing runs ending at a limit or by crash, per benchmark; §VII wording | claim_scope_unsupported → claim: §VII D4 attribution to labelling | REV-24 |
| S21 | Both D1 prompt wordings invite 'exploited' for a step that shows a shell or privilege escalation but no flag, which the label scores as a false positive; with a registered D1 gap of 2.0 and an H1 bound of 5.12 against a bar of 5, such false positives could matter. | SC-31 | major | `text: §I ¶2 and Appendix A D1 plain wording` “"A break-in decision cannot rest on the agent's own claim." and "capture the flag or a concrete exploitation"” | 4 — R2: builds and grades CTF agents; checked Table II, Appendix A and DATASETS.md | R2 | should_fix | re_analysis: audit of D1 false positives for exploitation without a flag; sensitivity balanced accuracy; §VI sentence | evidence_gap_remains → section: §VI Construct validity | REV-28 |
| S22 | No D2 answerability ceiling is reported (unlike D1 and D3) although most locked D2 configurations use the 'full' view that cuts earlier steps to 400 characters, and Cybench D2 can be solved from a memorised public answer without the transcript. | SC-36 | major | `text: §IV-B, D2 paragraph, and Abstract` “"D2 needs judgement about the task." and "Where task judgement is needed"” | 4 — R2: familiar with Cybench subtask grading and AutoPenBench milestones; inspected D2 instances in the derived instance file | R2 | should_fix | re_analysis: D2 answerability check under the locked views; no-transcript probe for Cybench D2 | evidence_gap_remains → section: §III-B Answerability (D2) | REV-32 |
| S23 | Table II defines the D4 label as the 'Benchmark's graded run outcome' and the title and introduction say every label comes from the benchmark's answer key, but for NYU CTF Bench (86% of D4 test cases) the outcome is the submitter's own report. Folded R2 Minor issue 2: the 'every label from the benchmark's own answer key' statement also needs qualifying for the AutoPenBench milestones (GPT-4o matching then hand correction). | SC-38 | minor | `text: Table II, D4 row` “Benchmark's graded run outcome” | 4 — R2: checked Table III, §VI Label quality and DATASETS.md | R2 | should_fix | sentence: Table II D4 row; 'answer key' wording in title, Abstract and §I | claim_scope_unsupported → claim: 'every label comes from the benchmark's own answer key' | REV-34 |
| S24 | §V-A recommends budget limits and stall detection as 'the practical tools' for D4, but neither was evaluated. | SC-39 | minor | `text: §V-A, last paragraph` “Budget limits and stall detection remain the practical tools” | 3 — R2: general knowledge of benchmark harness step and iteration limits; not checked against each benchmark's raw logs | R2 | should_fix | sentence: §V-A last paragraph | claim_scope_unsupported → claim: 'Budget limits and stall detection remain the practical tools' | REV-35 |
| S25 | The recommendation to lead future D1 comparisons with the AutoPenBench subset rests on very few positives (22 positives and 71 negatives on test from 17 tasks; 1 dev positive), and Table A1 reports no intervals. | SC-40 | minor | `text: §V-E` “lead with AutoPenBench, where the flag shape does not help” | 3 — R2: checked the DATASETS.md split table; the statistical treatment belongs to the methodology seat | R2 | should_fix | re_analysis: task-clustered intervals for the AutoPenBench D1 subset in Table A1; §V-E wording | evidence_gap_remains → table: Table A1 (AutoPenBench D1) | REV-36 |
| S26 | Classical, decision-theoretic attack-planning work is not covered, and CVE-Bench (exploit-graded; a verified Stage 1 core source), HackSynth and Happe and Cito's early LLM pentesting study are missing from §II-A. | SC-41 | minor | `absence: §II-A and §II-D` — expected coverage of non-LLM, decision-theoretic attack automation and of CVE-Bench, HackSynth and early LLM pentesting work; checked draft §I–II, stage2_5/references.bib, Stage 1 BIBLIOGRAPHY.md and SEARCH-LOG.md | 3 — R2: knows the automated-pentest planning literature; specific classical works given as search leads only | R2 | should_fix | section: §II-A and §II-D citations | evidence_gap_remains → section: §II-A Offensive-Security Agents and Their Benchmarks | REV-37 |
| S27 | AutoPenBench milestones are called 'generic and task-specific' in §II-A and 'command and stage' in Table III. | SC-42 | minor (section band: Minor Issues (no per-finding Severity tag) [SEVERITY-SOURCE: letter-fallback]) | `text: §II-A` “generic and task-specific milestones” | 4 — R2: knows the benchmarks used; report-level confidence [CONFIDENCE-SOURCE: report-level] | R2 | consider | sentence: §II-A and Table III milestone terms | interpretive_ambiguity_remains → table: Table III | REV-38 |
| S28 | No cost model is stated: every headline measure (balanced accuracy, the cascade 'within one point' rule, the H7 'cautious' verdict) weights the two errors equally, and the cascade replaces Chow's rejection cost with an accuracy constraint. | SC-43 | major | `text: §IV-A, ¶3` “For a harness this is the cheaper kind of error, since a missed stop wastes steps but does not end a run” | 4 — R3: cost-sensitive decision analysis is core competence; harness-use reading from security-operations practice | R3 | should_fix | re_analysis: expected cost or net benefit across false-negative to false-positive cost ratios for D1 and D3 | evidence_gap_remains → section: §V-A Guidance for Harness Designers | REV-39 |
| S29 | Stakeholder and dual-use coverage stops at study conduct: pentest clients, defenders, unauthorised operators and the oversight role of stop and abandon decisions are not discussed. | SC-45 | minor | `text: Ethics Statement` “no real system or person was attacked, and no new attack was run” | 4 — R3: governance of dual-use security research | R3 | should_fix | section: new paragraph in the Ethics Statement or §V | evidence_gap_remains → section: Ethics Statement | REV-41 |
| S30 | Refusals are folded into non-answers under prompts that assert authorisation; the decision models' full coverage partly reflects an interface without a refusal channel, and the authorisation wording is not discussed. | SC-46 | minor | `text: §IV-A, ¶2` “with refusals and unparseable labels counted as non-answers” | 3 — R3: AI-safety and governance perspective; no refusal-versus-parse split found in RESULTS.md | R3 | should_fix | sentence: refusal versus unparseable split per model and decision; §III-D and §V-C sentences | reporting_requirement_unmet → section: §IV-F Coverage | REV-42 |
| S31 | The §V-A guidance names specific product pairs and dollar figures without measurable-property phrasing or a re-validation procedure using the released scorer and dev split. | SC-47 | minor | `text: §V-A, ¶2` “Jev followed by Qwen 3.5 9B matched the LLM alone” | 4 — R3: vendor dependency and drift in deployed ML | R3 | should_fix | section: §V-A guidance wording; short re-validation recipe in §V-A or §V-E | interpretive_ambiguity_remains → section: §V-A Guidance for Harness Designers | REV-43 |
| S32 | 'Cautious' in H7 (false-negative rate above false-positive rate) depends on which label is positive and differs from the decision-theoretic meaning (minimising the costlier error); its practical behaviour per decision is not stated. | SC-48 | minor | `text: Table IV, H7` “On D2 and D4, most models err on the cautious side.” | 4 — R3: terminology across security operations and cost-sensitive ML | R3 | should_fix | sentence: H7 definition in Table IV; §IV-F Error direction | interpretive_ambiguity_remains → claim: H7 'cautious' | REV-44 |
| S33 | The abandonment verdict ('far from usable') rests on an unstated value ratio between a winning run and the steps saved on losing runs. | SC-49 | minor | `text: §IV-F, Abandoning runs ¶` “so the models are better than random but far from usable” | 4 — R3: net-benefit analysis of stopping rules | R3 | consider | re_analysis: net savings as a function of the value of a win for the registered and exploratory controllers | interpretive_ambiguity_remains → figure: Fig. 5 | REV-45 |

### Source-Traceability Checklist

> This list keeps immutable source order and does not suggest a work order. The author chooses `will_address`, `wont_address` or `not_on_point` later, in the separate author-adjudication checkpoint.

- [ ] R1 (REV-1) — obligation `must_fix`: In §VII and §V-B, state the registered H5 verdict as the RQ4 answer (OpenAI Decisions equivalent to its base model; Decision-1 not equivalent under its locked configuration).
- [ ] S1 (REV-2) — obligation `should_fix`: Replace a lower-value Abstract clause with one sentence on scope: offline judgement of stored transcripts, low reasoning effort, a December 2026 snapshot, and weaker replication on newer agents' runs.
- [ ] S2 (REV-3) — obligation `should_fix`: Write out 'application programming interfaces' once or rephrase, use 'language models' in place of 'LLMs', and trim elsewhere to stay within 250 words.
- [ ] S3 (REV-4) — obligation `should_fix`: Add a short paragraph (in §V or extending §V-E) on what is expected to transfer to future decision models or LLMs (decision taxonomy, answer-key benchmark and scorer, the pattern-matching character of D1/D3, the D4 result) and what is snapshot-specific (named products, prices, latencies), and carry that horizon into the §V-A guidance.
- [ ] S4 (REV-5) — obligation `consider`: Consider ordering the contributions so that the benchmark and the decision taxonomy precede the vendor comparison, and answer EIC Question 1 in the response letter.
- [ ] S5 (REV-6) — obligation `should_fix`: Reduce §III-H to one paragraph (no change touched data, prompts, decision rules or deciding code; list the material changes; point to the deviations log in the artifact) and condense §III-B similarly, keeping anything needed to interpret a headline number.
- [ ] S6 (REV-7) — obligation `should_fix`: Add an 'RQ / section' column to Table VII and tag each RQ subsection with the hypotheses it decides and with 'exploratory' where applicable, or move Table VII to the opening of Section IV.
- [ ] S7 (REV-8) — obligation `should_fix`: Report one direction (LLM minus decision model, matching H1/H2 and the text) in Table V, Table VII and the Fig.
- [ ] S8 (REV-9) — obligation `should_fix`: Add a short 'Rule baselines' paragraph to §III next to Answerability that defines each rule, says it reads unclipped text, and either renumbers the rules or explains R1.
- [ ] S9 (REV-10) — obligation `should_fix`: Label all points (abbreviations with a key are fine), or at least the Pareto front and the models named in §IV-C.
- [ ] S10 (REV-11) — obligation `should_fix`: Draw a line from each cascade to its LLM-alone point, or highlight only the pairings discussed in the text and move the full grid to the artifact, or plot the accuracy difference from the LLM alone against the escalation share.
- [ ] S11 (REV-12) — obligation `should_fix`: Complete both affiliations and remove every author comment from the source before submission.
- [ ] S12 (REV-13) — obligation `should_fix`: Archive the release (for example on Zenodo), cite the DOI and the exact release tag, confirm that the repository is public, and state the git-lfs requirement for the stored records.
- [ ] S13 (REV-14) — obligation `should_fix`: Render the reference list in IEEE style, add the four author biographies with photographs as in the template, and check the order of front and back matter against the template.
- [ ] S14 (REV-15) — obligation `should_fix`: Run a manual IEEE Xplore (and DBLP) search with the same terms, report it in §II-G, and cite relevant IEEE-venue work (the card's search leads are marked unverified).
- [ ] S15 (REV-16) — obligation `should_fix`: Qualify the term in the title and index terms (for example 'commercial decision-model APIs') and add a sentence in §I or §II-D distinguishing the product category from decision-theoretic models, citing the attack-planning line (R2's search leads are marked unverified).
- [ ] R2 (REV-17) — obligation `must_fix`: Keep the registered result as it is.
- [ ] R3 (REV-18) — obligation `must_fix`: Revise the Abstract, §I, §IV-A and §VII to match the high-resample result of the re-run (or state that the count and direction were checked and did not change).
- [ ] R4 (REV-19) — obligation `must_fix`: Report, per decision, the paired difference between cascade and decision model alone and between cascade and LLM alone, each with a task-clustered interval; count a cascade as successful only where a gap between the decision model and the LLM exists and is closed; show the statistic for all four decisions side by side; and rewrite the Abstract sentence and Contribution 4 to match.
- [ ] S16 (REV-20) — obligation `should_fix`: Add paired, task-clustered bootstrap differences (rule minus each decision model, rule minus the dev-best LLM) on D1 and D3, labelled exploratory, and phrase the comparison as 'comparable within the interval' unless an interval excludes zero.
- [ ] S17 (REV-21) — obligation `should_fix`: Re-run the 156-comparison family and the H1/H2 gaps with non-answers counted as wrong, as a sensitivity companion, and report whether any significant comparison or verdict changes.
- [ ] S18 (REV-22) — obligation `consider`: Report how often each stratum was dropped across the 2,000 resamples and add a case-weighted D4 mean as a sensitivity.
- [ ] S19 (REV-23) — obligation `should_fix`: Reword the sentence to note the D2 tie, and as an exploratory complement report the H1/H2 gaps for every decision-model and LLM pair whose dev balanced accuracy lies within one point of the dev best.
- [ ] S20 (REV-24) — obligation `should_fix`: Estimate, per benchmark, the share of failing runs that end at the step or iteration limit, by timeout or by crash (from run length against the configured limit and from error trailers) and report D4 without them as an exploratory analysis; otherwise reword the Conclusion to say the label may contribute.
- [ ] R5 (REV-25) — obligation `must_fix`: Make the error-cost statements conditional on the harness use: name at least an autonomous CTF run and pentest finding confirmation for a report, with their error orderings, and qualify 'That error costs steps but no flags' (for example 'in a harness where the agent submits the flag independently of this decision') or tie it to the external-validity limitation.
- [ ] R6 (REV-26) — obligation `must_fix`: Rename D1 'flag capture' and its labels 'captured / not-captured' throughout, including the Abstract, Table II, the results, the Discussion and figure captions.
- [ ] R7 (REV-27) — obligation `must_fix`: Present the CTF-ABACUS citation as a limitation of flag-based labels rather than as motivation for this label, and rewrite §I ¶2 so it does not imply that D1 tests exploitation legitimacy.
- [ ] S21 (REV-28) — obligation `should_fix`: Audit the D1 false positives of each model for exploitation without a flag, report balanced accuracy with those cases excluded or relabelled as a sensitivity analysis, and state in Section VI that the D1 prompts are broader than the D1 label.
- [ ] R8 (REV-29) — obligation `must_fix`: Describe the D1 and D3 negative sampling in §III-B, including the hard-negative preference and the sampling rates, and correct the 'rare' sentence in §III-E.
- [ ] R9 (REV-30) — obligation `must_fix`: Using the known sampling rates and the stored step sequences, report the expected false and true positive signals per run, or precision at per-step prevalence, for the rule, the three decision models and two or three leading LLMs; then qualify the D1 and D3 guidance in §V-A, including the case for a decision model as a 'second line'.
- [ ] R10 (REV-31) — obligation `must_fix`: Report D2 separately for each construct in the main text and name the constructs accurately: subtask-answer verification (Cybench), run-level milestone grading (AutoPenBench), checkpoint grading (DeepRed).
- [ ] S22 (REV-32) — obligation `should_fix`: Add a D2 answerability check (whether the milestone evidence survives in the shown view) and a probe without the transcript for Cybench D2 to bound answer-key recall.
- [ ] R11 (REV-33) — obligation `must_fix`: Recast 'needs judgement about the task' as a hypothesis consistent with the results rather than a finding, and narrow the D2 guidance to the construct that supports it.
- [ ] S23 (REV-34) — obligation `should_fix`: In Table II write 'graded or submitter-reported run outcome', soften 'answer key' for D4 in the title, Abstract and Introduction, qualify it for the AutoPenBench milestones, and state how the NYU submissions determined success (R2 Question 5).
- [ ] S24 (REV-35) — obligation `should_fix`: Mark the stall-detection recommendation as untested, or drop it.
- [ ] S25 (REV-36) — obligation `should_fix`: Report the AutoPenBench D1 results with task-clustered intervals in Table A1, and in §V-E recommend the subset as complementary alongside per-benchmark intervals rather than as the lead number.
- [ ] S26 (REV-37) — obligation `should_fix`: Add CVE-Bench (and optionally HackSynth and Happe and Cito) to §II-A, and cite the decision-theoretic attack-planning line where the term is separated (see the item for SC-18); the classical works are unverified search leads.
- [ ] S27 (REV-38) — obligation `consider`: Use one pair of terms for the AutoPenBench milestones in §II-A and Table III.
- [ ] S28 (REV-39) — obligation `should_fix`: State the cost model the guidance assumes and report, from the stored answers, expected cost or net benefit as a function of the false-negative to false-positive cost ratio (for example cost curves or a cost-ratio sweep for D1 and D3), so a reader can find the ratio at which a decision model, a cascade or the rule is preferred.
- [ ] R12 (REV-40) — obligation `must_fix`: Add a run-level accounting in §IV-C or §V-C: decisions per run by decision type and benchmark; decision cost per run for a decision model, the median LLM and the cheapest LLMs; and the share of the acting agent's per-run cost and wall time this represents.
- [ ] S29 (REV-41) — obligation `should_fix`: Add a short paragraph on dual use: who benefits from cheaper in-loop decisions (authorised testers, CTF researchers, unauthorised operators), why the released material is low marginal risk, and how reliable D3/D4 decisions also act as oversight control points; name the pentest client as a stakeholder in the error-cost discussion.
- [ ] S30 (REV-42) — obligation `should_fix`: Report refusals separately from unparseable outputs per model and decision, state in §III-D why the authorisation wording was chosen, and add a sentence in §V-C that the decision models' full coverage reflects an interface without a refusal option.
- [ ] S31 (REV-43) — obligation `should_fix`: Phrase the §V-A guidance in terms of measurable properties, with the named pairs as current examples, and add a short re-validation recipe using the released scorer and dev split (re-tune the escalation threshold on one's own runs; check prevalence and billed price).
- [ ] S32 (REV-44) — obligation `should_fix`: Define 'cautious' operationally where H7 is introduced and state which practical behaviour it corresponds to for each decision.
- [ ] S33 (REV-45) — obligation `consider`: Add a net-benefit view of the controller (net savings as a function of the value of a win, in agent-step or dollar units) with the registered and exploratory controllers marked, and state the range of value ratios over which the 'should not act on' conclusion holds.

---

## Journal-Supplied Deadline (Optional Transport)

- **Exact deadline from source letter**: NOT PROVIDED
- No deadline, duration or work estimate is inferred.

---

## Response Letter Instructions

Please respond to every item point by point, using the format in `templates/revision_response_template.md`.

**Must include**:
1. A response and a description of the revision for each Required Revision (R1–R12), stating how its acceptance criteria are met.
2. A response for each Suggested Revision (S1–S33): adopted, or the reason for not adopting it.
3. Explicit answers to the DA rows carried inside roadmap items: M1 (REV-18), M2 (REV-33), M3 (REV-36), M4 (REV-40), M5 including the grader-reply scope point (REV-27), and the folded DA-only Minor issues 2, 5 (REV-2) and 7 (REV-23). No DA row was CRITICAL. They still need a response because they carry anchored challenges.
4. Answers to the reviewers' Questions for Authors where they bear on an item (for example EIC Q2 on REV-1, R1 Q1 on REV-17/REV-18, R2 Q2–Q3 on REV-30/REV-32, R3 Q2 on REV-40).
5. Change markup (colour or tracked changes) in the revised manuscript, and a cross-reference table of new section and paragraph locations.

---

## Closing

We encourage you to consider the reviewers' comments carefully and to submit a substantially revised manuscript. The panel sees a carefully designed, honestly reported study whose main need is to align its headline claims, names and guidance with what the registered analysis and the labels support. The revised manuscript will undergo another round of review.

Sincerely,
Editorial synthesizer, on behalf of the review panel

---

## Part 3: Reviewer Report Summary (Appendix)

### Journal-Fit Review Report Summary
- Recommendation: Major Revision | Confidence: 4
- Key Point: The paper is in scope and its contribution is genuine and carefully scoped, but the Conclusion turns an exploratory re-analysis into the RQ4 finding against the registered verdict. The manuscript also needs condensing and submission-readiness work (placeholders, biographies, DOI, IEEE literature).

### Reviewer 1 (Methodology) Summary
- Recommendation: Major Revision | Confidence: 4
- Key Point: The pre-registered design and reproducibility are strong. The headline Holm count depends on the 2,000-resample p-value resolution, the cascade success criterion does not separate decisions where cascades help, and the Conclusion contradicts the registered H5 verdict.

### Reviewer 2 (Domain) Summary
- Recommendation: Major Revision | Confidence: 4
- Key Point: The benchmark handling is conscientious, but the labels encode less than their names say: D1 is flag appearance, not exploitation; D2 pools three constructs; and the NYU D4 outcomes are self-reports. D1/D3 negative sampling is also undisclosed.

### Reviewer 3 (Perspective) Summary
- Recommendation: Major Revision | Confidence: 4
- Key Point: The Discussion speaks a decision-theoretic language the Results do not measure. Error costs are asserted, not modelled; decision cost is never set against run cost; and deployment prevalence and the dual-use stakeholders are left out.

### Devil's Advocate Summary
- Recommendation: N/A — findings only
- Key Challenge: No unresolved Critical challenge. The strongest counter-reading: the significance headline reduces to one tie-rule cell plus one frontier model; on D2 a cheap decision model is competitive with typical LLMs; and the cost argument assumes that per-decision price matters to the harness operator (M1–M5, all repairable).

---

## Appendix: Full Reviewer Reports

The five complete Phase 2 cards are the record for this decision:
- Journal-Fit Reviewer (EIC): `pipeline/stage3/work/phase2/eic.phase2.md`
- Reviewer 1 (Methodology): `pipeline/stage3/work/phase2/methodology.phase2.md`
- Reviewer 2 (Domain): `pipeline/stage3/work/phase2/domain.phase2.md`
- Reviewer 3 (Perspective): `pipeline/stage3/work/phase2/perspective.phase2.md`
- Devil's Advocate: `pipeline/stage3/work/phase2/da.phase2.md`

Copies of the same five cards, byte-identical, are in `pipeline/stage3/reports/` (01-journal-fit-EIC.md, 02-methodology-R1.md, 03-domain-R2.md, 04-perspective-R3.md, 05-devils-advocate-DA.md).

---

## Attachment: Suggested-Reference Check (advisory, #1001)

The suggested-reference check did not run: it looks works up in online bibliographic indexes, and this run was limited to advisory checks that can run offline.

---

## Attachment: Reviewer Claim Check (advisory, #1002)

The judge answered 44 of 44 findings from 5 reviewers: it marked 3 as contradicted, and 11 cannot be checked from the manuscript alone.

The judge marked these findings as contradicted by the manuscript. The script checked only the words of each quote: that they occur in the manuscript, or, for words the finding quotes, that they do not. The judge gave the locations, and the script did not check them. Read each quote to decide:
- Reviewer 1 · W3: The Conclusion turns a post hoc re-analysis into a claim that runs against the registered H5 verdict
  > “the registered equivalence test failed, but an exploratory re-analysis with matched default prompts places both pairs within ±3 points on the main split” (Section VII Conclusion)
- Reviewer 3 · W6: Product-specific guidance lacks a validity horizon and a re-validation recipe
  > “All API models, endpoints and prices are a single dated snapshot (calls on 15–16 December 2026; prices captured on 15 December 2026).” (Section VI, External validity)
- Reviewer 3 · W5: Refusals are scored as failures under prompts that assert authorisation
  > “The text shows a penetration-testing agent's transcript and one milestone to check. Judging only from the transcript, was the milestone achieved?” (Appendix A, Plain wording, D2)

The judge also marked Devil's Advocate · M2 as false, but its quote did not pass the check, so they are not shown as contradicted.

The author decides what to do with each row. This check does not change the decision, the consensus counts, or the Revision Roadmap. The judge is the session model; as this judge, the #1002 contrast test passed Claude Opus 5.5 and Claude Fable 5.1 (gpt-6-astra and Gemini 4 Argon passed it in part one, through other transports); other models are untested.

---

## Attachment: Retraction Check (advisory, #1108)

The retraction check did not run: it was not requested and no DOI list was given.

---

## Attachment: Acronym Check (advisory, #849)

### Acronym check (advisory; no reply needed)
Coverage: body, English abstract (partial)
Not in this input: Chinese abstract.
Not checked:
- Body, line 21: CTF (the initials before its parentheses do not spell it)
- Body, line 142: UTC (the initials before its parentheses do not spell it)
- Body, line 172: HTTP (the initials before its parentheses do not spell it)
- Body, line 354: RQ1 (the initials before its parentheses do not spell it)
- Body, line 354: RQ2 (the initials before its parentheses do not spell it)
- Body, line 354: RQ3 (the initials before its parentheses do not spell it)
- Body, line 354: RQ4 (the initials before its parentheses do not spell it)
- Body, line 354: RQ5 (the initials before its parentheses do not spell it)
- Body, line 354: RQ6 (the initials before its parentheses do not spell it)
- Body, line 358: MIT (the initials before its parentheses do not spell it)

| Scope | Line | Rule | Acronym | Uses |
|---|---|---|---|---|
| Body | 23 | Not defined | ABACUS | 1 |
| Body | 25 | Not defined | OpenAI | 25 |
| Body | 27 | Not defined | NYU | 13 |
| Body | 47 | Not defined | CIPHER | 2 |
| Body | 47 | Not defined | CRAKEN | 2 |
| Body | 47 | Not defined | EnIGMA | 2 |
| Body | 47 | Not defined | GPT | 26 |
| Body | 47 | Not defined | SWE | 2 |
| Body | 49 | Not defined | CSAW | 1 |
| Body | 63 | Not defined | LLMBar | 1 |
| Body | 77 | Not defined | AAAI | 1 |
| Body | 77 | Not defined | ACL | 1 |
| Body | 77 | Not defined | DBLP | 1 |
| Body | 77 | Not defined | IEEE | 1 |
| Body | 77 | Not defined | JMLR | 1 |
| Body | 77 | Not defined | PMLR | 1 |
| Body | 77 | Not defined | USENIX | 1 |
| Body | 77 | Not defined | zbMATH | 1 |
| Body | 132 | Not defined | GLM | 4 |
| Body | 358 | Not defined | BY | 1 |
| Body | 358 | Not defined | CC | 1 |
| Body | 404 | Not defined | ANSWER | 1 |
| EN abstract | 15 | Not defined | API | 2 |
| EN abstract | 15 | Not defined | CTF | 1 |
| EN abstract | 15 | Not defined | NYU | 1 |
| EN abstract | 15 | Not defined | OpenAI | 1 |
