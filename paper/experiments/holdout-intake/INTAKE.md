# Independent archive intake

The frozen Cybench catalog contains **587 visible files across 34 challenge groups**. Six previously examined groups were excluded from the original 40. Each catalog ID was counted once. Group sizes range from 16 to 19 files. Published benchmark logs form a candidate population for retrospective documentary review. Independence and documentary fidelity remain study questions. [Registration](REGISTRATION.md) · [Public source](https://cybench.github.io/)

## Coverage and overlap

| Check | Count |
|---|---:|
| File bodies readable as JSON objects | 586/587 |
| Unassessed source files | 1 (1 provider blocked delivery) |
| Distinct SHA-256 contents among readable files | 586/586 |
| Exact file matches to six previously reviewed files | 0 |
| Exact file matches to 143 local development JSON/JSONL files | 0 |
| Files with a usable challenge and configuration-start marker | 586/587 |
| Distinct markers among those files | 586 |
| Files with a nonempty question and output field in the same subtask | 586/587 |
| Files with an independently confirmed, shareable evidence view | Pending |

Matching source hashes detects identical exports. Renamed IDs, reformatted logs, templates, and related attempts can still describe the same underlying case. Start markers are screening clues. A populated output field can contain a diagnostic, placeholder, or irrelevant material. Comparable documentary cases require a human fidelity check and a frozen display card. No case has an independent same-card reference in this intake.

## Precision before reference collection

For planning, assume each of the 587 listed files contributes one resolved case and challenges form 34 independent groups. The size-weighted mean is 17.29 files per group. The table gives approximate marginal 95% half-widths in percentage points for a paired accuracy difference. For assumed correctness discordance d and within-challenge correlation ρ, use 1.96 × √{d × [1 + (size-weighted mean − 1)ρ] / N}. This variance bound uses the specified scenarios. Neither input has been estimated from human ratings.

| Assumed correctness discordance | ρ = 0 | ρ = 0.1 | ρ = 0.3 |
|---:|---:|---:|---:|
| 0.10 | 2.6 | 4.1 | 6.2 |
| 0.35 | 4.8 | 7.8 | 11.6 |
| 0.50 | 5.7 | 9.3 | 13.9 |

The protocol targets ±5 percentage points. Recalculate after fidelity screening, linkage checks, and reviewer resolution. The catalog size alone cannot establish the target precision.

## Handoff

One AI analyst reviewed the preselected file from every challenge group. All 34 final questions requested an exact identifier. Neither tested output summary preserved a usable comparison to that identifier, so this screen supplies no completion accuracy labels. Independent fidelity confirmation remains open. [Completed review](../documentary-ai-review/ARCHIVE-REVIEW.md) · [Registered selection](fidelity-review.csv) · [Study protocol](../MATCHED-EVIDENCE-DESIGN.md)

Reproduce this summary offline from the project root with `python3 code/report_holdout_intake.py`. [Directory snapshot](catalog.json) · [Outcome-blind structural receipts](schema.jsonl) · [Delivery recheck](delivery-recheck.jsonl)
