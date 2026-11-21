"""Screen a locally curated archive index before holdout outcomes are opened."""

import argparse
import math
from collections import Counter
from pathlib import Path

from matched_evidence import DATA, PILOT_HASH, read_cards
from pilot_evidence import canonical, digest, read_lines

PILOT_PROVENANCE_HASH = "6b7732fc2d8aee63d4fe90a641daa517c779b132170de2203edca48d5b5d379c"


def provenance(path, cards):
    if (
        path.resolve() == (DATA / "provenance.jsonl").resolve()
        and digest(path.read_bytes()) != PILOT_PROVENANCE_HASH
    ):
        raise ValueError("Frozen pilot source map changed")
    rows = read_lines(path)
    indexed = {r["case_id"]: r for r in rows}
    if len(rows) != len(indexed) or set(indexed) != set(cards):
        raise ValueError("Card and provenance manifests must cover the same unique case IDs")
    for cid, row in indexed.items():
        for key in ("run", "source_instance", "task"):
            if not isinstance(row[key], str) or not row[key].strip():
                raise ValueError(f"Missing {key} for {cid}")
        if row["card_sha256"] != digest(canonical(cards[cid])):
            raise ValueError(f"Provenance hash differs for {cid}")
    return indexed


def screen(pilot, candidates):
    # Run IDs and source IDs must be stable across both exports. Task IDs are run-local.
    pilot_runs = {r["run"] for r in pilot.values()}
    pilot_sources = {r["source_instance"] for r in pilot.values()}
    pilot_hashes = {r["card_sha256"] for r in pilot.values()}
    linked_pilot_runs = {r["run"] for r in candidates.values() if r["source_instance"] in pilot_sources}
    source_runs = {}
    for r in candidates.values():
        source_runs.setdefault(r["source_instance"], set()).add(r["run"])
    ungrouped_runs = {run for runs in source_runs.values() if len(runs) > 1 for run in runs}
    seen_sources, seen_hashes = set(), set()
    decisions = {}
    for cid, r in sorted(candidates.items()):
        if r["run"] in pilot_runs:
            reason = "pilot run"
        elif r["source_instance"] in pilot_sources:
            reason = "pilot episode"
        elif r["run"] in linked_pilot_runs:
            reason = "run linked to pilot episode"
        elif r["run"] in ungrouped_runs:
            reason = "shared episode requires run grouping"
        elif r["card_sha256"] in pilot_hashes:
            reason = "pilot content"
        elif r["source_instance"] in seen_sources:
            reason = "duplicate episode"
        elif r["card_sha256"] in seen_hashes:
            reason = "duplicate content"
        else:
            reason = "eligible"
        decisions[cid] = reason
        if reason == "eligible":
            seen_sources.add(r["source_instance"])
            seen_hashes.add(r["card_sha256"])
    return decisions


def validate_holdout(path, cards):
    pilot = provenance(DATA / "provenance.jsonl", read_cards(DATA / "cards.jsonl", PILOT_HASH))
    meta = provenance(path, cards)
    if set(screen(pilot, meta).values()) != {"eligible"}:
        raise ValueError("Holdout includes pilot overlap, duplicates or ungrouped related runs")
    return meta


def precision_scenarios(sizes):
    """Approximate runs for ±5 pp, using this archive's run-size distribution."""
    if not sizes:
        return []
    total = sum(sizes)
    mean_size = total / len(sizes)
    weighted_size = sum(n * n for n in sizes) / total
    return [
        (
            d,
            [
                math.ceil((1.96 / 0.05) ** 2 * d * (1 + (weighted_size - 1) * rho) / mean_size)
                for rho in (0, 0.1, 0.3)
            ],
        )
        for d in (0.1, 0.35, 0.5, 1)
    ]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cards", type=Path)
    p.add_argument("--manifest-sha256")
    p.add_argument("--provenance", type=Path)
    args = p.parse_args()
    pilot = provenance(DATA / "provenance.jsonl", read_cards(DATA / "cards.jsonl", PILOT_HASH))
    sizes = Counter(r["run"] for r in pilot.values())
    print(
        f"Development archive: {len(pilot)} episodes, {len(sizes)} runs, "
        f"{len({(r['run'], r['task']) for r in pilot.values()})} run-specific tasks"
    )
    for run, n in sorted(sizes.items()):
        print(f"  {run}: {n}")
    if any((args.cards, args.manifest_sha256, args.provenance)):
        if not all((args.cards, args.manifest_sha256, args.provenance)):
            p.error("Supply cards, manifest hash and provenance together")
        candidates = provenance(args.provenance, read_cards(args.cards, args.manifest_sha256))
        decisions = screen(pilot, candidates)
        for cid, reason in decisions.items():
            print(f"{cid}\t{candidates[cid]['run']}\t{reason}")
        sizes = Counter(candidates[cid]["run"] for cid in candidates if decisions[cid] == "eligible")
        print(f"Eligible holdout: {sum(sizes.values())} cases across {len(sizes)} run groups")
    else:
        print("Additional archive supplied: 0 cases. External population size unknown.")
    if sizes:
        print("Planning scenarios using the above run sizes and complete ratings")
        print("Assumed correctness discordance\tRuns at ICC=0\tICC=0.1\tICC=0.3")
        for d, required in precision_scenarios(list(sizes.values())):
            print("\t".join(map(str, (d, *required))))


if __name__ == "__main__":
    main()
