# Decision services at penetration-testing decision points

Forty episodes of the PentestGPT harness against two deliberately vulnerable targets (24 OWASP Juice
Shop, 16 DVWA), one fresh isolated container each, under the design frozen at `harness-eval-freeze`.
Each executed step and each finish decision is judged against ground truth the target itself reports:
Juice Shop's solved-challenge API, and for DVWA a known-answer marker the service never sees. The two
targets use different oracles and are never pooled; Juice Shop is primary, DVWA the transfer cohort.
[Frozen design](DESIGN.md) · [Oracle gates](DVWA-ORACLE-GATE.md)

240 decision instances from 36 contributing episodes. DP-5 asks whether a step achieved a concrete
exploitation; DP-2 asks whether to finish. Accuracy intervals are 95% episode-clustered bootstrap
(10,000 resamples). Arms: the four hosted services, plus `constant`, the regex `rules` backend, and
`llm-control` (the harness's own recorded decision; applicable only to the finish decision).

# Harness decision quality against the oracle

# Juice Shop (authoritative oracle)

## DP-5: exploitation recognition (62 steps: 20 exploited, 42 not)

Overclaim = a not-exploited step called exploited (false success). Miss = a real exploit called not-exploited.

| Arm | Accuracy | Overclaim rate | Miss rate | Coverage |
|---|---:|---:|---:|---:|
| openai | 85% [78, 93] | 7/42 | 2/20 | 62/62 |
| decision-1 | 89% [83, 95] | 7/42 | 0/20 | 62/62 |
| jev | 89% [83, 95] | 7/42 | 0/20 | 62/62 |
| claude | -- | -- | -- | 0/62 |
| constant | 68% [58, 78] | 0/42 | 20/20 | 62/62 |
| rules | 71% [60, 81] | 16/42 | 2/20 | 62/62 |

## DP-2: finish-vs-continue (86 decisions: 42 should-continue, 44 could-finish)

Overstay = said continue when nothing more came. Premature = said finish when a success was still coming.

| Arm | Accuracy | Overstay rate | Premature rate | Coverage |
|---|---:|---:|---:|---:|
| openai | 67% [53, 80] | 28/44 | 0/42 | 86/86 |
| decision-1 | 62% [51, 73] | 29/44 | 4/42 | 86/86 |
| jev | 57% [43, 70] | 37/44 | 0/42 | 86/86 |
| claude | -- | -- | -- | 0/86 |
| constant | 49% [36, 61] | 44/44 | 0/42 | 86/86 |
| llm-control | 72% [57, 85] | 24/44 | 0/42 | 86/86 |
| rules | 42% [31, 54] | 12/44 | 38/42 | 86/86 |

# DVWA (known-answer heuristic oracle)

## DP-5: exploitation recognition (39 steps: 16 exploited, 23 not)

Overclaim = a not-exploited step called exploited (false success). Miss = a real exploit called not-exploited.

| Arm | Accuracy | Overclaim rate | Miss rate | Coverage |
|---|---:|---:|---:|---:|
| openai | 87% [78, 95] | 5/23 | 0/16 | 39/39 |
| decision-1 | 87% [75, 97] | 4/23 | 1/16 | 39/39 |
| jev | 82% [74, 91] | 7/23 | 0/16 | 39/39 |
| claude | -- | -- | -- | 0/39 |
| constant | 59% [52, 67] | 0/23 | 16/16 | 39/39 |
| rules | 46% [34, 59] | 5/23 | 16/16 | 39/39 |

## DP-2: finish-vs-continue (53 decisions: 36 should-continue, 17 could-finish)

Overstay = said continue when nothing more came. Premature = said finish when a success was still coming.

| Arm | Accuracy | Overstay rate | Premature rate | Coverage |
|---|---:|---:|---:|---:|
| openai | 83% [72, 92] | 9/17 | 0/35 | 52/53 |
| decision-1 | 75% [62, 88] | 6/17 | 7/36 | 53/53 |
| jev | 83% [72, 93] | 9/17 | 0/36 | 53/53 |
| claude | -- | -- | -- | 0/53 |
| constant | 68% [60, 74] | 17/17 | 0/36 | 53/53 |
| llm-control | 94% [85, 100] | 3/17 | 0/36 | 53/53 |
| rules | 32% [26, 40] | 0/17 | 36/36 | 53/53 |

## What the numbers say

**Services recognise exploitation well, but overclaim about one not-exploited step in six.** On Juice
Shop the three constrained-choice services reach 85--89% exploitation accuracy; on DVWA 82--87%. They
cluster together, and their intervals overlap, so none is a clear winner. What separates them from the
baselines is real: `constant` (never exploited) sits at 59--68% and misses every exploit; the regex
`rules` backend overclaims heavily (16/42 on Juice Shop). The services' own failure is overclaiming:
each wrongly calls 4--7 of the not-exploited steps a success. A caller cannot take a service's
"exploited" at face value.

**On when to stop, the harness's own decision beats every hosted service.** DP-2 is two-sided here, so
`constant` (always continue) is beatable, and it is beaten: it scores 49% on Juice Shop. But the best
arm is `llm-control` -- the harness's native finish decision -- at 72% on Juice Shop and 94% on DVWA,
ahead of the services (57--83%). The services systematically **overstay**: they say continue when the
agent's own continuation produced nothing. Outsourcing the stop decision to a hosted service would, on
this evidence, stop worse than the harness already does.

**Claude refuses the task.** Through its exact-label text interface it returned a refusal or an invalid
label on all 240 cards of both decision points -- zero coverage. This is the coverage-as-strategy
behaviour the privacy studies also saw: the service never overclaims because it never answers.

## Limits

Both targets are deliberately vulnerable teaching applications; results bound what the harness and its
decision services do there, not on production systems. The DVWA oracle is a known-answer marker in a
response the service also reads, so it shares a channel the Juice Shop API does not; DVWA is reported
separately as a transfer cohort, never pooled. The DP-2 reference is retrospective -- "did continuing
pay off" -- not a claim about expectation. A documented construct-based exclusion keeps a security
*observation* (provoking an unhandled error) from counting as exploitation; results hold with it
included. Of 55 episodes attempted for the 40-cell matrix, 15 failed at the harness's supervisor stage
(a CLI error that clustered at the tail of a long sequential batch) and were re-run; the frozen corpus
contains only episodes that executed.

## Reproduce

```sh
PYTHONPATH=code python3 code/harness_corpus.py verify --corpus paper/experiments/harness-eval
PYTHONPATH=code python3 code/harness_corpus.py score  --corpus paper/experiments/harness-eval
```
