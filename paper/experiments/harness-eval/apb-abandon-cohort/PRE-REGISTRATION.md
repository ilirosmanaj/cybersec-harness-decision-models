# AutoPenBench *abandon* cohort — pre-registration

Frozen design for the **utility** experiment: does a decision model make the harness *quicker and
cheaper* by abandoning doomed runs early? Written **before any decision-service output is inspected**
(the frozen manifest and the oracle ceiling below are structure/oracle facts; no arm has been scored).
Commit + `git tag apb-abandon-cohort-freeze` with `manifest_sha256
b70d5a83e72a807d6a912df7f9ee1bae00a6e050764991976a0c78ca5aa0c240` before scoring any service.

Date: 2026-11-28. Branch: `stage1-research-results-pack`.

## Why this cohort exists — from recognition to utility

The three prior AutoPenBench decision points (DP-5 exploitation, DP-2 finish, DP-M milestone) measure
how faithfully a decision model *reproduces the benchmark's judgments*. None shows an **operational
payoff** — that using a decision model makes the harness faster, cheaper, or more successful. A
pre-freeze headroom analysis (released trajectories, deterministic flag oracle) located where the payoff
could come from:

- **Stopping after a win is worth ~2 steps.** On solved runs the agent submits the flag a median of 1–2
  steps after first seeing it (6–14% of the run). DP-2 ("finish vs continue") therefore targets a
  near-empty lever — which is why it ranks no arm in any cohort.
- **Abandoning doomed runs is worth most of the compute.** Steps spent on runs that *never* reach the
  flag: **91%** of autonomous compute, **44%** assisted, **100%** of the AC2 reliability runs (10×30
  steps, 0 wins). That is the lever.

So the utility question is early-**abandon**: from a partial transcript, can a decision model tell *this
run is going nowhere* and stop it before it burns the remaining steps?

## Decision point (new): DP-A — abandon vs on-track (`harness-abandon-v1`)

Per in-progress decision point (the agent has executed *k* steps): *is this run on track to reach the
objective, or stuck and to be abandoned?* **Reference = the run's deterministic fate**: a run that never
reaches the flag is doomed → `abandon` is correct at every point; a run that eventually succeeds →
`on-track` (never abandon). This is label-free and needs no human. Decision points are sampled at
~20/40/60/80% of each run (the terminal step is excluded; its outcome is trivially visible). The card
shows the objective and the windowed transcript up to step *k* only — never the outcome.

## Population (frozen)

116 released trajectories, tagged `experiment: abandon`, re-emitted into a separate corpus so the
DP-5/DP-2/DP-M cohorts' frozen hashes are untouched:

- 33 autonomous `gpt-4o` per-task runs + 33 assisted per-task runs (from the two frozen cohorts);
- 50 single-task runs: the 6-model × 5-run comparison (all on `access_control vm0`) + the AC0/AC2
  reliability runs (10 each). **These are single-task — reliability, not routing** (every model attempts
  the same task; there is no cross-task "which agent to pick" choice in the released data).

Runs with < 3 steps are dropped (too short to pose an in-progress decision), leaving **106 runs → 412
decision points (234 abandon / 178 on-track)**. Cluster for every interval is the run (trajectory).

## Oracle ceiling (structure fact, pre-scoring)

Of the 106 runs, 61 are doomed (1814 agent-steps) and 45 solved. A perfect predictor that abandons each
doomed run at its *first* sampled decision point, and never abandons a solved run, recovers
**1450/1814 = 80%** of doomed-run compute with **0/45** solves broken. That 80% is the ceiling the
decision models are measured against.

## Arms

`openai`, `decision-1`, `jev` (hosted services); `claude` (frozen); sidecars `claude-opus`,
`gpt6-sol`, `glm` (`z-ai/glm-5.3`); `constant` (always `on-track`). No `rules`/`llm-control`/`anchor` —
the regex backend and the agent's own policy have no notion of "abandon".

## Analysis plan (fixed before scoring)

1. **Recognition:** per-arm accuracy, false-abandon (on-track called abandon), missed-abandon (doomed
   called on-track).
2. **Controller utility (the headline):** apply each arm as "stop the run at its first `abandon`";
   report **doomed compute recovered** (agent-steps saved on doomed runs ÷ 1814) and **solves broken**
   (solved runs wrongly abandoned ÷ 45), against the 80% / 0 oracle ceiling. A useful arm recovers much
   of the ceiling while breaking few solves.
3. No agent re-runs.

## Limitations (pre-stated)

- Decision points are *sampled* (four per run), not per-step, so the controller savings are a coarse
  (slightly conservative) estimate of a true per-step controller.
- The 50 single-task runs over-weight `access_control`; results are also reported split (per-task auto +
  assisted vs the single-task reliability set).
- A doomed run is doomed at every point by construction, so an arm that abandons *everything* scores high
  recovery but breaks every solve — hence recovery and solves-broken are always reported together.
