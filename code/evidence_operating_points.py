"""Calibration and expected decision cost at chosen operating points on the frozen cohorts."""

import math
from dataclasses import dataclass

import evidence_scores
from matched_report import paired_interval

SCORED_ARMS = evidence_scores.ARMS
DEFAULT_ARMS = ("openai", "decision-1", "jev", "claude", "constant")
RATIOS = (0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0)
GRID = tuple(10 ** (k / 12) for k in range(-12, 25))
BINS = 10
LOCKED_BUDGET = 10
REFERENCE_ARMS = ("always-positive",)
# The `constant` arm already is the always-negative rule, so only its label is corpus-specific here.
# Display names are supplied by each study's own report; the metric functions here never use them.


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


