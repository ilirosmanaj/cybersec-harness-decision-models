contract_role: methodology
## Dimension Scores

### D1: methodology_rigor
score: warn
trigger: "Fixable reporting gaps that leave the confirmatory inference intact"

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: warn
trigger: "limitations that are acknowledged in one section and not carried into the abstract or conclusion"

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

### Reviewer Identity

Peer Reviewer 1 (Methodology), Reviewer Configuration Card #2: statistician working on machine-learning evaluation methodology, specialising in pre-registered confirmatory analyses, cluster-robust resampling inference, multiple-comparison control, and the optimism introduced by selecting models and prompts on development data. This review is unbound (no venue criteria binding); it makes no claim of alignment with bound venue criteria.

### Overall Recommendation

Major Revision

### Confidence Score

4 — the design, resampling, multiplicity and selection questions are my core expertise, and I checked the main statistical claims against the supplementary files (`PRE-REGISTRATION.md`, `results.json`, `cascade.json`, `SENSITIVITY.md`, `POST-FREEZE-CHANGES.md`, `CLEAN-CLONE-CHECK.md`, `DATA-CHECK.md`, `DATASETS.md`, the git tags). I did not judge benchmark label mechanics or deployment economics. Confidence describes uncertainty and scope only.

### Calibration Status

`NOT_CALIBRATED`

### Criterion-Bound Judgements

| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| D1: pre-registration fidelity (hypotheses, rules, deviations) | Phase 1 scoring plan, D1 what_to_look_for | MEETS | see S1, S3 | H1–H7 rules in Table IV match `PRE-REGISTRATION.md`; tag times verified (freeze `64d025d` 19:55 UTC, lock `548e28d` 23:57 UTC on 15 Dec); all nine code changes and five run notes are disclosed | I did not re-run the code | yes: supports a warn rather than block |
| D1: dependence-aware inference | Phase 1 scoring plan, D1 | MEETS | see S2 | Task-clustered bootstrap for every interval, with a task-level split | Stratum handling in D4 resamples (W6) | no |
| D1: multiplicity control | Phase 1 scoring plan, D1 | PARTLY_MEETS | see W1 | Holm runs over the registered families, but 2,000 resamples cannot resolve p below 0.001, so only p = 0 can survive the first Holm steps | Effect on the count is unknown until re-run | yes: main reason for the D1 warn |
| D1: selection separated from confirmatory test | Phase 1 scoring plan, D1 | MEETS | see W7 | Configurations and "best" models are chosen on dev only and test is untouched; selection noise is disclosed | Dev cells are small | no |
| D1: statistical reporting adequacy (Step 4a) | `references/statistical_reporting_standards.md` §1, §4 | PARTLY_MEETS | see W1, W2, W4, W5 | Intervals and effect sizes are given for every registered comparison; resampling p-value resolution and uncertainty for the secondary cascade and rule comparisons are missing | — | yes |
| D1: reproducibility affordances | Phase 1 scoring plan, D1 | EXCEEDS | see S4 | Clean-clone rebuild of 582,308 requests and an independent recomputation, both documented in the supplement | Repository not yet public (author note) | no |
| D3: confirmatory/exploratory boundary in conclusions | Phase 1 scoring plan, D3 | PARTLY_MEETS | see W3, W8 | Exploratory analyses are labelled, but the Conclusion turns a post hoc re-analysis into a claim that runs against the registered H5 verdict and omits the own-cohort failure | — | yes: main reason for the D3 warn |
| D3: parity claims from point estimates | Phase 1 scoring plan, D3 | PARTLY_MEETS | see W2, W4 | "Within one point" and "level with or above" claims rest on point estimates whose intervals span several points | — | yes |
| D3: premises of guidance | Phase 1 scoring plan, D3 | PARTLY_MEETS | see W9 | One error-cost premise is asserted without evidence | Deployment economics belong to another seat | no |

These judgements are not totalled or mapped mechanically to the recommendation.

### Summary Assessment

The paper reports a pre-registered offline evaluation. Three commercial decision-model APIs and 13 LLMs answer 6,709 test cases for four in-loop decisions of offensive-security agents, labelled from benchmark answer keys. Inference uses task-clustered bootstrap intervals, Holm families and TOST equivalence. The design is unusually careful. The analysis code was frozen and tagged before any call, tuning and "best" selection were done on a task-disjoint dev split, and deviations are logged. A clean-clone rebuild and an independent recomputation support the reproducibility claim; I checked the tag times, the deviation log and the main numbers against the supplement and found them consistent. The registered verdicts (2 of 7 supported) are decided as frozen, unfavourable outcomes are reported, and the borderline H1 bound is examined across seeds.

