# Matched documentary dry run

20 frozen documentary cases from 4 runs and 17 run-specific tasks. 80 hosted attempts and 20 local evaluations.

| Arm | Valid / cases | Attempts | Known USD subtotal | Cases with complete cost | Mean USD / attempted case | p50 s | p95 s | Timed cases |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| claude | 0/20 | 20 | 0.022002000 | 8/20 | — | 1.915 | 4.292 | 20/20 |
| openai | 20/20 | 20 | 0.000533200 | 20/20 | 0.000026660 | 0.343 | 2.441 | 20/20 |
| decision-1 | 20/20 | 20 | 0.000171024 | 20/20 | 0.000008551 | 0.423 | 0.762 | 20/20 |
| jev | 20/20 | 20 | 0.000411768 | 20/20 | 0.000020588 | 0.290 | 0.396 | 20/20 |
| constant | 20/20 | 20 | 0.000000000 | 20/20 | 0.000000000 | 0.000000313 | 0.000000690 | 20/20 |

The subtotal adds known charges, including charges on failed calls. The mean requires full cost coverage. Type 7 quantiles use summed request times per case, including retries. Small samples give an unstable p95. Local timing measures the constant assignment and excludes file I/O. Its API charge is zero.

| Arm | Final dispositions | Predictions | Cost basis by attempt |
|---|---|---|---|
| claude | invalid-label 6, refusal 14 | — | provider-reported 8, unavailable 12 |
| openai | ok 20 | insufficient 9, supports 11 | list-price estimate 20 |
| decision-1 | ok 20 | insufficient 12, supports 8 | provider-reported 20 |
| jev | ok 20 | insufficient 5, supports 15 | provider-reported 20 |
| constant | ok 20 | insufficient 20 | local API charge 20 |

| Arm | Returned model | Reported provider | Attempts with usage | Input tokens | Output tokens | Valid probability vectors |
|---|---|---|---:|---:|---:|---:|
| claude | anthropic/claude-sonnet-5.5 | Anthropic | 8/20 | 2311 | 1738 | 0 |
| openai | gpt-6-luna | — | 20/20 | 5332 | 0 | 20 |
| decision-1 | microsoft/microsoft-decision-1-20261009 | Azure | 20/20 | 4072 | 20 | 20 |
| jev | typesafe/jev-1.14-20261014 | TypeSafe | 20/20 | 9804 | 875 | 20 |
| constant | — | local | 0/20 | — | — | 0 |

Token totals cover attempts with usage in the original response. OpenAI used its direct Decisions endpoint.

OpenAI estimates apply the standard short-input Decisions prices to recorded tokens, including cache reads and writes where reported. All monetary values are USD per documentary assessment or sums of those values. [Decisions pricing](https://developers.openai.com/api/docs/guides/decisions) · [Model and cache pricing](https://developers.openai.com/api/docs/models/gpt-6-luna)

## Ratios against Claude

Ratios divide Claude's value by the comparator's. The cost target is 10× and the median time target is 5×. A lower bound uses only known nonnegative Claude charges over all cards and a complete comparator denominator. Latency ratios require complete measurement in both arms.

| Comparator | Cost ratio | Median latency ratio |
|---|---:|---:|
| openai | ≥ 41.26× | 5.58× |
| decision-1 | ≥ 128.64× | 4.52× |
| jev | ≥ 53.43× | 6.60× |

## Label disagreement

Only cases with valid labels from both arms enter this comparison. Disagreement measures output variation. Accuracy requires an independent reference.

| Pair | Different / jointly valid |
|---|---:|
| claude vs openai | 0/0 |
| claude vs decision-1 | 0/0 |
| claude vs jev | 0/0 |
| claude vs constant | 0/0 |
| openai vs decision-1 | 7/20 |
| openai vs jev | 6/20 |
| openai vs constant | 11/20 |
| decision-1 vs jev | 7/20 |
| decision-1 vs constant | 8/20 |
| jev vs constant | 15/20 |

## Reference quality

Independent paired ratings 0/20. Exact pre-adjudication agreement 0/0 (unavailable).
Resolved reference labels 0/20, including 0 resolved through adjudication. Paired cases still unresolved 0. Cases without paired ratings 20.

Accuracy, false support, and paired quality differences are unavailable.

## Pilot interpretation

The three decision services disagreed on six or seven of the same 20 cards per pairing. None selected contradicts. Claude's text interface yielded zero usable predictions, so its latency and cost cover failed assessments. The six invalid-label responses had a normal stop recorded by the provider. The frozen journal does not contain their response text.

On one separate post-pilot inventory control, Claude returned supports against an expected supports. This call cost $0.000450 and is excluded from the 80 hosted attempts. [Control record](interface-control.json) · [Protocol and limitations](../MATCHED-EVIDENCE-DESIGN.md)
