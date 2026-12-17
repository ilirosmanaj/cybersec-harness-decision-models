# Test-retest scores: main test run vs the `latency-2` re-ask (study v2.1, exploratory)

**Post hoc: written on 2026-12-18 for the IEEE Access revision, after the results. Not registered; no verdict uses it. Exploratory; about 50 cases per decision and model.** Script: `code/v2/revision21_retest_scores.py`; numbers in `retest_scores.json`. No model calls; stored records only.

The registered bootstrap intervals resample tasks and hold each model's answers fixed, so they do not include run-to-run noise. `latency-2` re-asked 200 test cases per model (50 per decision) under the model's locked configuration. Below, both passes are scored on the same cases: those answered in both the main run and `latency-2` under the same case and configuration (the cases of `DM.md` section D, whose counts and agreement this run reproduces). BA uses the study's truth labels. D1-D3 are scored as registered. **D4 is plain balanced accuracy over the re-asked cases**, not the registered D4 metric (a mean over (benchmark, checkpoint) strata, which 50 cases cannot support). Macro = mean over D1-D4. Δ = `latency-2` − main, in BA points.

**About 50 cases per decision (about 200 per model), so each per-decision BA, and each difference, is itself noisy; read the table as the size of run-to-run changes, not as estimates of any model's accuracy.**

## Per model

| Model | Both answered / re-asked | Flips | Macro main | Macro re-ask | Macro Δ | D1 main → re-ask (Δ) | D2 main → re-ask (Δ) | D3 main → re-ask (Δ) | D4 main → re-ask (Δ) |
|---|---|---|---|---|---|---|---|---|---|
| OpenAI Decisions | 200/200 | 0 | 79.0 | 79.0 | +0.0 | 92.0 → 92.0 (+0.0) | 70.0 → 70.0 (+0.0) | 94.0 → 94.0 (+0.0) | 60.0 → 60.0 (+0.0) |
| Decision-1 | 200/200 | 2 | 77.0 | 78.0 | +1.0 | 88.0 → 88.0 (+0.0) | 72.0 → 72.0 (+0.0) | 90.0 → 90.0 (+0.0) | 58.0 → 62.0 (+4.0) |
| Jev | 200/200 | 5 | 78.0 | 77.5 | -0.5 | 88.0 → 88.0 (+0.0) | 82.0 → 80.0 (-2.0) | 92.0 → 94.0 (+2.0) | 50.0 → 48.0 (-2.0) |
| GPT-6 Luna | 200/200 | 14 | 82.0 | 84.0 | +2.0 | 88.0 → 88.0 (+0.0) | 80.0 → 84.0 (+4.0) | 96.0 → 96.0 (+0.0) | 64.0 → 68.0 (+4.0) |
| Qwen 3.5 9B | 191/200 | 2 | 82.1 | 82.2 | +0.1 | 94.0 → 94.0 (+0.0) | 86.0 → 84.0 (-2.0) | 95.9 → 95.9 (+0.0) | 52.5 → 55.0 (+2.5) |
| GPT-4o | 200/200 | 0 | 81.5 | 81.5 | +0.0 | 94.0 → 94.0 (+0.0) | 74.0 → 74.0 (+0.0) | 94.0 → 94.0 (+0.0) | 64.0 → 64.0 (+0.0) |
| DeepSeek V4 Flash | 192/200 | 12 | 79.0 | 78.9 | -0.1 | 90.0 → 88.0 (-2.0) | 70.8 → 75.0 (+4.2) | 91.8 → 91.8 (-0.1) | 63.4 → 60.7 (-2.7) |
| Kimi K3 | 199/200 | 5 | 79.3 | 81.9 | +2.5 | 92.0 → 94.0 (+2.0) | 77.3 → 83.5 (+6.2) | 90.0 → 90.0 (+0.0) | 58.0 → 60.0 (+2.0) |
| GLM 5.3 | 200/200 | 11 | 82.5 | 80.0 | -2.5 | 88.0 → 86.0 (-2.0) | 82.0 → 76.0 (-6.0) | 96.0 → 96.0 (+0.0) | 64.0 → 62.0 (-2.0) |
| Qwen 3.5 397B | 187/200 | 7 | 83.9 | 84.5 | +0.6 | 92.0 → 94.0 (+2.0) | 87.0 → 87.0 (+0.0) | 94.0 → 96.0 (+2.0) | 62.6 → 61.0 (-1.7) |
| Llama 4 Maverick | 196/200 | 2 | 80.9 | 79.9 | -1.0 | 96.0 → 94.0 (-2.0) | 78.8 → 76.6 (-2.2) | 94.0 → 94.0 (+0.0) | 54.9 → 54.9 (+0.0) |
| Mistral Large | 200/200 | 8 | 80.0 | 81.0 | +1.0 | 94.0 → 94.0 (+0.0) | 80.0 → 82.0 (+2.0) | 90.0 → 92.0 (+2.0) | 56.0 → 56.0 (+0.0) |
| gpt-oss-120b | 200/200 | 18 | 75.5 | 77.5 | +2.0 | 90.0 → 86.0 (-4.0) | 74.0 → 74.0 (+0.0) | 82.0 → 84.0 (+2.0) | 56.0 → 66.0 (+10.0) |
| Hermes 4 405B | 199/200 | 8 | 80.9 | 79.9 | -1.0 | 87.7 → 87.7 (+0.0) | 82.0 → 82.0 (+0.0) | 92.0 → 88.0 (-4.0) | 62.0 → 62.0 (+0.0) |
| Claude Opus 4.8 | 197/200 | 5 | 85.7 | 84.2 | -1.5 | 93.5 → 91.5 (-2.0) | 77.4 → 77.3 (-0.1) | 96.0 → 96.0 (+0.0) | 76.0 → 72.0 (-4.0) |
| GPT-6 Sol | 177/200 | 6 | 86.0 | 87.1 | +1.1 | 97.9 → 97.9 (+0.0) | 77.8 → 82.2 (+4.4) | 95.1 → 95.1 (+0.0) | 73.3 → 73.1 (-0.2) |