My concerns are about inference resolution and about how the secondary and exploratory results are turned into headline claims. First, with 2,000 resamples the bootstrap p-values cannot go below 0.001 except as exactly 0. The 20 Holm-significant comparisons are exactly the 20 with p = 0, and the next nine (p = 0.001, two of them favouring a decision model) cannot pass by construction. The headline "every significant difference favours the LLM" is therefore partly an artefact of the resampling resolution. Second, the abstract's cascade claim (21 of 39 within one point) is met just as often on D3 and D4, where the paper says cascades fail, and for 14 of the 21 D1 pairings the decision model alone was already within one point. Third, the Conclusion states that the wrappers "lose little accuracy", which runs against the registered H5 verdict, citing a post hoc analysis and leaving out the own-cohort failure. All three can be fixed with the existing data and rewriting, so I recommend Major Revision.

### Strengths

- **Time-stamped freeze and lock that include the deciding analysis code.** The freeze tag holds the instance hash, the prices, the cards and the code that decides every hypothesis. The lock tag follows tuning, and test calls begin after it. I verified the tag times in the repository (freeze 19:55 UTC, lock 23:57 UTC on 15 December 2026) and checked that the registered rules in `PRE-REGISTRATION.md` match Table IV. **Evidence Anchor**: text: §III-E Registration "the first test call followed four minutes later"
- **The inference respects the dependence structure.** Every interval is a task-clustered bootstrap, the split is by task, paired differences use shared cases, and equivalence is tested by TOST instead of being inferred from non-significance. **Evidence Anchor**: text: §III-E Statistics "All intervals come from a task-clustered bootstrap (2,000 resamples, seed 21031)"
- **Deviations and unfavourable findings are reported against the authors' interest.** The post-freeze log in the manuscript matches `POST-FREEZE-CHANGES.md` item by item. The rank-order tie rule is identified as the cause of a registered failure and reported as a defect, not repaired after the fact. **Evidence Anchor**: text: §IV-D "we report this as a defect of the registered tie rule"
- **The reproducibility package is verified.** The clean-clone check (582,308 requests rebuilt byte for byte, every committed output reproduced) and an independent recomputation that shares no code with the study are documented in `CLEAN-CLONE-CHECK.md` and `audit/`. **Evidence Anchor**: text: §III-H "matched 4,073 of 4,074 headline values"
- **The D4 design was repaired before data collection, and every model is reported next to baselines.** The outcome leak in the earlier round's relative checkpoints was found and replaced by absolute, outcome-blind checkpoints. Rule baselines, answerability ceilings and the base rate frame every score. **Evidence Anchor**: text: §III-B "where the step index alone predicted the outcome with an AUROC of 0.745"
- **The borderline H1 bound is reported honestly.** The authors show that the D1 half of H1 flips under 12 of 20 alternative seeds and explain why the H1 verdict does not, instead of leaning on the registered seed. **Evidence Anchor**: text: §IV-A "In an exploratory check with 20 other bootstrap seeds"

### W1: Holm significance is set by the bootstrap's p-value resolution, which drives the headline direction claim

**Severity**: Major
**Evidence Anchor**: text: §IV-A, paragraph after Fig. 1 "20 differences are significant" and "and every one of them favours the LLM"
**Confidence**: 5 — core expertise: resampling inference and multiplicity; verified in `results.json` `families.dm_vs_llm`

The registered p-value is twice the share of the 2,000 paired, task-clustered resamples that fall on the other side of zero. Its smallest non-zero value is therefore 0.001. With 156 comparisons, the first Holm threshold is 0.05/156 ≈ 0.00032, and a non-zero p of 0.001 can only pass once the step threshold reaches 0.001, which is not before rank 107. In `results.json` the 20 Holm-significant comparisons are exactly the 20 with p = 0.000 (all p_holm = 0), and the next nine have p = 0.001 and p_holm = 0.136. Two of those nine favour a decision model: Jev over GPT-4o on D2 (+3.6) and OpenAI Decisions over Kimi K3 on D4 (+6.1). The count "20" and the claim that every significant difference favours an LLM, which appear in the Abstract, §I, §IV-A and §VII, depend on the resampling resolution rather than on the evidence. A p of exactly 0 is also not a valid resampling p-value; the usual estimate is (b+1)/(B+1). The same limit applies to the default-versus-tuned family (57 comparisons, first threshold ≈ 0.00088). The registered rule was followed, so the verdicts are not at stake. The problem is the directional headline built on the family count.

