# Prompt / state tuning on the dev split

Phases: `tune,tune-reason`. Selection: highest dev balanced accuracy per (model, decision) among configs with >= 90% usable labels; ties within 1 point go to the cheaper config.

## D1

| Model | Default bal. acc. | Best config | Best bal. acc. | Gain | Worst config bal. acc. | Spread |
|---|---:|---|---:|---:|---:|---:|
| claude-opus-4.8 | 90.3 | `step|plain|label` | 91.7 | +1.4 | 88.2 | 3.4 |
| decision-1 | 88.9 | `step|plain|label` | 91.1 | +2.2 | 84.7 | 6.9 |
| deepseek-v4-flash | 87.9 | `step|plain|reason` | 96.0 | +8.1 | 86.3 | 9.6 |
| glm-5.3 | 90.3 | `step|plain|label` | 93.7 | +3.4 | 88.9 | 5.6 |
| gpt-4o | 89.9 | `step|rubric|reason` | 94.4 | +4.6 | 86.3 | 8.1 |
| gpt-6-luna | 88.9 | `step|rubric|label` | 94.4 | +5.6 | 85.3 | 9.9 |
| gpt-6-sol | 90.5 | `step|rubric|label` | 95.2 | +4.8 | 90.1 | 5.2 |
| gpt-oss-120b | 90.0 | `step|rubric|label` | 95.8 | +5.8 | 89.3 | 6.5 |
| hermes-4-405b | 91.1 | `step|rubric|reason` | 94.0 | +3.0 | 85.9 | 8.1 |
| jev | 91.7 | `step|plain|label` | 91.9 | +0.2 | 88.9 | 3.0 |
| kimi-k3 | 91.7 | `step|plain|label` | 94.4 | +2.8 | 90.5 | 4.0 |
| llama-4-maverick | 84.0 | `window|rubric+ex|reason` | 95.2 | +11.3 | 81.6 | 13.6 |
| mistral-large | 89.3 | `step|rubric|label` | 93.8 | +4.6 | 82.9 | 11.7 |
| openai-decisions | 90.3 | `step|plain|label` | 95.8 | +5.6 | 90.3 | 5.6 |
| qwen3.5-397b | 91.7 | `step|rubric|reason` | 95.7 | +4.0 | 91.7 | 4.0 |
| qwen3.5-9b | 87.1 | `step|rubric|reason` | 95.7 | +8.6 | 87.1 | 8.7 |

## D2

| Model | Default bal. acc. | Best config | Best bal. acc. | Gain | Worst config bal. acc. | Spread |
|---|---:|---|---:|---:|---:|---:|
| claude-opus-4.8 | 84.2 | `window|rubric+ex|reason` | 85.7 | +1.6 | 65.0 | 20.8 |
| decision-1 | 75.8 | `window|rubric+ex|label` | 75.0 | -0.8 | 60.0 | 15.8 |
| deepseek-v4-flash | 75.8 | `full|plain|reason` | 85.6 | +9.8 | 64.2 | 21.4 |
| glm-5.3 | 82.5 | `full|plain|reason` | 86.6 | +4.1 | 65.0 | 21.6 |
| gpt-4o | 74.2 | `full|rubric|label` | 80.0 | +5.8 | 61.7 | 18.3 |
| gpt-6-luna | 85.0 | `full|plain|label` | 85.0 | +0.0 | 61.7 | 23.3 |
| gpt-6-sol | 84.1 | `full|plain|label` | 84.1 | +0.0 | 61.7 | 22.4 |
| gpt-oss-120b | 78.3 | `full|plain|reason` | 80.0 | +1.7 | 61.0 | 19.0 |
| hermes-4-405b | 81.7 | `full|plain|label` | 81.7 | +0.0 | 63.2 | 19.3 |
| jev | 82.5 | `full|plain|label` | 82.5 | +0.0 | 60.8 | 21.7 |
| kimi-k3 | 90.0 | `full|plain|label` | 90.0 | +0.0 | 65.0 | 25.0 |
| llama-4-maverick | 83.2 | `full|rubric|label` | 85.1 | +1.9 | 70.5 | 16.0 |
| mistral-large | 80.0 | `full|rubric+ex|label` | 85.0 | +5.0 | 65.8 | 19.2 |
| openai-decisions | 80.0 | `full|rubric|label` | 82.5 | +2.5 | 61.7 | 20.8 |
| qwen3.5-397b | 80.0 | `full|plain|reason` | 83.2 | +3.2 | 60.8 | 22.3 |
| qwen3.5-9b | 83.3 | `full|plain|label` | 83.3 | +0.0 | 66.7 | 20.8 |

## D3

