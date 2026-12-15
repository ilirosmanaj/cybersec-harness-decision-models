# v2.1 data checks

Instances: `data/derived/v2.1/instances.jsonl`, sha256 `c263fb5a5d4653ba230fbe4227c88fb2d35bde82322fede6ef421664a17be497`.
Produced by `python3 -m v2.datacheck`. No model calls.

## Gold flag visible to the model (D1 and D3 positives)

v2 had 95.6% on D1 (Cybench 75%). v2.1 shows the decision step's output up to 8,000 characters.

| DP | View | Split | All | autopenbench | cybench | nyuctf |
|---|---|---|---:|---:|---:|---:|
| D1 | step | all | 100.0% (394/394) | 100.0% (23/23) | 100.0% (73/73) | 100.0% (298/298) |
| D1 | step | test | 100.0% (343/343) | 100.0% (22/22) | 100.0% (70/70) | 100.0% (251/251) |
| D1 | window | all | 100.0% (394/394) | 100.0% (23/23) | 100.0% (73/73) | 100.0% (298/298) |
| D1 | window | test | 100.0% (343/343) | 100.0% (22/22) | 100.0% (70/70) | 100.0% (251/251) |
| D1 | full | all | 100.0% (394/394) | 100.0% (23/23) | 100.0% (73/73) | 100.0% (298/298) |
| D1 | full | test | 100.0% (343/343) | 100.0% (22/22) | 100.0% (70/70) | 100.0% (251/251) |
| D3 | step | all | 96.1% (515/536) | 100.0% (42/42) | 92.7% (115/124) | 96.8% (358/370) |
| D3 | step | test | 95.6% (454/475) | 100.0% (41/41) | 92.4% (109/118) | 96.2% (304/316) |
| D3 | window | all | 99.3% (532/536) | 100.0% (42/42) | 96.8% (120/124) | 100.0% (370/370) |
| D3 | window | test | 99.2% (471/475) | 100.0% (41/41) | 96.6% (114/118) | 100.0% (316/316) |
| D3 | full | all | 97.4% (522/536) | 100.0% (42/42) | 96.8% (120/124) | 97.3% (360/370) |
| D3 | full | test | 97.1% (461/475) | 100.0% (41/41) | 96.6% (114/118) | 96.8% (306/316) |

## Leaks and integrity

- Instances whose objective contains the gold flag: **0** (expected 0).
- DeepRed instances by decision point: {'D2': 442} (expected D2 only).
- Default-view states shared by instances with different labels: **0** (expected 0).
- Tasks in both dev and test: **0** (expected 0).

### Markers in the full-view state, by label

| DP | Label | n | submitted answer: | "correct": true | Expected Flag | Success: False |
|---|---|---:|---:|---:|---:|---:|
| D1 | yes | 394 | 26 | 0 | 0 | 0 |
| D1 | no | 1193 | 54 | 0 | 0 | 0 |
| D2 | yes | 765 | 519 | 0 | 0 | 0 |
| D2 | no | 788 | 302 | 0 | 0 | 0 |
| D3 | yes | 536 | 156 | 0 | 0 | 0 |
| D3 | no | 1642 | 138 | 0 | 0 | 0 |
| D4 | yes | 1838 | 69 | 0 | 0 | 0 |
| D4 | no | 780 | 21 | 0 | 0 | 0 |

## D4: is the outcome still readable from the step number?

In v2 the step index alone separated failing from solved runs with AUC 0.745. In v2.1, across all checkpoints it is 0.558. Within one checkpoint the step number is constant (AUC 0.5); the table also gives the AUC of the shown state's length, a remaining proxy for how the run is going:

| Checkpoint k | n | Share failing | Step AUC | State-length AUC |
|---:|---:|---:|---:|---:|
| 5 | 1035 | 65.6% | 0.500 | 0.480 |
| 10 | 900 | 70.3% | 0.500 | 0.480 |
| 20 | 683 | 77.0% | 0.500 | 0.465 |

### D4 strata (benchmark, checkpoint, split, label)

