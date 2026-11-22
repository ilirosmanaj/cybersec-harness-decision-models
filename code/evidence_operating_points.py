"""Calibration and expected decision cost at chosen operating points on the frozen cohorts."""

import argparse
import math
from dataclasses import dataclass
from pathlib import Path

import evidence_scores
import opp_security
import privacy_evidence
from matched_report import paired_interval
from privacy_results import NAMES
from select_opp_security_segments import count

SCORED_ARMS = evidence_scores.ARMS
DEFAULT_ARMS = ("openai", "decision-1", "jev", "claude", "constant")
RATIOS = (0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0)
GRID = tuple(10 ** (k / 12) for k in range(-12, 25))
BINS = 10
LOCKED_BUDGET = 10
OUT = opp_security.OUT.parent / "operating-points"
REFERENCE_ARMS = ("always-positive",)
# The `constant` arm already is the always-negative rule, so only its label is corpus-specific here.
LABELS = dict(NAMES, constant="Always negative", **{"always-positive": "Always positive"})


def ratio_label(r):
    text = f"{r:.3g}"
    return text.rstrip("0").rstrip(".") if "." in text else text



@dataclass(frozen=True)
class Cohort:
    """One frozen cohort, restricted to the cases every scored arm scored."""

    name: str
    positive: str
    case_ids: tuple
    policies: dict
    labels: dict
    scores: dict
    defaults: dict
    aucs: dict
    full_n: int
    unscored: dict
    nonfinal: dict
    source_prevalence: float

    @property
    def n(self):
        return len(self.case_ids)

    @property
    def prevalence(self):
        return sum(self.labels.values()) / self.n


def default_selections(case_ids, history, arm, positive):
    """An explicit positive choice on the last attempt. Anything else is a non-selection."""
    out = {}
    for cid in case_ids:
        last = history[cid, arm][-1]
        out[cid] = last["status"] == "ok" and last["prediction"] == positive
    return out


def cohort(name, positive, refs, history, source_prevalence):
    rows = evidence_scores.rows(refs, history, positive)
    joint = [row for row in rows if not row["missing"]]
    case_ids = tuple(row["case_id"] for row in joint)
    scores = {arm: {r["case_id"]: r["scored"][arm] for r in joint} for arm in SCORED_ARMS}
    if "claude" in scores or "constant" in scores:
        raise ValueError("An unscored arm appeared in the score tables")
    policies, labels, values = evidence_scores.scores(refs, history, positive)
    aucs, _ = evidence_scores.rank_analysis(policies, labels, values)
    return Cohort(
        name=name,
        positive=positive,
        case_ids=case_ids,
        policies={r["case_id"]: r["policy"] for r in joint},
        labels={r["case_id"]: r["label"] for r in joint},
        scores=scores,
        defaults={a: default_selections(case_ids, history, a, positive) for a in DEFAULT_ARMS},
        aucs=dict(zip(SCORED_ARMS, aucs, strict=True)),
        full_n=len(rows),
        unscored={a: sum(1 for r in rows if a in r["missing"]) for a in SCORED_ARMS},
        nonfinal={
            a: sum(1 for cid in case_ids if history[cid, a][-1]["status"] != "ok")
            for a in DEFAULT_ARMS
        },
        source_prevalence=source_prevalence,
    )


def brier_score(scores, labels):
    """Mean squared error of the positive-class probability. Binary convention, not summed over classes."""
    return sum((scores[cid] - labels[cid]) ** 2 for cid in scores) / len(scores)


def bin_index(p, bins=BINS):
    return min(int(p * bins), bins - 1)


def reliability(scores, labels, bins=BINS):
    buckets = [[] for _ in range(bins)]
    for cid, p in scores.items():
        buckets[bin_index(p, bins)].append((p, labels[cid]))
    out = []
    for i, bucket in enumerate(buckets):
        if not bucket:
            continue
        mean_score = sum(p for p, _ in bucket) / len(bucket)
        observed = sum(1 for _, y in bucket if y) / len(bucket)
        out.append(
            {
                "lo": i / bins,
                "hi": (i + 1) / bins,
                "n": len(bucket),
                "mean_score": mean_score,
                "observed_rate": observed,
                "gap": mean_score - observed,
            }
        )
    return out


def expected_calibration_error(scores, labels, bins=BINS):
    """Calibration of the positive-class probability, which is the number being thresholded."""
    n = len(scores)
    return sum(b["n"] / n * abs(b["gap"]) for b in reliability(scores, labels, bins))


