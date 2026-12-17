## Contract Paraphrase

### D1: originality
This dimension is high priority. The paper, an empirical comparison of decision models and LLMs for the in-loop decisions of offensive-security agents, scored against benchmark answer keys, must add something the field does not already have: new evidence, a new evaluation framing, or a perspective that existing work lacks. Restating known findings about LLM agents in a security setting is not enough. I will expect the Introduction to name a specific gap and a concrete contribution. I will expect the related-work and Discussion sections to set that contribution against the closest prior work in substance, not as a list of citations. Any novelty or "first" claim must be bounded by the search behind it. In Phase 6b I will also check the writer's Phase 4a commitment on absence and novelty claims (bounded search statement plus the nearest named prior work, or an explicit statement that none exists) against the draft.

### D2: methodological_rigor
This dimension is mandatory. The design must fit the research questions. For a pre-registered evaluation, that means the registered hypotheses, outcomes, and analysis plan are identified. Registered analyses are kept clearly apart from exploratory ones. Any deviation from the registration is disclosed with its reason. The comparison conditions (decision models versus LLMs), the benchmarks and their answer keys, the scoring rules, and the statistical procedures must be described in enough detail for an independent team to replicate them. Limitations must be stated and engaged with. They include answer-key validity, benchmark representativeness, model and version drift, and the gap between in-loop decision accuracy and end-to-end agent success. A methods section that cannot be reproduced, or results presented as confirmatory when they were not registered, would fail this dimension.

### D3: evidence_sufficiency
This dimension is mandatory. Every factual claim needs support from a cited source or from the paper's own reported data. That covers claims about prior agents and benchmarks, model behaviour, the threat landscape, and the paper's own results. Results must not be cherry-picked. Null, unfavourable, and registered-but-unsupported outcomes must be reported alongside favourable ones. Discussion inferences must stay within what the data shows. Per the #548 exception, a search-bounded absence or novelty claim counts as supported if it gives documented search provenance and names the nearest prior work, or states that none was found within the search. I will not penalize such a claim for lacking a citation to the absence itself. In Phase 6b I will check the writer's Phase 4a citation-density commitment (at least one IEEE numeric citation per factual claim, no hedges standing in for support, no unresolved `[MATERIAL GAP]` markers) against the draft.

### D4: argument_coherence
This dimension is high priority. The paper must read as one argument. The research questions posed in the Introduction must be answered in the Results, interpreted in the Discussion, and restated in matching terms in the Conclusion. The Abstract's headline claims must match what the Results show. Sections must connect through explicit transitions. No passage may contradict another: numbers, directions of effect, and claim strength must be consistent across the Abstract, the Results, the Discussion, and the Conclusion. The registered-versus-exploratory distinction must also hold everywhere the findings are summarized, not only in Methods. In Phase 6b I will check the writer's Phase 4a commitments to blueprint fidelity and section-level transitions against the draft.

### D5: writing_quality
This dimension has normal priority. Prose must be clear, precise, and in a formal academic register suited to IEEE Access. Technical terms (offensive-security agent, decision model, pre-registration, answer key) must be used the same way every time. Grammar and formatting must be consistent. IEEE numeric citations must be used uniformly. Every figure and table must be referenced in the text. Length should fit the stated 9,000-word body target (plus or minus 10 percent, about 8,100 to 9,900 words). In Phase 6b I will check the writer's Phase 4a commitments on register, paragraph structure, and total and per-section word counts against the draft.

## Scoring Plan

### D1: originality
dimension_id: D1
what_to_look_for: The Introduction states a specific gap and a concrete contribution, related work and the Discussion engage the closest prior work on decision-making in LLM agents and offensive security in substance, and every novelty claim is bounded by a stated search.
what_triggers_block: The draft has a "contribution vague or absent", or the "Discussion lists prior work without engagement", or it "restates known conclusions without new evidence", or it makes an "unbounded first-ever claim" with no search scope and no nearest prior work.
what_triggers_warn: The contribution is present but "weakly differentiated from closest prior work", or "prior-work engagement uneven" across the cited sources.

### D2: methodological_rigor
dimension_id: D2
what_to_look_for: The registered hypotheses, outcomes, and analysis plan are identified and linked to the research questions, conditions, benchmarks, answer keys, scoring rules, and statistics are described well enough to replicate, deviations from the registration are disclosed, and limitations are stated and engaged with.
what_triggers_block: The draft shows a "method does not match research question", or "registered and exploratory analyses conflated", or "undisclosed deviation from pre-registration", or "analysis not replicable from description", or "limitations not discussed".
what_triggers_warn: The design is sound, but there is a "method underspecified for replication", or "design choices unjustified", or "limitations mentioned but not engaged".

### D3: evidence_sufficiency
dimension_id: D3
what_to_look_for: Every factual claim carries an IEEE numeric citation or points to reported data, unfavourable and null registered outcomes are reported alongside favourable ones, Discussion inferences stay within the data, and absence claims follow the #548 bounded-search form.
what_triggers_block: The draft has "multiple core claims unsupported", or "over-reliance on a single source", or "inference exceeds the data", or "selective reporting of favourable outcomes", or an "unresolved MATERIAL GAP".
what_triggers_warn: Core claims are supported, but there are "secondary claims lack support", or "citation density uneven across sections", or an "absence claim missing search provenance".

### D4: argument_coherence
dimension_id: D4
what_to_look_for: Each research question in the Introduction is answered in the Results and the Conclusion, the Abstract's headline claims match the Results numerically and in direction, and section-to-section transitions are explicit.
what_triggers_block: The draft has "multiple logical gaps between sections", or a "conclusion disconnected from research questions", or a "self-contradiction across sections", or "Abstract claim contradicts Results".
what_triggers_warn: The logic holds overall, but there are "transitions feel forced", or "minor cross-section inconsistency", or "claim strength drifts" between the Results and the Abstract or Conclusion.

### D5: writing_quality
dimension_id: D5
what_to_look_for: The register is formal and consistent, terminology is stable, grammar errors are rare, IEEE numeric citation style is uniform, every figure and table is referenced in the text, and the body is within 8,100 to 9,900 words.
what_triggers_block: The draft is "difficult to understand", or has "numerous grammar errors", or uses a "colloquial register", or has "citation style inconsistent throughout".
what_triggers_warn: The draft is readable but has "several grammar or word-choice issues", or "overly long paragraphs", or "minor citation format inconsistencies", or an "unreferenced figure or table", or a "body length outside target band".

criteria_binding_unavailable
[PRE-COMMITMENT-ACKNOWLEDGED]
