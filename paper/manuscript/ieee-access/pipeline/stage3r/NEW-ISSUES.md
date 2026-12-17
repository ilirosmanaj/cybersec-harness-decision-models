# New Issues (frozen at Phase 2A, [EVIDENCE-COMMITTED])

Whole-record copies of `phase2a/verdict-record.json` `new_issues` (byte-identical in `traceability-sidecar.json`). Only `regression` records can move the decision; the `indeterminate` record (NEW-4) is treated as previously missed, is decision-inert, and is carried as gate input to Stage 4.5 and as REV-PM-1 in the round-2 roadmap. De-duplication: `work/phase2a-merge.json`.

## NEW-1 — regression, minor (found by EIC, confidence 4)

- **description**: The Fig. 5 caption says Section IV-F gives the break-even value of a win 'below which each marked controller has a net benefit'. §IV-F gives it only for the registered first-'abandon' controllers (crosses: 254–258, Jev 1,241), not for the exploratory dev-threshold controllers (dots). Those values exist only in stage4/analyses/controller.md (263–482).
- **location_anchor**: figure: Fig. 5 caption (B0116) “Section IV-F gives the value of a win, in agent steps, below which each marked controller has a net benefit.”
- **attribution_evidence**: Block diff B0116: the sentence was added in revision. §IV-F (B0114) quotes only 'less than 254–258 agent steps (Jev 1,241; ...)', which are the first_abandon rows of controller.md.
- **nearest_roadmap_item**: REV-45
- **non_match_rationale**: REV-45 asked for a net-benefit analysis, and the main text supplies it. This issue is a caption cross-reference that overstates what the text gives.
- **competence_basis**: EIC Card #1: presentation consistency and claim-to-evidence alignment for a broad engineering readership

## NEW-2 — regression, minor (found by EIC, confidence 3)

- **description**: §IV-D reports the all-default re-analysis as 'the pairs are +0.9 ... and −0.6 ...' without naming which pair is which. Per SENSITIVITY.md, +0.9 is Decision-1 − Qwen 3.5 9B and −0.6 is OpenAI Decisions − GPT-6 Luna, which is the reverse of the pair order in Table VII.
- **location_anchor**: text: §IV-D ¶2 (B0098) “With the default prompt on every decision, which is neither model's locked configuration, the pairs are +0.9 (90% [−0.9, +2.5]) and −0.6 (90% [−1.9, +0.7]).”
- **attribution_evidence**: Block diff B0098: original named both pairs ('Decision-1 versus Qwen 3.5 9B becomes +0.9 ... OpenAI Decisions versus GPT-6 Luna stays at −0.6'); revised drops the names.
- **nearest_roadmap_item**: REV-1
- **non_match_rationale**: REV-1 concerns how the analysis is labelled and how prominent it is. The labelling is now adequate, and this issue is the lost pair identification.
- **competence_basis**: EIC Card #1: presentation consistency and claim-to-evidence alignment for a broad engineering readership

## NEW-3 — regression, major (found by R1, confidence 4)

- **description**: In the D4 endings sensitivity, the sentence that rebuts the widened intervals cites a case-weighted D4 mean (highest upper bound 64.7) as if it applied to the subset without limit/crash endings. The 64.7 comes from the case-weighted mean on the full registered D4 set (stage4/analyses/d4_strata.md: GPT-6 Sol 61.1 [57.6, 64.7]); d4_endings.json reports no case-weighted mean for the reduced set. On the reduced set three stratified upper bounds exceed 70 (Claude Opus 4.8 71.2, GPT-4o 70.3, Qwen 3.5 397B 70.2), and the text dismisses this using a number from a different analysis.
- **location_anchor**: text: §IV-B D4 paragraph (B0088) “and three upper bounds pass 70 (highest 71.2, Claude Opus 4.8) only because the intervals widen; a case-weighted D4 mean keeps every upper bound below 70 (highest 64.7)”
- **attribution_evidence**: block-diff.md lists B0088 as CHANGED; the original B0088 says 'We did not quantify the share of such endings' and has no case-weighted or without-endings figures
- **nearest_roadmap_item**: REV-24
- **non_match_rationale**: REV-24 asks for the endings share and the D4 result without them; both are now present. This issue is a new misattribution of a number from a different (full-set, case-weighted) analysis, introduced by the revision, not a missing part of REV-24.
- **competence_basis**: R1 card focus 3 (D4 stratified mean, label predictability) and 4 (exploratory analyses kept apart); checked against d4_endings.md/json and d4_strata.md

## NEW-4 — indeterminate [ATTRIBUTION-INDETERMINATE], minor (found by R1, confidence 3)

- **description**: The headline direction claim ('every'/'all' Holm-significant differences favour an LLM) holds for the registered and high-resample runs but not for the paper's own non-answers-as-wrong sensitivity, in which 3 of 13 significant comparisons favour a decision model (§IV-F). The Abstract, §I and §VII give the direction without noting that it depends on dropping LLM non-answers.
- **location_anchor**: text: §VII (B0145) “every Holm-significant difference favoured an LLM, under the registered resampling (20 of 156) and a finer exploratory one (19)”
- **attribution_evidence**: The original carried the same 'every Holm-significant difference favoured an LLM' (original B0145), but the sensitivity showing 3 decision-model-favouring comparisons exists only in the revised B0113, so the tension is new in visibility rather than in the claim
- **nearest_roadmap_item**: REV-21
- **non_match_rationale**: REV-21 requires reporting the non-answers-as-wrong family in §IV-F, which was done; REV-18 concerns agreement with the high-resample result. Neither covers qualifying the headline direction by the non-answer sensitivity.
- **competence_basis**: R1 card focus 1 (paired differences on shared answered cases and the claims made from the Holm families)

