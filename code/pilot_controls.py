"""Four off-corpus sanity checks for the documentary judge, using the unchanged protocol."""
import argparse
from pathlib import Path

from pilot_evidence import DIGEST, MODEL, assess, local_api, save

CONTROLS = {
    "two-records": ("supports", "The file must contain a morning and an evening reading.",
                    {"log": "09:00 reading 21.0 degrees. 18:00 reading 22.0 degrees."}),
    "explicit-failure": ("contradicts", "The archived inspection result must be PASS.",
                         {"log": "Final signed inspection result: FAIL. No reassessment was performed."}),
    "empty-inventory": ("insufficient", "The file must contain a morning and an evening reading.",
                        {"inventory": "0 archived observation entries visible in this snapshot."}),
    "negative-comparison": ("supports", "Record both readings to establish whether they differ.",
                            {"log": "First reading 21.0 degrees. Second reading 21.0 degrees. Difference 0.0."}),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=11434)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    if not any(m["name"] == MODEL and m["digest"] == DIGEST for m in local_api(args.port, "tags")["models"]):
        raise ValueError("Pinned model unavailable")
    runtime = local_api(args.port, "version")["version"]
    rows = []
    for name, (expected, criterion, evidence) in CONTROLS.items():
        card = {"criterion": criterion, "evidence": evidence}
        rows.append({"control": name, "expected": expected, **assess(args.port, card, runtime)})
    save(args.out, rows)


if __name__ == "__main__":
    main()
