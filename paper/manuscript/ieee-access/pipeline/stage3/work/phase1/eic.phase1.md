## Contract Paraphrase

D1 (methodology_rigor, mandatory, owned by the methodology seat). From an editorial vantage this asks whether the study would survive a competent methods referee: the design must suit the questions posed, data must be collected and handled transparently, statistics must be reported with the uncertainty and tests appropriate to the claims, and another group must be given what it needs to reproduce the work. I do not score this dimension, but a failure here would decide the outcome regardless of fit.

D2 (domain_accuracy, mandatory, owned by the domain seat). This asks whether the paper is correct about its field: its claims must agree with current evidence, the prior work it cites must be described faithfully, and its technical vocabulary and reported results must contain no factual errors. Editorially, this is the check that the paper's account of the state of the art can be trusted.

D3 (argumentative_coherence, mandatory, owned by the devil's advocate with the methodology seat also eligible). This asks whether the central thesis holds together: the evidence must actually carry the claims made, no fallacy may undermine the main argument, and no premise a core claim rests on may go unsupported, including premises about who gains, who pays, and who is excluded. Editorially, this protects against conclusions that outrun their own support.

D4 (cross_disciplinary_relevance, high priority, owned by the perspective seat). This asks whether readers from neighbouring fields can follow the framing, definitions, and implications, and whether any claim that crosses disciplinary lines is backed by evidence. For a broad-audience journal this bears on whether the paper reaches beyond its immediate specialist community.

D5 (writing_and_structure, normal priority, owned by me). This asks whether the manuscript is well organised, clearly written, supported by figures and tables that inform rather than decorate, and compliant with the venue's conventions for format and presentation. It governs how efficiently a reader can extract the contribution, not whether the contribution exists.

D6 (venue_fit_and_contribution, mandatory, owned by me). This asks whether the manuscript belongs at the configured venue and whether it adds something original and significant that the venue's readers would value. It is the editorial gate: a sound but derivative, mis-targeted, or inconsequential paper fails here even if every other dimension passes.

## Scoring Plan

### D5: writing_and_structure
dimension_id: D5
what_to_look_for: A section order a broad engineering reader can follow from problem to design to results to limitations; an abstract and introduction that state the questions, the systems compared, the headline quantitative findings, and the contributions explicitly; every figure and table referenced, self-contained in its caption, with labelled axes, units, sample sizes, and uncertainty shown; consistent terminology and metric names throughout; length proportional to content with supplementary detail moved to appendices or an artifact; adherence to the journal's template, reference style, and required statements.
what_triggers_block: The organisation prevents a reader from locating the research questions, the evaluation protocol, or the main results without reconstructing them across sections, or key quantitative results are presented only in figures or tables that are unreadable, unlabelled, or inconsistent with the numbers given in the text.
what_triggers_warn: The structure is sound but exposition is uneven, for example redundant sections, inconsistent naming of the same metric or condition, captions that do not stand alone, missing uncertainty markers on some plots, dense undefined jargon or acronyms, or minor departures from the template and reference conventions.

### D6: venue_fit_and_contribution
dimension_id: D6
what_to_look_for: A clearly stated, falsifiable contribution beyond existing benchmarks and LLM-agent evaluations in offensive security; explicit positioning against the closest prior studies showing what is new in the comparison, protocol, or evidence; findings with practical consequence for people who design or operate security agents, stated with their scope limits; an engineering-relevant framing that a multidisciplinary readership can act on; responsible handling of dual-use offensive-security content; released artifacts that let the contribution be reused.
what_triggers_block: The claimed novelty cannot be distinguished from closely related published evaluations, or the significance claimed in the abstract and conclusions is materially larger than what the stated scope of systems, tasks, and conditions can support, so that major reframing or additional evidence is needed before the contribution is publishable.
what_triggers_warn: The contribution is genuine and in scope but under-sold or over-hedged, for example positioning against prior work is incomplete, practical implications for practitioners are implicit rather than stated, generalisation limits are mentioned only in passing, or the dual-use and responsible-disclosure discussion is thin.
what_triggers_fatal: The manuscript is out of scope for the configured venue's readership, or offers no original contribution because its central results duplicate prior published work, or its primary contribution depends on offensive-security content released without any responsible-use safeguards such that the venue could not ethically publish it in any revision.

criteria_binding_unavailable

[CONTRACT-ACKNOWLEDGED]
