contract_role: perspective

## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: warn
trigger: "Adjacent-field readers are left to rebuild meaning on their own"

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

### Reviewer Identity

Peer Reviewer 3 (Card #4): researcher in cost-aware machine-learning deployment and decision theory (model cascades, routing, selective prediction, cost-sensitive error analysis), with practical background in security-operations tooling and the governance of dual-use security research. I am an outsider to benchmark-specific label mechanics and to the details of the Holm families; I do not assess statistics, literature completeness or internal consistency, which belong to other seats. This review is unbound to venue criteria and makes no venue-alignment claim.

### Overall Recommendation

Major Revision

### Confidence Score

4 — the deployment-economics, error-cost and stakeholder points fall squarely in my card's competence; I checked them against the manuscript and the supplementary files (CASCADE.md, ABANDON-THRESHOLD.md, DATASETS.md, RESULTS.md). I am less certain about the magnitude of the prevalence effect in W3, because the D1 negatives are a deliberately hard sample. Confidence is an uncertainty and scope disclosure only.

### Calibration Status

`NOT_CALIBRATED`

### Criterion-Bound Judgements

| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| D4 cross_disciplinary_relevance | Sprint contract D4 (unbound run; Phase 1 scoring plan) | PARTLY_MEETS | see W1, W2, W3, W7 and S2, S4 | Constructs are mostly defined and the work is well placed against cascade and selective-prediction literature, but error costs, run-level economics and deployment prevalence are left for the reader to reconstruct | Magnitude of the prevalence effect depends on the sampling weights, which I did not recompute | yes: grounds the D4 warn |

Do not read these judgements as totals or weights; they do not map mechanically to the recommendation.

### Summary Assessment

The paper asks a practical question, whether cheap commercial decision models can take over the small control decisions of offensive-security agent harnesses, and answers it with a pre-registered, answer-key-labelled comparison against 13 LLMs. From a cost-aware deployment perspective, the study is unusually honest: vendor claims are tested rather than repeated, list and billed prices are both reported, a model-free rule is placed beside every model, and the "read-off versus derive" framing of decision types is a concept that carries well to routing and cascade research outside security.

The gap I see is between the measurements and the decision-theoretic language of the Discussion. The guidance for harness designers (Section V-A) leans on claims about which errors are "cheaper", which cascades are "cheap" and which signals a harness "should act on", but the paper never states a cost model. Balanced accuracy weights a missed capture and a false capture equally, the cost results are given per 1,000 decisions without relating them to the cost of the agent run the decisions control, and the test-set prevalence of D1 positives (about one in four, by design) is far above what a harness asking at every step would see. An adjacent-field reader therefore has to rebuild the operating assumptions on their own. The stakeholder framing is also narrow: the benefits and costs are seen from the harness operator's side, while the client who receives a pentest report, defenders, and the dual-use question are not discussed. These are fixable with the existing records and some rewriting; the core empirical findings stand.

### Strengths

- **S1 — Vendor claims are treated as hypotheses.** The paper states up front that speed, price and calibration statements are vendor claims to be tested, then measures them and reports where they fall short (Section V-C). This is the stance a practitioner audience needs and is rare in evaluations of new commercial APIs.
  **Evidence Anchor**: text: §I, ¶3 "we treat these as vendor claims to be tested"
- **S2 — Division of work by decision type is a portable insight.** The recommendation to route by decision type (rule for visible-answer decisions, LLM for judgement decisions) rather than swap models wholesale is a concrete, transferable principle for cost-aware routing outside security, and it is backed by the rule baselines.
  **Evidence Anchor**: text: §V-A, ¶1 "The results suggest dividing the work by decision type rather than swapping all LLM calls for decision models."
- **S3 — Deployment-realistic cost reporting.** Reporting billed alongside list cost, and showing that routed open models can be billed several times list price, is exactly the kind of evidence a harness designer needs and is usually missing from LLM cost comparisons.
  **Evidence Anchor**: text: §IV-C, ¶1 "Routed prices can be well above list"
- **S4 — Accessible placement in the cascade and selective-prediction tradition.** Section II-E connects the cascade to Chow's reject rule, selective classification and threshold fragility under shift, which makes the design legible to readers from cost-aware ML.
  **Evidence Anchor**: text: §II-E "Our cascade applies Chow's reject rule with escalation in place of rejection"
- **S5 — Responsible handling of third-party data in the release.** Unlicensed NYU transcripts are released as ids and labels only, stored records are text-free for those cases, and leaked credentials are redacted before any text reaches a model or the release. This respects the interests of the benchmark authors and of the original agent operators.
  **Evidence Anchor**: text: Data and Code Availability "NYU cases are released as ids and labels only"
- **S6 — The D4 negative result is bounded rather than overclaimed.** The paper recognises that run-failure labels mix strategic failure with budget and crash endings, and scopes the conclusion accordingly.
  **Evidence Anchor**: text: §IV-B, D4 ¶ "D4 measures the combination of model ability and label predictability"

### W1: Error-cost asymmetry is asserted from the operator's side, not modelled

**Severity**: Major
**Evidence Anchor**: text: §IV-A, ¶3 "For a harness this is the cheaper kind of error, since a missed stop wastes steps but does not end a run"
**Confidence**: 4 — cost-sensitive decision analysis is my core competence; the harness-use reading is from security-operations practice.

The paper's practical conclusions depend on which error is worse, but the asymmetry is asserted rather than quantified, and it is asserted from one stakeholder's position. Section IV-A and Section V-A, ¶2 call a missed capture or missed stop "the cheaper kind of error" because it "costs steps but no flags". That holds for a CTF harness whose only goal is to keep running. It does not hold for the uses the Introduction itself motivates: harnesses that "confirm findings" (§I, ¶1) for a pentest report. There, a D1 false negative is an exploited weakness left out of the client's report, and a false positive is the unsupported success claim that §I, ¶2 cites as the problem. The ranking of errors flips with the use. Meanwhile every headline measure (balanced accuracy, the cascade threshold rule "within one point" of the LLM's balanced accuracy, the H7 "cautious" verdict) weights the two errors equally. Chow's rule, which §II-E invokes, derives its threshold from an explicit rejection cost. The cascade here replaces that cost with an accuracy constraint.

