# Do the services rank the same evidence differently?

This secondary analysis uses the archived positive-choice scores. The unit is a jointly scored question–sentence pair on PrivacyQA and a jointly scored policy segment on OPP-115. [Analysis choices](DESIGN.md)

| Cohort | Positive / negative | OpenAI AUC | Decision-1 AUC | Jev AUC | OpenAI minus Decision-1 (95% policy interval) |
|---|---:|---:|---:|---:|---:|
| PrivacyQA | 254 / 256 | 0.868 | 0.905 | 0.890 | -0.037 [-0.066, -0.008] |
| OPP-115 | 196 / 196 | 0.929 | 0.975 | 0.964 | -0.047 [-0.067, -0.028] |

AUC is the probability of ranking a randomly drawn reference-positive passage above a reference-negative passage, counting a tie as one half. The paired interval resamples whole policies 10,000 times.
PrivacyQA has two rate-limited Decision-1 cases and eight policy clusters. All three services supplied scores on all 392 OPP-115 passages. Claude supplied text labels without comparable scores.

## Transferring cutoffs fitted to PrivacyQA negatives

Counts are explicit positive selections. The first number in each cohort column gives selections on reference positives, the second on reference negatives. Use the denominators in the AUC table. Strict inequalities keep tied scores together. Reported cutoffs use their round-trip decimal representation.

| Fitting budget | Method | Select score strictly above | PrivacyQA positive / negative selections | OPP-115 positive / negative selections |
|---|---|---:|---:|---:|
| 5% | OpenAI Decisions | 1.0 | 0 / 0 | 0 / 0 |
| 5% | Microsoft Decision-1 | 0.9324533130837862 | 137 / 12 | 163 / 6 |
| 5% | TypeSafe Jev | 0.98 | 124 / 10 | 154 / 3 |
| 10% | OpenAI Decisions | 0.98 | 169 / 24 | 167 / 16 |
| 10% | Microsoft Decision-1 | 0.7057850154599563 | 197 / 25 | 177 / 14 |
| 10% | TypeSafe Jev | 0.85 | 185 / 25 | 168 / 10 |
| 20% | OpenAI Decisions | 0.81 | 200 / 51 | 181 / 31 |
| 20% | Microsoft Decision-1 | 0.32082129433083023 | 219 / 50 | 186 / 27 |
| 20% | TypeSafe Jev | 0.57 | 209 / 51 | 179 / 16 |

The budget constrains the observed PrivacyQA fit-set false-selection rate. OPP-115 can have a different realized rate for every service. At the 5% budget the OpenAI cutoff equals its maximum possible score, so the specified rule selects nothing. [PrivacyQA primary results](../privacy-evidence/RESULTS.md) · [OPP-115 primary results](../opp-security/RESULTS.md)

Reproduce from the project root with `uv run --with numpy python code/evidence_scores.py /path/to/OPP-115_v1_0.zip`. This revalidates the original requests and their source passages.
