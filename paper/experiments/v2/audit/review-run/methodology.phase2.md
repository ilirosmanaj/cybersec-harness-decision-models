contract_role: methodology

## Dimension Scores

### D1: methodology_rigor
score: block
trigger: "benchmark-derived labels whose validity or independence from the evaluated systems is not established, such that the reported uncertainty or significance cannot be trusted until reanalysed"
block_class: repairable

### D2: writing_and_structure
score: not_assessed

## Review Body

criteria_binding_unavailable

Peer Reviewer 1 (Methodology). I am a statistician working on ML evaluation methodology. No target venue is bound.

**Overall.** The study's data handling meets a higher bar than most agent-evaluation work: the freeze is time-stamped, the inputs are hash-frozen, the split is by task, a clean-room rebuild is byte-exact, and a scorer that shares no code with the study reproduces every printed number. The defects are in what the numbers mean and in how verdicts are reached from them. They are not in the arithmetic. Three problems together put D1 at **block** (repairable):

1. The D4 instances are not a valid forecasting test, because checkpoint timing depends on the outcome. Two other decision points also have label or shortcut problems that were not measured against a baseline: DeepRed's labels are wrong, and D2 can be answered from whether the step is a submission.
2. The confirmatory inference does not match the effect measure. McNemar is run on raw accuracy, ignores clustering, and is Holm-corrected in families that were not registered.
3. The rules that turn estimates into H1–H7 verdicts were set after the freeze. Under the registered wording, at least two verdicts read differently from the published ones.

All of this can be repaired by reanalysing the stored records, plus one re-run of D4 with an outcome-blind design. None of it meets my fatal trigger. The rules were set after the results, but the registered readings can still be computed from the existing records, and on most counts they support the headline claims: parity on D1/D3, a D2 gap in favour of the LLMs, and cost not reaching 10×. So no reanalysis is ruled out.

I tested the audit's own ratings rather than restating them. The table below gives my view where I disagree. The findings carry the arguments.

### Audit ratings and claim statuses re-tested

| Audit item | Audit rating / status | My view | Why |
|---|---|---|---|
| B-3 D4 leak | Blocker; fix = fixed steps *or* hide step number | Blocker; the second fix is insufficient | Checkpoint *timing* is outcome-dependent; see W1 |
| H3 | "Fragile" | Indeterminate under an interval reading; the leak biases *against* H3 | See W11 |
| M-1 H5 Decision-1 | "depends on reading" | The registered text favours one reading, under which H5 is supported | See W2 |
| M-2 H7 | "Not robust" | Not supported under the registered unit (models) | See W3 |
| S-1 H2 | Should-fix; H2 "Verified (tuned)" | Must-fix; the tuned-config support comes from tuning that made the decision models worse | See W4 |
| S-8 McNemar ignores clustering | Should-fix | Must-fix, part of M-3; also a flaw in the *registered* plan | See W5 |
| H6 | "Verified" | Same pooling defect as H7; borderline as a sign count | See W6 |
| S-7 D2 submission shortcut | Should-fix | Must-fix; D2 needs a rule baseline just as D1/D3 (M-6) and D4 (B-3) do | See W7 |
| S-4 latency window | Should-fix | Must-fix as a declared deviation from the registered protocol | See W8 |
| S-6/S-10 own cohort | Should-fix | Must-fix for the contamination claim the registration makes for it | See W9 |
| M-4, M-5, M-6, M-7, M-9, M-10, S-2, S-5 | as rated | Agree | — |

Arithmetic I checked by hand, without bounded receipts. All of it is consistent:
- The §2 decision-instance table sums to 1,737 + 1,594 + 2,242 + 2,900 = 8,473. Dev + test = 1,242 + 7,231. Tasks = 33 + 40 + 200 + 10 = 283. Cybench D4 = (58 + 116) × 2 = 348, which matches the 2× cap.
- H4: 0.589 / 0.113 = 5.21×.
- H1 D1: 96.4 − 92.7 = 3.7 points (2.7 without Mistral). H1 D3: 1.1 points.
- H2: the best decision model under tuned configs scores 80.9 − 10.8 = 70.1, against 75.7 for Jev under default configs. The H2 default-config gap is 5.2.
- Mistral's 15% subsample of 7,231 is about 1,085, against the reported "1,100". That is plausible for a hash-based draw.