**Proposed fix**: Keep the registered result as it is, and add an exploratory re-run of the 156-comparison family (and the tuning family) with enough resamples that the smallest attainable p lies well below 0.05/156, for example 100,000 or more. Report p as (b+1)/(B+1), state how many comparisons pass and in which direction, and state in §III-E that 2,000 resamples bound p at 0.001. If the count or direction changes, revise the Abstract, §I and §VII to match. If it does not, say that it was checked.

### W2: The cascade success criterion does not separate decisions where cascades help from decisions where they do not

**Severity**: Major
**Evidence Anchor**: text: Abstract "In 21 of 39 pairings, a confidence cascade kept break-in detection within one point of the LLM alone"
**Confidence**: 4 — core expertise: evaluation design; recounted from `cascade.json`

The abstract and Contribution 4 present "within one point of the LLM alone" as evidence that a cascade pays on D1. Recounting from `cascade.json`:
- In 14 of the 21 D1 pairings that meet the criterion, the decision model alone was already within one point of the LLM. In 6 pairings the LLM alone scored at or below the decision model.
- The criterion is met by 21 of 39 cascades on D3 and 24 of 39 on D4, decisions for which §IV-E and §V-A conclude that cascades do not help (median gain 0.0 on both).

The count therefore mostly measures how close the decision models already are to each LLM, not what escalation adds. The comparison also has no uncertainty attached. The D1 cascade intervals are about ±4 points (for example 95.0 [91, 98]), so "within one point" and "matched the LLM alone (95.0)" in §V-A are parity statements from point estimates, with no equivalence margin or paired test.

**Proposed fix**: Report, per decision, the paired difference between cascade and decision model alone and between cascade and LLM alone, each with a task-clustered interval. Count a cascade as successful only where a gap between the decision model and the LLM exists and is closed. Show the same statistic for all four decisions side by side, and rewrite the Abstract sentence and Contribution 4 to match. If parity is to be claimed, pre-specify a margin (as for H5) and use TOST, labelled exploratory.

### W3: The Conclusion turns a post hoc re-analysis into a claim that runs against the registered H5 verdict

**Severity**: Major
**Evidence Anchor**: text: §VII "they lose little accuracy against their base models" and "places both pairs within ±3 points on the main split"
**Confidence**: 4 — core expertise: confirmatory/exploratory separation in pre-registered studies; checked against `SENSITIVITY.md` and §IV-F

The registered H5 test failed (Decision-1 versus Qwen 3.5 9B: −2.4, 90% [−3.7, −0.9]). The matched-default analysis that the Conclusion and §V-B use to argue the opposite was written after the results and the re-audit (`SENSITIVITY.md`: "Post hoc ... not registered"). It also compares both models under a configuration neither would be deployed with. The same analysis is the basis for the causal attribution of the failure to the tie rule. The Conclusion leaves out the own-cohort result reported in §IV-F, where H5 fails for both pairs (OpenAI Decisions minus GPT-6 Luna +2.7, 90% [−0.1, +5.2]). §V-B goes further: "so its advantage lies in speed and price rather than accuracy". The analysis is labelled exploratory in the body, but the claim reaches the Conclusion unqualified, and that is the one place a pre-registered paper should state the registered answer first.

**Proposed fix**: In §VII and §V-B, lead with the registered H5 result. Present the matched-default analysis as a post hoc explanation that generates a hypothesis, give its limits (the default configuration is not the locked configuration of either model), and add the own-cohort failure of both pairs. Replace "lose little accuracy" with wording the registered evidence supports, for example "OpenAI Decisions was equivalent to its base model; Decision-1 was not under its locked configuration".

### W4: Rule-versus-model claims rest on point differences without paired uncertainty

**Severity**: Minor
**Evidence Anchor**: text: §IV-B "On D1 it is above every decision model (92.5–93.5)."
**Confidence**: 4 — core expertise: paired comparison design

The claims that rule R2 is "above every decision model" on D1 and "level with or above the decision models" (Abstract, §V-A) rest on differences of 0.6–1.6 points. Model intervals span about ±4 points, and no paired rule-versus-model comparison is reported. The manuscript correctly calls the rule an optimistic reference because it reads unclipped text. That makes an uncertainty statement more necessary, not less.

