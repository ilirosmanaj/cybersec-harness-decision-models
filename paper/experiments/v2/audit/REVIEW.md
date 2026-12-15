# Editorial Decision Package

## Calibration Resolution

`calibration_status: NOT_CALIBRATED`

Current runtime boundary: this package is not upgraded from a candidate or prose-named profile. `PROFILE_MEASURED` remains unavailable until a closed profile artifact and replay validator bind the exact target fields to the actual completed-panel `execution_topology_sha256`.

## Manuscript Information
- **Title**: Study v2: decision models vs full LLMs at the decision points of penetration-testing agents (review dossier)
- **Manuscript ID**: not assigned (pre-manuscript review dossier, `paper/experiments/v2/audit/DOSSIER.md`)
- **Submission Date**: NOT PROVIDED
- **Decision Date**: 2026-12-15
- **Review Round**: Round 1
- **Contract**: `reviewer/reviewer_methodology_focus/v2` (baseline v3.20.0), mode `reviewer_methodology_focus`, `panel_size: 2`
- **Panel**: Journal-Fit Reviewer (`contract_role: eic`, scores D2 only) and Peer Reviewer 1, Methodology (`contract_role: methodology`, scores D1 only). This mode has no Domain, Perspective or Devil's Advocate seat. The Review Panel Provenance block is omitted, as the template requires outside `reviewer_full`. No binary independence claim is made: role separation shows only that the seats had separate roles.
- **Criteria binding**: `criteria_binding_unavailable`. Both cards disclose it. There is no confirmed target venue, so this package makes no claim about venue alignment.
- **Scope of the decision**: This is a pre-manuscript dossier, so the decision below says whether the dossier is ready to be written up as a manuscript. It is not a journal decision.

---

## Sprint-Contract Mechanical Protocol (Steps 1–3)

**Step 1: role-scoped scoring matrix.**

| Dimension | Priority | Eligible roles | eic | methodology | Assessed eligible seats | Verdict |
|---|---|---|---|---|---|---|
| D1 methodology_rigor | mandatory | methodology | not_assessed (ineligible, excluded) | block, `block_class: repairable` | 1 | block |
| D2 writing_and_structure | normal | eic | warn | not_assessed (ineligible, excluded) | 1 | warn |

No eligible seat abstained, and both dimensions have at least one assessed eligible seat, so neither dimension is unassessed. No seat declared a fatal block, so D1 is `block`, not `block(fatal)`.

**Step 2: failure conditions.** n = 1 assessed eligible seat for each dimension.

| Condition | Severity | Quantifier | Expression (pattern) | Seat indicators | Fired |
|---|---|---|---|---|---|
| F1 | 95 | any | `D1 has a fatal block` (pattern 6) | methodology: block, repairable → false | false |
| F2 | 90 | any | `D1 scores 'block'` (pattern 4) | methodology: block → true | **true** |
| F3 | 70 | any | `D1 scores 'warn'` (pattern 4, exact match) | methodology: block ≠ warn → false | false |
| F4 | 40 | any | `D2 scores 'warn' or worse` (pattern 8) | eic: warn ≥ warn → true | **true** |
| F0 | 10 | all | `every dimension scores 'pass'` (pattern 9) | D1 block, D2 warn → false | false |

**Step 3: precedence and decision.** F2 and F4 fired. F2 has the highest severity (90), so its action is selected. This panel has no Devil's Advocate seat, so there are no DA CRITICAL IDs to adjudicate. The decision is not `accept`, so the DA-consistency marker does not apply.

```
dimension_verdicts: [D1=block, D2=warn]
fired_conditions: [F2, F4]
da_critical_adjudications: []
editorial_decision=major_revision
```

**Cross-model decision check (Step 4b):** not run. `ARS_CROSS_MODEL` is unset, so behaviour is unchanged.

---

## Part 1: Editorial Decision Letter

Dear Author(s),

Thank you for submitting the review dossier "Study v2: decision models vs full LLMs at the decision points of penetration-testing agents". Two role-separated review seats assessed it under the methodology-focus sprint contract. The Journal-Fit Reviewer (EIC) scored writing and structure. The Methodology reviewer (R1) scored methodological rigour. No target venue is bound.

## Decision

### Major Revision

This is a readiness signal for writing, not a journal decision. **The dossier is not yet ready to be written up as a submission-ready manuscript.** The mechanical decision comes from F2: methodology_rigor is `block`, repairable. R1 states that every defect can be repaired by reanalysing the stored records, plus one outcome-blind re-run of D4, and that no reanalysis is ruled out. F4 (writing_and_structure is `warn`) also fired, but it has lower precedence.

---

## Blocking Issues (0–3, immutable source order)

| Transport ref | Blocking issue | Source reviewer(s) | Evidence anchor | Resolving roadmap item |
|---------------|----------------|--------------------|-----------------|------------------------|
| R6 | D4 checkpoint timing depends on the outcome, so D4 and the abandon-utility results are not a valid forecasting test and must be exploratory until re-run outcome-blind | EIC, R1 | `text: §4 B-3 "checkpoints are placed at 40% and 70% of each run's *final* length, and the prompt shows the step number"` | REV-6 (SC-6) |
| R11 | The H1–H7 verdict rules were set after the freeze but are framed as pre-registered | EIC, R1 | `text: §4 B-4 "the paper text calls them pre-registered"` | REV-11 (SC-11) |
| R17 | The registered McNemar test is run on raw accuracy while effects are reported on balanced accuracy, it ignores task clustering, and Holm is applied in families that were not registered | R1 | `text: §4 M-3 "6 of the 33 decision-model vs LLM pairs called significant point the opposite way."` | REV-18 (SC-18) |

These three are the problems R1 names as the drivers of the D1 block (R1 Review Body, "Overall", items 1–3). Transport refs follow the must-fix source order below. They are not a ranking.

---

## Reviewer Summary

| Reviewer | Role | Recommendation signal | Confidence |
|----------|------|---------------|------------|
| Journal-Fit Reviewer (EIC) | Senior AI-security researcher with PC and editorial experience on LLM-agent evaluation | D2 = warn; overall: "major work before submission" | Per finding, 3–5 (W6 = 3, W8 = 5, the rest 4) |
| Reviewer 1 (Methodology) | Statistician working on ML evaluation methodology | D1 = block (repairable) | Per finding, 3–5 (W5 = 5; W7, W14, W15, W16 = 3; the rest 4) |
| Reviewer 2 / Reviewer 3 / Devil's Advocate | Not part of the `reviewer_methodology_focus` panel | — | — |

The confidence figures are each reviewer's own statement of uncertainty and scope. They are reported as given and never used to weight findings.

---

## Consensus Analysis

**Counting rule for this panel.** The denominator is the panel's 2 non-DA seats (EIC, R1), never the number of seats that spoke. The CONSENSUS-4 and CONSENSUS-3 labels are fixed to counts out of 4, so a 2-seat panel cannot reach them. When both seats raise a sub-claim and neither disputes it, the label is `CORROBORATED`. A silent seat is never counted as agreeing.

