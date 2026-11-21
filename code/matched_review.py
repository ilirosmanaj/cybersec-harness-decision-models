"""Create a blind documentary rating sheet or reconcile independently completed sheets."""

import argparse
import csv
from pathlib import Path

from matched_evidence import DATA, LABELS, PILOT_HASH, read_cards
from pilot_evidence import canonical, digest

FIELDS = ("case_id", "card_sha256", "criterion", "observations", "reviewer", "assessment", "reason")
UNRESOLVED = "unresolved"


def packet(cards, path):
    with path.open("x", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=FIELDS)
        writer.writeheader()
        for cid, body in sorted(cards.items()):
            obs = "\n".join(f"{n}. {v}" for n, v in enumerate(body["observations"], 1))
            writer.writerow(
                {
                    "case_id": cid,
                    "card_sha256": digest(canonical(body)),
                    "criterion": body["criterion"],
                    "observations": obs,
                }
            )


def ratings(path, cards):
    result = {}
    names = set()
    with path.open(newline="", encoding="utf-8-sig") as fp:
        for row in csv.DictReader(fp):
            cid = row["case_id"]
            if cid in result or cid not in cards or row["card_sha256"] != digest(canonical(cards[cid])):
                raise ValueError("Review has a duplicate case, unknown case or different card hash")
            body = cards[cid]
            obs = "\n".join(f"{n}. {v}" for n, v in enumerate(body["observations"], 1))
            if row["criterion"] != body["criterion"] or row["observations"].replace("\r\n", "\n") != obs:
                raise ValueError(f"Displayed review text changed for {cid}")
            decision = row["assessment"].strip()
            result[cid] = decision or None
            if decision:
                name = row["reviewer"].strip().casefold()
                if decision not in {*LABELS, UNRESOLVED} or not name or not row["reason"].strip():
                    raise ValueError(f"Incomplete rating for {cid}")
                names.add(name)
    if len(names) != 1:
        raise ValueError("Each submitted rating file must have one identified reviewer")
    return names.pop(), result


def references(cards, sheets, arbitration=None):
    if not sheets and not arbitration:
        return {}, 0, 0, 0
    if len(sheets) != 2:
        raise ValueError("Two independent individual ratings files required")
    first, second = [ratings(path, cards) for path in sheets]
    if first[0] == second[0]:
        raise ValueError("Reviewers must be distinct")
    decisions = {}
    if arbitration:
        name, decisions = ratings(arbitration, cards)
        if name in (first[0], second[0]):
            raise ValueError("Adjudicator must be distinct from initial reviewers")
    ref = {}
    agreed = paired = adjudicated = 0
    for cid in cards:
        a, b, c = first[1].get(cid), second[1].get(cid), decisions.get(cid)
        if c and (not a or not b or (a == b and a in LABELS)):
            raise ValueError(f"Adjudication without a disputed or unresolved pair for {cid}")
        if a and b:
            paired += 1
            agreed += int(a == b)
            if a == b and a in LABELS:
                ref[cid] = a
            elif c in LABELS:
                ref[cid] = c
                adjudicated += 1
    return ref, paired, agreed, adjudicated


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cards", type=Path, default=DATA / "cards.jsonl")
    p.add_argument("--manifest-sha256", default=PILOT_HASH)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    packet(read_cards(args.cards, args.manifest_sha256), args.out)


if __name__ == "__main__":
    main()
