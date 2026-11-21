"""Count candidate security-practice segments in the publisher's OPP-115 v1.0 archive."""

import argparse
import csv
import hashlib
import io
import json
import unicodedata
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from zipfile import ZipFile

SOURCE_SHA256 = "305ccb1dddaaab5e12f49decf8b132844eb7fd31fce284650d77213e5d3e37e2"
EXPERIMENTS = Path(__file__).resolve().parents[1] / "paper" / "experiments"


def fingerprint(text):
    normalized = unicodedata.normalize("NFKC", text).casefold()
    return hashlib.sha256(" ".join(normalized.split()).encode()).hexdigest()


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def visible_passage(segment):
    parser = VisibleText()
    parser.feed(segment)
    parser.close()
    return " ".join(" ".join(parser.parts).split())


def count(path):
    with path.open("rb") as source:
        digest = hashlib.sha256()
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
        if digest.hexdigest() != SOURCE_SHA256:
            raise ValueError("Archive differs from publisher snapshot used in feasibility review")

    reviewer_counts = Counter()
    vote_counts = Counter()
    inventory = []
    occurrences = Counter()
    with ZipFile(path) as archive:
        files = sorted(
            n for n in archive.namelist() if n.startswith("OPP-115/annotations/") and n.endswith(".csv")
        )
        for name in files:
            decisions = defaultdict(lambda: defaultdict(set))
            with archive.open(name) as data:
                for row in csv.reader(io.TextIOWrapper(data, encoding="utf-8-sig")):
                    decisions[int(row[4])][row[2]].add(row[5])
            if len(set().union(*(segment.keys() for segment in decisions.values()))) != 3:
                raise ValueError(f"Unexpected annotation roster in {name}")
            text_file = name.replace("/annotations/", "/sanitized_policies/")[:-4] + ".html"
            segments = archive.read(text_file).decode("utf-8-sig").split("|||")
            visible = {}
            for index, segment in enumerate(segments):
                passage = visible_passage(segment)
                if passage:
                    visible[index] = fingerprint(passage)
            if visible.keys() != decisions.keys():
                raise ValueError(f"Annotation and visible segment identifiers differ in {name}")
            occurrences.update(visible.values())
            policy = Path(name).stem
            for index, categories in decisions.items():
                reviewer_counts[len(categories)] += 1
                if len(categories) == 3:
                    votes = sum("Data Security" in chosen for chosen in categories.values())
                    vote_counts[votes] += 1
                    rank = hashlib.sha256(f"opp-security-v1/{policy}/{index}".encode()).hexdigest()
                    inventory.append(
                        {
                            "case_id": rank,
                            "policy": policy,
                            "segment": index,
                            "text_sha256": visible[index],
                            "security_votes": votes,
                            "reference": "yes" if votes >= 2 else "no",
                        }
                    )
    return len(files), reviewer_counts, vote_counts, inventory, occurrences


def select(inventory, occurrences):
    privacy = {
        fingerprint(json.loads(line)["sentence"])
        for line in (EXPERIMENTS / "privacy-evidence" / "cases.jsonl").read_text().splitlines()
    }
    groups = defaultdict(lambda: {"yes": [], "no": []})
    excluded = Counter()
    for case in sorted(inventory, key=lambda r: r["case_id"]):
        key = case["text_sha256"]
        if occurrences[key] > 1:
            excluded["repeated segment occurrences"] += 1
        elif key in privacy:
            excluded["exact PrivacyQA matches"] += 1
        else:
            groups[case["policy"]][case["reference"]].append(case)
    selected = []
    for classes in groups.values():
        n = min(map(len, classes.values()))
        for cases in classes.values():
            selected.extend(cases[:n])
    return sorted(selected, key=lambda r: r["case_id"]), excluded


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--manifest", type=Path, help="Create or verify the selected case roster")
    args = parser.parse_args()
    policies, coverage, votes, inventory, occurrences = count(args.archive)
    selected, excluded = select(inventory, occurrences)
    print(f"Policies: {policies}. Visible segments: {sum(coverage.values())}.")
    print("Annotators recording a practice per segment:", dict(sorted(coverage.items())))
    print(
        "Data Security votes among segments with three active annotators:", dict(sorted(votes.items()))
    )
    print("Exact-text exclusions among eligible cases:", dict(excluded))
    print("Selected segments:", len(selected), "Policies:", len({r["policy"] for r in selected}))
    print("Selected votes:", dict(sorted(Counter(r["security_votes"] for r in selected).items())))
    if args.manifest:
        data = "".join(json.dumps(r, sort_keys=True) + "\n" for r in selected)
        if args.manifest.exists():
            if args.manifest.read_bytes() != data.encode():
                raise ValueError("Selected cohort differs from saved manifest")
        else:
            with args.manifest.open("x", encoding="utf-8") as output:
                output.write(data)
        print("Manifest SHA-256:", hashlib.sha256(data.encode()).hexdigest())
