# Study v2.1: exploratory sensitivity analyses

Post hoc (written 2026-12-16, after the results and the re-audit). Not registered; no verdict uses it. Registered results are in `RESULTS.md`.

## A. Same prompt for both sides (every model under the default configuration `full|plain|label`)

| Comparison | Registered (locked configs) | Both under the default | 95% CI | 90% CI |
|---|---:|---:|---|---|
| H5: openai-decisions − gpt-6-luna, mean over D1–D4 | -0.6 | -0.6 | [-2.2, +0.9] | [-1.9, +0.7] (inside ±3) |
| H5: decision-1 − qwen3.5-9b, mean over D1–D4 | -2.4 | +0.9 | [-1.2, +2.9] | [-0.9, +2.5] (inside ±3) |
| H2 (D2): kimi-k3 − openai-decisions | +4.0 | +4.3 | [+1.9, +6.7] | [+2.3, +6.4] |
| H2 (D2): kimi-k3 − decision-1 | +12.0 | +5.5 | [+2.7, +8.3] | [+3.1, +7.9] |
| H2 (D2): kimi-k3 − jev | +2.0 | +2.0 | [+0.0, +3.8] | [+0.3, +3.5] |

Positive means the first-named model is better.

## B. Provider routing (OpenRouter models, test set, locked configuration)

| Model | Hosts | Main host (share of answers) | Other hosts | BA registered | BA on main host only | n main host |
|---|---:|---|---|---:|---:|---:|
| decision-1 D1 | 1 | Azure (100%) |  | 92.5 | 92.5 | 1348 |
|  D2 |  |  |  | 67.6 | 67.6 | 1277 |
|  D3 |  |  |  | 91.3 | 91.3 | 1878 |
|  D4 |  |  |  | 54.5 | 54.5 | 2197 |
| jev D1 | 1 | TypeSafe (100%) |  | 93.5 | 93.5 | 1348 |
|  D2 |  |  |  | 77.5 | 77.5 | 1277 |
|  D3 |  |  |  | 92.0 | 92.0 | 1878 |
|  D4 |  |  |  | 52.7 | 52.7 | 2197 |
| qwen3.5-9b D1 | 6 | PrimeIntellect (84%) | Darkbloom 9%, Parasail 4%, Together 2% … | 95.0 | 95.0 | 1248 |
|  D2 |  |  |  | 76.4 | 77.4 | 1046 |
|  D3 |  |  |  | 92.0 | 91.9 | 1397 |
|  D4 |  |  |  | 53.6 | 53.8 | 1788 |
| deepseek-v4-flash D1 | 6 | Cohere (46%) | DeepInfra 45%, Baidu 5%, SiliconFlow 3% … | 95.5 | 96.9 | 668 |
|  D2 |  |  |  | 77.9 | 78.4 | 627 |
|  D3 |  |  |  | 93.2 | 93.8 | 860 |
|  D4 |  |  |  | 55.4 | 59.3 | 802 |
| kimi-k3 D1 | 20 | Wafer (31%) | Particle AI 14%, River 10%, Amazon Bedrock 10% … | 95.6 | 96.5 | 425 |
|  D2 |  |  |  | 79.5 | 77.0 | 361 |
|  D3 |  |  |  | 96.5 | 96.0 | 580 |
|  D4 |  |  |  | 52.1 | 53.1 | 686 |
| glm-5.3 D1 | 31 | Wafer (39%) | Decart 18%, Tenstorrent 9%, ModelRun 7% … | 94.7 | 93.7 | 547 |
|  D2 |  |  |  | 80.0 | 79.8 | 554 |
|  D3 |  |  |  | 91.5 | 92.4 | 826 |
|  D4 |  |  |  | 53.7 | 53.9 | 715 |
| qwen3.5-397b D1 | 4 | Parasail (57%) | DeepInfra 28%, StreamLake 14%, Alibaba 1% | 95.0 | 95.3 | 684 |
|  D2 |  |  |  | 81.3 | 78.8 | 465 |
|  D3 |  |  |  | 94.0 | 94.1 | 1046 |
|  D4 |  |  |  | 56.3 | 55.0 | 1516 |
| llama-4-maverick D1 | 1 | Parasail (100%) |  | 95.7 | 95.7 | 1347 |
|  D2 |  |  |  | 75.3 | 75.3 | 1232 |
|  D3 |  |  |  | 96.0 | 96.0 | 1878 |
|  D4 |  |  |  | 53.7 | 53.7 | 2172 |
| mistral-large D1 | 2 | Amazon Bedrock (81%) | Mistral 19% | 94.2 | 94.2 | 1311 |
|  D2 |  |  |  | 77.2 | 77.7 | 979 |
|  D3 |  |  |  | 92.9 | 92.4 | 1500 |
|  D4 |  |  |  | 53.2 | 54.2 | 1608 |
| gpt-oss-120b D1 | 13 | Google (28%) | Crusoe 24%, PrimeIntellect 15%, AkashML 14% … | 93.1 | 93.2 | 404 |
|  D2 |  |  |  | 74.1 | 75.0 | 251 |
|  D3 |  |  |  | 90.4 | 89.9 | 528 |
|  D4 |  |  |  | 56.8 | 53.4 | 664 |
| hermes-4-405b D1 | 1 | Nebius (100%) |  | 92.6 | 92.6 | 1343 |
|  D2 |  |  |  | 74.7 | 74.7 | 1277 |
|  D3 |  |  |  | 90.2 | 90.2 | 1868 |
|  D4 |  |  |  | 54.7 | 54.7 | 2182 |
| claude-opus-4.8 D1 | 1 | Claude Platform on AWS (100%) |  | 93.9 | 93.9 | 1328 |
|  D2 |  |  |  | 77.5 | 77.5 | 1256 |
|  D3 |  |  |  | 93.2 | 93.2 | 1859 |
|  D4 |  |  |  | 58.9 | 58.9 | 2173 |

Hosts are read from the `provider` field of each response. The share is over answered test cases under the locked configuration, all decision points together.

## C. Bootstrap seed (H1 and H3 under 21 seeds: the registered 21031 and 1–20)

| Quantity | Bar | Registered seed | Min over seeds | Max over seeds | Seeds that change the verdict |
|---|---|---:|---:|---:|---:|
| H1 D1 upper bound (best LLM − best decision model) | < 5 | 5.12 | 4.81 | 5.17 | 12 of 20 |
| H1 D3 upper bound (best LLM − best decision model) | < 5 | 13.27 | 13.01 | 13.73 | 0 of 20 |
| H3 highest D4 upper bound | ≤ 70 | 66.91 | 66.87 | 67.40 | 0 of 20 |

H1 on D1 holds only if the upper bound is below 5 on D1 and on D3; D3 is far above 5 under every seed, so H1 cannot flip through the seed.