### Points of Agreement (Consensus)

None. The CONSENSUS-4 and CONSENSUS-3 labels are not reachable on a 2-seat panel. Every sub-claim both seats raised appears under CORROBORATED below.

### Below the Consensus Bar

**[CORROBORATED]** (both seats agree, neither disputes):
1. EIC W1 and R1 W2: in the own cohort, the OpenAI same-base pair is non-inferior but not equivalent, so H5 cannot be reported as a single clean "yes". (SC-4)
2. EIC W2 (with "Focus 3" item 1) and R1 W1: D4 leaks the outcome. D4 and every abandon-savings result must be labelled exploratory until D4 is re-run outcome-blind, and the step-index baseline must appear next to every D4 number. (SC-6)
3. EIC W5 and R1's re-test table, row "M-4, M-5, M-6, M-7, M-9, M-10, S-2, S-5 — as rated — Agree": the dataset document and the pre-registration state things the audit has corrected (flag visibility, annotator count, author-placed D4 checkpoints, a subsample that is not stratified). They need documented post-freeze corrections. (SC-9)
4. EIC W6 and R1 W10: the registered primary per-model tables with task-clustered 95% intervals, n and coverage are missing from §3. (SC-10)
5. EIC W7 and R1 "Overall" item 3: the rules that produce the H1–H7 verdicts were set after the freeze and must not be presented as pre-registered. (SC-11)

**[SINGLE-REVIEWER]** (one seat raises it, the other is silent):
1. EIC W1: the dossier does not say whether the §3 verdict statuses or the §4 claims-table statuses are authoritative. (SC-1)
2. EIC W2: the frozen research question is broader than the claims that survive. The contribution statement needs rebuilding around the dataset, the cost and latency result, and the D2 gap. (SC-5)
3. EIC W3: the parity/gap pattern has already been published, so it should be presented as confirmation in a new domain. (SC-7)
4. EIC W4: there is no related-work positioning, and the novelty sources have not been verified. (SC-8)
5. EIC W8: the audit labels collide with each other and with the decision-point names D1–D4. (SC-12)
6. EIC W9: the plan of work has no limitations or threats step covering the offline-only design, the missing trained baseline and the version drift of hosted products. (SC-13)
7. R1 W1: hiding the step number does not remove the D4 leak. D4 needs a re-run at fixed absolute steps, with conditional base rates. (SC-14)
8. R1 W2: the registration is internally inconsistent (non-inferiority wording with an equivalence margin), and the design confounds the wrapper with the prompt. (SC-16)
9. R1 W5: the registered McNemar test does not match the effect measure, ignores clustering, and is Holm-corrected in the wrong families. (SC-18)
10. R1 W7: D2 can be answered by a trivial submission-step rule, and there is no rule baseline for it. (SC-20)
11. R1 W8: the latency measurement departs from the registered same-window protocol, and the departure is not disclosed. (SC-21)
12. R1 W9: the own-run cohort cannot address task contamination as the registration claims it does. (SC-22)
13. R1 W12: NYU CTF, whose outcomes are self-reported, dominates the pooled estimands. (SC-23)
14. R1 W13: the "best model" is selected on test, and no interval accounts for that selection. (SC-24)
15. R1 W14: the registered sensitivity analysis that counts non-answers as wrong is not reported. (SC-25)
16. R1 W15: the DeepRed annotation figures do not reconcile, and the M-4 fix may remove DeepRed from D4 entirely. (SC-26)
17. R1 W16: noise from selecting configurations on the dev set exceeds the 1-point tie rule. (SC-27)

Having few seats behind a finding does not make it less important. Each finding is judged against its named criterion and its anchored evidence.

### Points of Disagreement

**Disagreement 1: Status of H3 (SC-2)**
- **EIC view** (W1, Major): §3 marks H3 "yes" while the §4 audit rates it "fragile". The §4 statuses should be the single source of truth, so H3 should read "fragile".
- **R1 view** (W11, Minor): H3 is overstated as "yes", but "fragile because of B-3" gets the direction wrong, because the D4 leak inflates accuracy and so works against H3. On an interval reading, 69.2 [66.1, 72.4] against a 70 bar means H3 is neither supported nor refuted.
- **Disagreement type**: Severity and direction (which replacement label, and on what grounds).
- **Editor's Resolution**: Both seats agree that H3 must not be reported as "yes". The replacement label follows R1: report H3 as "not established at 95%" and decide it again after the outcome-blind D4 re-run (SC-14). The transported severity for this atomic sub-claim stays R1's Minor. EIC's Major concern, that the two status sets are never reconciled, stays with SC-1.
- **Resolution Rationale**: Expertise first. Interval inference on a maximum is a methodology question. R1's anchor (`text: §4 S-1 "H3 is a knife-edge: 69.2 [66.1, 72.4] against a 70 bar."`) supports the interval reading directly. EIC's label rests on the audit's status, which R1 re-tested.

**Disagreement 2: Status of H7 (SC-3)**
- **EIC view** (W1, Major): H7 is marked "yes" in §3 but "not robust" in §4. Adopt the §4 status.
- **R1 view** (W3, Minor): counted per model, the registered unit, H7 is 8 of 16, which is not "most". Mark it not supported, and report the D2 and D4 counts and the FNR − FPR intervals.
- **Disagreement type**: Severity (both seats agree it must be downgraded).
- **Editor's Resolution**: Report H7 as not supported under the per-model reading, and add the per-decision-point counts and the intervals. The transported severity stays Minor for this sub-claim.
- **Resolution Rationale**: Expertise first. Which unit of analysis the registration specifies is a methodology question. Both remedies downgrade the verdict, so they are compatible, and R1's version is the more specific one.

**Disagreement 3: H5, Decision-1 vs Qwen3.5-9B (SC-15)**
- **R1 view** (W2, Major): the registered text ("pooled over D1-D4", ±3 margin) favours pooling all cases. Under that reading the pair gives +0.2 [−1.6, 2.0], which is equivalent, so H5 is supported. The published "no" uses the reading furthest from the text. The audit's "equally reasonable" is wrong.
- **EIC view** (Review Body, "Focus 2"): accepts the audit status "depends on the reading" and would drop H5 for Decision-1 from the headline.
- **Disagreement type**: Direction.
- **Editor's Resolution**: Adopt R1's reporting rule. The registered reading (pooled cases, two-sided interval inside ±3) is confirmatory. The macro reading and the identical-prompt reading become sensitivity analyses. Whether H5 is headlined is left to the author (author autonomy), provided the confirmatory reading is reported as registered and is not replaced by the published "no".
- **Resolution Rationale**: Evidence and expertise. R1 anchors the argument in the registered wording (`text: §1 Hypotheses "points of balanced accuracy, pooled over D1-D4"`) and gives the interval. EIC's position carries no anchored finding against it. How to interpret a registered equivalence test is a methodology question.

