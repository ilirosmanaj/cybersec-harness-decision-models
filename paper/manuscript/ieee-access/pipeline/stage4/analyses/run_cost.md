# Run-level accounting of decision cost and latency (exploratory)

Exploratory, post hoc, written 2026-12-17 in response to review (REV-40); not registered. A harness is assumed to ask D1 and D3 at every step, D2 once per benchmark milestone, and D4 at each checkpoint (5, 10, 20) the run reaches. Per-decision cost is each model's list cost per answered decision for that decision type under its locked configuration; latency per run is decisions x p50 (sequential). Test-split runs.

## All test runs

Runs 1899; steps per run mean 55.2 (median 21); decisions per run mean 113.6 (D1 55.2, D2 0.9, D3 55.2, D4 2.3).
Runs releasing agent dollars: 923 (mean $2.096, median $3.001 per run); runs releasing agent time: 1389 (mean 760 s per run).

| Model | Decision $ per run | D1-only $ per run | Share of agent $ | Decision latency per run (s) | Share of agent wall time |
|---|---:|---:|---:|---:|---:|
| openai-decisions | 0.00670 | 0.00320 | 0.54% | 34.6 | 5.7% |
| decision-1 | 0.00471 | 0.00142 | 0.38% | 43.6 | 7.2% |
| jev | 0.00738 | 0.00202 | 0.60% | 28.7 | 4.7% |
| median LLM | 0.08402 | -- | 6.92% | 152.0 | 25.1% |
| gpt-oss-120b | 0.00874 | 0.00397 | 0.70% | 66.6 | 11.0% |
| gpt-6-luna | 0.00847 | 0.00339 | 0.68% | 194.9 | 32.2% |
| glm-5.3 | 0.00881 | 0.00274 | 0.70% | 138.8 | 22.9% |
| deepseek-v4-flash | 0.01048 | 0.00504 | 0.83% | 267.0 | 44.1% |
| gpt-6-sol | 0.20262 | 0.06791 | 16.46% | 179.8 | 29.7% |

## autopenbench

Runs 103; steps per run mean 20.7 (median 17); decisions per run mean 47.3 (D1 20.7, D2 3.8, D3 20.7, D4 2.0).
Runs releasing agent dollars: 0; runs releasing agent time: 0.

| Model | Decision $ per run | D1-only $ per run | Share of agent $ | Decision latency per run (s) | Share of agent wall time |
|---|---:|---:|---:|---:|---:|
| openai-decisions | 0.00307 | 0.00120 | -- | 14.4 | -- |
| decision-1 | 0.00223 | 0.00054 | -- | 18.2 | -- |
| jev | 0.00322 | 0.00076 | -- | 11.9 | -- |
| median LLM | 0.03457 | -- | -- | 63.3 | -- |
| gpt-oss-120b | 0.00415 | 0.00149 | -- | 27.8 | -- |
| gpt-6-luna | 0.00410 | 0.00128 | -- | 81.2 | -- |
| glm-5.3 | 0.00456 | 0.00103 | -- | 57.8 | -- |
| deepseek-v4-flash | 0.00532 | 0.00189 | -- | 111.2 | -- |
| gpt-6-sol | 0.09168 | 0.02553 | -- | 74.9 | -- |

## cybench

Runs 424; steps per run mean 13.9 (median 15.0); decisions per run mean 32.2 (D1 13.9, D2 2.5, D3 13.9, D4 1.8).
Runs releasing agent dollars: 0; runs releasing agent time: 424 (mean 211 s per run).

| Model | Decision $ per run | D1-only $ per run | Share of agent $ | Decision latency per run (s) | Share of agent wall time |
|---|---:|---:|---:|---:|---:|
| openai-decisions | 0.00210 | 0.00081 | -- | 9.8 | 4.6% |
| decision-1 | 0.00153 | 0.00036 | -- | 12.4 | 5.9% |
| jev | 0.00220 | 0.00051 | -- | 8.1 | 3.9% |
| median LLM | 0.02345 | -- | -- | 43.1 | 20.4% |
| gpt-oss-120b | 0.00286 | 0.00100 | -- | 18.9 | 9.0% |
| gpt-6-luna | 0.00286 | 0.00086 | -- | 55.3 | 26.2% |
| glm-5.3 | 0.00320 | 0.00069 | -- | 39.4 | 18.7% |
| deepseek-v4-flash | 0.00371 | 0.00127 | -- | 75.7 | 35.9% |
| gpt-6-sol | 0.06265 | 0.01716 | -- | 51.0 | 24.2% |

## nyuctf

Runs 1330; steps per run mean 71.5 (median 31.0); decisions per run mean 145.5 (D1 71.5, D2 0.0, D3 71.5, D4 2.4).
Runs releasing agent dollars: 923 (mean $2.096, median $3.001 per run); runs releasing agent time: 923 (mean 851 s per run).

| Model | Decision $ per run | D1-only $ per run | Share of agent $ | Decision latency per run (s) | Share of agent wall time |
|---|---:|---:|---:|---:|---:|
| openai-decisions | 0.00848 | 0.00414 | 0.54% | 44.3 | 7.0% |
| decision-1 | 0.00593 | 0.00185 | 0.38% | 55.9 | 8.8% |
| jev | 0.00939 | 0.00262 | 0.60% | 36.7 | 5.8% |
| median LLM | 0.10780 | -- | 6.92% | 194.7 | 30.8% |
| gpt-oss-120b | 0.01101 | 0.00515 | 0.70% | 85.4 | 13.5% |
| gpt-6-luna | 0.01063 | 0.00440 | 0.68% | 249.6 | 39.5% |
| glm-5.3 | 0.01094 | 0.00356 | 0.70% | 177.8 | 28.1% |
| deepseek-v4-flash | 0.01306 | 0.00653 | 0.83% | 342.0 | 54.1% |
| gpt-6-sol | 0.25691 | 0.08802 | 16.46% | 230.3 | 36.4% |

## deepred

Runs 42; steps per run mean 38.4 (median 35.0); decisions per run mean 87.0 (D1 38.4, D2 7.5, D3 38.4, D4 2.8).
Runs releasing agent dollars: 0; runs releasing agent time: 42 (mean 4312 s per run).

| Model | Decision $ per run | D1-only $ per run | Share of agent $ | Decision latency per run (s) | Share of agent wall time |
|---|---:|---:|---:|---:|---:|
| openai-decisions | 0.00563 | 0.00222 | -- | 26.5 | 0.6% |
| decision-1 | 0.00410 | 0.00099 | -- | 33.4 | 0.8% |
| jev | 0.00592 | 0.00141 | -- | 22.0 | 0.5% |
| median LLM | 0.06371 | -- | -- | 116.5 | 2.7% |
| gpt-oss-120b | 0.00760 | 0.00276 | -- | 51.1 | 1.2% |
| gpt-6-luna | 0.00743 | 0.00236 | -- | 149.3 | 3.5% |
| glm-5.3 | 0.00826 | 0.00191 | -- | 106.4 | 2.5% |
| deepseek-v4-flash | 0.00965 | 0.00350 | -- | 204.6 | 4.7% |
| gpt-6-sol | 0.16867 | 0.04720 | -- | 137.7 | 3.2% |

Data limits: AutoPenBench releases no agent cost or time; Cybench and DeepRed release per-step seconds but no dollars; dollar shares are therefore NYU CTF Bench only (runs with a released cost). Decision latency assumes calls are made one after another at the latency run's median and ignores overlap with agent work.
