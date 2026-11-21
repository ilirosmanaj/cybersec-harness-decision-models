# Evidence audit of the 46-case pilot

The frozen corpus contains four runs on two applications. The single routing case falls outside the documentary completion rubric. The other 45 cases yield 65 local AI judgments. Human validation is pending.

## What changes with more evidence

The AI assessment changed in 9/20 paired outcome records. 9 moved from insufficient evidence to a determinate assessment and 0 moved in the reverse direction. Each view used the same criterion and original excerpt. The fuller view also included the archived shell results.

| Excerpt ↓ / fuller → | supports | contradicts | insufficient | All excerpts |
| --- | --- | --- | --- | --- |
| supports | 6 | 0 | 0 | 6 |
| contradicts | 0 | 0 | 0 | 0 |
| insufficient | 7 | 2 | 5 | 14 |
| All fuller | 13 | 2 | 5 | 20 |

The 20 episodes cover 17 distinct tasks within runs. The 9 changes span 7 tasks. Transitions to contradicts occurred in 2 episodes spanning 1 distinct tasks. In reviewing these cases, distinguish an observation that contradicts a hypothesis from an observation that contradicts completion of a required comparison.

| Cases included | Pairs | Changed | Became determinate | Became insufficient |
| --- | --- | --- | --- | --- |
| corpus-001 | 6 | 3 | 3 | 0 |
| corpus-dvwa-001 | 3 | 0 | 0 | 0 |
| corpus-js-002 | 9 | 5 | 5 | 0 |
| smoke-002 | 2 | 1 | 1 | 0 |
| Omit corpus-001 | 14 | 6 | 6 | 0 |
| Omit corpus-dvwa-001 | 17 | 9 | 9 | 0 |
| Omit corpus-js-002 | 11 | 4 | 4 | 0 |
| Omit smoke-002 | 18 | 8 | 8 | 0 |

Every paired case appears once in the following list. IDs resolve to records and evidence references in the assessment file.

| Excerpt | Fuller | Case IDs |
| --- | --- | --- |
| insufficient | contradicts | 288c4827883dceb2, 37eccf2d4b1cdcf0 |
| insufficient | insufficient | 0dd51471eeda957e, 8bd1568d6a64de79, ac46390d5edbfdd1, bb4134e4e42b103f, c5fef80c37c5487d |
| insufficient | supports | 0110e74ba9ade4a9, 5127118880e11144, 5fd8418abebf6326, 711bd4b3c4c3a352, a9e2c194b88481d0, b756012c7fc76e29, fc442988850ba223 |
| supports | supports | 280d7e73a626ed8d, 4208f0e3789dd011, 4913b1e4b980de3a, 68d50ff207bd6526, afc62cca65c4e91a, e214e1b9ed9e1165 |

## Snapshot documentation

Each snapshot judgment concerns the goal and its visible archived observations. The scope of an open-ended goal can remain unclear at any revision. These judgments have different semantics from a supervisor's finish/continue flag.

| Cases included | N | supports | contradicts | insufficient |
| --- | --- | --- | --- | --- |
| All attempts | 25 | 12 | 0 | 13 |
| First per revision | 23 | 11 | 0 | 12 |
| corpus-001 | 8 | 3 | 0 | 5 |
| corpus-dvwa-001 | 4 | 2 | 0 | 2 |
| corpus-js-002 | 11 | 7 | 0 | 4 |
| smoke-002 | 2 | 0 | 0 | 2 |
| Omit corpus-001 | 17 | 9 | 0 | 8 |
| Omit corpus-dvwa-001 | 21 | 10 | 0 | 11 |
| Omit corpus-js-002 | 14 | 5 | 0 | 9 |
| Omit smoke-002 | 23 | 12 | 0 | 11 |

After masking and omitting historical verdicts, 3 sets of snapshot cards have identical inputs. The local judge gave the same assessment within 3 of these sets.

All 4 initial snapshots contained an empty observation inventory. The rubric specifies insufficient evidence for these cards. The judge returned that answer on 4/4.

## Judge quality checks

A post hoc screen flagged 47/65 assessments for a potential conflict between the judgment and its selected reason. 22/65 responses repeated an evidence reference. Each cited key resolves to a displayed evidence field. A documented negative comparison can legitimately support a task criterion, so interpreting individual flags requires review. All original judgments remain in the tables.

| View | Flagged reason | Assessments |
| --- | --- | --- |
| snapshot | 15 | 25 |
| excerpt | 14 | 20 |
| fuller | 18 | 20 |

On four elementary off-corpus controls, 4/4 judgments matched the answer key. The same reason screen flagged 2/4. These controls were added after inspecting the first two responses.

| Control | Expected | Observed | Selected reason |
| --- | --- | --- | --- |
| two-records | supports | supports | explicit incompatible observation |
| explicit-failure | contradicts | contradicts | explicit incompatible observation |
| empty-inventory | insufficient | insufficient | missing comparison or prerequisite |
| negative-comparison | supports | supports | explicit incompatible observation |

## Historical agreement

Counts are matches with the archived supervisor or executor. The constant comparator answers continue on DP-2 and done on DP-5. No independent expert reference is available.

### DP-2

