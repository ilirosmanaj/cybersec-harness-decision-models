"""Stage 4' : build the continuous revision-evidence-bundle/1.0 (round 1 + round 2) and validate it.

Root is the pipeline/ folder, so round 1 points into stage4/authority/ and round 2 into stage4r/authority/
(plus the round-1 output stage4/authority/draft.rev1.md, which is round 2's base). Run with the ARS venv python.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ARS = Path("/Users/ilirosmanaj/.claude-j/plugins/cache/academic-research-skills/academic-research-skills/3.24.6")


def art(rel):
    return {"path": rel, "sha256": hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()}


r1 = json.loads((ROOT / "stage4/authority/revision-evidence-bundle.json").read_text())
pre = lambda a: {k: (art("stage4/authority/" + v["path"]) if isinstance(v, dict) and "path" in v else v) for k, v in a.items()}  # noqa: E731
round1 = pre(r1["rounds"][0])
chain = pre(r1["chain_start"])
round2 = {
    "kind": "review_roadmap",
    "revision_round": 2,
    "pre_round_draft": art("stage4/authority/draft.rev1.md"),
    "pre_round_block_manifest": art("stage4r/authority/draft.rev1.block-manifest.json"),
    "revision_roadmap": art("stage4r/authority/revision-roadmap.r2.json"),
    "claim_surface_manifest": art("stage4r/authority/claim-surface-manifest.json"),
    "author_adjudication": art("stage4r/authority/author-adjudication.json"),
    "revision_patch": art("stage4r/authority/revision-patch-round2.json"),
    "apply_report": art("stage4r/authority/draft.rev2.md.apply-report.json"),
    "post_round_draft": art("stage4r/authority/draft.rev2.md"),
}
assert round1["post_round_draft"]["sha256"] == round2["pre_round_draft"]["sha256"]
bundle = {"schema_version": "revision-evidence-bundle/1.0", "chain_start": chain, "rounds": [round1, round2],
          "final_draft": art("stage4r/authority/draft.rev2.md")}
out = HERE / "authority/revision-evidence-bundle.json"
out.write_text(json.dumps(bundle, indent=1) + "\n")
res = subprocess.run([sys.executable, str(ARS / "scripts/revision_roadmap.py"), "validate-bundle", "--root", str(ROOT), str(out)],
                     capture_output=True, text=True)
(HERE / "authority/validate-bundle.txt").write_text(res.stdout + res.stderr + f"exit {res.returncode}\n")
print(res.stdout + res.stderr, "exit", res.returncode)
sys.exit(res.returncode)
