## Contract Paraphrase

D1 (methodology_rigor), mandatory, owned by the methodology seat: I am asked to judge whether the empirical work would survive a demanding statistical referee in ML evaluation. That means the comparisons are designed so they can actually answer the stated questions; the unit of analysis matches the unit of randomness, so repeated runs, shared tasks and shared environments are treated as clusters and not as independent draws; analysis choices were fixed in advance, or deviations from that plan are declared; uncertainty is reported with intervals and effect sizes rather than bare point estimates; the many contrasts a study of this kind produces are controlled or openly framed as exploratory; any labels or ground truth derived from benchmark outcomes are shown to measure what they claim; and the artefacts (records, seeds, configurations, analysis code) are enough for an outsider to recompute the headline numbers. A fatal finding here maps to reject, a block or warn to major revision.

D2 (writing_and_structure), normal priority, owned by the editor-in-chief seat: this dimension concerns how the manuscript is organised, how clearly it explains itself, and whether it follows the conventions a venue expects of a method-focused paper. It is not mine to score. From a methodology standpoint I note only that clear exposition is a precondition for my own dimension, because a design or analysis that is not described precisely enough cannot be audited, but I will record any such gap under D1 and leave the D2 verdict to its owner.

## Scoring Plan

### D1: methodology_rigor
dimension_id: D1
what_to_look_for: a stated estimand per claim; design that isolates the compared factor; resampling or mixed models clustered at the task/environment level with run counts given; a pre-specified analysis plan or a dated deviation log; effect sizes with confidence intervals; family-wise or FDR control (or explicit exploratory labelling) across all reported contrasts; evidence that benchmark-derived labels are valid and not leaked into training or selection; held-out evaluation untouched by tuning; released records and code that reproduce headline numbers.
what_triggers_block: a headline claim rests on an analysis that treats correlated observations as independent (no clustering by task or environment), or on many uncorrected contrasts presented as confirmatory, or on benchmark-derived labels whose validity or independence from the evaluated systems is not established, such that the reported uncertainty or significance cannot be trusted until reanalysed.
what_triggers_warn: core inference is sound but reporting is incomplete, for example intervals missing for secondary results, run or seed counts not stated per cell, undocumented deviations from the pre-specified plan, sensitivity analyses absent for key thresholds, or reproduction artefacts partial so a reader cannot recompute every reported figure.
what_triggers_fatal: the central conclusion is invalidated by the design itself, for example evaluation data or labels used to select or tune the compared systems (test-set leakage or circular labelling), outcomes chosen after seeing results without disclosure, or reported numbers that cannot be reproduced from or contradict the stated records, so that no reanalysis of the existing study could support the headline claim.

criteria_binding_unavailable

[CONTRACT-ACKNOWLEDGED]
