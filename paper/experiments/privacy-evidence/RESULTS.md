# External validation on expert-labeled privacy evidence

512 distinct question–sentence pairs from 235 questions and 8 policies. The frozen sample contains 256 majority-relevant and 256 majority-irrelevant pairs. Every eligible pair had at least two substantive expert votes. A missing or invalid output earns zero accuracy credit.

| Method | Correct / attempted | Accuracy | Valid outputs | Accuracy on valid outputs | Relevant recall | Irrelevant recall | Estimated accuracy at source prevalence |
|---|---:|---:|---:|---:|---:|---:|---:|
| Claude Sonnet 5.5 | 327/512 | 63.9% | 377/512 | 86.7% | 128/256 | 199/256 | 77.2% |
| OpenAI Decisions | 397/512 | 77.5% | 512/512 | 77.5% | 225/256 | 172/256 | 67.6% |
| Microsoft Decision-1 | 426/512 | 83.2% | 510/512 | 83.5% | 207/256 | 219/256 | 85.4% |
| TypeSafe Jev | 414/512 | 80.9% | 512/512 | 80.9% | 215/256 | 199/256 | 77.9% |
| Always irrelevant | 256/512 | 50.0% | 512/512 | 50.0% | 0/256 | 256/256 | 97.9% |

Only 2.10% of eligible deduplicated source pairs have a majority-relevant label. The final column reweights the two sample recalls to that prevalence. Equal class sampling gives the primary accuracy and both class recalls a clear interpretation. A high prevalence-weighted accuracy can conceal poor evidence retrieval.

## Where methods disagree

| First method minus second | Different labels / jointly valid | First alone correct | Second alone correct | Paired accuracy difference (pp) | 95% policy interval (pp) | Leave-one-policy-out range (pp) |
|---|---:|---:|---:|---:|---:|---:|
| Claude Sonnet 5.5 / OpenAI Decisions | 58/377 | 38 | 108 | -13.7 | [-18.8, -8.2] | [-15.4, -12.0] |
| Claude Sonnet 5.5 / Microsoft Decision-1 | 21/376 | 10 | 109 | -19.3 | [-23.2, -12.8] | [-20.7, -16.9] |
| Claude Sonnet 5.5 / TypeSafe Jev | 31/377 | 19 | 106 | -17.0 | [-21.2, -10.5] | [-18.7, -15.2] |
| OpenAI Decisions / Microsoft Decision-1 | 77/510 | 25 | 54 | -5.7 | [-10.8, +0.7] | [-7.0, -2.0] |
| OpenAI Decisions / TypeSafe Jev | 61/512 | 22 | 39 | -3.3 | [-6.2, +1.0] | [-4.3, -1.1] |
| Microsoft Decision-1 / TypeSafe Jev | 48/510 | 31 | 19 | +2.3 | [-0.5, +4.9] | [+0.8, +3.0] |

Post hoc check on the same 376 cases with valid labels from every hosted service (166 relevant and 210 irrelevant). Correct counts were Claude Sonnet 5.5 326/376, OpenAI Decisions 308/376, Microsoft Decision-1 329/376, TypeSafe Jev 319/376. This subset is selected by model response behavior.

### Class-specific selection differences

In this post hoc analysis the denominator is 256 for each reference class. A selection is an explicit relevant label. The first column of differences measures relevant evidence found, and the second measures irrelevant evidence selected. Numbers in brackets are marginal 95% percentile intervals from resampling the eight policies, with 10,000 draws per contrast.

| First method minus second | Relevant selection difference (pp) | False selection difference (pp) |
|---|---:|---:|
| OpenAI Decisions / Microsoft Decision-1 | +7.0 [+1.5, +14.0] | +18.4 [+10.7, +24.5] |
| OpenAI Decisions / TypeSafe Jev | +3.9 [+1.5, +7.4] | +10.5 [+4.7, +15.2] |
| Microsoft Decision-1 / TypeSafe Jev | -3.1 [-7.1, +0.4] | -7.8 [-10.6, -5.0] |

