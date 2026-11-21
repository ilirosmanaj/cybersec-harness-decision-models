"""Paired accuracy, dissent, and measurement coverage on the fixed PrivacyQA sample."""

from collections import Counter
from itertools import combinations

from matched_evidence import ARMS
from matched_report import measured, paired_interval, quantile

NAMES = {
    "claude": "Claude Sonnet 5.5",
    "openai": "OpenAI Decisions",
    "decision-1": "Microsoft Decision-1",
    "jev": "TypeSafe Jev",
    "constant": "Always irrelevant",
}


def score(refs, history):
    results = measured(history, {}, labels=("relevant", "irrelevant"))
    gold = {r["case_id"]: r["reference"] for r in refs}
    if len(gold) != len(refs) or set(results) != {(c, a) for c in gold for a in ARMS}:
        raise ValueError("Outcomes differ from frozen sample")
    cases = []
    for row in refs:
        cid = row["case_id"]
        outcomes = {
            a: {"prediction": results[cid, a]["choice"], "status": results[cid, a]["status"]}
            for a in ARMS
        }
        cases.append(dict(row, outcomes=outcomes))
    return results, gold, cases


def pct(n, d):
    return f"{100 * n / d:.1f}%" if d else "—"


def interval(values):
    return f"[{100 * values[0]:+.1f}, {100 * values[1]:+.1f}]" if values else "—"


