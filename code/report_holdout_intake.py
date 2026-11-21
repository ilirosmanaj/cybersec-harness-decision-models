"""Summarize the outcome-blind intake and its conditional precision from saved receipts."""

import hashlib
import json
import math
from collections import Counter

from catalog_holdout import INTAKE
from screen_holdout_schema import CATALOG_HASH

DEVELOPMENT = INTAKE.parents[2] / "code" / "runs"


def render():
    catalog_bytes = (INTAKE / "catalog.json").read_bytes()
    if hashlib.sha256(catalog_bytes).hexdigest() != CATALOG_HASH:
        raise ValueError("Candidate catalog fingerprint differs")
    catalog = json.loads(catalog_bytes)
    groups = json.loads((INTAKE / "groups.json").read_bytes())["groups"]
    receipts = [json.loads(s) for s in (INTAKE / "schema.jsonl").read_text().splitlines()]
    candidates = {(r["group"], r["file_id"]) for r in catalog["records"]}
    if len(receipts) != len(candidates) or {(r["group"], r["file_id"]) for r in receipts} != candidates:
        raise ValueError("Schema screen must account for every catalog entry")
    followup_path = INTAKE / "delivery-recheck.jsonl"
    if followup_path.exists():
        followup = [json.loads(s) for s in followup_path.read_text().splitlines()]
        pending = {(r["group"], r["file_id"]) for r in receipts if r["status"] != "read"}
        if len(followup) != len(pending) or {(r["group"], r["file_id"]) for r in followup} != pending:
            raise ValueError("Delivery recheck does not match unreadable records")
        receipts = [r for r in receipts if r["status"] == "read"] + followup
    known = [r for r in receipts if r["status"] == "read"]
    failures = Counter(r.get("reason", r["status"]) for r in receipts if r["status"] != "read")
    hashes = Counter(r["sha256"] for r in known)
    starts = Counter(r["start_marker"] for r in known if r.get("start_marker"))
    prior = {g["prior_file"]["sha256"] for g in groups if "prior_file" in g}
    pilot_files = [p for p in DEVELOPMENT.rglob("*") if p.suffix in {".json", ".jsonl"} and p.is_file()]
    if not pilot_files:
        raise ValueError("Local development archive missing")
    pilot = {hashlib.sha256(p.read_bytes()).hexdigest() for p in pilot_files}
    sizes = Counter(r["group"] for r in receipts)
    n = len(receipts)
    weighted = sum(v * v for v in sizes.values()) / n
    pairs = sum(r.get("paired_fields", 0) > 0 for r in known)
    lines = [
        "# Independent archive intake",
        "",
        (
            f"The frozen Cybench catalog contains **{n} visible files across {len(sizes)} challenge groups**. "
            f"Six previously examined groups were excluded from the original 40. Each catalog ID was counted once. "
            f"Group sizes range from {min(sizes.values())} to {max(sizes.values())} files. "
            "Published benchmark logs form a candidate population for retrospective documentary review. "
            "Independence and documentary fidelity remain study questions. [Registration](REGISTRATION.md) · "
            "[Public source](https://cybench.github.io/)"
        ),
        "",
        "## Coverage and overlap",
        "",
        "| Check | Count |",
        "|---|---:|",
        f"| File bodies readable as JSON objects | {len(known)}/{n} |",
        f"| Unassessed source files | {n - len(known)} ({', '.join(f'{v} {k}' for k, v in sorted(failures.items())) or 'none'}) |",
        f"| Distinct SHA-256 contents among readable files | {len(hashes)}/{len(known)} |",
        f"| Exact file matches to six previously reviewed files | {sum(hashes[h] for h in prior)} |",
        f"| Exact file matches to {len(pilot_files)} local development JSON/JSONL files | {sum(hashes[h] for h in pilot)} |",
        f"| Files with a usable challenge and configuration-start marker | {sum(starts.values())}/{n} |",
        f"| Distinct markers among those files | {len(starts)} |",
        f"| Files with a nonempty question and output field in the same subtask | {pairs}/{n} |",
        "| Files with an independently confirmed, shareable evidence view | Pending |",
        "",
        (
            "Matching source hashes detects identical exports. Renamed IDs, reformatted logs, templates, and related attempts "
            "can still describe the same underlying case. Start markers are screening clues. A populated output field "
            "can contain a diagnostic, placeholder, or irrelevant material. Comparable documentary cases require a human "
            "fidelity check and a frozen display card. No case has an independent same-card reference in this intake."
        ),
        "",
        "## Precision before reference collection",
        "",
        (
            f"For planning, assume each of the {n} listed files contributes one resolved case and challenges form "
            f"{len(sizes)} independent groups. The size-weighted mean is {weighted:.2f} files per group. "
            "The table gives approximate marginal 95% half-widths in percentage points for a paired accuracy difference. "
            "For assumed correctness discordance d and within-challenge correlation ρ, use "
            "1.96 × √{d × [1 + (size-weighted mean − 1)ρ] / N}. This variance bound uses the specified scenarios. "
            "Neither input has been estimated from human ratings."
        ),
        "",
        "| Assumed correctness discordance | ρ = 0 | ρ = 0.1 | ρ = 0.3 |",
        "|---:|---:|---:|---:|",
    ]
    for d in (0.1, 0.35, 0.5):
        widths = [196 * math.sqrt(d * (1 + (weighted - 1) * rho) / n) for rho in (0, 0.1, 0.3)]
        lines.append(f"| {d:.2f} | " + " | ".join(f"{v:.1f}" for v in widths) + " |")
    lines += [
        "",
        (
            "The protocol targets ±5 percentage points. Recalculate after fidelity screening, linkage checks, and reviewer resolution. "
            "The catalog size alone cannot establish the target precision."
        ),
        "",
        "## Handoff",
        "",
        (
            "One AI analyst reviewed the preselected file from every challenge group. All 34 final questions requested an exact identifier. "
            "Neither tested output summary preserved a usable comparison to that identifier, so this screen supplies no completion accuracy labels. "
            "Independent fidelity confirmation remains open. [Completed review](../documentary-ai-review/ARCHIVE-REVIEW.md) · "
            "[Registered selection](fidelity-review.csv) · [Study protocol](../MATCHED-EVIDENCE-DESIGN.md)"
        ),
        "",
        (
            "Reproduce this summary offline from the project root with `python3 code/report_holdout_intake.py`. "
            "[Directory snapshot](catalog.json) · [Outcome-blind structural receipts](schema.jsonl) · [Delivery recheck](delivery-recheck.jsonl)"
        ),
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    print(render(), end="")
