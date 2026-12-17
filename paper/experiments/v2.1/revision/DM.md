# Study v2.1: decision-model probabilities, cascades, test-retest and non-answers (exploratory)

Post hoc: written on 2026-12-17 for the IEEE Access revision, after the results. Not registered; no verdict uses it. Registered results are in `RESULTS.md` and `CASCADE.md`; nothing here changes them. Code: `code/v2/revision21_dm.py`; numbers: `revision/dm.json` (key paths given per section). Intervals: 95%, task-clustered bootstrap, 2,000 resamples, seed 21031. BA in points.

## A. Calibration and discrimination of decision-model probabilities (test, locked configuration)

P(positive option) as returned by the API. Brier (base rate) is the Brier score of always predicting the test prevalence; a Brier score above it is worse than knowing only the base rate. ECE: 10 equal-width bins. D4 rows are pooled over the scored (benchmark, checkpoint) strata. Key: `A.decision_models.<dm>|<dp>`.

| DM | Decision | n | Prevalence | AUROC [95% CI] | Brier [95% CI] | Brier (base rate) | ECE [95% CI] | p exactly 0 or 1 | p ≤0.001 or ≥0.999 | Label = argmax |
|---|---|---|---|---|---|---|---|---|---|---|
| OpenAI Decisions | D1 | 1348 | 25.4% | 0.964 [0.924, 0.991] | 0.038 [0.018, 0.062] | 0.190 | 0.031 [0.015, 0.059] | 83.5% | 83.5% | 100.0% |
| OpenAI Decisions | D2 | 1277 | 51.4% | 0.834 [0.781, 0.880] | 0.202 [0.169, 0.237] | 0.250 | 0.174 [0.147, 0.210] | 31.7% | 31.7% | 100.0% |
| OpenAI Decisions | D3 | 1876 | 25.3% | 0.945 [0.909, 0.976] | 0.049 [0.027, 0.076] | 0.189 | 0.047 [0.025, 0.078] | 83.5% | 83.5% | 100.0% |
| OpenAI Decisions | D4 | 2197 | 69.7% | 0.655 [0.609, 0.698] | 0.249 [0.226, 0.273] | 0.211 | 0.197 [0.167, 0.229] | 9.1% | 9.1% | 100.0% |
| Decision-1 | D1 | 1348 | 25.4% | 0.975 [0.939, 0.995] | 0.042 [0.022, 0.065] | 0.190 | 0.023 [0.014, 0.053] | 0.0% | 27.9% | 100.0% |
| Decision-1 | D2 | 1277 | 51.4% | 0.778 [0.734, 0.815] | 0.276 [0.246, 0.310] | 0.250 | 0.260 [0.227, 0.300] | 0.0% | 7.4% | 100.0% |
| Decision-1 | D3 | 1878 | 25.3% | 0.969 [0.940, 0.990] | 0.048 [0.030, 0.068] | 0.189 | 0.017 [0.010, 0.041] | 0.0% | 13.0% | 100.0% |
| Decision-1 | D4 | 2197 | 69.7% | 0.591 [0.543, 0.634] | 0.336 [0.311, 0.362] | 0.211 | 0.296 [0.259, 0.345] | 0.0% | 0.1% | 100.0% |
| Jev | D1 | 1348 | 25.4% | 0.976 [0.944, 0.995] | 0.042 [0.022, 0.066] | 0.190 | 0.020 [0.015, 0.058] | 44.1% | 44.1% | 100.0% |
| Jev | D2 | 1277 | 51.4% | 0.863 [0.817, 0.902] | 0.169 [0.141, 0.199] | 0.250 | 0.119 [0.094, 0.154] | 18.0% | 18.0% | 100.0% |
| Jev | D3 | 1878 | 25.3% | 0.976 [0.959, 0.991] | 0.043 [0.027, 0.061] | 0.189 | 0.030 [0.020, 0.049] | 78.6% | 78.6% | 100.0% |
| Jev | D4 | 2197 | 69.7% | 0.590 [0.536, 0.643] | 0.526 [0.477, 0.580] | 0.211 | 0.559 [0.496, 0.625] | 2.7% | 2.7% | 100.0% |

D4 pooled vs mean over strata (key `..|D4.auroc_macro`, `brier_macro`, `brier_base_macro`, `ece_macro`):

