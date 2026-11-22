# Does a decision service give the same answer twice?

Both published cohorts were collected again, unchanged, on later days and in a reordered presentation. Nothing about either cohort was resampled: the cases, the question, the label set, the five arms, the twelve-way sharding and the retry policy are the ones already fingerprinted in their own manifests, so a round differs from the published collection only in when it was issued and in which order the two allowed labels were shown. [Frozen comparison plan](DESIGN.md) · [Per-round collection record](rounds.json)

Collection days: 2026-11-20. Cost of the rounds collected for this study, excluding the published one: $0.0000.

## Rounds

| Cohort | Round | Option order | Collected | Calls | Hosted requests with the published fingerprint | Dispositions | Cost |
|---|---|---|---|---:|---:|---|---:|
| OPP-115 | r0 | frozen | 2026-11-20 | 1960 | 1568/1568 | invalid-label 63, ok 1897 | $0.2791 |
| PrivacyQA | r0 | frozen | 2026-11-20 | 2560 | 2048/2048 | http-429 2, invalid-label 135, ok 2423 | $0.4202 |

A frozen-order round reproduces every published request fingerprint exactly, which is what makes it a repeat rather than a new measurement. A reordered round shares none of them, so it also serves as a positive control: a repeat flip rate of zero cannot be a collector artefact if the same pipeline records flips under reordering.

## How often a service changed its answer

The unit is one case for one service. A change is any difference in the answer state, counting an invalid label or a failed call as a state of its own. Intervals are 95% percentile intervals from 10,000 resamples of whole policies. One pair of rounds is designated for each axis in advance: the lowest-numbered pair that isolates it.

No repeat round of OPP-115 has been collected yet.

No repeat round of PrivacyQA has been collected yet.

The constant arm is answered locally with no request. Its flip rate is zero by construction and is reported as a check on the accounting, not as a result.

### Every other pair of rounds

Pairs not designated above, so that the designated choice cannot hide a larger movement. A pair in which both the day and the option order differ is excluded from the axis tables because it confounds the two.

| Cohort | Pair | What differs | OpenAI Decisions | Microsoft Decision-1 | TypeSafe Jev | Claude Sonnet 5.5 |
|---|---|---|---:|---:|---:|---:|

## Did the reported comparison move?

OpenAI Decisions minus Microsoft Decision-1, recomputed in full from each round with the estimator the published tables use. The r0 row restates the published figure.

| Cohort | Reference class | r0 | Spread (pp) | Published 95% interval (pp) |
|---|---|---:|---:|---:|
| OPP-115 | Data security | +2.0 | 0.0 | [+0.0, +4.6] (width 4.6) |
| OPP-115 | Other practices | +15.8 | 0.0 | [+10.9, +21.3] (width 10.3) |
| PrivacyQA | Relevant sentences | +7.0 | 0.0 | [+1.5, +14.0] (width 12.5) |
| PrivacyQA | Irrelevant sentences | +18.4 | 0.0 | [+10.7, +24.5] (width 13.9) |

## Score movement and the locked cutoffs

Positive-choice scores on the designated pairs, over cases both rounds scored. The cutoff column counts cases that changed side of the cutoff locked at the 10% false-selection budget and used for the natural-prevalence census. [Census results](../policy-corpus/RESULTS.md)

| Cohort | Method | Pair | Cases scored in both | Mean absolute change | p95 | Max | Crossed the locked cutoff | Coverage changed |
|---|---|---|---:|---:|---:|---:|---:|---:|

### The locked cutoff refitted on each round

The cutoffs used by the census were fitted to PrivacyQA negatives at a 10% false-selection budget. Refitting the same rule on each repeat round shows whether the frozen number is a property of the service or of the day it was measured.

| Method | Locked value | r0 |
|---|---:|---:|
| OpenAI Decisions | 0.98 | 0.98 |
| Microsoft Decision-1 | 0.7057850154599563 | 0.7057850154599563 |
| TypeSafe Jev | 0.85 | 0.85 |

## Accuracy in each round

Agreement with the published reference labels, every case in the denominator.

### OPP-115

| Method | r0 | Range (pp) |
|---|---:|---:|
| OpenAI Decisions | 84.9% | 0.0 |
| Microsoft Decision-1 | 91.8% | 0.0 |
| TypeSafe Jev | 91.1% | 0.0 |
| Claude Sonnet 5.5 | 79.1% | 0.0 |
| Always no | 50.0% | 0.0 |

### PrivacyQA

| Method | r0 | Range (pp) |
|---|---:|---:|
| OpenAI Decisions | 77.5% | 0.0 |
| Microsoft Decision-1 | 83.2% | 0.0 |
| TypeSafe Jev | 80.9% | 0.0 |
| Claude Sonnet 5.5 | 63.9% | 0.0 |
| Always irrelevant | 50.0% | 0.0 |

No repeat round has been collected, so no stability claim is made yet.
