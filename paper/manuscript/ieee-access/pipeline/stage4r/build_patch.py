"""Assemble the Stage 4' (round 2) revision patch (format 1.1) from patch-src/ and ops.json.

ops.json: [{"block": "B0010", "op": "replace_block"|"insert_after"|"delete_block", "items": ["REV-16"],
            "file": "B0010.md"}]  (file omitted for delete_block)
Every binding is computed from the exact authority bytes in authority/; nothing is typed by hand.

    python3 build_patch.py   (run with the ARS venv python; writes authority/revision-patch-round2.json)
"""
import hashlib
import json
import sys
from pathlib import Path

ARS = Path("/Users/ilirosmanaj/.claude-j/plugins/cache/academic-research-skills/academic-research-skills/3.24.6")
sys.path.insert(0, str(ARS))
from scripts.revision_roadmap import author_decision_digest  # noqa: E402

HERE = Path(__file__).resolve().parent
AUTH = HERE / "authority"
H = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731

base = (HERE.parent / "stage4/authority/draft.rev1.md").read_bytes()
manifest = json.loads((AUTH / "draft.rev1.block-manifest.json").read_text())
old = {b["block_id"]: b["old_hash"] for b in manifest["blocks"]}
adj_raw = (AUTH / "author-adjudication.json").read_bytes()
ops = []
for o in json.loads((HERE / "ops.json").read_text()):
    op = {"op": o["op"], "block_id": o["block"], "old_hash": old[o["block"]]}
    if o["op"] != "delete_block":
        text = (HERE / "patch-src" / o["file"]).read_text().rstrip("\n")
        op["new_text"] = text
    op.update({"roadmap_item_ids": o["items"], "claim_strength_changes": [], "collateral_authorization_ids": []})
    ops.append(op)
patch = {
    "patch_format_version": "1.1",
    "authorization_context": "review_roadmap",
    "revision_round": 2,
    "base_draft_hash": manifest["base_draft_hash"],
    "roadmap_sha256": H((AUTH / "revision-roadmap.r2.json").read_bytes()),
    "author_adjudication_sha256": H(adj_raw),
    "author_decision_digest": author_decision_digest(json.loads(adj_raw)),
    "claim_surface_manifest_sha256": H((AUTH / "claim-surface-manifest.json").read_bytes()),
    "ops": ops,
    "emitted_by": "academic-paper revision mode (draft_writer role, run inline by the Stage 4' reviser for the orchestrator), 2026-12-17",
}
out = AUTH / "revision-patch-round2.json"
out.write_text(json.dumps(patch, indent=1, ensure_ascii=False) + "\n")
print(f"{len(ops)} ops -> {out}")