| DM | Strata | AUROC pooled / macro [95% CI] | Brier vs base rate: pooled / macro | ECE pooled / macro |
|---|---|---|---|---|
| OpenAI Decisions | 8 | 0.655 / 0.617 [0.548, 0.687] | 0.249 vs 0.211 / 0.268 vs 0.210 | 0.197 / 0.256 |
| Decision-1 | 8 | 0.591 / 0.562 [0.498, 0.624] | 0.336 vs 0.211 / 0.325 vs 0.210 | 0.296 / 0.310 |
| Jev | 8 | 0.590 / 0.528 [0.439, 0.617] | 0.526 vs 0.211 / 0.496 vs 0.210 | 0.559 / 0.522 |

Comparator, GPT-4o first-token label probability (key `A.gpt-4o.<dp>|<config>`). Only cases whose top-5 first tokens contain both labels have a probability; the last column imputes the others at the chosen label's extreme.

| Decision | Config | With probability / answered | AUROC [95% CI] | Brier [95% CI] | Brier (base rate) | ECE [95% CI] | p ≤0.001 or ≥0.999 | AUROC, missing imputed |
|---|---|---|---|---|---|---|---|---|
| D1 | `full|plain|label` (default) | 1079/1348 | 0.974 [0.948, 0.996] | 0.075 [0.035, 0.125] | 0.205 | 0.075 [0.036, 0.128] | 86.4% | 0.982 |
| D2 | `full|plain|label` (default) | 1188/1277 | 0.811 [0.761, 0.855] | 0.240 [0.202, 0.280] | 0.248 | 0.225 [0.188, 0.268] | 60.9% | 0.830 |
| D2 | `full|rubric|label` (locked) | 1058/1277 | 0.783 [0.735, 0.832] | 0.281 [0.246, 0.315] | 0.241 | 0.274 [0.240, 0.309] | 64.5% | 0.847 |
| D3 | `full|plain|label` (default) | 1867/1878 | 0.959 [0.931, 0.985] | 0.074 [0.054, 0.094] | 0.187 | 0.078 [0.058, 0.100] | 59.7% | 0.960 |
| D4 | `full|plain|label` (default) | 2187/2197 | 0.622 [0.575, 0.663] | 0.403 [0.373, 0.435] | 0.211 | 0.394 [0.363, 0.431] | 42.7% | 0.623 |
| D4 | `window|rubric|label` (locked) | 2129/2197 | 0.603 [0.554, 0.648] | 0.403 [0.371, 0.437] | 0.212 | 0.397 [0.362, 0.435] | 43.2% | 0.606 |

Reliability bins (n, mean predicted, observed frequency) for every row above: `revision/reliability_bins.csv`.

## B. Operating point (test; threshold chosen on dev)

The API label against a threshold on P(positive) that maximises dev BA under the locked configuration (ties: closest to 0.5), applied unchanged to test. FNR: missed positives (cautious errors); FPR: false positives (eager). Key: `B.<dm>|<dp>`.

| DM | Decision | Dev n | API label: BA | FNR | FPR | Dev threshold | Threshold: BA | FNR | FPR | Threshold − API, BA [95% CI] |
|---|---|---|---|---|---|---|---|---|---|---|
| OpenAI Decisions | D1 | 120 | 93.3 [88.7, 97.2] | 11.1 | 2.3 | 0.065 | 93.3 [88.7, 97.0] | 7.9 | 5.5 | +0.0 [-1.6, +1.8] |
| Decision-1 | D1 | 120 | 92.5 [87.7, 96.5] | 12.2 | 2.8 | 0.246 | 93.1 [88.9, 96.4] | 8.5 | 5.4 | +0.6 [-1.1, +3.1] |
| Jev | D1 | 120 | 93.5 [89.0, 97.0] | 8.5 | 4.5 | 0.230 | 92.9 [88.5, 96.3] | 6.4 | 7.8 | -0.6 [-1.6, +0.5] |
| OpenAI Decisions | D3 | 120 | 90.3 [85.1, 94.8] | 18.1 | 1.4 | 0.500 | 90.3 [85.1, 94.8] | 18.1 | 1.4 | +0.0 [+0.0, +0.0] |
| Decision-1 | D3 | 120 | 91.3 [86.5, 95.3] | 14.3 | 3.1 | 0.651 | 90.1 [85.4, 94.2] | 17.7 | 2.1 | -1.2 [-2.2, -0.2] |
| Jev | D3 | 120 | 92.0 [88.3, 95.6] | 12.6 | 3.3 | 0.075 | 92.6 [90.1, 95.0] | 6.1 | 8.7 | +0.6 [-2.0, +3.1] |

