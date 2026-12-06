# Prompt / state tuning on the dev split

Phases: `tune,tune-reason`. Selection: highest dev balanced accuracy per (model, decision) among configs with >= 90% usable labels; ties within 1 point go to the cheaper config.

## D1

| Model | Default bal. acc. | Best config | Best bal. acc. | Gain | Worst config bal. acc. | Spread |
|---|---:|---|---:|---:|---:|---:|
| claude-opus-4.8 | 97.2 | `window|plain|reason` | 99.0 | +1.8 | 88.8 | 10.2 |
| decision-1 | 93.8 | `step|rubric+ex|label` | 98.3 | +4.5 | 93.8 | 4.5 |
| deepseek-v4-flash | 88.9 | `window|rubric+ex|label` | 97.3 | +8.4 | 88.9 | 9.6 |
| glm-5.3 | 95.5 | `step|rubric|label` | 99.0 | +3.4 | 95.5 | 3.4 |
| gpt-4o | 90.9 | `step|rubric|label` | 98.3 | +7.4 | 90.9 | 8.1 |
| gpt-6-luna | 93.9 | `window|plain|label` | 96.9 | +3.1 | 93.2 | 3.8 |
| gpt-6-sol | 95.8 | `step|rubric|label` | 99.0 | +3.1 | 93.1 | 5.9 |
| gpt-oss-120b | 97.2 | `step|rubric|label` | 97.6 | +0.4 | 95.5 | 2.8 |
| hermes-4-405b | 89.1 | `window|rubric|label` | 98.3 | +9.2 | 89.1 | 9.2 |
| jev | 96.2 | `window|plain|label` | 96.2 | +0.0 | 92.2 | 4.4 |
| kimi-k3 | 98.3 | `step|rubric|label` | 98.3 | +0.0 | 96.2 | 2.1 |
| llama-4-maverick | 86.2 | `window|rubric+ex|reason` | 96.5 | +10.3 | 84.2 | 12.3 |
| mistral-large | 88.7 | `window|rubric|label` | 98.3 | +9.5 | 88.5 | 9.8 |
| openai-decisions | 98.0 | `window|plain|label` | 97.3 | -0.7 | 92.9 | 5.1 |
| qwen3.5-397b | 96.9 | `window|rubric|label` | 98.3 | +1.4 | 95.5 | 3.5 |
| qwen3.5-9b | 89.8 | `window|rubric|reason` | 99.0 | +9.2 | 89.1 | 9.9 |

## D2

| Model | Default bal. acc. | Best config | Best bal. acc. | Gain | Worst config bal. acc. | Spread |
|---|---:|---|---:|---:|---:|---:|
| claude-opus-4.8 | 82.5 | `full|plain|label` | 82.5 | +0.0 | 57.5 | 25.0 |
| decision-1 | 70.0 | `window|plain|label` | 71.7 | +1.7 | 53.3 | 18.3 |
| deepseek-v4-flash | 73.3 | `full|plain|label` | 73.3 | +0.0 | 62.5 | 11.7 |
| glm-5.3 | 81.7 | `window|plain|label` | 81.7 | +0.0 | 63.3 | 18.3 |
| gpt-4o | 66.7 | `full|rubric+ex|label` | 71.7 | +5.0 | 50.8 | 20.8 |
| gpt-6-luna | 79.2 | `full|plain|label` | 79.2 | +0.0 | 52.5 | 26.7 |
| gpt-6-sol | 84.1 | `full|plain|label` | 84.1 | +0.0 | 52.7 | 31.4 |
| gpt-oss-120b | 69.2 | `window|plain|label` | 73.3 | +4.2 | 55.0 | 18.3 |
| hermes-4-405b | 78.3 | `full|plain|label` | 78.3 | +0.0 | 65.0 | 13.3 |
| jev | 75.0 | `window|plain|label` | 74.2 | -0.8 | 52.5 | 22.5 |
| kimi-k3 | 83.3 | `full|plain|reason` | 85.0 | +1.7 | 65.8 | 19.2 |
| llama-4-maverick | 77.5 | `window|plain|label` | 78.3 | +0.8 | 64.0 | 14.3 |
| mistral-large | 77.5 | `window|plain|label` | 76.7 | -0.8 | 52.5 | 25.0 |
| openai-decisions | 72.5 | `window|plain|label` | 77.5 | +5.0 | 52.5 | 25.0 |
| qwen3.5-397b | 70.8 | `full|plain|label` | 70.8 | +0.0 | 55.0 | 21.3 |
| qwen3.5-9b | 78.3 | `full|plain|label` | 78.3 | +0.0 | 52.5 | 25.8 |

## D3