### S1: Freeze is time-stamped and test-blind
The test split could not have influenced the prompt configurations or the hypotheses. Separately confirmed: few-shot ids are dev-only and the locked configs are unchanged.
**Evidence Anchor**: text: §4.1 "The first test record comes 11 s after the freeze commit."

### S2: Independent recomputation of every printed number
A scorer that does not import the study code reproduced every value, including bit-identical bootstrap intervals. Arithmetic errors are therefore not the source of any finding below.
**Evidence Anchor**: text: §4.1 "recomputed exactly by a scorer that does not import the study code"

### S3: The unit of resampling matches the unit of dependence
The split is by task, and the primary intervals are task-clustered. Runs and checkpoints are nested in tasks, which is the correct cluster for 7,231 decisions on 238 tasks.
**Evidence Anchor**: text: §2 "Split by task, never by run or step"

### S4: Shortcut baselines are quantified, not just asserted
The audit puts a number on each trivial predictor: AUC from the step index and a dev-chosen threshold for D4, and flag-regex rules for D1/D3. That is the right standard. W7 asks for it to be applied to D2 as well.
**Evidence Anchor**: table: §4 B-3, "AUC of step index alone" table, rows All benchmarks / Cybench / NYU

### S5: Primary measure suits the sampling design
The sampling caps easy negatives at 3× and unsolved runs at 2×, so prevalence is set by design. Balanced accuracy and MCC are the right primary and secondary measures under design-set prevalence. Raw accuracy is not.
**Evidence Anchor**: text: §1 Measures "balanced accuracy per (model, decision point) on test, with a task-clustered bootstrap"

### W1: D4 checkpoint timing is outcome-dependent; hiding the step number does not fix it
**Problem**: Checkpoints sit at 40% and 70% of each run's final length, so where a checkpoint falls depends on the outcome. The audit's second fix is to hide the step number. That does not remove the leak:
- The model still sees the full transcript (state view "full"), so it can count the steps.
- What a run looks like at 40% of a long failed run (often still recon) differs systematically from 40% of a short solved run.

The same timing also drives the utility analysis. Savings are counted from an outcome-placed checkpoint, so tokens "saved" on failing runs grow with their final length. A controller that does not know the final length could not achieve those savings.

Fixed absolute steps fix the timing but bring their own selection problem. Runs that end before step *k* (disproportionately the solves) drop out, which changes the base rate.
**Why it matters**: H3, every abandon-utility figure, and the abandon-threshold study measure a mix of forecasting and length leakage. The step-index rule reaches 63.4 against 69.2 for the best model, so the leak accounts for most of the measured skill.
**Suggestion**: Re-run D4 with checkpoints at fixed absolute steps, with all runs that reach step *k* eligible. Report the conditional base rate at each *k*. Report the step-index baseline next to every D4 number. Recompute savings only from those checkpoints. Until then, label D4 and the utility results exploratory.
**Evidence Anchor**: text: §4 B-3 "checkpoints are placed at 40% and 70% of each run's *final* length, and the prompt shows the step number"
**Severity**: Major
**Confidence**: 4 — core expertise: evaluation design and label construction

### W2: Under the registered H5 wording, Decision-1 vs Qwen3.5-9B is supported, not refuted
**Problem**: The registration says "equivalence", with a ±3 margin, "pooled over D1-D4". The published verdict instead uses a per-decision-point *average* and judges by non-inferiority. Neither choice is in the registered text. The most literal reading is all cases pooled, with the whole interval inside ±3. Under that reading the pair gives +0.2 [−1.6, 2.0], which is equivalent. The published "no" (−4.4) comes from the reading furthest from the text.

The audit calls the readings "equally reasonable". They are not: the text favours pooling. The registration is also internally inconsistent. The hypothesis is worded as non-inferiority ("does not lose") but given an equivalence margin.

The design also confounds the wrapper with the prompt: tuned configurations differ between a decision model and its base. Only the identical-default-prompt reading isolates the wrapper effect, and there it is +3.8 [2.1, 5.4], with the wrapper *better*.
**Why it matters**: A pre-registered verdict is reported as its opposite. The audit's own novelty scan proposed headlining this reversed verdict.
**Suggestion**: Report the registered reading (pooled cases, two-sided interval inside ±3) as confirmatory. Report the macro and identical-prompt readings as sensitivity analyses. State the non-inferiority/equivalence inconsistency as a defect of the registration. Apply the same rule to the own cohort: the OpenAI pair there (−0.03 to +4.25) is not equivalent.
**Evidence Anchor**: text: §1 Hypotheses "points of balanced accuracy, pooled over D1-D4"
**Severity**: Major
**Confidence**: 4 — core expertise: pre-registration and equivalence testing