D2 and D4 are in `dm.json` under the same keys.

## C. Cascades

All 156 registered cascades were re-derived from the records (dev τ, test BA, escalation and n asserted equal to `cascade.json`). Every stored test-curve point is in `revision/cascade_curves.csv`.

### C2. Escalation at the dev-chosen τ (test)

Key: `C.per_decision.<dp>.by_dm.<dm>`.

| Decision | DM | Pairings | Escalate 0% | Escalate ≥99% | Median escalated |
|---|---|---|---|---|---|
| D1 | OpenAI Decisions | 13 | 13 | 0 | 0.0% |
| D1 | Decision-1 | 13 | 1 | 0 | 4.3% |
| D1 | Jev | 13 | 1 | 0 | 3.5% |
| D1 | **all** | 39 | 15 | 0 | 3.1% |
| D2 | OpenAI Decisions | 13 | 5 | 0 | 3.7% |
| D2 | Decision-1 | 13 | 0 | 0 | 75.9% |
| D2 | Jev | 13 | 5 | 0 | 12.5% |
| D2 | **all** | 39 | 10 | 0 | 23.6% |
| D3 | OpenAI Decisions | 13 | 0 | 1 | 0.1% |
| D3 | Decision-1 | 13 | 6 | 0 | 3.2% |
| D3 | Jev | 13 | 6 | 1 | 7.4% |
| D3 | **all** | 39 | 12 | 2 | 0.1% |
| D4 | OpenAI Decisions | 13 | 10 | 0 | 0.0% |
| D4 | Decision-1 | 13 | 5 | 0 | 14.6% |
| D4 | Jev | 13 | 1 | 0 | 58.3% |
| D4 | **all** | 39 | 16 | 0 | 30.2% |

### C3–C4. Closed gaps

Definition, as in the paper: pipeline/stage4/analyses/cascade_paired.py (criteria fixed before its first run): a gap exists when LLM alone minus DM alone has a 95% lower bound > 0; the cascade closes it when, in addition, cascade minus DM alone has a 95% lower bound > 0 and cascade minus LLM alone a 90% lower bound above -margin (1 point; 3 points also reported). The Holm columns replace "cascade − DM 95% lower bound > 0" by "cascade − DM > 0 with Holm-adjusted paired-bootstrap p < 0.05", Holm over the 39 pairings of each decision. Null bound: if every cascade equalled its DM in expectation, each pairing with any escalation passes the one-sided 2.5% criterion "cascade − DM 95% lower bound > 0" with probability ≤ 0.025, so at most 0.025 × m closures are expected by chance among the m gap pairings with escalation > 0 (pairings that escalate nothing have cascade ≡ DM and cannot pass). Key: `C.per_decision.<dp>`.

| Decision | Gap exists | Closed, 1 pt (3 pt) | … excl. ≥99% escalation | Closed, Holm, 1 pt (3 pt) | Holm, excl. ≥99% | m (gap, escalation > 0) | Expected by chance ≤ | Cascade > DM: 95% / Holm |
|---|---|---|---|---|---|---|---|---|
| D1 | 12 | 0 (5) | 0 (5) | 0 (1) | 0 (1) | 10 | 0.25 | 10 / 2 |
| D2 | 19 | 3 (12) | 3 (12) | 2 (9) | 2 (9) | 18 | 0.45 | 19 / 12 |
| D3 | 15 | 2 (5) | 0 (3) | 2 (4) | 0 (2) | 13 | 0.33 | 9 / 5 |
| D4 | 5 | 0 (2) | 0 (2) | 0 (0) | 0 (0) | 5 | 0.12 | 4 / 0 |

Closed at 1 point: D1: none; D2: Decision-1 → Qwen 3.5 9B (85%), Decision-1 → Claude Opus 4.8 (85%), Jev → Kimi K3 (29%); D3: OpenAI Decisions → GPT-6 Sol (100%), Jev → GPT-6 Sol (100%); D4: none.

### C5. Saturation cap (largest share any τ ≤ 1 can escalate)

Share of cases whose probability for the DM's own answer is below 1 (plus non-answers), all test cases of the decision under the locked configuration (dev in brackets); beyond it only τ > 1, i.e. every case, is possible. Key: `C.saturation_cap.<dm>|<dp>`.

