# Arm Analysis vs Gold — SYNTHETIC LABELS (pipeline test only)

Corpus: `synthetic-fixtures/corpus-v2-SYNTHETIC-gold.jsonl` · instances with gold: 46/46

> **WARNING:** gold labels are SYNTHETIC stand-ins generated to test the pipeline. No number in this report is a study result.

## DP-1 (n=1)

| Arm | Accuracy | Brier | ECE | Mean latency |
|---|---|---|---|---|
| llm-control | 1.000 | 0.000 | 0.000 | n/a |
| rules | 0.000 | 2.000 | 1.000 | 0.00s |
| openai-decisions | 0.000 | 2.000 | 1.000 | 0.25s |
| microsoft-decision-1 | 0.000 | 1.674 | 0.915 | 0.49s |
| typesafe-jev | 0.000 | 1.767 | 0.940 | 0.38s |

## DP-2 (n=25)

| Arm | Accuracy | Brier | ECE | Mean latency |
|---|---|---|---|---|
| llm-control | 0.840 | 0.840 | 0.680 | n/a |
| rules | 0.480 | 1.200 | 0.520 | 0.00s |
| openai-decisions | 0.680 | 1.000 | 0.320 | 0.42s |
| microsoft-decision-1 | 0.840 | 0.863 | 0.243 | 0.51s |
| typesafe-jev | 0.680 | 0.908 | 0.240 | 0.35s |

Error-cost sensitivity (mean cost; FP:FN ratio → winner):

- ratio 0.1: winner **rules** llm-control=0.160 · rules=0.052 · openai-decisions=0.320 · microsoft-decision-1=0.160 · typesafe-jev=0.320
- ratio 0.3: winner **rules** llm-control=0.160 · rules=0.156 · openai-decisions=0.320 · microsoft-decision-1=0.160 · typesafe-jev=0.320
- ratio 1: winner **llm-control** llm-control=0.160 · rules=0.520 · openai-decisions=0.320 · microsoft-decision-1=0.160 · typesafe-jev=0.320
- ratio 3: winner **llm-control** llm-control=0.160 · rules=1.560 · openai-decisions=0.320 · microsoft-decision-1=0.160 · typesafe-jev=0.320
- ratio 10: winner **llm-control** llm-control=0.160 · rules=5.200 · openai-decisions=0.320 · microsoft-decision-1=0.160 · typesafe-jev=0.320
- ratio 30: winner **llm-control** llm-control=0.160 · rules=15.600 · openai-decisions=0.320 · microsoft-decision-1=0.160 · typesafe-jev=0.320
- ratio 100: winner **llm-control** llm-control=0.160 · rules=52.000 · openai-decisions=0.320 · microsoft-decision-1=0.160 · typesafe-jev=0.320

## DP-5 (n=20)

| Arm | Accuracy | Brier | ECE | Mean latency |
|---|---|---|---|---|
| llm-control | 0.800 | 0.400 | 0.200 | n/a |
| rules | 0.500 | 1.000 | 0.500 | 0.00s |
| openai-decisions | 0.350 | 0.991 | 0.450 | 0.26s |
| microsoft-decision-1 | 0.400 | 0.896 | 0.435 | 0.46s |
| typesafe-jev | 0.300 | 0.926 | 0.480 | 0.33s |