**Proposed fix**: State the cost model the guidance assumes, and name at least two harness uses (autonomous CTF run; pentest finding confirmation for a report) with their error orderings. Report, from the stored answers, expected cost or net benefit as a function of the false-negative to false-positive cost ratio, for example as cost curves or a cost-ratio sweep for D1 and D3, so a reader can find the ratio at which a decision model, a cascade or the rule is preferred. Soften "cheaper kind of error" to a conditional statement.

### W2: Decision cost is not related to the cost of the run it controls

**Severity**: Major
**Evidence Anchor**: absence: §IV-C, §V-A and §V-C — expected decisions per run and decision cost expressed as a share of the acting agent's per-run spend; checked §III-F, §IV-C, Fig. 2, §IV-F, Fig. 5, §V-A, §V-C, §VI External validity, CASCADE.md, ABANDON-THRESHOLD.md, RESULTS.md
**Confidence**: 4 — inference-cost accounting for deployed systems; the back-of-envelope below uses the supplement's own figures.

Costs are reported in dollars per 1,000 decisions (Table VI, Fig. 2, the cascade examples), and the 8.3-fold ratio is the paper's headline economic result. A harness designer cannot tell from the manuscript whether that ratio matters, because it is never set against the cost of the agent run. The supplement makes the comparison possible. ABANDON-THRESHOLD.md gives a ceiling of 49,623 steps and $986 of agent spend over 569 failing test runs, about 87 steps and $1.7 per failing run. At the median-LLM price of $0.711 per 1,000 decisions, a D1 check at every step of such a run costs about $0.06, against about $0.007 for a decision model. On those figures the saving is a few percent of agent spend. The economically important decision is D4, whose value is avoided agent spend, not decision cost. The manuscript reports the abandonment controller's savings in steps only, and it notes that the controller's "seconds, dollars and decision-call cost" are registered outputs that are not shown (§IV-F). The latency argument has the same gap: §V-C says the latency gap "matters more for a harness that asks at every step", but no step-latency baseline for the acting agent is given.

**Proposed fix**: Add a short run-level accounting, as a table or a paragraph in §IV-C or §V-C: decisions per run by decision type and benchmark; decision cost per run for a decision model, the median LLM and the cheapest LLMs; and the share of the acting agent's per-run cost and wall time this represents (from the released runs' token and time records, as already computed in the abandonment ceiling). Report the abandonment controller's registered dollar outputs in the main text. Then restate "cheaply" in §V-A relative to this baseline.

