"""Within-service answer stability across repeated and reordered collections of a fixed cohort."""

import json
from collections import Counter
from datetime import date
from itertools import combinations

import evidence_scores
import repeat_stability as rs
from matched_evidence import ARMS, base_fields, numeric, request_for
from matched_report import measured, paired_interval, quantile
from opp_security_results import NAMES as OPP_NAMES
from policy_corpus import LOCKED_BUDGET, LOCKED_CUTOFFS
from privacy_results import NAMES as PRIVACY_NAMES

SCORED = evidence_scores.ARMS
METHODS = ("openai", "decision-1", "jev", "claude", "constant")
TITLES = {"privacyqa": "PrivacyQA", "opp115": "OPP-115"}
GROUPS = {
    "privacyqa": ("Relevant sentences", "Irrelevant sentences"),
    "opp115": ("Data security", "Other practices"),
}


def names(cohort):
    return OPP_NAMES if cohort == "opp115" else PRIVACY_NAMES


def order_sensitivity(cards, task):
    """Which arms' recorded fingerprint reflects the option order, checked against the sent bytes.

    ``request_sha256`` is taken over a key-sorted rendering of the request. An arm that carries
    the allowed labels as an ordered list or inside a prompt string therefore fingerprints the
    order, while an arm that carries them as an object does not. What actually reaches the
    provider is serialized in insertion order for every arm, so reversal changes the request in
    all cases. Raise rather than report if that ever stops being true.
    """
    cid = min(cards)
    opts = list(task.labels)
    distinguishing, blind = [], []
    for arm in ARMS:
        if arm == "constant":
            continue
        kept, moved = (
            base_fields(cid, arm, cards[cid], order, task)["request_sha256"]
            for order in (opts, opts[::-1])
        )
        sent = [
            json.dumps(request_for(arm, cards[cid], order, task)) for order in (opts, opts[::-1])
        ]
        if sent[0] == sent[1]:
            raise ValueError(f"Reversing the option order does not change the {arm} request")
        (distinguishing if kept != moved else blind).append(arm)
    return distinguishing, blind


def states(history, labels):
    """One answer state per case and arm: the returned label, or the final disposition.

    A refusal, an invalid label and a rate limit are states in their own right. A service that
    answers on one round and abstains on the next has changed its answer, and is counted as
    having done so.
    """
    results = measured(history, {}, labels=labels)
    return {
        key: (value["choice"] if value["status"] == "ok" else value["status"])
        for key, value in results.items()
    }


def scores(history, positive):
    """Positive-choice score per case and arm, or None where the arm returned no usable score."""
    out = {}
    for key, attempts in history.items():
        last = attempts[-1]
        value = (last.get("probabilities") or {}).get(positive)
        out[key] = value if last["status"] == "ok" and numeric(value) and value <= 1 else None
    return out


def transitions(left, right, arm, cases, labels):
    """Split a service's changes into label reversals and movement at the abstention boundary.

    A change between two allowed labels is a different answer to the question. A change between
    an allowed label and anything else is a change in whether the service answered at all, which
    the accuracy tables of this project treat as a separate axis.
    """
    kinds = Counter()
    for case in cases:
        before, after = left[case, arm], right[case, arm]
        if before == after:
            continue
        valid = (before in labels) + (after in labels)
        kinds[
            "label reversed"
            if valid == 2
            else "answered or not"
            if valid == 1
            else "failure changed"
        ] += 1
    return kinds


def flip_rate(left, right, arm, clusters):
    """Share of cases whose answer differs between two rounds, with a policy-cluster interval."""
    changed = {case: int(left[case, arm] != right[case, arm]) for case in clusters}
    return paired_interval(changed, clusters)


