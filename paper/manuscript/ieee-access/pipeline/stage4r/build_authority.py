"""Stage 4' (round 2): build the rule-based author-choices input and the claim-surface manifest, then run
`revision_roadmap.py build-adjudication` and `validate-adjudication` (run with the ARS venv python).

Every decision follows the pre-recorded rule in authority/author-event-prerecorded-rule-r2.md; nothing here
is a live author choice.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUTH = HERE / "authority"
ARS = Path("/Users/ilirosmanaj/.claude-j/plugins/cache/academic-research-skills/academic-research-skills/3.24.6")
H = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731
EVENT = "AUTHOR-EVENT-PRERECORDED-TRIAGE-RULE-R2"
BASE = HERE.parent / "stage4" / "authority" / "draft.rev1.md"

roadmap_raw = (AUTH / "revision-roadmap.r2.json").read_bytes()
roadmap = json.loads(roadmap_raw)
WONT = {
    "REV-12-R2": "Needs the authors: department, postal address and code of both affiliations are known only to the "
                 "authors; the [VERIFY AFFILIATION] placeholders stay until they supply them.",
    "REV-13-R2": "Needs the authors: the archival DOI, the exact release tag and making the repository public are author "
                 "actions; the [VERIFY] placeholder stays until then.",
    "REV-14-R2": "Needs the authors: biographies and photographs come only from the authors; the reference list is "
                 "rendered from references.bib by IEEEtran when the LaTeX is built, so the placeholder comment stays.",
    "REV-15-R2": "Needs the authors: a manual (non-automated) IEEE Xplore and DBLP search must be run by a person; "
                 "automated access was refused, and the manuscript states that.",
    "REV-32-R2": "Needs new model calls: the no-transcript Cybench D2 probe requires new calls to every model, which the "
                 "pre-recorded rule excludes; the manuscript states that the probe was not run.",
}
NARROW = {"REV-34-R2": ["B0015", "B0036"]}  # B0001 (title heading) not authorised: no title change without the author

adj = []
for it in roadmap["items"]:
    iid = it["id"]
    if iid in WONT:
        adj.append({"item_id": iid, "author_event_id": EVENT, "author_triage": "wont_address",
                    "author_reason": WONT[iid], "authorized_targets": [], "claim_strength_authorizations": []})
        continue
    tg = [t for t in it["proposed_targets"] if iid not in NARROW or t["block_id"] in NARROW[iid]]
    adj.append({"item_id": iid, "author_event_id": EVENT, "author_triage": "will_address",
                "authorized_targets": tg, "claim_strength_authorizations": []})

choices = {
    "schema_version": "author-adjudication-input/1.0",
    "author_events": [{"event_id": EVENT, "source": "explicit_session_user_message", "actor_role": "author",
                       "input_sha256": H((AUTH / "author-event-prerecorded-rule-r2.md").read_bytes())}],
    "display_order": {"mode": "source_traceability", "item_ids": [i["id"] for i in roadmap["items"]],
                      "author_event_id": EVENT},
    "author_adjudications": adj,
    "collateral_authorizations": [],
}
(AUTH / "author-choices-input.json").write_text(json.dumps(choices, indent=1, ensure_ascii=False) + "\n")

claims = {"schema_version": "claim-surface-manifest/1.0", "revision_round": 2, "roadmap_sha256": H(roadmap_raw),
          "base_draft_sha256": H(BASE.read_bytes()), "claim_intent_sources": [], "surfaces": []}
(AUTH / "claim-surface-manifest.json").write_text(json.dumps(claims, indent=1) + "\n")

out = AUTH / "author-adjudication.json"
if out.exists():
    out.unlink()
common = [str(AUTH / "revision-roadmap.r2.json"), "--base", str(BASE), "--block-manifest", str(AUTH / "draft.rev1.block-manifest.json"),
          "--claim-surface", str(AUTH / "claim-surface-manifest.json"), "--artifact-root", str(AUTH)]
rr = [sys.executable, str(ARS / "scripts/revision_roadmap.py")]
subprocess.run(rr + ["build-adjudication"] + common + ["--author-choices", str(AUTH / "author-choices-input.json"), "--output", str(out)], check=True)
subprocess.run(rr + ["validate-adjudication"] + common[:5] + [str(out)] + common[5:], check=True)
