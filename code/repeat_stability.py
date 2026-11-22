"""Repeat the two published collections under a fixed design and measure answer stability."""

import argparse
import json
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import opp_security
import privacy_evidence
from matched_evidence import ARMS, RatingTask, collect, load_journal, schedule
from pilot_evidence import read_lines
from privacy_evidence import SHARDS, shards
from select_opp_security_segments import EXPERIMENTS

OUT = EXPERIMENTS / "repeat-stability"
PUBLISHED = "r0"
ROUND = re.compile(r"^r(0|[1-9][0-9]*)$")

# A round presents the allowed labels either exactly as the published collection did, or in the
# opposite order. Both cohorts are binary, so a reversal re-presents every single case: a reorder
# round shares no request fingerprint with the published one and cannot be served from a cache
# keyed on the request. The transform runs after the draw and consumes no random state, so the
# cards, the arms and their sequence are identical to the published plan.
ORDERS = {"frozen": None, "reversed": lambda opts: opts[::-1]}


@dataclass(frozen=True)
class Cohort:
    name: str
    task: RatingTask
    source: Path
    positive: str

    @property
    def labels(self):
        return tuple(self.task.labels)


COHORTS = {
    cohort.name: cohort
    for cohort in (
        Cohort("privacyqa", privacy_evidence.TASK, privacy_evidence.OUT, "relevant"),
        Cohort("opp115", opp_security.TASK, opp_security.OUT, "yes"),
    )
}


def inputs(name, archive):
    """The already-published cohort, re-verified against its own frozen manifest."""
    cohort = COHORTS[name]
    if name == "privacyqa":
        refs, cards, _ = privacy_evidence.frozen()
    else:
        refs, cards = opp_security.inputs(archive)
    return cohort, refs, cards


def directory(cohort, round_id):
    if not ROUND.match(round_id):
        raise ValueError("A round is named r0 for the published collection, then r1, r2, ...")
    return cohort.source if round_id == PUBLISHED else OUT / cohort.name / round_id


def present(cohort):
    """Round identifiers on disk, published collection first."""
    base = OUT / cohort.name
    found = [PUBLISHED]
    if base.exists():
        found += [p.name for p in base.iterdir() if p.is_dir() and ROUND.match(p.name)]
    return sorted(set(found), key=lambda name: int(name[1:]))


def rows_of(cards, path_dir):
    for path, _ in shards(cards, path_dir):
        if path.exists():
            yield from read_lines(path)


def detect_order(cohort, cards, path_dir):
    """Name the option order a collected round used, then validate every journal against it.

    Each shard is collected with its own card subset, so the draw that fixes an option order
    runs per shard. The plan a round is checked against is therefore built shard by shard.
    """
    batches = [(path, batch) for path, batch in shards(cards, path_dir) if path.exists()]
    sample = next(((batch, row) for path, batch in batches for row in read_lines(path)), None)
    if sample is None:
        raise ValueError(f"No journal entries under {path_dir}")
    batch, row = sample
    for name, order in ORDERS.items():
        plan = {(cid, arm): opts for cid, arm, opts in schedule(batch, cohort.task, order)}
        if row["option_order"] != plan[row["case_id"], row["arm"]]:
            continue
        for path, shard in batches:
            load_journal(path, shard, cohort.task, order)
        return name, order
    raise ValueError(f"Option order under {path_dir} matches no registered plan")


def outcomes(cohort, cards, path_dir, order):
    """Closed attempts for every case and arm, or a refusal to report a partial round."""
    history = {}
    for path, batch in shards(cards, path_dir):
        history.update(load_journal(path, batch, cohort.task, order))
    if set(history) != {(cid, arm) for cid in cards for arm in ARMS} or any(
        entry is None for attempts in history.values() for entry in attempts
    ):
        raise ValueError(f"Incomplete collection under {path_dir}")
    return history


def fingerprints(cards, path_dir):
    """The request fingerprint each hosted call actually carried, as recorded in the journal."""
    out = {}
    for row in rows_of(cards, path_dir):
        if row["event"] == "start" and row["request_sha256"]:
            out[row["case_id"], row["arm"]] = row["request_sha256"]
    return out


def collected_on(cards, path_dir):
    """The UTC dates on which requests were issued, and the first and last request time."""
    stamps = sorted(row["at"] for row in rows_of(cards, path_dir) if row["event"] == "start")
    if not stamps:
        raise ValueError(f"No request timestamps under {path_dir}")
    return sorted({stamp[:10] for stamp in stamps}), (stamps[0], stamps[-1])


