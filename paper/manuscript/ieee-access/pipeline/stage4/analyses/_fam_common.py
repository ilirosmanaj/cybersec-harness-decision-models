"""Shared loader for the Stage 4 family analyses (fork A). Imports the study's own code (code/v2)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "code"))

from v2 import compare as K  # noqa: E402,F401
from v2 import instances as I  # noqa: E402
from v2 import prompts as P  # noqa: E402,F401
from v2 import records as R  # noqa: E402,F401
from v2 import results21 as X  # noqa: E402
from v2 import schema  # noqa: E402

NOTE = "exploratory, post hoc, written 2026-12-17 in response to review; no registered verdict changes"
OUT = Path(__file__).resolve().parent


def load():
    inst = I.read(I.OUT)
    test = [r for r in inst if r["split"] == "test"]
    by_case = {r["case_id"]: r for r in test}
    scored = X.scored_strata(test)
    finals, cost, asked = X.load_phase(["main"], by_case)
    locked = json.loads((schema.STUDY / "locked-configs.json").read_text())
    res = json.loads((schema.STUDY / "results.json").read_text())
    return {"by_case": by_case, "scored": scored, "finals": finals, "asked": asked, "locked": locked, "res": res}


def cases_of(d, a, b, dp):
    return [d["by_case"][c] for c in sorted(d["asked"][a] & d["asked"][b]) if d["by_case"][c]["dp"] == dp]


def fin(d, a, dp):
    return d["finals"][(a, X.locked_key(d["locked"], a, dp))]


def dump(name, obj, md):
    (OUT / f"{name}.json").write_text(json.dumps(obj, indent=1, sort_keys=True, default=str) + "\n")
    (OUT / f"{name}.md").write_text(md + "\n")
