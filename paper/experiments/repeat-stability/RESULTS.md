# Does a decision service give the same answer twice?

Both published cohorts were collected again, unchanged, on later days and in a reordered presentation. Nothing about either cohort was resampled: the cases, the question, the label set, the five arms, the twelve-way sharding and the retry policy are the ones already fingerprinted in their own manifests, so a round differs from the published collection only in when it was issued and in which order the two allowed labels were shown. [Frozen comparison plan](DESIGN.md) · [Per-round collection record](rounds.json)

Collection days: 2026-11-20, 2026-11-22. Cost of the rounds collected for this study, excluding the published one: $2.0985.

## Rounds

| Cohort | Round | Option order | Collected | Calls | Hosted requests with the published fingerprint | Dispositions | Cost |
|---|---|---|---|---:|---:|---|---:|
| OPP-115 | r0 | frozen | 2026-11-20 | 1960 | 1568/1568 | invalid-label 63, ok 1897 | $0.2791 |
| OPP-115 | r1 | frozen | 2026-11-22 | 1964 | 1568/1568 | invalid-label 58, ok 1902 | $0.2734 |
| OPP-115 | r2 | frozen | 2026-11-22 | 1962 | 1568/1568 | invalid-label 55, ok 1905 | $0.2754 |
| OPP-115 | r3 | reversed | 2026-11-22 | 1964 | 784/1568 | invalid-label 59, ok 1901 | $0.2713 |
| PrivacyQA | r0 | frozen | 2026-11-20 | 2560 | 2048/2048 | http-429 2, invalid-label 135, ok 2423 | $0.4202 |
| PrivacyQA | r1 | frozen | 2026-11-22 | 2562 | 2048/2048 | invalid-label 135, ok 2425 | $0.4245 |
| PrivacyQA | r2 | frozen | 2026-11-22 | 2561 | 2048/2048 | invalid-label 132, ok 2428 | $0.4183 |
| PrivacyQA | r3 | reversed | 2026-11-22 | 2560 | 1024/2048 | invalid-label 136, ok 2424 | $0.4357 |

A frozen-order round reproduces every published request fingerprint exactly, which is what makes it a repeat rather than a new measurement. Reversing the option order changes that fingerprint for Claude Sonnet 5.5 and OpenAI Decisions, whose payloads carry the allowed labels in order, and leaves it unchanged for Microsoft Decision-1 and TypeSafe Jev, whose payloads carry them as an object that the fingerprint renders with sorted keys. The request bodies actually sent differ for all four, and the option order is recorded and checked against the plan on every journal row, so a reordered round is fully identified either way. It also serves as a positive control: a repeat flip rate of zero cannot be a collector artefact if the same pipeline records flips under reordering.

## How often a service changed its answer

The unit is one case for one service. A change is any difference in the answer state, counting an invalid label or a failed call as a state of its own. Intervals are 95% percentile intervals from 10,000 resamples of whole policies. One pair of rounds is designated for each axis in advance: the lowest-numbered pair that isolates it.

### OPP-115

| Method | Repeat 2 days later (r0/r1) | Same-day repeat (r1/r2) | Same-day reorder (r1/r3) |
|---|---|---|---|
| OpenAI Decisions | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | 3.3% [1.7, 5.3] |
| Microsoft Decision-1 | 0.0% [0.0, 0.0] | 0.5% [0.0, 1.3] | 0.3% [0.0, 0.8] |
| TypeSafe Jev | 1.0% [0.2, 2.0] | 1.0% [0.2, 2.1] | 1.3% [0.3, 2.4] |
| Claude Sonnet 5.5 | 4.1% [2.1, 6.3] | 5.4% [3.1, 7.9] | 12.0% [9.1, 15.1] |
| Always no | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] |

### PrivacyQA