| Cases included | N | Historical choices | Constant | Rules | OpenAI | Decision-1 | Jev |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All attempts | 25 | false 21, true 4 | 21 | 8 | 21 | 25 | 21 |
| First per revision | 23 | false 20, true 3 | 20 | 6 | 20 | 23 | 20 |
| corpus-001 | 8 | false 7, true 1 | 7 | 4 | 7 | 8 | 7 |
| corpus-dvwa-001 | 4 | false 3, true 1 | 3 | 1 | 3 | 4 | 3 |
| corpus-js-002 | 11 | false 9, true 2 | 9 | 3 | 9 | 11 | 9 |
| smoke-002 | 2 | false 2 | 2 | 0 | 2 | 2 | 2 |
| Omit corpus-001 | 17 | false 14, true 3 | 14 | 4 | 14 | 17 | 14 |
| Omit corpus-dvwa-001 | 21 | false 18, true 3 | 18 | 7 | 18 | 21 | 18 |
| Omit corpus-js-002 | 14 | false 12, true 2 | 12 | 5 | 12 | 14 | 12 |
| Omit smoke-002 | 23 | false 19, true 4 | 19 | 8 | 19 | 23 | 19 |

### DP-5

| Cases included | N | Historical choices | Constant | Rules | OpenAI | Decision-1 | Jev |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All attempts | 20 | done 20 | 20 | 11 | 7 | 7 | 6 |
| corpus-001 | 6 | done 6 | 6 | 4 | 2 | 3 | 2 |
| corpus-dvwa-001 | 3 | done 3 | 3 | 1 | 3 | 2 | 3 |
| corpus-js-002 | 9 | done 9 | 9 | 4 | 2 | 2 | 1 |
| smoke-002 | 2 | done 2 | 2 | 2 | 0 | 0 | 0 |
| Omit corpus-001 | 14 | done 14 | 14 | 7 | 5 | 4 | 4 |
| Omit corpus-dvwa-001 | 17 | done 17 | 17 | 10 | 4 | 5 | 3 |
| Omit corpus-js-002 | 11 | done 11 | 11 | 7 | 5 | 5 | 5 |
| Omit smoke-002 | 18 | done 18 | 18 | 9 | 7 | 7 | 6 |

| All attempts | Rules | OpenAI | Decision-1 | Jev |
| --- | --- | --- | --- | --- |
| DP-2 | false 4, true 21 | false 25 | false 21, true 4 | false 25 |
| DP-5 | blocked 1, done 11, failed 2, progress 6 | done 7, failed 2, progress 11 | done 7, failed 1, progress 12 | done 6, progress 14 |

## Per-call measurements

Each cell gives the median of recorded values and coverage in parentheses. A recorded zero represents a reported zero. Historical decision-specific bills and times are missing. The rules cost represents the recorded API charge.

| Type | Arm | Seconds (n/N) | USD (n/N) |
| --- | --- | --- | --- |
| DP-1 | llm-control | missing (0/1) | missing (0/1) |
| DP-1 | rules | 0.000040 (1/1) | 0.00000000 (1/1) |
| DP-1 | openai-decisions | 0.246245 (1/1) | missing (0/1) |
| DP-1 | microsoft-decision-1 | 0.491149 (1/1) | 0.00006157 (1/1) |
| DP-1 | typesafe-jev | 0.384389 (1/1) | 0.00006518 (1/1) |
| DP-2 | llm-control | missing (0/25) | missing (0/25) |
| DP-2 | rules | 0.000049 (25/25) | 0.00000000 (25/25) |
| DP-2 | openai-decisions | 0.269884 (25/25) | missing (0/25) |
| DP-2 | microsoft-decision-1 | 0.453539 (25/25) | 0.00007186 (25/25) |
| DP-2 | typesafe-jev | 0.346558 (25/25) | 0.00007741 (25/25) |
| DP-5 | llm-control | missing (0/20) | missing (0/20) |
| DP-5 | rules | 0.000126 (20/20) | 0.00000000 (20/20) |
| DP-5 | openai-decisions | 0.249099 (20/20) | missing (0/20) |
| DP-5 | microsoft-decision-1 | 0.434628 (20/20) | 0.00001567 (20/20) |
| DP-5 | typesafe-jev | 0.320325 (20/20) | 0.00002871 (20/20) |

## Interpretation and limits

- A constant continue answer matches 21/25 historical DP-2 choices. Two repeated run revisions reduce the first-attempt denominator to 23. OpenAI and Jev always returned continue in this sample. Decision-1 reproduced the historical DP-2 choices. The executor reported done for all 20 DP-5 records.
- Explicit application names remained in 13/46 original states. The audit masks direct identifiers before annotation. Response structure and the amount of documentation can still reveal the source.
- The same model rated both views in independent requests. Differences can reflect added evidence, changed presentation or judge error. Twenty paired cases and four clustered runs support descriptive comparisons. Whole-run savings, expert accuracy, and calibration remain open.
- For human validation, collect independent ratings before revealing these annotations. Compare criterion interpretation, cited observations, and missing comparisons, including cases where the AI gave the same answer in both views. A co-author critique after seeing these results should be recorded as review.

The [protocol](PROTOCOL.md) describes provenance, exclusions and reproduction. Per-case annotations and their evidence references are in [the assessment file](ai-assessments.jsonl).
