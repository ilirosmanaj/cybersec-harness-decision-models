"""Per-policy reviewer workload and missed disclosures at the corpus's own prevalence."""

import statistics

import evidence_scores
from matched_evidence import ARMS
from matched_report import counts, measured, paired_interval, quantile
from opp_security_results import NAMES
from privacy_results import pct

SCORED = evidence_scores.ARMS
METHODS = ("openai", "decision-1", "jev", "claude", "constant")
REFERENCE = "always-negative"
LABELS = {**NAMES, "constant": "Always no", REFERENCE: "Select nothing"}


def per_policy(selected, positives, policies):
    """Workload and misses for one selection rule, keyed by policy."""
    surfaced, missed, false_positive = {}, {}, {}
    for policy, cases in policies.items():
        chosen = cases & selected
        surfaced[policy] = len(chosen)
        missed[policy] = len(cases & positives) - len(chosen & positives)
        false_positive[policy] = len(chosen - positives)
    return surfaced, missed, false_positive


def policy_mean(values):
    """Mean over policies with a policy-bootstrap interval. Each policy counts once."""
    return paired_interval(values, {key: key for key in values})


def summarize(values):
    series = list(values.values())
    return {
        "mean": statistics.mean(series),
        "median": statistics.median(series),
        "p95": quantile(series, 0.95),
        "max": max(series),
        "zero": sum(1 for v in series if v == 0),
    }


def interval_text(estimate, bounds, places=2):
    if bounds is None:
        return f"{estimate:.{places}f}"
    return f"{estimate:.{places}f} [{bounds[0]:.{places}f}, {bounds[1]:.{places}f}]"


def selections_at_cutoff(scored, cutoffs):
    """Per-arm selection. An unscored case is not selected, and is a miss if it is positive."""
    out = {arm: set() for arm in SCORED}
    for row in scored:
        for arm in SCORED:
            value = row["scored"].get(arm)
            if value is not None and value > cutoffs[arm]:
                out[arm].add(row["case_id"])
    return out


def selections_at_default(records, cases):
    return {
        arm: {
            c
            for c in cases
            if records[c, arm]["status"] == "ok" and records[c, arm]["choice"] == "yes"
        }
        for arm in METHODS
    }