| Method | Repeat 2 days later (r0/r1) | Same-day repeat (r1/r2) | Same-day reorder (r1/r3) |
|---|---|---|---|
| OpenAI Decisions | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | 7.4% [3.5, 10.4] |
| Microsoft Decision-1 | 0.8% [0.2, 1.2] | 0.6% [0.0, 1.1] | 0.4% [0.0, 0.9] |
| TypeSafe Jev | 2.1% [0.9, 3.3] | 1.2% [0.3, 1.9] | 2.7% [1.2, 4.5] |
| Claude Sonnet 5.5 | 8.0% [4.1, 11.9] | 6.8% [4.9, 9.5] | 13.1% [9.3, 15.5] |
| Always irrelevant | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] |

The constant arm is answered locally with no request. Its flip rate is zero by construction and is reported as a check on the accounting, not as a result.

### Every other pair of rounds

Pairs not designated above, so that the designated choice cannot hide a larger movement. A pair in which both the day and the option order differ is excluded from the axis tables because it confounds the two.

| Cohort | Pair | What differs | OpenAI Decisions | Microsoft Decision-1 | TypeSafe Jev | Claude Sonnet 5.5 |
|---|---|---|---:|---:|---:|---:|
| OPP-115 | r0/r2 | Repeat 2 days later | 0.0% | 0.5% | 1.0% | 5.6% |
| OPP-115 | r0/r3 | excluded: order and day both differ | 3.3% | 0.3% | 0.3% | 11.7% |
| OPP-115 | r2/r3 | Same-day reorder | 3.3% | 0.3% | 0.8% | 11.2% |
| PrivacyQA | r0/r2 | Repeat 2 days later | 0.0% | 1.0% | 1.8% | 9.6% |
| PrivacyQA | r0/r3 | excluded: order and day both differ | 7.4% | 0.8% | 2.1% | 14.5% |
| PrivacyQA | r2/r3 | Same-day reorder | 7.4% | 0.2% | 2.3% | 12.5% |

### What kind of change it was

Every change counted above, split by whether the service gave a different answer to the question or changed whether it answered at all. The second column is the coverage effect this project has reported throughout, now measured against the same service rather than against another one.

| Cohort | Method | Pair | Label reversed | Answered or not | Failure changed |
|---|---|---|---:|---:|---:|
| OPP-115 | OpenAI Decisions | r1/r3 | 13 | 0 | 0 |
| OPP-115 | Microsoft Decision-1 | r1/r2 | 2 | 0 | 0 |
| OPP-115 | Microsoft Decision-1 | r1/r3 | 1 | 0 | 0 |
| OPP-115 | TypeSafe Jev | r0/r1 | 4 | 0 | 0 |
| OPP-115 | TypeSafe Jev | r1/r2 | 4 | 0 | 0 |
| OPP-115 | TypeSafe Jev | r1/r3 | 5 | 0 | 0 |
| OPP-115 | Claude Sonnet 5.5 | r0/r1 | 1 | 15 | 0 |
| OPP-115 | Claude Sonnet 5.5 | r1/r2 | 0 | 21 | 0 |
| OPP-115 | Claude Sonnet 5.5 | r1/r3 | 0 | 47 | 0 |
| PrivacyQA | OpenAI Decisions | r1/r3 | 38 | 0 | 0 |
| PrivacyQA | Microsoft Decision-1 | r0/r1 | 2 | 2 | 0 |
| PrivacyQA | Microsoft Decision-1 | r1/r2 | 3 | 0 | 0 |
| PrivacyQA | Microsoft Decision-1 | r1/r3 | 2 | 0 | 0 |
| PrivacyQA | TypeSafe Jev | r0/r1 | 11 | 0 | 0 |
| PrivacyQA | TypeSafe Jev | r1/r2 | 6 | 0 | 0 |
| PrivacyQA | TypeSafe Jev | r1/r3 | 14 | 0 | 0 |
| PrivacyQA | Claude Sonnet 5.5 | r0/r1 | 1 | 40 | 0 |
| PrivacyQA | Claude Sonnet 5.5 | r1/r2 | 0 | 35 | 0 |
| PrivacyQA | Claude Sonnet 5.5 | r1/r3 | 0 | 67 | 0 |

