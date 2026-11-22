"""Freeze, collect and score every eligible OPP-115 security passage at natural prevalence."""

import argparse
import json
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile

import evidence_scores
import privacy_evidence
from matched_evidence import RatingTask, collect
from opp_security import TASK as BALANCED_TASK
from pilot_evidence import canonical, digest, read_lines
from privacy_evidence import histories, shards
from select_opp_security_segments import (
    EXPERIMENTS,
    SOURCE_SHA256,
    count,
    fingerprint,
    visible_passage,
)

OUT = EXPERIMENTS / "policy-corpus"
MANIFEST_HASH = "d8fbae20c1c02b46a56abf28cdac42c39be9819305e3da752f4aa9d1e475d12d"
CUTOFF_SHA256 = "fc3b126263fe1b1a6566bbfa4deac3c1adfddab9e1a6f8fd5e86f9936cd32ac8"
LOCKED_BUDGET = 10
LOCKED_CUTOFFS = {"openai": 0.98, "decision-1": 0.7057850154599563, "jev": 0.85}

# Same question and label set as the balanced transfer study, so the two cohorts differ only in
# how their passages were sampled. A distinct version keeps the journals of the two apart.
TASK = RatingTask(
    "opp115-security-census-v1",
    BALANCED_TASK.question,
    BALANCED_TASK.labels,
    BALANCED_TASK.constant,
)


def eligible(inventory, occurrences):
    """Every segment three annotators judged, whose displayed text is unique and unseen in fitting.

    Repeated text would let one passage carry several reference labels. Text already present in
    PrivacyQA is dropped because the locked cutoffs were fitted on that corpus. No class is
    balanced and no policy is dropped, so the reference prevalence is the archive's own.
    """
    privacy = {
        fingerprint(json.loads(line)["sentence"])
        for line in (EXPERIMENTS / "privacy-evidence" / "cases.jsonl")
        .read_text()
        .splitlines()
    }
    rows, excluded = [], Counter()
    for case in sorted(inventory, key=lambda r: r["case_id"]):
        if occurrences[case["text_sha256"]] > 1:
            excluded["repeated segment occurrences"] += 1
        elif case["text_sha256"] in privacy:
            excluded["exact PrivacyQA matches"] += 1
        else:
            rows.append(case)
    return rows, excluded


def inputs(archive_path):
    """The frozen census, its displayed passages and the population summary."""
    policies, coverage, votes, inventory, occurrences = count(archive_path)
    rows, excluded = eligible(inventory, occurrences)
    per_policy = defaultdict(lambda: [0, 0])
    for case in rows:
        per_policy[case["policy"]][0] += 1
        per_policy[case["policy"]][1] += case["reference"] == "yes"
    positives = sum(case["reference"] == "yes" for case in rows)
    cards = {}
    with ZipFile(archive_path) as archive:
        texts = {
            policy: archive.read(f"OPP-115/sanitized_policies/{policy}.html")
            .decode("utf-8-sig")
            .split("|||")
            for policy in {case["policy"] for case in rows}
        }
        for case in rows:
            passage = visible_passage(texts[case["policy"]][case["segment"]])
            if fingerprint(passage) != case["text_sha256"]:
                raise ValueError("Displayed text differs from the census")
            cards[case["case_id"]] = {"passage": passage}
    info = {
        "source_sha256": SOURCE_SHA256,
        "archive_policies": policies,
        "annotators_per_segment": dict(sorted(coverage.items())),
        "security_votes_all_segments": dict(sorted(votes.items())),
        "excluded_rows": dict(excluded),
        "case_count": len(rows),
        "policy_count": len(per_policy),
        "reference_positive": positives,
        "natural_prevalence": positives / len(rows),
        "policies_without_positive": sum(1 for _, p in per_policy.values() if p == 0),
        "passages_per_policy": {
            "min": min(n for n, _ in per_policy.values()),
            "max": max(n for n, _ in per_policy.values()),
        },
        "locked_budget_percent": LOCKED_BUDGET,
        "locked_cutoffs": LOCKED_CUTOFFS,
        "task": TASK.version,
        "shards": privacy_evidence.SHARDS,
    }
    return rows, cards, info


