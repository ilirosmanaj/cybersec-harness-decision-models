# What do the reported scores cost a reviewer at a chosen operating point?

This secondary analysis reuses the archived positive-choice scores and returned labels. It asks two questions the label-level comparison leaves open: are the reported scores calibrated probabilities, and which service is cheapest once the cost of inspecting an extra passage is stated explicitly. The unit is a jointly scored case in each cohort. [Analysis choices](DESIGN.md)

## Calibration of the positive-choice score

| Cohort | Method | Scored cases | AUC | Brier | ECE | Confidence ECE | Distinct scores | Returned label is a cutoff |
|---|---|---:|---:|---:|---:|---:|---:|---|
| PrivacyQA | OpenAI Decisions | 510 | 0.868 | 0.175 | 0.147 | 0.126 | 92 | yes |
| PrivacyQA | Microsoft Decision-1 | 510 | 0.905 | 0.128 | 0.091 | 0.083 | 461 | yes |
| PrivacyQA | TypeSafe Jev | 510 | 0.890 | 0.144 | 0.107 | 0.099 | 87 | no (3 cases overlap) |
| OPP-115 | OpenAI Decisions | 392 | 0.929 | 0.121 | 0.128 | 0.103 | 58 | yes |
| OPP-115 | Microsoft Decision-1 | 392 | 0.975 | 0.064 | 0.041 | 0.034 | 368 | yes |
| OPP-115 | TypeSafe Jev | 392 | 0.964 | 0.070 | 0.055 | 0.047 | 59 | yes |

Brier and ECE score the positive-class probability, which is the quantity a cutoff acts on. Confidence ECE instead scores the returned label's own probability and is reported only for comparison; the two differ because a service can rank evidence well while reporting a poorly scaled number. AUC is reproduced from the [ranking analysis](../score-analysis/RESULTS.md) so the two reports cannot drift.

## Reliability

Observed positive rate within each score decile, with the number of cases in parentheses.

### PrivacyQA

| Score decile | OpenAI Decisions | Microsoft Decision-1 | TypeSafe Jev |
|---|---:|---:|---:|
| 0.0–0.1 | 0.10 (116) | 0.10 (199) | 0.09 (151) |
| 0.1–0.2 | 0.10 (21) | 0.39 (23) | 0.18 (33) |
| 0.2–0.3 | 0.17 (23) | 0.31 (16) | 0.55 (20) |
| 0.3–0.4 | 0.14 (21) | 0.46 (13) | 0.37 (19) |
| 0.4–0.5 | 0.45 (22) | 0.54 (13) | 0.25 (16) |
| 0.5–0.6 | 0.35 (23) | 0.46 (13) | 0.36 (14) |
| 0.6–0.7 | 0.47 (19) | 0.40 (10) | 0.42 (19) |
| 0.7–0.8 | 0.45 (11) | 0.88 (17) | 0.41 (17) |
| 0.8–0.9 | 0.58 (19) | 0.74 (34) | 0.78 (27) |
| 0.9–1.0 | 0.81 (235) | 0.91 (172) | 0.89 (194) |

### OPP-115

| Score decile | OpenAI Decisions | Microsoft Decision-1 | TypeSafe Jev |
|---|---:|---:|---:|
| 0.0–0.1 | 0.05 (130) | 0.03 (151) | 0.05 (155) |
| 0.1–0.2 | 0.20 (5) | 0.00 (10) | 0.07 (15) |
| 0.2–0.3 | 0.14 (7) | 0.29 (17) | 0.17 (6) |
| 0.3–0.4 | 0.00 (8) | 0.20 (5) | 0.22 (9) |
| 0.4–0.5 | 0.14 (7) | 0.43 (7) | 0.50 (8) |
| 0.5–0.6 | 0.08 (12) | 0.44 (9) | 0.50 (6) |
| 0.6–0.7 | 0.20 (5) | 0.50 (2) | 0.43 (7) |
| 0.7–0.8 | 0.67 (3) | 0.58 (12) | 1.00 (2) |
| 0.8–0.9 | 0.60 (10) | 0.71 (7) | 0.73 (11) |
| 0.9–1.0 | 0.86 (205) | 0.96 (172) | 0.95 (173) |

## Expected cost at each service's default operating point

A missed reference positive costs 1. A false selection costs the stated ratio. Cells give the mean cost per case; the lowest in each row is bold. The always-negative rule is the `constant` arm, which never selects, so its cost is the cohort prevalence at every ratio. Always-positive selects every case and so misses nothing. Both are included because a service earns its place only where it beats them both.

### PrivacyQA

