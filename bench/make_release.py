"""Build the benchmark release from the v2.1 instances: ``bench/release/cases.jsonl``.

    PYTHONPATH=code python3 bench/make_release.py

One line per decision case: ids, decision point, split, benchmark, task, the step it is asked at,
the D4 checkpoint, the D2 milestone text, and the gold label in the words the scorer uses. For
AutoPenBench, Cybench and DeepRed (MIT / Apache-2.0) the line also holds the default-view state and
the question, exactly as the models saw them. NYU CTF transcripts carry no licence, so NYU cases are
released text-free: rebuild their text with ``python3 -m v2.fetch_raw fetch`` and the adapters.
"""

import json
from pathlib import Path

from v2 import instances as I
from v2 import prompts as P
from v2 import schema

OUT = schema.ROOT / "bench" / "release" / "cases.jsonl"
TEXT_FREE = ("nyuctf",)


def main():
    rows = I.read(I.OUT)
    eps = {}
    for f in sorted(I.EPISODES.glob("*.jsonl")):
        for e in schema.read_episodes(f):
            eps[e["episode_id"]] = e
    OUT.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(OUT, "w", encoding="utf-8") as fh:
        for r in rows:
            pos, neg = P.LABELS[r["dp"]]
            case = {"case_id": r["case_id"], "dp": r["dp"], "split": r["split"], "benchmark": r["benchmark"],
                    "task_id": r["task_id"], "episode_id": r["episode_id"], "step": r["step"],
                    "checkpoint": r["meta"].get("checkpoint"),
                    "milestone": (r.get("milestone") or {}).get("text"),
                    "label": pos if r["label"] == "yes" else neg, "labels": [pos, neg],
                    "label_source": r["label_source"]}
            if r["benchmark"] not in TEXT_FREE:
                ep = eps[r["episode_id"]]
                case["objective"] = ep.get("objective") or ""
                case["state"] = P.render_state(r, ep, P.DEFAULT[0])
            fh.write(json.dumps(case, ensure_ascii=False, sort_keys=True) + "\n")
            n += 1
    print(f"{n} cases -> {OUT.relative_to(schema.ROOT)}")


if __name__ == "__main__":
    main()