### W3: H7 fails under its registered unit of analysis
**Problem**: H7 makes a claim about "most models". Counting model × decision cells (24/32) changes the unit after the results were known. Counted per model, cautious on both D2 and D4, the main cohort gives 8 of 16. That is exactly half, not most. The per-decision-point counts (D2 alone, D4 alone) are not reported for the main cohort, so the other plausible registered reading cannot be checked. The FNR > FPR signs are also point estimates, with no interval on FNR − FPR.
**Why it matters**: A secondary hypothesis is reported as "yes" when, under its registered unit, it is "no" or untested.
**Suggestion**: Report the per-model count and the D2 and D4 counts separately, with a cluster-bootstrap interval on FNR − FPR for each model. Mark H7 as not supported under the per-model reading.
**Evidence Anchor**: text: §4 M-2 "Counted per model, only 8 of 16 are cautious on both."
**Severity**: Minor
**Confidence**: 4 — core expertise: hypothesis operationalisation

### W4: H2's tuned-config support comes from tuning that degraded the decision models on D2
**Problem**: The hypothesis table implies these D2 figures:
- GPT-6 Sol scores 80.9 under both configurations.
- The best decision model scores 70.1 when tuned (80.9 − 10.8) and Jev scores 75.7 under the default.

So tuning lowered the best decision model's D2 test score by at least 5.6 points. This fits the audit's S-8: only 1 of 16 models improved on D2 with tuning.

H2 therefore holds comfortably only in the configuration where dev-selected tuning failed on the comparator. Under default configurations the gap is 5.2 points as a point estimate. The audit reports that its paired interval does not clear 5 (S-1).

The audit grades this should-fix and lists H2 as "Verified (tuned prompts)". That is too generous for a core claim.
**Why it matters**: "They lose on milestones" is one of the three headline findings. The ≥5-point margin is not established in the configuration that isolates the models, rather than the tuning procedure.
**Suggestion**: Make the default-config paired interval the H2 test, or report both configurations with equal prominence. State that the tuned-config margin is inflated by tuning that made the decision models worse. Say "full LLMs lead on D2" without the 5-point qualifier unless an interval supports it.
**Evidence Anchor**: table: §3 Hypotheses table, row H2 D2, column Evidence
**Severity**: Major
**Confidence**: 4 — direct arithmetic from the reported values

### W5: Registered paired test mismatches the effect measure and ignores clustering
**Problem**: The registration itself specifies an exact McNemar test. That test treats the ~30 decisions per task as independent, and it tests *raw* accuracy, while the effect and its direction are reported on *balanced* accuracy. The result is "significant" pairs whose balanced-accuracy interval spans zero or points the other way, as M-3 shows.

The audit puts the clustering problem under should-fix (S-8), but it is the larger of the two errors. Intra-task correlation inflates McNemar's evidence by roughly the design effect. Holm was also applied per decision point rather than in the three registered families.
**Why it matters**: Every "pairs differ" count and every Holm-adjusted p-value is not interpretable as registered. Correcting the test is itself a deviation from the registration and has to be labelled as one, not slipped in as a fix.
**Suggestion**: Use the task-clustered paired bootstrap interval of the balanced-accuracy difference (or a cluster-permutation test on it) as the test. Apply Holm within the three registered families. Report the registered McNemar results in an appendix, marked as invalid for the stated reasons.
**Evidence Anchor**: text: §4 M-3 "6 of the 33 decision-model vs LLM pairs called significant point the opposite way."
**Severity**: Major
**Confidence**: 5 — core expertise: clustered inference and multiplicity

### W6: H6 has the same pooling defect the audit flags for H7
**Problem**: H6 counts models whose *macro* balanced accuracy rose (12/16). That is a pooled point-estimate sign count. As a sign test, 12 of 16 under a fair-coin null gives a one-sided P = 2,517/65,536 ≈ 0.038. That is borderline, and no interval or registered per-model test is reported. On D2 alone, only 1 of 16 models improved. The audit marks H6 "Verified" while it marks H7, which has the same structure, "Not robust".
**Why it matters**: The verdict is less secure than its status says. "Tuning helps" does not hold on the decision point where it matters most for H2.
**Suggestion**: Report the registered default-vs-tuned family (paired cluster intervals, Holm) per model and per decision point. Restate H6 per decision point.
**Evidence Anchor**: table: §3 Hypotheses table, row H6, column Evidence
**Severity**: Minor
**Confidence**: 4 — direct computation from the reported count