def verify_cutoffs():
    """Recompute the locked cutoffs from the archived PrivacyQA journals. Exact equality only."""
    refs, cards, _ = privacy_evidence.frozen()
    _, labels, values = evidence_scores.scores(
        refs, privacy_evidence.histories(cards), "relevant"
    )
    for column, arm in enumerate(evidence_scores.ARMS):
        recomputed = evidence_scores.cutoff(values[~labels, column], LOCKED_BUDGET)
        if recomputed != LOCKED_CUTOFFS[arm]:
            raise ValueError(
                f"Locked cutoff for {arm} is not reproducible from PrivacyQA"
            )
    if digest(canonical(LOCKED_CUTOFFS)) != CUTOFF_SHA256:
        raise ValueError("Locked cutoffs differ from the frozen record")
    return LOCKED_CUTOFFS


def projection(rows, info):
    data = b"".join(canonical(case) + b"\n" for case in rows)
    return data, dict(info, manifest_sha256=digest(data))


def commit_or_verify(rows, cards, info, freeze):
    data, design = projection(rows, info)
    if design["manifest_sha256"] != MANIFEST_HASH:
        raise ValueError("Census differs from the frozen manifest")
    files = {
        OUT / "manifest.jsonl": data,
        OUT / "population.json": canonical(design) + b"\n",
        OUT / "cases.jsonl": privacy_evidence.input_file(cards),
        OUT / "cutoffs.json": canonical(
            {
                "budget_percent": LOCKED_BUDGET,
                "cutoffs": LOCKED_CUTOFFS,
                "fitted_on": "privacy-evidence",
            }
        )
        + b"\n",
    }
    for path, contents in files.items():
        if freeze and not path.exists():
            with path.open("xb") as handle:
                handle.write(contents)
        elif path.read_bytes() != contents:
            raise ValueError(f"Frozen {path.name} differs from the public source")
    return design


def frozen():
    info = json.loads((OUT / "population.json").read_bytes())
    raw = (OUT / "manifest.jsonl").read_bytes()
    if digest(raw) != MANIFEST_HASH or info["manifest_sha256"] != MANIFEST_HASH:
        raise ValueError("Frozen census fingerprint differs")
    rows = read_lines(OUT / "manifest.jsonl")
    cards = {}
    for row in read_lines(OUT / "cases.jsonl"):
        cards[row["case_id"]] = {"passage": row["passage"]}
    if len(rows) != len(cards) or set(cards) != {case["case_id"] for case in rows}:
        raise ValueError("Input and reference case identifiers differ")
    return rows, cards, info


def run_batch(item):
    path, cards = item
    collect(path, cards, TASK)


def status(cards):
    done = Counter()
    for path, batch in shards(cards, OUT):
        if not path.exists():
            continue
        for row in read_lines(path):
            if row["event"] == "end":
                done[row["result"]["status"]] += 1
    return done


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=("freeze", "verify", "collect", "report", "status")
    )
    parser.add_argument("archive", type=Path, nargs="?")
    args = parser.parse_args()
    if args.action in {"freeze", "verify"} and not args.archive:
        parser.error("This action requires the publisher's OPP-115 archive")
    if args.archive:
        rows, cards, info = inputs(args.archive)
        design = commit_or_verify(rows, cards, info, args.action == "freeze")
    else:
        rows, cards, info = frozen()
        design = info
    if args.action in {"freeze", "verify", "collect", "report"}:
        verify_cutoffs()
    if args.action == "collect":
        with ThreadPoolExecutor(max_workers=privacy_evidence.SHARDS) as executor:
            list(executor.map(run_batch, shards(cards, OUT)))
    elif args.action == "report":
        from policy_corpus_results import render

        markdown, cases = render(
            rows, info, histories(cards, OUT, TASK), LOCKED_CUTOFFS
        )
        (OUT / "RESULTS.md").write_text(markdown)
        (OUT / "predictions.jsonl").write_bytes(
            b"".join(canonical(r) + b"\n" for r in cases)
        )
    elif args.action == "status":
        print(json.dumps(dict(sorted(status(cards).items())), indent=2))
    else:
        print(json.dumps(design, indent=2))


if __name__ == "__main__":
    main()
