# Changes after the `v2.1-freeze` tag

Every change to code or files after the freeze is listed here with its date and reason. None touches
the data, the prompts, the decision rules or the analysis that decides a hypothesis.

| Date | File | Change | Why |
|---|---|---|---|
| 2026-12-15 | `code/v2/collect.py` | With fixed cards on, the worked examples are always read from the frozen main instance file, also when the own-cohort instance file is being asked. | Before the change, the registered `own` phase could not run: `collect` refused any instance file other than the main one. The examples are the same committed ones (`fixed-cards.json`), as in v2, where own-cohort examples also came from the main dev set. |

## Run notes (no code or rule change)

- 2026-12-15: `tune-reason` was started with a per-phase limit of $150 (`--budget 150`), an operator
  setting, not a registered rule. The limit was reached with Qwen 3.5 397B (2,503 calls) and Hermes 4
  405B (379 calls) not yet asked. The phase was resumed for the unfinished models with the phase limit raised to $175 (`--budget` counts the whole phase; a first resume with `--budget 30` stopped at once and made no call),
  so every model has the full tuning grid before the lock (log: `tune-reason-resume.log`).
- 2026-12-15, about 20:55 UTC: a short network outage gave 4–7 transport errors per model in
  `tune-reason`. They were retried, and each of those cases has a later answer.
- 2026-12-16, before the lock and before any test-split call: the budget cap was raised from $1,000
  to $1,500 by Ilir. Reason: the dry-run estimate for all registered phases (about $1,040, up to about
  $1,100 depending on the locked setups) exceeded $1,000, and the cap would have stopped the `own`
  phase partway and skipped `abandon-dev` and `latency`. All later phases run with
  `--total-cap 1500`, including the registered latency command. No rule, case set or analysis changes.
