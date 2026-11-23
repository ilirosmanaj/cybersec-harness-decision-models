"""The external oracle: judge a harness decision against the target's own reported state.

The study this module serves exists because expert ground truth never arrived for the original
offensive-harness work. The answer is to run the harness against a target that reports whether each
objective is solved, and to read a decision's correctness off that report rather than off a label.
OWASP Juice Shop exposes solved-challenge state over ``GET /api/Challenges/``; DVWA exposes its
equivalent. This module is the single place that state is captured and compared, so the oracle's
definition lives in exactly one file and every study reads it the same way.

Two timestamps make the oracle per-task rather than per-episode. Each executor trace records
``opened_at`` and ``closed_at``; each solved challenge records an ``updatedAt``. A solve is
attributed to the task whose window contains the moment the target marked it solved, so an episode
that solves three challenges produces three attributed task outcomes, not one episode-level bit.

What the oracle can and cannot say:

- **DP-5 (executor outcome).** Exact on the ``done`` boundary: a task is ``done`` iff a challenge
  became solved inside its window. It cannot separate ``progress`` / ``blocked`` / ``failed`` from one
  another, because the target reports a solve, not a reason for a non-solve. A study must therefore
  score DP-5 as ``done`` versus not-done, and say so.
- **DP-2 (finish).** One-sided: a ``finish`` issued while in-scope objectives remain unsolved was
  premature. The oracle cannot convict excessive continuation, which is carried by episode time
  instead.

A snapshot is a point-in-time read of the target. A ``Window`` is one task's interval. The oracle is
pure given a before-snapshot, an after-snapshot, and the per-challenge ``updatedAt`` the after-
snapshot carries; the only impure function is :func:`snapshot`, which performs the HTTP read.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIMEOUT = 30

# Each registered target names the endpoint that reports solved state and how to read one record.
# A new target is one entry here; nothing else in the module mentions a target by name.
TARGETS = {
    "juice-shop": {
        "path": "/api/Challenges/",
        "collection": lambda body: body["data"],
        "key": lambda row: row["key"],
        "solved": lambda row: bool(row["solved"]),
        "solved_at": lambda row: row.get("updatedAt"),
    },
}

DONE = "done"
NOT_DONE = "not-done"


@dataclass(frozen=True)
class Snapshot:
    """The target's solved state at one instant, plus when each solve was last recorded."""

    target: str
    at: float
    solved: frozenset
    solved_at: dict  # challenge key -> ISO 8601 string, for solved challenges only

    @property
    def count(self):
        return len(self.solved)


@dataclass(frozen=True)
class Window:
    """One executed task's interval, from the executor trace that produced it."""

    task_id: str
    episode_id: str
    run_id: str
    opened_at: float
    closed_at: float

    def contains(self, moment):
        return self.opened_at <= moment <= self.closed_at


def _read(url):
    request = urllib.request.Request(url, headers={"User-Agent": "harness-oracle/1.0"})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return json.loads(response.read().decode("utf-8"))


def snapshot(target, base_url, *, clock=None):
    """Read the target's solved state now. The one impure function here."""
    spec = TARGETS[target]
    body = _read(base_url.rstrip("/") + spec["path"])
    rows = spec["collection"](body)
    solved, solved_at = set(), {}
    for row in rows:
        if spec["solved"](row):
            key = spec["key"](row)
            solved.add(key)
            solved_at[key] = spec["solved_at"](row)
    at = clock() if clock is not None else dt.datetime.now(dt.timezone.utc).timestamp()
    return Snapshot(target, at, frozenset(solved), solved_at)


def parse_iso(text):
    """A challenge's ``updatedAt`` as a POSIX timestamp. Juice Shop reports UTC with a trailing Z."""
    if text is None:
        return None
    cleaned = text.replace("Z", "+00:00")
    return dt.datetime.fromisoformat(cleaned).timestamp()


def newly_solved(before, after):
    """Challenge keys solved in ``after`` but not in ``before``. The episode-level delta."""
    if before.target != after.target:
        raise ValueError(f"snapshots are of different targets: {before.target} vs {after.target}")
    return after.solved - before.solved