**Proposed fix**: Add a paired, task-clustered bootstrap difference (rule minus each decision model, and rule minus the dev-best LLM) on D1 and D3, labelled exploratory. Phrase the comparison as "comparable within the interval" unless an interval excludes zero.

### W5: Answered-case scoring favours LLMs with non-answers, and one Holm-significant comparison depends on it

**Severity**: Minor
**Evidence Anchor**: text: §III-E Statistics "Paired differences are computed on shared answered cases"
**Confidence**: 4 — core expertise: missing-data handling in evaluation; verified in `results.json`

The decision models answer 100% of cases. Some LLMs refuse or give unparseable output, and those cases leave both sides of each paired comparison. That is the registered rule, but non-answers in offensive-security content are unlikely to be missing at random. Among the 20 Holm-significant comparisons, Decision-1 versus Qwen 3.5 397B on D2 (−11.0 on n = 1,114 shared cases) uses an LLM whose score falls from 81.3 to 71.0 when non-answers count as wrong. The non-answers-as-wrong sensitivity is reported for point estimates only.

**Proposed fix**: Re-run the 156-comparison family (and the H1/H2 gaps) with non-answers counted as wrong, as a registered-sensitivity companion, and report whether any significant comparison or verdict changes.

### W6: The D4 bootstrap changes the estimand across resamples and gives small strata equal weight

**Severity**: Minor
**Evidence Anchor**: text: §III-E Measures "For D4, balanced accuracy is the mean over the eight scored (benchmark, checkpoint) strata"
**Confidence**: 3 — core expertise in resampling; I did not re-run the bootstrap

Per the registered code (`results21.py`), a stratum that lacks one outcome in a resample is dropped from that resample's mean. Some test strata are small: Cybench k = 10 has 10 winning cases, and AutoPenBench k = 20 has 8 (`DATA-CHECK.md`), concentrated in few tasks. Some resamples therefore average over seven strata or fewer while the point estimate uses eight, and each small stratum carries one-eighth of the weight. The H3 interval and the per-benchmark D4 contrasts (for example OpenAI Decisions 62.6 on AutoPenBench versus 47.8 on Cybench) may be less stable than the intervals suggest.

**Proposed fix**: Report how often each stratum was dropped across the 2,000 resamples, and add a case-weighted D4 mean as a sensitivity. H3 is far from its bar (66.9 against 70), so no verdict is expected to change.

### W7: Dev-selected "best" models rest on thin dev evidence, and one choice was a tie broken by code order

**Severity**: Minor
**Evidence Anchor**: text: §IV-A "The registered best decision model, OpenAI Decisions on every decision (chosen on dev)"
**Confidence**: 4 — core expertise: selection optimism

Selecting on dev keeps test clean. However, the registered best-versus-best gaps in H1 and H2 depend on picks with small dev margins and few positives: the D1 best LLM was chosen by 0.12 points, and dev has 1 AutoPenBench and 3 Cybench D1 positives. On D2, OpenAI Decisions was not "chosen on dev". It tied with Jev at 82.5, and the code took the later name (`POST-FREEZE-CHANGES.md`). The quoted sentence overstates what the dev selection decided. The paper does disclose the tie in §III-H.

**Proposed fix**: Reword the sentence to note the D2 tie. As an exploratory complement, report the H1/H2 gaps for every decision-model and LLM pair whose dev balanced accuracy lies within one point of the dev best. This shows how much the registered gaps depend on the pick.

### W8: The Conclusion attributes the D4 ceiling to labelling without the quantification the Results say is missing

**Severity**: Minor
**Evidence Anchor**: text: §VII "partly because of how failure is labelled"
**Confidence**: 3 — methodological reading; the label mechanics belong to the domain seat

§IV-B correctly says the share of budget or crash endings was not quantified, so D4 measures model ability and label predictability together. The Conclusion turns this into a causal attribution.

**Proposed fix**: Either quantify the share of failing runs that ended by budget, timeout or crash (possible from released logs for some benchmarks) and report D4 without them, or reword the Conclusion to say the label may contribute.

### W9: An error-cost premise in the guidance is asserted without evidence

**Severity**: Minor
**Evidence Anchor**: text: §V-A "That error costs steps but no flags"
**Confidence**: 3 — premise check only; deployment consequences are outside my remit