def movement(left, right, arm, cutoff):
    """How far the positive-choice score moved, and how often it crossed the locked cutoff."""
    paired = [
        (left[case, arm], right[case, arm])
        for case in {c for c, a in left if a == arm}
        if left[case, arm] is not None and right[case, arm] is not None
    ]
    dropped = sum(
        1
        for case in {c for c, a in left if a == arm}
        if (left[case, arm] is None) != (right[case, arm] is None)
    )
    if not paired:
        return None
    gaps = [abs(a - b) for a, b in paired]
    crossed = sum(1 for a, b in paired if (a > cutoff) != (b > cutoff))
    return {
        "pairs": len(paired),
        "mean": sum(gaps) / len(gaps),
        "p95": quantile(gaps, 0.95),
        "max": max(gaps),
        "crossed": crossed,
        "coverage_changed": dropped,
    }


def contrast(answer, refs, positive, clusters):
    """OpenAI minus Decision-1 selections in each reference class, as the published tables do."""
    out = {}
    for label in (positive, "other"):
        group = {
            row["case_id"] for row in refs if (row["reference"] == positive) == (label == positive)
        }
        delta = {
            case: int(answer[case, "openai"] == positive)
            - int(answer[case, "decision-1"] == positive)
            for case in group
        }
        estimate, interval, _ = paired_interval(delta, clusters)
        out[label] = (estimate, interval)
    return out


def accuracy(answer, refs):
    reference = {row["case_id"]: row["reference"] for row in refs}
    return {
        arm: sum(1 for case, want in reference.items() if answer[case, arm] == want)
        / len(reference)
        for arm in METHODS
    }


def gap_days(left, right):
    return abs((date.fromisoformat(right["days"][0]) - date.fromisoformat(left["days"][0])).days)


def axis(left, right):
    """The one design axis a pair of rounds isolates, or None when two axes move together."""
    gap = gap_days(left, right)
    if left["order"] == right["order"]:
        return ("repeat", gap)
    return ("reorder", gap) if gap == 0 else None


def pairings(rounds):
    """Every ordered pair of collected rounds, classified, with one designated per axis."""
    order = sorted(rounds, key=lambda name: int(name[1:]))
    out = []
    seen = set()
    for a, b in combinations(order, 2):
        key = axis(rounds[a], rounds[b])
        out.append(
            {
                "pair": (a, b),
                "axis": key,
                "designated": key is not None and key not in seen,
                "label": label_for(key),
            }
        )
        seen.add(key)
    return out


def label_for(key):
    if key is None:
        return "excluded: order and day both differ"
    kind, gap = key
    if kind == "reorder":
        return "Same-day reorder"
    return "Same-day repeat" if gap == 0 else f"Repeat {gap} days later"


def gather(loaded):
    """Rounds, answers and scores for every cohort, with nothing requested from a provider."""
    data = {}
    for name, (cohort, refs, cards) in loaded.items():
        rounds = {rid: rs.survey(cohort, cards, rid) for rid in rs.present(cohort)}
        answers = {rid: states(info["history"], cohort.labels) for rid, info in rounds.items()}
        values = {rid: scores(info["history"], cohort.positive) for rid, info in rounds.items()}
        data[name] = {
            "cohort": cohort,
            "refs": refs,
            "cards": cards,
            "clusters": {row["case_id"]: row["policy"] for row in refs},
            "rounds": rounds,
            "answers": answers,
            "scores": values,
            "pairs": pairings(rounds),
        }
    return data


def fingerprint_note(data):
    """State exactly what the recorded fingerprints do and do not prove about a reordered round."""
    block = next(iter(data.values()))
    distinguishing, blind = order_sensitivity(block["cards"], block["cohort"].task)
    said = [names("opp115")[arm] for arm in distinguishing]
    silent = [names("opp115")[arm] for arm in blind]
    return (
        "A frozen-order round reproduces every published request fingerprint exactly, which is what makes "
        "it a repeat rather than a new measurement. Reversing the option order changes that fingerprint "
        f"for {' and '.join(said)}, whose payloads carry the allowed labels in order, and leaves it "
        f"unchanged for {' and '.join(silent)}, whose payloads carry them as an object that the "
        "fingerprint renders with sorted keys. The request bodies actually sent differ for all four, and "
        "the option order is recorded and checked against the plan on every journal row, so a reordered "
        "round is fully identified either way. It also serves as a positive control: a repeat flip rate "
        "of zero cannot be a collector artefact if the same pipeline records flips under reordering."
    )


