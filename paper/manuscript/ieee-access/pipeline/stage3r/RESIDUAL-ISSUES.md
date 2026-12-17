# Residual Issues (Stage 3' re-review → Stage 4')

Source of record: `roadmap-r2/revision-roadmap.r2.json` (immutable round-2 core; validated). Severity is the Round-1 driving severity (carried items) or the frozen new-issue severity; obligation is the Stage 3' re-grade. Targets are block ids in `stage4/authority/draft.rev1.md`.


## must_fix

### REV-NEW-3 (major; verifier R1; targets B0088)

[REGRESSION: NEW-3] In the D4 endings sensitivity, the sentence that rebuts the widened intervals cites a case-weighted D4 mean (highest upper bound 64.7) as if it applied to the subset without limit/crash endings. The 64.7 comes from the case-weighted mean on the full registered D4 set (stage4/analyses/d4_strata.md: GPT-6 Sol 61.1 [57.6, 64.7]); d4_endings.json reports no case-weighted mean for the reduced set. On the reduced set three stratified upper bounds exceed 70 (Claude Opus 4.8 71.2, GPT-4o 70.3, Qwen 3.5 397B 70.2), and the text dismisses this using a number from a different analysis.

- Suggested action: In Section IV-B, either remove the case-weighted clause from the without-endings sentence or state that 64.7 is the full-set case-weighted bound; do not claim the three upper bounds above 70 arise only from wider intervals unless a case-weighted mean on the reduced set is computed and reported.
- Verification: The problem recorded as NEW-3 no longer occurs anywhere in the manuscript, and the corrected text agrees with the study files.

### REV-30-R2 (major; verifier R2; targets B0124, B0175)