The three decision APIs disagreed on at least one label on **93/510** jointly valid cases (18.2%). The right-only counts include invalid outputs on the other side. The 95% intervals are marginal percentile intervals from 10,000 resamples of whole policies. With eight policies, they are sensitive to the sampled policy mix.

### Inspectable cases

First decision-API disagreements in frozen hash order for each reference class. Votes are relevant / irrelevant. The sentence ID joins to the exact question and sentence in the pinned source file.

| Source sentence ID | Expert votes | Reference | OpenAI | Decision-1 | Jev |
|---|---:|---|---|---|---|
| Groupon _3_29_10 | 3/1 | relevant | relevant | irrelevant | irrelevant |
| Groupon _3_39_102 | 3/2 | relevant | relevant | irrelevant | relevant |
| Fiverr _1_26_135 | 0/3 | irrelevant | relevant | irrelevant | irrelevant |
| 23andMe _7_14_51 | 0/3 | irrelevant | relevant | irrelevant | irrelevant |

In the Fiverr real-name case, the policy sentence advises readers to review terms before submitting information. It does not identify who can see a name. All three voting experts marked the sentence irrelevant. OpenAI marked it relevant, while Decision-1 and Jev agreed with the experts. In the Groupon account-deletion case, the sentence describes how to delete information but leaves retention after account closure unclear. The experts split 3–2 and the models also split. Sentence fragments can depend on surrounding policy text. [All decision-API disagreements with source text and individual vote counts](disagreements.csv)

## Expert agreement and measurement coverage

Experts split on 191/512 sampled pairs, and agreed unanimously on 321. These subsets can differ in both class mix and difficulty.

Post hoc breakdown by expert agreement and reference class. Correct counts use every case in the row. Disagreement uses cases on which all three decision APIs returned a valid label.

| Expert votes | Reference | Cases | OpenAI correct | Decision-1 correct | Jev correct | API disagreements / jointly valid |
|---|---|---:|---:|---:|---:|---:|
| Unanimous | Relevant | 87 | 81 | 77 | 79 | 10/86 |
| Unanimous | Irrelevant | 234 | 167 | 213 | 191 | 57/234 |
| Divided | Relevant | 169 | 144 | 130 | 136 | 23/168 |
| Divided | Irrelevant | 22 | 5 | 6 | 8 | 3/22 |

| Method | Correct / unanimous | Correct / divided | False relevant / reference irrelevant | Final dispositions | Known cost USD | Cases with complete cost | p50 s | p95 s |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| Claude Sonnet 5.5 | 248/321 | 79/191 | 11/256 | invalid-label 135, ok 377 | 0.398090 (provider-reported) | 512/512 | 1.418 | 2.788 |
| OpenAI Decisions | 248/321 | 149/191 | 84/256 | ok 512 | 0.010437 (list-price estimate) | 512/512 | 0.324 | 0.631 |
| Microsoft Decision-1 | 290/321 | 136/191 | 37/256 | http-429 2, ok 510 | 0.002794 (provider-reported, unavailable) | 510/512 | 0.398 | 0.548 |
| TypeSafe Jev | 270/321 | 144/191 | 57/256 | ok 512 | 0.008921 (provider-reported) | 512/512 | 0.286 | 0.392 |
| Always irrelevant | 234/321 | 22/191 | 0/256 | ok 512 | 0.000000 (local API charge) | 512/512 | 0.000 | 0.000 |

Each cost subtotal sums known charges over all attempts. Direct OpenAI costs use token-based list-price estimates. Request times include eligible retries. The local baseline incurs zero API charges.

These results measure sentence relevance in public privacy notices against a majority-vote reference. The dataset was published in 2019 and possible training exposure is unknown. The balanced sample, two-class task and policy-level dependence matter when interpreting differences. The separate 20-episode archive still requires judgments on its actual completion criteria. [Experiment design](DESIGN.md) · [Case-level predictions](predictions.jsonl) · [Original study](https://aclanthology.org/D19-1500/)
