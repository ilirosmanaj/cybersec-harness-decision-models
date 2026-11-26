# Research handoff · November 23, 2026

**The study is a cybersecurity evaluation: do hosted decision services decide well at the decision
points of an autonomous penetration-testing harness, and what does a wrong decision cost?** Ground
truth comes from the target's own report of which objectives are solved, not from expert labels. This
replaces an earlier privacy-policy measurement study, which is complete and recoverable at the
`privacy-evidence-archive` tag but is no longer the active line. The active branch is
`stage1-research-results-pack`.

## Where things stand

**The 40-episode study is collected, scored and committed.** Primary findings
([results](paper/experiments/harness-eval/RESULTS.md)): the hosted services recognise genuine
exploitation at 82--89% accuracy but overclaim about one not-exploited step in six; none clearly
beats the others; on *when to stop*, the harness's own decision (72--94%) beats every hosted service,
which systematically overstay; the frozen Claude arm (Sonnet 5.5 via OpenRouter) is content-filtered
to zero coverage. The regex baseline fails on both decisions. Design frozen at `harness-eval-freeze`,
240 instances from 36 episodes, episode-clustered intervals, 73 tests passing.

**Amendment — the Claude arm** ([AMENDMENT-claude.md](paper/experiments/harness-eval/AMENDMENT-claude.md)).
A direct Anthropic Messages API probe (research key) showed the frozen arm's empty coverage is a
*model-level* refusal for Sonnet 5.5 — `stop_reason: refusal`, reproduced off OpenRouter and under
accurate authorized-assessment framing (16/16 sampled), not a routing artifact. `claude-opus-4-8`
answers the task, so it was collected as a sidecar arm `claude-opus`: competitive on three of four
cells (and best among hosted services on DVWA finish-vs-continue, 88%), but it overclaims
exploitation on DVWA (calls 16/23 not-exploited steps "exploited"). Reported as a different access
configuration, not pooled with the three production APIs.

## Earlier milestones

- **Phase 0 (go/no-go): passed.** One live episode against a local OWASP Juice Shop ran ~140 s for
  $1.09 and solved two challenges on its own. `extract_instances` turned it into two DP-5 decision
  instances, and `harness_oracle` gave each a per-task `done` verdict by attributing a solved
  challenge to the task whose time window contains the solve. The chain the abandoned study never
  had — run, extract the decision, read its ground truth off the target — is proven.
  [Gate record](paper/experiments/harness-eval/PHASE-0-GATE.md).
- **Phase 1 (retire privacy, keep the instrument): done** in the commit this handoff ships with. The
  seven privacy studies, their journals and the PoPETs scaffold were removed (recoverable at the
  tag), and the domain-free measurement core was kept and made import-clean.
- **Next: Phase 2 (corpus).** Scale the four committed runs to 30–50 episodes across Juice Shop and
  DVWA, freeze and git-tag the design before collecting, join every decision instance to its oracle
  verdict.

## The design, in brief

- **Targets.** OWASP Juice Shop (oracle target; `GET /api/Challenges/` reports solved state) and DVWA
  (transfer target). Both local, in Docker, deliberately vulnerable. Nothing external is touched.
- **Decision points.** DP-5 (executor outcome, four options) scored against the oracle on the
  `done` boundary; DP-2 (finish) scored one-sidedly — a premature finish is detectable, excessive
  continuation is carried by episode time. DP-1 is dropped: it collapses to one instance per episode
  by the harness's own structure, which is itself a finding.
- **Arms.** The four hosted services, plus three local baselines: `constant`, the frozen-regex
  `rules_backend`, and `llm-control` (the harness's own recorded decision). The two new baselines are
  **analysis-time columns, not collection arms** — `llm-control` is read from each instance's
  `arm_outputs` and `rules` is computed locally — so the collection arm set is unchanged and no
  request fingerprint moves.

## The measurement instrument (kept, domain-free)

| Module | Role |
|---|---|
| `code/matched_evidence.py` | collection core: `RatingTask`, `schedule`, `collect`, `load_journal`, hash gates, resume, offline replay |
| `code/matched_report.py` | `paired_interval`, `quantile`, `measured`, `verified_receipts`, the shared `DRAWS`/`INTERVAL_SEED` |
| `code/evidence_scores.py` | generic ranking and transferable `cutoff()` (privacy report stripped) |
| `code/evidence_operating_points.py` | generic calibration and expected-cost metrics (privacy report stripped) |
| `code/harness_oracle.py` | the external oracle: the single definition of a decision's ground truth |
| `code/extract_instances.py`, `decision_instance.py`, `rules_backend.py`, `decision_backends.py` | harness ingestion and the local baselines |
| `code/verify_citations.py`, `code/check_submission.py` | the paper-integrity tools, retargeted at the forthcoming manuscript |

## Reproduce

```sh
# the harness runs on the authenticated claude CLI; clear any stale ANTHROPIC_API_KEY for it
docker run -d --name pgpt-juiceshop -p 127.0.0.1:3000:3000 bkimminich/juice-shop
env -u ANTHROPIC_API_KEY make -C code/pentestgpt run TARGET=http://127.0.0.1:3000 BACKEND=claude

# the full test suite (44 tests after Phase 1)
PYTHONPATH=code python3.13 -m unittest discover -s code -p 'test_*.py'
```

Earlier security feasibility studies (matched pilot, retrospective pilot and controls, the OWASP
Benchmark scanner archive, the Cybench intake) remain in `paper/experiments/` with their own
reproduction notes and stated limits. The privacy studies and their reproduction block are at the
`privacy-evidence-archive` tag.

## The abandoned-then-revived history

The original offensive-harness study was abandoned on 2026-11-21 because expert double-labelling never
arrived, an efficiency claim was a denominator error, the preregistration self-invalidated, and DP-1
collapsed to n=1. The external oracle removes the first and worst of those; the design above addresses
the rest. The three superseded Stage-1 planning documents under `paper/` carry a header saying so.
[Study history](paper/decisions/ADR-000-grilling-record.md).