## Did the reported comparison move?

OpenAI Decisions minus Microsoft Decision-1, recomputed in full from each round with the estimator the published tables use. The r0 row restates the published figure.

| Cohort | Reference class | r0 | r1 | r2 | r3 | Spread (pp) | Published 95% interval (pp) |
|---|---|---:|---:|---:|---:|---:|---:|
| OPP-115 | Data security | +2.0 | +2.0 | +2.6 | +2.0 | 0.5 | [+0.0, +4.6] (width 4.6) |
| OPP-115 | Other practices | +15.8 | +15.8 | +15.3 | +11.7 | 4.1 | [+10.9, +21.3] (width 10.3) |
| PrivacyQA | Relevant sentences | +7.0 | +5.9 | +5.9 | +8.6 | 2.7 | [+1.5, +14.0] (width 12.5) |
| PrivacyQA | Irrelevant sentences | +18.4 | +18.0 | +18.4 | +17.6 | 0.8 | [+10.7, +24.5] (width 13.9) |

## Score movement and the locked cutoffs

Positive-choice scores on the designated pairs, over cases both rounds scored. The cutoff column counts cases that changed side of the cutoff locked at the 10% false-selection budget and used for the natural-prevalence census. [Census results](../policy-corpus/RESULTS.md)

| Cohort | Method | Pair | Cases scored in both | Mean absolute change | p95 | Max | Crossed the locked cutoff | Coverage changed |
|---|---|---|---:|---:|---:|---:|---:|---:|
| OPP-115 | OpenAI Decisions | r0/r1 | 392 | 0.0000 | 0.0000 | 0.0000 | 0 (0.0%) | 0 |
| OPP-115 | OpenAI Decisions | r1/r2 | 392 | 0.0000 | 0.0000 | 0.0000 | 0 (0.0%) | 0 |
| OPP-115 | OpenAI Decisions | r1/r3 | 392 | 0.0274 | 0.1800 | 0.6600 | 6 (1.5%) | 0 |
| OPP-115 | Microsoft Decision-1 | r0/r1 | 392 | 0.0041 | 0.0283 | 0.0715 | 1 (0.3%) | 0 |
| OPP-115 | Microsoft Decision-1 | r1/r2 | 392 | 0.0044 | 0.0305 | 0.0927 | 2 (0.5%) | 0 |
| OPP-115 | Microsoft Decision-1 | r1/r3 | 392 | 0.0044 | 0.0301 | 0.0715 | 0 (0.0%) | 0 |
| OPP-115 | TypeSafe Jev | r0/r1 | 392 | 0.0060 | 0.0300 | 0.1100 | 1 (0.3%) | 0 |
| OPP-115 | TypeSafe Jev | r1/r2 | 392 | 0.0049 | 0.0300 | 0.1200 | 1 (0.3%) | 0 |
| OPP-115 | TypeSafe Jev | r1/r3 | 392 | 0.0065 | 0.0445 | 0.1200 | 1 (0.3%) | 0 |
| PrivacyQA | OpenAI Decisions | r0/r1 | 512 | 0.0000 | 0.0000 | 0.0000 | 0 (0.0%) | 0 |
| PrivacyQA | OpenAI Decisions | r1/r2 | 512 | 0.0000 | 0.0000 | 0.0000 | 0 (0.0%) | 0 |
| PrivacyQA | OpenAI Decisions | r1/r3 | 512 | 0.0686 | 0.3245 | 0.5100 | 22 (4.3%) | 0 |
| PrivacyQA | Microsoft Decision-1 | r0/r1 | 510 | 0.0070 | 0.0373 | 0.0934 | 5 (1.0%) | 2 |
| PrivacyQA | Microsoft Decision-1 | r1/r2 | 512 | 0.0062 | 0.0301 | 0.1086 | 7 (1.4%) | 0 |
| PrivacyQA | Microsoft Decision-1 | r1/r3 | 512 | 0.0065 | 0.0316 | 0.0912 | 3 (0.6%) | 0 |
| PrivacyQA | TypeSafe Jev | r0/r1 | 512 | 0.0146 | 0.0700 | 0.2100 | 5 (1.0%) | 0 |
| PrivacyQA | TypeSafe Jev | r1/r2 | 512 | 0.0140 | 0.0600 | 0.1500 | 7 (1.4%) | 0 |
| PrivacyQA | TypeSafe Jev | r1/r3 | 512 | 0.0179 | 0.0745 | 0.2500 | 13 (2.5%) | 0 |