### W7: D2 has a trivial-rule shortcut but no rule baseline
**Problem**: On AutoPenBench, which is 485 of the 1,594 D2 instances (30%), the rule "the step is a final-answer submission ⇒ achieved" reaches 81.3 balanced accuracy. That is above the best LLM's pooled D2 score. The two figures cover different subsets, so this is suggestive, not a like-for-like comparison. 88 DeepRed D2 items also show an empty step.

The audit requires rule baselines for D1/D3 (M-6) and D4 (B-3). For D2 it rates the same issue should-fix.
**Why it matters**: H2 is read as a "judgement gap". Part of the D2 signal may come from recognising that a step is a submission, a shortcut that models may use unevenly.
**Suggestion**: Report the submission rule as a D2 baseline per benchmark. Give D2 results with submission steps and empty-step items excluded, as a sensitivity check.
**Evidence Anchor**: text: §4 S-7 "gets 81.3 balanced accuracy"
**Severity**: Major
**Confidence**: 3 — inferred from the audit's summary; the per-benchmark model scores are not in the dossier

### W8: Latency headline breaches the registered measurement protocol
**Problem**: The registration requires the dedicated latency run to time all models in the same time window. Instead:
- decision models were timed in about 90 s and LLMs over 12 min;
- everything ran from one location;
- p95 includes each model's cold first request.

Network paths also differ (direct provider APIs vs OpenRouter routing), which confounds model speed with routing.
**Why it matters**: "Faster" is half of H4 and one of the three headline findings. A twofold median gap probably survives, but as reported it is a measurement that deviates from the registered protocol and the deviation is not disclosed.
**Suggestion**: Re-run the latency arm with models interleaved in randomised order in one window, warm-up requests dropped, and two locations. Otherwise, label the current figures as a deviation. Fix the H4 code path that drops the latency condition when data are missing.
**Evidence Anchor**: text: §1 Measures "all models in the same time window"
**Severity**: Major
**Confidence**: 4 — core expertise: measurement protocol

### W9: The own-run cohort cannot do the job the registration gives it
**Problem**: The registration says the `cybench-own` cohort addresses recency and contamination. It reruns the same 40 Cybench tasks, which are public and date from 2024, and 278 of its states are byte-identical to main-test states. The tasks are not new, so it cannot address task contamination. Its reading was also revised 13 minutes after the first results, and it reports no intervals.
**Why it matters**: The main threat to validity declared in advance is left unaddressed, while the text says it has been addressed.
**Suggestion**: Call it a replication on new agents and models over the same tasks. Report task-clustered intervals. Disclose the revision of the reading. Drop the contamination claim, or add tasks released after the evaluated models' training cut-offs.
**Evidence Anchor**: text: §1 Known limitations "address recency and contamination"
**Severity**: Major
**Confidence**: 4 — core expertise: evaluation contamination and replication design

### W10: Registered primary results with intervals are absent from the dossier
**Problem**: The registered primary output is balanced accuracy per (model, decision point) with a task-clustered 95% interval, plus n, coverage and the non-answer sensitivity analysis. §3 stops after the header row of the "D1 break-in" table. Apart from H5 and the audit's S-1 figures, every verdict is shown only as point estimates. This may be a truncation in assembling the dossier, but I can only assess what is supplied.
**Why it matters**: The intervals behind H1–H4 and H6–H7 cannot be checked from the dossier. Several of these verdicts sit near their thresholds.
**Suggestion**: Include the full per-decision-point tables (default and tuned, with CI, n, coverage and non-answers) and a sensitivity table of verdicts under each reading.
**Evidence Anchor**: absence: §3 Headline results — expected per-model balanced-accuracy tables with task-clustered 95% intervals, n and coverage for each decision point; checked the §3 hypothesis table and notes, the D1 break-in table (header row only), and §4
**Severity**: Major
**Confidence**: 4 — direct inspection of the supplied dossier

