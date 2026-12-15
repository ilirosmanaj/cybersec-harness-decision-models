# Changes after the `v2.1-freeze` tag

Every change to code or files after the freeze is listed here with its date and reason. None touches
the data, the prompts, the decision rules or the analysis that decides a hypothesis.

| Date | File | Change | Why |
|---|---|---|---|
| 2026-12-15 | `code/v2/collect.py` | With fixed cards on, the worked examples are always read from the frozen main instance file, also when the own-cohort instance file is being asked. | Before the change, the registered `own` phase could not run: `collect` refused any instance file other than the main one. The examples are the same committed ones (`fixed-cards.json`), as in v2, where own-cohort examples also came from the main dev set. |
