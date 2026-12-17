## Contract Paraphrase

D1 (methodology_rigor). This dimension belongs to the methodology seat: whether the experimental design, the handling of runs and data, the statistics, and the material released for replication would satisfy a careful referee in empirical security and AI evaluation. From a domain standpoint I care about it only where a design choice changes what an offensive-security result means, for example how tasks are sampled from a benchmark or how a "solved" decision is operationalised. I will flag such points for the methodology seat and will not score this dimension.

D2 (domain_accuracy). This is the dimension I own. It asks whether what the work says about offensive-security agents, CTF and penetration-testing benchmarks, and the decision-making components inside agent harnesses matches what the field actually knows. That covers four things: published systems, benchmarks and their reported numbers are described faithfully; grading constructs (flags, task-level answer keys, subtasks, milestones, LLM judges of trajectories) are named and used the way the community uses them; security terms (exploitation phases, reconnaissance, privilege escalation, vulnerability classes) are used correctly; and the conclusions do not reach beyond the evidence the field would accept for benchmark-based agent evaluation.

D3 (argumentative_coherence). This belongs to the devil's-advocate seat, with methodology also eligible. It asks whether the central thesis holds together, whether each claim is backed by the evidence offered, whether the reasoning contains no fallacy that undermines the main conclusion, and whether any premise a core claim depends on, including premises about who gains, who pays and who is excluded, is left unsupported. I will report domain-specific premises that look unsupported to those seats but will not score this dimension.

D4 (cross_disciplinary_relevance). This belongs to the perspective seat. It asks whether readers from neighbouring areas, such as ML evaluation, decision theory, or software engineering, can follow the framing and definitions, and whether claims that cross field boundaries are substantiated. I do not score it.

D5 (writing_and_structure). This belongs to the journal-fit (EIC) seat. It covers how the manuscript is organised, how clear the exposition is, whether figures and tables are fit for purpose, and whether venue formatting conventions are followed. I do not score it.

D6 (venue_fit_and_contribution). This also belongs to the EIC seat. It asks whether the work suits the configured venue and contributes something original and significant to that readership. My view of whether the domain contribution is genuine may inform that judgement, but I do not score this dimension, and since this run is unbound I make no venue-alignment claim.

## Scoring Plan

### D2: domain_accuracy
dimension_id: D2
what_to_look_for: Every cited offensive-security agent, CTF or pentest benchmark and LLM-judge method is described with correct authorship, task counts, grading scheme and reported results. Answer-key, subtask, milestone and flag semantics follow the source benchmarks. Security terminology is used correctly. Related work covers the main lines (autonomous pentest agents, CTF agent benchmarks, trajectory and LLM-as-judge evaluation, non-LLM planners and decision models for attack automation). Claims about agent capability or decision quality stay within what benchmark answer-key agreement can show.
what_triggers_block: At least one substantive misstatement of prior work or of a benchmark's construction or grading, e.g. a wrong task or subtask count, a flag-capture metric presented as a milestone or answer-key measure, misattributed or misquoted baseline results, or omission of a directly competing agent or benchmark line whose absence changes the novelty or comparison claims. The core findings survive once it is fixed.
what_triggers_warn: Minor domain imprecision that does not change any conclusion: loose or inconsistent use of terms such as subtask, milestone, step or decision point; a thin or dated related-work treatment of trajectory-judging or classical attack-planning work; citation detail errors; or generalisation language ("real-world pentesting", "autonomous attacks") that slightly overreaches the CTF-style benchmark evidence.
what_triggers_fatal: A central conclusion rests on a domain error that cannot be repaired without redoing the study. Examples: the benchmark answer keys or grading labels are treated as a measure of in-loop decision correctness they do not encode, so the headline comparison is measuring something other than claimed; or the core comparison depends on a fundamentally misrepresented prior system or benchmark result.

criteria_binding_unavailable

[CONTRACT-ACKNOWLEDGED]
