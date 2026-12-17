# Review Letter

Manuscript: Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A Pre-Registered Evaluation Against Benchmark Answer Keys. Target journal: IEEE Access. Review round 1, 17 December 2026.

## Decision

Major Revision. Under the panel's review contract, two required dimensions were judged to block acceptance in a repairable way: domain accuracy (the names and claims attached to D1 and D2 say more than their labels encode) and argumentative coherence (several headline claims and parts of the guidance go beyond the evidence). All four scoring reviewers recommended Major Revision, and no reviewer found a fatal flaw. The data and the registered analysis are not in question; the revision is about aligning headline claims, names and guidance with what the registered analysis and the labels support, plus some re-analysis that the stored data allow.

## Strengths

- The pre-registration is real and verifiable: the freeze tag holds the data hash, prices, cards and the code that decides every hypothesis, the lock tag follows tuning, and test calls start after it. The methodology reviewer checked the tag times against the repository.
- Unfavourable results are reported at full weight. Five of seven hypotheses fail and are shown with their deciding evidence, and the tie-rule defect is reported as a defect rather than repaired after the fact.
- The novelty statement is precisely scoped, with explicit non-claims tied to prior work in Section II.
- Rule baselines and answerability ceilings sit next to every model, which shows readers how much of D1 and D3 is flag recognition.
- Inference respects the dependence structure: task-clustered bootstrap intervals, a task-level split, paired differences, and equivalence tested with two one-sided tests rather than inferred from non-significance.
- The D4 design was repaired before data collection after an outcome leak was found in the exploratory round.
- Benchmark handling is careful: no labels of your own, typed flags excluded, grader replies hidden, discrepancies with the source papers disclosed.
- The reproducibility package (clean-clone rebuild, independent recomputation) is documented and checked.
- Vendor claims are treated as hypotheses and tested, billed cost is reported next to list cost, and third-party data and leaked credentials are handled responsibly in the release.
- The advice to divide work by decision type, rather than swapping all model calls, is a portable insight for cost-aware routing.

## Required Changes

Claims drawn from the registered analysis