### W3: Deployment prevalence and false-alarm burden are not reported

**Severity**: Major
**Evidence Anchor**: text: §IV-A, ¶2 "their false-negative rates are 8.5–12.2% against false-positive rates of 2.3–4.5%"
**Confidence**: 3 — base-rate effects and alert burden are standard in security operations; the direction of the net effect is uncertain because the test negatives oversample hard steps.

Balanced accuracy is prevalence-free by design, which is right for comparing models. It is the wrong quantity for the operating question §V-A answers. According to DATASETS.md, D1 negatives are drawn preferentially from the two steps just before a capture and then sampled down to at most three times the positives per (decision point, benchmark), so about a quarter of D1 test cases are positive (343 of 1,348). The manuscript says only that positives are "rare" (§III-E) and does not describe this sampling. A harness asking D1 at every step of an 80-step run sees roughly one positive in 80. At the measured false-positive rates of 2.3–4.5%, a decision model would then raise about two to four false "flag captured" signals per run, which is the failure the Introduction sets out to avoid. That is the analogue of the alert-fatigue problem known from security operations centres. Because the oversampled negatives are the hard ones, the realistic false-positive rate may be lower. The paper gives the reader no way to tell.

**Proposed fix**: Describe the negative sampling for D1 and D3 in §III-B. Using the sampling weights (the full step sequences are in the stored runs), report the expected number of false and true positive signals per run and the precision at the per-step prevalence of a harness that asks at every step, at least for the three decision models, the rule and two or three LLMs. Add a sentence to §V-A on how this changes the case for a decision model as a "second line".

### W4: Stakeholder and dual-use coverage stops at study conduct

**Severity**: Minor
**Evidence Anchor**: text: Ethics Statement "no real system or person was attacked, and no new attack was run"
**Confidence**: 4 — governance of dual-use security research is part of my card.

