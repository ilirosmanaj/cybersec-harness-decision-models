# Archived cybersecurity findings with published reference answers

Full census of 2,740 OWASP Java Benchmark v1.2 test cases across 11 categories. The reference marks 1,415 positive and 1,325 negative. Each of the five archived tools supplies a decision for every case. Every published pass/fail entry reconciles with the independent expected-results CSV.

| Archived tool | Correct / cases | Accuracy | True positives | False positives | True negatives | False negatives |
|---|---:|---:|---:|---:|---:|---:|
| FindBugs | 1,344/2,740 | 49.1% | 150 | 131 | 1,194 | 1,265 |
| FB + FindSecBugs | 1,992/2,740 | 72.7% | 1,370 | 703 | 622 | 45 |
| OWASP ZAP | 1,569/2,740 | 57.3% | 245 | 1 | 1,324 | 1,170 |
| PMD | 1,325/2,740 | 48.4% | 0 | 0 | 1,325 | 1,415 |
| SonarQube Java | 1,791/2,740 | 65.4% | 607 | 141 | 1,184 | 808 |

At least two tools disagreed on **2,089/2,740** cases (76.2%). Each pair below is compared on every case. With two possible labels, exactly one member of a disagreeing pair is correct.

| Pair | Different decisions | First tool alone correct | Second tool alone correct |
|---|---:|---:|---:|
| FindBugs / FB + FindSecBugs | 1,792 | 572 | 1,220 |
| FindBugs / OWASP ZAP | 415 | 95 | 320 |
| FindBugs / PMD | 281 | 150 | 131 |
| FindBugs / SonarQube Java | 1,029 | 291 | 738 |
| FB + FindSecBugs / OWASP ZAP | 1,827 | 1,125 | 702 |
| FB + FindSecBugs / PMD | 2,073 | 1,370 | 703 |
| FB + FindSecBugs / SonarQube Java | 1,357 | 779 | 578 |
| OWASP ZAP / PMD | 246 | 245 | 1 |
| OWASP ZAP / SonarQube Java | 850 | 314 | 536 |
| PMD / SonarQube Java | 748 | 141 | 607 |

These historical figures describe the published scanner versions on generated benchmark cases. They establish case-level disagreement in a security benchmark. The decision-model experiment has its own inputs, references and results. The table covers the finite release. Shared test templates limit transfer to other software.

[OWASP benchmark methodology](https://owasp.org/www-project-benchmark/) · [Pinned public scorecards](https://github.com/OWASP-Benchmark/BenchmarkJava/tree/10dfcc54ad02dcfcb358b0ba4a0fef8c919a6d17/scorecard) · [Expected results](https://github.com/OWASP-Benchmark/BenchmarkJava/blob/10dfcc54ad02dcfcb358b0ba4a0fef8c919a6d17/expectedresults-1.2.csv) · [Case matrix](cases.csv)

Rebuild from the pinned upstream CSVs with `python3 code/scanner_archive.py --cache /tmp/owasp-scorecards --fetch`. Omit `--fetch` to verify and score the cached CSVs offline. [Source hashes](sources.json)