def spend(history):
    amounts = [entry.get("cost_usd") for attempts in history.values() for entry in attempts]
    return sum(value for value in amounts if isinstance(value, (int, float)))


def survey(cohort, cards, round_id):
    """Everything about one collected round that the report and the audit both need."""
    path_dir = directory(cohort, round_id)
    name, order = detect_order(cohort, cards, path_dir)
    history = outcomes(cohort, cards, path_dir, order)
    days, window = collected_on(cards, path_dir)
    return {
        "round": round_id,
        "order": name,
        "days": days,
        "window": window,
        "calls": sum(len(attempts) for attempts in history.values()),
        "dispositions": Counter(attempts[-1]["status"] for attempts in history.values()),
        "cost_usd": spend(history),
        "fingerprints": fingerprints(cards, path_dir),
        "history": history,
    }


def run_batch(item):
    path, cards, task, order = item
    collect(path, cards, task, order)


def issue(cohort, cards, round_id, order_name):
    """Open a repeat round and close every case and arm in it."""
    if round_id == PUBLISHED:
        raise ValueError("The published collection is read-only")
    path_dir = directory(cohort, round_id)
    path_dir.mkdir(parents=True, exist_ok=True)
    order = ORDERS[order_name]
    work = [(path, batch, cohort.task, order) for path, batch in shards(cards, path_dir)]
    with ThreadPoolExecutor(max_workers=SHARDS) as executor:
        list(executor.map(run_batch, work))


def planned(cohort, cards):
    """What one further round of this cohort costs, priced from the published round."""
    published = survey(cohort, cards, PUBLISHED)
    billable = sum(1 for _, arm in published["history"] if arm != "constant")
    return {
        "cohort": cohort.name,
        "task": cohort.task.version,
        "cases": len(cards),
        "arms": len(ARMS),
        "calls_per_round": len(cards) * len(ARMS),
        "billable_calls_per_round": billable,
        "published_round_cost_usd": round(published["cost_usd"], 4),
        "estimated_cost_per_round_usd": round(published["cost_usd"], 4),
        "rounds_on_disk": present(cohort),
    }


def audit(cohort, cards):
    """Offline description of every round of this cohort, with no requests issued."""
    reference = None
    report = []
    for round_id in present(cohort):
        info = survey(cohort, cards, round_id)
        keys = sorted(info["fingerprints"])
        if reference is None:
            reference = info["fingerprints"]
        same = sum(1 for key in keys if info["fingerprints"][key] == reference.get(key))
        report.append(
            {
                "round": info["round"],
                "order": info["order"],
                "collected_on": info["days"],
                "first_request": info["window"][0],
                "last_request": info["window"][1],
                "calls": info["calls"],
                "dispositions": dict(sorted(info["dispositions"].items())),
                "cost_usd": round(info["cost_usd"], 4),
                "hosted_requests": len(keys),
                "fingerprints_identical_to_r0": same,
            }
        )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "audit", "collect", "report"))
    parser.add_argument("archive", type=Path)
    parser.add_argument("--cohort", choices=sorted(COHORTS), action="append")
    parser.add_argument("--round")
    parser.add_argument("--order", choices=sorted(ORDERS), default="frozen")
    args = parser.parse_args()
    names = args.cohort or sorted(COHORTS)
    if args.action == "collect":
        if not args.round or len(names) != 1:
            parser.error("Collecting requires exactly one --cohort and one --round")
        cohort, _, cards = inputs(names[0], args.archive)
        print(json.dumps(planned(cohort, cards), indent=2), flush=True)
        issue(cohort, cards, args.round, args.order)
        return
    if args.action == "report":
        from repeat_stability_results import render

        loaded = {}
        for name in sorted(COHORTS):
            cohort, refs, cards = inputs(name, args.archive)
            loaded[name] = (cohort, refs, cards)
        markdown, series = render(loaded)
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "RESULTS.md").write_text(markdown)
        (OUT / "rounds.json").write_text(json.dumps(series, indent=2) + "\n")
        return
    out = {}
    for name in names:
        cohort, _, cards = inputs(name, args.archive)
        out[name] = planned(cohort, cards) if args.action == "plan" else audit(cohort, cards)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