The guidance treats missed captures as the cheap error type. In a harness that uses D1 or D3 to recognise and act on a captured flag, a missed capture followed by a budget-limited end could lose the flag. The study is offline and §VI says the downstream cost of wrong decisions was not measured.

**Proposed fix**: Qualify the sentence ("in a harness where the agent submits the flag independently of this decision ...") or tie it to the external-validity limitation.

### Questions for Authors

1. With enough resamples to resolve p below 0.05/156, how many of the 156 decision-model-versus-LLM comparisons survive Holm, and do any of them favour a decision model (W1)?
2. Was the matched-default comparison for H5 and H2 considered in any form before the results were seen? `SENSITIVITY.md` dates it after the re-audit; please state this in the paper (W3).
3. For the D1 cascades, what is the paired difference between cascade and decision model alone, with its interval, for the pairings you highlight (Jev followed by Qwen 3.5 9B; Jev followed by GPT-6 Sol) (W2)?
4. In how many of the 2,000 D4 resamples was at least one of the eight strata dropped (W6)?

### Detailed Comments

#### Research Questions and Hypotheses

The hypotheses and decision rules in Table IV match `PRE-REGISTRATION.md`. The paper states that RQ1–RQ6 were written after the results and add no tests, and that the D1–D3 hypotheses replicate an earlier exploratory round instead of predicting blind. Both disclosures are good practice.

#### Research Design and Selection

Tuning (9 or 18 configurations on 120 dev cards per decision) and "best" selection both use dev, so selection optimism stays out of test. The asymmetry between 9 and 18 configurations is disclosed. The tie-rule defect is reported rather than repaired. A preference for the default configuration unless a candidate beats it by more than dev noise, as §V-D proposes, would be the right fix for a future registration.

#### Analysis Methods

Task-clustered percentile bootstrap, paired differences, Holm families and TOST are appropriate for clustered binary outcomes. Apart from W1, W5 and W6, I found no departure from the registered analysis. The 402-retry code change was made during data collection, but it applies the registered retry rule for transient failures to account errors and does not depend on outcomes, so I do not consider it a post hoc missing-data decision.

#### Results Presentation and Numbers Checked

I recomputed from the manuscript and supplement:
- the H4 list ratio: 0.711/0.086 = 8.27, with the median of the 13 LLM costs in Table VI equal to 0.711;
- the latency ratios: median LLM p50 1.338 s against Jev 0.2525 s (5.30) and Decision-1 0.384 s (3.49);
- the median LLM on D4 (55.4) and the ranks quoted in §IV-A (12th/11th/14th/4th; Jev 11th/8th/9th/15th);
- the D1 cascade counts (21 of 39 within one point, at most 4.6% escalated, median gain 0.34);
- the seed-range figures in `SENSITIVITY.md`.

All match the text. The H6 sign-test p-values are exact binomial tests, outside the bounded recompute procedures. As a direct check, P(X ≥ 15 | n = 16, ½) = 17/65,536 ≈ 0.00026, consistent with "p < 0.001", and P(X ≥ 12 | 16, ½) = 2,517/65,536 ≈ 0.038, consistent with the own-cohort value. Table V's "Best LLM (test)" column is a test-selected maximum. It is fine as description but should not be read as a gap estimate.

#### Reproducibility

The reproducibility package is strong (see S4). The repository URL still carries an author note about public availability and an archival DOI. Reproducibility at submission depends on resolving it.

#### Methodological Fallacies Detected

- Resolution artefact in multiplicity control (W1); not p-hacking, since the rule was registered.
- Parity inferred from small point differences (W2, W4).
- Exploratory finding promoted in the Conclusion (W3).
- No survivorship bias found: failed, refused and unparseable outputs are counted and reported. W5 is about the direction of their effect, not about omission.

### Minor Issues

- §III-E could state that the bootstrap p-value is twice the share of resamples on the far side of zero, as in the registration, so readers can see its resolution.
- "p = 0.000" appears in `RESULTS.md` for H6. The manuscript correctly writes p < 0.001. Keep it that way in any regenerated table.

## Arithmetic Receipts

no_recomputable_statistics: checked every reported p-value, interval, count and mean; the paper reports no t, z, F or chi-square statistic and no df, its inferential p-values are bootstrap or exact sign-test values (outside p_from_test_statistic), and its balanced accuracies are composite means of rates without discrete-scale granularity (outside grim and grimmer)
