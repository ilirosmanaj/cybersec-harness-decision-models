"""Freeze and score a public expert-labeled evidence-relevance sample from PrivacyQA."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from matched_evidence import ARMS, DATA, RatingTask, collect, load_journal
from pilot_evidence import canonical, digest, read_lines

OUT = DATA.parent / "privacy-evidence"
SOURCE_HASH = "3822409246bfc733cdb17bb7bea85a92d906d76dae48763350c3306ee24a924a"
MANIFEST_HASH = "b7681c5d2060dde876cc5b58c8b92d5bc14881255c2fb1f96f6b18a27a784fe8"
SALT = "privacyqa-evidence-v1-512"
PER_CLASS = 256
SHARDS = 12
TASK = RatingTask(
    "privacyqa-relevance-v1",
    "Does the displayed privacy-policy sentence provide information relevant to answering the user's question, "
    "including a partial answer or a negative answer? Use only the question and sentence. Return one allowed label.",
    {
        "relevant": "This sentence provides information bearing on the answer.",
        "irrelevant": "This sentence provides no information bearing on the answer.",
    },
    "irrelevant",
)


def snapshot(path):
    if digest(path.read_bytes()) != SOURCE_HASH:
        raise ValueError("Published test split fingerprint differs")
    groups = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["Split"] != "test":
                raise ValueError("Unexpected split")
            body = {"question": r["Query"].strip(), "sentence": r["Segment"].strip()}
            if not all(body.values()):
                raise ValueError("Empty question or sentence")
            signature = tuple(" ".join(v.casefold().split()) for v in body.values())
            votes = Counter(r[f"Ann{i}"] for i in range(1, 7))
            if votes.keys() - {"None", "Relevant", "Irrelevant"}:
                raise ValueError("Unknown human vote")
            yes, no = votes["Relevant"], votes["Irrelevant"]
            label = ("relevant" if yes > no else "irrelevant") if yes + no >= 2 and yes != no else None
            groups[signature].append(
                (r["SentID"], r["Folder"].split("/")[-1], r["QueryID"], label, yes, no, body)
            )
    pool = defaultdict(list)
    bodies = {}
    exclusions = Counter()
    for copies in groups.values():
        labels = {r[3] for r in copies}
        if len(labels) > 1 or None in labels:
            exclusions["unresolved or conflicting duplicate group"] += len(copies)
            continue
        sid, policy, query, label, yes, no, body = min(copies, key=lambda r: r[0])
        key = digest(canonical(body))
        if key in bodies:
            raise ValueError("Repeated normalized input")
        bodies[key] = body
        exclusions["redundant identical pairs"] += len(copies) - 1
        pool[label].append(
            {
                "case_id": key,
                "sent_id": sid,
                "policy": policy,
                "query_id": query,
                "reference": label,
                "relevant_votes": yes,
                "irrelevant_votes": no,
            }
        )
    selected = []
    for label in TASK.labels:
        ranked = sorted(pool[label], key=lambda r: digest((SALT + "/" + r["case_id"]).encode()))
        if len(ranked) < PER_CLASS:
            raise ValueError("Too few reference cases")
        selected.extend(ranked[:PER_CLASS])
    selected.sort(key=lambda r: r["case_id"])
    info = {
        "source_sha256": SOURCE_HASH,
        "selection_salt": SALT,
        "source_rows": sum(map(len, groups.values())),
        "eligible_by_class": {k: len(v) for k, v in pool.items()},
        "excluded_rows": dict(exclusions),
        "unique_normalized_pairs": len(groups),
        "sampled_policy_count": len({r["policy"] for r in selected}),
        "sampled_query_count": len({r["query_id"] for r in selected}),
        "sample_size": len(selected),
        "task": TASK.version,
        "shards": SHARDS,
    }
    return selected, {r["case_id"]: bodies[r["case_id"]] for r in selected}, info


def projection(refs, info):
    data = b"".join(canonical(r) + b"\n" for r in refs)
    return data, dict(info, manifest_sha256=digest(data))


def commit_or_verify(refs, info, freeze):
    data, design = projection(refs, info)
    if design["manifest_sha256"] != MANIFEST_HASH:
        raise ValueError("Selection differs from frozen November 20 manifest")
    files = {OUT / "manifest.jsonl": data, OUT / "population.json": canonical(design) + b"\n"}
    for path, contents in files.items():
        if freeze and not path.exists():
            with path.open("xb") as f:
                f.write(contents)
        elif path.read_bytes() != contents:
            raise ValueError(f"Frozen {path.name} differs from public source")


def input_file(cards):
    return b"".join(canonical({"case_id": c, **cards[c]}) + b"\n" for c in sorted(cards))


def frozen():
    info = json.loads((OUT / "population.json").read_bytes())
    raw = (OUT / "manifest.jsonl").read_bytes()
    if (
        digest(raw) != MANIFEST_HASH
        or info["manifest_sha256"] != MANIFEST_HASH
        or info["source_sha256"] != SOURCE_HASH
    ):
        raise ValueError("Frozen sample fingerprint differs")
    refs = read_lines(OUT / "manifest.jsonl")
    cards = {}
    for row in read_lines(OUT / "cases.jsonl"):
        body = {k: row[k] for k in ("question", "sentence")}
        cid = row["case_id"]
        if cid in cards or digest(canonical(body)) != cid:
            raise ValueError("Archived input differs from frozen case")
        cards[cid] = body
    if len(refs) != len(cards) or set(cards) != {r["case_id"] for r in refs}:
        raise ValueError("Input and reference case IDs differ")
    return refs, cards, info


def shards(cards, directory=OUT):
    batches = [{} for _ in range(SHARDS)]
    for i, cid in enumerate(sorted(cards)):
        batches[i % SHARDS][cid] = cards[cid]
    return [(directory / f"calls-{i:02d}.jsonl", batch) for i, batch in enumerate(batches)]


def run_batch(item):
    path, cards = item
    collect(path, cards, TASK)


def histories(cards, directory=OUT, task=TASK):
    out = {}
    for path, batch in shards(cards, directory):
        out.update(load_journal(path, batch, task))
    if set(out) != {(cid, arm) for cid in cards for arm in ARMS} or any(
        any(r is None for r in attempts) for attempts in out.values()
    ):
        raise ValueError("Incomplete collection")
    return out


def write_disagreements(path, rows, cards):
    decision_arms = ("openai", "decision-1", "jev")
    with path.open("w", newline="") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(
            [
                "case_id",
                "source_sentence",
                "policy",
                "question",
                "sentence",
                "relevant_votes",
                "irrelevant_votes",
                "majority_reference",
                "openai",
                "decision-1",
                "jev",
                "claude",
                "claude_status",
            ]
        )
        for row in rows:
            outputs = row["outcomes"]
            labels = [outputs[a]["prediction"] for a in decision_arms]
            if None in labels or len(set(labels)) < 2:
                continue
            cid = row["case_id"]
            out.writerow(
                [
                    cid,
                    row["sent_id"],
                    row["policy"],
                    cards[cid]["question"],
                    cards[cid]["sentence"],
                    row["relevant_votes"],
                    row["irrelevant_votes"],
                    row["reference"],
                    *labels,
                    outputs["claude"]["prediction"],
                    outputs["claude"]["status"],
                ]
            )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("freeze", "collect", "report"))
    p.add_argument("source", type=Path, nargs="?")
    args = p.parse_args()
    if args.action == "freeze" and not args.source:
        p.error("Freezing requires the upstream test file")
    if args.source:
        refs, cards, info = snapshot(args.source)
        commit_or_verify(refs, info, args.action == "freeze")
        if args.action == "freeze":
            path = OUT / "cases.jsonl"
            data = input_file(cards)
            if not path.exists():
                with path.open("xb") as f:
                    f.write(data)
            elif path.read_bytes() != data:
                raise ValueError("Existing input file differs")
    else:
        refs, cards, info = frozen()
    if args.action == "collect":
        with ThreadPoolExecutor(max_workers=SHARDS) as executor:
            list(executor.map(run_batch, shards(cards)))
    if args.action == "report":
        from privacy_results import render

        table, cases = render(refs, info, histories(cards))
        (OUT / "RESULTS.md").write_text(table)
        write_disagreements(OUT / "disagreements.csv", cases, cards)
        (OUT / "predictions.jsonl").write_bytes(b"".join(canonical(r) + b"\n" for r in cases))
    if args.action == "freeze":
        print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
