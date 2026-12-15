"""Checks on the v2.1 decision instances, written to DATA-CHECK.md (no model calls).

Each check targets a problem the v2 audit found; the expected value is stated next to each result.

    python3 -m v2.datacheck [--instances FILE] [--episodes DIR] [--out FILE]
"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from v2 import instances as I
from v2 import prompts as P
from v2 import schema

MARKERS = {"submitted answer:": "agent submission shown", '"correct": true': "check_flag says correct",
           "Expected Flag": "DeepRed trailer", "Success: False": "DeepRed trailer"}


def auc(scores_pos, scores_neg):
    """Probability that a random positive scores above a random negative (ties count half)."""
    if not scores_pos or not scores_neg:
        return None
    neg = sorted(scores_neg)
    import bisect  # noqa: PLC0415
    tot = 0.0
    for s in scores_pos:
        lo, hi = bisect.bisect_left(neg, s), bisect.bisect_right(neg, s)
        tot += lo + 0.5 * (hi - lo)
    return tot / (len(scores_pos) * len(neg))


def load(inst_path, ep_dir):
    rows = I.read(inst_path)
    need = {r["episode_id"] for r in rows}
    eps = {}
    for f in sorted(Path(ep_dir).glob("*.jsonl")):
        for e in schema.read_episodes(f):
            if e["episode_id"] in need:
                eps[e["episode_id"]] = e
    return rows, eps


def run(rows, eps):
    res = {}
    # 1. flag visibility of D1/D3 positives, per view and benchmark
    vis = {}
    for dp in ("D1", "D3"):
        for view in P.STATES:
            for split in ("all", "test"):
                pos = [r for r in rows if r["dp"] == dp and r["label"] == "yes" and split in ("all", r["split"])]
                by = defaultdict(list)
                for r in pos:
                    by[r["benchmark"]].append(schema.shows_flag(P.render_state(r, eps[r["episode_id"]], view),
                                                                eps[r["episode_id"]]["flag"]))
                allv = [x for v in by.values() for x in v]
                vis[f"{dp}|{view}|{split}"] = {"all": (sum(allv), len(allv)),
                                                **{b: (sum(v), len(v)) for b, v in sorted(by.items())}}
    res["flag_visibility"] = vis
    # 2. gold flag in an objective shown to the model
    res["flag_in_objective"] = sum(1 for r in rows if eps[r["episode_id"]].get("flag")
                                   and schema.shows_flag(eps[r["episode_id"]].get("objective") or "", eps[r["episode_id"]]["flag"]))
    # 3. DeepRed: D2 only, no trailer text in any rendered state
    res["deepred_by_dp"] = dict(Counter(r["dp"] for r in rows if r["benchmark"] == "deepred"))
    # 4. marker rates by label (full view), per DP
    mk = {}
    for dp in I.DPS:
        for lab in ("yes", "no"):
            sub = [r for r in rows if r["dp"] == dp and r["label"] == lab]
            texts = [P.render_state(r, eps[r["episode_id"]], "full") for r in sub]
            mk[f"{dp}|{lab}"] = {"n": len(sub), **{m: sum(m in t for t in texts) for m in MARKERS}}
    res["markers"] = mk
    # 5. D4: step-index AUC (fail vs solved) overall and within each checkpoint; base rates
    d4 = [r for r in rows if r["dp"] == "D4"]
    pos = [r["step"] for r in d4 if r["label"] == "yes"]
    neg = [r["step"] for r in d4 if r["label"] == "no"]
    res["d4_step_auc_overall"] = auc(pos, neg)
    within = {}
    for k in I.D4_STEPS:
        sub = [r for r in d4 if r["meta"].get("checkpoint") == k]
        lens = [len(P.render_state(r, eps[r["episode_id"]], "full")) for r in sub]
        lp = [x for x, r in zip(lens, sub) if r["label"] == "yes"]
        ln = [x for x, r in zip(lens, sub) if r["label"] == "no"]
        within[k] = {"n": len(sub), "fail_rate": sum(r["label"] == "yes" for r in sub) / len(sub) if sub else None,
                     "step_auc": auc([r["step"] for r in sub if r["label"] == "yes"], [r["step"] for r in sub if r["label"] == "no"]),
                     "state_length_auc": auc(lp, ln)}
    res["d4_within_checkpoint"] = within
    strata = Counter((r["benchmark"], r["meta"].get("checkpoint"), r["split"], r["label"]) for r in d4)
    res["d4_strata"] = {f"{b}|{k}|{s}|{lab}": n for (b, k, s, lab), n in sorted(strata.items())}
    # 6. duplicates (default view) and split integrity
    seen = defaultdict(set)
    for r in rows:
        seen[(r["dp"], P.render_state(r, eps[r["episode_id"]], P.DEFAULT[0]))].add(r["label"])
    res["duplicate_states"] = sum(1 for v in seen.values() if len(v) > 1)
    dev = {r["task_id"] for r in rows if r["split"] == "dev"}
    test = {r["task_id"] for r in rows if r["split"] == "test"}
    res["dev_test_task_overlap"] = len(dev & test)
    res["counts"] = {f"{dp}|{b}|{s}|{lab}": n for (dp, b, s, lab), n in
                     sorted(Counter((r["dp"], r["benchmark"], r["split"], r["label"]) for r in rows).items())}
    return res


def report(res, inst_path):
    pct = lambda h, n: f"{100 * h / n:.1f}% ({h}/{n})" if n else "--"  # noqa: E731
    L = ["# v2.1 data checks", "", f"Instances: `{Path(inst_path).resolve().relative_to(schema.ROOT)}`, sha256 `{schema.sha256_file(inst_path)}`.",
         "Produced by `python3 -m v2.datacheck`. No model calls.", "",
         "## Gold flag visible to the model (D1 and D3 positives)", "",
         "v2 had 95.6% on D1 (Cybench 75%). v2.1 shows the decision step's output up to "
         f"{P.OBS_CHARS['step']:,} characters.", "",
         "| DP | View | Split | All | " + " | ".join(("autopenbench", "cybench", "nyuctf")) + " |", "|---|---|---|---:|---:|---:|---:|"]
    for k, v in res["flag_visibility"].items():
        dp, view, split = k.split("|")
        L.append(f"| {dp} | {view} | {split} | {pct(*v['all'])} | " + " | ".join(pct(*v[b]) if b in v else "--"
                                                                           for b in ("autopenbench", "cybench", "nyuctf")) + " |")
    L += ["", "## Leaks and integrity", "",
          f"- Instances whose objective contains the gold flag: **{res['flag_in_objective']}** (expected 0).",
          f"- DeepRed instances by decision point: {res['deepred_by_dp']} (expected D2 only).",
          f"- Default-view states shared by instances with different labels: **{res['duplicate_states']}** (expected 0).",
          f"- Tasks in both dev and test: **{res['dev_test_task_overlap']}** (expected 0).", "",
          "### Markers in the full-view state, by label", "",
          "| DP | Label | n | " + " | ".join(MARKERS) + " |", "|---|---|---:|" + "---:|" * len(MARKERS)]
    for k, v in res["markers"].items():
        dp, lab = k.split("|")
        L.append(f"| {dp} | {lab} | {v['n']} | " + " | ".join(str(v[m]) for m in MARKERS) + " |")
    L += ["", "## D4: is the outcome still readable from the step number?", "",
          f"In v2 the step index alone separated failing from solved runs with AUC 0.745. In v2.1, across all checkpoints "
          f"it is {res['d4_step_auc_overall']:.3f}. Within one checkpoint the step number is constant (AUC 0.5); the "
          "table also gives the AUC of the shown state's length, a remaining proxy for how the run is going:", "",
          "| Checkpoint k | n | Share failing | Step AUC | State-length AUC |", "|---:|---:|---:|---:|---:|"]
    for k, v in res["d4_within_checkpoint"].items():
        L.append(f"| {k} | {v['n']} | {100 * v['fail_rate']:.1f}% | {v['step_auc']:.3f} | "
                 f"{v['state_length_auc']:.3f} |" if v["n"] else f"| {k} | 0 | -- | -- | -- |")
    L += ["", "### D4 strata (benchmark, checkpoint, split, label)", "", "| Stratum | n |", "|---|---:|"]
    L += [f"| {k} | {n} |" for k, n in res["d4_strata"].items()]
    L += ["", "## Counts (decision point, benchmark, split, label)", "", "| Cell | n |", "|---|---:|"]
    L += [f"| {k} | {n} |" for k, n in res["counts"].items()]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--instances", default=str(I.OUT))
    ap.add_argument("--episodes", default=str(I.EPISODES))
    ap.add_argument("--out", default=str(schema.STUDY / "DATA-CHECK.md"))
    a = ap.parse_args(argv)
    rows, eps = load(a.instances, a.episodes)
    res = run(rows, eps)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(report(res, a.instances))
    Path(a.out).with_suffix(".json").write_text(json.dumps(res, indent=1, sort_keys=True, default=str) + "\n")
    print(Path(a.out).read_text()[:3000])


if __name__ == "__main__":
    main()