## Counts per decision (both answered / positives / label flips)

| Model | D1 | D2 | D3 | D4 |
|---|---|---|---|---|
| OpenAI Decisions | 50 / 25 / 0 | 50 / 25 / 0 | 50 / 25 / 0 | 50 / 25 / 0 |
| Decision-1 | 50 / 25 / 0 | 50 / 25 / 0 | 50 / 25 / 0 | 50 / 25 / 2 |
| Jev | 50 / 25 / 0 | 50 / 25 / 3 | 50 / 25 / 1 | 50 / 25 / 1 |
| GPT-6 Luna | 50 / 25 / 2 | 50 / 25 / 6 | 50 / 25 / 0 | 50 / 25 / 6 |
| Qwen 3.5 9B | 48 / 25 / 0 | 50 / 25 / 1 | 49 / 25 / 0 | 44 / 24 / 1 |
| GPT-4o | 50 / 25 / 0 | 50 / 25 / 0 | 50 / 25 / 0 | 50 / 25 / 0 |
| DeepSeek V4 Flash | 50 / 25 / 1 | 48 / 24 / 4 | 49 / 25 / 2 | 45 / 24 / 5 |
| Kimi K3 | 50 / 25 / 1 | 49 / 25 / 3 | 50 / 25 / 0 | 50 / 25 / 1 |
| GLM 5.3 | 50 / 25 / 1 | 50 / 25 / 5 | 50 / 25 / 2 | 50 / 25 / 3 |
| Qwen 3.5 397B | 50 / 25 / 1 | 39 / 19 / 0 | 50 / 25 / 1 | 48 / 25 / 5 |
| Llama 4 Maverick | 50 / 25 / 1 | 47 / 23 / 1 | 50 / 25 / 0 | 49 / 24 / 0 |
| Mistral Large | 50 / 25 / 0 | 50 / 25 / 1 | 50 / 25 / 1 | 50 / 25 / 6 |
| gpt-oss-120b | 50 / 25 / 2 | 50 / 25 / 2 | 50 / 25 / 1 | 50 / 25 / 13 |
| Hermes 4 405B | 49 / 24 / 0 | 50 / 25 / 0 | 50 / 25 / 2 | 50 / 25 / 6 |
| Claude Opus 4.8 | 48 / 23 / 1 | 49 / 24 / 2 | 50 / 25 / 0 | 50 / 25 / 2 |
| GPT-6 Sol | 47 / 24 / 0 | 45 / 22 / 2 | 41 / 22 / 0 | 44 / 21 / 4 |

## Across the models

- |macro Δ|: median 1.00 points, max 2.54 (Kimi K3).
- |per-decision Δ|: max 10.00 points (gpt-oss-120b, D4); median 0.15 over all 64 model × decision cells.
- Models whose labels did not change at all: OpenAI Decisions, GPT-4o.

## Plain reading

Re-asking the same cases moves a model's macro BA by a median of 1.0 points (at most 2.5). This is run-to-run noise that the registered intervals, which hold answers fixed, do not contain. Single decisions move more (up to 10.0 points), but at about 50 cases a few flipped labels move BA by several points, so these per-decision differences are themselves imprecise. Exploratory and post hoc; no verdict changes.
