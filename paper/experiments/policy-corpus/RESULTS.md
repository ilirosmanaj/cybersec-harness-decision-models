# Reviewer workload per policy at the corpus's own prevalence

Every eligible passage of all 115 OPP-115 policies, 3480 in total, of which 197 carry a majority Data Security label. The reference prevalence is 5.66%, the archive's own, because no class was balanced and no policy was dropped. 21 policies contain no positive passage at all. [Frozen design and prospective status](DESIGN.md) · [Case predictions](predictions.jsonl)

Accuracy is not reported. Selecting nothing scores 94.34% here, so an accuracy column would rank a service that never answers above every service that does. The quantities below are what a reviewer actually bears: how many passages land on the desk, and how many disclosures never do.

## At the cutoffs locked before collection

Selection is a positive-class score strictly above the cutoff fitted to a 10% false-selection budget on the PrivacyQA reference negatives. Those cutoffs never saw this cohort. A passage an arm left unscored is not selected, and counts as a missed disclosure when it is reference-positive, because a reviewer receives nothing for it. Each policy counts once in a mean; intervals resample whole policies 10,000 times.

| Method | Cutoff | Passages surfaced per policy | Median | p95 | Max | Missed disclosures per policy | Max | False selections per policy | Policies with every disclosure surfaced |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| OpenAI Decisions | 0.98 | 3.44 [2.97, 3.93] | 3 | 8.3 | 12 | 0.27 [0.16, 0.39] | 4 | 2.00 [1.64, 2.37] | 72/94 (76.6%) |
| Microsoft Decision-1 | 0.7057850154599563 | 3.53 [3.05, 4.02] | 3 | 9.0 | 12 | 0.18 [0.10, 0.27] | 2 | 2.00 [1.64, 2.37] | 77/94 (81.9%) |
| TypeSafe Jev | 0.85 | 2.83 [2.41, 3.28] | 2 | 9.0 | 10 | 0.24 [0.15, 0.35] | 3 | 1.36 [1.06, 1.69] | 72/94 (76.6%) |
| Select nothing | — | 0.00 | 0 | 0.0 | 0 | 1.71 [1.43, 2.02] | 8 | 0.00 | 0/94 (0.0%) |

## At each service's own returned label

The label the service returned without any threshold applied. A response outside the exact-label requirement is a non-selection, the same zero-credit convention the primary reports use. This is the operating point a caller gets by default.

| Method | Passages surfaced per policy | Median | p95 | Max | Missed disclosures per policy | Max | Policies with every disclosure surfaced | False selections per policy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| OpenAI Decisions | 7.77 [6.86, 8.73] | 7 | 17.0 | 28 | 0.10 [0.03, 0.17] | 2 | 85/94 (90.4%) | 6.16 [5.34, 7.03] |
| Microsoft Decision-1 | 4.49 [3.89, 5.10] | 4 | 11.0 | 17 | 0.13 [0.06, 0.21] | 2 | 82/94 (87.2%) | 2.90 [2.42, 3.43] |
| TypeSafe Jev | 4.41 [3.79, 5.04] | 4 | 11.0 | 18 | 0.15 [0.08, 0.23] | 2 | 79/94 (84.0%) | 2.84 [2.35, 3.37] |
| Claude Sonnet 5.5 | 2.54 [2.14, 2.97] | 2 | 7.0 | 13 | 0.24 [0.15, 0.35] | 3 | 72/94 (76.6%) | 1.07 [0.79, 1.38] |
| Always no | 0.00 [0.00, 0.00] | 0 | 0.0 | 0 | 1.71 [1.43, 2.02] | 8 | 0/94 (0.0%) | 0.00 [0.00, 0.00] |

## Where each operating point is worth using

Expected cost per policy is the missed disclosures plus *r* times the false selections, for *r* the cost of reading one unnecessary passage expressed in units of one missed disclosure. Selecting nothing costs 1.71 and surfaces no passage. A method is cheaper than selecting nothing below its break-even *r*, and the break-even is therefore the weakest assumption under which that method earns its place. The cost framing is the one [the operating-point analysis](../operating-points/RESULTS.md) applies to the balanced cohorts; here the units are a reviewer's own.

| Method | Operating point | Missed per policy | False selections per policy | Cheaper than selecting nothing while *r* is below |
|---|---|---:|---:|---:|
| OpenAI Decisions | Locked cutoff | 0.27 | 2.00 | 0.72 |
| Microsoft Decision-1 | Locked cutoff | 0.18 | 2.00 | 0.77 |
| TypeSafe Jev | Locked cutoff | 0.24 | 1.36 | 1.08 |
| OpenAI Decisions | Returned label | 0.10 | 6.16 | 0.26 |
| Microsoft Decision-1 | Returned label | 0.13 | 2.90 | 0.54 |
| TypeSafe Jev | Returned label | 0.15 | 2.84 | 0.55 |
| Claude Sonnet 5.5 | Returned label | 0.24 | 1.07 | 1.37 |

Every operating point clears the bar at the ratios a compliance reviewer would recognise, where overlooking a disclosure costs far more than reading one extra passage. Once a wasted passage costs as much as a missed disclosure, at *r* = 1, TypeSafe Jev at its locked cutoff (1.08) and Claude Sonnet 5.5 at its returned label (1.37) still clear it. The leanest operating points survive the harshest assumption, which is why selecting nothing is carried through every table above rather than dismissed.

## Score coverage

Counted per arm rather than jointly, because a per-policy denominator must keep every sampled passage. An arm that declines a passage still owes the reviewer an answer for it.

| Method | Scored passages | Unscored | Valid returned labels |
|---|---:|---:|---:|
| OpenAI Decisions | 3480/3480 | 0 | 3480/3480 |
| Microsoft Decision-1 | 3480/3480 | 0 | 3480/3480 |
| TypeSafe Jev | 3480/3480 | 0 | 3480/3480 |
| Claude Sonnet 5.5 | — | — | 2899/3480 |
| Always no | — | — | 3480/3480 |

## Collection audit

| Method | Requested model | Attempts including retries | Final dispositions |
|---|---|---:|---|
| OpenAI Decisions | gpt-6-luna | 3480 | ok 3480 |
| Microsoft Decision-1 | microsoft/microsoft-decision-1-20261009 | 3480 | ok 3480 |
| TypeSafe Jev | typesafe/jev-1.14-20261014 | 3480 | ok 3480 |
| Claude Sonnet 5.5 | anthropic/claude-sonnet-5.5 | 3480 | invalid-label 581, ok 2899 |
| Always no | always-no | 3480 | ok 3480 |

The question, label set and collection route are those of the balanced transfer study; only the sampling differs, so the two cohorts isolate the effect of prevalence. [Balanced transfer results](../opp-security/RESULTS.md) · [Cutoff derivation](../score-analysis/RESULTS.md) · [Cost of an error at a chosen operating point](../operating-points/RESULTS.md)

Exact-text screening does not resolve near duplicates, common ownership or exposure during model training. The locked cutoffs were fitted on a different corpus and a different question, so their transfer is the quantity under test rather than an assumption. Passages are scored one at a time and independently; a reviewer reading a whole policy has context no arm received.

Reproduce from the repository root with `python3 code/policy_corpus.py report /path/to/OPP-115_v1_0.zip`. [Publisher archive](https://usableprivacy.org/data)