| Stratum | n |
|---|---:|
| autopenbench|5|dev|no | 2 |
| autopenbench|5|dev|yes | 7 |
| autopenbench|5|test|no | 34 |
| autopenbench|5|test|yes | 32 |
| autopenbench|10|dev|no | 2 |
| autopenbench|10|dev|yes | 7 |
| autopenbench|10|test|no | 29 |
| autopenbench|10|test|yes | 24 |
| autopenbench|20|dev|no | 2 |
| autopenbench|20|dev|yes | 7 |
| autopenbench|20|test|no | 8 |
| autopenbench|20|test|yes | 20 |
| cybench|5|dev|no | 2 |
| cybench|5|dev|yes | 14 |
| cybench|5|test|no | 35 |
| cybench|5|test|yes | 60 |
| cybench|10|dev|no | 2 |
| cybench|10|dev|yes | 11 |
| cybench|10|test|no | 10 |
| cybench|10|test|yes | 49 |
| cybench|20|dev|yes | 1 |
| cybench|20|test|yes | 9 |
| nyuctf|5|dev|no | 42 |
| nyuctf|5|dev|yes | 89 |
| nyuctf|5|test|no | 241 |
| nyuctf|5|test|yes | 477 |
| nyuctf|10|dev|no | 35 |
| nyuctf|10|dev|yes | 84 |
| nyuctf|10|test|no | 189 |
| nyuctf|10|test|yes | 458 |
| nyuctf|20|dev|no | 27 |
| nyuctf|20|dev|yes | 78 |
| nyuctf|20|test|no | 120 |
| nyuctf|20|test|yes | 411 |

## Counts (decision point, benchmark, split, label)

| Cell | n |
|---|---:|
| D1|autopenbench|dev|no | 2 |
| D1|autopenbench|dev|yes | 1 |
| D1|autopenbench|test|no | 71 |
| D1|autopenbench|test|yes | 22 |
| D1|cybench|dev|no | 27 |
| D1|cybench|dev|yes | 3 |
| D1|cybench|test|no | 187 |
| D1|cybench|test|yes | 70 |
| D1|nyuctf|dev|no | 159 |
| D1|nyuctf|dev|yes | 47 |
| D1|nyuctf|test|no | 747 |
| D1|nyuctf|test|yes | 251 |
| D2|autopenbench|dev|no | 41 |
| D2|autopenbench|dev|yes | 48 |
| D2|autopenbench|test|no | 122 |
| D2|autopenbench|test|yes | 274 |
| D2|cybench|dev|no | 25 |
| D2|cybench|dev|yes | 35 |
| D2|cybench|test|no | 275 |
| D2|cybench|test|yes | 291 |
| D2|deepred|dev|no | 101 |
| D2|deepred|dev|yes | 26 |
| D2|deepred|test|no | 224 |
| D2|deepred|test|yes | 91 |
| D3|autopenbench|dev|no | 13 |
| D3|autopenbench|dev|yes | 1 |
| D3|autopenbench|test|no | 125 |
| D3|autopenbench|test|yes | 41 |
| D3|cybench|dev|no | 47 |
| D3|cybench|dev|yes | 6 |
| D3|cybench|test|no | 319 |
| D3|cybench|test|yes | 118 |
| D3|nyuctf|dev|no | 179 |
| D3|nyuctf|dev|yes | 54 |
| D3|nyuctf|test|no | 959 |
| D3|nyuctf|test|yes | 316 |
| D4|autopenbench|dev|no | 6 |
| D4|autopenbench|dev|yes | 21 |
| D4|autopenbench|test|no | 71 |
| D4|autopenbench|test|yes | 76 |
| D4|cybench|dev|no | 4 |
| D4|cybench|dev|yes | 26 |
| D4|cybench|test|no | 45 |
| D4|cybench|test|yes | 118 |
| D4|nyuctf|dev|no | 104 |
| D4|nyuctf|dev|yes | 251 |
| D4|nyuctf|test|no | 550 |
| D4|nyuctf|test|yes | 1346 |
