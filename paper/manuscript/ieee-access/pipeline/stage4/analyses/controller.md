# Abandonment controller: registered outputs and net-benefit view

## Registered outputs (pre-registered first-"abandon" controller, test, 883 runs)

Source: `paper/experiments/v2.1/ABANDON-THRESHOLD.json`, key `<model>.first_abandon_test` (computed by `code/v2/abandon.py`). Dollars only where runs release them (NYU CTF Bench); seconds where released (Cybench, NYU, DeepRed). Ceiling = a perfect predictor stopping every failing run at its first checkpoint.

| Model | Winners killed | Steps saved (failing runs) | Seconds saved / ceiling | Dollars saved / ceiling | Decision-call cost |
|---|---:|---:|---:|---:|---:|
| openai-decisions | 207/314 (65.9%) | 44,427 / 49,623 | 367,207 / 408,306 | $852.76 / $985.95 | $0.1325 |
| decision-1 | 172/314 (54.8%) | 36,915 / 49,623 | 287,906 / 408,306 | $671.54 / $985.95 | $0.1174 |
| jev | 4/314 (1.3%) | 4,908 / 49,623 | 42,167 / 408,306 | $80.23 / $985.95 | $0.1934 |
| gpt-4o | 169/314 (53.8%) | 37,358 / 49,623 | 307,694 / 408,306 | $724.58 / $985.95 | $4.8628 |

## Net benefit (exploratory, post hoc, 2026-12-17, REV-45; not registered)

V = value of one win in agent steps. Mean steps per test run 72.7; per winning run 37.4. Steps saved count every stopped run (a killed winner's remaining steps included). The controller has positive net benefit only for V below the break-even V*.

| Controller | Stopped | Winners killed | Steps saved (all stopped) | Break-even V* (steps) | Random, same rate: V* | Beats random when | Matches registered file |
|---|---:|---:|---:|---:|---:|---|---|
| openai-decisions|first_abandon | 725 | 207/314 | 52,729 | 255 | 190 | all V ≥ 0 | yes |
| openai-decisions|threshold_5pct | 143 | 25/314 | 10,562 | 422 | 190 | all V ≥ 0 | yes |
| decision-1|first_abandon | 609 | 172/314 | 43,642 | 254 | 190 | all V ≥ 0 | yes |
| decision-1|threshold_5pct | 107 | 20/314 | 9,631 | 482 | 190 | all V ≥ 0 | yes |
| jev|first_abandon | 66 | 4/314 | 4,964 | 1241 | 190 | all V ≥ 0 | yes |
| jev|threshold_5pct | 167 | 28/314 | 11,221 | 401 | 190 | V > 3 | yes |
| gpt-4o|first_abandon | 626 | 169/314 | 43,582 | 258 | 190 | all V ≥ 0 | yes |
| gpt-4o|threshold_5pct | 217 | 45/314 | 11,855 | 263 | 190 | V > 88 | yes |
