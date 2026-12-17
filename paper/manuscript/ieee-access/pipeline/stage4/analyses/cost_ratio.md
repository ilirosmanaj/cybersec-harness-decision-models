# Error-cost-ratio sweep, D1 and D3 (exploratory, post hoc)

Written 2026-12-17 in response to review (REV-39). Not registered. A false negative costs r, a false positive 1; model price is ignored. Expected error cost per case = r·FNR·π + FPR·(1−π). Sweeps `*_no_standalone_llm` restrict the options to those that make no LLM call on every case (rule, decision models, cascades). Where two options have identical rates (D3 Jev→GPT-6 Sol escalates every case and equals GPT-6 Sol), the first listed is shown.

## D1 (test prevalence 25.4%)

| Option | Kind | n | FNR | FPR |
|---|---|---:|---:|---:|
| R2 | rule | 1348 | 10.8% | 1.1% |
| openai-decisions | decision model | 1348 | 11.1% | 2.3% |
| decision-1 | decision model | 1348 | 12.2% | 2.8% |
| jev | decision model | 1348 | 8.5% | 4.5% |
| deepseek-v4-flash | LLM | 1344 | 4.7% | 4.4% |
| gpt-6-sol | LLM | 1339 | 4.4% | 1.9% |
| qwen3.5-9b | LLM | 1314 | 9.4% | 0.6% |
| jev→qwen3.5-9b | cascade | 1314 | 7.9% | 2.0% |
| jev→gpt-6-sol | cascade | 1339 | 7.6% | 2.7% |

Cheapest option by r at π = 25.4% (test):

| r from | r to (grid) | Cheapest | Kind | Crossover to next (exact r) |
|---:|---:|---|---|---:|
| 0.1 | 0.7079 | qwen3.5-9b | LLM | 0.75 |
| 0.7943 | 100 | gpt-6-sol | LLM |  |

Cheapest option by r at π = 1.0% (per_step_1pct):

| r from | r to (grid) | Cheapest | Kind | Crossover to next (exact r) |
|---:|---:|---|---|---:|
| 0.1 | 25.1189 | qwen3.5-9b | LLM | 25.49 |
| 28.1838 | 100 | gpt-6-sol | LLM |  |

Cheapest option by r at π = 25.4% (test_no_standalone_llm):

| r from | r to (grid) | Cheapest | Kind | Crossover to next (exact r) |
|---:|---:|---|---|---:|
| 0.1 | 0.8913 | R2 | rule | 0.95 |
| 1 | 6.3096 | jev→qwen3.5-9b | cascade | 6.61 |
| 7.0795 | 100 | jev→gpt-6-sol | cascade |  |

Cheapest option by r at π = 1.0% (per_step_1pct_no_standalone_llm):

| r from | r to (grid) | Cheapest | Kind | Crossover to next (exact r) |
|---:|---:|---|---|---:|
| 0.1 | 31.6228 | R2 | rule | 32.12 |
| 35.4813 | 100 | jev→qwen3.5-9b | cascade |  |

## D3 (test prevalence 25.3%)

| Option | Kind | n | FNR | FPR |
|---|---|---:|---:|---:|
| R2 | rule | 1878 | 10.3% | 5.9% |
| openai-decisions | decision model | 1876 | 18.1% | 1.4% |
| decision-1 | decision model | 1878 | 14.3% | 3.1% |
| jev | decision model | 1878 | 12.6% | 3.3% |
| deepseek-v4-flash | LLM | 1846 | 11.7% | 2.0% |
| gpt-6-sol | LLM | 1795 | 1.3% | 2.2% |
| qwen3.5-9b | LLM | 1818 | 14.3% | 1.7% |
| jev→qwen3.5-9b | cascade | 1818 | 12.9% | 2.7% |
| jev→gpt-6-sol | cascade | 1795 | 1.3% | 2.2% |

Cheapest option by r at π = 25.3% (test):

| r from | r to (grid) | Cheapest | Kind | Crossover to next (exact r) |
|---:|---:|---|---|---:|
| 0.1 | 0.1413 | openai-decisions | decision model | 0.14 |
| 0.1585 | 100 | gpt-6-sol | LLM |  |

Cheapest option by r at π = 1.0% (per_step_1pct):

| r from | r to (grid) | Cheapest | Kind | Crossover to next (exact r) |
|---:|---:|---|---|---:|
| 0.1 | 4.4668 | openai-decisions | decision model | 4.85 |
| 5.0119 | 100 | gpt-6-sol | LLM |  |

Cheapest option by r at π = 25.3% (test_no_standalone_llm):

| r from | r to (grid) | Cheapest | Kind | Crossover to next (exact r) |
|---:|---:|---|---|---:|
| 0.1 | 0.1413 | openai-decisions | decision model | 0.14 |
| 0.1585 | 100 | jev→gpt-6-sol | cascade |  |

Cheapest option by r at π = 1.0% (per_step_1pct_no_standalone_llm):

| r from | r to (grid) | Cheapest | Kind | Crossover to next (exact r) |
|---:|---:|---|---|---:|
| 0.1 | 4.4668 | openai-decisions | decision model | 4.85 |
| 5.0119 | 100 | jev→gpt-6-sol | cascade |  |

