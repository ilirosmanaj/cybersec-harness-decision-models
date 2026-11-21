"""Reproduce the matched documentary comparison entirely from saved local records."""

import argparse
import json
import math
import random
import statistics
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from matched_evidence import (
    ARMS,
    DATA,
    LABELS,
    PILOT_HASH,
    load_journal,
    numeric,
    read_cards,
)
from matched_inventory import provenance, validate_holdout
from matched_review import references
from pilot_evidence import read_lines

DRAWS = 10000
INTERVAL_SEED = 21031


def quantile(values, p):
    values = sorted(values)
    i = (len(values) - 1) * p
    lower = math.floor(i)
    return values[lower] + (i - lower) * (values[math.ceil(i)] - values[lower])


def paired_interval(differences, clusters):
    """Case-weighted point estimate, whole-run percentile interval and leave-one-run-out range."""
    grouped = defaultdict(list)
    for cid, value in differences.items():
        grouped[clusters[cid]].append(value)
    runs = [(sum(grouped[key]), len(grouped[key])) for key in sorted(grouped)]
    point = statistics.mean(differences.values())
    if len(runs) < 2:
        return point, None, None

    def mean_of(sample):
        return sum(value for value, _ in sample) / sum(n for _, n in sample)

    rng = random.Random(INTERVAL_SEED)
    draws = sorted(mean_of(rng.choices(runs, k=len(runs))) for _ in range(DRAWS))
    loo = [mean_of(runs[:i] + runs[i + 1 :]) for i in range(len(runs))]
    return point, (quantile(draws, 0.025), quantile(draws, 0.975)), (min(loo), max(loo))


def verified_receipts(path, history):
    supplemental = {}
    if path:
        for row in read_lines(path):
            key = row["case_id"], row["arm"], row["number"]
            if key in supplemental or key[:2] not in history or not 1 <= key[2] <= len(history[key[:2]]):
                raise ValueError("Unknown or duplicate accounting receipt")
            attempt = history[key[:2]][key[2] - 1]
            if not attempt or not row["request_id"] or attempt.get("request_id") != row["request_id"]:
                raise ValueError("Accounting receipt and request IDs differ")
            amount = row.get("total_cost") if row.get("http") == 200 else None
            if (
                numeric(amount)
                and numeric(attempt.get("cost_usd"))
                and not math.isclose(amount, attempt["cost_usd"])
            ):
                raise ValueError("Charge differs between provider response and receipt")
            supplemental[key] = amount if numeric(amount) else None
    return supplemental


def measured(history, receipts, labels=LABELS):
    results = {}
    for (cid, arm), attempts in history.items():
        if not attempts or any(a is None for a in attempts):
            raise ValueError("Unclosed journal entry. Use collector recovery before reporting")
        amounts, times, bases = [], [], Counter()
        for i, a in enumerate(attempts, 1):
            v = a.get("cost_usd")
            basis = a.get("cost_source", "unavailable")
            if v is None and numeric(receipts.get((cid, arm, i))):
                v, basis = receipts[cid, arm, i], "provider-reported"
            amounts.append(v)
            bases[basis] += 1
            times.append(a.get("latency_s"))
        last = attempts[-1]
        if (last["status"] == "ok") != (last.get("prediction") in labels):
            raise ValueError("Final disposition contradicts recorded prediction")
        results[cid, arm] = {
            "status": last["status"],
            "choice": last.get("prediction"),
            "attempts": len(attempts),
            "known_cost": sum(v for v in amounts if numeric(v)),
            "bases": bases,
            "cost": sum(amounts) if all(numeric(v) for v in amounts) else None,
            "time": sum(times) if all(numeric(v) for v in times) else None,
        }
    return results


def formatted(value, places):
    return "—" if value is None else f"{value:.{places}f}"


def counts(values):
    return ", ".join(f"{key} {n}" for key, n in sorted(Counter(values).items()))