### The locked cutoff refitted on each round

The cutoffs used by the census were fitted to PrivacyQA negatives at a 10% false-selection budget. Refitting the same rule on each repeat round shows whether the frozen number is a property of the service or of the day it was measured.

| Method | Locked value | r0 | r1 | r2 | r3 |
|---|---:|---:|---:|---:|---:|
| OpenAI Decisions | 0.98 | 0.98 | 0.98 | 0.98 | 0.99 |
| Microsoft Decision-1 | 0.7057850154599563 | 0.7057850154599563 | 0.7549149923816048 | 0.7310585669110203 | 0.7310585786300049 |
| TypeSafe Jev | 0.85 | 0.85 | 0.84 | 0.87 | 0.88 |

## Accuracy in each round

Agreement with the published reference labels, every case in the denominator.

### OPP-115

| Method | r0 | r1 | r2 | r3 | Range (pp) |
|---|---:|---:|---:|---:|---:|
| OpenAI Decisions | 84.9% | 84.9% | 84.9% | 86.7% | 1.8 |
| Microsoft Decision-1 | 91.8% | 91.8% | 91.3% | 91.6% | 0.5 |
| TypeSafe Jev | 91.1% | 91.6% | 91.6% | 91.3% | 0.5 |
| Claude Sonnet 5.5 | 79.1% | 79.6% | 80.6% | 80.6% | 1.5 |
| Always no | 50.0% | 50.0% | 50.0% | 50.0% | 0.0 |

### PrivacyQA

| Method | r0 | r1 | r2 | r3 | Range (pp) |
|---|---:|---:|---:|---:|---:|
| OpenAI Decisions | 77.5% | 77.5% | 77.5% | 79.1% | 1.6 |
| Microsoft Decision-1 | 83.2% | 83.6% | 83.8% | 83.6% | 0.6 |
| TypeSafe Jev | 80.9% | 80.7% | 80.7% | 81.1% | 0.4 |
| Claude Sonnet 5.5 | 63.9% | 64.1% | 63.9% | 64.5% | 0.6 |
| Always irrelevant | 50.0% | 50.0% | 50.0% | 50.0% | 0.0 |

## What this means for the reported results

The highest flip rate on each axis: repeat 2 days later reaches 8.0% (Claude Sonnet 5.5 on PrivacyQA); same-day reorder reaches 13.1% (Claude Sonnet 5.5 on PrivacyQA); same-day repeat reaches 6.8% (Claude Sonnet 5.5 on PrivacyQA).

Every round's recomputed difference stayed inside the published interval (OPP-115 Data security, spread 0.5 pp; OPP-115 Other practices, spread 4.1 pp; PrivacyQA Relevant sentences, spread 2.7 pp; PrivacyQA Irrelevant sentences, spread 0.8 pp).

The cutoffs locked for the natural-prevalence census are less reproducible than the answers they threshold. Refitting the same rule on a repeat round moves a cutoff by up to 0.0491 (Microsoft Decision-1), because a cutoff is an order statistic of densely packed negative scores and a small score movement relocates it. What that costs the selection is smaller, and smaller again when the presentation is held fixed: the largest share of cases changing side of a locked cutoff is reorder 4.3% (OpenAI Decisions on PrivacyQA); repeat 1.4% (Microsoft Decision-1 on PrivacyQA). The frozen numbers are one draw from a distribution rather than constants.

A flip rate is not an error rate. It bounds how much of any difference between two services could be produced by asking twice rather than by the services differing, and it is the quantity the earlier drafts said was missing.