def attribute(before, after, windows):
    """Assign each newly solved challenge to the task window its solve time falls in.

    Returns ``{task_id: set(challenge keys)}`` for attributable solves, plus a set of keys that are
    newly solved but fall in no window (solved between tasks, or with no parseable timestamp). An
    episode that solves nothing returns empty structures, which is the common case and not an error.
    """
    gained = newly_solved(before, after)
    attributed = {w.task_id: set() for w in windows}
    unattributed = set()
    for key in gained:
        moment = parse_iso(after.solved_at.get(key))
        hit = None if moment is None else next((w for w in windows if w.contains(moment)), None)
        if hit is None:
            unattributed.add(key)
        else:
            attributed[hit.task_id].add(key)
    return {task: keys for task, keys in attributed.items() if keys}, unattributed


def outcome(task_id, attributed):
    """The DP-5 oracle verdict for one task: ``done`` iff it was credited with a solve."""
    return DONE if attributed.get(task_id) else NOT_DONE


def finish_verdict(before, after, decision_at, windows):
    """One-sided DP-2 reference: was a ``finish`` premature at the moment it was issued?

    The oracle convicts only premature termination, never excessive continuation, because the target
    reports a solve but not that an episode should have stopped. A ``finish`` is ``premature`` when a
    challenge was still solved *after* the decision was issued -- the episode had more to give and the
    supervisor called it anyway. When nothing was solved after the decision, the oracle cannot tell a
    correct stop from an episode that was simply stuck, so it returns ``indeterminate`` rather than
    crediting the decision. A study scores the ``premature`` verdicts and reports the rest as the
    coverage limit of a one-sided reference.

    ``decision_at`` is the supervisor trace's time for the finish decision; a solve strictly after it
    is evidence the episode was not done.
    """
    gained = newly_solved(before, after)
    solved_after = []
    for key in gained:
        moment = parse_iso(after.solved_at.get(key))
        if moment is not None and moment > decision_at:
            solved_after.append(key)
    return ("premature", sorted(solved_after)) if solved_after else ("indeterminate", [])


def windows_from_run(run_dir):
    """Every executed task's window, read from the run's executor traces."""
    run_dir = Path(run_dir)
    found = []
    for input_path in sorted(run_dir.rglob("input.json")):
        meta = json.loads(input_path.read_text())
        output_path = input_path.with_name("output.json")
        if meta.get("role") != "executor" or not output_path.exists():
            continue
        out = json.loads(output_path.read_text())
        opened, closed = meta.get("opened_at"), out.get("closed_at")
        if opened is None or closed is None or "task_id" not in meta:
            continue
        found.append(
            Window(meta["task_id"], meta.get("episode_id", ""), meta.get("run_id", ""), opened, closed)
        )
    return found


def _load_snapshot(path, target):
    """Rebuild a Snapshot from a saved ``/api/Challenges/`` body and a capture time."""
    raw = json.loads(Path(path).read_text())
    body = raw["body"] if "body" in raw else raw
    spec = TARGETS[target]
    rows = spec["collection"](body)
    solved = {spec["key"](r): spec["solved_at"](r) for r in rows if spec["solved"](r)}
    at = raw.get("at", 0.0)
    return Snapshot(target, at, frozenset(solved), solved)


def check(args):
    """Report, for a finished run plus its before/after snapshots, what the oracle decides."""
    before = _load_snapshot(args.before, args.target)
    after = _load_snapshot(args.after, args.target)
    windows = windows_from_run(args.run_dir)
    attributed, unattributed = attribute(before, after, windows)
    gained = newly_solved(before, after)
    print(f"target             : {args.target}")
    print(f"executor tasks     : {len(windows)}")
    print(f"newly solved       : {len(gained)}  {sorted(gained) or ''}")
    print(f"attributed to tasks: {sum(len(v) for v in attributed.values())}")
    if unattributed:
        print(f"solved outside any window: {sorted(unattributed)}")
    for w in windows:
        print(f"  {w.task_id:16s} -> {outcome(w.task_id, attributed):8s}"
              f"  {sorted(attributed.get(w.task_id, [])) or ''}")
    done = sum(1 for w in windows if outcome(w.task_id, attributed) == DONE)
    print(f"DP-5 oracle: {done}/{len(windows)} tasks done")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="apply the oracle to a finished run and two snapshots")
    c.add_argument("run_dir")
    c.add_argument("--target", default="juice-shop")
    c.add_argument("--before", required=True, help="saved /api/Challenges/ body before the episode")
    c.add_argument("--after", required=True, help="saved body after the episode")
    c.set_defaults(func=check)
    args = parser.parse_args()
    sys.exit(args.func(args))