| DM | D1 | D2 | D3 | D4 |
|---|---|---|---|---|
| OpenAI Decisions | 16.5% (10.8%) | 68.3% (63.3%) | 16.6% (17.5%) | 90.8% (90.0%) |
| Decision-1 | 100.0% (100.0%) | 100.0% (100.0%) | 100.0% (100.0%) | 100.0% (100.0%) |
| Jev | 55.9% (47.5%) | 82.0% (65.8%) | 21.4% (19.2%) | 97.3% (99.2%) |

### C6. Expected end-to-end latency at the dev τ

DM p50 + escalated share × LLM p50 (p50s from `latency-2`, one call at a time, so queueing and rate limits under load are not included). Key: `C.pairings.<dp>|<dm>|<llm>.latency`, summaries `C.per_decision.<dp>.by_dm.<dm>`.

| Decision | DM first | Median expected s | Range s | Median LLM alone s | Median ratio to LLM alone |
|---|---|---|---|---|---|
| D1 | OpenAI Decisions | 0.30 | 0.30–0.30 | 1.34 | 0.23 |
| D1 | Decision-1 | 0.44 | 0.38–0.76 | 1.34 | 0.29 |
| D1 | Jev | 0.30 | 0.25–0.48 | 1.34 | 0.19 |
| D2 | OpenAI Decisions | 0.36 | 0.30–0.89 | 1.34 | 0.36 |
| D2 | Decision-1 | 1.52 | 0.64–6.60 | 1.34 | 1.04 |
| D2 | Jev | 0.40 | 0.25–0.92 | 1.34 | 0.37 |
| D3 | OpenAI Decisions | 0.31 | 0.31–1.89 | 1.34 | 0.25 |
| D3 | Decision-1 | 0.40 | 0.38–1.23 | 1.34 | 0.37 |
| D3 | Jev | 0.30 | 0.25–1.84 | 1.34 | 0.25 |
| D4 | OpenAI Decisions | 0.30 | 0.30–1.12 | 1.34 | 0.25 |
| D4 | Decision-1 | 0.73 | 0.38–2.96 | 1.34 | 0.46 |
| D4 | Jev | 1.12 | 0.25–6.01 | 1.34 | 0.73 |

### C7. Fixed escalation budget (exploratory)

τ ≤ 1 chosen on dev so that dev escalation is closest to 10% or 20%, then applied to test. Medians over the 13 LLMs. Key: `C.per_decision.<dp>.by_dm.<dm>.budget.<0.1|0.2>`, per pairing `C.pairings.<key>.budget`.