def render(refs, info, history):
    results, gold, cases = score(refs, history)
    clusters = {r["case_id"]: r["policy"] for r in refs}
    valid = {a: {c for c in gold if results[c, a]["status"] == "ok"} for a in ARMS}
    correct = {a: {c for c in gold if results[c, a]["choice"] == gold[c]} for a in ARMS}
    yes = {c for c in gold if gold[c] == "relevant"}
    no = set(gold) - yes
    n = len(gold)
    prevalence = info["eligible_by_class"]["relevant"] / sum(info["eligible_by_class"].values())
    lines = [
        "# External validation on expert-labeled privacy evidence",
        "",
        (
            f"{n} distinct question–sentence pairs from {info['sampled_query_count']} questions and "
            f"{info['sampled_policy_count']} policies. The frozen sample contains {len(yes)} majority-relevant "
            f"and {len(no)} majority-irrelevant pairs. Every eligible pair had at least two substantive expert votes. "
            "A missing or invalid output earns zero accuracy credit."
        ),
        "",
        "| Method | Correct / attempted | Accuracy | Valid outputs | Accuracy on valid outputs | Relevant recall | Irrelevant recall | Estimated accuracy at source prevalence |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for a in ARMS:
        tp = len(correct[a] & yes)
        tn = len(correct[a] & no)
        weighted = prevalence * tp / len(yes) + (1 - prevalence) * tn / len(no)
        lines.append(
            f"| {NAMES[a]} | {len(correct[a])}/{n} | {pct(len(correct[a]), n)} | {len(valid[a])}/{n} "
            f"| {pct(len(correct[a]), len(valid[a]))} | {tp}/{len(yes)} | {tn}/{len(no)} | {weighted:.1%} |"
        )
    lines += [
        "",
        (
            f"Only {prevalence:.2%} of eligible deduplicated source pairs have a majority-relevant label. "
            "The final column reweights the two sample recalls to that prevalence. Equal class sampling gives the "
            "primary accuracy and both class recalls a clear interpretation. A high prevalence-weighted accuracy can conceal poor evidence retrieval."
        ),
        "",
        "## Where methods disagree",
        "",
        "| First method minus second | Different labels / jointly valid | First alone correct | Second alone correct | Paired accuracy difference (pp) | 95% policy interval (pp) | Leave-one-policy-out range (pp) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for a, b in combinations([a for a in ARMS if a != "constant"], 2):
        together = valid[a] & valid[b]
        different = sum(results[c, a]["choice"] != results[c, b]["choice"] for c in together)
        diff = {c: int(c in correct[a]) - int(c in correct[b]) for c in gold}
        point, ci, loo = paired_interval(diff, clusters)

        lines.append(
            f"| {NAMES[a]} / {NAMES[b]} | {different}/{len(together)} | {len(correct[a] - correct[b])} "
            f"| {len(correct[b] - correct[a])} | {point * 100:+.1f} | {interval(ci)} | {interval(loo)} |"
        )
    common = set.intersection(*(valid[a] for a in ARMS if a != "constant"))
    rates = ", ".join(
        f"{NAMES[a]} {len(correct[a] & common)}/{len(common)}" for a in ARMS if a != "constant"
    )
    lines += [
        "",
        (
            f"Post hoc check on the same {len(common)} cases with valid labels from every hosted service "
            f"({len(yes & common)} relevant and {len(no & common)} irrelevant). Correct counts were {rates}. "
            "This subset is selected by model response behavior."
        ),
    ]
    ds = ("openai", "decision-1", "jev")
    lines += [
        "",
        "### Class-specific selection differences",
        "",
        (
            "In this post hoc analysis the denominator is 256 for each reference class. A selection is "
            "an explicit relevant label. The first column of differences measures relevant evidence found, "
            "and the second measures irrelevant evidence selected. Numbers in brackets are marginal 95% "
            "percentile intervals from resampling the eight policies, with 10,000 draws per contrast."
        ),
        "",
        "| First method minus second | Relevant selection difference (pp) | False selection difference (pp) |",
        "|---|---:|---:|",
    ]
    for a, b in combinations(ds, 2):
        cells = []
        for group in (yes, no):
            delta = {
                c: int(results[c, a]["choice"] == "relevant")
                - int(results[c, b]["choice"] == "relevant")
                for c in group
            }
            point, bounds, _ = paired_interval(delta, clusters)
            cells.append(f"{100 * point:+.1f} {interval(bounds)}")
        lines.append(f"| {NAMES[a]} / {NAMES[b]} | " + " | ".join(cells) + " |")
    eligible = set.intersection(*(valid[a] for a in ds))
    split = {c for c in eligible if len({results[c, a]["choice"] for a in ds}) > 1}
    lines += [
        "",
        (
            f"The three decision APIs disagreed on at least one label on **{len(split)}/{len(eligible)}** jointly valid cases "
            f"({pct(len(split), len(eligible))}). The right-only counts include invalid outputs on the other side. The "
            "95% intervals are marginal percentile intervals from 10,000 resamples of whole policies. With eight policies, "
            "they are sensitive to the sampled policy mix."
        ),
        "",
        "### Inspectable cases",
        "",
        (
            "First decision-API disagreements in frozen hash order for each reference class. Votes are relevant / irrelevant. "
            "The sentence ID joins to the exact question and sentence in the pinned source file."
        ),
        "",
        "| Source sentence ID | Expert votes | Reference | OpenAI | Decision-1 | Jev |",
        "|---|---:|---|---|---|---|",
    ]
    for cls in ("relevant", "irrelevant"):
        for r in [r for r in refs if r["reference"] == cls and r["case_id"] in split][:2]:
            c = r["case_id"]
            lines.append(
                f"| {r['sent_id']} | {r['relevant_votes']}/{r['irrelevant_votes']} | {cls} | "
                + " | ".join(results[c, a]["choice"] for a in ds)
                + " |"
            )
    lines += [
        "",
        (
            "In the Fiverr real-name case, the policy sentence advises readers to review terms before submitting information. "
            "It does not identify who can see a name. All three voting experts marked the sentence irrelevant. "
            "OpenAI marked it relevant, while Decision-1 and Jev agreed with the experts. In the Groupon account-deletion case, "
            "the sentence describes how to delete information but leaves retention after account closure unclear. "
            "The experts split 3–2 and the models also split. Sentence fragments can depend on surrounding policy text. "
            "[All decision-API disagreements with source text and individual vote counts](disagreements.csv)"
        ),
    ]
    divided = {r["case_id"] for r in refs if min(r["relevant_votes"], r["irrelevant_votes"]) > 0}
    unanimous = set(gold) - divided
    lines += [
        "",
        "## Expert agreement and measurement coverage",
        "",
        (
            f"Experts split on {len(divided)}/{n} sampled pairs, and agreed unanimously on {len(unanimous)}. "
            "These subsets can differ in both class mix and difficulty."
        ),
        "",
        (
            "Post hoc breakdown by expert agreement and reference class. Correct counts use every case in the row. "
            "Disagreement uses cases on which all three decision APIs returned a valid label."
        ),
        "",
        "| Expert votes | Reference | Cases | OpenAI correct | Decision-1 correct | Jev correct | API disagreements / jointly valid |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for panel, panel_cases in (("Unanimous", unanimous), ("Divided", divided)):
        for label, class_cases in (("Relevant", yes), ("Irrelevant", no)):
            group = panel_cases & class_cases
            correct_cells = " | ".join(str(len(group & correct[a])) for a in ds)
            lines.append(
                f"| {panel} | {label} | {len(group)} | {correct_cells} "
                f"| {len(group & split)}/{len(group & eligible)} |"
            )
    lines += [
        "",
        "| Method | Correct / unanimous | Correct / divided | False relevant / reference irrelevant | Final dispositions | Known cost USD | Cases with complete cost | p50 s | p95 s |",
        "|---|---:|---:|---:|---|---:|---:|---:|---:|",
    ]
    for a in ARMS:
        rows = [results[c, a] for c in gold]
        summary = ", ".join(f"{k} {v}" for k, v in sorted(Counter(r["status"] for r in rows).items()))
        prices = ", ".join(sorted({x for r in rows for x in r["bases"]}))
        false = sum(results[c, a]["choice"] == "relevant" for c in no)
        times = [r["time"] for r in rows if r["time"] is not None]
        p50, p95 = (f"{quantile(times, q):.3f}" if times else "—" for q in (0.5, 0.95))
        lines.append(
            f"| {NAMES[a]} | {len(correct[a] & unanimous)}/{len(unanimous)} | {len(correct[a] & divided)}/{len(divided)} "
            f"| {false}/{len(no)} | {summary} | {sum(r['known_cost'] for r in rows):.6f} ({prices}) "
            f"| {sum(r['cost'] is not None for r in rows)}/{n} | {p50} | {p95} |"
        )
    lines += [
        "",
        (
            "Each cost subtotal sums known charges over all attempts. Direct OpenAI costs use token-based list-price estimates. "
            "Request times include eligible retries. The local baseline incurs zero API charges."
        ),
        "",
        (
            "These results measure sentence relevance in public privacy notices against a majority-vote reference. "
            "The dataset was published in 2019 and possible training exposure is unknown. "
            "The balanced sample, two-class task and policy-level dependence matter when interpreting differences. "
            "The separate 20-episode archive still requires judgments on its actual completion criteria. "
            "[Experiment design](DESIGN.md) · [Case-level predictions](predictions.jsonl) · "
            "[Original study](https://aclanthology.org/D19-1500/)"
        ),
        "",
    ]
    return "\n".join(lines), cases