def quality_section(refdata, results, clusters, n):
    ref, paired, agreed, adjudicated = refdata
    lines = [
        "## Reference quality",
        "",
        f"Independent paired ratings {paired}/{n}. Exact pre-adjudication agreement {agreed}/{paired}"
        + ("." if paired else " (unavailable)."),
        (
            f"Resolved reference labels {len(ref)}/{n}, including {adjudicated} resolved through adjudication. "
            f"Paired cases still unresolved {paired - len(ref)}. Cases without paired ratings {n - paired}."
        ),
        "",
    ]
    if not ref:
        return lines + ["Accuracy, false support, and paired quality differences are unavailable.", ""]
    lines += [
        f"Reference counts by class are {counts(ref.values())}.",
        "",
        "| Arm | Correct / resolved | False support / reference negatives | Recall by reference class (correct / n) |",
        "|---|---:|---:|---|",
    ]
    negatives = [cid for cid in ref if ref[cid] != "supports"]
    for arm in ARMS:
        choices = {cid: results[cid, arm]["choice"] for cid in ref}
        rows = []
        for label in LABELS:
            ids = [cid for cid in ref if ref[cid] == label]
            rows.append(f"{label} {sum(choices[cid] == label for cid in ids)}/{len(ids)}")
        correct = sum(choices[cid] == ref[cid] for cid in ref)
        false = sum(choices[cid] == "supports" for cid in negatives)
        lines.append(f"| {arm} | {correct}/{len(ref)} | {false}/{len(negatives)} | {', '.join(rows)} |")
    lines += [
        "",
        (
            "Invalid or refused outputs contribute zero correct. A false support requires an explicit support prediction. "
            "A zero denominator means the rate is unavailable."
        ),
        "",
        (
            f"Paired estimates use {len({clusters[c] for c in ref})} runs with resolved cases. "
            "Intervals are marginal 95% run-bootstrap percentile intervals. Few independent runs or a degenerate "
            "bootstrap distribution can make the apparent precision unreliable. The leave-one-run-out range shows sensitivity to individual runs."
        ),
        "",
        "| Arm minus Claude | Difference (pp) | 95% interval (pp) | Maximum distance to a bound (pp) | Leave-one-run-out (pp) |",
        "|---|---:|---:|---:|---:|",
    ]

    def interval(pair):
        return "—" if pair is None else f"[{100 * pair[0]:.1f}, {100 * pair[1]:.1f}]"

    for arm in list(ARMS)[1:]:
        deltas = {
            c: int(results[c, arm]["choice"] == y) - int(results[c, "claude"]["choice"] == y)
            for c, y in ref.items()
        }
        mean, ci, loo = paired_interval(deltas, clusters)
        width = max(abs(bound - mean) for bound in ci) * 100 if ci else None
        lines.append(
            f"| {arm} | {100 * mean:+.1f} | {interval(ci)} | {formatted(width, 1)} | {interval(loo)} |"
        )
    lines += [
        "",
        (
            "Unsupported completion claims for qualitative review, grouped by comparator. "
            "The IDs refer to the frozen case manifest."
        ),
        "",
    ]
    for arm in ARMS:
        flagged = [cid for cid in sorted(negatives) if results[cid, arm]["choice"] == "supports"]
        lines.append(f"- {arm} — {', '.join(flagged) if flagged else 'none'}")
    return lines + [""]