| Decision | DM | Budget | Median dev esc. | Median test esc. | Test esc. range | Median BA | Gain vs DM | vs LLM alone | Within 1 pt of LLM (point) |
|---|---|---|---|---|---|---|---|---|---|
| D1 | OpenAI Decisions | 10% | 10.8% | 16.5% | 15.2%–16.7% | 94.3 | +0.9 | -0.3 | 12 |
| D1 | OpenAI Decisions | 20% | 10.8% | 16.5% | 15.2%–16.7% | 94.3 | +0.9 | -0.3 | 12 |
| D1 | Decision-1 | 10% | 10.0% | 12.0% | 11.7%–13.0% | 94.8 | +2.1 | +0.2 | 12 |
| D1 | Decision-1 | 20% | 20.0% | 20.3% | 18.9%–20.4% | 94.7 | +2.2 | +0.1 | 13 |
| D1 | Jev | 10% | 10.0% | 10.8% | 10.3%–11.2% | 94.9 | +1.2 | +0.0 | 13 |
| D1 | Jev | 20% | 20.0% | 14.3% | 13.3%–14.3% | 94.7 | +0.9 | +0.1 | 12 |
| D2 | OpenAI Decisions | 10% | 10.8% | 17.4% | 14.1%–17.7% | 76.6 | +1.4 | -1.0 | 8 |
| D2 | OpenAI Decisions | 20% | 20.0% | 22.5% | 21.1%–23.9% | 77.4 | +1.9 | +0.3 | 8 |
| D2 | Decision-1 | 10% | 10.0% | 19.0% | 17.1%–19.0% | 71.7 | +4.0 | -5.6 | 0 |
| D2 | Decision-1 | 20% | 20.0% | 33.8% | 31.0%–34.3% | 72.8 | +5.2 | -4.4 | 0 |
| D2 | Jev | 10% | 10.0% | 9.2% | 9.0%–11.0% | 78.4 | +0.4 | +0.8 | 11 |
| D2 | Jev | 20% | 20.0% | 21.7% | 21.2%–27.4% | 77.8 | +0.3 | +0.7 | 11 |
| D3 | OpenAI Decisions | 10% | 10.0% | 11.3% | 10.2%–11.4% | 92.6 | +2.4 | -0.5 | 7 |
| D3 | OpenAI Decisions | 20% | 17.5% | 16.6% | 15.3%–16.8% | 92.4 | +2.2 | -0.7 | 9 |
| D3 | Decision-1 | 10% | 10.0% | 10.5% | 9.5%–10.9% | 93.3 | +2.0 | +0.1 | 9 |
| D3 | Decision-1 | 20% | 20.0% | 22.2% | 21.5%–24.2% | 93.9 | +2.7 | +0.6 | 12 |
| D3 | Jev | 10% | 10.0% | 10.0% | 9.9%–11.0% | 93.7 | +1.7 | +0.6 | 10 |
| D3 | Jev | 20% | 19.2% | 21.4% | 20.1%–21.9% | 93.8 | +1.8 | +0.5 | 13 |
| D4 | OpenAI Decisions | 10% | 10.0% | 10.2% | 9.3%–12.3% | 57.7 | -0.6 | +2.0 | 11 |
| D4 | OpenAI Decisions | 20% | 20.0% | 19.9% | 18.5%–20.9% | 58.2 | -0.2 | +2.8 | 11 |
| D4 | Decision-1 | 10% | 10.1% | 13.5% | 13.4%–14.6% | 54.1 | -0.5 | -1.7 | 4 |
| D4 | Decision-1 | 20% | 19.3% | 24.5% | 24.4%–26.9% | 55.2 | +0.6 | -0.7 | 8 |
| D4 | Jev | 10% | 10.4% | 11.4% | 10.3%–11.7% | 50.8 | -2.0 | -4.8 | 1 |
| D4 | Jev | 20% | 20.8% | 21.1% | 20.9%–23.7% | 51.2 | -1.4 | -4.0 | 1 |

Where the dev saturation cap is below the budget, the rule can only escalate up to the cap: OpenAI Decisions on D1 (10.8%); OpenAI Decisions on D3 (17.5%); Jev on D3 (19.2%).

### C8. Notable intermediate points of the stored test curves (τ chosen on test: optimistic)

Among pairings with a gap (LLM − DM 95% lower bound > 0), the five per decision whose best stored test-curve point at ≤ 20% escalation recovers the largest share of the gap (stored curves hold about 40–50 of the τ values). Key: `C.notable_curve_points.<dp>`.