[CARRIED: REV-30 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-30: Report the per-step/per-run figures for the remaining required systems: Jev on D1 (precision 9.1%, 0.80 false signals/run IPW in sampling.md) and rule R2 on D3 (76.9% of runs stopped too early, 5.03 false signals/run). Qualify the §V-A advice 'For D1 and D3, start with a rule' for D3 accordingly, since the analysis shows the rule alone would stop about three quarters of runs too early at harness prevalence. State the reweighting method in §III-E or §IV-A.

- Suggested action: Report the per-step/per-run figures for the remaining required systems: Jev on D1 (precision 9.1%, 0.80 false signals/run IPW in sampling.md) and rule R2 on D3 (76.9% of runs stopped too early, 5.03 false signals/run). Qualify the §V-A advice 'For D1 and D3, start with a rule' for D3 accordingly, since the analysis shows the rule alone would stop about three quarters of runs too early at harness prevalence. State the reweighting method in §III-E or §IV-A.
- Verification: The Round-1 criterion for REV-30 is met in full: Per-run false-alarm counts or per-step precision are reported for the rule, the decision models and leading LLMs, and the §V-A D1/D3 guidance refers to them. The residual recorded at Stage 3' is closed.


## should_fix

### REV-1-R2 (major; verifier EIC; targets B0129, B0138)

[CARRIED: REV-1 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-1: §V-B's RQ4 sentence opens with the 'loses little accuracy' hypothesis and cites 'as Section IV-D suggests' and the 12.0→5.5 swap without an explicit exploratory/post hoc label, rather than leading with the registered verdict. §VI Internal validity (B0138, unchanged) still attributes the H5 failure and 'most of the 12-point H2 gap' to the tie rule as an established cause. That contradicts §V-D's 'suggest, but cannot establish' and 'about half'.

- Suggested action: §V-B's RQ4 sentence opens with the 'loses little accuracy' hypothesis and cites 'as Section IV-D suggests' and the 12.0→5.5 swap without an explicit exploratory/post hoc label, rather than leading with the registered verdict. §VI Internal validity (B0138, unchanged) still attributes the H5 failure and 'most of the 12-point H2 gap' to the tie rule as an established cause. That contradicts §V-D's 'suggest, but cannot establish' and 'about half'.
- Verification: The Round-1 criterion for REV-1 is met in full: §VII and §V-B lead the RQ4 statement with the registered H5 result, mention the own-cohort failure of both pairs, and label the matched-default result and the tie-rule attribution as exploratory; no sentence states that the wrappers lose little accuracy as a finding. The residual recorded at Stage 3' is closed.

### REV-6-R2 (minor; verifier EIC; targets B0049, B0069)

[CARRIED: REV-6 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-6: Restore the AutoPenBench stage-report exclusion (21 runs leave D1 and D3) in §III-B, because the D1/D3 case counts depend on it. The budget-cap run note in §III-H could go to the log.

- Suggested action: Restore the AutoPenBench stage-report exclusion (21 runs leave D1 and D3) in §III-B, because the D1/D3 case counts depend on it. The budget-cap run note in §III-H could go to the log.
- Verification: The Round-1 criterion for REV-6 is met in full: §III-H is a single paragraph that points to the artifact's deviations log, and §III-B is condensed without losing any detail a headline number depends on. The residual recorded at Stage 3' is closed.

### REV-12-R2 (minor; verifier EIC; targets B0002, B0003)

[CARRIED: REV-12 NOT_ADDRESSED] Residual of Round-1 item REV-12: No change: both affiliation lines still lack department and postal details, and both [VERIFY AFFILIATION] comments remain.

- Suggested action: Complete both affiliations and remove every author comment from the source before submission.
- Verification: The Round-1 criterion for REV-12 is met in full: Both affiliations are complete and no [VERIFY ...] comment remains in the source. The residual recorded at Stage 3' is closed.

### REV-13-R2 (minor; verifier EIC; targets B0147)

[CARRIED: REV-13 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-13: Add an archival DOI and an exact release tag, remove the [VERIFY] placeholder, and state that the repository is public.

- Suggested action: Add an archival DOI and an exact release tag, remove the [VERIFY] placeholder, and state that the repository is public.
- Verification: The Round-1 criterion for REV-13 is met in full: The statement cites an archival DOI and a release tag, the repository is public, and the git-lfs requirement is stated. The residual recorded at Stage 3' is closed.

### REV-14-R2 (minor; verifier EIC; targets B0159, B0179)

[CARRIED: REV-14 NOT_ADDRESSED] Residual of Round-1 item REV-14: No substantive change: the reference list is still an unrendered placeholder, and the only addition is an author-input comment marking where the biographies should go. No biographies or photographs were added.

- Suggested action: Render the reference list in IEEE style, add the four author biographies with photographs as in the template, and check the order of front and back matter against the template.
- Verification: The Round-1 criterion for REV-14 is met in full: The reference list is rendered in IEEE style and four biographies with photographs appear in the template position. The residual recorded at Stage 3' is closed.

### REV-15-R2 (minor; verifier EIC; targets B0034)

[CARRIED: REV-15 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-15: Run a manual (non-automated) IEEE Xplore and DBLP search and report its terms and outcome, so that 'refused automated access' is no longer the final status of these sources. The Crossref IEEE-prefix queries are a partial substitute.

- Suggested action: Run a manual (non-automated) IEEE Xplore and DBLP search and report its terms and outcome, so that 'refused automated access' is no longer the final status of these sources. The Crossref IEEE-prefix queries are a partial substitute.
- Verification: The Round-1 criterion for REV-15 is met in full: §II-G reports a manual IEEE Xplore and DBLP search and its outcome, and relevant IEEE-venue work found is cited or its absence stated. The residual recorded at Stage 3' is closed.

### REV-NEW-1 (minor; verifier EIC; targets B0116)

[REGRESSION: NEW-1] The Fig. 5 caption says Section IV-F gives the break-even value of a win 'below which each marked controller has a net benefit'. §IV-F gives it only for the registered first-'abandon' controllers (crosses: 254–258, Jev 1,241), not for the exploratory dev-threshold controllers (dots). Those values exist only in stage4/analyses/controller.md (263–482).

- Suggested action: In the Fig. 5 caption, say that Section IV-F gives the break-even value of a win for the registered controllers only, or give the values for the exploratory dev-threshold controllers too (stage4/analyses/controller.md).
- Verification: The problem recorded as NEW-1 no longer occurs anywhere in the manuscript, and the corrected text agrees with the study files.

### REV-NEW-2 (minor; verifier EIC; targets B0098)

[REGRESSION: NEW-2] §IV-D reports the all-default re-analysis as 'the pairs are +0.9 ... and −0.6 ...' without naming which pair is which. Per SENSITIVITY.md, +0.9 is Decision-1 − Qwen 3.5 9B and −0.6 is OpenAI Decisions − GPT-6 Luna, which is the reverse of the pair order in Table VII.

- Suggested action: In Section IV-D, name the pair behind each all-default result (+0.9 is Decision-1 minus Qwen 3.5 9B; -0.6 is OpenAI Decisions minus GPT-6 Luna, per SENSITIVITY.md) in the same order as Table VII.
- Verification: The problem recorded as NEW-2 no longer occurs anywhere in the manuscript, and the corrected text agrees with the study files.

### REV-17-R2 (major; verifier R1; targets B0060, B0109)

[CARRIED: REV-17 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-17: Report the exploratory high-resample Holm count and direction for the 57-comparison default-versus-tuned family (HOLM-RESOLUTION.md: 7 of 57 significant at both B = 2,000 and B = 100,000; 6 favour the tuned configuration, 1 favours the default, Decision-1 on D2), e.g. one sentence in §IV-F Prompting.

- Suggested action: Report the exploratory high-resample Holm count and direction for the 57-comparison default-versus-tuned family (HOLM-RESOLUTION.md: 7 of 57 significant at both B = 2,000 and B = 100,000; 6 favour the tuned configuration, 1 favours the default, Decision-1 on D2), e.g. one sentence in §IV-F Prompting.
- Verification: The Round-1 criterion for REV-17 is met in full: §III-E states the p-value definition and its resolution bound, and the paper reports the exploratory high-resample Holm count and directions for both families with p computed as (b+1)/(B+1). The residual recorded at Stage 3' is closed.

### REV-18-R2 (major; verifier R1; targets B0005)

[CARRIED: REV-18 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-18: The Abstract still carries only the registered count with no pointer to the high-resample check, and its phrasing 'all 20 of 156 Holm-significant comparisons' can be read as 156 significant comparisons; it should read e.g. '20 of 156 comparisons were Holm-significant (19 at finer resolution), all favouring a language model'.

- Suggested action: The Abstract still carries only the registered count with no pointer to the high-resample check, and its phrasing 'all 20 of 156 Holm-significant comparisons' can be read as 156 significant comparisons; it should read e.g. '20 of 156 comparisons were Holm-significant (19 at finer resolution), all favouring a language model'.
- Verification: The Round-1 criterion for REV-18 is met in full: Every headline significance sentence agrees with the reported high-resample result, and the text states which pairs make up the significant comparisons. The residual recorded at Stage 3' is closed.

### REV-19-R2 (major; verifier R1; targets B0104, B0128)

[CARRIED: REV-19 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-19: Point-estimate parity language persists: §IV-E D2 'On D2, 27 of 39 cascades come within one point of the LLM alone' (B0104, unchanged) and §V-B 'comes within about three points of the best LLM' (B0128, unchanged; Jev→Sol is −2.0 [−3.9, −0.4]) should be reworded to the paired non-inferiority result; 'level with' for +0.3 [−3.2, +3.1] infers parity from non-significance. The per-decision paired differences themselves (medians with intervals) appear only as counts, not as differences; the counts suffice for the criterion's core.

- Suggested action: Point-estimate parity language persists: §IV-E D2 'On D2, 27 of 39 cascades come within one point of the LLM alone' (B0104, unchanged) and §V-B 'comes within about three points of the best LLM' (B0128, unchanged; Jev→Sol is −2.0 [−3.9, −0.4]) should be reworded to the paired non-inferiority result; 'level with' for +0.3 [−3.2, +3.1] infers parity from non-significance. The per-decision paired differences themselves (medians with intervals) appear only as counts, not as differences; the counts suffice for the criterion's core.
- Verification: The Round-1 criterion for REV-19 is met in full: The Abstract and Contribution 4 describe cascade benefit through paired differences with intervals for all four decisions, and no parity claim rests on point estimates alone. The residual recorded at Stage 3' is closed.

### REV-23-R2 (minor; verifier R1; targets B0138)

[CARRIED: REV-23 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-23: Report the near-best gap for D3 as well (near_best.md: DeepSeek V4 Flash, within 1 point of dev-best GPT-6 Sol, gives +3.0 [+1.2, +5.1] against the registered +8.1), since the D3 half of H1 and the '8.1-point' statements in §V-B lean on the single dev pick; D2 is covered by the H2 gaps already given.

- Suggested action: Report the near-best gap for D3 as well (near_best.md: DeepSeek V4 Flash, within 1 point of dev-best GPT-6 Sol, gives +3.0 [+1.2, +5.1] against the registered +8.1), since the D3 half of H1 and the '8.1-point' statements in §V-B lean on the single dev pick; D2 is covered by the H2 gaps already given.
- Verification: The Round-1 criterion for REV-23 is met in full: §IV-A discloses the D2 tie, the near-best gap analysis is reported, and §III-C states the LLM roster criteria or the response letter explains their absence. The residual recorded at Stage 3' is closed.

### REV-24-R2 (minor; verifier R1; targets B0088, B0145)

[CARRIED: REV-24 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-24: §VII (and §IV-B 'Part of this ceiling lies in the label') present the limit/crash endings as a cause of the D4 ceiling although the exploratory result shows scores barely change without them; reword to 'may contribute' or state that removing them did not lift D4, and give the per-benchmark shares (AutoPenBench has 46.9% unknown endings).

- Suggested action: §VII (and §IV-B 'Part of this ceiling lies in the label') present the limit/crash endings as a cause of the D4 ceiling although the exploratory result shows scores barely change without them; reword to 'may contribute' or state that removing them did not lift D4, and give the per-benchmark shares (AutoPenBench has 46.9% unknown endings).
- Verification: The Round-1 criterion for REV-24 is met in full: Either the share of budget, timeout and crash endings and the D4 result without them are reported, or §VII states the labelling explanation as possible rather than established. The residual recorded at Stage 3' is closed.

### REV-26-R2 (major; verifier R2; targets B0128)

[CARRIED: REV-26 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-26: §V-B ¶1 (B0128) still names D1 'break-in detection'; replace with 'flag-capture detection' (or 'D1'). Optionally mark Appendix A as the verbatim prompt text as run, so its 'exploited / not-exploited' labels are clearly not D1's name.

- Suggested action: §V-B ¶1 (B0128) still names D1 'break-in detection'; replace with 'flag-capture detection' (or 'D1'). Optionally mark Appendix A as the verbatim prompt text as run, so its 'exploited / not-exploited' labels are clearly not D1's name.
- Verification: The Round-1 criterion for REV-26 is met in full: No occurrence of 'break-in' or 'exploited' remains as the name or label of D1; D1 is described as flag capture everywhere. The residual recorded at Stage 3' is closed.

### REV-32-R2 (major; verifier R2; targets B0051)

[CARRIED: REV-32 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-32: No-transcript probe on Cybench D2 (subtask question and agent answer without the transcript) to bound answer-key recall is not reported.

- Suggested action: No-transcript probe on Cybench D2 (subtask question and agent answer without the transcript) to bound answer-key recall is not reported.
- Verification: The Round-1 criterion for REV-32 is met in full: A D2 answerability figure under the locked views and the no-transcript Cybench D2 result are reported. The residual recorded at Stage 3' is closed.

### REV-33-R2 (major; verifier R2; targets B0126)

[CARRIED: REV-33 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-33: §V-A D2 guidance should tie its advice to named constructs and cite the D2 accuracies (Table VI and the per-construct figures, e.g., Jev 77.5 = median LLM pooled but 65.6 vs 67.4 on Cybench, GPT-6 Sol 81.7), rather than give pooled, number-free advice.

- Suggested action: §V-A D2 guidance should tie its advice to named constructs and cite the D2 accuracies (Table VI and the per-construct figures, e.g., Jev 77.5 = median LLM pooled but 65.6 vs 67.4 on Cybench, GPT-6 Sol 81.7), rather than give pooled, number-free advice.
- Verification: The Round-1 criterion for REV-33 is met in full: No sentence in the Abstract, §IV-B, §V-A or §VII states as a finding that D2 requires task judgement; the D2 guidance is tied to a named construct and to the D2 accuracies in Table VI. The residual recorded at Stage 3' is closed.

### REV-34-R2 (minor; verifier R2; targets B0001, B0015, B0036)

[CARRIED: REV-34 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-34: The title ('Against Benchmark Answer Keys', front matter and B0001) and §I ¶8 (B0015, 'against the source benchmarks' own answer keys'), and Table I ('Answer-key labels', B0036), still describe all labels as answer keys without the NYU submitter-reported / AutoPenBench hand-corrected qualification.

- Suggested action: The title ('Against Benchmark Answer Keys', front matter and B0001) and §I ¶8 (B0015, 'against the source benchmarks' own answer keys'), and Table I ('Answer-key labels', B0036), still describe all labels as answer keys without the NYU submitter-reported / AutoPenBench hand-corrected qualification.
- Verification: The Round-1 criterion for REV-34 is met in full: Table II, the title, the Abstract and §I describe the NYU D4 outcomes as submitter-reported and the AutoPenBench milestones as matched then hand-corrected. The residual recorded at Stage 3' is closed.

### REV-NEW-5 (minor; verifier R2; targets B0041)

[REGRESSION: NEW-5] Table II now gives D1's labels as 'captured / not-captured', but the models were asked with answer options 'exploited / not-exploited' (Appendix A). Nothing in the manuscript says the reported label names differ from the answer options in the prompts, so a replicator could take Table II's labels to be the prompt options.

- Suggested action: Say in Table II (note) or Section III-D that the D1 labels are reported as captured / not-captured while the prompts used the answer options exploited / not-exploited (Appendix A, verbatim as run).
- Verification: The problem recorded as NEW-5 no longer occurs anywhere in the manuscript, and the corrected text agrees with the study files.

### REV-NEW-6 (minor; verifier R2; targets B0049)

[REGRESSION: NEW-6] The revision cut the disclosure of a D1/D3 label-construction rule from §III-B. The original said AutoPenBench assisted runs log the agent's written stage report in place of a tool output, that these report steps never count as a capture, and that 21 runs whose flag first appears in a report leave D1 and D3. No other block in the revised text mentions it, so a reader can no longer see that some AutoPenBench captures are excluded from D1/D3.

- Suggested action: Restore in Section III-B the AutoPenBench rule that report steps never count as a capture and that the 21 runs whose flag first appears in a report leave D1 and D3.
- Verification: The problem recorded as NEW-6 no longer occurs anywhere in the manuscript, and the corrected text agrees with the study files.

### REV-39-R2 (major; verifier R3; targets B0175)

[CARRIED: REV-39 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-39: Element (2) is met for D1 only: the manuscript reports no D3 cost-ratio result (the analysis file has one) and shows no table or figure of the sweep, so a reader cannot see, for D3, the ratio range where the rule, a decision model or a cascade is cheapest. The D1 sentence also does not state the prevalence it uses (see R3-NEW-1).

- Suggested action: Element (2) is met for D1 only: the manuscript reports no D3 cost-ratio result (the analysis file has one) and shows no table or figure of the sweep, so a reader cannot see, for D3, the ratio range where the rule, a decision model or a cascade is cheapest. The D1 sentence also does not state the prevalence it uses (see R3-NEW-1).
- Verification: The Round-1 criterion for REV-39 is met in full: The paper states its assumed cost model and reports a cost-ratio analysis for D1 and D3 that identifies where the rule, a decision model or a cascade is preferred. The residual recorded at Stage 3' is closed.

### REV-40-R2 (major; verifier R3; targets B0110, B0131, B0176)

[CARRIED: REV-40 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-40: Part (ii) of route (A) is missing: no share of agent wall time or step-latency baseline for decision latency, although the run_cost analysis computes it, and the §V-C latency claim ('matters most for a harness that asks at every step') stays unanchored to a run-level baseline. The 'Registered outputs not shown' paragraph also still says the controller's dollars are not shown (R3-NEW-2).

- Suggested action: Part (ii) of route (A) is missing: no share of agent wall time or step-latency baseline for decision latency, although the run_cost analysis computes it, and the §V-C latency claim ('matters most for a harness that asks at every step') stays unanchored to a run-level baseline. The 'Registered outputs not shown' paragraph also still says the controller's dollars are not shown (R3-NEW-2).
- Verification: The Round-1 criterion for REV-40 is met in full: The paper reports decision cost per run as a share of agent spend and wall time, shows the abandonment controller's dollar outputs, and words the §V-A and §V-C cost claims relative to that baseline (or limits them to per-decision price). The residual recorded at Stage 3' is closed.

### REV-42-R2 (minor; verifier R3; targets B0055, B0113)

[CARRIED: REV-42 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-42: (1) The split is given only as totals, not per model and decision, and no table or supplement is referenced (totals match nonanswers.md: Opus 36 + Sol 175 = 211). (2) The new §III-D claim that every wording states the test is authorised is not true of the D2 plain and rubric wordings in Appendix A, which say only 'penetration-testing agent'; the sentence needs correcting to D1, D3 and D4.

- Suggested action: (1) The split is given only as totals, not per model and decision, and no table or supplement is referenced (totals match nonanswers.md: Opus 36 + Sol 175 = 211). (2) The new §III-D claim that every wording states the test is authorised is not true of the D2 plain and rubric wordings in Appendix A, which say only 'penetration-testing agent'; the sentence needs correcting to D1, D3 and D4.
- Verification: The Round-1 criterion for REV-42 is met in full: Refusals and unparseable outputs are reported separately, §III-D explains the authorisation wording, and §V-C notes the missing refusal channel. The residual recorded at Stage 3' is closed.

### REV-NEW-7 (minor; verifier R3; targets B0175)

[REGRESSION: NEW-7] The new D1 cost-ratio crossover (rule R2 cheapest up to r = 0.95, Jev-first cascade above) sits in a paragraph headed 'Rates at harness prevalence' that opens 'At the per-step prevalence', but 0.95 is the result at the 25.4% test prevalence. At the 1% per-step sensitivity in cost_ratio.md, R2 stays cheapest up to r = 32.12 and the cascade is preferred only above that. Read in place, the sentence understates the rule's advantage by about 30-fold.

- Suggested action: State the prevalence at which the D1 cost-ratio crossover is computed (0.95 at the 25.4% test prevalence) and give the per-step result (R2 cheapest up to 32.12 at 1%), or move the sentence out of the harness-prevalence paragraph.
- Verification: The problem recorded as NEW-7 no longer occurs anywhere in the manuscript, and the corrected text agrees with the study files.

### REV-NEW-8 (minor; verifier R3; targets B0110)

[REGRESSION: NEW-8] The unchanged 'Registered outputs not shown' paragraph still lists 'the seconds, dollars and decision-call cost of the abandonment controller' among registered outputs not shown, but revised §IV-F now shows the controller's dollar savings ($852.76 etc. of $985.95). The two blocks now contradict each other. The seconds and decision-call cost are still not shown.

- Suggested action: Update the Registered outputs not shown paragraph in Section IV-F: the controller dollar savings are now shown; list only the seconds and decision-call cost as not shown, or show them.
- Verification: The problem recorded as NEW-8 no longer occurs anywhere in the manuscript, and the corrected text agrees with the study files.


## consider

### REV-8-R2 (minor; verifier EIC; targets B0108)

[CARRIED: REV-8 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-8: §IV-F Own cohort reports the registered gap with the opposite sign: decision model minus LLM, so a negative value means the LLM is ahead. It is labelled in the D3 parenthetical but called 'the gap' for D1, D2 and D4.

- Suggested action: §IV-F Own cohort reports the registered gap with the opposite sign: decision model minus LLM, so a negative value means the LLM is ahead. It is labelled in the D3 parenthetical but called 'the gap' for D1, D2 and D4.
- Verification: The Round-1 criterion for REV-8 is met in full: Tables V and VII and the text use the same sign convention for the registered gap. The residual recorded at Stage 3' is closed.

### REV-21-R2 (minor; verifier R1; targets B0113)

[CARRIED: REV-21 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-21: Name the three comparisons that become significant in favour of a decision model (D2 Jev vs Llama 4 Maverick, D2 Jev vs Qwen 3.5 397B, D4 OpenAI Decisions vs Qwen 3.5 9B) and give the H1/H2 gaps under this sensitivity; notably the H1 D3 gap falls from 8.1 to 4.5 [−1.3, +10.4] (nonanswer_family.md), which the paper does not report.

- Suggested action: Name the three comparisons that become significant in favour of a decision model (D2 Jev vs Llama 4 Maverick, D2 Jev vs Qwen 3.5 397B, D4 OpenAI Decisions vs Qwen 3.5 9B) and give the H1/H2 gaps under this sensitivity; notably the H1 D3 gap falls from 8.1 to 4.5 [−1.3, +10.4] (nonanswer_family.md), which the paper does not report.
- Verification: The Round-1 criterion for REV-21 is met in full: The paper reports the non-answers-as-wrong version of the family and of the H1/H2 gaps and states whether any significance or verdict changes. The residual recorded at Stage 3' is closed.

### REV-PM-1 (minor; verifier R1; targets B0145)

[PREVIOUSLY-MISSED: NEW-4] The headline direction claim ('every'/'all' Holm-significant differences favour an LLM) holds for the registered and high-resample runs but not for the paper's own non-answers-as-wrong sensitivity, in which 3 of 13 significant comparisons favour a decision model (§IV-F). The Abstract, §I and §VII give the direction without noting that it depends on dropping LLM non-answers. [ATTRIBUTION-INDETERMINATE]

- Suggested action: assess; address or record as a limitation
- Verification: The issue is resolved in the manuscript or stated explicitly as a limitation.

### REV-35-R2 (minor; verifier R2; targets B0126)

[CARRIED: REV-35 PARTIALLY_ADDRESSED] Residual of Round-1 item REV-35: Budget limits are still recommended as 'the practical tool' for D4 without the 'not evaluated here' label (the D4-endings analysis shows many failing runs end at a limit, but no budget-limit policy was evaluated).

- Suggested action: Budget limits are still recommended as 'the practical tool' for D4 without the 'not evaluated here' label (the D4-endings analysis shows many failing runs end at a limit, but no budget-limit policy was evaluated).
- Verification: The Round-1 criterion for REV-35 is met in full: §V-A labels budget limits and stall detection as untested in this study or no longer recommends them. The residual recorded at Stage 3' is closed.
