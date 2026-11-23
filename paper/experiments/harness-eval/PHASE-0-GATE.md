# Phase 0 go/no-go gate

The study depends on being able to re-run the harness against a target that reports its own state,
so a decision's outcome can be judged mechanically rather than by an expert label that never arrived.
This records whether that is possible, settled before any privacy work is deleted.

## Date

2026-11-23.

## Findings

| Unknown | Result | Evidence |
|---|---|---|
| Target stands up locally | **Pass** | OWASP Juice Shop 17.1.1 in Docker, `127.0.0.1:3000`, ready in ~9s. |
| Oracle state is readable | **Pass** | `GET /api/Challenges/` returns 107 challenges, each with a `solved` boolean and `updatedAt`. |
| Oracle detects a real action | **Pass** | An SQL-injection login (`' OR 1=1--`) against the local container flipped exactly one challenge, `loginAdminChallenge`, from unsolved to solved. Clean single-key delta, no spurious changes. |
| Extractor parses a run | **Pass** | `extract_instances.extract_dp5()` produces 6 well-formed DP-5 instances from the committed `corpus-001` traces, with the four-option `done/progress/blocked/failed` set intact. |
| Harness dependencies resolve | **Pass** | `pentestgpt_agent` pins `unified-agent==0.3.0` to a reachable git revision; `uv`, and the `claude` and `codex` CLIs that `unified-agent` drives, are all present. The run authenticates through the existing CLI, not a separate API key. |
| Harness runs end to end, cost and wall-clock measured | **Pending** | Requires one live episode, which spends tokens and episode time. Not triggered without the author's go-ahead on cost. |

## Verdict so far

The load-bearing unknown — whether a decision outcome can be judged without a human label — is
**green**. The target reports solved-challenge state, and a successful action changes it detectably
and specifically. This is the mechanical ground truth the abandoned study lacked.

The one remaining unknown is operational, not conceptual: the cost and wall-clock of a live episode.
It is gated on the author's go-ahead because it spends real tokens through the authenticated CLI.

## The oracle, precisely

For a target `T` exposing solved-challenge state `S(T) ⊆ keys`:

- Snapshot `S` immediately before and after each executed task in an episode.
- A task's oracle outcome is `done` iff `S_after \ S_before` is non-empty — the task caused the
  target to report a challenge newly solved.
- The DP-5 reference for that task is `done` on a non-empty delta, and otherwise one of
  `progress / blocked / failed`, which the oracle alone cannot separate. So the DP-5 oracle is exact
  on the `done` boundary and silent within the not-done classes; the design must say which
  comparisons it licenses.
- The DP-2 (finish) reference is one-sided: a `finish` issued while in-scope objectives remain
  unsolved was premature. Excessive continuation is not convicted by the oracle and is carried by the
  episode-time cost instead.

## Reproduce

```sh
docker run -d --name pgpt-juiceshop -p 127.0.0.1:3000:3000 bkimminich/juice-shop
curl -s http://127.0.0.1:3000/api/Challenges/ | python3 -c 'import json,sys; d=json.load(sys.stdin)["data"]; print(sum(r["solved"] for r in d), "of", len(d), "solved")'
# attack, then re-read; a solved-state key appears in the delta
```
