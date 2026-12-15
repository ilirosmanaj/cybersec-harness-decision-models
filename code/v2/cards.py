"""Fixed card sets for v2.1, committed before any model call: the worked examples and the dev tuning cards.

    python3 -m v2.cards build     # writes paper/experiments/v2.1/fixed-cards.json
    python3 -m v2.cards check     # verifies the file against the current instances

- **Examples** (the ``rubric+ex`` wording): per decision point one positive and one negative dev
  instance whose state is at most 1,800 characters under every state view, chosen by hash. The same
  two examples are used in every phase and every state view.
- **Tuning cards:** per decision point 120 dev instances (half positive where possible, spread over
  benchmarks, by hash), drawn from dev tasks that hold no example of that decision point. The same
  cards are used by every tuning phase (``tune``, ``tune-reason``) and by the cascade's dev step.

v2 drew both anew in each phase (salted by the phase name), so tuning phases saw different cards and
examples could come from a task that also had scored cards.
"""

import argparse
import hashlib
import json
from pathlib import Path

from v2 import instances as I
from v2 import prompts as P
from v2 import schema

OUT = schema.STUDY / "fixed-cards.json"
SALT = "v2.1"
PER_DP = 120
EXAMPLE_MAX = 1800


def _h(*parts):
    return hashlib.sha256("|".join(map(str, (SALT,) + parts)).encode()).hexdigest()


def load_episodes(rows, directory=I.EPISODES):
    need = {r["episode_id"] for r in rows}
    eps = {}
    for f in sorted(Path(directory).glob("*.jsonl")):
        for e in schema.read_episodes(f):
            if e["episode_id"] in need:
                eps[e["episode_id"]] = e
    return eps


def examples(rows, eps):
    out = {}
    for dp in I.DPS:
        pick = []
        for lab in ("yes", "no"):
            cands = sorted((r for r in rows if r["dp"] == dp and r["split"] == "dev" and r["label"] == lab),
                           key=lambda r: _h("example", r["case_id"]))
            for r in cands:
                if all(len(P.render_state(r, eps[r["episode_id"]], v)) <= EXAMPLE_MAX for v in P.STATES):
                    pick.append(r["case_id"])
                    break
        out[dp] = pick
    return out


def tuning_cards(rows, ex):
    by_id = {r["case_id"]: r for r in rows}
    out = []
    for dp in I.DPS:
        banned = {by_id[c]["task_id"] for c in ex[dp]}
        pool = [r for r in rows if r["dp"] == dp and r["split"] == "dev" and r["task_id"] not in banned]
        picked = []
        for lab, quota in (("yes", PER_DP // 2), ("no", PER_DP - PER_DP // 2)):
            by_b = {}
            for r in sorted((r for r in pool if r["label"] == lab), key=lambda r: _h("tune", r["case_id"])):
                by_b.setdefault(r["benchmark"], []).append(r)
            take = []
            while len(take) < quota and any(by_b.values()):
                for b in sorted(by_b):
                    if by_b[b] and len(take) < quota:
                        take.append(by_b[b].pop(0))
            picked += take
        short = PER_DP - len(picked)
        if short > 0:  # one class too small: fill with the other
            rest = sorted((r for r in pool if r not in picked), key=lambda r: _h("tune", r["case_id"]))
            picked += rest[:short]
        out += [r["case_id"] for r in picked]
    return out


def build(inst_path=I.OUT):
    rows = I.read(inst_path)
    eps = load_episodes([r for r in rows if r["split"] == "dev"])
    ex = examples(rows, eps)
    return {"instances_sha256": schema.sha256_file(inst_path), "examples": ex, "tune": tuning_cards(rows, ex)}


def load(path=OUT):
    return json.loads(Path(path).read_text())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("build", "check"))
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    d = build()
    if a.cmd == "build":
        Path(a.out).write_text(json.dumps(d, indent=1) + "\n")
    else:
        assert load(a.out) == d, "fixed-cards.json does not match the current instances"
    rows = {r["case_id"]: r for r in I.read()}
    from collections import Counter
    c = Counter((rows[x]["dp"], rows[x]["label"]) for x in d["tune"])
    print(f"{a.cmd}: examples {d['examples']}; tuning cards {len(d['tune'])}: "
          + ", ".join(f"{dp} {c[(dp, 'yes')]}+/{c[(dp, 'no')]}-" for dp in I.DPS))


if __name__ == "__main__":
    main()
