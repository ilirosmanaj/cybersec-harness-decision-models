"""Shared loaders for the Stage 4 exploratory analyses (post hoc, written 2026-12-17 in response to
review; not registered, never used for a verdict). Everything is read from the study's stored
records, instance file and episodes through the study's own code (code/v2); nothing in the study
folder is written.

Run any analysis from the repository root, e.g.

    python3 paper/manuscript/ieee-access/pipeline/stage4/analyses/sampling.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "code"))

from v2 import arms as A  # noqa: E402
from v2 import instances as I  # noqa: E402
from v2 import prompts as P  # noqa: E402
from v2 import results21 as X  # noqa: E402
from v2 import schema  # noqa: E402

OUT = Path(__file__).resolve().parent
STUDY = schema.STUDY
_TABLE = set(json.loads((schema.STUDY / "results.json").read_text())["table"])
DMS = [a for a in X.DMS if a in _TABLE]    # the 16 models of the study (ARMS also lists unused arms)
LLMS = [a for a in X.LLMS if a in _TABLE]
DPS = I.DPS
NOTE = ("Exploratory, post hoc: written 2026-12-17 in response to the Stage 3 review. Not registered; "
        "no verdict uses it. Registered results are in paper/experiments/v2.1/RESULTS.md.")


def results():
    return json.loads((STUDY / "results.json").read_text())


def locked():
    return json.loads((STUDY / "locked-configs.json").read_text())


def test_instances():
    inst = I.read(I.OUT)
    return inst, [r for r in inst if r["split"] == "test"]


def load_main():
    """-> (test_cases, by_case, scored strata, finals, asked, locked) exactly as results21.analyse loads them."""
    _, test = test_instances()
    by_case = {r["case_id"]: r for r in test}
    scored = X.scored_strata(test)
    finals, _cost, asked = X.load_phase(["main"], by_case)
    return test, by_case, scored, finals, asked, locked()


def tuned(finals, lk, arm, dp):
    return finals[(arm, X.locked_key(lk, arm, dp))]


def iter_episodes(benchmarks=("autopenbench", "cybench", "deepred", "nyuctf")):
    """Stream episodes one at a time (the NYU file is large)."""
    for b in benchmarks:
        with open(I.EPISODES / f"{b}.jsonl", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    yield json.loads(line)


def episodes_for(ids):
    need = set(ids)
    return {e["episode_id"]: e for e in iter_episodes() if e["episode_id"] in need}


def ci(draws):
    return X.interval(draws)


def ba_ci(rows):
    """Registered BA and task-clustered 95% interval (2,000 resamples, seed 21031) on (task, stratum, truth, pred) rows."""
    if not rows:
        return {"ba": None, "ci": (None, None), "n": 0}
    return {"ba": X.ba(rows), "ci": X.interval(X.boot(rows, X.ba)), "n": len(rows),
            "tasks": len({r[0] for r in rows})}


def write(name, obj, md_lines):
    (OUT / f"{name}.json").write_text(json.dumps(obj, indent=1, sort_keys=True, default=str) + "\n")
    (OUT / f"{name}.md").write_text("\n".join(md_lines) + "\n")


def p(x, nd=1):
    return "--" if x is None else f"{100 * x:.{nd}f}"


def pci(c):
    return "" if not c or c[0] is None else f"[{p(c[0])}, {p(c[1])}]"


NAMES = {}
try:
    NAMES = {m["arm"]: m["model"] for m in json.loads((STUDY / "abstract-page/data/v21_models.json").read_text())}
except Exception:  # noqa: BLE001
    pass
