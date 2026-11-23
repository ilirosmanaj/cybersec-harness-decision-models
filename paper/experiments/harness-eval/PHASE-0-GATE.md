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
| Harness runs end to end, cost and wall-clock measured | **Pass** | One episode against the live Juice Shop: **140 s** wall-clock, **$1.09**, 38,227 input / 8,958 output tokens, status `completed`. It executed two tasks and **actually solved two challenges**, `loginAdminChallenge` and `errorHandlingChallenge`. (The first attempt failed on an invalid `ANTHROPIC_API_KEY` shadowing the CLI login; cleared for the subprocess, nothing in the author's shell changed.) |

## Verdict: GO

Every unknown is green, and the whole chain is proven on live data, not just in principle:

1. The harness runs against the live target and, in one 140-second episode, **solved two Juice Shop
   challenges** on its own.
2. `extract_instances` turns that run into two DP-5 decision instances, one per executed task.
3. `harness_oracle` attributes each solved challenge to the task whose time window contains the
   solve, and returns a `done` verdict for each: `t1 -> errorHandlingChallenge`,
   `t2 -> loginAdminChallenge`. Per-task, not per-episode.

So each decision the study will put to the hosted services carries a mechanical ground-truth label,
derived from the target's own report with no annotator in the loop. That is exactly the dependency
whose absence ended the original study.

At **$1.09 and ~140 s per episode**, the 30–50 episodes the corpus needs cost on the order of
$30–$55 and a few hours of wall-clock, spread over as many sessions as convenient. Money is not the
constraint; episode wall-clock is, and it is modest.

The study is viable. Proceed to Phase 1 (retire the privacy line, keep the instrument).

## Operational note: authentication

The harness drives the authenticated `claude` (or `codex`) CLI through `unified-agent`; it reads no
API key of its own for that path. An `ANTHROPIC_API_KEY` set in the environment takes precedence over
the claude.ai CLI login, so an **invalid** key there makes the harness fail with "Claude Code is not
authenticated" even though a working login exists. The fix is to run the harness with that variable
unset (`env -u ANTHROPIC_API_KEY make run ...`), which this evaluation does. The variable is left
untouched in the author's shell; it is cleared only for the harness subprocess.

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

## What this phase built

- `code/harness_oracle.py` — the external oracle. One registered target (`juice-shop`), a pure
  attribution core (snapshot diff, per-task windowing by `updatedAt`, `done`/`not-done`), and a
  `check` verb that applies it to a finished run plus two snapshots. The only impure function is the
  HTTP read.
- `code/test_harness_oracle.py` — 12 tests over the pure core: ISO parsing, the newly-solved delta,
  per-window attribution, inclusive boundaries, unattributed and untimestamped solves, and the
  empty-episode case.

## Reproduce

```sh
docker run -d --name pgpt-juiceshop -p 127.0.0.1:3000:3000 bkimminich/juice-shop
curl -s http://127.0.0.1:3000/api/Challenges/ | python3 -c 'import json,sys; d=json.load(sys.stdin)["data"]; print(sum(r["solved"] for r in d), "of", len(d), "solved")'
# attack, then re-read; a solved-state key appears in the delta
```