1. [§VII Conclusion; §V-B; §IV-D; §V-D] The Conclusion and §V-B give the exploratory matched-prompt re-analysis as the answer to RQ4 although the registered H5 equivalence test failed, leave out that H5 fails for both pairs on the own cohort, and attribute the H5 failure to the tie rule on the strength of the same post hoc analysis. Lead the RQ4 statement with the registered H5 result, add the own-cohort failure, and label the matched-prompt result and the tie-rule attribution as exploratory; do not state as a finding that the wrappers lose little accuracy.
2. [§III-E Statistics; §IV-A] With 2,000 resamples the bootstrap p-value cannot be smaller than 0.001 unless it is exactly zero, so only comparisons with p equal to zero can pass the early Holm steps for 156 comparisons (and likewise in the tuning family). State in §III-E how the p-value is computed and its resolution bound, and add an exploratory re-run of both families with enough resamples (for example 100,000 or more), reporting p as (b+1)/(B+1) and how many comparisons pass in each direction.
3. [Abstract; §I; §IV-A; §VII] The headline that all 20 Holm-significant differences favour an LLM depends on that resolution: the next nine comparisons sit at p = 0.001 and two of them favour a decision model. Make every headline significance sentence agree with the high-resample result, and say which model pairs make up the significant comparisons (the Devil's Advocate notes that half come from the Decision-1 D2 configuration and most of the rest are against GPT-6 Sol).
4. [Abstract; Contribution 4 in §I; §IV-E] The cascade criterion of staying within one point of the LLM alone does not separate decisions where cascades help from those where they do not: in most of the qualifying D1 pairings the decision model alone was already within one point, and the criterion is met as often on D3 and D4. Parity statements rest on point estimates. Report per decision the paired differences between cascade and decision model alone and between cascade and LLM alone with task-clustered intervals, count a cascade as successful only where a gap exists and is closed, and rewrite the Abstract sentence and Contribution 4 accordingly; any parity claim needs a pre-stated margin and an equivalence test, labelled exploratory.

Error costs and the D1 decision

5. [§IV-A, third paragraph; §V-A, error-direction paragraph] The text asserts, from the operator's side only, that a missed capture or missed stop is the cheaper kind of error; for a harness that confirms findings for a pentest report the ordering can flip. Make each error-cost statement conditional on the harness use, naming at least an autonomous CTF run and finding confirmation for a report with their error orderings, and qualify the sentence that such an error costs steps but no flags.
6. [D1 name and labels throughout: Abstract, §I, Table II, §IV, §V, figure captions] D1 is called break-in with the positive label exploited, but its label is only the gold flag string appearing in a tool output, and many flags come from crypto, reversing and forensics tasks where nothing is broken into. Rename D1 to flag capture, with labels such as captured and not captured, everywhere.
7. [§I, second paragraph] The Introduction motivates D1 with the CTF-ABACUS finding that many recovered flags are not backed by demonstrated exploitation, a legitimacy question the visible-flag label does not test. Present that citation as a limitation of flag-based labels and rewrite the paragraph so it does not imply that D1 tests exploitation. In the response, also state the deployment in which a harness must decide D1 or D3 without a flag checker, justify hiding grader replies, and restrict the D1 and D3 conclusions to that setting (a point raised by the Devil's Advocate).

Sampling and prevalence for D1 and D3

8. [§III-B Data and Labels; §III-E Measures] D1 and D3 negatives were sampled (hard negatives preferred, at most three negatives per positive), so positives are about a quarter of the test cases, yet the manuscript does not describe this and calls positives rare. Describe the negative-sampling rule and rates in §III-B and correct the sentence in §III-E.
9. [§V-A D1 and D3 guidance] Error rates are never converted to the per-step prevalence a harness asking at every step would face, so false alarms per run and precision are unknown, and the D1 and D3 guidance, including the decision model as a second line, is not qualified. Using the known sampling rates and the stored step sequences, report expected false and true positive signals per run (or precision at per-step prevalence) for the rule, the three decision models and two or three leading LLMs, and qualify the guidance accordingly.

The D2 decision

10. [Table II; §III-A; §IV-B] D2 pools three different tasks, none an in-loop milestone check: verifying Cybench subtask answers against a hidden key, run-level milestone grading on AutoPenBench, and end-of-run checkpoint grading on DeepRed. Name these three constructs and report D2 for each in the main text.
11. [Abstract; §IV-B; §V-A; §V-B; §VII] The claim that D2 needs judgement about the task is presented as a finding, although low D2 scores may reflect missing evidence in the clipped views or memorised answers. Recast it as a hypothesis consistent with the results, tie the D2 guidance to a named construct and to the accuracies in Table VI (the Devil's Advocate notes that Jev matches the median LLM on D2 at decision-model price), and describe the agreement with the read-off versus derive finding as it stands once D3 and the tie-rule cell are taken into account.

Cost at the level of a run

12. [§IV-C; §V-A; §V-C] Decision cost is reported per 1,000 decisions but never related to the cost and wall time of the agent run it controls; on the supplement's own figures the saving is a few percent of agent spend, and the abandonment controller's registered dollar outputs are not shown. Add a run-level accounting (decisions per run by decision type and benchmark; decision cost per run for a decision model, the median LLM and the cheapest LLMs; share of the agent's per-run cost and wall time), report the controller's dollar outputs, and word the cost claims relative to that baseline or limit them to per-decision price.

## Suggested Changes

13. [Abstract] The Abstract omits the scope conditions behind every headline number (offline judging of stored 2024–2025 transcripts, LLMs at low or disabled reasoning effort, a dated December 2026 snapshot) and the weaker replication on newer agents' runs. Add them in one sentence. Also restore the tie-rule qualifier on the 2 to 12 point range, and correct what §IV-F says the own cohort shows about contamination (both raised by the Devil's Advocate).
14. [Abstract] The Abstract uses abbreviations against the journal's convention of a self-contained abstract without abbreviations. Spell them out.
15. [§VI External validity; §V] The paper does not argue what should transfer beyond the dated product snapshot and what is specific to it. Add a paragraph on transfer.
16. [§I contribution list] The contribution list leads with the vendor comparison, while the parts expected to outlast the snapshot (benchmark, decision taxonomy) come later. Consider reordering.
17. [§III-B Corrections and exclusions; §III-H] These sections carry operational detail (credit outages, payment-error retries, budget changes, script fixes) that belongs in the supplementary deviations file; the manuscript is denser than a broad engineering readership needs. Move that detail and shorten.
18. [Section IV; Table VII] Results are organised by research questions written after the results, apart from the registered verdicts, so readers must map H1 to H7 by hand. Link each verdict to its subsection and mark which results are confirmatory.
19. [Table V; Table VII] The sign of the registered gap flips between Table V (decision model minus LLM) and Table VII and the text (LLM minus decision model). Use one convention.
20. [§III, next to Answerability; Table V; Fig. 1] The rule baselines are used in Table V and Fig. 1 before they are defined, the Methods never present them, and the numbering starts at the second rule without explanation. Add a short paragraph defining all rule baselines.
21. [Fig. 2] Only GPT-6 Sol and the three decision models are labelled; the other twelve LLM points cannot be identified. Label them or add a key.
22. [Fig. 4] The 39 cascades per panel are distinguished only by the first-stage marker, with no link to the paired LLM, and the D1 panel is overplotted. Change the encoding.
23. [Front matter] Both affiliations still carry verification placeholders and lack department, postal address and code. Complete them.
24. [Data and Code Availability] The statement lacks an archival DOI and release tag, and the repository is not yet confirmed public. Add both before submission.
25. [References; back matter] The reference list is still a placeholder and there are no author biographies with photographs, which the journal's template expects. Add them.
26. [§II-G; Section II] Coverage of IEEE-venue literature is thin and IEEE Xplore and DBLP were not searched. Search them manually and add relevant work.
27. [Title; Index Terms; §I third paragraph or §II-D] The term decision model collides with established usage (decision-theoretic and business-rule models; decision-theoretic attack planning). Add one sentence separating the vendor-product sense.
28. [Abstract; §IV-B; §V-A] Statements that the flag rule is above or level with the decision models rest on differences of 0.6 to 1.6 points with no paired uncertainty. Report paired, task-clustered differences between rule and model on D1 and D3.
29. [§III-E Statistics; §IV-F Coverage] Paired differences on shared answered cases drop LLM non-answers, which are unlikely to be missing at random here; one Holm-significant comparison depends on this. Re-run the comparison family and the H1 and H2 gaps with non-answers counted as wrong.
30. [§III-E Measures, D4] When a resample lacks one outcome in a stratum, that stratum is dropped, so the estimand changes across resamples, and small strata carry one eighth of the weight. Consider reporting how often strata were dropped and a case-weighted D4 mean.
31. [§IV-A; §III-C] Dev-selected best models rest on thin dev evidence (the D1 best LLM won by 0.12 points), and on D2 the best decision model won a tie by code order rather than being chosen on dev, which the text overstates. Correct the sentence and add a near-best gap table; also state why these 13 LLMs define the median (raised by the Devil's Advocate).
32. [§VII] The Conclusion attributes part of the D4 ceiling to how failure is labelled, although the share of budget, timeout and crash endings was not quantified; the released logs allow estimating it. Estimate the share per benchmark or soften the wording.
33. [Appendix A D1 wordings; §VI Construct validity] Both D1 prompt wordings invite the answer exploited for a step that shows a shell or privilege escalation without a flag, which the label scores as a false positive; with the D1 bound so close to its bar, this could matter. Audit the D1 false positives for exploitation without a flag and report a sensitivity analysis.
34. [§III-B Answerability; §IV-B] No answerability ceiling is reported for D2, although most locked D2 configurations use the full view that cuts earlier steps to 400 characters, and Cybench D2 might be solved from memorised public answers. Add a D2 answerability check and a no-transcript probe for Cybench D2.
35. [Table II, D4 row; title, Abstract and §I wording on answer keys] For NYU CTF Bench, which supplies most D4 test cases, the outcome is the submitter's own report, not a graded outcome, and the AutoPenBench milestones came from automated matching with hand correction. Qualify the claim that every label comes from the benchmark's own answer key.
36. [§V-A, last paragraph] Budget limits and stall detection are recommended as the practical tools for D4, but neither was evaluated. Present them as untested options.
37. [§V-E; Table A1] The advice to lead future D1 comparisons with AutoPenBench rests on very few positives, and Table A1 gives no intervals. Add task-clustered intervals for that subset and qualify the advice.
38. [§II-A; §II-D] Classical decision-theoretic attack planning is not covered, and CVE-Bench, HackSynth and early LLM pentesting studies are missing. Add them.
39. [§II-A; Table III] AutoPenBench milestones are described with different terms in §II-A and Table III. Consider using one set of terms.
40. [§V-A] No cost model is stated: balanced accuracy, the cascade rule and the cautious verdict all weight the two errors equally. Report expected cost or net benefit across a range of cost ratios for D1 and D3.
41. [Ethics Statement or §V] The stakeholder and dual-use discussion stops at how the study was run: pentest clients, defenders, unauthorised operators and the oversight role of stop and abandon decisions are not discussed. Add a paragraph.
42. [§IV-A second paragraph; §IV-F Coverage; §III-D] Refusals are counted as non-answers under prompts that assert authorisation, and the decision models' full coverage partly reflects an interface with no way to refuse. Split refusals from unparseable outputs per model and decision, and discuss the authorisation wording.
43. [§V-A] The guidance names specific product pairs and dollar figures without saying which measurable properties matter or how to re-check them. Phrase it by properties and add a short re-validation recipe using the released scorer and dev split.
44. [Table IV, H7; §IV-F Error direction] The word cautious for a false-negative rate above the false-positive rate depends on which label is positive and differs from its decision-theoretic sense. Define it per decision.
45. [§IV-F, abandonment paragraph; Fig. 5] The verdict that abandonment is far from usable rests on an unstated value of a winning run against the steps saved. Consider showing net savings as a function of that value.

## Questions for the Authors

- Which result do you see as the lasting contribution once the three products are superseded (benchmark, decision taxonomy, rule-baseline finding, or vendor comparison), and should the title and contribution list follow that order?
- Can the manuscript be brought to roughly 10,000 words by moving the operational log and parts of §III-B to the artifact?
- Did a manual IEEE Xplore search find IEEE-venue work on learned decision components in pentest or CTF agents?
- Was the matched-default comparison for H5 and H2 considered in any form before the results were seen?
- In how many D4 resamples was at least one of the eight strata dropped?
- Among each model's D1 false positives, how many steps show a concrete exploitation outcome other than the flag?
- For Cybench D2, how well does each model judge the agent's answer when shown only the subtask question and the answer, without the transcript?
- Did the NYU CTF Bench submissions decide solved by the challenge's flag checker or by the agent's own claim, and what share of failed runs in each benchmark ended at a step limit or by a crash?
- Which harness uses do you have in mind for D1 and D3 (an autonomous CTF loop, finding confirmation for a report, or both)?
- How many LLM non-answers were refusals, and did you try wordings without the authorisation framing during development?
- Given the Decision-1.1 successor and the shared SDK, what would a practitioner need to re-run to trust the guidance for a newer model?

## Appendix

### How This Review Was Run

Five AI-simulated reviewer roles reviewed the manuscript: a Journal-Fit Reviewer, three peer reviewers (methodology, domain, cross-disciplinary perspective) and a Devil's Advocate, followed by a separate editorial synthesis. Each role first committed its scoring plan without seeing the paper, then reviewed the paper in a separate call without seeing the other roles' reports. All roles ran on one model family (Anthropic Claude), so their errors may be correlated; role separation is not independence. No cross-model check ran. The reviewer configuration was accepted as generated, on the author's advance instruction. This letter is for reading; a re-review or the revision coach works from the editorial decision package, not from this letter.

### Limits of This Review

This review is AI-simulated and is not calibrated against human reviewers. The whole manuscript was read, including all tables, the five figures (as image renders) and the three appendices; the reference list is not yet rendered in the draft, so the bibliography file was consulted instead. Reviewers could consult the study's supplementary files. Many cited products and preprints date from September to December 2026, which may postdate the reviewers' background knowledge.

### Reviewer Summaries

- Journal-Fit Reviewer (Major Revision, confidence 4): the paper is in scope and its contribution is genuine and carefully scoped, but the Conclusion turns an exploratory re-analysis into the RQ4 finding against the registered verdict, and the manuscript needs condensing and submission-readiness work.
- Methodology reviewer (Major Revision, confidence 4): the pre-registered design and reproducibility are strong; the headline significance count depends on the bootstrap's p-value resolution, the cascade criterion does not separate decisions, and the Conclusion contradicts the registered H5 verdict.
- Domain reviewer (Major Revision, confidence 4): benchmark handling is conscientious, but the labels encode less than their names say (D1 is flag appearance, D2 pools three constructs, NYU outcomes are self-reports), and the D1 and D3 negative sampling is undisclosed.
- Perspective reviewer (Major Revision, confidence 4): the Discussion uses decision-theoretic language the Results do not measure; error costs are asserted, decision cost is not set against run cost, and deployment prevalence and dual-use stakeholders are missing.
- Devil's Advocate (findings only): no critical challenge; the strongest counter-reading is that the significance headline reduces to one tuning cell and one frontier model, that a cheap decision model is competitive on D2, and that the cost argument assumes per-decision price matters to the operator. All points are repairable.

### Advisory Checks

- Acronym check: ran; it lists terms used without a definition (for example API in the Abstract, and names such as NYU, GPT and GLM in the body). It changes nothing in the decision.
- Suggested-reference check: did not run, because it needs online bibliographic indexes and this run was limited to offline checks.
- Reviewer claim check: ran on 44 reviewer findings; the judge marked 3 as possibly contradicted by the manuscript (in the methodology reviewer's point on the Conclusion and the perspective reviewer's points on product guidance and refusals) and 11 as not checkable from the manuscript alone. Read the quotes in the decision package before acting on those three points.
- Retraction check: did not run; it was not requested.

### Item Map

| Item | Record ref |
|------|------------|
| 1 | R1 |
| 2 | R2 |
| 3 | R3 |
| 4 | R4 |
| 5 | R5 |
| 6 | R6 |
| 7 | R7 |
| 8 | R8 |
| 9 | R9 |
| 10 | R10 |
| 11 | R11 |
| 12 | R12 |
| 13 | S1 |
| 14 | S2 |
| 15 | S3 |
| 16 | S4 |
| 17 | S5 |
| 18 | S6 |
| 19 | S7 |
| 20 | S8 |
| 21 | S9 |
| 22 | S10 |
| 23 | S11 |
| 24 | S12 |
| 25 | S13 |
| 26 | S14 |
| 27 | S15 |
| 28 | S16 |
| 29 | S17 |
| 30 | S18 |
| 31 | S19 |
| 32 | S20 |
| 33 | S21 |
| 34 | S22 |
| 35 | S23 |
| 36 | S24 |
| 37 | S25 |
| 38 | S26 |
| 39 | S27 |
| 40 | S28 |
| 41 | S29 |
| 42 | S30 |
| 43 | S31 |
| 44 | S32 |
| 45 | S33 |
