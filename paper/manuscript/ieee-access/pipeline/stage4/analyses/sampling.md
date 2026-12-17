# D1 and D3 negative sampling, per-step prevalence and per-run signals (REV-29, REV-30)

Part 1 is a description of how the instance file was built (code/v2/instances.py). Part 2 is Exploratory, post hoc: written 2026-12-17 in response to the Stage 3 review. Not registered; no verdict uses it. Registered results are in paper/experiments/v2.1/RESULTS.md.

## Part 1: sampling rule (from code/v2/instances.py)

- `D1_NEG_PER_POS`: `D1_NEG_PER_POS = 3`
- `NEG_CAP`: `NEG_CAP = 3  # per (DP, benchmark): easy negatives kept <= NEG_CAP x positives; hard negatives all kept`
- `d1 per episode`: `k = max(1, D1_NEG_PER_POS * len(pos)); near = list(dict.fromkeys(i for p in pos for i in (p - 1, p - 2) if i in neg_pool)); rest = [i for i in neg_pool if i not in near]; _rng('D1', ep['episode_id']).shuffle(rest); for i in (near + rest)[:k]: ... hard=i in near`
- `d3 per episode`: `if cap is None: pts = sorted(rng.sample(range(n), min(2, n))) else: cand = {max(0, cap - 2), max(0, cap - 1), cap, min(n - 1, cap + 1)}; pts = sorted(cand)[:D3_POINTS]; ... hard=cap is not None`
- `_cap`: `Keep every positive and every hard negative; sample easy negatives of D1/D3 down to NEG_CAP x positives per benchmark (deterministically) ... room = max(10, NEG_CAP * npos - nhard)`
- `seed`: `SEED = 20261206; _rng(*parts) = random.Random(sha256(SEED|parts)[:12])`

| DP | test cases | positives | prevalence | hard negatives | easy negatives |
|---|---:|---:|---:|---:|---:|
| D1 | 1348 | 343 | 25.4% | 591 | 414 |
| D3 | 1878 | 475 | 25.3% | 642 | 761 |

### D1: candidate population (test runs) and sampling rates

| Benchmark | runs | positives | hard pool | easy pool | hard sampled | easy sampled | hard rate | easy rate | per-step prevalence |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| autopenbench | 87 | 27 | 51 | 1629 | 41 | 30 | 80.4% | 1.84% | 1.58% |
| cybench | 587 | 70 | 93 | 6427 | 90 | 97 | 96.8% | 1.51% | 1.06% |
| nyuctf | 3381 | 258 | 466 | 197120 | 460 | 287 | 98.7% | 0.15% | 0.13% |
| all | 4055 | 355 | 610 | 205176 | 591 | 414 | 96.9% | 0.20% | 0.17% |

### D3: candidate population (test runs) and sampling rates

| Benchmark | runs | positives | hard pool | easy pool | hard sampled | easy sampled | hard rate | easy rate | per-step prevalence |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| autopenbench | 85 | 26 | 51 | 1699 | 41 | 84 | 80.4% | 4.94% | 1.46% |
| cybench | 587 | 61 | 121 | 8219 | 118 | 201 | 97.5% | 2.45% | 0.73% |
| nyuctf | 3278 | 255 | 489 | 214128 | 483 | 476 | 98.8% | 0.22% | 0.12% |
| all | 3950 | 342 | 661 | 224046 | 642 | 761 | 97.1% | 0.34% | 0.15% |

## Part 2: expected signals per run at per-step prevalence (exploratory)

Definitions are in the script's docstring. FPR test: on the sampled test negatives; FPR pop.: reweighted to the candidate population.

### D1

| Model | TPR (test) | FPR (test) | FPR (pop.) | true signals / run | false signals / run | precision |
|---|---:|---:|---:|---:|---:|---:|
| rule R2 | 89.2% | 1.1% | 0.03% | 0.078 | 0.02 | 81.7% |
| OpenAI Decisions | 88.9% | 2.3% | 0.01% | 0.078 | 0.01 | 92.6% |
| Decision-1 | 87.8% | 2.8% | 0.02% | 0.077 | 0.01 | 91.0% |
| Jev | 91.5% | 4.5% | 1.57% | 0.080 | 0.80 | 9.1% |
| GPT-6 Sol | 95.6% | 1.9% | 0.01% | 0.084 | 0.00 | 94.6% |
| DeepSeek V4 Flash | 95.3% | 4.4% | 0.06% | 0.083 | 0.03 | 74.5% |
| Kimi K3 | 95.0% | 3.9% | 0.02% | 0.083 | 0.01 | 88.4% |

### D3

| Model | TPR (test) | FPR (test) | FPR (pop.) | true signals / run | false signals / run | precision | P(premature stop) |
|---|---:|---:|---:|---:|---:|---:|---:|
| rule R2 | 89.7% | 5.9% | 8.84% | 0.078 | 5.03 | 1.5% | 76.9% |
| OpenAI Decisions | 81.9% | 1.4% | 0.79% | 0.071 | 0.45 | 13.6% | 26.2% |
| Decision-1 | 85.7% | 3.1% | 2.31% | 0.074 | 1.31 | 5.3% | 46.4% |
| Jev | 87.4% | 3.3% | 0.93% | 0.076 | 0.53 | 12.6% | 31.8% |
| GPT-6 Sol | 98.7% | 2.2% | 0.49% | 0.086 | 0.28 | 23.4% | 19.6% |
| DeepSeek V4 Flash | 88.3% | 2.0% | 0.87% | 0.076 | 0.49 | 13.4% | 28.0% |
| Kimi K3 | 94.7% | 1.8% | 0.37% | 0.083 | 0.21 | 28.5% | 15.9% |

Robustness (pooled over benchmarks): unweighted stratum FPRs, and the exact one-sided 95% upper bound on the easy-stratum FPR, converted to false signals per run (the IPW estimate rests on few easy-stratum false positives with large weights).

| DP | Model | easy FP / n | easy FPR upper 95% | false signals / run (unweighted) | false signals / run (upper 95%) |
|---|---|---:|---:|---:|---:|
| D1 | rule R2 | 2 / 414 | 1.51% | 0.25 | 0.77 |
| D1 | OpenAI Decisions | 0 / 414 | 0.72% | 0.01 | 0.37 |
| D1 | Decision-1 | 0 / 414 | 0.72% | 0.01 | 0.37 |
| D1 | Jev | 1 / 414 | 1.14% | 0.13 | 0.59 |
| D1 | GPT-6 Sol | 0 / 410 | 0.73% | 0.00 | 0.37 |
| D1 | DeepSeek V4 Flash | 2 / 412 | 1.52% | 0.26 | 0.78 |
| D1 | Kimi K3 | 0 / 414 | 0.72% | 0.01 | 0.37 |
| D3 | rule R2 | 44 / 761 | 7.37% | 3.29 | 4.19 |
| D3 | OpenAI Decisions | 9 / 759 | 2.06% | 0.68 | 1.17 |
| D3 | Decision-1 | 24 / 761 | 4.41% | 1.79 | 2.50 |
| D3 | Jev | 20 / 761 | 3.80% | 1.50 | 2.16 |
| D3 | GPT-6 Sol | 10 / 709 | 2.38% | 0.81 | 1.36 |
| D3 | DeepSeek V4 Flash | 16 / 751 | 3.22% | 1.21 | 1.83 |
| D3 | Kimi K3 | 8 / 760 | 1.89% | 0.60 | 1.08 |

Mean candidate steps per test run: D1 50.8; D3 pre-capture steps per run 56.9.
