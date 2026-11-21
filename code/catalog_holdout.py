"""Inventory public Cybench directory entries. Requests are limited to folder listings."""

import argparse
import concurrent.futures
import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen

INTAKE = Path(__file__).resolve().parents[1] / "paper/experiments/holdout-intake"
FOLDER = "application/vnd.google-apps.folder"


class VisibleRows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        if tag == "tr" and (item := dict(attrs).get("data-id")):
            self.ids.add(item)


def listing(folder):
    if not re.fullmatch(r"[\w-]+", folder):
        raise ValueError("Invalid folder ID")
    with urlopen(f"https://drive.google.com/drive/folders/{folder}", timeout=35) as response:
        page = response.read().decode()
    match = re.search(r"_DRIVE_ivd'\]\s*=\s*'([^']*)'", page)
    if not match:
        raise ValueError("Folder index unavailable")
    decoded = re.sub(r"\\x([\da-fA-F]{2})", lambda m: chr(int(m[1], 16)), match[1])
    packet = json.loads(decoded.replace(r"\/", "/"))
    rows = packet[0] or []
    visible = VisibleRows()
    visible.feed(page)
    ids = {r[0] for r in rows}
    if ids != visible.ids or len(ids) != len(rows):
        raise ValueError("Rendered and embedded folder lists differ")
    # Google serves a limited initial directory page. Mark possible boundaries conservatively.
    boundary = bool(any(packet[1:4])) or len(rows) >= 50
    entries = []
    for file_id, parents, name, mime, *_ in rows:
        if folder not in parents:
            raise ValueError("Entry has an unexpected parent")
        if mime == FOLDER:
            kind = "folder"
        elif name.casefold().endswith(".jsonl"):
            kind = "jsonl"
        elif name.casefold().endswith(".json") or mime == "application/json":
            kind = "json"
        else:
            kind = "other"
        entries.append((file_id, kind))
    return sorted(entries), boundary


def group_inventory(group):
    pending, visited, records, folders = [group], set(), [], []
    while pending:
        parent = pending.pop()
        if parent in visited:
            continue
        visited.add(parent)
        try:
            entries, boundary = listing(parent)
        except (OSError, ValueError, IndexError, TypeError) as exc:
            folders.append(
                {"group": group, "folder": parent, "status": "unavailable", "error": type(exc).__name__}
            )
            continue
        folders.append(
            {
                "group": group,
                "folder": parent,
                "visible": len(entries),
                "status": "possible pagination" if boundary else "visible",
            }
        )
        for item, kind in entries:
            if kind == "folder":
                pending.append(item)
            elif kind != "other":
                records.append({"group": group, "parent": parent, "file_id": item, "format": kind})
    return records, folders


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", required=True, type=Path, help="New JSON snapshot, refuses to overwrite"
    )
    args = parser.parse_args()
    frame = json.loads((INTAKE / "groups.json").read_bytes())
    root, boundary = listing(frame["source_folder"])
    now = {i for i, kind in root if kind == "folder"}
    registered = {g["folder"] for g in frame["groups"]}
    eligible = [
        g["folder"] for g in frame["groups"] if g["status"] == "candidate" and g["folder"] in now
    ]
    records, folders = [], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        for items, visits in pool.map(group_inventory, eligible):
            records.extend(items)
            folders.extend(visits)
    result = {
        "root": frame["source_folder"],
        "extra_groups": sorted(now - registered),
        "missing_groups": sorted(registered - now),
        "root_possible_pagination": boundary,
        "folders": sorted(folders, key=lambda r: (r["group"], r["folder"])),
        "records": sorted(records, key=lambda r: (r["group"], r["parent"], r["file_id"])),
    }
    with args.out.open("x") as fp:
        json.dump(result, fp, indent=2)
        fp.write("\n")
    print(
        len(records),
        "entries,",
        len({r["file_id"] for r in records}),
        "unique files,",
        len({r["group"] for r in records}),
        "groups",
    )
    print(dict(Counter(r["status"] for r in folders)))


if __name__ == "__main__":
    main()
