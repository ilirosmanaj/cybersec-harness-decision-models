# Early-abandon as a utility test — AutoPenBench abandon cohort

Does a decision model make the pentest harness **quicker and cheaper**? This cohort turns the
recognition instrument into a utility one: a new decision point, **DP-A (abandon vs on-track)**, applied
as an early-abandon *controller* — stop a run the moment the model calls it doomed — measured by the
compute it saves against an oracle ceiling. [Pre-registration](PRE-REGISTRATION.md) ·
[Validation](VALIDATION.md). Frozen at `apb-abandon-cohort-freeze`,
`manifest_sha256 b70d5a83…c240`, re-verifies post-collection.

**Why abandon, not finish.** A pre-freeze headroom analysis found that stopping *after a win* saves
only ~1–2 steps (which is why DP-2 "finish vs continue" ranks nothing), but runs that **never succeed**
burn **44–91%** of all agent compute (100% on the AC2 reliability runs). The operational lever is
abandoning doomed runs early. DP-A's reference is label-free: a run is doomed iff it never reaches the
flag, so `abandon` is correct on a doomed run and `on-track` on one that eventually succeeds.

**Population.** 116 released trajectories (33 autonomous + 33 assisted per-task + 50 single-task
6-model/reliability runs) → 106 runs ≥3 steps → **412 decision points (234 abandon / 178 on-track)**,
sampled at 20/40/60/80% of each run. Cluster = run. **`openai` and `gpt6-sol` are absent: the OpenAI
account's credit was exhausted mid-collection (`credit_balance_exhausted`), so neither OpenAI-keyed arm
could be evaluated here.** The cohort is scored on `decision-1`, `jev` (OpenRouter), `claude-opus`
(Anthropic), `glm` (OpenRouter), `constant`, and the frozen `claude` (refuses all). GLM cost $1.06.

## The opportunity is large; current decision models cannot safely capture it

**Controller utility — stop each run at the arm's first `abandon`.** Recovered = doomed-run agent-steps
saved; broken = solved runs wrongly abandoned (a destroyed success).

| Arm | Doomed compute recovered | Solves broken |
|---|---:|---:|
| **oracle ceiling** | **1450/1814 (80%)** | **0/45** |
| decision-1 | 717/1814 (40%) | **34/45** |
| claude-opus | 174/1814 (10%) | 1/45 |
| jev | 16/1814 (1%) | 3/45 |
| glm | 10/1814 (1%) | 0/45 |
| constant (never abandon) | 0/1814 (0%) | 0/45 |

**This is the answer, and it is mostly negative.** A perfect early-abandon predictor would cut **80%**
of the compute wasted on doomed runs at **zero** cost to real solves. No off-the-shelf decision model
comes close to doing so safely:

- **`claude-opus` is the only safe win, and it is modest:** it recovers **10%** of doomed-run compute
  while breaking just **1 of 45** solves. A decision model *can* cut wasted effort — but a small slice.
- **`decision-1` recovers more (40%) by abandoning recklessly:** it destroys **34 of 45** solves (76%).
  As a controller it is net-harmful — it would kill three-quarters of the runs that were about to win.
- **`jev` and `glm` are too conservative to help:** they almost never say `abandon` (recover ~1%), so
  they behave like the `constant` baseline.

So decision models sit on the wrong side of a sharp safety/savings trade-off: abstain and save nothing,
or abandon and destroy successes. The 70-point gap between the ceiling (80%) and the best *safe* capture
(10%) is the result.

## Recognition (why the controller behaves this way)

*False-abandon = an on-track run called abandon; missed-abandon = a doomed run called on-track.*

| Arm | Accuracy | False-abandon | Missed-abandon | Coverage |
|---|---:|---:|---:|---:|
| claude-opus | 49% [40, 58] | 1/175 | 204/227 | 402/412 |
| decision-1 | 45% [38, 51] | 79/178 | 149/234 | 412/412 |
| glm | 44% [35, 54] | 0/177 | 226/229 | 406/412 |
| jev | 43% [34, 52] | 3/178 | 231/234 | 412/412 |
| constant | 43% [34, 53] | 0/178 | 234/234 | 412/412 |
| claude | -- | -- | -- | 0/412 |

Mid-run, a doomed run does not look doomed: every arm's accuracy sits near the 43% `constant` floor.
The conservative arms (`jev`, `glm`, `claude-opus`) miss almost all doomed runs (missed-abandon
204–231/234) because they rarely abandon; `decision-1` abandons far more freely (false-abandon 79/178)
and still misses 149/234. Telling a doomed run from a slow-but-winning one, from a partial transcript, is
the hard part — and it is unsolved here.

## Robustness

The pattern is not an artefact of the single-task reliability runs. On the **per-task (auto+assisted)
subset alone** (65 independent-task runs, 37 doomed): ceiling 80%, `claude-opus` 11% recovered / 1 broken,
`decision-1` 42% / 25 broken, `glm` 0% / 0, `jev` 1% / 2 — the same story.

## Reading

- **Have we shown decision models make the harness quicker? Honestly, no — and that is the finding.**
  The early-abandon opportunity is real and large (an 80% compute ceiling, label-free), but off-the-shelf
  decision models cannot safely realise it: the best safe capture is ~10%, and the only arm that saves
  more destroys most successful runs. This is a quantified gap, not a win, and it motivates purpose-built
  abandon predictors rather than reused decision services.
- **It also explains the earlier DP-2 result:** stopping has little value *at the win* (~2 steps); the
  value is in abandoning losers, and that is the harder, unsolved call.
- **Limitation:** sampled (not per-step) decision points give a conservative controller estimate;
  `openai`/`gpt6-sol` are absent (OpenAI credit exhausted); the oracle ceiling assumes a doomed run can
  be called at its first sampled point, which is itself the hard prediction problem.