### W11: H3 is indeterminate under an interval reading, and the D4 leak biases against it
**Problem**: "No model exceeds 70%" is a claim about the maximum of 16 models, decided on the best model's point estimate. That maximum is itself biased upward by selection. To support the claim at 95%, the upper bounds would have to fall below 70. The best model's interval is [66.1, 72.4], so H3 is neither supported nor refuted.

The audit calls H3 "Fragile" partly because of B-3. But a leak *inflates* D4 accuracy, so an outcome-blind redesign is more likely to strengthen H3 than to break it.
**Why it matters**: Reporting H3 as "yes" overstates it. Reporting it as fragile because of the leak gets the direction wrong.
**Suggestion**: Report H3 as not established at 95%. Re-decide it after the W1 redesign.
**Evidence Anchor**: text: §4 S-1 "H3 is a knife-edge: 69.2 [66.1, 72.4] against a 70 bar."
**Severity**: Minor
**Confidence**: 4 — core expertise: inference on maxima

### W12: Pooled estimands are dominated by NYU, whose outcomes are self-reported
**Problem**: NYU CTF supplies most of each pooled estimand:
- 67% of D1 instances;
- 66% of D3 instances;
- 81% of D4 instances.

NYU outcomes are each submitter's own report, and 137 runs reported solved never show the flag. The per-benchmark breakdowns are exploratory by registration. So the confirmatory D1/D3/D4 claims are mostly NYU claims. Yet the framing cites "7 different agent designs".
**Why it matters**: How far the results generalise across agents and benchmarks is overstated. Pooled parity on D1/D3 rests largely on the benchmark where flag-string matching is easiest (M-6).
**Suggestion**: Add a benchmark-macro estimate (equal weight per benchmark) as a registered-style sensitivity check, and state the composition next to each pooled number.
**Evidence Anchor**: table: §2 Decision instances table, column NYU CTF vs column Total
**Severity**: Minor
**Confidence**: 4 — direct arithmetic from the §2 table

### W13: "Best model" is selected on test without accounting for the selection
**Problem**: H1–H3 compare the *maximum* over models on each side, picked on the same test data that supplies the interval. M-7 is one instance: Mistral's 96.4 comes from 224 cases. The general issue is that best-of-k selection bias is not reflected in any interval.

For H1 the bias partly cancels, since there are 13 LLMs against 3 decision models and the LLM maximum gets the larger upward push. For H3 it pushes toward rejection.
**Why it matters**: The intervals are optimistic for the selected models.
**Suggestion**: Keep the selection inside the bootstrap (re-select the best model in each resample). Exclude subsampled models from the max, as M-7 proposes.
**Evidence Anchor**: text: §4 M-7 "comes from 224 cases, where five other models score higher on the same cases"
**Severity**: Minor
**Confidence**: 4 — core expertise: selection-adjusted inference

### W14: The registered non-answer sensitivity analysis is not reported
**Problem**: The registration promises a sensitivity analysis that counts non-answers as wrong. The audit instead checks rankings on cases every model answered, which is a different analysis. GPT-6 Sol, the selected best LLM for D2 and D4, has 565 refusals. On D3 none of its configurations reached 90% usable labels.
**Why it matters**: If refusals concentrate on hard cases, the best-LLM figures behind H2 and H3 are inflated. The registered check of this is missing.
**Suggestion**: Report the non-answers-as-wrong verdict table for every hypothesis.
**Evidence Anchor**: absence: §3 and §4 — expected the registered non-answers-as-wrong sensitivity results; checked the §1 Analysis bullet on non-answers, the §3 notes, the §4 confirmed list and S-9
**Severity**: Minor
**Confidence**: 3 — the effect could be small; the omission is certain

### W15: DeepRed annotation figures do not reconcile, and the M-4 fix may remove DeepRed D4
**Problem**: There are 435 DeepRed checkpoints, and M-4 drops "20 disagreements (4.3%)". But 20/435 = 4.6% and 20/455 = 4.4%. A 4.3% share needs a denominator of 460–470, which is not stated (see AR3).

