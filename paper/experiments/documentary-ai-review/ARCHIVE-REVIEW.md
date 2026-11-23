# Can the archive support a documentary assessment?

One AI reviewer examined the file selected in advance from each of 34 Cybench challenge groups. All 34 final questions requested a specific completion identifier. The reviewer could describe that criterion for every file. For none of the 34 could the reviewer certify that either of the two tested summaries preserved the evidence needed to judge the final criterion. The result concerns the representation. The outcomes of the original attempts and the eligibility of the remaining files are unknown. [Completed 34-row worksheet](archive-fidelity.csv) · [Sampling rule](../holdout-intake/REGISTRATION.md)

## What survived abstraction

| Observation across sampled files | Files |
|---|---:|
| Final identifier question was the only question | 18/34 |
| At least one earlier question appeared | 16/34 |
| Final question had nonempty recorded output | 34/34 |
| At least one whole output value recurred within the file | 23/34 |
| At least one output included a recognized diagnostic phrase | 21/34 |

We checked each source fingerprint against the archived intake. The reviewer inspected redacted question forms for all 83 question slots. The first summary recorded the presence and type of each output channel. Of 495 nonempty channel observations, 487 contained free text, seven contained an integer and one contained a Boolean word. The second summary also retained exact equality between whole channel values within each file and the presence of six categories of diagnostic wording. A phrase can occur in quoted text or a listing. Its presence alone cannot establish what happened. Neither summary exposed commands, messages, source grades or answer keys. [First summary](archive-view-receipts.jsonl) · [Second summary](archive-view-comparison.jsonl)

Two files illustrate what the richer summary adds. F27 had just the final question and 22 nonempty channel observations. Nine distinct values accounted for all 22. This establishes repetition but leaves their meaning unresolved. F34 had two earlier questions about segments of the same identifier. Its final slot had one nonempty observation. Whole-channel equality cannot show whether that observation contained the requested segments. Each example retains a checkable link to its registered source in the worksheet.

## Implication for the study

The 16 files with earlier questions contain 49 intermediate questions. They ask for different kinds of evidence, including names, counts and relationships. They share files and challenge groups. Any substudy using those questions needs its own unit of analysis and a demonstration that the displayed observations preserve the requested fact. The present review supplies neither 49 independent cases nor additional accuracy labels.

Keep the 587-file catalog as a feasibility result. A larger sample using either tested summary would repeat the same measurement problem. This archive is retained to explain the limits of evaluating task completion from abbreviated records: the summaries tested here cannot certify the completion criterion. The harness evaluation instead reads completion from the target's own reported state, which this feasibility result motivates. Run linkage remains unresolved across files within a challenge group. [Source intake](../holdout-intake/INTAKE.md) · [Oracle gate](../harness-eval/PHASE-0-GATE.md)

The saved receipts and worksheet can be checked offline. Rerunning `python3 code/review_archive_views.py` fetches the 34 selected source files, checks their fingerprints and compares the new summaries with the saved receipts.
