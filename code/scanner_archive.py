"""Reconcile published OWASP case-level scorecards. Only static CSV records are read."""

import argparse
import csv
import itertools
import json
import urllib.request
from collections import Counter
from pathlib import Path

from pilot_evidence import EXP, digest

REV = "10dfcc54ad02dcfcb358b0ba4a0fef8c919a6d17"
BASE = f"https://raw.githubusercontent.com/OWASP-Benchmark/BenchmarkJava/{REV}"
OUT = EXP / "scanner-archive"
TOOLS = {
    "FindBugs": "FindBugs",
    "FB + FindSecBugs": "FBwFindSecBugs",
    "OWASP ZAP": "OWASP_ZAP",
    "PMD": "PMD",
    "SonarQube Java": "SonarQube_Java_Plugin",
}
EXPECTED = "expectedresults-1.2.csv"


def binary(cell):
    if cell not in {"true", "false"}:
        raise ValueError("Unrecognized scorecard value")
    return cell == "true"


def reconcile(files):
    def read(path):
        text = files[path].decode("utf-8-sig")
        return [
            [c.strip() for c in r]
            for r in csv.reader(text.splitlines())
            if r and not r[0].startswith("#")
        ]

    expected = {}
    for cid, category, actual, cwe in read(EXPECTED):
        if cid in expected:
            raise ValueError("Duplicate reference")
        expected[cid] = (category, cwe, binary(actual))
    votes = {}
    for tool, slug in TOOLS.items():
        rows = {}
        for cid, category, cwe, actual, guess, grade in read(
            f"scorecard/Benchmark_v1.2_Scorecard_for_{slug}.csv"
        ):
            reference, predicted = binary(actual), binary(guess)
            if (
                cid in rows
                or expected[cid] != (category, cwe, reference)
                or grade not in {"pass", "fail"}
                or (grade == "pass") != (predicted == reference)
            ):
                raise ValueError(f"Reference or recorded grade mismatch in {tool}")
            rows[cid] = predicted
        if rows.keys() != expected.keys():
            raise ValueError(f"Incomplete coverage for {tool}")
        votes[tool] = rows
    return expected, votes


def render(expected, votes):
    n = len(expected)
    truth = {c: r[2] for c, r in expected.items()}
    positives = sum(truth.values())
    lines = [
        "# Archived cybersecurity findings with published reference answers",
        "",
        (
            f"Full census of {n:,} OWASP Java Benchmark v1.2 test cases across {len({r[0] for r in expected.values()})} categories. "
            f"The reference marks {positives:,} positive and {n - positives:,} negative. Each of the five archived tools supplies a decision for every case. "
            "Every published pass/fail entry reconciles with the independent expected-results CSV."
        ),
        "",
        "| Archived tool | Correct / cases | Accuracy | True positives | False positives | True negatives | False negatives |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for tool, preds in votes.items():
        cells = Counter((truth[c], preds[c]) for c in truth)
        tp, fp, tn, fn = [cells[k] for k in [(True, True), (False, True), (False, False), (True, False)]]
        lines.append(
            f"| {tool} | {tp + tn:,}/{n:,} | {(tp + tn) / n:.1%} | {tp:,} | {fp:,} | {tn:,} | {fn:,} |"
        )
    split = sum(len({v[c] for v in votes.values()}) > 1 for c in truth)
    lines += [
        "",
        (
            f"At least two tools disagreed on **{split:,}/{n:,}** cases ({split / n:.1%}). "
            "Each pair below is compared on every case. With two possible labels, exactly one member of a disagreeing pair is correct."
        ),
        "",
        "| Pair | Different decisions | First tool alone correct | Second tool alone correct |",
        "|---|---:|---:|---:|",
    ]
    for a, b in itertools.combinations(votes, 2):
        diff = [c for c in truth if votes[a][c] != votes[b][c]]
        wins = sum(votes[a][c] == truth[c] for c in diff)
        lines.append(f"| {a} / {b} | {len(diff):,} | {wins:,} | {len(diff) - wins:,} |")
    lines += [
        "",
        (
            "These historical figures describe the published scanner versions on generated benchmark cases. "
            "They establish case-level disagreement in a security benchmark. The decision-model experiment has its own inputs, references and results. "
            "The table covers the finite release. Shared test templates limit transfer to other software."
        ),
        "",
        (
            f"[OWASP benchmark methodology](https://owasp.org/www-project-benchmark/) · [Pinned public scorecards](https://github.com/OWASP-Benchmark/BenchmarkJava/tree/{REV}/scorecard) · "
            f"[Expected results](https://github.com/OWASP-Benchmark/BenchmarkJava/blob/{REV}/{EXPECTED}) · [Case matrix](cases.csv)"
        ),
        "",
        (
            "Rebuild from the pinned upstream CSVs with `python3 code/scanner_archive.py --cache /tmp/owasp-scorecards --fetch`. "
            "Omit `--fetch` to verify and score the cached CSVs offline. [Source hashes](sources.json)"
        ),
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    paths = [EXPECTED, *(f"scorecard/Benchmark_v1.2_Scorecard_for_{v}.csv" for v in TOOLS.values())]
    files = {}
    for path in paths:
        target = args.cache / path
        if args.fetch:
            target.parent.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(f"{BASE}/{path}", timeout=45) as response:
                data = response.read()
            target.write_bytes(data)
        files[path] = target.read_bytes()
    fingerprints = {p: digest(v) for p, v in files.items()}
    lock = OUT / "sources.json"
    if lock.exists() and json.loads(lock.read_text()) != fingerprints:
        raise ValueError("Public scorecard fingerprint changed")
    expected, votes = reconcile(files)
    if not lock.exists():
        lock.write_text(json.dumps(fingerprints, indent=2) + "\n")
    with (OUT / "cases.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case_id", "category", "expected", *votes])
        for cid, (category, cwe, label) in sorted(expected.items()):
            w.writerow([cid, category, int(label), *(int(rs[cid]) for rs in votes.values())])
    (OUT / "RESULTS.md").write_text(render(expected, votes))


if __name__ == "__main__":
    main()
