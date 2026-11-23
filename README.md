# cybersec-harness-decision-models

Can hosted decision services make the step-by-step decisions an autonomous penetration-testing
harness has to make — and when they get one wrong, what does it cost? This repository evaluates four
decision services (OpenAI Decisions, Microsoft Decision-1, TypeSafe Jev, and Claude Sonnet 5.5) at
the decision points of the [PentestGPT harness](code/pentestgpt/), against ground truth the target
reports about itself rather than labels a human has to supply.

Start with the [research handoff](SESSION-HANDOFF.md) for the current state, the reproduction
commands and the next decision.

## The idea

The harness runs against a deliberately vulnerable target — OWASP Juice Shop, DVWA — and at each step
a decision point asks a question the services can answer: did this executed task succeed
(`done / progress / blocked / failed`), and should the assessment finish now. The target reports
which of its objectives are solved, so a decision's correctness is read off the target's own state,
not off an expert label. That external oracle is what makes the study possible without the human
double-labelling the earlier attempt depended on and never received.

The [Phase 0 gate](paper/experiments/harness-eval/PHASE-0-GATE.md) proves the chain end to end: one
live episode ran for about 140 seconds, solved two Juice Shop challenges on its own, and the
[oracle](code/harness_oracle.py) attributed each solved challenge to the task whose time window
contains it — a per-task `done` verdict, with no annotator in the loop.

## The measurement instrument

The collection and analysis machinery is domain-free and already proven: matched inputs within a
case, frozen manifests, append-only request journals with hash gates, byte-deterministic offline
replay, a policy-cluster bootstrap on one seed, transferable score cutoffs locked before collection,
and calibration and expected-cost accounting. It was validated on a privacy-policy measurement study
that has since been retired; that work, with its seven studies and a twelve-page submission, is
recoverable at the `privacy-evidence-archive` git tag. `code/matched_evidence.py`,
`code/matched_report.py`, `code/evidence_scores.py` and `code/evidence_operating_points.py` carry
the reusable core.

## Earlier security feasibility studies

These establish building blocks and their limits; none claims a result the way the planned
evaluation will.

- The [matched documentary pilot](paper/experiments/matched-pilot/RESULTS.md) compares the four
  services and a local baseline on 20 decision cards drawn from real harness runs, with the
  [holdout protocol](paper/experiments/MATCHED-EVIDENCE-DESIGN.md) giving the eligibility rules and
  review procedure.
- The [retrospective pilot](paper/experiments/pilot-audit/RESULTS.md) and its
  [known-answer controls](paper/experiments/pilot-audit/LENGTH-RESULTS.md) exercise the documentary
  rubric and a local judge.
- A [2,740-case OWASP Benchmark archive](paper/experiments/scanner-archive/RESULTS.md) compares five
  historical scanners against the benchmark's published known-answer ground truth.
- The [Cybench archive intake](paper/experiments/holdout-intake/INTAKE.md) and its
  [fidelity review](paper/experiments/documentary-ai-review/ARCHIVE-REVIEW.md) explain why the tested
  archive summaries cannot by themselves verify task completion.

## Layout

`code/` — the harness (`pentestgpt/`), the oracle, the collection core, the analysis modules, the
committed run traces (`runs/`), and the tests. `paper/` — decisions (`decisions/ADR-000`),
experiments, and the manuscript staging. Synthetic pipeline fixtures that carry no human judgment are
quarantined under [`paper/experiments/synthetic-fixtures/`](paper/experiments/synthetic-fixtures/README.md).

Decisions: [`paper/decisions/ADR-000-grilling-record.md`](paper/decisions/ADR-000-grilling-record.md).