| FP:FN cost ratio | OpenAI Decisions | Microsoft Decision-1 | TypeSafe Jev | Claude Sonnet 5.5 | Always negative | Always positive |
|---:|---:|---:|---:|---:|---:|---:|
| 0.1 | 0.0773 | 0.0994 | 0.0916 | 0.2512 | 0.4980 | **0.0502** |
| 0.2 | **0.0937** | 0.1067 | 0.1027 | 0.2533 | 0.4980 | 0.1004 |
| 0.5 | 0.1431 | **0.1284** | 0.1363 | 0.2598 | 0.4980 | 0.2510 |
| 1 | 0.2255 | **0.1647** | 0.1922 | 0.2706 | 0.4980 | 0.5020 |
| 2 | 0.3902 | **0.2373** | 0.3039 | 0.2922 | 0.4980 | 1.0039 |
| 5 | 0.8843 | 0.4549 | 0.6392 | **0.3569** | 0.4980 | 2.5098 |
| 10 | 1.7078 | 0.8176 | 1.1980 | **0.4647** | 0.4980 | 5.0196 |
| 20 | 3.3549 | 1.5431 | 2.3157 | 0.6804 | **0.4980** | 10.0392 |
| 50 | 8.2961 | 3.7196 | 5.6686 | 1.3275 | **0.4980** | 25.0980 |
| 100 | 16.5314 | 7.3471 | 11.2569 | 2.4059 | **0.4980** | 50.1961 |

Cheapest method by cost-ratio band: Always positive from 0.1 to 0.178; OpenAI Decisions from 0.215 to 0.316; Microsoft Decision-1 from 0.383 to 2.61; Claude Sonnet 5.5 from 3.16 to 10; Always negative from 12.1 to 100.

### OPP-115

| FP:FN cost ratio | OpenAI Decisions | Microsoft Decision-1 | TypeSafe Jev | Claude Sonnet 5.5 | Always negative | Always positive |
|---:|---:|---:|---:|---:|---:|---:|
| 0.1 | **0.0380** | 0.0403 | 0.0457 | 0.0763 | 0.5000 | 0.0500 |
| 0.2 | 0.0505 | **0.0449** | 0.0505 | 0.0786 | 0.5000 | 0.1000 |
| 0.5 | 0.0880 | **0.0587** | 0.0651 | 0.0855 | 0.5000 | 0.2500 |
| 1 | 0.1505 | **0.0816** | 0.0893 | 0.0969 | 0.5000 | 0.5000 |
| 2 | 0.2755 | 0.1276 | 0.1378 | **0.1199** | 0.5000 | 1.0000 |
| 5 | 0.6505 | 0.2653 | 0.2832 | **0.1888** | 0.5000 | 2.5000 |
| 10 | 1.2755 | 0.4949 | 0.5255 | **0.3036** | 0.5000 | 5.0000 |
| 20 | 2.5255 | 0.9541 | 1.0102 | 0.5332 | **0.5000** | 10.0000 |
| 50 | 6.2755 | 2.3316 | 2.4643 | 1.2219 | **0.5000** | 25.0000 |
| 100 | 12.5255 | 4.6276 | 4.8878 | 2.3699 | **0.5000** | 50.0000 |

Cheapest method by cost-ratio band: OpenAI Decisions from 0.1 to 0.121; Microsoft Decision-1 from 0.147 to 1.47; Claude Sonnet 5.5 from 1.78 to 17.8; Always negative from 21.5 to 100.

## Default, cost-minimizing and transferred cutoffs

Each cell gives the expected cost per case at the service's default label, at the threshold that minimizes cost on this cohort, and at the cutoff fitted to a 10% false-selection budget on the PrivacyQA reference negatives. The cost-minimizing column selects its threshold on the same labels it is scored against, so it is an upper bound on achievable performance, not a deployable number. The transferred column is the honest one: its cutoff never saw the evaluating cohort's labels.

### PrivacyQA

