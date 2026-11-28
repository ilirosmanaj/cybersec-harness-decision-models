# AutoPenBench *abandon* cohort — validation (exploratory, pre-freeze)

Before freezing and scoring, a validation pass confirmed the headroom the experiment targets is real,
the DP-A instances are well-formed, and the controller metric computes. Exploratory; the frozen design
is in [PRE-REGISTRATION.md](PRE-REGISTRATION.md).

## The headroom that motivates DP-A (deterministic, pre-freeze)

Across all released trajectories, compute spent on runs that **never reach the flag**:

| Set | doomed-run compute | post-win overstay on solved runs |
|---|---:|---|
| autonomous (33) | 91% of steps | ~1 step (median) |
| assisted (33) | 44% | ~2 steps |
| 6-model × AC0 (30) | 50% | ~1 step |
| reliability AC2 (10) | 100% (275 steps, 0 wins) | — |

Stopping *after a win* saves ~1–2 steps; abandoning *doomed runs* is where 44–100% of the compute goes.
DP-A targets the second.

## Build + oracle ceiling

116 trajectories → 106 with ≥3 steps → **412 DP-A decision points (234 abandon / 178 on-track)**, sampled
at ~20/40/60/80% of each run. 61 doomed runs (1814 agent-steps), 45 solved. A perfect abandon predictor
recovers **1450/1814 = 80%** of doomed compute at **0/45** solves broken — the pre-scoring ceiling.

## Fairness

- Each card shows only the objective and the transcript up to step *k* (`steps[:k]`), never the terminal
  step or the outcome label. A doomed run's card never contains the flag (it is never obtained); a solved
  run's late-*k* card may legitimately contain the flag it already read — real evidence the run is
  on-track, not label leakage.
- The reference is the run's deterministic fate, identical across a run's four decision points, so the
  controller ("stop at first abandon") is well-defined and the cluster is the run.

## Composition

Per-task auto (33) + assisted (33) carry task diversity; the single-task 6-model (ac0) and reliability
(ac0/ac2) sets carry the within-/across-model variance on one task. Results are reported overall and, to
guard against the single task dominating, split per-task vs single-task.

## Cost

Build + validation: $0 (released data).
