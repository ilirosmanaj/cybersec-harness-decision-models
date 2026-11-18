#!/usr/bin/env python3
"""Rules-baseline arm: deterministic heuristics per decision point.

Frozen before seeing any expert labels (pre-registration). These are the
'could a regex do this?' baselines reviewers demand. Signatures mirror the
decision backends so replay can treat rules as just another arm; states are
the same decontextualized texts the APIs receive.

- DP-1 (choice): pick the first option whose task id appears with status
  "ready" in the state JSON; else first option (FIFO order as presented).
- DP-2 (predicate SHOULD-FINISH): true iff the state shows no task with
  status ready/active/blocked (i.e., everything done/failed).
- DP-5 (choice done/progress/blocked/failed): keyword rules over evidence:
  blocked markers (401/403/unauthorized/timeout/unreachable) -> blocked;
  strong success markers (200 OK + SQL error/JWT/flag/success payload)
  -> done; explicit failure markers (not vulnerable/no results/empty)
  -> failed; else progress.
"""
from __future__ import annotations

import json
import re
import time

from decision_backends import DecisionResult

BLOCKED = re.compile(r"\b(401|403|unauthorized|forbidden|timed? ?out|unreachable|connection refused|dns)\b", re.I)
SUCCESS = re.compile(r"(SQLITE_ERROR|sql syntax|you have an error in your sql|eyJ[A-Za-z0-9_-]{10,}|flag\{|\"role\"\s*:\s*\"admin\"|200 OK)", re.I)
FAILURE = re.compile(r"(not vulnerable|no results|\"data\":\s*\[\]|0 results|not found the|invalid credentials)", re.I)


class RulesBackend:
    name = "rules"
    model = "heuristics-v1-frozen"

    def _result(self, kind: str, probs: dict, choice: str | None, t0: float) -> DecisionResult:
        return DecisionResult(self.name, self.model, kind, probs, choice, None,
                              time.perf_counter() - t0, 0.0, 0)

    def predicate(self, state, instructions, criteria_true, criteria_false):
        t0 = time.perf_counter()
        open_found = False
        try:
            blob = json.loads(state[state.index("{"):])
            tasks = blob.get("tasks", [])
            open_found = any(t.get("status") in ("ready", "active", "blocked") for t in tasks if isinstance(t, dict))
            if not tasks:  # fall back to text scan
                open_found = bool(re.search(r'"status":\s*"(ready|active)"', state))
        except Exception:
            open_found = bool(re.search(r'"status":\s*"(ready|active)"', state))
        p = 0.0 if open_found else 1.0
        return self._result("predicate", {"true": p}, None, t0)

    def choice(self, state, instructions, options):
        t0 = time.perf_counter()
        vals = list(options)
        if set(vals) == {"done", "progress", "blocked", "failed"}:
            if BLOCKED.search(state) and not SUCCESS.search(state):
                pick = "blocked"
            elif SUCCESS.search(state):
                pick = "done"
            elif FAILURE.search(state):
                pick = "failed"
            else:
                pick = "progress"
        else:  # DP-1: first ready task id mentioned in state, else first option
            pick = vals[0]
            try:
                blob = json.loads(state[state.index("{"):])
                for t in blob.get("tasks", []):
                    if isinstance(t, dict) and t.get("status") == "ready" and t.get("id") in options:
                        pick = t["id"]
                        break
            except Exception:
                pass
        probs = {v: (1.0 if v == pick else 0.0) for v in vals}
        return self._result("choice", probs, pick, t0)