| FP:FN cost ratio | OpenAI Decisions | Microsoft Decision-1 | TypeSafe Jev |
|---:|---:|---:|---:|
| 0.1 | 0.077 / 0.046 / 0.171 | 0.099 / 0.040 / 0.117 | 0.092 / 0.044 / 0.140 |
| 0.2 | 0.094 / 0.075 / 0.176 | 0.107 / 0.063 / 0.122 | 0.103 / 0.067 / 0.145 |
| 0.5 | 0.143 / 0.132 / 0.190 | 0.128 / 0.112 / 0.136 | 0.136 / 0.124 / 0.160 |
| 1 | 0.225 / 0.200 / 0.214 | 0.165 / 0.161 / 0.161 | 0.192 / 0.173 / 0.184 |
| 2 | 0.390 / 0.261 / 0.261 | 0.237 / 0.210 / 0.210 | 0.304 / 0.229 / 0.233 |
| 5 | 0.884 / 0.367 / 0.402 | 0.455 / 0.324 / 0.357 | 0.639 / 0.353 / 0.380 |
| 10 | 1.708 / 0.498 / 0.637 | 0.818 / 0.396 / 0.602 | 1.198 / 0.414 / 0.625 |
| 20 | 3.355 / 0.498 / 1.108 | 1.543 / 0.471 / 1.092 | 2.316 / 0.498 / 1.116 |
| 50 | 8.296 / 0.498 / 2.520 | 3.720 / 0.480 / 2.563 | 5.669 / 0.498 / 2.586 |
| 100 | 16.531 / 0.498 / 4.873 | 7.347 / 0.480 / 5.014 | 11.257 / 0.498 / 5.037 |

### OPP-115

| FP:FN cost ratio | OpenAI Decisions | Microsoft Decision-1 | TypeSafe Jev |
|---:|---:|---:|---:|
| 0.1 | 0.038 / 0.033 / 0.078 | 0.040 / 0.022 / 0.052 | 0.046 / 0.029 / 0.074 |
| 0.2 | 0.051 / 0.045 / 0.082 | 0.045 / 0.033 / 0.056 | 0.051 / 0.038 / 0.077 |
| 0.5 | 0.088 / 0.071 / 0.094 | 0.059 / 0.055 / 0.066 | 0.065 / 0.056 / 0.084 |
| 1 | 0.151 / 0.110 / 0.115 | 0.082 / 0.079 / 0.084 | 0.089 / 0.082 / 0.097 |
| 2 | 0.276 / 0.156 / 0.156 | 0.128 / 0.107 / 0.120 | 0.138 / 0.112 / 0.122 |
| 5 | 0.651 / 0.273 / 0.278 | 0.265 / 0.115 / 0.227 | 0.283 / 0.140 / 0.199 |
| 10 | 1.276 / 0.452 / 0.482 | 0.495 / 0.128 / 0.406 | 0.526 / 0.153 / 0.327 |
| 20 | 2.526 / 0.500 / 0.890 | 0.954 / 0.128 / 0.763 | 1.010 / 0.179 / 0.582 |
| 50 | 6.276 / 0.500 / 2.115 | 2.332 / 0.128 / 1.834 | 2.464 / 0.255 / 1.347 |
| 100 | 12.526 / 0.500 / 4.156 | 4.628 / 0.128 / 3.620 | 4.888 / 0.383 / 2.622 |

### Selection counts at the fixed cutoffs

These counts do not depend on the cost ratio. The transferred cutoff is a single number per service, so its selections are the same whatever a reviewer's costs turn out to be.

| Cohort | Method | Default found / false / missed | Transferred cutoff | Found / false / missed |
|---|---|---:|---:|---:|
| PrivacyQA | OpenAI Decisions | 223 / 84 / 31 | 0.98 | 169 / 24 / 85 |
| PrivacyQA | Microsoft Decision-1 | 207 / 37 / 47 | 0.7057850154599563 | 197 / 25 / 57 |
| PrivacyQA | TypeSafe Jev | 213 / 57 / 41 | 0.85 | 185 / 25 / 69 |
| OPP-115 | OpenAI Decisions | 186 / 49 / 10 | 0.98 | 167 / 16 / 29 |
| OPP-115 | Microsoft Decision-1 | 182 / 18 / 14 | 0.7057850154599563 | 177 / 14 / 19 |
| OPP-115 | TypeSafe Jev | 180 / 19 / 16 | 0.85 | 168 / 10 / 28 |

### Paired cost difference between the default and the transferred cutoff

Positive values mean the default operating point costs a reviewer more than the transferred cutoff. Intervals resample whole policies 10,000 times with both operating points held fixed.

