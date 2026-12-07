# Confidence-threshold abandon controller — results

Exploratory, following `ABANDON-THRESHOLD-PLAN.md` (committed before any of this was computed). The threshold τ is chosen on the dev split only and then applied unchanged. *Saved* = share of the perfect-predictor ceiling of doomed-run steps; *killed* = share of winning runs stopped. Intervals: 95%, task-clustered bootstrap. A random controller that stops runs at their first checkpoint saves and kills the same share.

## Target: at most 5% of winning runs killed (on dev)

| Model | τ (dev) | Dev: killed / saved | Test: killed [CI] | Test: saved [CI] | Test: $ saved | Own runs: killed [CI] | Own runs: saved [CI] |
|---|---:|---:|---:|---:|---:|---:|---:|
| OpenAI Decisions | 0.980 | 3.4% / 22.4% | 64/394 = 16.2% [11, 23] | 18.7% [14, 24] | $168 | 6/147 = 4.1% [0, 8] | 12.0% [8, 16] |
| Decision-1 | 0.974 | 3.4% / 15.4% | 23/394 = 5.8% [3, 9] | 17.0% [12, 23] | $92 | 7/147 = 4.8% [1, 9] | 5.0% [3, 7] |
| Jev | 0.560 | 3.4% / 37.6% | 63/394 = 16.0% [10, 22] | 31.9% [26, 38] | $236 | 17/147 = 11.6% [4, 21] | 17.4% [13, 23] |
| GPT-4o | 1.000 | 3.4% / 8.2% | 19/394 = 4.8% [3, 7] | 9.3% [6, 13] | $66 | 3/147 = 2.0% [0, 5] | 4.4% [2, 8] |

## Target: at most 10% of winning runs killed (on dev)

| Model | τ (dev) | Dev: killed / saved | Test: killed [CI] | Test: saved [CI] | Test: $ saved | Own runs: killed [CI] | Own runs: saved [CI] |
|---|---:|---:|---:|---:|---:|---:|---:|
| OpenAI Decisions | 0.980 | 3.4% / 22.4% | 64/394 = 16.2% [11, 23] | 18.7% [14, 24] | $168 | 6/147 = 4.1% [0, 8] | 12.0% [8, 16] |
| Decision-1 | 0.932 | 8.6% / 26.4% | 58/394 = 14.7% [8, 22] | 26.8% [21, 33] | $169 | 25/147 = 17.0% [11, 23] | 18.3% [13, 24] |
| Jev | 0.500 | 8.6% / 39.7% | 77/394 = 19.5% [13, 26] | 37.6% [32, 44] | $289 | 19/147 = 12.9% [5, 23] | 25.5% [19, 33] |
| GPT-4o | 0.999 | 6.9% / 25.6% | 63/394 = 16.0% [11, 22] | 22.4% [17, 27] | $172 | 8/147 = 5.4% [2, 10] | 15.8% [9, 23] |

## Compared with the pre-registered first-abandon controller (test)

| Model | First abandon: killed / saved | Threshold (5% target): killed / saved | Best possible on the test curve at ≤5% killed (upper bound, tuned on test) |
|---|---:|---:|---:|
| OpenAI Decisions | 56.1% / 67.9% | 16.2% / 18.7% | 0.0% |
| Decision-1 | 57.4% / 63.9% | 5.8% / 17.0% | 13.7% |
| Jev | 19.5% / 36.5% | 16.0% / 31.9% | 17.2% |
| GPT-4o | 42.1% / 53.0% | 4.8% / 9.3% | 9.8% |

Test runs with every checkpoint answered: 1233 (839 failing, 394 winning). Ceiling: 43,005 steps, 3,379,035 tokens, 433,219 s, $893.
