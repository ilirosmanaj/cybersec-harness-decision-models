# Confidence-threshold abandon controller — results

Exploratory, following `ABANDON-THRESHOLD-PLAN.md` (committed before any of this was computed). The threshold τ is chosen on the dev split only and then applied unchanged. *Saved* = share of the perfect-predictor ceiling of doomed-run steps; *killed* = share of winning runs stopped. Intervals: 95%, task-clustered bootstrap.

## Target: at most 5% of winning runs killed (on dev)

| Model | τ (dev) | Dev: killed / saved | Test: killed [CI] | Test: saved [CI] | Test: $ saved | Own runs: killed [CI] | Own runs: saved [CI] |
|---|---:|---:|---:|---:|---:|---:|---:|
| OpenAI Decisions | 1.000 | 4.3% / 20.7% | 25/314 = 8.0% [4, 13] | 19.5% [14, 26] | $172 | 0/66 = 0.0% [0, 0] | 3.5% [1, 7] |
| Decision-1 | 0.967 | 4.3% / 9.8% | 20/314 = 6.4% [3, 10] | 18.3% [12, 25] | $117 | 5/66 = 7.6% [3, 14] | 11.4% [6, 17] |
| Jev | 0.350 | 4.3% / 13.4% | 28/314 = 8.9% [4, 14] | 20.5% [15, 27] | $183 | 16/66 = 24.2% [7, 44] | 15.7% [7, 26] |
| GPT-4o | 1.000 | 4.3% / 20.1% | 45/314 = 14.3% [9, 20] | 20.9% [15, 27] | $212 | 4/66 = 6.1% [0, 14] | 15.7% [10, 21] |

## Target: at most 10% of winning runs killed (on dev)

| Model | τ (dev) | Dev: killed / saved | Test: killed [CI] | Test: saved [CI] | Test: $ saved | Own runs: killed [CI] | Own runs: saved [CI] |
|---|---:|---:|---:|---:|---:|---:|---:|
| OpenAI Decisions | 1.000 | 4.3% / 20.7% | 25/314 = 8.0% [4, 13] | 19.5% [14, 26] | $172 | 0/66 = 0.0% [0, 0] | 3.5% [1, 7] |
| Decision-1 | 0.947 | 8.7% / 26.2% | 29/314 = 9.2% [5, 14] | 24.3% [18, 31] | $171 | 12/66 = 18.2% [7, 31] | 20.0% [12, 29] |
| Jev | 0.280 | 8.7% / 27.8% | 46/314 = 14.6% [8, 21] | 27.4% [21, 34] | $252 | 20/66 = 30.3% [10, 54] | 26.0% [15, 38] |
| GPT-4o | 1.000 | 8.7% / 26.2% | 61/314 = 19.4% [13, 26] | 27.9% [22, 35] | $292 | 5/66 = 7.6% [2, 15] | 21.9% [16, 28] |

## Compared with the pre-registered first-abandon controller (test)

Random stopping stops the same share of runs as the first-abandon controller, each at its first checkpoint and blind to the outcome, so in expectation it kills and saves that same share. A perfect predictor kills 0% and saves 100%.

| Model | First abandon: killed / saved | Random, same stop rate: killed / saved | Perfect: killed / saved | Threshold (5% target): killed / saved | Best possible on the test curve at ≤5% killed (upper bound, tuned on test) |
|---|---:|---:|---:|---:|---:|
| OpenAI Decisions | 65.9% / 89.5% | 82.1% / 82.1% | 0% / 100% | 8.0% / 19.5% | 0.0% |
| Decision-1 | 54.8% / 74.4% | 69.0% / 69.0% | 0% / 100% | 6.4% / 18.3% | 17.0% |
| Jev | 1.3% / 9.9% | 7.5% / 7.5% | 0% / 100% | 8.9% / 20.5% | 11.8% |
| GPT-4o | 53.8% / 75.3% | 70.9% / 70.9% | 0% / 100% | 14.3% / 20.9% | 9.3% |

Test runs with every checkpoint answered: 883 (569 failing, 314 winning). Ceiling: 49,623 steps, 2,847,471 tokens, 408,306 s, $986.
