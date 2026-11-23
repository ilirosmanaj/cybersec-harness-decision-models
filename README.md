# cybersec-harness-decision-models

Start with the [research handoff](SESSION-HANDOFF.md) for the findings, evidence files, reproduction commands and next submission decision. The current paper studies how four decision services select evidence from privacy policies. Earlier security-harness investigations are documented as separate feasibility studies.

The [full working paper](paper/manuscript/evidence-selection.pdf) examines default choices, score ranking and transferred cutoffs on PrivacyQA and OPP-115. A classifier trained on other policies achieved 58.8% on question relevance and 92.3% on fixed-category tagging. [Editable manuscript](paper/manuscript/evidence-selection.tex) · [Score and cutoff analysis](paper/experiments/score-analysis/RESULTS.md) · [Lexical baseline](paper/experiments/lexical-baseline/RESULTS.md)

The [manuscript results section](paper/manuscript/privacyqa-results.pdf) reports the change in both relevant evidence found and irrelevant evidence selected. One [AI review of the development cards](paper/experiments/documentary-ai-review/PILOT-REVIEW.md) records a reason for every judgment. The [34-group source review](paper/experiments/documentary-ai-review/ARCHIVE-REVIEW.md) explains why the tested archive summaries cannot establish completion.

The [operating-point analysis](paper/experiments/operating-points/RESULTS.md) scores the calibration of the reported probabilities and the expected cost of a decision once the cost of inspecting an extra passage is stated. The cheapest method changes along that axis, and both trivial rules beat every service at one end of it.

The [natural-prevalence census](paper/experiments/policy-corpus/RESULTS.md) scores every eligible passage of all 115 OPP-115 policies against cutoffs frozen and git-tagged before any response was collected. It reports what a reviewer bears per policy rather than accuracy, which selecting nothing would win at 94.34%. A [third corpus was verified and rejected](paper/experiments/007-corpus-verification-appsi139.md) for that role on measured label inconsistency.

The [repeat-call stability study](paper/experiments/repeat-stability/RESULTS.md) collects both published cohorts three further times under the identical frozen design, twice with every request fingerprint matching the published one and once with the two allowed labels in the opposite order. It separates how often a service changes its answer over time from how often it changes under a different presentation, and reports which changes are a different answer and which are a change in whether it answered at all.

The [PoPETs 2027 submission](paper/manuscript/popets/main.tex) is being built from these studies against the venue's own template, which is [vendored and hash-pinned](paper/manuscript/popets/TEMPLATE.md) so a format change cannot pass unnoticed. Its numbers are not typed: `code/manuscript_numbers.py` projects them out of the committed experiment reports into LaTeX macros, and `code/test_manuscript.py` holds the prose to citing those macros. Every reference is resolved against its publisher's record before it may enter the bibliography, and the retrieved metadata is kept in a [verification ledger](paper/manuscript/CITATIONS.md). The [three-page IEEEtran draft](paper/manuscript/evidence-selection.pdf) remains as the record of what preceded it.

The [512-case external model comparison](paper/experiments/privacy-evidence/RESULTS.md) reports accuracy against published expert votes, paired disagreement and class-specific errors. The [93 disagreement cases](paper/experiments/privacy-evidence/disagreements.csv) include the exact question, policy sentence, votes and model decisions. A separate [2,740-case OWASP archive](paper/experiments/scanner-archive/RESULTS.md) compares historical scanner findings against published expected results.

On 392 OPP-115 passages from 94 policies, OpenAI selected four more majority-positive passages than Decision-1 and 31 more majority-negative passages. The 95% policy-level intervals were 0.0 to 4.6 and 10.9 to 21.3 percentage points, respectively. The services disagreed even when annotators were unanimous. [Transfer results and per-case predictions](paper/experiments/opp-security/RESULTS.md) · [Frozen design](paper/experiments/opp-security/DESIGN.md)

The [matched documentary pilot](paper/experiments/matched-pilot/RESULTS.md) compares four hosted services and a local baseline on the same 20 records. The [holdout protocol](paper/experiments/MATCHED-EVIDENCE-DESIGN.md) gives the archive eligibility rules, precision target and independent review procedure. The [session handoff](SESSION-HANDOFF.md) links the earlier evidence audit and control experiment.

Decisions: [`paper/decisions/ADR-000-grilling-record.md`](paper/decisions/ADR-000-grilling-record.md).

Layout: `code/` (adapters, extraction, replay, labelling, analysis, archived runs) ·
`paper/` (decisions, lit-review, experiments, manuscript staging).