| Cohort | Method | Ratio | Default minus transferred | 95% policy interval | Leave-one-policy-out range |
|---|---|---:|---:|---:|---:|
| PrivacyQA | OpenAI Decisions | 1 | +0.012 | [-0.033, +0.061] | [-0.002, +0.025] |
| PrivacyQA | OpenAI Decisions | 10 | +1.071 | [+0.726, +1.317] | [+0.993, +1.201] |
| PrivacyQA | Microsoft Decision-1 | 1 | +0.004 | [-0.017, +0.020] | [-0.003, +0.009] |
| PrivacyQA | Microsoft Decision-1 | 10 | +0.216 | [+0.107, +0.350] | [+0.182, +0.251] |
| PrivacyQA | TypeSafe Jev | 1 | +0.008 | [-0.019, +0.036] | [+0.000, +0.018] |
| PrivacyQA | TypeSafe Jev | 10 | +0.573 | [+0.428, +0.746] | [+0.538, +0.621] |
| OPP-115 | OpenAI Decisions | 1 | +0.036 | [+0.000, +0.074] | [+0.031, +0.045] |
| OPP-115 | OpenAI Decisions | 10 | +0.793 | [+0.541, +1.075] | [+0.758, +0.831] |
| OPP-115 | Microsoft Decision-1 | 1 | -0.003 | [-0.017, +0.013] | [-0.005, +0.000] |
| OPP-115 | Microsoft Decision-1 | 10 | +0.089 | [+0.005, +0.195] | [+0.064, +0.095] |
| OPP-115 | TypeSafe Jev | 1 | -0.008 | [-0.032, +0.019] | [-0.010, +0.000] |
| OPP-115 | TypeSafe Jev | 10 | +0.199 | [+0.062, +0.368] | [+0.174, +0.215] |

## Reweighted to the prevalence of the source pool

Both cohorts were drawn with equal numbers in each reference class. A reviewer meets the source prevalence instead. These costs reweight each service's class-specific error rates to that prevalence, so they describe a pool rather than the balanced sample. Point estimates only: the policy bootstrap describes the sampled cohort and does not carry a reweighting design effect.

| Cohort | Source prevalence | Method | ratio 0.5 | ratio 1 | ratio 5 | ratio 20 |
|---|---:|---|---:|---:|---:|---:|
| PrivacyQA | 2.10% | OpenAI Decisions | 0.1632 | 0.3238 | 1.6087 | 6.4271 |
| PrivacyQA | 2.10% | Microsoft Decision-1 | 0.0746 | 0.1454 | 0.7114 | 2.8337 |
| PrivacyQA | 2.10% | TypeSafe Jev | 0.1124 | 0.2214 | 1.0933 | 4.3629 |
| PrivacyQA | 2.10% | Claude Sonnet 5.5 | 0.0315 | 0.0526 | 0.2208 | 0.8518 |
| PrivacyQA | 2.10% | Always negative | 0.0210 | 0.0210 | 0.0210 | 0.0210 |
| OPP-115 | 5.61% | OpenAI Decisions | 0.1208 | 0.2388 | 1.1827 | 4.7222 |
| OPP-115 | 5.61% | Microsoft Decision-1 | 0.0474 | 0.0907 | 0.4374 | 1.7376 |
| OPP-115 | 5.61% | TypeSafe Jev | 0.0503 | 0.0961 | 0.4621 | 1.8345 |
| OPP-115 | 5.61% | Claude Sonnet 5.5 | 0.0300 | 0.0516 | 0.2250 | 0.8751 |
| OPP-115 | 5.61% | Always negative | 0.0561 | 0.0561 | 0.0561 | 0.0561 |

## Collection and coverage

| Cohort | Frozen cases | Jointly scored | Unscored by service | Responses outside the label set on the scored subset |
|---|---:|---:|---|---|
| PrivacyQA | 512 | 510 | Microsoft Decision-1 2 | Claude Sonnet 5.5 134 |
| OPP-115 | 392 | 392 | none | Claude Sonnet 5.5 63 |

Claude returned text labels without comparable scores, so it has no row in any score-based table and no transferred cutoff. It appears only at its default operating point, where a response outside the exact-label requirement counts as a non-selection. That accounting is what makes its cost competitive at high ratios: declining to answer is cheap when a false selection is expensive.

## What is prospective and what is not

Nothing in this report is prospective. It was specified after both cohorts' label-level and score-level results were known, and it reuses the same archived responses. The cost-minimizing thresholds are fitted and evaluated on the same labels. The transferred cutoffs were fitted without reference to the evaluating cohort's labels, but they were chosen after the OPP-115 outcomes were already known. Confidence intervals resample whole policies 10,000 times with the thresholds held at their point estimates; the bootstrap does not refit a threshold inside each resample, so the intervals describe sampling at a fixed operating point rather than the full procedure. The balanced cohorts do not estimate deployment prevalence, which is what the reweighted table and a future collection at natural prevalence address.

Reproduce from the project root with `uv run --with numpy python code/evidence_operating_points.py report /path/to/OPP-115_v1_0.zip`. This revalidates the original requests and their source passages and issues no new ones.
