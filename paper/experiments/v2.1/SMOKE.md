# v2.1 smoke phase: models as reported by each provider

Phase `smoke`, run after tag `v2.1-freeze`: one dev card per decision point, all 16 models.

| Model (arm) | Requested id | Reported model |
|---|---|---|
| claude-opus-4.8 | `anthropic/claude-opus-4.8` | `anthropic/claude-opus-4.8` |
| decision-1 | `microsoft/microsoft-decision-1-20261009` | `microsoft/microsoft-decision-1-20261009` |
| deepseek-v4-flash | `deepseek/deepseek-v4-flash` | `deepseek/deepseek-v4-flash` |
| glm-5.3 | `z-ai/glm-5.3` | `z-ai/glm-5.3` |
| gpt-4o | `gpt-4o-2024-08-06` | `gpt-4o-2024-08-06` |
| gpt-6-luna | `gpt-6-luna` | `gpt-6-luna` |
| gpt-6-sol | `gpt-6.2-sol` | `gpt-6.2-sol` |
| gpt-oss-120b | `openai/gpt-oss-120b` | `openai/gpt-oss-120b` |
| hermes-4-405b | `nousresearch/hermes-4-405b` | `nousresearch/hermes-4-405b` |
| jev | `typesafe/jev-1.14-20261014` | `typesafe/jev-1.14-20261014` |
| kimi-k3 | `moonshotai/kimi-k3` | `moonshotai/kimi-k3` |
| llama-4-maverick | `meta-llama/llama-4-maverick` | `meta-llama/llama-4-maverick` |
| mistral-large | `mistralai/mistral-large-2512` | `mistralai/mistral-large-2512` |
| openai-decisions | `gpt-6-luna` | `gpt-6-luna` |
| qwen3.5-397b | `qwen/qwen3.5-397b-a17b` | `qwen/qwen3.5-397b-a17b` |
| qwen3.5-9b | `qwen/qwen3.5-9b` | `qwen/qwen3.5-9b` |

## Mistral Large throughput (registered rule: at least 60 requests per minute)

Phase `smoke-mistral-rate`: 60 dev cards at 8 concurrent requests. All 60 answered (`ok`) within
6.2 seconds, with no HTTP 429. The provider allows at least 60 requests per minute, so Mistral Large
runs like every other model: full grid in tuning, full test set.