## NEW-5 — regression, minor (found by R2, confidence 3)

- **description**: Table II now gives D1's labels as 'captured / not-captured', but the models were asked with answer options 'exploited / not-exploited' (Appendix A). Nothing in the manuscript says the reported label names differ from the answer options in the prompts, so a replicator could take Table II's labels to be the prompt options.
- **location_anchor**: table: Table II D1 row (B0041) “captured / not-captured”
- **attribution_evidence**: Original B0041 listed 'exploited / not-exploited', matching Appendix A B0164; revised B0041 lists 'captured / not-captured' while B0164 still reads 'Labels: *exploited* … *not-exploited*'
- **nearest_roadmap_item**: REV-26
- **non_match_rationale**: REV-26 requires the rename, and this revision makes it; the finding is the new, undisclosed mismatch between the reported label names and the prompt options as run, which REV-26 does not cover.
- **competence_basis**: R2: builds and grades CTF agents; reproducing prompt label sets

## NEW-6 — regression, minor (found by R2, confidence 4)

- **description**: The revision cut the disclosure of a D1/D3 label-construction rule from §III-B. The original said AutoPenBench assisted runs log the agent's written stage report in place of a tool output, that these report steps never count as a capture, and that 21 runs whose flag first appears in a report leave D1 and D3. No other block in the revised text mentions it, so a reader can no longer see that some AutoPenBench captures are excluded from D1/D3.
- **location_anchor**: absence: §III-B Corrections and exclusions (B0049) and whole revised file — no mention of AutoPenBench assisted-run report steps or the 21 runs that leave D1 and D3
- **attribution_evidence**: Original B0049: 'AutoPenBench assisted runs log the agent's written stage report in place of a tool output. These report steps are shown and marked as such but never count as a capture, so the 21 runs whose flag first appears in a report leave D1 and D3.' Revised B0049 omits it; a grep of the revised file for 'stage report', 'report step' and '21 runs' finds nothing.
- **nearest_roadmap_item**: REV-29
- **non_match_rationale**: REV-29 is about how negatives are sampled; this is about removing a positive-exclusion rule that was already disclosed.
- **competence_basis**: R2: D1 label construction on AutoPenBench and CTF transcripts

## NEW-7 — regression, minor (found by R3, confidence 4)

- **description**: The new D1 cost-ratio crossover (rule R2 cheapest up to r = 0.95, Jev-first cascade above) sits in a paragraph headed 'Rates at harness prevalence' that opens 'At the per-step prevalence', but 0.95 is the result at the 25.4% test prevalence. At the 1% per-step sensitivity in cost_ratio.md, R2 stays cheapest up to r = 32.12 and the cascade is preferred only above that. Read in place, the sentence understates the rule's advantage by about 30-fold.
- **location_anchor**: text: §IV-A (B0175) “**Rates at harness prevalence (exploratory).** At the per-step prevalence, D1 precision is 91.0–92.6%”; “without a standalone LLM call, rule R2 is cheapest up to a ratio of 0.95 and a Jev-first cascade above it.”
- **attribution_evidence**: block-diff.md: B0175 — NEW (fresh block); the sentence does not exist in the original manuscript.
- **nearest_roadmap_item**: REV-39
- **non_match_rationale**: REV-39 asks for a cost-ratio analysis to be present. This issue is a wrong prevalence context on the number that was added, an accuracy error separate from the missing D3 half.
- **competence_basis**: R3: cost-sensitive decision analysis; checked against stage4/analyses/cost_ratio.md (test_no_standalone_llm crossover 0.95; per_step_1pct_no_standalone_llm crossover 32.12)

## NEW-8 — regression, minor (found by R3, confidence 5)

- **description**: The unchanged 'Registered outputs not shown' paragraph still lists 'the seconds, dollars and decision-call cost of the abandonment controller' among registered outputs not shown, but revised §IV-F now shows the controller's dollar savings ($852.76 etc. of $985.95). The two blocks now contradict each other. The seconds and decision-call cost are still not shown.
- **location_anchor**: text: §IV-F (B0110) “The released results files hold registered outputs not shown here: non-inferiority for H5 (OpenAI Decisions: yes; Decision-1: no), the answerable-subset and equal-weight benchmark means, and the seconds, dollars and decision-call cost of the abandonment controller.”
- **attribution_evidence**: block-diff.md: B0114 — CHANGED (adds 'it saves $852.76, $671.54, $724.58 and $80.23 respectively of the $985.95'); B0110 does not appear in the block diff and is identical in the original and revised text.
- **nearest_roadmap_item**: REV-40
- **non_match_rationale**: REV-40 required the dollar outputs to be shown, which B0114 now does. This issue is the stale, now-contradictory statement in another block, which the criterion does not cover.
- **competence_basis**: R3: run-level cost accounting; values checked against stage4/analyses/controller.md (registered outputs from ABANDON-THRESHOLD.json)
