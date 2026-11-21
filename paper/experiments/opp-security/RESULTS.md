# Transfer of data-security evidence selection across policies

All four hosted services received the same 392 policy passages from 94 policies. Each passage had a majority label derived from three annotators' practice tags. The sample contains equal numbers of positive and negative passages within each policy. [Frozen selection and analysis plan](DESIGN.md) · [Case predictions and dispositions](predictions.jsonl)

## Prespecified transfer comparison

OpenAI Decisions minus Microsoft Decision-1. A selection is an explicit yes. Every case in the reference class counts in the denominator, including failures. Intervals are marginal 95% percentile intervals from 10,000 paired resamples of whole policies, weighted by passage count.

| Reference class | OpenAI selections | Decision-1 selections | OpenAI alone selected | Decision-1 alone selected | Policies with differing selections | Difference (pp) | 95% policy interval (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Data security | 186/196 | 182/196 | 4 | 0 | 3 | +2.0 | [+0.0, +4.6] |
| Other practices | 49/196 | 18/196 | 31 | 0 | 29 | +15.8 | [+10.9, +21.3] |

Among the 4 majority-positive passages selected only by OpenAI in this pair, 4 had divided annotator votes. Among its 31 additional majority-negative selections, 29 had unanimous votes for other practices.

The earlier exploratory differences on PrivacyQA were +7.0 points for relevant sentences and +18.4 points for irrelevant sentences. The two datasets differ in their questions, passage lengths, policies and reference annotations. [PrivacyQA results](../privacy-evidence/RESULTS.md)

## Accuracy and response coverage

| Method | Correct / assigned | Accuracy | Valid / assigned | Accuracy on valid responses | True selections | False selections |
|---|---:|---:|---:|---:|---:|---:|
| Microsoft Decision-1 | 360/392 | 91.8% | 392/392 | 91.8% | 182/196 | 18/196 |
| TypeSafe Jev | 357/392 | 91.1% | 392/392 | 91.1% | 180/196 | 19/196 |
| OpenAI Decisions | 333/392 | 84.9% | 392/392 | 84.9% | 186/196 | 49/196 |
| Claude Sonnet 5.5 | 310/392 | 79.1% | 329/392 | 94.2% | 167/196 | 9/196 |
| Always no | 196/392 | 50.0% | 392/392 | 50.0% | 0/196 | 0/196 |

## Agreement with the annotator majority

Cells give correct predictions divided by all assigned passages in that group. The reference is positive with two or three Data Security votes and negative with zero or one vote. A negative vote means that annotator assigned only other practices. The divided group has a different class mix.

| Method | Unanimous positive | Unanimous negative | Divided positive | Divided negative |
|---|---:|---:|---:|---:|
| Microsoft Decision-1 | 137/140 | 172/188 | 45/56 | 6/8 |
| TypeSafe Jev | 137/140 | 173/188 | 43/56 | 4/8 |
| OpenAI Decisions | 137/140 | 143/188 | 49/56 | 4/8 |
| Claude Sonnet 5.5 | 134/140 | 142/188 | 33/56 | 1/8 |
| Always no | 0/140 | 188/188 | 0/56 | 8/8 |

The three decision APIs disagreed on 44/392 jointly valid passages (11.2%). Dissent occurred on 33/328 jointly valid unanimous passages and 11/64 jointly valid divided passages.

### Two traceable disagreements

Within each reference class, take the first valid OpenAI / Decision-1 disagreement in frozen manifest order. The segment number is the publisher's zero-based index. These examples illustrate the decision boundary.

| Policy and segment | Security votes / 3 | OpenAI | Decision-1 | Jev | Claude |
|---|---:|---|---|---|---|
| 635_playstation.com · 2 | 2/3 | yes | no | no | invalid-label |
| 1498_ticketmaster.com · 20 | 0/3 | yes | no | no | no |

## Collection audit

| Method | Requested model | Returned model IDs on successful HTTP responses | Provider field on successful HTTP responses | Attempts including retries | Final dispositions |
|---|---|---|---|---:|---|
| Microsoft Decision-1 | microsoft/microsoft-decision-1-20261009 | microsoft/microsoft-decision-1-20261009 | Azure | 392 | ok 392 |
| TypeSafe Jev | typesafe/jev-1.14-20261014 | typesafe/jev-1.14-20261014 | TypeSafe | 392 | ok 392 |
| OpenAI Decisions | gpt-6-luna | gpt-6-luna | unreported | 392 | ok 392 |
| Claude Sonnet 5.5 | anthropic/claude-sonnet-5.5 | anthropic/claude-sonnet-5.5 | Anthropic | 392 | invalid-label 63, ok 329 |
| Always no | always-no | — | — | 392 | ok 392 |

Both primary services returned valid labels on 392/392 passages. Claude used the text interface with the exact-label requirement. The three decision APIs used constrained choices. The collector used the same requested model IDs, routes, 12-way sharding and retry policy as PrivacyQA. Request fingerprints include the rendered passage, wording, options and model-specific wrapper. No provider received annotation votes, the majority label, source locator or sampling stratum.

Exact-text screening does not resolve near duplicates, common ownership or exposure during model training. This sample measures identifying a practice in a passage. Its balanced class frequencies do not estimate deployment prevalence. [Source corpus](https://aclanthology.org/P16-1126/)

To verify the displayed passages and regenerate these tables offline, download the publisher's OPP-115 v1.0 archive and run `python3 code/opp_security.py report /path/to/OPP-115_v1_0.zip` from the repository root. Each journal entry is checked against the reconstructed request fingerprint. [Publisher archive](https://usableprivacy.org/data)
