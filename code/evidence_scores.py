"""Offline analysis of ranking and transferable score cutoffs on the frozen cohorts."""

import argparse
import math
import random
from pathlib import Path

import numpy as np
import opp_security
import privacy_evidence
from matched_report import DRAWS, INTERVAL_SEED
from privacy_results import NAMES

ARMS = ("openai", "decision-1", "jev")
BUDGETS = (5, 10, 20)
OUT = opp_security.OUT.parent / "score-analysis"


def rows(refs, history, positive):
    """Per-case positive-choice scores in frozen manifest order.

    Yields one entry per reference row, including cases an arm left unscored, so a
    caller can keep every sampled case in its denominator. ``scored`` maps each arm
    that returned a usable score to that score; ``missing`` names the rest. A refusal,
    an invalid label, a rate limit and an absent probability are all unscored.
    """
    out = []
    for row in refs:
        scored, missing = {}, []
        for arm in ARMS:
            last = history[row["case_id"], arm][-1]
            probabilities = last.get("probabilities") or {}
            v = probabilities.get(positive)
            if last["status"] != "ok" or v is None:
                missing.append(arm)
                continue
            if not math.isfinite(v) or not 0 <= v <= 1:
                raise ValueError("Invalid positive-choice score")
            scored[arm] = v
        out.append(
            {
                "case_id": row["case_id"],
                "policy": row["policy"],
                "label": row["reference"] == positive,
                "scored": scored,
                "missing": tuple(missing),
            }
        )
    return out


def scores(refs, history, positive):
    """Jointly scored cases only, as the arrays the ranking analysis consumes."""
    joint = [row for row in rows(refs, history, positive) if not row["missing"]]
    policies, labels, values = zip(
        *((r["policy"], r["label"], [r["scored"][arm] for arm in ARMS]) for r in joint),
        strict=True,
    )
    return np.asarray(policies), np.asarray(labels), np.asarray(values)


def rank_analysis(policies, labels, values):
    """Bootstrap a positive-by-negative concordance matrix indexed by both cases' policies."""
    names, group = np.unique(policies, return_inverse=True)
    n = len(names)
    gp, gn = group[labels], group[~labels]
    pos_n, neg_n = np.bincount(gp, minlength=n), np.bincount(gn, minlength=n)
    matrices = []
    for col in values.T:
        pos, neg = col[labels, None], col[~labels]
        twice_credit = 2 * (pos > neg).astype(np.int64) + (pos == neg)
        matrix = np.zeros((n, n), dtype=np.int64)
        np.add.at(matrix, (gp[:, None], gn), twice_credit)
        matrices.append(matrix)
    aucs = [m.sum() / (2 * len(gp) * len(gn)) for m in matrices]
    rng = random.Random(INTERVAL_SEED)
    draws = np.array([np.bincount(rng.choices(range(n), k=n), minlength=n) for _ in range(DRAWS)])
    denominators = (draws @ pos_n) * (draws @ neg_n)
    if np.any(denominators == 0):
        raise ValueError("Undefined AUC in a policy resample")
    diff = matrices[0] - matrices[1]
    boot = np.sum((draws @ diff) * draws, axis=1) / (2 * denominators)
    return aucs, np.quantile(boot, [0.025, 0.975])


def cutoff(negative_scores, budget):
    allowed = len(negative_scores) * budget // 100
    return float(np.sort(negative_scores)[::-1][allowed])


def report(cohorts):
    lines = [
        "# Do the services rank the same evidence differently?",
        "",
        (
            "This secondary analysis uses the archived positive-choice scores. "
            "The unit is a jointly scored question–sentence pair on PrivacyQA and a jointly scored policy segment on OPP-115. "
            "[Analysis choices](DESIGN.md)"
        ),
        "",
        "| Cohort | Positive / negative | OpenAI AUC | Decision-1 AUC | Jev AUC | OpenAI minus Decision-1 (95% policy interval) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, (policies, labels, values) in cohorts.items():
        aucs, (lo, hi) = rank_analysis(policies, labels, values)
        lines.append(
            f"| {name} | {sum(labels)} / {sum(~labels)} | "
            + " | ".join(f"{v:.3f}" for v in aucs)
            + f" | {aucs[0] - aucs[1]:+.3f} [{lo:+.3f}, {hi:+.3f}] |"
        )
    lines.extend(
        [
            "",
            "AUC is the probability of ranking a randomly drawn reference-positive passage above a reference-negative passage, counting a tie as one half. The paired interval resamples whole policies 10,000 times.",
            "PrivacyQA has two rate-limited Decision-1 cases and eight policy clusters. All three services supplied scores on all 392 OPP-115 passages. Claude supplied text labels without comparable scores.",
            "",
            "## Transferring cutoffs fitted to PrivacyQA negatives",
            "",
            (
                "Counts are explicit positive selections. The first number in each cohort column gives selections on reference positives, the second on reference negatives. "
                "Use the denominators in the AUC table. Strict inequalities keep tied scores together. Reported cutoffs use their round-trip decimal representation."
            ),
            "",
            "| Fitting budget | Method | Select score strictly above | PrivacyQA positive / negative selections | OPP-115 positive / negative selections |",
            "|---|---|---:|---:|---:|",
        ]
    )
    _, fit_labels, fit_scores = cohorts["PrivacyQA"]
    for budget in BUDGETS:
        for col, arm in enumerate(ARMS):
            t = cutoff(fit_scores[~fit_labels, col], budget)
            cells = []
            for _, labels, values in cohorts.values():
                selected = values[:, col] > t
                cells.append(f"{sum(selected & labels)} / {sum(selected & ~labels)}")
            lines.append(f"| {budget}% | {NAMES[arm]} | {t!r} | " + " | ".join(cells) + " |")
    lines.extend(
        [
            "",
            (
                "The budget constrains the observed PrivacyQA fit-set false-selection rate. OPP-115 can have a different realized rate for every service. "
                "At the 5% budget the OpenAI cutoff equals its maximum possible score, so the specified rule selects nothing. "
                "[PrivacyQA primary results](../privacy-evidence/RESULTS.md) · [OPP-115 primary results](../opp-security/RESULTS.md)"
            ),
            "",
            "Reproduce from the project root with `uv run --with numpy python code/evidence_scores.py /path/to/OPP-115_v1_0.zip`. This revalidates the original requests and their source passages.",
            "",
        ]
    )
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    p_refs, p_cards, _ = privacy_evidence.frozen()
    o_refs, o_cards = opp_security.inputs(args.archive)
    p = scores(p_refs, privacy_evidence.histories(p_cards), "relevant")
    o = scores(o_refs, privacy_evidence.histories(o_cards, opp_security.OUT, opp_security.TASK), "yes")
    (OUT / "RESULTS.md").write_text(report({"PrivacyQA": p, "OPP-115": o}))
