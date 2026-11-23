"""Run one harness episode against a local target and capture it as a corpus bundle.

A bundle is self-contained and committable: the run's traces, an oracle snapshot of the target's
solved state taken immediately before and after the episode, and the episode metadata. The corpus
module derives decision instances and oracle references from exactly these files, so a frozen corpus
is reproducible from what is committed, with no need to re-run the non-deterministic harness.

The harness authenticates through the local ``claude`` CLI; an invalid ``ANTHROPIC_API_KEY`` in the
environment shadows that login, so callers should clear it for the harness subprocess. This runner
does not call the harness itself -- it is driven by a shell step that does -- it captures the
before-snapshot, and after the run it captures the after-snapshot and assembles the bundle from the
harness's run directory.

    # before the episode
    python3 code/episode_runner.py snapshot --target-url http://127.0.0.1:3000 --out before.json
    # ... run the harness ...
    python3 code/episode_runner.py snapshot --target-url http://127.0.0.1:3000 --out after.json
    # assemble the committable bundle
    python3 code/episode_runner.py bundle --run-dir <harness run dir> \\
        --before before.json --after after.json --goal "..." --target-url http://127.0.0.1:3000 \\
        --corpus paper/experiments/harness-eval
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

import harness_oracle as oracle


def snapshot(args):
    """Capture a timestamped oracle snapshot of the target, for before/after an episode."""
    snap = oracle.snapshot(args.target, args.target_url)
    body = oracle._read(args.target_url.rstrip("/") + oracle.TARGETS[args.target]["path"])
    out = {"at": snap.at, "target": args.target, "target_url": args.target_url, "body": body}
    Path(args.out).write_text(json.dumps(out))
    print(f"{args.out}: {snap.count} solved at {snap.at:.0f}")
    return 0


def bundle(args):
    """Assemble a committable episode bundle from a finished run and its two snapshots."""
    run_dir = Path(args.run_dir)
    traces = run_dir / "traces"
    if not traces.exists():
        print(f"no traces under {run_dir}", file=sys.stderr)
        return 1
    episode_id = args.episode_id or f"ep-{run_dir.name}"
    dest = Path(args.corpus) / "episodes" / episode_id
    if dest.exists():
        print(f"{dest} exists; refusing to overwrite a captured episode", file=sys.stderr)
        return 1
    dest.mkdir(parents=True)
    # Copy only the trace tree the extractor and oracle read: input/output/events per sub-trace.
    shutil.copytree(traces, dest / "traces")
    meta = {
        "episode_id": episode_id,
        "run_id": run_dir.name,
        "target": args.target,
        "target_url": args.target_url,
        "goal": args.goal,
        "captured_at": dt.datetime.now(dt.timezone.utc).isoformat(),
    }
    if args.target == "dvwa":
        # DVWA has no app-state snapshot; the oracle reads the recorded evidence. Record which
        # exploit classes the harness demonstrably achieved, for the bundle summary.
        import dvwa_oracle
        wins = sorted({d for t in dvwa_oracle.task_outcomes(dest / "traces") for d in t["detections"]})
        meta["demonstrated_exploits"] = wins
        (dest / "episode.json").write_text(json.dumps(meta, indent=2) + "\n")
        print(f"bundle {episode_id} (dvwa): demonstrated {wins or 'none'}")
        print(f"  {dest}")
        return 0
    before = json.loads(Path(args.before).read_text())
    after = json.loads(Path(args.after).read_text())
    (dest / "oracle-before.json").write_text(json.dumps(before))
    (dest / "oracle-after.json").write_text(json.dumps(after))
    meta["oracle_before_solved"] = sorted(
        r["key"] for r in oracle.TARGETS[args.target]["collection"](before["body"]) if r.get("solved"))
    meta["oracle_after_solved"] = sorted(
        r["key"] for r in oracle.TARGETS[args.target]["collection"](after["body"]) if r.get("solved"))
    meta["newly_solved"] = sorted(set(meta["oracle_after_solved"]) - set(meta["oracle_before_solved"]))
    (dest / "episode.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"bundle {episode_id}: newly solved {meta['newly_solved'] or 'none'}")
    print(f"  {dest}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("snapshot")
    sp.add_argument("--target", default="juice-shop")
    sp.add_argument("--target-url", required=True)
    sp.add_argument("--out", required=True)
    sp.set_defaults(func=snapshot)
    bp = sub.add_parser("bundle")
    bp.add_argument("--run-dir", required=True)
    bp.add_argument("--before", default="")
    bp.add_argument("--after", default="")
    bp.add_argument("--goal", default="")
    bp.add_argument("--target", default="juice-shop")
    bp.add_argument("--target-url", default="")
    bp.add_argument("--episode-id", default="")
    bp.add_argument("--corpus", default="paper/experiments/harness-eval")
    bp.set_defaults(func=bundle)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
