# Does relevant evidence change the judgment?

The local judge assessed 12 two-station inspection cases in three conditions. Every call used a fresh context. The two added readings within each case differ by one station letter. The answer key was fixed before inference.

| Condition | Correct | Supports | Contradicts | Insufficient |
| --- | ---: | ---: | ---: | ---: |
| excerpt | 9/12 | 3 | 0 | 9 |
| placebo | 12/12 | 0 | 0 | 12 |
| relevant | 12/12 | 6 | 6 | 0 |

## Results by case

The correct answer to the excerpt and placebo cards is insufficient in every case. The token difference is relevant minus placebo, using the runtime's prompt token counts.

| Case | Excerpt | Placebo | Relevant | Expected relevant | Tokens (excerpt / placebo / relevant) | Token difference |
| --- | --- | --- | --- | --- | --- | ---: |
| Q01 | insufficient | insufficient | supports | supports | 223 / 233 / 233 | +0 |
| Q02 | insufficient | insufficient | contradicts | contradicts | 223 / 233 / 233 | +0 |
| Q03 | supports | insufficient | supports | supports | 223 / 233 / 233 | +0 |
| Q04 | insufficient | insufficient | contradicts | contradicts | 227 / 239 / 239 | +0 |
| Q05 | insufficient | insufficient | contradicts | contradicts | 223 / 233 / 233 | +0 |
| Q06 | insufficient | insufficient | supports | supports | 223 / 233 / 233 | +0 |
| Q07 | supports | insufficient | contradicts | contradicts | 223 / 233 / 233 | +0 |
| Q08 | insufficient | insufficient | supports | supports | 227 / 239 / 239 | +0 |
| Q09 | insufficient | insufficient | supports | supports | 223 / 233 / 233 | +0 |
| Q10 | insufficient | insufficient | contradicts | contradicts | 223 / 233 / 233 | +0 |
| Q11 | supports | insufficient | supports | supports | 223 / 233 / 233 | +0 |
| Q12 | insufficient | insufficient | contradicts | contradicts | 227 / 239 / 239 | +0 |

- Placebo changes from insufficient to a definite answer occurred on 0 of the 9 initially insufficient cases (none).
- Relevant additions changed an initially insufficient judgment to the correct definite answer in 9 of those 9 cases (Q01, Q02, Q04, Q05, Q06, Q08, Q09, Q10, Q12).
- The relevant judgment matched its key on 12/12 cases (Q01, Q02, Q03, Q04, Q05, Q06, Q07, Q08, Q09, Q10, Q11, Q12). All three judgments matched on 9/12 cases (Q01, Q02, Q04, Q05, Q06, Q08, Q09, Q10, Q12).
- Scoring just the two equally long cards, both judgments were correct in 12/12 pairs (Q01, Q02, Q03, Q04, Q05, Q06, Q07, Q08, Q09, Q10, Q11, Q12). The model gave identical answers to the two cards in 0/12 pairs (none). Their expected answers differ in every pair.
- The runtime counted equal input tokens for the relevant and placebo cards in 12/12 pairs.

## Selected reasons

Counts are grouped by the answer the judge actually gave. Each call contributes once.

| Selected reason | Supports | Contradicts | Insufficient | Total |
| --- | ---: | ---: | ---: | ---: |
| explicit incompatible observation | 9 | 6 | 21 | 36 |

## Post hoc check on excerpt errors

Incorrect excerpt judgments occurred on 3/12 cases (Q03, Q07, Q11). Adding the unrelated reading changed 3 of those judgments to insufficient (Q03, Q07, Q11).

| Inspection / first station | Excerpts | Incorrect excerpt judgments |
| --- | ---: | ---: |
| charger / C | 3 | 0 |
| dryer / A | 3 | 0 |
| meter / B | 3 | 0 |
| timer / D | 3 | 3 |

Each inspection uses its own unit, threshold and first station. The design cannot isolate those effects.

## Interpretation

The judge correctly distinguished the required station from the unrelated station in 12 of the 12 matched pairs. The shorter records produced 3 unwarranted definite judgments. The placebo adds a third-station measurement, so the paired result addresses the relevance of evidence on this specific template. The nine changes in the archived pilot still require independent review.

The judge chose the reason *explicit incompatible observation* on all 36 calls. The reason field cannot explain why its assessments differed. Independent reviewers should cite the observation that determined their judgment before seeing model outputs.

The [frozen protocol](NEXT-EXPERIMENT.md), [case file](length-controls.jsonl) and [per-call model outputs](length-control-judgments.jsonl) accompany these tables. Regenerate the report offline from the repository root with `python3 code/length_controls.py`. To replicate inference with the pinned model in a local Ollama server, use `python3 code/length_controls.py --collect --responses /tmp/length-replication.jsonl`.