**Disagreement 4: The H2 D2 gap and its "≥5 points with tuned prompts" framing (SC-17)**
- **R1 view** (W4, Major): the tuned-config margin exists because tuning made the best decision model worse (80.9 − 10.8 = 70.1 against Jev's default 75.7, and only 1 of 16 models improved on D2). The default-config gap of 5.2 has a paired interval that does not clear 5. Make the default-config interval the H2 test, or report both configurations with equal prominence. Drop the 5-point qualifier unless an interval supports it.
- **EIC view** (Review Body, "Focus 2"): keep "decision models trail the best full LLMs by at least 5 points on D2 with tuned prompts" as a surviving headline, stating the tuned-prompt qualifier every time.
- **Disagreement type**: Direction (incompatible remedies for the same claim).
- **Editor's Resolution**: Adopt R1's remedy. The qualifier EIC asks for is necessary but not sufficient, because it does not disclose that the margin comes from tuning that degraded the comparator.
- **Resolution Rationale**: Evidence first. R1's arithmetic uses the reported values (`table: §3 Hypotheses table, row H2 D2, column Evidence`) and agrees with the audit's S-8. EIC's position does not engage that evidence.

**Disagreement 5: "Tuning helps most models" (H6) as a surviving headline (SC-19)**
- **R1 view** (W6, Minor): H6 is a pooled sign count of point estimates (12 of 16, one-sided P ≈ 0.038), with only 1 of 16 improving on D2. It has the same pooling defect the audit flags for H7. Restate it per decision point, with paired cluster intervals.
- **EIC view** (Review Body, "Focus 2"): lists "tuning helps most models" among the claims that survive.
- **Disagreement type**: Existence (whether the claim survives unqualified).
- **Editor's Resolution**: Restate H6 per decision point, with the registered default-vs-tuned family (paired cluster intervals, Holm). Report "tuning helps" only with the per-decision-point qualification, including the D2 result.
- **Resolution Rationale**: Expertise first. Whether the analysis unit is consistent across H6 and H7 is a methodology question, and R1's computation is anchored (`table: §3 Hypotheses table, row H6, column Evidence`).

No disagreement was left unresolved.

---

## Decision Rationale

The decision follows mechanically from the contract. R1, the only seat eligible to score D1, scored it `block` (repairable). That fires F2, the highest-severity fired condition, whose action is `major_revision`. R1's trigger is that the validity of the benchmark-derived labels, or their independence from the evaluated systems, is not established, so the reported uncertainty cannot be trusted until it is reanalysed. R1 names three drivers: the D4 checkpoint timing depends on the outcome, the confirmatory test does not match the effect measure and ignores clustering, and the verdict rules were set after the freeze. EIC, the only seat eligible to score D2, scored it `warn`, which fires F4 (`minor_revision`). F4 is lower in precedence, but its findings remain in the roadmap.

A stricter decision is not warranted. No seat declared a fatal block. R1 says every defect can be repaired by reanalysing the stored records, plus one outcome-blind re-run of D4. R1 also says the registered readings, computed from the existing records, mostly support the headline claims: parity on D1/D3, a D2 gap in favour of the LLMs, and cost not reaching 10×. A less strict decision is not available either, because an unrepaired D1 block cannot give `minor_revision`. Both seats independently reach the same overall signal. EIC calls the dossier "major work before submission" and finds the framing not submission-ready.

The panel is strong on what the data handling gets right: the time-stamped, test-blind freeze, an independent scorer that reproduces every number, task-clustered resampling, and quantified shortcut baselines. The panel splits on which status to give H3, H5 (Decision-1), H2 and H6. Each split was resolved in R1's favour on methodology expertise and anchored evidence, while EIC's points about consistency and framing were kept.

For writing, this means: do not draft the results or the contribution statement until every claim has one authoritative status (SC-1), and do not make any confirmatory claim that depends on D4 until D4 is re-run.

---

## Part 2: Revision Roadmap

`schema_version: revision-roadmap/1.1`. The rows below are reviewer-owned core only. They follow immutable source order (EIC findings W1 to W9, then R1 findings W1 to W16, with sub-claims kept in the order they were decomposed). Order does not encode severity, obligation, cost or author choice. Roadmap item `REV-n` corresponds to `SC-n`. **Proposed targets**: no block manifest is bound, because this is a pre-manuscript dossier with no manuscript blocks yet, so `proposed_targets[]` is not emitted. The cost-scope locators point to dossier sections and the manuscript sections still to be written. The roadmap contains no author triage, display order or work order.

### Step 1b: Sub-Claim Inventory

| sub_claim_id | parent_weakness | reviewer_id | position | evidence_pointer | severity | confidence |
|---|---|---|---|---|---|---|
| SC-1 | EIC W1 §3 vs §4 contradiction | EIC | raised | `table: §3 Hypotheses table — H3 D4 and H7 rows, Supported column = yes` | major | 4 |
| SC-1 | — | R1 | not-mentioned | — | — | — |
| SC-2 | EIC W1 / R1 W11 (H3 status) | EIC | raised | `table: §3 Hypotheses table — H3 D4 and H7 rows, Supported column = yes` | major | 4 |
| SC-2 | — | R1 | disputed (remedy, severity) | `text: §4 S-1 "H3 is a knife-edge: 69.2 [66.1, 72.4] against a 70 bar."` | minor | 4 |
| SC-3 | EIC W1 / R1 W3 (H7 status) | EIC | raised | `table: §3 Hypotheses table — H3 D4 and H7 rows, Supported column = yes` | major | 4 |
| SC-3 | — | R1 | disputed (severity) | `text: §4 M-2 "Counted per model, only 8 of 16 are cautious on both."` | minor | 4 |
| SC-4 | EIC W1 / R1 W2 (OpenAI pair, own cohort) | EIC | raised | `table: §3 Hypotheses table — H3 D4 and H7 rows, Supported column = yes` | major | 4 |
| SC-4 | — | R1 | corroborated | `text: §1 Hypotheses "points of balanced accuracy, pooled over D1-D4"` | major | 4 |
| SC-5 | EIC W2 question broader than surviving claims | EIC | raised | `text: §1 Question "save the agent real money by quitting hopeless runs"` | major | 4 |
| SC-5 | — | R1 | not-mentioned | — | — | — |
| SC-6 | EIC W2 / R1 W1 (D4 and abandon results exploratory) | EIC | raised | `text: §1 Question "save the agent real money by quitting hopeless runs"` | major | 4 |
| SC-6 | — | R1 | corroborated | `text: §4 B-3 "checkpoints are placed at 40% and 70% of each run's *final* length, and the prompt shows the step number"` | major | 4 |
| SC-7 | EIC W3 parity/gap already published | EIC | raised | `text: §4 Novelty in brief "the same parity/gap pattern for other domains"` | major | 4 |
| SC-7 | — | R1 | not-mentioned | — | — | — |
| SC-8 | EIC W4 related work, unverified sources | EIC | raised | `text: §5 Not checked "Some cited author names and venues are unconfirmed"` | major | 4 |
| SC-8 | — | R1 | not-mentioned | — | — | — |
| SC-9 | EIC W5 dataset document contradicted by audit | EIC | raised | `text: §2 Evidence visibility "visible in 100% of D1 positives"` | major | 4 |
| SC-9 | — | R1 | corroborated | `table: R1 re-test table, row "M-4, M-5, M-6, M-7, M-9, M-10, S-2, S-5", My view = Agree` | major [SEVERITY-SOURCE: letter-fallback] | — [CONFIDENCE-SOURCE: not stated on the table row] |
| SC-10 | EIC W6 / R1 W10 main tables missing | EIC | raised | `table: §3 D1 break-in table — header row only, no data rows; no D2–D4 tables follow` | major | 3 |
| SC-10 | — | R1 | corroborated | `absence: §3 Headline results — expected per-model balanced-accuracy tables with task-clustered 95% intervals, n and coverage for each decision point; checked the §3 hypothesis table and notes, the D1 break-in table (header row only), and §4` | major | 4 |
| SC-11 | EIC W7 / R1 Overall item 3 post-freeze rules | EIC | raised | `text: §4 B-4 "the paper text calls them pre-registered"` | major | 4 |
| SC-11 | — | R1 | corroborated | R1 Review Body "Overall" item 3 (a driver of the D1 block) | major [SEVERITY-SOURCE: letter-fallback] | — [CONFIDENCE-SOURCE: not stated for this item] |
| SC-12 | EIC W8 label collisions | EIC | raised | `text: §4 B-4 Fix "Report the sensitivity table from D-2 and S-1 alongside the verdicts"` | minor | 5 |
| SC-12 | — | R1 | not-mentioned | — | — | — |
| SC-13 | EIC W9 no limitations step | EIC | raised | `text: §4 Novelty in brief "That is the strongest objection to this study's offline-only design."` | major | 4 |
| SC-13 | — | R1 | not-mentioned | — | — | — |
| SC-14 | R1 W1 hiding the step number is insufficient | R1 | raised | `text: §4 B-3 "checkpoints are placed at 40% and 70% of each run's *final* length, and the prompt shows the step number"` | major | 4 |
| SC-14 | — | EIC | not-mentioned | — | — | — |
| SC-15 | R1 W2 H5 Decision-1 registered reading | R1 | raised | `text: §1 Hypotheses "points of balanced accuracy, pooled over D1-D4"` | major | 4 |
| SC-15 | — | EIC | disputed (direction; Review Body "Focus 2") | EIC Review Body "Focus 2": "Drop … H5 for Decision-1 (depends on the reading)" | — (no per-finding severity) | — |
| SC-16 | R1 W2 registration inconsistency, wrapper/prompt confound | R1 | raised | `text: §1 Hypotheses "points of balanced accuracy, pooled over D1-D4"` | major | 4 |
| SC-16 | — | EIC | not-mentioned | — | — | — |
| SC-17 | R1 W4 H2 tuned-config margin | R1 | raised | `table: §3 Hypotheses table, row H2 D2, column Evidence` | major | 4 |
| SC-17 | — | EIC | disputed (remedy; Review Body "Focus 2") | EIC Review Body "Focus 2": D2 gap "with tuned prompts" kept as headline | — (no per-finding severity) | — |
| SC-18 | R1 W5 McNemar, clustering, Holm | R1 | raised | `text: §4 M-3 "6 of the 33 decision-model vs LLM pairs called significant point the opposite way."` | major | 5 |
| SC-18 | — | EIC | not-mentioned | — | — | — |
| SC-19 | R1 W6 H6 pooling | R1 | raised | `table: §3 Hypotheses table, row H6, column Evidence` | minor | 4 |
| SC-19 | — | EIC | disputed (existence; Review Body "Focus 2") | EIC Review Body "Focus 2": "tuning helps most models" kept as surviving | — (no per-finding severity) | — |
| SC-20 | R1 W7 D2 submission shortcut | R1 | raised | `text: §4 S-7 "gets 81.3 balanced accuracy"` | major | 3 |
| SC-20 | — | EIC | not-mentioned | — | — | — |
| SC-21 | R1 W8 latency protocol breach | R1 | raised | `text: §1 Measures "all models in the same time window"` | major | 4 |
| SC-21 | — | EIC | not-mentioned | — | — | — |
| SC-22 | R1 W9 own cohort and contamination | R1 | raised | `text: §1 Known limitations "address recency and contamination"` | major | 4 |
| SC-22 | — | EIC | not-mentioned | — | — | — |
| SC-23 | R1 W12 NYU dominance | R1 | raised | `table: §2 Decision instances table, column NYU CTF vs column Total` | minor | 4 |
| SC-23 | — | EIC | not-mentioned | — | — | — |
| SC-24 | R1 W13 best-of-k selection | R1 | raised | `text: §4 M-7 "comes from 224 cases, where five other models score higher on the same cases"` | minor | 4 |
| SC-24 | — | EIC | not-mentioned | — | — | — |
| SC-25 | R1 W14 non-answer sensitivity | R1 | raised | `absence: §3 and §4 — expected the registered non-answers-as-wrong sensitivity results; checked the §1 Analysis bullet on non-answers, the §3 notes, the §4 confirmed list and S-9` | minor | 3 |
| SC-25 | — | EIC | not-mentioned | — | — | — |
| SC-26 | R1 W15 DeepRed denominator and D4 cap | R1 | raised | `table: §2 benchmark table, row DeepRed (AIware'26), column Milestones (435 checkpoints)` | minor | 3 |
| SC-26 | — | EIC | not-mentioned | — | — | — |
| SC-27 | R1 W16 dev selection noise | R1 | raised | `text: §1 Tuning protocol "120 dev cards per decision point, every model"` | minor | 3 |
| SC-27 | — | EIC | not-mentioned | — | — | — |

### Required Revisions (Must Fix)

| Transport ref | Revision Item | Sub-Claim(s) | Severity | Evidence Anchor | Confidence | Source | Obligation class | Cost scope | Bounded consequence |
|---|---|---|---|---|---|---|---|---|---|
| R1 | Make one status set authoritative and regenerate the verdict table with a status column and sensitivity readings | SC-1 | major | `table: §3 Hypotheses table — H3 D4 and H7 rows, Supported column = yes` | 4 — LLM-agent evaluation reporting | EIC | must_fix | section — §3 verdict table, manuscript Results | reader_traceability_reduced — table: verdict table |
| R2 | Report H3 as "not established at 95%" and decide it again after the D4 re-run | SC-2 | minor (R1); EIC major on parent W1 | `text: §4 S-1 "H3 is a knife-edge: 69.2 [66.1, 72.4] against a 70 bar."` | 4 — inference on maxima | EIC, R1 (SPLIT) | must_fix | sentence — H3 verdict wording | claim_scope_unsupported — claim: H3 |
| R3 | Report H7 as not supported per model; add the D2 and D4 counts and the FNR − FPR intervals | SC-3 | minor (R1); EIC major on parent W1 | `text: §4 M-2 "Counted per model, only 8 of 16 are cautious on both."` | 4 — hypothesis operationalisation | EIC, R1 (SPLIT) | must_fix | re_analysis — H7 counts and intervals | claim_scope_unsupported — claim: H7 |
| R4 | State that the own-cohort OpenAI pair is non-inferior but not equivalent; do not report H5 as a single "yes" | SC-4 | major | `text: §1 Hypotheses "points of balanced accuracy, pooled over D1-D4"` | 4 — pre-registration and equivalence testing | EIC, R1 (CORROBORATED) | must_fix | sentence — H5 own-cohort wording | claim_scope_unsupported — claim: H5 (OpenAI pair) |
| R5 | Keep the frozen question as registered, but rebuild the contribution statement around the dataset, the cost and latency result, and the D2 gap; label the abandon part exploratory | SC-5 | major | `text: §1 Question "save the agent real money by quitting hopeless runs"` | 4 — framing of agent-evaluation contributions | EIC | must_fix | section — manuscript Introduction and contribution statement | claim_scope_unsupported — section: Introduction |
| R6 | Label D4 and every abandon-utility figure exploratory until D4 is re-run outcome-blind; put the step-index baseline next to every D4 number | SC-6 | major | `text: §4 B-3 "checkpoints are placed at 40% and 70% of each run's *final* length, and the prompt shows the step number"` | 4 — evaluation design and label construction | EIC, R1 (CORROBORATED) | must_fix | section — D4 results and utility analysis | claim_scope_unsupported — claim: D4 forecasting and abandon savings |
| R7 | Present parity/gap as confirmation in a new domain, with citations; give the contribution slots to the dataset and the cost result | SC-7 | major | `text: §4 Novelty in brief "the same parity/gap pattern for other domains"` | 4 — LLM-security benchmark literature | EIC | must_fix | section — contribution statement | interpretive_ambiguity_remains — claim: novelty |
| R8 | Verify every cited preprint and venue, search the missing catalogues, and write a three-part related-work section | SC-8 | major | `text: §5 Not checked "Some cited author names and venues are unconfirmed"` | 4 — literature positioning in AI security | EIC | must_fix | section — manuscript Related Work | evidence_gap_remains — section: Related Work |
| R9 | Correct DATASETS.md and the pre-registration text in a post-freeze errata section (M-4, M-5, M-7, B-3); add the visible-flag sensitivity subset | SC-9 | major | `text: §2 Evidence visibility "visible in 100% of D1 positives"` | 4 — benchmark dataset documentation | EIC, R1 (CORROBORATED) | must_fix | section — §2 Datasets, manuscript Datasets section | reporting_requirement_unmet — dataset: decision instances |
| R10 | Restore the full per-decision-point main tables (default and tuned, 95% CI, n, coverage, non-answers, cost), with rule and step-index baselines as reference rows | SC-10 | major | `absence: §3 Headline results — expected per-model balanced-accuracy tables with task-clustered 95% intervals, n and coverage for each decision point; checked the §3 hypothesis table and notes, the D1 break-in table (header row only), and §4` | 4 (R1) / 3 (EIC) | EIC, R1 (CORROBORATED) | must_fix | re_analysis — §3 extraction and main tables | reporting_requirement_unmet — table: main results |
| R11 | Separate the frozen hypotheses from a "completed analysis plan (post-freeze)" subsection; list each verdict rule; report alternative readings in a sensitivity table | SC-11 | major | `text: §4 B-4 "the paper text calls them pre-registered"` | 4 — pre-registration reporting norms | EIC, R1 (CORROBORATED) | must_fix | section — manuscript Methods (analysis plan) | acceptance_criterion_unmet — claim: "pre-registered" verdict rules |
| R12 | Add a limitations and threats-to-validity step and section (offline-to-live transfer, version drift, missing trained baseline) | SC-13 | major | `text: §4 Novelty in brief "That is the strongest objection to this study's offline-only design."` | 4 — PC review of agent-evaluation papers | EIC | must_fix | section — §6 plan of work, manuscript Limitations | evidence_gap_remains — section: Limitations |
| R13 | Re-run D4 at fixed absolute steps with all runs reaching step k eligible; report the conditional base rate per k; recompute savings only from those checkpoints | SC-14 | major | `text: §4 B-3 "checkpoints are placed at 40% and 70% of each run's *final* length, and the prompt shows the step number"` | 4 — evaluation design and label construction | R1 | must_fix | new_data — D4 outcome-blind re-run | method_reproducibility_unresolved — claim: D4 |
| R14 | Report the registered H5 reading (pooled cases, two-sided interval inside ±3) as confirmatory; report the macro and identical-prompt readings as sensitivity analyses | SC-15 | major | `text: §1 Hypotheses "points of balanced accuracy, pooled over D1-D4"` | 4 — pre-registration and equivalence testing | R1 (SPLIT, EIC disputed) | must_fix | re_analysis — H5 Decision-1 | acceptance_criterion_unmet — claim: H5 (Decision-1) |
| R15 | State the non-inferiority/equivalence inconsistency and the wrapper/prompt confound as defects of the registration | SC-16 | major | `text: §1 Hypotheses "points of balanced accuracy, pooled over D1-D4"` | 4 — pre-registration and equivalence testing | R1 | must_fix | sentence — H5 limitations wording | interpretive_ambiguity_remains — claim: H5 |
| R16 | Make the default-config paired interval the H2 test, or give both configurations equal prominence; disclose that tuning degraded the comparator; drop the 5-point qualifier unless an interval supports it | SC-17 | major | `table: §3 Hypotheses table, row H2 D2, column Evidence` | 4 — direct arithmetic from reported values | R1 (SPLIT, EIC disputed) | must_fix | re_analysis — H2 paired default-config interval | claim_scope_unsupported — claim: H2 |
| R17 | Replace McNemar with a task-clustered paired bootstrap (or cluster permutation) on the balanced-accuracy difference; apply Holm in the three registered families; move McNemar to an appendix as a declared deviation | SC-18 | major | `text: §4 M-3 "6 of the 33 decision-model vs LLM pairs called significant point the opposite way."` | 5 — clustered inference and multiplicity | R1 | must_fix | re_analysis — confirmatory paired tests | acceptance_criterion_unmet — claim: pairwise "differ" counts |
| R18 | Report the submission-step rule as a per-benchmark D2 baseline; give D2 results excluding submission steps and empty-step items | SC-20 | major | `text: §4 S-7 "gets 81.3 balanced accuracy"` | 3 — inferred from audit summary | R1 | must_fix | re_analysis — D2 baseline and sensitivity | evidence_gap_remains — claim: D2 judgement gap |
| R19 | Re-run latency interleaved, in randomised order, in one window, with warm-up dropped and two locations, or label the current figures a deviation; fix the H4 code path that drops the latency condition | SC-21 | major | `text: §1 Measures "all models in the same time window"` | 4 — measurement protocol | R1 | must_fix | new_data — latency arm re-run | method_reproducibility_unresolved — claim: H4 (latency) |
| R20 | Call the own cohort a replication on the same tasks; add task-clustered intervals; disclose the revised reading; drop the contamination claim or add post-cutoff tasks | SC-22 | major | `text: §1 Known limitations "address recency and contamination"` | 4 — contamination and replication design | R1 | must_fix | re_analysis — own-cohort intervals and wording | claim_scope_unsupported — claim: contamination addressed |

### Required Item Details

**R1: One authoritative status set**
- **Problem**: The §3 verdicts and the §4 claims-table statuses disagree, and the dossier does not say which one governs.
- **Source**: EIC W1.
- **Requirement**: Choose one source of truth. Following the arbitration of SC-2, SC-3, SC-15, SC-17 and SC-19, this is the §4 statuses as amended by R1's re-test. Regenerate the verdict table with a status column and the sensitivity readings.
- **Acceptance criteria**: Every hypothesis has exactly one status, and that status reads the same in the verdict table, the claims table and the manuscript text.

**R2: H3 status**
- **Problem**: H3 is reported as "yes", and the best model's interval [66.1, 72.4] straddles the 70 bar.
- **Source**: EIC W1, R1 W11 (SPLIT, resolved toward R1).
- **Requirement**: Report H3 as "not established at 95%", and decide it again after R13.
- **Acceptance criteria**: No text calls H3 supported or attributes its fragility to the leak inflating against it; the H3 verdict cites the interval against the 70 bar.

**R3: H7 status**
- **Problem**: H7 is reported as "yes", but per model the count is 8 of 16.
- **Source**: EIC W1, R1 W3 (SPLIT, severity).
- **Requirement**: Mark H7 as not supported under the per-model reading. Report the D2 and D4 counts separately, with cluster-bootstrap intervals on FNR − FPR.
- **Acceptance criteria**: The H7 status reads "not supported (per model)", and the per-decision-point counts and intervals are present.

**R4: The OpenAI pair in H5**
- **Problem**: In the own cohort, the OpenAI pair is non-inferior but not equivalent (−0.03 to +4.25).
- **Source**: EIC W1 and "Focus 2", R1 W2.
- **Requirement**: Report this pair separately, without a blanket H5 "yes".
- **Acceptance criteria**: No sentence reports H5 as one clean "yes"; the OpenAI own-cohort result is labelled not equivalent.

**R5: Scope of the research question**
- **Problem**: The frozen question gives early-abandon savings equal weight, and the evidence no longer supports that part.
- **Source**: EIC W2.
- **Requirement**: Keep the question as registered, label the abandon part exploratory, and build the contribution statement around the dataset, the cost and latency result, and the D2 gap.
- **Acceptance criteria**: The contribution statement makes no confirmatory claim about abandon savings.

**R6: D4 as exploratory**
- **Problem**: D4 checkpoint placement depends on the outcome. The step-index rule reaches 63.4 against 69.2 for the best model.
- **Source**: EIC W2 and "Focus 3" item 1, R1 W1.
- **Requirement**: Label D4, H3 and every abandon-utility figure exploratory until R13 is done. Show the step-index baseline next to each D4 number.
- **Acceptance criteria**: Every D4 number appears with its step-index baseline, and none is called confirmatory before the outcome-blind re-run.

**R7: Novelty positioning**
- **Problem**: The parity/gap pattern is already published, yet the dossier leads with it.
- **Source**: EIC W3.
- **Requirement**: Present it as confirmation in a new domain, with citations, and give the contribution slots to the dataset and the cost result.
- **Acceptance criteria**: The contribution list leads with the dataset and the cost result and cites prior parity/gap work.

**R8: Related work and verified sources**
- **Problem**: There is no related-work section, and some cited authors and venues are unconfirmed.
- **Source**: EIC W4.
- **Requirement**: Verify every citation, search the missing catalogues, and write the three-part section (decision-model products, pentest-agent benchmarks, early-stop and abandon monitors).
- **Acceptance criteria**: Every reference in the section has been verified, and none of the "unconfirmed" items from §5 remain.

**R9: Dataset errata**
- **Problem**: §2 and §1 state 100% flag visibility, 4 annotators, no author labelling and a stratified subsample. The audit finds 95.6–96.1% visibility, 2 annotators, author-placed D4 checkpoints and a hash-based subsample.
- **Source**: EIC W5. R1 agrees with the audit ratings for M-4, M-5 and M-7.
- **Requirement**: Write a post-freeze errata section and carry the corrected wording into the manuscript. Add the visible-flag sensitivity subset.
- **Acceptance criteria**: None of the four contradicted statements survives uncorrected, and each correction is dated as post-freeze.

**R10: Main results tables**
- **Problem**: §3 stops at the header row of the D1 table. No per-model intervals are shown.
- **Source**: EIC W6, R1 W10.
- **Requirement**: Fix the extraction. Include default and tuned tables for every decision point with 95% CI, n, coverage, non-answers and cost, plus the rule and step-index reference rows.
- **Acceptance criteria**: Each of D1–D4 has a complete per-model table with task-clustered intervals, from which the "best model" comparisons behind H1–H3 can be checked.

**R11: Framing the post-freeze analysis plan**
- **Problem**: The verdict rules were committed after the freeze but are called pre-registered.
- **Source**: EIC W7, R1 "Overall" item 3.
- **Requirement**: Add a separate "completed analysis plan (post-freeze)" subsection listing each rule, and a sensitivity table of the alternative readings.
- **Acceptance criteria**: The word "pre-registered" is applied only to the frozen hypotheses and inputs, never to the verdict rules.

**R12: Limitations and threats to validity**
- **Problem**: The strongest expected objections (offline-only design, no trained baseline, version drift) are not scheduled for any step.
- **Source**: EIC W9.
- **Requirement**: Add a step to §6 and a limitations section that address these objections. A cheap trained-classifier baseline for D2 and D4 is optional.
- **Acceptance criteria**: The limitations section addresses offline-to-live transfer, version drift and the absence of a trained baseline by name.

**R13: Outcome-blind D4 re-run**
- **Problem**: Hiding the step number does not remove the leak, because the model can still count steps from the full transcript and early-run content differs by outcome.
- **Source**: R1 W1.
- **Requirement**: Re-run D4 with checkpoints at fixed absolute steps, with every run that reaches step k eligible. Report the conditional base rate per k, and recompute savings only from those checkpoints.
- **Acceptance criteria**: D4 instances no longer depend on final run length, and the base rate is reported for each k.

**R14: H5 for Decision-1 under the registered reading**
- **Problem**: The published "no" uses a per-decision-point average and non-inferiority, neither of which is in the registered text. The pooled reading gives +0.2 [−1.6, 2.0].
- **Source**: R1 W2 (SPLIT; EIC "Focus 2" disputed; resolved toward R1).
- **Requirement**: Report the pooled two-sided ±3 reading as confirmatory, and the other readings as sensitivity analyses. Whether to headline it is the author's choice.
- **Acceptance criteria**: The confirmatory H5 Decision-1 verdict uses the pooled-cases, two-sided ±3 rule, and the published "no" appears only as a labelled sensitivity reading.

**R15: Defects of the registration**
- **Problem**: The hypothesis is worded as non-inferiority but given an equivalence margin, and tuned configurations confound the wrapper with the prompt.
- **Source**: R1 W2.
- **Requirement**: State both as defects of the registration, and report the identical-prompt reading (+3.8 [2.1, 5.4]).
- **Acceptance criteria**: The manuscript names the inconsistency and the confound explicitly.

**R16: H2 configuration**
- **Problem**: The tuned-config margin comes from tuning that lowered the best decision model's D2 score by at least 5.6 points. The default-config gap of 5.2 has an interval that does not clear 5.
- **Source**: R1 W4 (SPLIT; EIC "Focus 2" disputed; resolved toward R1).
- **Requirement**: Use the default-config paired interval as the H2 test, or give both configurations equal prominence. Disclose the degradation.
- **Acceptance criteria**: No "at least 5 points" claim appears unless an interval supports it, and the tuning degradation is disclosed wherever H2 is stated.

**R17: Confirmatory paired test**
- **Problem**: McNemar tests raw accuracy, ignores clustering at about 30 decisions per task, and is Holm-corrected per decision point instead of in the three registered families.
- **Source**: R1 W5.
- **Requirement**: Use a task-clustered paired bootstrap or cluster permutation on the balanced-accuracy difference, with Holm in the registered families. Move McNemar to an appendix, marked as a declared deviation.
- **Acceptance criteria**: Every "pairs differ" count comes from the clustered balanced-accuracy test, and the deviation is labelled.

**R18: D2 rule baseline**
- **Problem**: On AutoPenBench, the rule "submission step ⇒ achieved" reaches 81.3 balanced accuracy, and D2 has no rule baseline.
- **Source**: R1 W7.
- **Requirement**: Report the submission rule per benchmark as a D2 baseline. Add a D2 sensitivity check that excludes submission steps and empty-step items.
- **Acceptance criteria**: The D2 tables carry a rule-baseline row, and the sensitivity result is reported.

**R19: Latency protocol**
- **Problem**: Decision models were timed in about 90 s and LLMs over 12 min, from one location, with cold starts included and network paths that differ.
- **Source**: R1 W8.
- **Requirement**: Re-run latency interleaved in one window with warm-up dropped and two locations, or label the current figures as a deviation. Fix the H4 code path.
- **Acceptance criteria**: Either the latency figures come from a same-window interleaved run, or the deviation is declared wherever "faster" is claimed.

**R20: Role of the own-run cohort**
- **Problem**: The own cohort reruns the same 40 public 2024 Cybench tasks, 278 of its states are byte-identical to main-test states, and it reports no intervals.
- **Source**: R1 W9.
- **Requirement**: Call it a replication on new agents over the same tasks. Add intervals, disclose the reading revision, and drop the contamination claim or add post-cutoff tasks.
- **Acceptance criteria**: No text claims that the own cohort addresses contamination unless tasks released after the models' cut-offs are added.

### Suggested Revisions (Should Fix)

| Transport ref | Revision Item | Sub-Claim(s) | Severity | Evidence Anchor | Confidence | Source | Obligation class | Cost scope | Bounded consequence |
|---|---|---|---|---|---|---|---|---|---|
| S1 | Give each audit finding family a distinct prefix (for example AUD-B1, CR-2), and keep D1–D4 only for decision points | SC-12 | minor | `text: §4 B-4 Fix "Report the sensitivity table from D-2 and S-1 alongside the verdicts"` | 5 — direct reading | EIC | should_fix | sentence — audit labels | reader_traceability_reduced — section: §4 audit |
| S2 | Restate H6 per decision point, with paired cluster intervals and Holm; qualify "tuning helps" with the D2 result | SC-19 | minor | `table: §3 Hypotheses table, row H6, column Evidence` | 4 — direct computation | R1 (SPLIT, EIC disputed) | should_fix | re_analysis — H6 per decision point | claim_scope_unsupported — claim: H6 |
| S3 | Add a benchmark-macro sensitivity estimate, and state the benchmark composition next to each pooled number | SC-23 | minor | `table: §2 Decision instances table, column NYU CTF vs column Total` | 4 — direct arithmetic | R1 | should_fix | re_analysis — pooled estimands | claim_scope_unsupported — claim: "7 different agent designs" generality |
| S4 | Keep best-model selection inside the bootstrap; exclude subsampled models from the max (M-7) | SC-24 | minor | `text: §4 M-7 "comes from 224 cases, where five other models score higher on the same cases"` | 4 — selection-adjusted inference | R1 | should_fix | re_analysis — H1–H3 intervals | evidence_gap_remains — claim: H1–H3 |
| S5 | Report the registered table that counts non-answers as wrong, for every hypothesis | SC-25 | minor | `absence: §3 and §4 — expected the registered non-answers-as-wrong sensitivity results; checked the §1 Analysis bullet on non-answers, the §3 notes, the §4 confirmed list and S-9` | 3 — the omission is certain, its effect may be small | R1 | should_fix | re_analysis — non-answer sensitivity | reporting_requirement_unmet — table: sensitivity |
| S6 | State the denominator behind the 4.3%; report the DeepRed D4 sample under the corrected parser; document how the cap rule behaves when a benchmark has no solved runs | SC-26 | minor | `table: §2 benchmark table, row DeepRed (AIware'26), column Milestones (435 checkpoints)` | 3 — the denominator may be defined outside the dossier | R1 | should_fix | sentence — M-4 correction note | method_reproducibility_unresolved — dataset: DeepRed D4 |
| S7 | Report each selected configuration's dev margin over the runner-up, with its standard error; treat default as the primary arm wherever the margin is inside noise | SC-27 | minor | `text: §1 Tuning protocol "120 dev cards per decision point, every model"` | 3 — approximate standard error | R1 | should_fix | re_analysis — tuning selection margins | interpretive_ambiguity_remains — claim: tuned arm (H2, H6) |

---

## Revision Roadmap

### Source-traceability checklist

> This list is in immutable source order and does not suggest a work order. The author chooses `will_address`, `wont_address` or `not_on_point` later, at the separate author-adjudication checkpoint.

- [ ] R1 — obligation `must_fix`: make one status set authoritative and regenerate the verdict table (SC-1)
- [ ] R2 — obligation `must_fix`: H3 → "not established at 95%"; decide again after R13 (SC-2)
- [ ] R3 — obligation `must_fix`: H7 → not supported per model; D2 and D4 counts and FNR − FPR intervals (SC-3)
- [ ] R4 — obligation `must_fix`: OpenAI own-cohort pair reported as not equivalent (SC-4)
- [ ] R5 — obligation `must_fix`: rebuild the contribution statement; abandon part exploratory (SC-5)
- [ ] R6 — obligation `must_fix`: D4 and utility exploratory; step-index baseline beside every D4 number (SC-6)
- [ ] R7 — obligation `must_fix`: present parity/gap as confirmation in a new domain (SC-7)
- [ ] R8 — obligation `must_fix`: verify sources; write the related-work section (SC-8)
- [ ] R9 — obligation `must_fix`: post-freeze dataset errata and visible-flag subset (SC-9)
- [ ] R10 — obligation `must_fix`: full per-decision-point main tables with intervals (SC-10)
- [ ] R11 — obligation `must_fix`: separate post-freeze analysis-plan subsection and sensitivity table (SC-11)
- [ ] S1 — obligation `should_fix`: distinct prefixes for audit labels (SC-12)
- [ ] R12 — obligation `must_fix`: limitations and threats-to-validity step and section (SC-13)
- [ ] R13 — obligation `must_fix`: outcome-blind D4 re-run at fixed absolute steps (SC-14)
- [ ] R14 — obligation `must_fix`: registered pooled H5 reading as confirmatory (SC-15)
- [ ] R15 — obligation `must_fix`: declare the registration inconsistency and the wrapper/prompt confound (SC-16)
- [ ] R16 — obligation `must_fix`: default-config H2 test; disclose the tuning degradation (SC-17)
- [ ] R17 — obligation `must_fix`: clustered balanced-accuracy paired test with Holm in the registered families (SC-18)
- [ ] S2 — obligation `should_fix`: H6 per decision point (SC-19)
- [ ] R18 — obligation `must_fix`: D2 submission-rule baseline and sensitivity check (SC-20)
- [ ] R19 — obligation `must_fix`: latency re-run or declared deviation; fix the H4 code path (SC-21)
- [ ] R20 — obligation `must_fix`: own cohort as a replication; drop the contamination claim (SC-22)
- [ ] S3 — obligation `should_fix`: benchmark-macro sensitivity estimate (SC-23)
- [ ] S4 — obligation `should_fix`: selection-adjusted best-model intervals (SC-24)
- [ ] S5 — obligation `should_fix`: non-answers-as-wrong sensitivity analysis (SC-25)
- [ ] S6 — obligation `should_fix`: DeepRed denominator and D4 cap behaviour (SC-26)
- [ ] S7 — obligation `should_fix`: dev margins and standard errors for tuned configurations (SC-27)

### Not carried as roadmap items

- R1's "Questions for authors" 1–4 (drafting of the decision code before the freeze, per-decision-point H7 counts, the pooled-cases H5 interval for the OpenAI pair, whether the $600 cap ever bound) are questions, not findings. Answers to questions 2 and 3 also satisfy R3 and R4.
- EIC's note that B-1 and B-2 block the artifact release, not the writing, is a conditional constraint: they must be fixed before the manuscript claims an artifact is available. It is not a scored weakness.
- Methodology arithmetic receipts: AR1 and AR2 are `consistent`. AR3 (`analytic_n_ambiguous`) is carried through S6. AR4 (`missing_reported_value`) is resolved by R17.

---

## Journal-Supplied Deadline (Optional Transport)

- **Exact deadline from source letter**: NOT PROVIDED
- No deadline, duration or work estimate is inferred.

---

## Response Letter Instructions

Respond to every item point by point, in the format of `templates/revision_response_template.md`. The response must include:
1. A response and a description of the revision for each Required Revision (R1–R20).
2. A response to each Suggested Revision (S1–S7), saying whether it was adopted or why it was not.
3. Markup of all changes in the revised dossier or manuscript.
4. A cross-reference table mapping each item to its new section or paragraph.

---

## Closing

We encourage you to consider the reviewers' comments carefully before drafting. The panel's view is that the study's data handling is sound and that its core results can be rescued by reanalysing the stored records and re-running D4 once. The writing should not start from the current §3 verdicts. The revised dossier will be reviewed again before it is treated as ready for submission.

---

## Part 3: Reviewer Report Summary (Appendix)

### Journal-Fit Review Report Summary (EIC)
- Signal: D2 = warn; overall "major work before submission" | Confidence: per finding 3–5
- Key point: Every claim can be traced to its evidence, but the §3 verdicts and the §1/§2 author text contradict the §4 audit. The contribution should be rebuilt around the dataset, the cost result and the D2 gap, with related work and limitations written from verified sources.

### Reviewer 1 (Methodology) Summary
- Signal: D1 = block (repairable) | Confidence: per finding 3–5
- Key point: Data handling and reproducibility are strong. The block comes from D4 outcome leakage, a confirmatory test that does not match the measure and ignores clustering, and verdict rules set after the freeze. All of these can be repaired, and the registered readings mostly support the headline claims.

### Devil's Advocate Summary
- Not part of the `reviewer_methodology_focus` panel; no DA CRITICAL findings exist (`da_critical_adjudications: []`).

Full reports: `review-run/eic.phase2.md` and `review-run/methodology.phase2.md`.

## Attachment: Suggested-Reference Check (advisory, #1001)

The suggested-reference check did not run: methodology-focus mode has no Reviewer 2 or Reviewer 3 seat.

## Attachment: Reviewer Claim Check (advisory, #1002)

The judge answered 25 of 25 findings from 2 reviewers: it marked 0 as contradicted, and 1 cannot be checked from the manuscript alone.

The author decides what to do with each row. This check does not change the decision, the consensus counts, or the Revision Roadmap. The judge is the session model; as this judge, the #1002 contrast test passed Claude Opus 5.5 and Claude Fable 5.1 (gpt-6-astra and Gemini 4 Argon passed it in part one, through other transports); other models are untested.

## Attachment: Retraction Check (advisory, #1108)

The retraction check did not run: it is opt-in and was not requested, and the dossier has no reference list.

## Attachment: Acronym Check (advisory, #849)

### Acronym check (advisory; no reply needed)
Coverage: body (partial)
Not in this input: English abstract, Chinese abstract.

| Scope | Line | Rule | Acronym | Uses |
|---|---|---|---|---|
| Body | 17 | Not defined | API | 5 |
| Body | 17 | Not defined | OpenAI | 11 |
| Body | 20 | Not defined | LLM | 18 |
| Body | 43 | Not defined | GPT | 8 |
| Body | 60 | Not defined | MCC | 2 |
| Body | 62 | Not defined | USD | 1 |
| Body | 69 | Not defined | CIPHER | 2 |
| Body | 69 | Not defined | CRAKEN | 2 |
| Body | 69 | Not defined | EnIGMA | 3 |
| Body | 69 | Not defined | NYU | 18 |
| Body | 107 | Not defined | GLM | 3 |
| Body | 108 | Not defined | VM | 1 |
| Body | 139 | Not defined | CTF | 4 |
| Body | 228 | Not defined | AWS | 2 |
| Body | 333 | Not defined | GB | 1 |
| Body | 333 | Not defined | MB | 1 |
| Body | 379 | Not defined | FNR | 1 |
| Body | 379 | Not defined | FPR | 1 |
| Body | 448 | Not defined | NOTICE | 2 |
| Body | 490 | Not defined | ACM | 1 |
| Body | 490 | Not defined | IEEE | 1 |
| Body | 490 | Not defined | NDSS | 1 |
| Body | 497 | Not defined | README | 1 |