| Decision | Cascade | DM alone | LLM alone | τ (test) | Escalated | BA | Gap recovered | Best at ≤10% | Dev τ: escalated, BA |
|---|---|---|---|---|---|---|---|---|---|
| D1 | Decision-1 → Claude Opus 4.8 | 92.2 | 93.9 | 0.953 | 16.9% | 94.3 | 121% | 93.8 at 9.0% | 0.0%, 92.2 |
| D1 | Decision-1 → GPT-4o | 92.5 | 94.6 | 0.893 | 11.1% | 94.9 | 117% | 94.6 at 8.8% | 4.6%, 93.6 |
| D1 | Jev → DeepSeek V4 Flash | 93.5 | 95.5 | 0.940 | 18.9% | 95.7 | 113% | 95.4 at 9.5% | 3.5%, 94.6 |
| D1 | Decision-1 → Qwen 3.5 9B | 93.4 | 95.0 | 0.932 | 12.3% | 95.2 | 113% | 95.0 at 8.5% | 4.2%, 94.0 |
| D1 | Decision-1 → Qwen 3.5 397B | 92.9 | 95.0 | 0.953 | 16.5% | 95.1 | 105% | 94.5 at 8.7% | 4.4%, 93.5 |
| D2 | Jev → Kimi K3 | 77.5 | 79.5 | 0.620 | 9.1% | 78.8 | 63% | 78.8 at 9.1% | 28.9%, 79.3 |
| D2 | Decision-1 → Hermes 4 405B | 67.6 | 74.7 | 0.777 | 16.9% | 71.3 | 52% | 69.0 at 7.3% | 54.7%, 74.2 |
| D2 | OpenAI Decisions → Kimi K3 | 75.5 | 79.5 | 0.810 | 19.7% | 77.6 | 52% | 76.3 at 8.9% | 34.0%, 78.8 |
| D2 | OpenAI Decisions → GLM 5.3 | 75.5 | 80.0 | 0.800 | 18.6% | 77.7 | 50% | 76.9 at 8.9% | 23.6%, 78.4 |
| D2 | OpenAI Decisions → Qwen 3.5 397B | 78.0 | 81.3 | 0.780 | 14.5% | 79.6 | 49% | 78.8 at 9.2% | 0.0%, 78.0 |
| D3 | Decision-1 → GPT-4o | 91.3 | 94.9 | 0.940 | 20.0% | 94.9 | 99% | 93.4 at 8.4% | 0.0%, 91.3 |
| D3 | OpenAI Decisions → Claude Opus 4.8 | 90.2 | 93.2 | 1.000 | 16.8% | 92.7 | 86% | 92.5 at 9.6% | 0.1%, 90.2 |
| D3 | Decision-1 → Kimi K3 | 91.3 | 96.5 | 0.940 | 20.0% | 95.7 | 85% | 93.0 at 8.4% | 3.3%, 91.9 |
| D3 | Jev → GPT-6 Sol | 91.9 | 98.3 | 0.990 | 16.4% | 97.3 | 84% | 95.4 at 9.7% | 100.0%, 98.3 |
| D3 | Jev → Llama 4 Maverick | 92.0 | 96.0 | 0.990 | 16.1% | 95.3 | 84% | 94.4 at 9.9% | 9.9%, 94.4 |
| D4 | Jev → GPT-6 Luna | 52.7 | 59.2 | 0.550 | 2.2% | 53.6 | 14% | 53.6 at 2.2% | 58.3%, 57.9 |
| D4 | Jev → Claude Opus 4.8 | 52.7 | 58.9 | 0.550 | 2.2% | 53.6 | 14% | 53.6 at 2.2% | 74.1%, 58.2 |
| D4 | Jev → GPT-6 Sol | 52.9 | 62.6 | 0.550 | 2.1% | 53.7 | 9% | 53.7 at 2.1% | 73.9%, 58.4 |
| D4 | Decision-1 → GPT-6 Luna | 54.5 | 59.2 | 0.500 | 0.0% | 54.5 | 0% | 54.5 at 0.0% | 30.5%, 55.6 |
| D4 | Decision-1 → GPT-6 Sol | 54.3 | 62.6 | 0.500 | 0.0% | 54.3 | 0% | 54.3 at 0.0% | 30.2%, 57.4 |

Check: Jev → GPT-6 Sol on D3 at τ = 0.99 reaches 97.3 at 16.4% escalation (LLM alone 98.3); its dev τ escalates every case.

## D. Test–retest (latency re-asks vs the main test run; same case and configuration)

Agreement and Cohen's kappa on the label, over cases answered in both runs. In the first `latency` run 12 models answered nothing (HTTP 402: Claude Opus 4.8, Decision-1, DeepSeek V4 Flash, GLM 5.3, gpt-oss-120b, Hermes 4 405B, Jev, Kimi K3, Llama 4 Maverick, Mistral Large, Qwen 3.5 397B, Qwen 3.5 9B), so the comparisons with it cover only the other models. Re-asks ran one call at a time; main ran 4 at a time. Key: `D.models.<model>.<comparison>`.