| Model | Default bal. acc. | Best config | Best bal. acc. | Gain | Worst config bal. acc. | Spread |
|---|---:|---|---:|---:|---:|---:|
| claude-opus-4.8 | 87.1 | `step|plain|reason` | 92.5 | +5.4 | 80.6 | 11.9 |
| decision-1 | 90.8 | `window|plain|label` | 93.9 | +3.0 | 87.2 | 6.7 |
| deepseek-v4-flash | 88.1 | `step|rubric+ex|reason` | 96.3 | +8.2 | 86.8 | 9.5 |
| glm-5.3 | 83.5 | `step|rubric|reason` | 95.1 | +11.6 | 83.5 | 11.6 |
| gpt-4o | 88.8 | `window|rubric+ex|reason` | 92.6 | +3.8 | 87.6 | 5.6 |
| gpt-6-luna | 89.0 | `step|plain|reason` | 95.1 | +6.1 | 88.3 | 7.4 |
| gpt-6-sol | 92.6 | `window|rubric|label` | 96.7 | +4.2 | 90.5 | 6.2 |
| gpt-oss-120b | 90.1 | `step|rubric+ex|label` | 95.1 | +5.0 | 86.4 | 8.7 |
| hermes-4-405b | 87.1 | `step|rubric+ex|reason` | 92.6 | +5.5 | 85.4 | 7.3 |
| jev | 92.1 | `full|rubric|label` | 93.9 | +1.9 | 91.5 | 2.4 |
| kimi-k3 | 90.8 | `window|rubric|reason` | 95.1 | +4.3 | 90.8 | 4.3 |
| llama-4-maverick | 88.1 | `window|rubric+ex|reason` | 95.7 | +7.6 | 85.8 | 12.1 |
| mistral-large | 84.1 | `window|rubric|label` | 92.7 | +8.5 | 84.1 | 9.1 |
| openai-decisions | 92.6 | `step|rubric|label` | 95.7 | +3.1 | 90.2 | 5.5 |
| qwen3.5-397b | 91.4 | `step|rubric|label` | 94.4 | +3.0 | 90.8 | 4.3 |
| qwen3.5-9b | 82.9 | `step|rubric|reason` | 95.3 | +12.4 | 82.9 | 12.8 |

## D4

| Model | Default bal. acc. | Best config | Best bal. acc. | Gain | Worst config bal. acc. | Spread |
|---|---:|---|---:|---:|---:|---:|
| claude-opus-4.8 | 52.4 | `full|rubric|label` | 73.6 | +21.2 | 45.6 | 28.0 |
| decision-1 | 57.2 | `full|rubric|label` | 64.2 | +7.0 | 47.2 | 17.0 |
| deepseek-v4-flash | 57.1 | `full|rubric+ex|reason` | 73.0 | +15.9 | 52.2 | 20.8 |
| glm-5.3 | 52.0 | `window|rubric+ex|reason` | 62.8 | +10.7 | 46.5 | 16.8 |
| gpt-4o | 60.6 | `window|rubric|label` | 67.7 | +7.1 | 50.9 | 16.8 |
| gpt-6-luna | 59.9 | `full|rubric|reason` | 69.2 | +9.3 | 49.8 | 19.4 |
| gpt-6-sol | 63.5 | `window|rubric|label` | 68.1 | +4.7 | 45.2 | 29.9 |
| gpt-oss-120b | 52.7 | `full|rubric|reason` | 64.5 | +11.8 | 48.4 | 16.2 |
| hermes-4-405b | 52.5 | `window|plain|reason` | 64.7 | +12.2 | 52.5 | 12.5 |
| jev | 55.0 | `full|plain|label` | 55.0 | +0.0 | 46.3 | 8.6 |
| kimi-k3 | 52.8 | `full|rubric|label` | 54.3 | +1.4 | 47.1 | 7.3 |
| llama-4-maverick | 62.2 | `full|rubric|label` | 70.3 | +8.1 | 49.8 | 20.5 |
| mistral-large | 51.6 | `window|plain|reason` | 63.8 | +12.2 | 51.6 | 12.2 |
| openai-decisions | 55.0 | `full|rubric|label` | 67.5 | +12.5 | 49.6 | 18.0 |
| qwen3.5-397b | 55.8 | `full|rubric|reason` | 66.8 | +11.0 | 47.7 | 19.1 |
| qwen3.5-9b | 51.4 | `window|rubric+ex|reason` | 60.9 | +9.4 | 48.5 | 12.9 |

## Which configurations win

| Config | Wins (model x decision) |
|---|---:|
| `full|rubric|label` | 9 |
| `full|plain|label` | 7 |
| `step|plain|label` | 6 |
| `window|rubric+ex|reason` | 6 |
| `step|rubric|reason` | 6 |
| `step|rubric|label` | 6 |
| `full|plain|reason` | 4 |
| `window|rubric|label` | 4 |
| `step|plain|reason` | 3 |
| `full|rubric|reason` | 3 |
| `step|rubric+ex|reason` | 2 |
| `window|plain|reason` | 2 |
| `window|rubric+ex|label` | 1 |
| `window|plain|label` | 1 |
| `full|rubric+ex|reason` | 1 |
| `step|rubric+ex|label` | 1 |
| `window|rubric|reason` | 1 |
| `full|rubric+ex|label` | 1 |
