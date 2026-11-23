# Arm Analysis vs Gold — SYNTHETIC LABELS (pipeline test only)

Corpus: `synthetic-fixtures/corpus-v1-SYNTHETIC-gold.jsonl` · instances with gold: 19/19

> **WARNING:** gold labels are SYNTHETIC stand-ins generated to test the pipeline. No number in this report is a study result.

## DP-1 (n=1)

| Arm | Accuracy | Brier | ECE | Mean latency |
|---|---|---|---|---|
| llm-control | 1.000 | 0.000 | 0.000 | n/a |
| openai-decisions | 0.000 | 2.000 | 1.000 | 0.18s |
| microsoft-decision-1 | 0.000 | 1.835 | 0.958 | 0.46s |
| typesafe-jev | 0.000 | 1.656 | 0.910 | 0.31s |

## DP-2 (n=10)

| Arm | Accuracy | Brier | ECE | Mean latency |
|---|---|---|---|---|
| llm-control | 0.800 | 0.900 | 0.700 | n/a |
| openai-decisions | 0.700 | 1.000 | 0.300 | 0.30s |
| microsoft-decision-1 | 0.800 | 0.900 | 0.249 | 0.47s |
| typesafe-jev | 0.700 | 0.945 | 0.220 | 0.34s |

Error-cost sensitivity (mean cost; FP:FN ratio → winner):

- ratio 0.1: winner **llm-control** llm-control=0.200 · openai-decisions=0.300 · microsoft-decision-1=0.200 · typesafe-jev=0.300
- ratio 0.3: winner **llm-control** llm-control=0.200 · openai-decisions=0.300 · microsoft-decision-1=0.200 · typesafe-jev=0.300
- ratio 1: winner **llm-control** llm-control=0.200 · openai-decisions=0.300 · microsoft-decision-1=0.200 · typesafe-jev=0.300
- ratio 3: winner **llm-control** llm-control=0.200 · openai-decisions=0.300 · microsoft-decision-1=0.200 · typesafe-jev=0.300
- ratio 10: winner **llm-control** llm-control=0.200 · openai-decisions=0.300 · microsoft-decision-1=0.200 · typesafe-jev=0.300
- ratio 30: winner **llm-control** llm-control=0.200 · openai-decisions=0.300 · microsoft-decision-1=0.200 · typesafe-jev=0.300
- ratio 100: winner **llm-control** llm-control=0.200 · openai-decisions=0.300 · microsoft-decision-1=0.200 · typesafe-jev=0.300

## DP-5 (n=8)

| Arm | Accuracy | Brier | ECE | Mean latency |
|---|---|---|---|---|
| llm-control | 0.875 | 0.250 | 0.125 | n/a |
| openai-decisions | 0.250 | 1.034 | 0.405 | 0.33s |
| microsoft-decision-1 | 0.375 | 0.918 | 0.393 | 0.45s |
| typesafe-jev | 0.250 | 0.925 | 0.466 | 0.34s |