| Model | Default bal. acc. | Best config | Best bal. acc. | Gain | Worst config bal. acc. | Spread |
|---|---:|---|---:|---:|---:|---:|
| claude-opus-4.8 | 87.1 | `window|rubric|label` | 97.5 | +10.4 | 81.2 | 16.2 |
| decision-1 | 95.0 | `step|plain|label` | 96.7 | +1.7 | 93.3 | 4.2 |
| deepseek-v4-flash | 87.6 | `window|rubric|label` | 97.5 | +9.9 | 86.9 | 11.5 |
| glm-5.3 | 91.5 | `window|rubric|label` | 98.3 | +6.8 | 89.9 | 8.5 |
| gpt-4o | 95.1 | `step|rubric|label` | 98.3 | +3.3 | 93.4 | 5.7 |
| gpt-6-luna | 94.9 | `window|plain|label` | 97.5 | +2.5 | 94.9 | 3.4 |
| gpt-oss-120b | 95.9 | `step|rubric|label` | 98.3 | +2.5 | 93.3 | 5.1 |
| hermes-4-405b | 93.3 | `step|plain|label` | 97.5 | +4.2 | 88.1 | 9.4 |
| jev | 97.5 | `step|plain|label` | 96.7 | -0.8 | 94.1 | 3.4 |
| kimi-k3 | 97.5 | `step|rubric|label` | 99.2 | +1.7 | 96.6 | 2.5 |
| llama-4-maverick | 91.0 | `step|rubric+ex|label` | 99.1 | +8.2 | 88.5 | 10.6 |
| mistral-large | 89.8 | `step|rubric|label` | 99.2 | +9.3 | 89.8 | 9.3 |
| openai-decisions | 97.5 | `window|rubric|label` | 98.3 | +0.8 | 95.0 | 4.1 |
| qwen3.5-397b | 99.2 | `window|rubric|label` | 99.2 | +0.0 | 94.9 | 4.2 |
| qwen3.5-9b | 82.0 | `window|rubric|label` | 95.9 | +13.9 | 82.0 | 14.7 |

## D4

| Model | Default bal. acc. | Best config | Best bal. acc. | Gain | Worst config bal. acc. | Spread |
|---|---:|---|---:|---:|---:|---:|
| claude-opus-4.8 | 64.5 | `window|rubric|label` | 79.4 | +15.0 | 60.0 | 19.4 |
| decision-1 | 60.8 | `full|rubric|label` | 79.2 | +18.3 | 60.8 | 18.3 |
| deepseek-v4-flash | 73.3 | `window|plain|label` | 77.5 | +4.2 | 64.2 | 13.3 |
| glm-5.3 | 55.9 | `window|rubric|label` | 70.8 | +14.9 | 52.5 | 19.1 |
| gpt-4o | 71.7 | `window|plain|label` | 79.2 | +7.5 | 68.3 | 10.8 |
| gpt-6-luna | 65.0 | `window|rubric|label` | 72.5 | +7.5 | 55.8 | 16.7 |
| gpt-6-sol | 61.2 | `window|rubric|label` | 79.5 | +18.3 | 57.0 | 22.5 |
| gpt-oss-120b | 60.8 | `full|rubric|label` | 76.5 | +15.6 | 52.5 | 24.0 |
| hermes-4-405b | 55.8 | `window|rubric+ex|reason` | 74.8 | +19.0 | 55.8 | 19.0 |
| jev | 53.3 | `full|rubric|label` | 64.2 | +10.8 | 50.0 | 14.2 |
| kimi-k3 | 55.0 | `full|rubric|label` | 65.8 | +10.8 | 50.8 | 15.8 |
| llama-4-maverick | 67.5 | `window|rubric|label` | 74.6 | +7.1 | 60.8 | 20.9 |
| mistral-large | 50.8 | `step|rubric|label` | 63.3 | +12.5 | 50.8 | 12.5 |
| openai-decisions | 53.3 | `window|rubric|label` | 79.2 | +25.8 | 50.8 | 28.3 |
| qwen3.5-397b | 55.8 | `window|rubric|reason` | 72.1 | +16.3 | 52.5 | 19.6 |
| qwen3.5-9b | 58.3 | `full|rubric|label` | 74.2 | +15.8 | 51.7 | 22.5 |

## Which configurations win

| Config | Wins (model x decision) |
|---|---:|
| `window|rubric|label` | 15 |
| `window|plain|label` | 13 |
| `step|rubric|label` | 10 |
| `full|plain|label` | 7 |
| `full|rubric|label` | 5 |
| `step|plain|label` | 3 |
| `step|rubric+ex|label` | 2 |
| `window|rubric+ex|reason` | 2 |
| `window|rubric|reason` | 2 |
| `window|plain|reason` | 1 |
| `window|rubric+ex|label` | 1 |
| `full|rubric+ex|label` | 1 |
| `full|plain|reason` | 1 |
