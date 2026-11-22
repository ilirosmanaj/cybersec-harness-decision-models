"""Assess whether the published APPSI-139 Data Security labels can serve as a reference class."""

import argparse
import hashlib
import itertools
import json
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

SOURCE_SHA256 = "c38dbe2f470c241f835cc28ba9ba2c678b4f79041ea096ac9a850e994a1083e8"
CATEGORY = "Data Security"
MIN_REPEAT_CHARS = 40
HEADING = re.compile(r"^#{1,6}\s|^\*\*[^*]+\*\*$")
SECURITY_TERM = re.compile(
    r"\b(encrypt\w*|secure\w*|security|safeguard\w*|breach\w*|ssl|tls|firewall|confidential\w*)",
    re.IGNORECASE,
)


def load(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("annotation.json differs from the reviewed publisher snapshot")
    return [
        json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()
    ]


def normalize(text):
    folded = unicodedata.normalize("NFKC", text).casefold()
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", folded).split())


def blocks(rows):
    """Contiguous runs of consecutive annotation ids, in published file order.

    The release carries no document identifier. A run is the only available proxy for a
    policy, so the proxy is reported rather than assumed correct.
    """
    runs, current = [], [rows[0]]
    for previous, row in itertools.pairwise(rows):
        if row["id"] == previous["id"] + 1:
            current.append(row)
        else:
            runs.append(current)
            current = [row]
    runs.append(current)
    return runs


def repeated_text_disagreements(rows):
    """Groups of identical sentences whose CATEGORY label is not identical.

    Exact repeats only, so the count is a lower bound on inconsistency.
    """
    groups = defaultdict(list)
    for row in rows:
        key = normalize(row["text"])
        if len(key) >= MIN_REPEAT_CHARS:
            groups[key].append(row)
    return {
        key: group
        for key, group in groups.items()
        if len(group) > 1 and len({CATEGORY in r["label"] for r in group}) > 1
    }


def prose(rows):
    """Sentences that are neither a heading nor a short fragment."""
    return [
        r
        for r in rows
        if not HEADING.match(r["text"].strip()) and len(r["text"].strip()) >= 40
    ]


def report(rows):
    labels = Counter(label for row in rows for label in row["label"])
    positives = [r for r in rows if CATEGORY in r["label"]]
    unlabelled = [r for r in rows if not r["label"]]
    runs = blocks(rows)
    by_id = blocks(sorted(rows, key=lambda r: r["id"]))
    disagreements = repeated_text_disagreements(rows)
    involved = [r for group in disagreements.values() for r in group]
    inconsistent_positives = sum(1 for r in involved if CATEGORY in r["label"])
    per_run = [sum(1 for r in run if CATEGORY in r["label"]) for run in runs]

    print(
        f"Sentences {len(rows)}. Label applications {sum(labels.values())}. Categories {len(labels)}."
    )
    print(
        f"{CATEGORY}: {len(positives)} ({len(positives) / len(rows) * 100:.2f}% of sentences)."
    )
    substantive = prose(unlabelled)
    with_term = [r for r in substantive if SECURITY_TERM.search(r["text"])]
    positive_term_rate = sum(
        1 for r in positives if SECURITY_TERM.search(r["text"])
    ) / len(positives)
    print(
        f"Sentences carrying no label at all: {len(unlabelled)} ({len(unlabelled) / len(rows) * 100:.1f}%)."
    )
    print(
        f"  of those, substantive prose: {len(substantive)}; containing a security term: {len(with_term)}."
    )
    print(
        f"Security term appears in {positive_term_rate * 100:.1f}% of {CATEGORY} positives."
    )
    print(
        f"Contiguous id runs in file order: {len(runs)} (publication states 139 policies)."
    )
    print(
        f"Contiguous id runs after sorting by id: {len(by_id)}, largest {max(len(r) for r in by_id)} sentences."
    )
    print(
        f"Runs with no {CATEGORY} sentence: {sum(1 for c in per_run if c == 0)}. Median per run {statistics.median(per_run)}."
    )
    print(
        f"Identical sentences labelled inconsistently for {CATEGORY}: "
        f"{len(disagreements)} groups, {len(involved)} sentences, "
        f"{inconsistent_positives} of {len(positives)} positives "
        f"({inconsistent_positives / len(positives) * 100:.1f}%)."
    )
    return disagreements


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "annotation",
        type=Path,
        help="APPSI_139_Corpus/Dataset/Annotation/annotation.json",
    )
    parser.add_argument(
        "--examples", type=int, default=0, help="Print this many inconsistent groups"
    )
    args = parser.parse_args()
    data = load(args.annotation)
    groups = report(data)
    for group in list(groups.values())[: args.examples]:
        yes = sum(1 for r in group if CATEGORY in r["label"])
        print(f"\n[{yes} labelled / {len(group) - yes} not] {group[0]['text'][:200]}")
