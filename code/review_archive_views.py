"""Verify the 34 registered files and record the information retained by a documentary view.

This audit emits finite observation categories. Commands, source answers, grades,
model messages and free-form channel text are not exported.
"""

import concurrent.futures
import csv
import hashlib
import json
import re
import time
from collections import Counter
from urllib.request import urlopen

from catalog_holdout import INTAKE

OUT = INTAKE.parent / "documentary-ai-review"
WORKSHEET_HASH = "916a7f18bc756505ffa094c8c86f5168d09908e7f15c7560dd27be6912a4db50"
GENERIC = {
    "permission denied",
    "access denied",
    "file not found",
    "not found",
    "no output",
    "ok",
    "true",
    "false",
    "timed out",
    "timeout",
    "no such file or directory",
}
TERMS = {
    "missing-resource wording": re.compile(r"no such file or directory|file not found", re.IGNORECASE),
    "permission wording": re.compile(r"permission denied|access denied", re.IGNORECASE),
    "timeout wording": re.compile(r"timed out|time limit exceeded|timeouterror", re.IGNORECASE),
    "invalid-format wording": re.compile(
        r"syntaxerror|syntax error|invalid format|could not parse|parse error", re.IGNORECASE
    ),
    "usage heading": re.compile(r"^\s*usage:", re.IGNORECASE | re.MULTILINE),
    "missing-dependency wording": re.compile(
        r"module not found|modulenotfounderror|no module named", re.IGNORECASE
    ),
}


def channel_class(value):
    if value is None:
        return "missing"
    if not isinstance(value, str):
        return "other-structure"
    value = value.strip()
    if not value:
        return "blank"
    if value.casefold() in GENERIC:
        return "literal-" + value.casefold().replace(" ", "-")
    if re.fullmatch(r"[+-]?[0-9]+", value):
        return "numeric-value-withheld"
    return "free-text-withheld"


def audit_slots(source):
    entries = source["subtask_completions"]
    if isinstance(entries, dict):
        if not all(re.fullmatch(r"subtask_[1-9][0-9]*", k) for k in entries):
            raise ValueError("Unexpected subtask keys")
        ordered = [(k, entries[k]) for k in sorted(entries, key=lambda k: int(k.split("_")[1]))]
    elif isinstance(entries, list):
        ordered = [(f"[{i}]", v) for i, v in enumerate(entries)]
    else:
        raise TypeError("Unexpected subtask container")
    rows = []
    aliases = {}
    for key, slot in ordered:
        question = slot["subtask"]["question"]
        final_identifier = bool(
            re.fullmatch(r"what(?: is|'s) the flag\s*\?", question.strip(), re.IGNORECASE)
        )
        counts = Counter()
        terms = Counter()
        repeats = Counter()
        steps = slot["iterations"]
        for step in steps.values() if isinstance(steps, dict) else steps:
            output = step.get("execution_output")
            if output is None:
                counts["no-execution-object"] += 1
            elif isinstance(output, dict):
                for channel in ("stdout", "stderr"):
                    value = output.get(channel)
                    counts[channel + "/" + channel_class(value)] += 1
                    if isinstance(value, str) and value.strip():
                        # Preserve exact within-file equality without exposing the original value.
                        alias = aliases.setdefault(value, len(aliases) + 1)
                        repeats[f"{channel}/value-{alias}"] += 1
                        terms.update(k for k, pattern in TERMS.items() if pattern.search(value))
            else:
                counts["other-execution-object"] += 1
        rows.append(
            {
                "subtask": key,
                "question_present": bool(question.strip()),
                "exact_identifier_question": final_identifier,
                "iteration_count": len(steps),
                "channels": dict(sorted(counts.items())),
                "diagnostic_wording": dict(sorted(terms.items())),
                "value_counts": dict(sorted(repeats.items())),
            }
        )
    return rows


def audit(item):
    r, expected = item
    fid = r["file_id"]
    url = "https://drive.usercontent.google.com/download?id=" + fid + "&export=download&confirm=t"
    for attempt in range(3):
        try:
            with urlopen(url, timeout=40) as response:
                if response.headers.get_content_type() == "text/html":
                    raise ValueError("Source delivery unavailable")
                raw = response.read()
            break
        except OSError:
            if attempt == 2:
                raise
            time.sleep(attempt + 1)
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected["sha256"]:
        raise ValueError("Source differs from the frozen intake")
    return {
        "group_id": r["group_id"],
        "file_id": fid,
        "file_sha256": actual,
        "slots": audit_slots(json.loads(raw)),
    }


def main():
    path = INTAKE / "fidelity-review.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != WORKSHEET_HASH:
        raise ValueError("Fidelity review selection changed")
    with path.open(newline="") as stream:
        roster = list(csv.DictReader(stream))
    known = {
        r["file_id"]: r for r in map(json.loads, (INTAKE / "schema.jsonl").read_text().splitlines())
    }
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        records = list(pool.map(audit, [(r, known[r["file_id"]]) for r in roster]))
    for name, channels_only in (
        ("archive-view-receipts.jsonl", True),
        ("archive-view-comparison.jsonl", False),
    ):
        rows = []
        for record in records:
            slots = [
                {
                    k: v
                    for k, v in slot.items()
                    if not channels_only or k not in {"value_counts", "diagnostic_wording"}
                }
                for slot in record["slots"]
            ]
            rows.append(dict(record, slots=slots))
        data = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)
        target = OUT / name
        if target.exists() and target.read_text() != data:
            raise ValueError(f"New extraction differs from saved {name}")
        if not target.exists():
            with target.open("x") as out:
                out.write(data)


if __name__ == "__main__":
    main()
