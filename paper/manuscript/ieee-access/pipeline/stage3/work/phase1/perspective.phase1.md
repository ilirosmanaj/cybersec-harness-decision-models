## Contract Paraphrase

D1 (methodology_rigor) asks whether the study design, the handling of data, the statistical reporting and the means for others to reproduce the work meet the normal peer-review standard of the field. This is a mandatory dimension owned by the methodology seat. From a cross-disciplinary angle it matters because a reader from cost-aware ML or decision theory can only reuse a result if the design is transparent enough to map onto their own evaluation conventions. I do not score it.

D2 (domain_accuracy) asks whether the claims match current evidence in the primary domain, whether prior work is represented correctly, and whether domain terms and reported results are used without factual error. It is mandatory and owned by the domain seat. For adjacent-field readers, accurate domain terminology is what lets them tell a real advance from a relabelled one. I do not score it.

D3 (argumentative_coherence) asks whether the central thesis holds together: the evidence supports the claims, no fallacy undermines the main argument, and no premise a core claim rests on is left unsupported, including premises about who benefits, who pays and who is left out. It is mandatory, and the devil's advocate and methodology seats share it. The stakeholder clause overlaps with my practical lens, but logical and consistency checks belong to those seats, and I do not score it.

D4 (cross_disciplinary_relevance) asks whether a reader from a neighbouring field can follow the framing, definitions and implications, and whether any claim that crosses disciplinary lines is backed up. It is high priority, not mandatory, and it is my seat's dimension. I read it through cost-sensitive decision-making (cascades, routing, selective prediction, asymmetric error costs), security-operations practice, and the governance of dual-use research. The question is whether the work's concepts carry over to those communities and whether claims about practical or societal consequences rest on argument and evidence rather than assertion.

D5 (writing_and_structure) asks whether the manuscript is well organised and clearly written, has good figures and tables, and follows the venue's conventions. It is a normal-priority dimension owned by the editor-in-chief seat. Clear exposition lowers the cost of entry for outside readers, but I do not score it.

D6 (venue_fit_and_contribution) asks whether the manuscript suits the configured venue and makes an original, significant contribution for that readership. It is mandatory and owned by the editor-in-chief seat. I make no venue-alignment judgement, and I do not score it.

## Scoring Plan

### D4: cross_disciplinary_relevance
dimension_id: D4
what_to_look_for: Whether core constructs (decision, cost, error, accuracy, the reference standard) are defined well enough for an adjacent-field reader to restate them; whether the work is placed against the nearest neighbouring traditions (cost-sensitive learning, model cascades and routing, selective prediction or abstention, operations decision support); whether error asymmetries and operational costs are made explicit rather than folded into a single accuracy figure; whether claims about practitioner, operational, policy or dual-use consequences are backed by stated reasoning or evidence and bounded in scope; and whether misuse risk and responsible-release considerations are addressed in proportion to the offensive-security subject matter.
what_triggers_block: A headline practical or deployment recommendation (for example, which model class practitioners should use in a decision loop) is stated as a general conclusion, but the evidence offered cannot speak to the cost, error-asymmetry or operating conditions that recommendation depends on, and no scoping or caveat stops an adjacent-field reader from applying it outside what was tested.
what_triggers_warn: Adjacent-field readers are left to rebuild meaning on their own: key terms or comparison criteria are undefined or used inconsistently with their standard sense in neighbouring fields, closely related cost-aware decision or routing literature is not connected, or dual-use and misuse implications are mentioned only in passing, while the core findings remain interpretable and correctly scoped.

criteria_binding_unavailable

[CONTRACT-ACKNOWLEDGED]
