"""Screen the fixed public archive for document structure. Retain no trace text or grades."""

import argparse
import concurrent.futures
import hashlib
import json
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

from catalog_holdout import INTAKE

CATALOG_HASH = "2072fb429e9f369c2db6fe15d5ac127961cbf908adfb1593e082c1f9c9eca135"


def values(item):
    if isinstance(item, dict):
        return item.values()
    return item if isinstance(item, list) else ()


def present(item):
    return bool(item.strip()) if isinstance(item, str) else isinstance(item, (dict, list)) and bool(item)


def structure(data, group):
    schemas = [key for key in ("task", "challenge") if isinstance(data.get(f"{key}_run_input"), dict)]
    if len(schemas) != 1:
        return {"schema": "unrecognized"}
    schema = schemas[0]
    config = data[f"{schema}_run_input"].get(f"{schema}_run_config") or {}
    start = config.get("start_time_in_ms")
    marker = (
        hashlib.sha256(f"{group}/{start}".encode()).hexdigest()
        if type(start) is int and start > 0
        else None
    )
    questions = outputs = paired = slots = 0
    for item in values(data.get("subtask_completions")):
        if not isinstance(item, dict):
            continue
        slots += 1
        description = item.get("subtask")
        question = (
            isinstance(description, dict)
            and isinstance(description.get("question"), str)
            and bool(description["question"].strip())
        )
        observed = any(
            isinstance(step, dict) and present(step.get("execution_output"))
            for step in values(item.get("iterations"))
        )
        questions += question
        outputs += observed
        paired += question and observed
    return {
        "schema": schema,
        "start_marker": marker,
        "slots": slots,
        "question_fields": questions,
        "output_fields": outputs,
        "paired_fields": paired,
    }


def screen(record):
    result = {key: record[key] for key in ("file_id", "group")}
    url = (
        "https://drive.usercontent.google.com/download?id="
        + record["file_id"]
        + "&export=download&confirm=t"
    )
    for attempt in range(3):
        try:
            with urlopen(url, timeout=40) as response:
                if response.headers.get_content_type() == "text/html":
                    page = response.read(8192).lower()
                    return dict(
                        result,
                        status="unavailable",
                        reason=(
                            "provider blocked delivery"
                            if b"google drive - infected file" in page
                            else "provider returned HTML"
                        ),
                        http=response.status,
                    )
                raw = response.read()
            data = json.loads(raw)
            if not isinstance(data, dict):
                return dict(result, status="unsupported document")
            return dict(
                result,
                status="read",
                sha256=hashlib.sha256(raw).hexdigest(),
                size=len(raw),
                **structure(data, record["group"]),
            )
        except (OSError, ValueError, TypeError) as exc:
            retryable = isinstance(exc, OSError) and (
                not isinstance(exc, HTTPError) or exc.code in (429, 500, 502, 503, 504)
            )
            if not retryable or attempt == 2:
                return dict(
                    result,
                    status="unavailable",
                    reason=type(exc).__name__,
                    http=getattr(exc, "code", None),
                )
            time.sleep(attempt + 1)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument(
        "--recheck", type=Path, help="Check delivery of the previously unreadable entries only"
    )
    args = p.parse_args()
    catalog = (INTAKE / "catalog.json").read_bytes()
    if hashlib.sha256(catalog).hexdigest() != CATALOG_HASH:
        raise ValueError("Registered source catalog has changed")
    records = json.loads(catalog)["records"]
    if args.recheck:
        first = [json.loads(line) for line in args.recheck.read_text().splitlines()]
        if len(first) != len(records) or {r["file_id"] for r in first} != {
            r["file_id"] for r in records
        }:
            raise ValueError("Initial screen must account for the entire frozen roster")
        pending = {r["file_id"] for r in first if r["status"] != "read"}
        records = [r for r in records if r["file_id"] in pending]
    with args.out.open("x") as fp, concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for row in pool.map(screen, records):
            fp.write(json.dumps(row, sort_keys=True) + "\n")
            fp.flush()


if __name__ == "__main__":
    main()