def top_label_ece(scores, labels, defaults, bins=BINS):
    """Confidence calibration of the returned label. Reported for comparison only."""
    buckets = [[] for _ in range(bins)]
    for cid, p in scores.items():
        selected = defaults[cid]
        confidence = p if selected else 1 - p
        buckets[bin_index(confidence, bins)].append((confidence, selected == labels[cid]))
    n = len(scores)
    return sum(
        len(b) / n * abs(sum(c for c, _ in b) / len(b) - sum(1 for _, ok in b if ok) / len(b))
        for b in buckets
        if b
    )


def thresholds(values):
    """Selection is ``score > t``; -inf selects every case and max(values) selects none."""
    return [-math.inf] + sorted(set(values))


def case_costs(selected, labels, ratio):
    """A missed positive costs 1.0 and a false selection costs ``ratio``."""
    out = {}
    for cid, label in labels.items():
        if selected[cid] and not label:
            out[cid] = ratio
        elif not selected[cid] and label:
            out[cid] = 1.0
        else:
            out[cid] = 0.0
    return out


def at_threshold(scores, t):
    return {cid: p > t for cid, p in scores.items()}


def mean_cost(selected, labels, ratio):
    """Expected cost per case. The point estimate only, without the policy bootstrap."""
    costs = case_costs(selected, labels, ratio)
    return sum(costs.values()) / len(costs)


def tally(selected, labels):
    true_selections = sum(1 for cid, s in selected.items() if s and labels[cid])
    false_selections = sum(1 for cid, s in selected.items() if s and not labels[cid])
    missed = sum(1 for cid, s in selected.items() if not s and labels[cid])
    return true_selections, false_selections, missed


def prevalence_cost(selected, labels, ratio, prevalence):
    positives = [cid for cid, y in labels.items() if y]
    negatives = [cid for cid, y in labels.items() if not y]
    fnr = sum(1 for cid in positives if not selected[cid]) / len(positives)
    fpr = sum(1 for cid in negatives if selected[cid]) / len(negatives)
    return prevalence * fnr + (1 - prevalence) * ratio * fpr


@dataclass(frozen=True)
class OperatingPoint:
    kind: str
    arm: str
    ratio: float
    threshold: float | None
    true_selections: int
    false_selections: int
    missed: int
    cost: float
    interval: tuple | None
    prevalence_cost: float


def evaluate(c, arm, ratio, selected, threshold, kind):
    costs = case_costs(selected, c.labels, ratio)
    point, interval, _ = paired_interval(costs, c.policies)
    true_selections, false_selections, missed = tally(selected, c.labels)
    return OperatingPoint(
        kind=kind,
        arm=arm,
        ratio=ratio,
        threshold=threshold,
        true_selections=true_selections,
        false_selections=false_selections,
        missed=missed,
        cost=point,
        interval=interval,
        prevalence_cost=prevalence_cost(selected, c.labels, ratio, c.source_prevalence),
    )


def sweep(c, arm, ratio):
    """Cost-minimizing threshold for one arm. Ties resolve to the largest threshold."""
    scores = c.scores[arm]
    best = None
    for t in thresholds(scores.values()):
        selected = at_threshold(scores, t)
        _, false_selections, missed = tally(selected, c.labels)
        key = (ratio * false_selections + missed, -t)
        if best is None or key < best[0]:
            best = (key, t)
    return best[1]


def contrast(c, costs_a, costs_b):
    return paired_interval({cid: costs_a[cid] - costs_b[cid] for cid in costs_a}, c.policies)


def default_costs(c, arm, ratio):
    return case_costs(c.defaults[arm], c.labels, ratio)


def flips(arms, points):
    """Contiguous ratio bands over which one arm has the lowest expected cost."""
    bands = []
    for ratio in GRID:
        winner = min(arms, key=lambda a: points[a, ratio])
        if bands and bands[-1][2] == winner:
            bands[-1] = (bands[-1][0], ratio, winner)
        else:
            bands.append((ratio, ratio, winner))
    return bands


def inversions(c, arm):
    """Whether the returned label is representable as a cutoff on the reported score."""
    selected = [s for cid, s in c.scores[arm].items() if c.defaults[arm][cid]]
    declined = [s for cid, s in c.scores[arm].items() if not c.defaults[arm][cid]]
    if not selected or not declined:
        return {"min_selected": None, "max_declined": None, "overlap": 0}
    lo, hi = min(selected), max(declined)
    overlap = sum(1 for s in selected if s <= hi) + sum(1 for s in declined if s >= lo)
    return {"min_selected": lo, "max_declined": hi, "overlap": overlap if hi >= lo else 0}