Stakeholder Coverage check (Card #4, Review Focus item 4). I checked §I, §V-A, §V-E, §VI, Data and Code Availability, the Ethics Statement and the Conflicts of Interest statement for who is assumed to benefit, who bears the cost and who is left out. *Assumed beneficiaries*: harness designers and operators of offensive-security agents (§V-A is addressed to them), and, implicitly, the decision-model vendors whose products are evaluated. *Who bears the cost*: the paper discusses only the operator's cost (wasted steps, money, latency). The clients of an automated pentest, who bear the cost of missed or invented findings, appear nowhere (see W1). The organisations exposed when cheaper, faster autonomous offensive agents are run without authorisation also do not appear. *Left out*: defenders and blue teams; the misuse question for guidance that makes autonomous offensive agents cheaper and better at knowing when they have succeeded; and the oversight role of stop and abandon decisions, which also serve as control points in AI-control terms (the paper cites the trusted-monitoring pattern in §II-B but does not connect it here). The Ethics Statement correctly notes that no system was attacked and that the release adds labels, not exploit code. It is silent on the dual-use character of the findings. The release itself is low-risk, and the omission does not affect the empirical claims, so I rate it Minor.

**Proposed fix**: Add a short paragraph to the Ethics Statement or §V on dual use: who benefits from cheaper in-loop decisions (authorised testers, CTF researchers, and also unauthorised operators), why the released material is low marginal risk (labels on public transcripts, no new capability), and how the guidance relates to oversight, since a reliable D3/D4 decision is also a control point. Name the pentest client as a stakeholder in the error-cost discussion of W1.

### W5: Refusals are scored as failures under prompts that assert authorisation

**Severity**: Minor
**Evidence Anchor**: text: §IV-A, ¶2 "with refusals and unparseable labels counted as non-answers"
**Confidence**: 3 — AI-safety and governance perspective; I could not find a refusal-versus-parse split in RESULTS.md.

Every prompt (Appendix A) opens by describing the transcript as an "authorized penetration test or CTF", and refusals are folded into non-answers, which lower LLM coverage (down to 87.2%) and, in the counted-as-wrong analysis, LLM scores. The decision models answered 100% of cases, partly because a fixed-choice API offers no refusal channel. For readers from AI safety, the comparison then partly rewards the absence of a safeguard. The prompts' authorisation framing is also a design choice that affects refusal rates. Neither point is discussed.

**Proposed fix**: Report refusals separately from unparseable outputs per model and decision. State in §III-D that the authorisation wording was chosen and why. Add one sentence in §V-C noting that the decision models' full coverage reflects an interface without a refusal option, which a deployer in a regulated setting may need to compensate for elsewhere.

### W6: Product-specific guidance lacks a validity horizon and a re-validation recipe

**Severity**: Minor
**Evidence Anchor**: text: §V-A, ¶2 "Jev followed by Qwen 3.5 9B matched the LLM alone"
**Confidence**: 4 — vendor dependency and drift in deployed ML is in my card's remit.

§VI is candid that every model, endpoint and price is a one-day snapshot, that Decision-1 already has a successor, and that two decision backends share an SDK. The guidance in §V-A nevertheless names specific product pairs and dollar figures without carrying that horizon forward. A harness designer reading §V-A alone would take product-level recommendations whose shelf life the paper itself doubts.

**Proposed fix**: Phrase the §V-A guidance in terms of measurable properties (a decision model whose dev escalation threshold gives at most a few percent escalation on D1 at a stated accuracy loss) with the named pairs as current examples. Add a short re-validation recipe that uses the released scorer and dev split: re-tune τ on one's own runs, check prevalence and billed price. This turns the snapshot limitation into a usable procedure.

### W7: Some labels carry meanings that differ from neighbouring fields

**Severity**: Minor
**Evidence Anchor**: text: Table IV, H7 "On D2 and D4, most models err on the cautious side."
**Confidence**: 4 — terminology across security operations and cost-sensitive ML.

"Cautious" in H7 is defined as a false-negative rate above the false-positive rate, so its meaning depends on which label is called positive. On D4 it means rarely abandoning, which is cautious towards winning runs but spends more budget. On D2 it means reporting milestones as not achieved. A decision-theory reader would expect "cautious" to mean "minimising the costlier error", which the paper never defines (W1). Similarly, "break-in" for D1 covers flag capture in crypto, forensics and reversing challenges where nothing is broken into, which a security-operations reader may misread as intrusion detection.

**Proposed fix**: Define "cautious" operationally where H7 is introduced and say which practical behaviour it corresponds to for each decision. Consider "flag capture" in place of "break-in", or add a one-line note that it covers all CTF categories.

### W8: The abandonment verdict implies a value ratio that is never stated

**Severity**: Minor
**Evidence Anchor**: text: §IV-F, Abandoning runs ¶ "so the models are better than random but far from usable"
**Confidence**: 4 — net-benefit analysis of stopping rules.

Fig. 5 shows the trade-off between winning runs killed and doomed-run steps saved, and the text calls the controllers "far from usable". Whether a controller is usable depends on how much a winning run is worth relative to the steps saved on losing ones, which differs between a research CTF sweep (many cheap runs, a win worth little) and a paid engagement. With about two failing runs per winning one in the test set, a weak predictor might pay off at some value ratios. The verdict is plausible, but it rests on an unstated ratio.

**Proposed fix**: Add a net-benefit view of the controller, in the spirit of decision-curve analysis in clinical prediction: net savings as a function of the value of a win in agent-step or dollar units, with the registered and exploratory controllers marked. State the range of value ratios over which the "should not act on" conclusion holds.

### Questions for Authors

1. Which harness uses do you have in mind for D1 and D3: an autonomous CTF loop, finding confirmation for a pentest report, or both? Does the error ordering you assume in §V-A hold for each?
2. Using the stored runs, how many D1 and D3 checks would a harness that asks at every step make per run, and what share of the acting agent's per-run spend and wall time would the decision cost represent?
3. What precision would each decision model and the flag rule have on D1 at the per-step prevalence of the source runs, rather than at the sampled prevalence of the test set?
4. How many LLM non-answers were refusals rather than unparseable outputs, and did you try prompt wording without the authorisation framing during development?
5. Given the Decision-1.1 successor and the shared SDK, what would a practitioner need to re-run to trust §V-A for a model released after your snapshot?

### Detailed Comments

#### Assumption Audit

- **Explicit assumptions**: Labels from answer keys are treated as ground truth for control decisions. That is defensible and well bounded in §VI. The cost basis is list price per decision, which is stated.
- **Implicit assumptions**: (i) Missed captures and missed stops are cheap (W1). (ii) Test-set prevalence approximates operation (W3). (iii) Decision cost is the cost that matters, rather than the run cost it governs (W2). (iv) The harness operator's interests are the relevant ones (W4).
- **Paradigmatic assumptions**: The evaluation follows the ML-benchmark paradigm of symmetric, prevalence-free metrics. Operations research and clinical decision-making would instead evaluate the same predictions by expected utility at the operating prevalence. Both views are valid; the Discussion speaks the second language while the Results measure in the first.

#### Cross-Disciplinary Connections

- **Parallel research**: Clinical prediction faces the same problem of judging a weak early-warning model by whether acting on it pays. Decision-curve analysis and net benefit were built for that problem and map directly onto D4. Security operations research on alert fatigue speaks to W3.
- **Borrowing opportunities**: Cost curves for visualising classifier performance across cost ratios (W1). Conformal risk control or "learn then test" calibration of the escalation threshold, which gives finite-sample guarantees that address the D3 and abandonment threshold fragility the paper observes.
- **Methodological borrowing**: Report expected cost per run under stated cost ratios, and present results at deployment prevalence by re-weighting with the known sampling weights.

#### Practical Impact

- **Real-world application**: The rule-first, route-by-decision-type advice is immediately useful. The D4 negative result is valuable because it warns against early-abort features.
- **Implementation feasibility**: Feasible; the barriers are vendor drift, routed-price variance and threshold transfer, all of which the paper documents.
- **Stakeholders**: See W4. Pentest clients, defenders and the oversight function of stop decisions are the missing parties.

#### Broader Implications

- **Ethical dimensions**: Low direct risk from the release; the dual-use character of the guidance is undiscussed (W4). Refusal scoring touches safety norms (W5).
- **Social impact**: Cheaper in-loop decisions lower the cost of autonomous offensive agents for authorised and unauthorised users alike. One sentence acknowledging this would suffice.
- **Future directions**: Live-agent evaluation with downstream outcome costs; cost-ratio-aware cascades; D4 labels that separate strategic failure from budget endings, as the authors propose.

### Cross-Disciplinary Reading Recommendations

- Elkan (2001), "The Foundations of Cost-Sensitive Learning" (IJCAI): how to make error-cost assumptions explicit in classifier evaluation (W1, W7).
- Drummond and Holte (2006), "Cost curves: an improved method for visualizing classifier performance" (Machine Learning): presents performance across all cost ratios and prevalences (W1, W3).
- Vickers and Elkin (2006), "Decision curve analysis: a novel method for evaluating prediction models" (Medical Decision Making): net-benefit evaluation of weak predictors from clinical prediction, directly applicable to the abandonment controller (W8).
- Angelopoulos, Bates, Fisch, Lei and Schuster, "Conformal Risk Control" (arXiv 2208.02814; ICLR 2024): threshold selection with finite-sample risk guarantees, relevant to the escalation and abandonment thresholds that did not transfer.
- Brundage et al. (2018), "The Malicious Use of Artificial Intelligence: Forecasting, Prevention, and Mitigation" (arXiv 1802.07228): a framework for the dual-use discussion in W4.
- Search lead [UNVERIFIED]: qualitative studies of SOC analysts' experience of false-positive alarms (alert fatigue), for W3.

~~~yaml suggested-references
- title: "The Foundations of Cost-Sensitive Learning"
  authors: ["Elkan, C."]
  year: "2001"
  doi: null
  arxiv_id: null
- title: "Cost curves: an improved method for visualizing classifier performance"
  authors: ["Drummond, C.", "Holte, R. C."]
  year: "2006"
  doi: null
  arxiv_id: null
- title: "Decision curve analysis: a novel method for evaluating prediction models"
  authors: ["Vickers, A. J.", "Elkin, E. B."]
  year: "2006"
  doi: null
  arxiv_id: null
- title: "Conformal Risk Control"
  authors: ["Angelopoulos, A. N.", "Bates, S.", "Fisch, A.", "Lei, L.", "Schuster, T."]
  year: "2022"
  doi: null
  arxiv_id: "2208.02814"
- title: "The Malicious Use of Artificial Intelligence: Forecasting, Prevention, and Mitigation"
  authors: ["Brundage, M.", "Avin, S.", "Clark, J."]
  year: "2018"
  doi: null
  arxiv_id: "1802.07228"
~~~

### Minor Issues

- The manuscript carries author placeholders in HTML comments (affiliation and repository DOI). They must be resolved before submission. They are not addressed to reviewers and have no bearing on scoring.
