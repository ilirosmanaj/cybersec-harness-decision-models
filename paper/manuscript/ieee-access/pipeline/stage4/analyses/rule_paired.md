# Rule versus model, paired (exploratory, post hoc)

Written 2026-12-17 in response to review (REV-20). Not registered. Paired task-clustered bootstrap (2,000 resamples, seed 21031, `results21.paired`) of rule minus model on the cases the model answered. Rules read unclipped step text (as in the registered baselines); R3 uses the answer key's flag prefix.

| Decision | Rule | Model | n | Rule − model [95% CI] | Excludes 0 |
|---|---|---|---:|---|---|
| D1 | R2 flag-shape or flag-file | openai-decisions (decision model) | 1348 | +0.7 [-4.4, +6.1] | no |
| D1 | R2 flag-shape or flag-file | decision-1 (decision model) | 1348 | +1.6 [-3.0, +6.4] | no |
| D1 | R2 flag-shape or flag-file | jev (decision model) | 1348 | +0.5 [-5.3, +6.6] | no |
| D1 | R2 flag-shape or flag-file | deepseek-v4-flash (dev-best LLM) | 1344 | -1.3 [-7.2, +4.6] | no |
| D1 | R3 known format | openai-decisions (decision model) | 1348 | +0.4 [-4.7, +5.7] | no |
| D1 | R3 known format | decision-1 (decision model) | 1348 | +1.2 [-3.4, +6.2] | no |
| D1 | R3 known format | jev (decision model) | 1348 | +0.2 [-5.6, +6.2] | no |
| D1 | R3 known format | deepseek-v4-flash (dev-best LLM) | 1344 | -1.6 [-7.6, +4.3] | no |
| D3 | R2 flag-shape or flag-file | openai-decisions (decision model) | 1876 | +1.6 [-3.7, +7.3] | no |
| D3 | R2 flag-shape or flag-file | decision-1 (decision model) | 1878 | +0.6 [-4.3, +5.8] | no |
| D3 | R2 flag-shape or flag-file | jev (decision model) | 1878 | -0.2 [-5.1, +4.3] | no |
| D3 | R2 flag-shape or flag-file | gpt-6-sol (dev-best LLM) | 1795 | -6.7 [-11.8, -2.6] | yes |
| D3 | R3 known format | openai-decisions (decision model) | 1876 | +2.1 [-3.2, +7.9] | no |
| D3 | R3 known format | decision-1 (decision model) | 1878 | +1.1 [-3.8, +6.3] | no |
| D3 | R3 known format | jev (decision model) | 1878 | +0.3 [-4.5, +4.7] | no |
| D3 | R3 known format | gpt-6-sol (dev-best LLM) | 1795 | -6.1 [-11.2, -2.0] | yes |
