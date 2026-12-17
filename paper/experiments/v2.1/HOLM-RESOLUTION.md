# Study v2.1: resolution of the Holm-corrected bootstrap p-values (exploratory, post hoc)

Exploratory, post hoc, written 2026-12-17 in response to review (Stage 3 roadmap REV-17, REV-18). Not registered; no registered verdict or registered count changes. The registered result is in `RESULTS.md` / `results.json` (20 of 156 decision-model-versus-LLM comparisons Holm-significant). Script: `code/v2/holm_resolution21.py`.

## Why

The registered p-value is 2 × the smaller share of the 2,000 task-clustered bootstrap resamples on either side of zero. Its smallest non-zero value is 2/2,000 = 0.001, and it is exactly 0 when no resample crosses zero. Holm over 156 comparisons needs p < 0.05/156 ≈ 0.00032 at its first step (0.05/57 ≈ 0.00088 for the tuning family), so with 2,000 resamples only comparisons with p = 0 can pass the early steps. Here every family is rebuilt exactly as `results21.analyse()` builds it, with B = 100,000 resamples (same seed 21031 per comparison, so the first 2,000 resamples are the registered ones), and p is computed as min(1, 2 (b + 1)/(B + 1)), b = the smaller number of resamples on either side of zero. The smallest attainable p is then 2/(B + 1) = 2.0e-05.

## Reproduction check (B = 2,000, registered formula)

Recomputed p and Holm p equal `results.json` exactly for every comparison: **pass** (significant: {'dm_vs_llm': 20, 'tuning': 7, 'pairs': 1}).

## Counts (Holm < 0.05 within each family)

| Family | Comparisons | Registered (B = 2,000) | Exploratory (B = 100,000, p = 2(b+1)/(B+1)) | Exploratory: favour decision model / LLM |
|---|---:|---:|---:|---|
| dm_vs_llm | 156 | 20 | 19 | 0 / 19 |
| tuning | 57 | 7 | 7 | tuned better 6 / default better 1 |
| pairs | 2 | 1 | 1 | 0 / 1 |

Decision model vs LLM, exploratory: by decision D1 2, D2 12, D3 4, D4 1; Decision-1 on D2: 11; against GPT-6 Sol: 7; either: 17; other: D1|jev|kimi-k3, D3|openai-decisions|deepseek-v4-flash.

### Significant comparisons, dm_vs_llm (exploratory, B = 100,000)

| Comparison | Difference (pts) | p | Holm p | Registered p (B = 2,000) | Registered Holm p |
|---|---:|---:|---:|---:|---:|
| D2|decision-1|claude-opus-4.8 | -10.04 | 2.00e-05 | 0.0031 | 0.000 | 0.000 |
| D2|decision-1|deepseek-v4-flash | -10.11 | 2.00e-05 | 0.0031 | 0.000 | 0.000 |
| D2|decision-1|glm-5.3 | -12.49 | 2.00e-05 | 0.0031 | 0.000 | 0.000 |
| D2|decision-1|gpt-6-luna | -9.86 | 2.00e-05 | 0.0031 | 0.000 | 0.000 |
| D2|decision-1|gpt-6-sol | -14.29 | 2.00e-05 | 0.0031 | 0.000 | 0.000 |
| D2|decision-1|kimi-k3 | -12.04 | 2.00e-05 | 0.0031 | 0.000 | 0.000 |
| D2|decision-1|qwen3.5-397b | -10.97 | 2.00e-05 | 0.0031 | 0.000 | 0.000 |
| D2|openai-decisions|gpt-6-sol | -6.70 | 2.00e-05 | 0.0031 | 0.000 | 0.000 |
| D3|decision-1|gpt-6-sol | -7.05 | 2.00e-05 | 0.0031 | 0.000 | 0.000 |
| D3|openai-decisions|gpt-6-sol | -8.12 | 2.00e-05 | 0.0031 | 0.000 | 0.000 |
| D2|decision-1|mistral-large | -9.61 | 4.00e-05 | 0.0058 | 0.000 | 0.000 |
| D3|jev|gpt-6-sol | -6.34 | 6.00e-05 | 0.0087 | 0.000 | 0.000 |
| D1|jev|gpt-6-sol | -3.35 | 8.00e-05 | 0.0115 | 0.000 | 0.000 |
| D1|jev|kimi-k3 | -2.05 | 1.20e-04 | 0.0172 | 0.000 | 0.000 |
| D4|decision-1|gpt-6-sol | -8.26 | 1.20e-04 | 0.0172 | 0.000 | 0.000 |
| D2|decision-1|qwen3.5-9b | -8.81 | 1.60e-04 | 0.0226 | 0.000 | 0.000 |
| D2|decision-1|gpt-oss-120b | -6.58 | 1.80e-04 | 0.0252 | 0.000 | 0.000 |
| D3|openai-decisions|deepseek-v4-flash | -2.97 | 2.00e-04 | 0.0278 | 0.000 | 0.000 |
| D2|decision-1|gpt-4o | -6.31 | 2.60e-04 | 0.0359 | 0.001 | 0.136 |

### Significant comparisons, tuning (exploratory, B = 100,000)

| Comparison | Difference (pts) | p | Holm p | Registered p (B = 2,000) | Registered Holm p |
|---|---:|---:|---:|---:|---:|
| D3|claude-opus-4.8 | +8.01 | 2.00e-05 | 0.0011 | 0.000 | 0.000 |
| D3|llama-4-maverick | +8.81 | 2.00e-05 | 0.0011 | 0.000 | 0.000 |
| D3|mistral-large | +6.58 | 2.00e-05 | 0.0011 | 0.000 | 0.000 |
| D3|qwen3.5-9b | +10.03 | 2.00e-05 | 0.0011 | 0.000 | 0.000 |
| D1|llama-4-maverick | +5.83 | 8.00e-05 | 0.0042 | 0.000 | 0.000 |
| D2|decision-1 | -6.46 | 1.60e-04 | 0.0083 | 0.000 | 0.000 |
| D3|gpt-6-sol | +2.07 | 2.60e-04 | 0.0133 | 0.000 | 0.000 |

### Significant comparisons, pairs (exploratory, B = 100,000)

| Comparison | Difference (pts) | p | Holm p | Registered p (B = 2,000) | Registered Holm p |
|---|---:|---:|---:|---:|---:|
| decision-1 vs qwen3.5-9b | -2.40 | 1.21e-02 | 0.0242 | 0.015 | 0.030 |

Difference: first-named minus second-named model (dm_vs_llm: decision model minus LLM; tuning: tuned minus default; pairs: decision model minus base LLM), balanced accuracy points.

Runtime: 1356 s.
