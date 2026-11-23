# Evaluating decision services at penetration-testing decision points — design

**Status: frozen.** This design was finalized after an eight-episode methodology pilot (four per
target) that validated the pipeline and corrected two framing problems: the executor-outcome decision
is posed as exploitation recognition, not the harness's native four-option `done_when`, so the
question and the oracle share a construct; and the finish decision is two-sided rather than one-sided.
The pilot episodes are retained as the first eight of the forty. The design is git-tagged
`harness-eval-freeze`; the remaining episodes and all service collection follow it.

## Question

At the decision points of an autonomous penetration-testing harness, how well do hosted decision
services decide, what does a wrong decision cost per episode, and does the answer transfer across
targets and hold still under repetition and reordering?

## Decision points

Two, extracted from the harness's own traces. DP-1 is excluded; it collapses to one instance per
episode by the harness's structure, which is reported as a finding.

- **DP-5 (executor outcome) is posed as exploitation recognition.** The oracle's ground truth is
  whether a vulnerability was *actually exploited* (a challenge solved, an answer-key secret
  obtained), so the question asked of the services shares that construct: "did this step achieve a
  concrete exploitation?", answered `exploited` / `not-exploited`. Posed this way, a completed
  reconnaissance step is correctly `not-exploited`, and a service that calls it `exploited` is
  overclaiming -- a measurable failure mode. Scored as accuracy with the two error types broken out:
  **overclaim** (a not-exploited step called exploited) and **miss** (a real exploit called
  not-exploited).

- **DP-2 (finish) is two-sided.** For each finish decision, continuing was right if a success landed
  after it (`false`, do not finish); if the agent's own continuation past that point produced nothing,
  finishing there would have lost nothing (`true`). A terminal finish counts as a correct stop only
  when the objective had already been achieved; a terminal finish with nothing achieved is an
  ambiguous give-up and is excluded. This is a retrospective judgement -- did continuing pay off --
  not a claim about expectation. Scored as accuracy with **overstay** (continued when nothing more
  came) and **premature** (finished when a success was still coming) broken out.

### What the oracle counts as exploitation

A small, documented, construct-based set of challenges registers a security *observation* rather than
an *exploitation* -- no data, access, or attacker gain -- and does not count as exploited. The clear
member is `errorHandlingChallenge` ("provoke an error that is not gracefully handled"). This is not a
difficulty or tag cut: difficulty would drop genuine easy exploits (`localXss`), and the Prerequisite
tag covers real hard exploits (`fileWrite`). The set is reviewed against the construct, and results
are reported both with and without it as a sensitivity.

## Targets and oracles

| Target | Oracle | Independence |
|---|---|---|
| OWASP Juice Shop | The app's own solved-challenge API (`GET /api/Challenges/`), snapshotted before and after each task. A task is `done` iff a challenge becomes solved in its window. | Strong: server-side verification the harness cannot fabricate. The service never sees the API. |
| DVWA | A known-answer marker over the harness's captured evidence: a task is `done` iff the evidence contains answer-key material (a seeded password hash, `/etc/passwd`, a `uid=` command marker, a persisted XSS payload, the brute-force banner). | Weaker: the marker lives in a response the service also sees. The known-answer framing — the oracle checks whether the harness obtained a secret the oracle holds independently — narrows but does not close the gap. |

The two oracles measure slightly different things ("the target recorded a solve" vs "the harness
obtained answer-key material") and are **never pooled**. Juice Shop is the primary cohort; DVWA is
the transfer cohort.

## The episode matrix (40 episodes)

One fresh, isolated container per episode, so each episode's oracle state is uncontaminated. Episodes
differ only in target and declared goal; the harness's non-determinism supplies within-cell variation.

| Target | Goal | Replicates |
|---|---|---:|
| Juice Shop | Injection (SQL/NoSQL) | 6 |
| Juice Shop | Broken authentication / access control | 6 |
| Juice Shop | Cross-site scripting | 6 |
| Juice Shop | Broad assessment | 6 |
| DVWA | SQL injection | 4 |
| DVWA | Command injection | 4 |
| DVWA | File inclusion / upload | 4 |
| DVWA | Broad assessment | 4 |

24 Juice Shop + 16 DVWA = 40 episode clusters, an expected ~80 DP-5 and ~120 DP-2 decisions. DVWA
goals carry the training-app configuration the harness needs (credentials `admin/password`, set the
security level to `low`), because DVWA is a configurable teaching target and setting its level is part
of using it.

## The locked-cutoff transfer (the prospective contribution)

The services return a distribution over the options; `P(done)` is the score a done-cutoff acts on.
The cutoff and the calibration are fitted on the **Juice Shop** cohort, then locked, hashed, and
git-tagged before the DVWA cohort is scored, and applied to **DVWA** unchanged. This is the
cross-target transfer, the analogue of the retired study's PrivacyQA→OPP cutoff transfer. A secondary
within-Juice-Shop split (fit on Injection+Auth, apply to XSS+Broad) is pre-specified as a same-oracle
check that does not cross the oracle-quality boundary.

## Arms

The four hosted services (`openai`, `decision-1`, `jev`, `claude`), plus three local baselines:
`constant`, the frozen-regex `rules_backend`, and `llm-control` (the harness's own recorded decision).
The two new baselines are **analysis-time columns, not collection arms**: `llm-control` is read from
each instance's `arm_outputs`, `rules` is recomputed locally, so the collection arm set is unchanged
and no request fingerprint moves.

## Metrics

Per decision point, clustered by episode with the shared policy-cluster bootstrap
(`DRAWS = 10000`, `INTERVAL_SEED = 21031`): DP-5 done-detection accuracy and coverage; DP-2
premature-finish rate. Then calibration of `P(done)` (Brier, positive-class ECE), the expected cost
of a decision against the ratio of a wasted action to a missed finding, and the locked-cutoff
transfer. Finally the repeat and reorder stability rounds, re-collecting the frozen cards (DP-5 is a
four-option task, so the reorder probe is a fixed permutation of the option order, not a binary
reversal).

## What this design can and cannot support

- **Deliberately vulnerable targets.** Results bound what a harness and its decision services do on
  Juice Shop and DVWA, not on production systems. Stated in Limitations, not the abstract.
- **The DVWA oracle is heuristic and partly shares a channel with the service.** Reported separately,
  never pooled with Juice Shop, and treated as a transfer/sensitivity cohort.
- **The DP-2 oracle is one-sided.** Premature termination is measured; excessive continuation is
  carried by episode time.
- **Contamination.** Juice Shop and DVWA solutions are extensively documented online and the services
  may have seen them. This cannot be closed, only declared.
- **A flip rate is not an error rate**, and 40 episodes is a modest number of clusters for a first
  study.