def report(cards, meta, history, receipts, refdata, title):
    n = len(cards)
    if set(history) != {(cid, arm) for cid in cards for arm in ARMS}:
        raise ValueError("Journal does not cover every planned case and arm")
    results = measured(history, receipts)
    runs = Counter(r["run"] for r in meta.values())
    totals = Counter()
    coverage = {}
    medians = {}
    lines = [
        f"# {title}",
        "",
        (
            f"{n} frozen documentary cases from {len(runs)} runs and "
            f"{len({(r['run'], r['task']) for r in meta.values()})} run-specific tasks. "
            f"{sum(r['attempts'] for (c, a), r in results.items() if a != 'constant')} hosted attempts "
            f"and {sum(r['attempts'] for (c, a), r in results.items() if a == 'constant')} local evaluations."
        ),
        "",
        "| Arm | Valid / cases | Attempts | Known USD subtotal | Cases with complete cost | Mean USD / attempted case | p50 s | p95 s | Timed cases |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    arm_rows = {a: [results[c, a] for c in cards] for a in ARMS}
    for arm, rows in arm_rows.items():
        times = [r["time"] for r in rows if r["time"] is not None]
        totals[arm] = sum(r["known_cost"] for r in rows)
        coverage[arm] = sum(r["cost"] is not None for r in rows)
        mean = totals[arm] / n if coverage[arm] == n else None
        medians[arm] = quantile(times, 0.5) if times else None
        p95 = quantile(times, 0.95) if times else None
        places = 9 if arm == "constant" else 3
        lines.append(
            f"| {arm} | {sum(r['status'] == 'ok' for r in rows)}/{n} | {sum(r['attempts'] for r in rows)} "
            f"| {totals[arm]:.9f} | {coverage[arm]}/{n} | {formatted(mean, 9)} | {formatted(medians[arm], places)} "
            f"| {formatted(p95, places)} | {len(times)}/{n} |"
        )
    lines += [
        "",
        (
            "The subtotal adds known charges, including charges on failed calls. The mean requires full cost coverage. "
            "Type 7 quantiles use summed request times per case, including retries. Small samples give an unstable p95. "
            "Local timing measures the constant assignment and excludes file I/O. Its API charge is zero."
        ),
        "",
        "| Arm | Final dispositions | Predictions | Cost basis by attempt |",
        "|---|---|---|---|",
    ]
    for arm, rows in arm_rows.items():
        bases = sum((r["bases"] for r in rows), Counter())
        choices = [r["choice"] for r in rows if r["choice"]]
        lines.append(
            f"| {arm} | {counts(r['status'] for r in rows)} | {counts(choices) or '—'} | {counts(bases.elements())} |"
        )
    lines += [
        "",
        "| Arm | Returned model | Reported provider | Attempts with usage | Input tokens | Output tokens | Valid probability vectors |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    for arm in ARMS:
        attempts = [r for (cid, a), records in history.items() if a == arm for r in records]
        usage = [r["usage"] for r in attempts if r.get("usage")]
        inputs = [u.get("prompt_tokens", u.get("input_tokens")) for u in usage]
        outputs = [u.get("completion_tokens", u.get("output_tokens")) for u in usage]
        models = sorted({r["returned_model"] for r in attempts if r.get("returned_model")})
        providers = sorted({r["provider"] for r in attempts if r.get("provider")})
        lines.append(
            f"| {arm} | {', '.join(models) or '—'} | {', '.join(providers) or '—'} | {len(usage)}/{len(attempts)} "
            f"| {sum(inputs) if inputs and all(numeric(v) for v in inputs) else '—'} "
            f"| {sum(outputs) if outputs and all(numeric(v) for v in outputs) else '—'} "
            f"| {sum(r.get('probabilities') is not None for r in attempts if r['status'] == 'ok')} |"
        )
    lines += [
        "",
        "Token totals cover attempts with usage in the original response. OpenAI used its direct Decisions endpoint.",
    ]
    lines += [
        "",
        (
            "OpenAI estimates apply the standard short-input Decisions prices to recorded tokens, including cache reads and writes where reported. "
            "All monetary values are USD per documentary assessment or sums of those values. "
            "[Decisions pricing](https://developers.openai.com/api/docs/guides/decisions) · "
            "[Model and cache pricing](https://developers.openai.com/api/docs/models/gpt-6-luna)"
        ),
        "",
        "## Ratios against Claude",
        "",
        (
            "Ratios divide Claude's value by the comparator's. The cost target is 10× and the median time target is 5×. "
            "A lower bound uses only known nonnegative Claude charges over all cards and a complete comparator denominator. "
            "Latency ratios require complete measurement in both arms."
        ),
        "",
        "| Comparator | Cost ratio | Median latency ratio |",
        "|---|---:|---:|",
    ]
    for arm in ("openai", "decision-1", "jev"):
        ratio = "—"
        if coverage[arm] == n and totals[arm] > 0:
            lower = coverage["claude"] < n
            value = totals["claude"] / totals[arm]
            ratio = f"≥ {math.floor(value * 100) / 100:.2f}×" if lower else f"{value:.2f}×"
        timed = all(r["time"] is not None for a in (arm, "claude") for r in arm_rows[a])
        speed = f"{medians['claude'] / medians[arm]:.2f}×" if timed and medians[arm] else "—"
        lines.append(f"| {arm} | {ratio} | {speed} |")
    lines += [
        "",
        "## Label disagreement",
        "",
        (
            "Only cases with valid labels from both arms enter this comparison. Disagreement measures output variation. "
            "Accuracy requires an independent reference."
        ),
        "",
        "| Pair | Different / jointly valid |",
        "|---|---:|",
    ]
    for a, b in combinations(ARMS, 2):
        pairs = [
            (results[c, a]["choice"], results[c, b]["choice"])
            for c in cards
            if results[c, a]["choice"] is not None and results[c, b]["choice"] is not None
        ]
        lines.append(f"| {a} vs {b} | {sum(x != y for x, y in pairs)}/{len(pairs)} |")
    lines += [""] + quality_section(refdata, results, {c: v["run"] for c, v in meta.items()}, n)
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cards", type=Path, default=DATA / "cards.jsonl")
    p.add_argument("--manifest-sha256", default=PILOT_HASH)
    p.add_argument("--provenance", type=Path, default=DATA / "provenance.jsonl")
    p.add_argument("--journal", type=Path, default=DATA / "calls.jsonl")
    p.add_argument("--receipts", type=Path)
    p.add_argument("--ratings", nargs=2, type=Path, default=[])
    p.add_argument("--adjudication", type=Path)
    p.add_argument("--holdout", action="store_true")
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    cards = read_cards(args.cards, args.manifest_sha256)
    meta = (
        validate_holdout(args.provenance, cards) if args.holdout else provenance(args.provenance, cards)
    )
    hist = load_journal(args.journal, cards)
    receipt_path = args.receipts
    if receipt_path is None and args.journal.resolve() == (DATA / "calls.jsonl").resolve():
        receipt_path = DATA / "receipts.jsonl"
    receipts = verified_receipts(receipt_path, hist)
    refs = references(cards, args.ratings, args.adjudication)
    title = "Held-out documentary comparison" if args.holdout else "Matched documentary dry run"
    result = report(cards, meta, hist, receipts, refs, title)
    if args.journal.resolve() == (DATA / "calls.jsonl").resolve() and args.manifest_sha256 == PILOT_HASH:
        control = json.loads((DATA / "interface-control.json").read_text())
        result += (
            "\n## Pilot interpretation\n\n"
            "The three decision services disagreed on six or seven of the same 20 cards per pairing. "
            "None selected contradicts. "
            "Claude's text interface yielded zero usable predictions, so its latency and cost cover failed assessments. "
            "The six invalid-label responses had a normal stop recorded by the provider. "
            "The frozen journal does not contain their response text.\n\n"
            f"On one separate post-pilot inventory control, Claude returned {control['prediction']} "
            f"against an expected {control['expected']}. This call cost ${control['cost_usd']:.6f} "
            "and is excluded from the 80 hosted attempts. "
            "[Control record](interface-control.json) · [Protocol and limitations](../MATCHED-EVIDENCE-DESIGN.md)\n"
        )
    if args.out:
        args.out.write_text(result)
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
