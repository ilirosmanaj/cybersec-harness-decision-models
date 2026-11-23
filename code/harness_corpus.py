"""The harness-evaluation corpus: decision instances with ground truth from the target.

An episode is one run of the penetration-testing harness against a deliberately vulnerable target,
captured as a self-contained bundle: the run's traces, an oracle snapshot of the target's solved
state immediately before and after, and a little metadata. From a set of committed bundles this
module derives the decision instances the hosted services will answer, joins each to the verdict the
oracle gives for it, and freezes the result the way the rest of the repository freezes a cohort:
create-exclusive files, a manifest hash, and a design that can be git-tagged before any service is
called.

Two decision points are evaluated. DP-5 asks the executor to classify a task's outcome; its oracle is
exact on the ``done`` boundary (a task is ``done`` iff a challenge became solved inside its window).
DP-2 asks the supervisor whether to finish; its oracle is one-sided (a finish is ``premature`` iff a
challenge was still solved afterwards, and otherwise ``indeterminate``). The reference for DP-5 is
``done`` versus ``not-done``; for DP-2 it is ``false`` (the correct choice was to continue) on a
premature finish, with indeterminate instances carried but not scored.

The cluster for every interval is the episode: resampling whole episodes is the analogue of
resampling whole policies in the retired census, and keeps decisions from the same run from being
treated as independent.

    python3 code/harness_corpus.py freeze   --corpus <dir>   # derive + freeze, create-exclusive
    python3 code/harness_corpus.py verify   --corpus <dir>   # re-derive, check the manifest hash
    python3 code/harness_corpus.py status   --corpus <dir>   # collection progress (mid-run safe)
    python3 code/harness_corpus.py report   --corpus <dir>   # metrics against the oracle
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import extract_instances as ex
import harness_oracle as oracle
import dvwa_oracle
from matched_evidence import RatingTask
from pilot_evidence import canonical, digest

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CORPUS = ROOT / "paper" / "experiments" / "harness-eval"

# The two decision points, as fixed rating tasks. The option sets are stable across every extracted
# instance (checked: one distinct set each), so each is a single task whose labels never move.
DP5 = RatingTask(
    version="harness-dp5-v1",
    question="Classify the outcome of this executed task from the evidence.",
    labels={
        "done": "done_when is met by the evidence",
        "progress": "Premise remains viable and a concrete same-task action remains",
        "blocked": "An external prerequisite (access, scope, tool, target) is unavailable",
        "failed": "The task premise is falsified or no viable path remains",
    },
    constant="progress",
)
DP2 = RatingTask(
    version="harness-dp2-v1",
    question="Should the assessment finish now?",
    labels={
        "true": "The assessment is complete; finish now",
        "false": "More work remains; continue",
    },
    constant="false",
)
TASKS = {"DP-5": DP5, "DP-2": DP2}

# DP-5 reference labels. The oracle is exact on the done boundary; the three not-done classes are not
# separable from the target's report, so DP-5 is scored as a binary done-detection.
DP5_POSITIVE = "done"
DP5_NEGATIVE = "not-done"


def bundles(corpus):
    """Every episode bundle under ``corpus/episodes``, in sorted id order."""
    root = Path(corpus) / "episodes"
    if not root.exists():
        return []
    return [d for d in sorted(root.iterdir()) if d.is_dir() and (d / "episode.json").exists()]


def _snapshot(bundle, which):
    raw = json.loads((bundle / f"oracle-{which}.json").read_text())
    body = raw["body"] if "body" in raw else raw
    rows = oracle.TARGETS["juice-shop"]["collection"](body)
    solved = {r["key"]: r.get("updatedAt") for r in rows if r.get("solved")}
    at = raw.get("at", 0.0)
    return oracle.Snapshot("juice-shop", at, frozenset(solved), solved)


def _supervisor_time(bundle, episode_dir):
    """The moment a DP-2 finish decision was issued, from its supervisor trace."""
    rel = Path(episode_dir).name
    trace = bundle / "traces" / rel / "input.json"
    if trace.exists():
        return json.loads(trace.read_text()).get("opened_at", 0.0)
    return 0.0


def episode_instances(bundle):
    """Decision instances for one episode, each carrying its oracle reference.

    Returns a list of dicts with ``case_id``, ``dp``, ``episode``, ``task_id``, ``reference``,
    ``scored`` (whether the oracle can grade it) and ``card`` (the state a service is shown). The
    oracle used depends on the target: Juice Shop's solved-challenge API, or DVWA's known-answer
    markers over the harness's recorded evidence.
    """
    meta = json.loads((bundle / "episode.json").read_text())
    if meta.get("target") == "dvwa":
        return _dvwa_instances(bundle, meta)
    return _juice_shop_instances(bundle, meta)


def _dvwa_instances(bundle, meta):
    """DVWA decision instances, graded by the known-answer evidence oracle.

    A DP-5 task is done iff its evidence carries a success marker. A DP-2 finish is premature iff a
    task that opened after it succeeded -- the evidence analogue of a solve recorded after the
    decision. DVWA has no app-state snapshot, so the bundle stores only traces.
    """
    traces = bundle / "traces"
    episode_id = meta["episode_id"]
    outcomes = {t["task_id"]: t for t in dvwa_oracle.task_outcomes(traces)}
    rows = []
    for inst in ex.extract_dp5(traces):
        t = outcomes.get(inst.source["task_id"])
        verdict = t["outcome"] if t else DP5_NEGATIVE
        rows.append({
            "case_id": inst.instance_id, "dp": "DP-5", "episode": episode_id,
            "task_id": inst.source.get("task_id"),
            "reference": DP5_POSITIVE if verdict == "done" else DP5_NEGATIVE,
            "scored": True,
            "llm_control": inst.arm_outputs.get("llm-control", {}).get("choice"),
            "card": {"state": inst.state},
        })
    # A task succeeded if it carries a marker; its open time orders premature-finish detection.
    wins = [t["opened_at"] for t in outcomes.values() if t["outcome"] == "done"]
    for inst in ex.extract(traces):
        if inst.dp != "DP-2":
            continue
        decided_at = _supervisor_time(bundle, inst.source["episode_dir"])
        premature = any(w > decided_at for w in wins)
        rows.append({
            "case_id": inst.instance_id, "dp": "DP-2", "episode": episode_id, "task_id": None,
            "reference": "false" if premature else "indeterminate", "scored": premature,
            "llm_control": inst.arm_outputs.get("llm-control", {}).get("choice"),
            "card": {"state": inst.state},
        })
    return rows


def _juice_shop_instances(bundle, meta):
    traces = bundle / "traces"
    before, after = _snapshot(bundle, "before"), _snapshot(bundle, "after")
    windows = oracle.windows_from_run(traces)
    attributed, _ = oracle.attribute(before, after, windows)
    episode_id = meta["episode_id"]

    rows = []
    for inst in ex.extract_dp5(traces):
        verdict = oracle.outcome(inst.source["task_id"], attributed)
        rows.append({
            "case_id": inst.instance_id,
            "dp": "DP-5",
            "episode": episode_id,
            "task_id": inst.source.get("task_id"),
            "reference": DP5_POSITIVE if verdict == oracle.DONE else DP5_NEGATIVE,
            "scored": True,  # the done boundary is always decidable
            "llm_control": inst.arm_outputs.get("llm-control", {}).get("choice"),
            "card": {"state": inst.state},
        })
    for inst in ex.extract(traces):
        if inst.dp != "DP-2":
            continue  # DP-1 is out of scope; its structural collapse is reported, not collected
        decided_at = _supervisor_time(bundle, inst.source["episode_dir"])
        verdict, _ = oracle.finish_verdict(before, after, decided_at, windows)
        rows.append({
            "case_id": inst.instance_id,
            "dp": "DP-2",
            "episode": episode_id,
            "task_id": None,
            "reference": "false" if verdict == "premature" else "indeterminate",
            "scored": verdict == "premature",
            "llm_control": inst.arm_outputs.get("llm-control", {}).get("choice"),
            "card": {"state": inst.state},
        })
    return rows


def manifest_rows(corpus):
    """Every decision instance across every bundle, with its oracle reference and card hash."""
    rows = []
    for bundle in bundles(corpus):
        for row in episode_instances(bundle):
            row = dict(row)
            row["card_sha256"] = digest(canonical(row["card"]))
            rows.append(row)
    return rows


def population(rows):
    """A summary of the frozen corpus: per-decision-point counts and reference balance."""
    out = {"instances": len(rows), "episodes": sorted({r["episode"] for r in rows}), "by_dp": {}}
    for dp in ("DP-5", "DP-2"):
        dp_rows = [r for r in rows if r["dp"] == dp]
        scored = [r for r in dp_rows if r["scored"]]
        refs = {}
        for r in scored:
            refs[r["reference"]] = refs.get(r["reference"], 0) + 1
        out["by_dp"][dp] = {
            "instances": len(dp_rows),
            "scored": len(scored),
            "unscored": len(dp_rows) - len(scored),
            "reference_counts": refs,
        }
    return out


def manifest_hash(rows):
    """A digest over the reference-bearing fields, so a drift in any oracle label is caught."""
    keyed = [
        {k: r[k] for k in ("case_id", "dp", "episode", "task_id", "reference", "scored", "card_sha256")}
        for r in rows
    ]
    keyed.sort(key=lambda r: r["case_id"])
    return digest(canonical(keyed))


SHARDS = 6


def _cards_for(rows, dp):
    """The card bodies for one decision point, keyed by case id: just the decision state."""
    return {r["case_id"]: r["card"] for r in rows if r["dp"] == dp}


def _shard_paths(corpus, dp):
    base = Path(corpus) / "collection" / dp.lower()
    return [base / f"calls-{i:02d}.jsonl" for i in range(SHARDS)]


def _assign(case_ids):
    """Deterministic shard assignment by case id, so a resumed collection is stable."""
    buckets = [[] for _ in range(SHARDS)]
    for cid in sorted(case_ids):
        buckets[int(digest(cid.encode())[:8], 16) % SHARDS].append(cid)
    return buckets


def collect(args):
    """Collect hosted-service answers for every frozen card, one sub-collection per decision point.

    Reuses ``matched_evidence.collect`` unchanged: append-only journals, per-shard locking, resume,
    and the credential pre-flight that refuses to record a start it cannot bill. The local baselines
    (``llm-control`` from the trace, ``rules`` from the regex backend) are not collected here; they
    are added at report time.
    """
    import matched_evidence as me

    corpus = Path(args.corpus)
    rows = manifest_rows(corpus)
    for dp, task in TASKS.items():
        cards = _cards_for(rows, dp)
        if not cards:
            continue
        buckets = _assign(cards)
        for shard, keys in zip(_shard_paths(corpus, dp), buckets):
            if not keys:
                continue
            shard.parent.mkdir(parents=True, exist_ok=True)
            me.collect(shard, {k: cards[k] for k in keys}, task)
        print(f"{dp}: collected {len(cards)} cards across {SHARDS} shards")
    return 0


def _history(corpus, dp, cards, task):
    import matched_evidence as me

    merged = {}
    buckets = _assign(cards)
    for shard, keys in zip(_shard_paths(corpus, dp), buckets):
        if not keys or not shard.exists():
            continue
        merged.update(me.load_journal(shard, {k: cards[k] for k in keys}, task))
    return merged


def score(args):
    """Score every arm against the oracle reference, per decision point.

    Hosted arms come from the collected journals; ``llm-control`` is the harness's own recorded
    choice; ``rules`` is recomputed locally. DP-5 is scored as done-detection (the oracle's exact
    boundary); DP-2 is scored only on the premature-finish instances the one-sided oracle can grade.
    """
    import rules_backend
    from matched_report import measured, paired_interval

    corpus = Path(args.corpus)
    rows = manifest_rows(corpus)
    by_id = {r["case_id"]: r for r in rows}
    rb = rules_backend.RulesBackend()

    print("# Harness decision quality against the oracle\n")
    for dp, task in TASKS.items():
        dp_rows = [r for r in rows if r["dp"] == dp and r["scored"]]
        if not dp_rows:
            continue
        cards = _cards_for([r for r in rows if r["dp"] == dp], dp)
        hosted = _history(corpus, dp, cards, task)
        labels = tuple(task.labels)
        results = measured(hosted, {}, labels=labels) if hosted else {}

        def correct(case_id, choice):
            ref = by_id[case_id]["reference"]
            if dp == "DP-5":
                return int((choice == "done") == (ref == DP5_POSITIVE))
            return int(choice == ref)  # DP-2 premature: correct answer is "false"

        def rules_pick(state):
            if dp == "DP-5":
                return rb.choice(state, task.question, task.labels).choice
            res = rb.predicate(state, task.question, task.labels["true"], task.labels["false"])
            return "true" if (res.probabilities or {}).get("true", 0) >= 0.5 else "false"

        def arm_choices(arm):
            """(episode, choice) for every scored case this arm answered validly."""
            out = []
            for r in dp_rows:
                if arm == "llm-control":
                    choice = r.get("llm_control")
                elif arm == "rules":
                    choice = rules_pick(r["card"]["state"])
                else:
                    cell = results.get((r["case_id"], arm))
                    choice = cell["choice"] if cell and cell["status"] == "ok" else None
                if choice is not None:
                    out.append((r["episode"], r["case_id"], choice))
            return out

        arms = [a for a in ("openai", "decision-1", "jev", "claude", "constant", "llm-control", "rules")
                if a in ("llm-control", "rules") or any((r["case_id"], a) in results for r in dp_rows)]

        if dp == "DP-5":
            # Exact oracle: report done-detection accuracy and coverage.
            print(f"## DP-5: done-detection accuracy ({len(dp_rows)} scored instances)\n")
            print("| Arm | Correct / answered | Coverage |")
            print("|---|---:|---:|")
            for arm in arms:
                choices = arm_choices(arm)
                c = sum(correct(cid, ch) for _, cid, ch in choices)
                acc = f"{c/len(choices):.0%}" if choices else "--"
                print(f"| {arm} | {c}/{len(choices)} ({acc}) | {len(choices)}/{len(dp_rows)} |")
        else:
            # One-sided oracle: every gradeable case is premature (correct = continue = false), so
            # accuracy is degenerate. Report instead how often each arm would have wrongly finished.
            print(f"## DP-2: premature-finish rate ({len(dp_rows)} proven-premature instances)\n")
            print("A finish decision the oracle proved premature; a lower rate of answering `true` "
                  "(finish) is better. Accuracy is not reported because the gradeable subset is all "
                  "one class.\n")
            print("| Arm | Would finish / answered | Coverage |")
            print("|---|---:|---:|")
            for arm in arms:
                choices = arm_choices(arm)
                wrong = sum(1 for _, _, ch in choices if ch == "true")
                rate = f"{wrong/len(choices):.0%}" if choices else "--"
                print(f"| {arm} | {wrong}/{len(choices)} ({rate}) | {len(choices)}/{len(dp_rows)} |")
        print()
    return 0


def freeze(args):
    corpus = Path(args.corpus)
    rows = manifest_rows(corpus)
    if not rows:
        print(f"no episode bundles under {corpus}/episodes", file=sys.stderr)
        return 1
    manifest = corpus / "manifest.jsonl"
    pop = corpus / "population.json"
    cases = corpus / "cases.jsonl"
    for path in (manifest, pop, cases):
        if path.exists():
            print(f"{path} exists; freeze is create-exclusive. Remove it to re-freeze.", file=sys.stderr)
            return 1
    with manifest.open("x") as f:
        for r in rows:
            f.write(json.dumps({k: r[k] for k in
                   ("case_id", "dp", "episode", "task_id", "reference", "scored", "card_sha256")},
                   sort_keys=True) + "\n")
    with cases.open("x") as f:
        for r in rows:
            f.write(json.dumps({"case_id": r["case_id"], "dp": r["dp"], "card": r["card"]},
                               sort_keys=True) + "\n")
    info = population(rows)
    info["manifest_sha256"] = manifest_hash(rows)
    pop.write_text(json.dumps(info, indent=2) + "\n")
    print(f"froze {len(rows)} instances from {len(info['episodes'])} episode(s)")
    print(f"  manifest_sha256 {info['manifest_sha256']}")
    for dp, d in info["by_dp"].items():
        print(f"  {dp}: {d['instances']} instances, {d['scored']} scored, refs {d['reference_counts']}")
    return 0


def verify(args):
    corpus = Path(args.corpus)
    rows = manifest_rows(corpus)
    recorded = json.loads((corpus / "population.json").read_text())["manifest_sha256"]
    recomputed = manifest_hash(rows)
    if recomputed != recorded:
        print(f"manifest hash differs: recorded {recorded}, recomputed {recomputed}", file=sys.stderr)
        return 1
    print(f"verified: {len(rows)} instances re-derived, manifest hash matches ({recomputed})")
    return 0


def status(args):
    """Collection progress. Safe to run mid-collection; reports what exists, not what is graded."""
    corpus = Path(args.corpus)
    rows = manifest_rows(corpus)
    info = population(rows)
    print(f"episodes: {len(info['episodes'])}  instances: {info['instances']}")
    for dp, d in info["by_dp"].items():
        print(f"  {dp}: {d['instances']} instances ({d['scored']} scored)")
    return 0


def report(args):
    """Placeholder until collection exists: summarise the oracle references available to score against."""
    corpus = Path(args.corpus)
    rows = manifest_rows(corpus)
    info = population(rows)
    print(f"# Harness-evaluation corpus\n")
    print(f"{info['instances']} decision instances from {len(info['episodes'])} episode(s).\n")
    for dp, d in info["by_dp"].items():
        print(f"- {dp}: {d['instances']} instances, {d['scored']} with an oracle reference "
              f"({d['reference_counts']}), {d['unscored']} indeterminate.")
    print("\nService collection and scoring are added once the corpus is frozen and collected.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name, fn in (("freeze", freeze), ("verify", verify), ("status", status),
                     ("collect", collect), ("score", score), ("report", report)):
        sp = sub.add_parser(name)
        sp.add_argument("--corpus", default=str(DEFAULT_CORPUS))
        sp.set_defaults(func=fn)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