def locked_cutoffs(fit):
    """Service cutoffs fitted only to the fitting cohort's reference negatives."""
    return {
        arm: evidence_scores.cutoff(
            [s for cid, s in fit.scores[arm].items() if not fit.labels[cid]], LOCKED_BUDGET
        )
        for arm in SCORED_ARMS
    }


def selection_for(c, arm, ratio=None):
    if arm == "always-positive":
        return {cid: True for cid in c.case_ids}
    return c.defaults[arm]


def default_grid(c, arms, ratios):
    """Expected cost per case for every arm at every ratio. Point estimates, no bootstrap."""
    return {
        (arm, ratio): mean_cost(selection_for(c, arm), c.labels, ratio)
        for arm in arms
        for ratio in ratios
    }


def cost_table(points, arms, columns):
    lines = [
        "| FP:FN cost ratio | " + " | ".join(columns) + " |",
        "|---:|" + "---:|" * len(columns),
    ]
    for ratio in RATIOS:
        best = min(arms, key=lambda a: points[a, ratio])
        cells = []
        for arm in arms:
            cell = f"{points[arm, ratio]:.4f}"
            cells.append(f"**{cell}**" if arm == best else cell)
        lines.append(f"| {ratio:g} | " + " | ".join(cells) + " |")
    return lines