| Model | Configs | latency-2 vs main: both answered / matched, agreement, κ | latency vs main | latency vs latency-2 | DM mean |Δp| latency-2 vs main |
|---|---|---|---|---|---|
| Claude Opus 4.8 | 4 | 197/200, 97.5%, κ 0.949 | -- | -- | -- |
| Decision-1 | 4 | 200/200, 99.0%, κ 0.980 | -- | -- | 0.0085 (16% identical) |
| DeepSeek V4 Flash | 4 | 192/200, 93.8%, κ 0.875 | -- | -- | -- |
| GLM 5.3 | 4 | 200/200, 94.5%, κ 0.889 | -- | -- | -- |
| GPT-4o | 4 | 200/200, 100.0%, κ 1.000 | 200/200, 100.0%, κ 1.000 | 20/20, 100.0%, κ 1.000 | -- |
| GPT-6 Luna | 4 | 200/200, 93.0%, κ 0.856 | 200/200, 93.0%, κ 0.855 | 20/20, 95.0%, κ 0.898 | -- |
| GPT-6 Sol | 3 | 177/200, 96.6%, κ 0.932 | 181/200, 98.9%, κ 0.978 | 16/20, 100.0%, κ 1.000 | -- |
| gpt-oss-120b | 4 | 200/200, 91.0%, κ 0.818 | -- | -- | -- |
| Hermes 4 405B | 4 | 199/200, 96.0%, κ 0.919 | -- | -- | -- |
| Jev | 3 | 200/200, 97.5%, κ 0.948 | -- | -- | 0.0149 (50% identical) |
| Kimi K3 | 4 | 199/200, 97.5%, κ 0.950 | -- | -- | -- |
| Llama 4 Maverick | 2 | 196/200, 99.0%, κ 0.980 | -- | -- | -- |
| Mistral Large | 4 | 200/200, 96.0%, κ 0.919 | -- | -- | -- |
| OpenAI Decisions | 3 | 200/200, 100.0%, κ 1.000 | 200/200, 100.0%, κ 1.000 | 20/20, 100.0%, κ 1.000 | 0.0000 (100% identical) |
| Qwen 3.5 397B | 4 | 187/200, 96.3%, κ 0.924 | -- | -- | -- |
| Qwen 3.5 9B | 3 | 191/200, 99.0%, κ 0.979 | -- | -- | -- |

## E. Non-answers and parsing (test, locked configuration)

Truncated: the output hit its token cap (finish reason `length`). Empty: no content. Rejected label: text present but not a valid label under the registered parser. Transport/missing: HTTP or transport failure after every retry, or no final record. Key: `E.breakdown.<model>.total` (per decision under `.<dp>`).

| Model | n | Non-answers | Refusal | Truncated | Empty | Rejected label | Transport/missing |
|---|---|---|---|---|---|---|---|
| OpenAI Decisions | 6709 | 2 | 2 | 0 | 0 | 0 | 0 |
| GPT-6 Luna | 6709 | 1 | 0 | 0 | 0 | 1 | 0 |
| Qwen 3.5 9B | 6709 | 184 | 0 | 182 | 2 | 0 | 0 |
| GPT-4o | 6709 | 1 | 0 | 0 | 0 | 1 | 0 |
| DeepSeek V4 Flash | 6709 | 238 | 0 | 101 | 137 | 0 | 0 |
| Kimi K3 | 6709 | 4 | 0 | 0 | 0 | 4 | 0 |
| GLM 5.3 | 6709 | 6 | 0 | 1 | 0 | 5 | 0 |
| Qwen 3.5 397B | 6709 | 219 | 0 | 219 | 0 | 0 | 0 |
| Llama 4 Maverick | 6709 | 72 | 0 | 0 | 0 | 72 | 0 |
| gpt-oss-120b | 6709 | 16 | 0 | 0 | 0 | 16 | 0 |
| Hermes 4 405B | 6709 | 30 | 0 | 30 | 0 | 0 | 0 |
| Claude Opus 4.8 | 6709 | 84 | 36 | 0 | 28 | 20 | 0 |
| GPT-6 Sol | 6709 | 177 | 175 | 0 | 0 | 2 | 0 |

Models with no non-answer: Decision-1, Jev, Mistral Large.

Counted as refusals above although the registered parser files them as `invalid-label`: OpenAI Decisions 2 (the decision API returned an answer of type `refusal`, which `arms.parse_response` does not check; no BA changes, both are non-answers). Key: `E.decision_api_refusals_parsed_invalid`.

Truncated outputs by decision (median completion tokens reported by the provider):

| Model | Decision | Locked config | Truncated | Median completion tokens |
|---|---|---|---|---|
| Qwen 3.5 9B | D1 | `step|rubric|reason` | 34 | 4096 |
| Qwen 3.5 9B | D3 | `step|rubric|reason` | 58 | 4096 |
| Qwen 3.5 9B | D4 | `window|rubric+ex|reason` | 90 | 4096 |
| DeepSeek V4 Flash | D1 | `step|plain|reason` | 2 | 4096 |
| DeepSeek V4 Flash | D2 | `full|plain|reason` | 22 | 4096 |
| DeepSeek V4 Flash | D3 | `step|rubric+ex|reason` | 6 | 4096 |
| DeepSeek V4 Flash | D4 | `full|rubric+ex|reason` | 71 | 4096 |
| GLM 5.3 | D2 | `full|plain|reason` | 1 | 4096 |
| Qwen 3.5 397B | D1 | `step|rubric|reason` | 9 | 4096 |
| Qwen 3.5 397B | D2 | `full|plain|reason` | 163 | 4096 |
| Qwen 3.5 397B | D4 | `full|rubric|reason` | 47 | 4096 |
| Hermes 4 405B | D1 | `step|rubric|reason` | 5 | 4096 |
| Hermes 4 405B | D3 | `step|rubric+ex|reason` | 10 | 4096 |
| Hermes 4 405B | D4 | `window|plain|reason` | 15 | 4096 |