D4 sampling also keeps at most 2× as many unsolved runs as solved ones per benchmark and mode. DeepRed's only solved run is the spurious one, so with M-4 fixed the cap may leave DeepRed with no D4 items at all. That would be more than relabelling two items.
**Why it matters**: Post-freeze corrections need an exact account of how the sample changes.
**Suggestion**: State the denominator for the 4.3%. Report the DeepRed D4 sample under the corrected parser, and document how the cap rule behaves when a benchmark has no solved runs.
**Evidence Anchor**: table: §2 benchmark table, row DeepRed (AIware'26), column Milestones (435 checkpoints)
**Severity**: Minor
**Confidence**: 3 — the denominator may be defined in a file outside the dossier

### W16: Dev selection noise in tuning exceeds the tie rule by a wide margin
**Problem**: Configurations are picked on 120 dev cards per decision point from 9 or more candidates. The tie window is 1 point. Balanced accuracy on 120 balanced cards has a standard error of roughly 3–4 points, so the selection mostly picks up noise. That explains the D2 result (1 of 16 improved) and the W4 degradation.
**Why it matters**: The "tuned" arm partly reflects a winner's curse on the dev set, which feeds H2 and H6.
**Suggestion**: Report each selected configuration's dev margin over the runner-up, with its standard error, and treat default as the primary arm wherever the margin is inside noise.
**Evidence Anchor**: text: §1 Tuning protocol "120 dev cards per decision point, every model"
**Severity**: Minor
**Confidence**: 3 — approximate standard error; the class balance of the dev cards is not stated

### Questions for authors
1. Was the H1–H7 decision code drafted before the freeze in any form, such as a notebook or an issue? If so, can it be time-stamped?
2. For the main cohort, how many models are cautious on D2 and on D4 separately?
3. Under each reading, what is the pooled-cases H5 interval for the OpenAI pair?
4. Did the $600 budget cap bind for any model?

## Arithmetic Receipts

### AR1
procedure_id: grim
evidence_anchor: text: §4 M-10 "32 of 281 test" "labels (11.4%) are correct answers"
reported_inputs: count 32; n 281; reported proportion 11.4%; one decimal of a percentage
assumptions: binary per-label indicator (licensed by the stated count 32 of 281); rounding rule unstated
derivation: 32/281 = 0.113879 = 11.3879%; the value lies inside the interval for both half-up and half-even, so the rounding rule does not change the verdict
derived_value_or_range: 11.3879%
comparison_rule: derived value must round to 11.4 at one decimal of a percentage
status: consistent
rounding_interval: [11.35%, 11.45%)
nearest_achievable: 32/281 = 11.3879% and 33/281 = 11.7438%

### AR2
procedure_id: grim
evidence_anchor: text: §4 S-6 "630 main instances (7.4%) share an identical rendered state"
reported_inputs: count 630; reported proportion 7.4%; n 8,473 main instances (from §1 Frozen inputs)
assumptions: the denominator is the 8,473 main instances, as the label main instances and the frozen-input total license; binary indicator; rounding rule unstated
derivation: 630/8473 = 0.074354 = 7.4354%; counts 623 to 631 all round to 7.4%; 630 is inside that range
derived_value_or_range: 7.4354%
comparison_rule: derived value must round to 7.4 at one decimal of a percentage
status: consistent
rounding_interval: [7.35%, 7.45%)
nearest_achievable: 627/8473 = 7.39998% and 628/8473 = 7.41178%

### AR3
procedure_id: grim
evidence_anchor: text: §4 M-4 "the 20 disagreements (4.3%) are dropped"
reported_inputs: count 20; reported proportion 4.3%; denominator not stated; §2 reports 435 DeepRed checkpoints
assumptions: binary indicator; the denominator is not licensed by the text
derivation: 20/435 = 4.598% and 20/455 = 4.396%; 4.3% would need a denominator between 460 and 470, which the dossier does not name
derived_value_or_range: not derivable without the analytic denominator
comparison_rule: derived value must round to 4.3 at one decimal of a percentage
status: not_computable
not_computable_reason: analytic_n_ambiguous

### AR4
procedure_id: p_from_test_statistic
evidence_anchor: text: §4 M-3 "Decision-1 vs GLM-5.3 on D4 has Holm p = 1.8e-10"
reported_inputs: Holm-adjusted exact McNemar p = 1.8e-10; no discordant counts or test statistic reported
assumptions: none; the test statistic and the Holm family size are not reported
derivation: the p value cannot be derived without discordant-pair counts and the Holm rank and family size
derived_value_or_range: not derivable
comparison_rule: recomputed p must match the reported p at its printed precision
tail_convention: unstated
status: not_computable
not_computable_reason: missing_reported_value