def report(cohorts, locked):
    lines = [
        "# What do the reported scores cost a reviewer at a chosen operating point?",
        "",
        (
            "This secondary analysis reuses the archived positive-choice scores and returned labels. "
            "It asks two questions the label-level comparison leaves open: are the reported scores calibrated "
            "probabilities, and which service is cheapest once the cost of inspecting an extra passage is "
            "stated explicitly. The unit is a jointly scored case in each cohort. "
            "[Analysis choices](DESIGN.md)"
        ),
        "",
        "## Calibration of the positive-choice score",
        "",
        "| Cohort | Method | Scored cases | AUC | Brier | ECE | Confidence ECE | Distinct scores | Returned label is a cutoff |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for c in cohorts.values():
        for arm in SCORED_ARMS:
            s, y = c.scores[arm], c.labels
            inv = inversions(c, arm)
            cut = "yes" if not inv["overlap"] else f"no ({inv['overlap']} cases overlap)"
            lines.append(
                f"| {c.name} | {NAMES[arm]} | {c.n} | {c.aucs[arm]:.3f} | {brier_score(s, y):.3f} "
                f"| {expected_calibration_error(s, y):.3f} | {top_label_ece(s, y, c.defaults[arm]):.3f} "
                f"| {len(set(s.values()))} | {cut} |"
            )
    lines.extend(
        [
            "",
            (
                "Brier and ECE score the positive-class probability, which is the quantity a cutoff acts on. "
                "Confidence ECE instead scores the returned label's own probability and is reported only for comparison; "
                "the two differ because a service can rank evidence well while reporting a poorly scaled number. "
                "AUC is reproduced from the [ranking analysis](../score-analysis/RESULTS.md) so the two reports cannot drift."
            ),
            "",
            "## Reliability",
            "",
            "Observed positive rate within each score decile, with the number of cases in parentheses.",
            "",
        ]
    )
    for c in cohorts.values():
        lines.extend(
            [
                f"### {c.name}",
                "",
                "| Score decile | " + " | ".join(NAMES[a] for a in SCORED_ARMS) + " |",
                "|---|" + "---:|" * len(SCORED_ARMS),
            ]
        )
        tables = {a: {b["lo"]: b for b in reliability(c.scores[a], c.labels)} for a in SCORED_ARMS}
        for i in range(BINS):
            lo = i / BINS
            cells = []
            for arm in SCORED_ARMS:
                b = tables[arm].get(lo)
                cells.append(f"{b['observed_rate']:.2f} ({b['n']})" if b else "—")
            lines.append(f"| {lo:.1f}–{(i + 1) / BINS:.1f} | " + " | ".join(cells) + " |")
        lines.append("")
    lines.extend(
        [
            "## Expected cost at each service's default operating point",
            "",
            (
                "A missed reference positive costs 1. A false selection costs the stated ratio. "
                "Cells give the mean cost per case; the lowest in each row is bold. "
                "The always-negative rule is the `constant` arm, which never selects, so its cost is the cohort "
                "prevalence at every ratio. Always-positive selects every case and so misses nothing. "
                "Both are included because a service earns its place only where it beats them both."
            ),
            "",
        ]
    )
    arms = DEFAULT_ARMS + REFERENCE_ARMS
    for c in cohorts.values():
        points = default_grid(c, arms, GRID + RATIOS)
        lines.append(f"### {c.name}")
        lines.append("")
        lines.extend(cost_table(points, arms, [LABELS.get(a, a) for a in arms]))
        bands = flips(arms, points)
        lines.extend(
            [
                "",
                "Cheapest method by cost-ratio band: "
                + "; ".join(
                    f"{LABELS.get(w, w)} from {ratio_label(lo)} to {ratio_label(hi)}"
                    for lo, hi, w in bands
                )
                + ".",
                "",
            ]
        )
    lines.extend(
        [
            "## Default, cost-minimizing and transferred cutoffs",
            "",
            (
                "Each cell gives the expected cost per case at the service's default label, at the threshold that "
                "minimizes cost on this cohort, and at the cutoff fitted to a "
                f"{LOCKED_BUDGET}% false-selection budget on the PrivacyQA reference negatives. "
                "The cost-minimizing column selects its threshold on the same labels it is scored against, so it is "
                "an upper bound on achievable performance, not a deployable number. The transferred column is the "
                "honest one: its cutoff never saw the evaluating cohort's labels."
            ),
            "",
        ]
    )
    for c in cohorts.values():
        lines.extend(
            [
                f"### {c.name}",
                "",
                "| FP:FN cost ratio | " + " | ".join(NAMES[a] for a in SCORED_ARMS) + " |",
                "|---:|" + "---:|" * len(SCORED_ARMS),
            ]
        )
        for ratio in RATIOS:
            cells = []
            for arm in SCORED_ARMS:
                scores = c.scores[arm]
                d = mean_cost(c.defaults[arm], c.labels, ratio)
                best = sweep(c, arm, ratio)
                b = mean_cost(at_threshold(scores, best), c.labels, ratio)
                k = mean_cost(at_threshold(scores, locked[arm]), c.labels, ratio)
                cells.append(f"{d:.3f} / {b:.3f} / {k:.3f}")
            lines.append(f"| {ratio:g} | " + " | ".join(cells) + " |")
        lines.append("")
    lines.extend(
        [
            "### Selection counts at the fixed cutoffs",
            "",
            (
                "These counts do not depend on the cost ratio. The transferred cutoff is a single number per service, "
                "so its selections are the same whatever a reviewer's costs turn out to be."
            ),
            "",
            "| Cohort | Method | Default found / false / missed | Transferred cutoff | Found / false / missed |",
            "|---|---|---:|---:|---:|",
        ]
    )
    for c in cohorts.values():
        for arm in SCORED_ARMS:
            d = tally(c.defaults[arm], c.labels)
            k = tally(at_threshold(c.scores[arm], locked[arm]), c.labels)
            lines.append(
                f"| {c.name} | {NAMES[arm]} | {d[0]} / {d[1]} / {d[2]} | {locked[arm]!r} "
                f"| {k[0]} / {k[1]} / {k[2]} |"
            )
    lines.extend(
        [
            "",
            "### Paired cost difference between the default and the transferred cutoff",
            "",
            (
                "Positive values mean the default operating point costs a reviewer more than the transferred cutoff. "
                "Intervals resample whole policies 10,000 times with both operating points held fixed."
            ),
            "",
            "| Cohort | Method | Ratio | Default minus transferred | 95% policy interval | Leave-one-policy-out range |",
            "|---|---|---:|---:|---:|---:|",
        ]
    )
    for c in cohorts.values():
        for arm in SCORED_ARMS:
            locked_sel = at_threshold(c.scores[arm], locked[arm])
            for ratio in (1.0, 10.0):
                d = case_costs(c.defaults[arm], c.labels, ratio)
                k = case_costs(locked_sel, c.labels, ratio)
                point, ci, loo = contrast(c, d, k)
                span = f"[{ci[0]:+.3f}, {ci[1]:+.3f}]" if ci else "—"
                rng = f"[{loo[0]:+.3f}, {loo[1]:+.3f}]" if loo else "—"
                lines.append(
                    f"| {c.name} | {NAMES[arm]} | {ratio:g} | {point:+.3f} | {span} | {rng} |"
                )
    lines.extend(
        [
            "",
            "## Reweighted to the prevalence of the source pool",
            "",
            (
                "Both cohorts were drawn with equal numbers in each reference class. A reviewer meets the source "
                "prevalence instead. These costs reweight each service's class-specific error rates to that prevalence, "
                "so they describe a pool rather than the balanced sample. Point estimates only: the policy bootstrap "
                "describes the sampled cohort and does not carry a reweighting design effect."
            ),
            "",
            "| Cohort | Source prevalence | Method | "
            + " | ".join(f"ratio {r:g}" for r in (0.5, 1.0, 5.0, 20.0))
            + " |",
            "|---|---:|---|" + "---:|" * 4,
        ]
    )
    for c in cohorts.values():
        for arm in DEFAULT_ARMS:
            cells = [
                f"{prevalence_cost(c.defaults[arm], c.labels, r, c.source_prevalence):.4f}"
                for r in (0.5, 1.0, 5.0, 20.0)
            ]
            lines.append(
                f"| {c.name} | {100 * c.source_prevalence:.2f}% | {LABELS[arm]} | " + " | ".join(cells) + " |"
            )
    lines.extend(
        [
            "",
            "## Collection and coverage",
            "",
            "| Cohort | Frozen cases | Jointly scored | Unscored by service | Responses outside the label set on the scored subset |",
            "|---|---:|---:|---|---|",
        ]
    )
    for c in cohorts.values():
        unscored = ", ".join(f"{NAMES[a]} {n}" for a, n in c.unscored.items() if n) or "none"
        nonfinal = ", ".join(f"{NAMES[a]} {n}" for a, n in c.nonfinal.items() if n) or "none"
        lines.append(f"| {c.name} | {c.full_n} | {c.n} | {unscored} | {nonfinal} |")
    lines.extend(
        [
            "",
            (
                "Claude returned text labels without comparable scores, so it has no row in any score-based table and "
                "no transferred cutoff. It appears only at its default operating point, where a response outside the "
                "exact-label requirement counts as a non-selection. That accounting is what makes its cost competitive "
                "at high ratios: declining to answer is cheap when a false selection is expensive."
            ),
            "",
            "## What is prospective and what is not",
            "",
            (
                "Nothing in this report is prospective. It was specified after both cohorts' label-level and score-level "
                "results were known, and it reuses the same archived responses. The cost-minimizing thresholds are "
                "fitted and evaluated on the same labels. The transferred cutoffs were fitted without reference to the "
                "evaluating cohort's labels, but they were chosen after the OPP-115 outcomes were already known. "
                "Confidence intervals resample whole policies 10,000 times with the thresholds held at their point "
                "estimates; the bootstrap does not refit a threshold inside each resample, so the intervals describe "
                "sampling at a fixed operating point rather than the full procedure. "
                "The balanced cohorts do not estimate deployment prevalence, which is what the reweighted table and a "
                "future collection at natural prevalence address."
            ),
            "",
            (
                "Reproduce from the project root with "
                "`uv run --with numpy python code/evidence_operating_points.py report /path/to/OPP-115_v1_0.zip`. "
                "This revalidates the original requests and their source passages and issues no new ones."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def cohorts_from_archive(archive):
    p_refs, p_cards, p_info = privacy_evidence.frozen()
    eligible = p_info["eligible_by_class"]
    pq = cohort(
        "PrivacyQA",
        "relevant",
        p_refs,
        privacy_evidence.histories(p_cards),
        eligible["relevant"] / sum(eligible.values()),
    )
    o_refs, o_cards = opp_security.inputs(archive)
    _, _, votes, _, _ = count(archive)
    opp = cohort(
        "OPP-115",
        "yes",
        o_refs,
        privacy_evidence.histories(o_cards, opp_security.OUT, opp_security.TASK),
        (votes[2] + votes[3]) / sum(votes.values()),
    )
    return {"PrivacyQA": pq, "OPP-115": opp}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("verify", "report"))
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    data = cohorts_from_archive(args.archive)
    locked = locked_cutoffs(data["PrivacyQA"])
    if args.action == "report":
        OUT.mkdir(exist_ok=True)
        (OUT / "RESULTS.md").write_text(report(data, locked))
        print(f"Wrote {OUT / 'RESULTS.md'}")
    else:
        for c in data.values():
            print(
                f"{c.name}: {c.n} of {c.full_n} jointly scored, prevalence {c.prevalence:.3f}, "
                f"source prevalence {c.source_prevalence:.4f}, unscored {c.unscored}"
            )
        for arm, t in locked.items():
            print(f"transferred cutoff {arm}: {t!r}")
