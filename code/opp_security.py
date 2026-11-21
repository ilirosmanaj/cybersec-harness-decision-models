"""Verify, collect and score the frozen OPP-115 documentary evidence study."""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile

from matched_evidence import RatingTask, collect
from pilot_evidence import canonical, digest
from privacy_evidence import SHARDS, histories, shards
from select_opp_security_segments import (
    EXPERIMENTS,
    count,
    fingerprint,
    select,
    visible_passage,
)

OUT = EXPERIMENTS / "opp-security"
MANIFEST_HASH = "5fba8c7f7e6fc132f73d5f8868e4e84dbcd6fb30fbdf55bbe77f9ab832bc2491"
TASK = RatingTask(
    "opp115-data-security-v1",
    "Does this policy passage discuss the security of personal information? "
    "A passage can describe safeguards or limits to protection. Use only the passage. "
    "Return one allowed label.",
    {
        "yes": "The passage discusses the security of personal information.",
        "no": "The passage does not discuss the security of personal information.",
    },
    "no",
)


def inputs(archive_path):
    raw = (OUT / "manifest.jsonl").read_bytes()
    if digest(raw) != MANIFEST_HASH:
        raise ValueError("OPP-115 case manifest has changed")
    refs = [json.loads(line) for line in raw.splitlines()]
    _, _, _, inventory, occurrences = count(archive_path)
    selected, _ = select(inventory, occurrences)
    if selected != refs:
        raise ValueError("OPP-115 selection differs from the registered cohort")
    cards = {}
    with ZipFile(archive_path) as archive:
        policies = {
            policy: archive.read(f"OPP-115/sanitized_policies/{policy}.html")
            .decode("utf-8-sig")
            .split("|||")
            for policy in {row["policy"] for row in refs}
        }
        for row in refs:
            passage = visible_passage(policies[row["policy"]][row["segment"]])
            if fingerprint(passage) != row["text_sha256"]:
                raise ValueError("Displayed text differs from selection")
            cards[row["case_id"]] = {"passage": passage}
    return refs, cards


def run_batch(item):
    path, cards = item
    collect(path, cards, TASK)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("verify", "collect", "report"))
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    refs, cards = inputs(args.archive)
    if args.action == "collect":
        with ThreadPoolExecutor(max_workers=SHARDS) as executor:
            list(executor.map(run_batch, shards(cards, OUT)))
    elif args.action == "report":
        from opp_security_results import render

        markdown, rows = render(refs, histories(cards, OUT, TASK))
        (OUT / "RESULTS.md").write_text(markdown)
        (OUT / "predictions.jsonl").write_bytes(b"".join(canonical(row) + b"\n" for row in rows))
    else:
        print(
            f"Verified {len(cards)} unique passages. Prompt SHA-256 {digest(canonical([TASK.question, TASK.labels]))}."
        )