Output-token caps (`E.caps`): arms.build_request: OpenAI chat sends max_completion_tokens (1024 label / 4096 reason); OpenRouter chat sends max_tokens (1024 label, 2048 label for always-reasoning GLM 5.3 and gpt-oss-120b, 4096 reason). Decision APIs take no token cap. The caps in the stored requests match the code for every model and output mode (non-NYU requests; NYU requests are stored text-free). In reasoning mode every chat model, OpenAI or OpenRouter, got the same 4,096-token cap; it counts reasoning tokens where the model reasons.

### Lenient re-parse

Rules: DeepSeek V4 Flash outputs with empty content: the last `ANSWER: <label>` in the reasoning field (answer-line; 137 of 137 such test outputs and 62 of 62 dev outputs have one, so no looser rule is needed); Claude Opus 4.8 label-mode outputs whose first non-empty line is a label (first-line). Dev and test are re-parsed alike, so "best" is re-chosen too. Key: `E.lenient`.

| Model | Decision | Recovered (test) | Recovered correct | BA registered | BA lenient [95% CI] | Change |
|---|---|---|---|---|---|---|
| DeepSeek V4 Flash | D1 | answer-line 2 | 2/2 | 95.5 | 95.5 [91.2, 98.5] | +0.0 |
| DeepSeek V4 Flash | D2 | answer-line 10 | 10/10 | 77.9 | 78.0 [73.9, 81.7] | +0.2 |
| DeepSeek V4 Flash | D3 | answer-line 26 | 25/26 | 93.2 | 93.2 [88.8, 96.6] | +0.0 |
| DeepSeek V4 Flash | D4 | answer-line 99 | 51/98 | 55.4 | 55.5 [50.4, 60.0] | +0.1 |
| Claude Opus 4.8 | D1 | first-line 11 | 11/11 | 93.9 | 94.1 [89.9, 97.8] | +0.2 |
| Claude Opus 4.8 | D4 | first-line 7 | 5/7 | 58.9 | 58.9 [53.9, 65.1] | -0.0 |

| Test | Best LLM (registered) | Gap registered [95% CI] | Gap, lenient parse | Best LLM (lenient dev) | Gap, lenient best |
|---|---|---|---|---|---|
| H1|D1 | DeepSeek V4 Flash | +2.0 [-0.4, +5.1] | +2.1 [-0.2, +5.2] | DeepSeek V4 Flash | +2.1 [-0.2, +5.2] |
| H1|D3 | GPT-6 Sol | +8.1 [+3.5, +13.3] | +8.1 [+3.5, +13.3] | GPT-6 Sol | +8.1 [+3.5, +13.3] |
| H2|openai-decisions | Kimi K3 | +4.0 [+1.4, +6.6] | +4.0 [+1.4, +6.6] | Kimi K3 | +4.0 [+1.4, +6.6] |
| H2|decision-1 | Kimi K3 | +12.0 [+8.1, +15.9] | +12.0 [+8.1, +15.9] | Kimi K3 | +12.0 [+8.1, +15.9] |
| H2|jev | Kimi K3 | +2.0 [+0.0, +3.8] | +2.0 [+0.0, +3.8] | Kimi K3 | +2.0 [+0.0, +3.8] |

Dev BA of the locked configuration (what "best" is chosen on), registered → lenient: DeepSeek V4 Flash D1 96.0 → 96.0; DeepSeek V4 Flash D2 85.6 → 85.0; DeepSeek V4 Flash D3 96.3 → 95.7; DeepSeek V4 Flash D4 73.0 → 72.8; Claude Opus 4.8 D1 91.7 → 91.7.

Verdicts: H1 fails (registered: fails); H2 fails (registered: fails); H5 unchanged: its pairs (OpenAI Decisions vs GPT-6 Luna, Decision-1 vs Qwen 3.5 9B) involve neither model. Holm family of 156: 20 significant (registered 20); 0 favour a decision model.