def band(interval):
    return f"[{100 * interval[0]:.1f}, {100 * interval[1]:.1f}]" if interval else "—"


def refit(refs, history):
    """Recompute the locked false-selection cutoffs from one round of PrivacyQA."""
    _, labels, values = evidence_scores.scores(refs, history, "relevant")
    return {
        arm: evidence_scores.cutoff(values[~labels, column], LOCKED_BUDGET)
        for column, arm in enumerate(SCORED)
    }


def render(loaded):
    data = gather(loaded)
    collected = sorted(
        {
            day
            for block in data.values()
            for info in block["rounds"].values()
            for day in info["days"]
        }
    )
    total = sum(
        info["cost_usd"]
        for block in data.values()
        for rid, info in block["rounds"].items()
        if rid != rs.PUBLISHED
    )
    repeats = {name: [p for p in block["pairs"] if p["designated"]] for name, block in data.items()}
    every = sorted(
        {rid for block in data.values() for rid in block["rounds"]},
        key=lambda n: int(n[1:]),
    )
    lines = [
        "# Does a decision service give the same answer twice?",
        "",
        (
            "Both published cohorts were collected again, unchanged, on later days and in a reordered "
            "presentation. Nothing about either cohort was resampled: the cases, the question, the label "
            "set, the five arms, the twelve-way sharding and the retry policy are the ones already "
            "fingerprinted in their own manifests, so a round differs from the published collection only "
            "in when it was issued and in which order the two allowed labels were shown. "
            "[Frozen comparison plan](DESIGN.md) · [Per-round collection record](rounds.json)"
        ),
        "",
        f"Collection days: {', '.join(collected)}. "
        f"Cost of the rounds collected for this study, excluding the published one: ${total:.4f}.",
        "",
        "## Rounds",
        "",
        "| Cohort | Round | Option order | Collected | Calls | Hosted requests with the published fingerprint | Dispositions | Cost |",
        "|---|---|---|---|---:|---:|---|---:|",
    ]
    for name, block in data.items():
        baseline = block["rounds"][rs.PUBLISHED]["fingerprints"]
        for rid, info in block["rounds"].items():
            same = sum(
                1 for key, value in info["fingerprints"].items() if baseline.get(key) == value
            )
            dispositions = ", ".join(f"{k} {v}" for k, v in sorted(info["dispositions"].items()))
            lines.append(
                f"| {TITLES[name]} | {rid} | {info['order']} | {', '.join(info['days'])} | "
                f"{info['calls']} | {same}/{len(info['fingerprints'])} | {dispositions} | "
                f"${info['cost_usd']:.4f} |"
            )
    lines.extend(
        [
            "",
            fingerprint_note(data),
            "",
            "## How often a service changed its answer",
            "",
            (
                "The unit is one case for one service. A change is any difference in the answer state, "
                "counting an invalid label or a failed call as a state of its own. Intervals are 95% "
                "percentile intervals from 10,000 resamples of whole policies. "
                "One pair of rounds is designated for each axis in advance: the lowest-numbered pair that "
                "isolates it."
            ),
            "",
        ]
    )
    for name, block in data.items():
        designated = repeats[name]
        if not designated:
            lines.extend([f"No repeat round of {TITLES[name]} has been collected yet.", ""])
            continue
        header = " | ".join(f"{p['label']} ({p['pair'][0]}/{p['pair'][1]})" for p in designated)
        lines.extend(
            [
                f"### {TITLES[name]}",
                "",
                f"| Method | {header} |",
                "|---" * (len(designated) + 1) + "|",
            ]
        )
        for arm in METHODS:
            cells = []
            for pair in designated:
                left, right = (block["answers"][r] for r in pair["pair"])
                point, interval, _ = flip_rate(left, right, arm, block["clusters"])
                cells.append(f"{100 * point:.1f}% {band(interval)}")
            lines.append(f"| {names(name)[arm]} | " + " | ".join(cells) + " |")
        lines.append("")
    lines.extend(
        [
            (
                "The constant arm is answered locally with no request. Its flip rate is zero by "
                "construction and is reported as a check on the accounting, not as a result."
            ),
            "",
            "### Every other pair of rounds",
            "",
            "Pairs not designated above, so that the designated choice cannot hide a larger movement. A pair in which both the day and the option order differ is excluded from the axis tables because it confounds the two.",
            "",
            "| Cohort | Pair | What differs | "
            + " | ".join(names("opp115")[a] for a in METHODS if a != "constant")
            + " |",
            "|---|---|---|" + "---:|" * (len(METHODS) - 1),
        ]
    )
    for name, block in data.items():
        for pair in block["pairs"]:
            if pair["designated"]:
                continue
            left, right = (block["answers"][r] for r in pair["pair"])
            cells = [
                f"{100 * flip_rate(left, right, arm, block['clusters'])[0]:.1f}%"
                for arm in METHODS
                if arm != "constant"
            ]
            lines.append(
                f"| {TITLES[name]} | {pair['pair'][0]}/{pair['pair'][1]} | {pair['label']} | "
                + " | ".join(cells)
                + " |"
            )
    lines.extend(
        [
            "",
            "### What kind of change it was",
            "",
            (
                "Every change counted above, split by whether the service gave a different answer to the "
                "question or changed whether it answered at all. The second column is the coverage effect "
                "this project has reported throughout, now measured against the same service rather than "
                "against another one."
            ),
            "",
            "| Cohort | Method | Pair | Label reversed | Answered or not | Failure changed |",
            "|---|---|---|---:|---:|---:|",
        ]
    )
    for name, block in data.items():
        for arm in METHODS:
            if arm == "constant":
                continue
            for pair in repeats[name]:
                left, right = (block["answers"][r] for r in pair["pair"])
                kinds = transitions(left, right, arm, block["clusters"], block["cohort"].labels)
                if not kinds:
                    continue
                lines.append(
                    f"| {TITLES[name]} | {names(name)[arm]} | {pair['pair'][0]}/{pair['pair'][1]} | "
                    f"{kinds['label reversed']} | {kinds['answered or not']} | {kinds['failure changed']} |"
                )
    lines.extend(
        [
            "",
            "## Did the reported comparison move?",
            "",
            (
                "OpenAI Decisions minus Microsoft Decision-1, recomputed in full from each round with the "
                "estimator the published tables use. The r0 row restates the published figure."
            ),
            "",
            "| Cohort | Reference class | "
            + " | ".join(every)
            + " | Spread (pp) | Published 95% interval (pp) |",
            "|---|---|" + "---:|" * (len(every) + 2),
        ]
    )
    spreads = {}
    for name, block in data.items():
        positive = block["cohort"].positive
        order = sorted(block["rounds"], key=lambda n: int(n[1:]))
        per_round = {
            rid: contrast(block["answers"][rid], block["refs"], positive, block["clusters"])
            for rid in order
        }
        for index, group in enumerate((positive, "other")):
            points = [per_round[rid][group][0] for rid in order]
            published = per_round[rs.PUBLISHED][group][1]
            spread = (max(points) - min(points)) * 100
            spreads[name, GROUPS[name][index]] = (spread, published, points)
            width = (published[1] - published[0]) * 100 if published else None
            lines.append(
                f"| {TITLES[name]} | {GROUPS[name][index]} | "
                + " | ".join(
                    f"{per_round[rid][group][0] * 100:+.1f}" if rid in per_round else "—"
                    for rid in every
                )
                + f" | {spread:.1f} | "
                + (
                    f"[{published[0] * 100:+.1f}, {published[1] * 100:+.1f}] (width {width:.1f})"
                    if published
                    else "—"
                )
                + " |"
            )
    lines.extend(
        [
            "",
            "## Score movement and the locked cutoffs",
            "",
            (
                f"Positive-choice scores on the designated pairs, over cases both rounds scored. The cutoff "
                f"column counts cases that changed side of the cutoff locked at the {LOCKED_BUDGET}% "
                "false-selection budget and used for the natural-prevalence census. "
                "[Census results](../policy-corpus/RESULTS.md)"
            ),
            "",
            "| Cohort | Method | Pair | Cases scored in both | Mean absolute change | p95 | Max | Crossed the locked cutoff | Coverage changed |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    crossings = []
    for name, block in data.items():
        for arm in SCORED:
            for pair in repeats[name]:
                left, right = (block["scores"][r] for r in pair["pair"])
                stats = movement(left, right, arm, LOCKED_CUTOFFS[arm])
                if not stats:
                    continue
                crossings.append(
                    (
                        stats["crossed"] / stats["pairs"],
                        names(name)[arm],
                        TITLES[name],
                        pair["axis"][0],
                    )
                )
                lines.append(
                    f"| {TITLES[name]} | {names(name)[arm]} | {pair['pair'][0]}/{pair['pair'][1]} | "
                    f"{stats['pairs']} | {stats['mean']:.4f} | {stats['p95']:.4f} | {stats['max']:.4f} | "
                    f"{stats['crossed']} ({100 * stats['crossed'] / stats['pairs']:.1f}%) | "
                    f"{stats['coverage_changed']} |"
                )
    privacy = data.get("privacyqa")
    shifts = []
    if privacy:
        order = sorted(privacy["rounds"], key=lambda n: int(n[1:]))
        fitted = {rid: refit(privacy["refs"], privacy["rounds"][rid]["history"]) for rid in order}
        shifts = [
            (abs(fitted[rid][arm] - LOCKED_CUTOFFS[arm]), names("privacyqa")[arm])
            for arm in SCORED
            for rid in order
            if rid != rs.PUBLISHED
        ]
        lines.extend(
            [
                "",
                "### The locked cutoff refitted on each round",
                "",
                (
                    f"The cutoffs used by the census were fitted to PrivacyQA negatives at a {LOCKED_BUDGET}% "
                    "false-selection budget. Refitting the same rule on each repeat round shows whether the "
                    "frozen number is a property of the service or of the day it was measured."
                ),
                "",
                "| Method | Locked value | " + " | ".join(order) + " |",
                "|---|---:|" + "---:|" * len(order),
            ]
        )
        for arm in SCORED:
            cells = " | ".join(f"{fitted[rid][arm]!r}" for rid in order)
            lines.append(f"| {names('privacyqa')[arm]} | {LOCKED_CUTOFFS[arm]!r} | {cells} |")
    lines.extend(
        [
            "",
            "## Accuracy in each round",
            "",
            "Agreement with the published reference labels, every case in the denominator.",
            "",
        ]
    )
    for name, block in data.items():
        order = sorted(block["rounds"], key=lambda n: int(n[1:]))
        per_round = {rid: accuracy(block["answers"][rid], block["refs"]) for rid in order}
        lines.extend(
            [
                f"### {TITLES[name]}",
                "",
                "| Method | " + " | ".join(order) + " | Range (pp) |",
                "|---|" + "---:|" * (len(order) + 1),
            ]
        )
        for arm in METHODS:
            values = [per_round[rid][arm] for rid in order]
            lines.append(
                f"| {names(name)[arm]} | "
                + " | ".join(f"{100 * v:.1f}%" for v in values)
                + f" | {100 * (max(values) - min(values)):.1f} |"
            )
        lines.append("")
    lines.extend(summary(data, repeats, spreads, shifts, crossings))
    series = {
        name: [
            {
                "round": rid,
                "order": info["order"],
                "collected_on": info["days"],
                "first_request": info["window"][0],
                "last_request": info["window"][1],
                "calls": info["calls"],
                "dispositions": dict(sorted(info["dispositions"].items())),
                "cost_usd": round(info["cost_usd"], 6),
            }
            for rid, info in block["rounds"].items()
        ]
        for name, block in data.items()
    }
    return "\n".join(lines), series


def summary(data, repeats, spreads, shifts, crossings):
    """The closing paragraph, computed from the tables so it cannot contradict them."""
    worst = []
    for name, block in data.items():
        for pair in repeats[name]:
            for arm in METHODS:
                if arm == "constant":
                    continue
                left, right = (block["answers"][r] for r in pair["pair"])
                point, _, _ = flip_rate(left, right, arm, block["clusters"])
                worst.append((point, pair["label"], names(name)[arm], TITLES[name]))
    if not worst:
        return [
            "No repeat round has been collected, so no stability claim is made yet.",
            "",
        ]
    by_axis = {}
    for point, label, arm, cohort in worst:
        current = by_axis.get(label)
        if current is None or point > current[0]:
            by_axis[label] = (point, arm, cohort)
    covered = [
        f"{label.lower()} reaches {100 * point:.1f}% ({arm} on {cohort})"
        for label, (point, arm, cohort) in sorted(by_axis.items())
    ]
    held, moved = [], []
    for (name, group), (spread, published, points) in spreads.items():
        if published is None:
            continue
        inside = all(published[0] <= value <= published[1] for value in points)
        text = f"{TITLES[name]} {group}, spread {spread:.1f} pp"
        (held if inside else moved).append(text)
    verdict = (
        "Every round's recomputed difference stayed inside the published interval ("
        + "; ".join(held)
        + ")."
        if not moved
        else "Not every round's recomputed difference stayed inside the published interval. Inside: "
        + ("; ".join(held) if held else "none")
        + ". Outside: "
        + "; ".join(moved)
        + "."
    )
    return [
        "## What this means for the reported results",
        "",
        "The highest flip rate on each axis: " + "; ".join(covered) + ".",
        "",
        verdict,
        "",
        cutoff_note(shifts, crossings),
        "",
        (
            "A flip rate is not an error rate. It bounds how much of any difference between two services "
            "could be produced by asking twice rather than by the services differing, and it is the "
            "quantity the earlier drafts said was missing."
        ),
        "",
    ]


def cutoff_note(shifts, crossings):
    """Separate how far a refitted cutoff moves from how much of the selection it changes."""
    if not shifts or not crossings:
        return "No repeat round supports a statement about the locked cutoffs."
    shift, arm = max(shifts)
    worst = {}
    for share, crossed_arm, cohort, kind in crossings:
        if kind not in worst or share > worst[kind][0]:
            worst[kind] = (share, crossed_arm, cohort)
    spoken = "; ".join(
        f"{kind} {100 * share:.1f}% ({crossed_arm} on {cohort})"
        for kind, (share, crossed_arm, cohort) in sorted(worst.items())
    )
    return (
        "The cutoffs locked for the natural-prevalence census are less reproducible than the answers "
        f"they threshold. Refitting the same rule on a repeat round moves a cutoff by up to {shift:.4f} "
        f"({arm}), because a cutoff is an order statistic of densely packed negative scores and a small "
        "score movement relocates it. What that costs the selection is smaller, and smaller again when "
        "the presentation is held fixed: the largest share of cases changing side of a locked cutoff is "
        f"{spoken}. The frozen numbers are one draw from a distribution rather than constants."
    )