def render(refs, info, history, cutoffs):
    records = measured(history, {}, labels=("yes", "no"))
    reference = {r["case_id"]: r["reference"] for r in refs}
    if len(reference) != len(refs) or set(records) != {
        (c, a) for c in reference for a in ARMS
    }:
        raise ValueError("The case-by-method results differ from the frozen census")
    cases = set(reference)
    positives = {c for c in cases if reference[c] == "yes"}
    policies = {}
    for row in refs:
        policies.setdefault(row["policy"], set()).add(row["case_id"])
    with_positive = {p for p, group in policies.items() if group & positives}

    scored = evidence_scores.rows(refs, history, "yes")
    locked = selections_at_cutoff(scored, cutoffs)
    default = selections_at_default(records, cases)

    lines = [
        "# Reviewer workload per policy at the corpus's own prevalence",
        "",
        (
            f"Every eligible passage of all {len(policies)} OPP-115 policies, {len(cases)} in total, "
            f"of which {len(positives)} carry a majority Data Security label. The reference prevalence is "
            f"{len(positives) / len(cases) * 100:.2f}%, the archive's own, because no class was balanced and no "
            f"policy was dropped. {len(policies) - len(with_positive)} policies contain no positive passage at all. "
            "[Frozen design and prospective status](DESIGN.md) · [Case predictions](predictions.jsonl)"
        ),
        "",
        (
            "Accuracy is not reported. Selecting nothing scores "
            f"{(1 - len(positives) / len(cases)) * 100:.2f}% here, so an accuracy column would rank a service that "
            "never answers above every service that does. The quantities below are what a reviewer actually bears: "
            "how many passages land on the desk, and how many disclosures never do."
        ),
        "",
        "## At the cutoffs locked before collection",
        "",
        (
            f"Selection is a positive-class score strictly above the cutoff fitted to a {info['locked_budget_percent']}% "
            "false-selection budget on the PrivacyQA reference negatives. Those cutoffs never saw this cohort. "
            "A passage an arm left unscored is not selected, and counts as a missed disclosure when it is "
            "reference-positive, because a reviewer receives nothing for it. Each policy counts once in a mean; "
            "intervals resample whole policies 10,000 times."
        ),
        "",
        "| Method | Cutoff | Passages surfaced per policy | Median | p95 | Max | Missed disclosures per policy | Max | False selections per policy | Policies with every disclosure surfaced |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for arm in SCORED:
        surfaced, missed, false_positive = per_policy(locked[arm], positives, policies)
        s, m = summarize(surfaced), summarize(missed)
        complete = sum(1 for p in with_positive if missed[p] == 0)
        lines.append(
            f"| {LABELS[arm]} | {cutoffs[arm]!r} | "
            f"{interval_text(*policy_mean(surfaced)[:2])} | {s['median']:.0f} | {s['p95']:.1f} | {s['max']} | "
            f"{interval_text(*policy_mean(missed)[:2])} | {m['max']} | "
            f"{interval_text(*policy_mean(false_positive)[:2])} | "
            f"{complete}/{len(with_positive)} ({pct(complete, len(with_positive))}) |"
        )
    _, baseline_missed, _ = per_policy(set(), positives, policies)
    lines.append(
        f"| {LABELS[REFERENCE]} | — | 0.00 | 0 | 0.0 | 0 | "
        f"{interval_text(*policy_mean(baseline_missed)[:2])} | {max(baseline_missed.values())} | 0.00 | "
        f"0/{len(with_positive)} (0.0%) |"
    )

    lines.extend(
        [
            "",
            "## At each service's own returned label",
            "",
            (
                "The label the service returned without any threshold applied. A response outside the exact-label "
                "requirement is a non-selection, the same zero-credit convention the primary reports use. "
                "This is the operating point a caller gets by default."
            ),
            "",
            "| Method | Passages surfaced per policy | Median | p95 | Max | Missed disclosures per policy | Max | Policies with every disclosure surfaced | False selections per policy |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for arm in METHODS:
        surfaced, missed, false_positive = per_policy(default[arm], positives, policies)
        s, m = summarize(surfaced), summarize(missed)
        complete = sum(1 for p in with_positive if missed[p] == 0)
        lines.append(
            f"| {LABELS[arm]} | {interval_text(*policy_mean(surfaced)[:2])} | {s['median']:.0f} | "
            f"{s['p95']:.1f} | {s['max']} | {interval_text(*policy_mean(missed)[:2])} | {m['max']} | "
            f"{complete}/{len(with_positive)} ({pct(complete, len(with_positive))}) | "
            f"{interval_text(*policy_mean(false_positive)[:2])} |"
        )

    baseline = statistics.mean(baseline_missed.values())
    lines.extend(
        [
            "",
            "## Where each operating point is worth using",
            "",
            (
                "Expected cost per policy is the missed disclosures plus *r* times the false selections, for *r* "
                "the cost of reading one unnecessary passage expressed in units of one missed disclosure. "
                f"Selecting nothing costs {baseline:.2f} and surfaces no passage. A method is cheaper than "
                "selecting nothing below its break-even *r*, and the break-even is therefore the weakest "
                "assumption under which that method earns its place. The cost framing is the one "
                "[the operating-point analysis](../operating-points/RESULTS.md) applies to the balanced cohorts; "
                "here the units are a reviewer's own."
            ),
            "",
            "| Method | Operating point | Missed per policy | False selections per policy | Cheaper than selecting nothing while *r* is below |",
            "|---|---|---:|---:|---:|",
        ]
    )
    robust = []
    for arm, point, chosen in [
        *((a, "Locked cutoff", locked[a]) for a in SCORED),
        *((a, "Returned label", default[a]) for a in METHODS if a != "constant"),
    ]:
        _, missed, false_positive = per_policy(chosen, positives, policies)
        m = statistics.mean(missed.values())
        f = statistics.mean(false_positive.values())
        ratio = float("inf") if f == 0 else (baseline - m) / f
        edge = "always" if f == 0 else f"{ratio:.2f}" if m < baseline else "never"
        if ratio >= 1:
            robust.append(f"{LABELS[arm]} at its {point.lower()} ({edge})")
        lines.append(f"| {LABELS[arm]} | {point} | {m:.2f} | {f:.2f} | {edge} |")
    lines.extend(
        [
            "",
            (
                "Every operating point clears the bar at the ratios a compliance reviewer would recognise, "
                "where overlooking a disclosure costs far more than reading one extra passage. "
                + (
                    "None still clears it once a wasted passage costs as much as a missed disclosure."
                    if not robust
                    else "Once a wasted passage costs as much as a missed disclosure, at *r* = 1, "
                    + ("only " if len(robust) == 1 else "")
                    + " and ".join(robust)
                    + (" still clears it." if len(robust) == 1 else " still clear it.")
                )
                + " The leanest operating points survive the harshest assumption, which is why selecting "
                "nothing is carried through every table above rather than dismissed."
            ),
            "",
            "## Score coverage",
            "",
            (
                "Counted per arm rather than jointly, because a per-policy denominator must keep every sampled "
                "passage. An arm that declines a passage still owes the reviewer an answer for it."
            ),
            "",
            "| Method | Scored passages | Unscored | Valid returned labels |",
            "|---|---:|---:|---:|",
        ]
    )
    for arm in SCORED:
        has = sum(1 for row in scored if arm in row["scored"])
        valid = sum(1 for c in cases if records[c, arm]["status"] == "ok")
        lines.append(
            f"| {LABELS[arm]} | {has}/{len(cases)} | {len(cases) - has} | {valid}/{len(cases)} |"
        )
    for arm in ("claude", "constant"):
        valid = sum(1 for c in cases if records[c, arm]["status"] == "ok")
        lines.append(f"| {LABELS[arm]} | — | — | {valid}/{len(cases)} |")

    lines.extend(
        [
            "",
            "## Collection audit",
            "",
            "| Method | Requested model | Attempts including retries | Final dispositions |",
            "|---|---|---:|---|",
        ]
    )
    for arm in METHODS:
        attempts = [e for c in cases for e in history[c, arm]]
        requested = ARMS[arm] if arm != "constant" else "always-no"
        lines.append(
            f"| {LABELS[arm]} | {requested} | {len(attempts)} | "
            f"{counts(records[c, arm]['status'] for c in cases)} |"
        )
    lines.extend(
        [
            "",
            (
                "The question, label set and collection route are those of the balanced transfer study; only the "
                "sampling differs, so the two cohorts isolate the effect of prevalence. "
                "[Balanced transfer results](../opp-security/RESULTS.md) · "
                "[Cutoff derivation](../score-analysis/RESULTS.md) · "
                "[Cost of an error at a chosen operating point](../operating-points/RESULTS.md)"
            ),
            "",
            (
                "Exact-text screening does not resolve near duplicates, common ownership or exposure during model "
                "training. The locked cutoffs were fitted on a different corpus and a different question, so their "
                "transfer is the quantity under test rather than an assumption. Passages are scored one at a time "
                "and independently; a reviewer reading a whole policy has context no arm received."
            ),
            "",
            "Reproduce from the repository root with `python3 code/policy_corpus.py report /path/to/OPP-115_v1_0.zip`. [Publisher archive](https://usableprivacy.org/data)",
            "",
        ]
    )
    rows = []
    for r in refs:
        c = r["case_id"]
        rows.append(
            dict(
                r,
                outcomes={
                    a: {
                        "prediction": records[c, a]["choice"],
                        "status": records[c, a]["status"],
                        "selected_at_cutoff": a in SCORED and c in locked[a],
                    }
                    for a in METHODS
                },
            )
        )
    return "\n".join(lines), rows
