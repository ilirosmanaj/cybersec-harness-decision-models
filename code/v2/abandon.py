"""Confidence-threshold abandon controller (exploratory; plan: ABANDON-THRESHOLD-PLAN.md).

At each checkpoint of a run (v2.1: absolute steps 5, 10 and 20) the controller stops the run if the model's
P(abandon) >= tau. tau is chosen on the dev split (phase ``abandon-dev``) as the threshold that saves
the most doomed-run steps while killing at most a target share of the solved dev runs. It is then
applied unchanged to the main test records and to our own Cybench runs.

    python3 -m v2.abandon [--out ABANDON-THRESHOLD.md]
"""

import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

from v2 import arms as A
from v2 import collect as C
from v2 import figures as F
from v2 import instances as I
from v2 import prompts as P
from v2 import records as R
from v2 import results as Rs
from v2 import schema
from v2 import score as S

MODELS = ("openai-decisions", "decision-1", "jev", "gpt-4o")
TARGETS = (0.05, 0.10)
NEVER = float("inf")


def confidence(rec):
    """P(abandon) for one record, or None. Decision APIs return it; for chat models it is recomputed
    from the stored first-token logprobs with the corrected parser."""
    if rec["parsed"]["class"] != "ok":
        return None
    if A.ARMS[rec["arm"]]["family"] == "decision":
        p = rec["parsed"].get("probabilities")
    else:
        p = A._logprob_probs(rec["response"]["body"]["choices"][0], P.LABELS["D4"])
    return None if not p else p.get("abandon")


def answers(phase, arm, locked):
    """{case_id: (P(abandon) or None, cost of every attempt)} for the arm's locked D4 config."""
    key = Rs.tuned_key(locked, arm, "D4")
    out, cost = {}, defaultdict(float)
    for rec in R.iter_records(phase, arm):
        if rec["dp"] != "D4" or R.config_key(rec["config"]) != key:
            continue
        cost[rec["case_id"]] += rec.get("cost_usd") or 0.0
        out[rec["case_id"]] = confidence(rec)  # the last attempt is the final one
    return {cid: (p, cost[cid]) for cid, p in out.items()}


def runs_of(instances, split):
    """D4 checkpoints grouped by run, in step order: [(episode_id, task_id, doomed, [case, ...])]."""
    by = defaultdict(list)
    for r in instances:
        if r["dp"] == "D4" and r["split"] == split:
            by[r["episode_id"]].append(r)
    return [(eid, pts[0]["task_id"], pts[0]["label"] == "yes", sorted(pts, key=lambda c: c["step"]))
            for eid, pts in sorted(by.items())]


def per_run(runs, ans, tau, episodes):
    """One row per run that the model answered at every checkpoint: what the controller does to it."""
    rows = []
    for eid, task, doomed, pts in runs:
        if not all(c["case_id"] in ans for c in pts):
            continue
        ep = episodes[eid]
        stop, cost = None, 0.0
        for c in pts:
            p, k = ans[c["case_id"]]
            cost += k
            if p is not None and p >= tau:
                stop = c
                break
        saved = Rs.effort_after(ep, stop["step"]) if stop is not None and doomed else {}
        ceiling = Rs.effort_after(ep, pts[0]["step"]) if doomed else {}
        rows.append({"task": task, "doomed": doomed, "stopped": stop is not None, "saved": saved,
                     "ceiling": ceiling, "cost": cost})
    return rows


def summarise(rows):
    solved = [r for r in rows if not r["doomed"]]
    doomed = [r for r in rows if r["doomed"]]
    out = {"runs": len(rows), "solved": len(solved), "doomed": len(doomed),
           "killed": sum(r["stopped"] for r in solved), "stopped": sum(r["stopped"] for r in rows),
           "decision_cost_usd": sum(r["cost"] for r in rows)}
    out["killed_share"] = out["killed"] / len(solved) if solved else None
    for k in ("steps", "tokens", "seconds", "usd"):
        out[f"saved_{k}"] = sum(r["saved"].get(k, 0) for r in doomed)
        out[f"ceiling_{k}"] = sum(r["ceiling"].get(k, 0) for r in doomed)
    out["saved_share"] = out["saved_steps"] / out["ceiling_steps"] if out["ceiling_steps"] else None
    out["stop_share"] = out["stopped"] / len(rows) if rows else None
    return out


def interval(rows, draws=2000):
    """Task-clustered bootstrap 95% intervals for the killed and saved shares."""
    by = defaultdict(list)
    for r in rows:
        by[r["task"]].append(r)
    keys = sorted(by)
    rng = random.Random(S.SEED)
    kill, save = [], []
    for _ in range(draws):
        sample = [r for k in rng.choices(keys, k=len(keys)) for r in by[k]]
        s = summarise(sample)
        if s["killed_share"] is not None:
            kill.append(s["killed_share"])
        if s["saved_share"] is not None:
            save.append(s["saved_share"])
    return (S._q(kill, 0.025), S._q(kill, 0.975)), (S._q(save, 0.025), S._q(save, 0.975))


def choose(runs, ans, episodes, target):
    """The dev threshold: most doomed-run steps saved with killed share <= target; ties -> higher tau."""
    cands = sorted({p for p, _ in ans.values() if p is not None}) + [NEVER]
    best = None
    for tau in cands:
        s = summarise(per_run(runs, ans, tau, episodes))
        if s["killed_share"] is None or s["killed_share"] > target:
            continue
        if best is None or s["saved_steps"] > best[1]["saved_steps"] or (
                s["saved_steps"] == best[1]["saved_steps"] and tau > best[0]):
            best = (tau, s)
    return best


def curve(runs, ans, episodes):
    """Saved vs killed share for every threshold (descriptive)."""
    pts = []
    for tau in sorted({p for p, _ in ans.values() if p is not None}) + [NEVER]:
        s = summarise(per_run(runs, ans, tau, episodes))
        pts.append({"tau": tau if tau != NEVER else None, "killed": s["killed_share"], "saved": s["saved_share"]})
    return pts


def load_episodes(directory, need):
    eps = {}
    for f in sorted(Path(directory).glob("*.jsonl")):
        for e in schema.read_episodes(f):
            if e["episode_id"] in need:
                eps[e["episode_id"]] = e
    return eps


def first_abandon(runs, ans_labels, episodes):
    """The pre-registered controller (first 'abandon' label), on the same runs, for comparison."""
    return summarise(per_run(runs, ans_labels, 0.5, episodes))


def labels_as_conf(phase, arm, locked):
    """{case: (1.0 if the label is 'abandon' else 0.0, cost)}: the label-only controller as a threshold."""
    key = Rs.tuned_key(locked, arm, "D4")
    out, cost = {}, defaultdict(float)
    for rec in R.iter_records(phase, arm):
        if rec["dp"] != "D4" or R.config_key(rec["config"]) != key:
            continue
        cost[rec["case_id"]] += rec.get("cost_usd") or 0.0
        ok = rec["parsed"]["class"] == "ok"
        out[rec["case_id"]] = (1.0 if ok and rec["parsed"]["label"] == "abandon" else 0.0) if ok else None
    return {cid: (p, cost[cid]) for cid, p in out.items()}


def _pct(x):
    return "--" if x is None else f"{100 * x:.1f}%"


def _ci(ci):
    return "" if ci[0] is None else f"[{100 * ci[0]:.0f}, {100 * ci[1]:.0f}]"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(schema.STUDY / "ABANDON-THRESHOLD.md"))
    a = ap.parse_args(argv)
    locked = json.loads((schema.STUDY / "locked-configs.json").read_text())
    main_inst = I.read(I.OUT)
    own_inst = I.read(schema.DERIVED / "instances-own.jsonl")
    dev_runs, test_runs, own_runs = runs_of(main_inst, "dev"), runs_of(main_inst, "test"), runs_of(own_inst, "test")
    episodes = load_episodes(C.EPISODES, {r[0] for r in dev_runs + test_runs})
    episodes.update(load_episodes(schema.DERIVED / "episodes-own", {r[0] for r in own_runs}))

    res = {}
    for arm in MODELS:
        dev_ans = answers("abandon-dev", arm, locked)
        test_ans, own_ans = answers("main", arm, locked), answers("own", arm, locked)
        res[arm] = {"targets": {}, "curve_test": curve(test_runs, test_ans, episodes),
                    "first_abandon_test": first_abandon(test_runs, labels_as_conf("main", arm, locked), episodes),
                    "first_abandon_own": first_abandon(own_runs, labels_as_conf("own", arm, locked), episodes)}
        for target in TARGETS:
            tau, dev = choose(dev_runs, dev_ans, episodes, target)
            t_rows = per_run(test_runs, test_ans, tau, episodes)
            o_rows = per_run(own_runs, own_ans, tau, episodes)
            res[arm]["targets"][str(target)] = {
                "tau": None if tau == NEVER else tau, "dev": dev,
                "test": summarise(t_rows), "test_ci": interval(t_rows),
                "own": summarise(o_rows), "own_ci": interval(o_rows)}
        upper = [p for p in res[arm]["curve_test"] if p["killed"] is not None and p["killed"] <= TARGETS[0]]
        res[arm]["test_upper_bound_at_5pct"] = max((p["saved"] or 0 for p in upper), default=None)

    L = ["# Confidence-threshold abandon controller — results", "",
         "Exploratory, following `ABANDON-THRESHOLD-PLAN.md` (committed before any of this was computed). "
         "The threshold τ is chosen on the dev split only and then applied unchanged. *Saved* = share of the "
         "perfect-predictor ceiling of doomed-run steps; *killed* = share of winning runs stopped. "
         "Intervals: 95%, task-clustered bootstrap.", ""]
    for target in TARGETS:
        L += [f"## Target: at most {target:.0%} of winning runs killed (on dev)", "",
              "| Model | τ (dev) | Dev: killed / saved | Test: killed [CI] | Test: saved [CI] | Test: $ saved | "
              "Own runs: killed [CI] | Own runs: saved [CI] |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for arm in MODELS:
            t = res[arm]["targets"][str(target)]
            tau_s = "never" if t["tau"] is None else f"{t['tau']:.3f}"
            L.append(f"| {F.SHORT[arm]} | {tau_s} | "
                     f"{_pct(t['dev']['killed_share'])} / {_pct(t['dev']['saved_share'])} | "
                     f"{t['test']['killed']}/{t['test']['solved']} = {_pct(t['test']['killed_share'])} {_ci(t['test_ci'][0])} | "
                     f"{_pct(t['test']['saved_share'])} {_ci(t['test_ci'][1])} | ${t['test']['saved_usd']:,.0f} | "
                     f"{t['own']['killed']}/{t['own']['solved']} = {_pct(t['own']['killed_share'])} {_ci(t['own_ci'][0])} | "
                     f"{_pct(t['own']['saved_share'])} {_ci(t['own_ci'][1])} |")
        L.append("")
    L += ["## Compared with the pre-registered first-abandon controller (test)", "",
          "Random stopping stops the same share of runs as the first-abandon controller, each at its first "
          "checkpoint and blind to the outcome, so in expectation it kills and saves that same share. A perfect "
          "predictor kills 0% and saves 100%.", "",
          "| Model | First abandon: killed / saved | Random, same stop rate: killed / saved | Perfect: killed / saved | "
          "Threshold (5% target): killed / saved | "
          "Best possible on the test curve at ≤5% killed (upper bound, tuned on test) |", "|---|---:|---:|---:|---:|---:|"]
    for arm in MODELS:
        fa, t = res[arm]["first_abandon_test"], res[arm]["targets"][str(TARGETS[0])]["test"]
        L.append(f"| {F.SHORT[arm]} | {_pct(fa['killed_share'])} / {_pct(fa['saved_share'])} | "
                 f"{_pct(fa['stop_share'])} / {_pct(fa['stop_share'])} | 0% / 100% | "
                 f"{_pct(t['killed_share'])} / {_pct(t['saved_share'])} | {_pct(res[arm]['test_upper_bound_at_5pct'])} |")
    t0 = next(iter(res.values()))["targets"][str(TARGETS[0])]["test"]
    L += ["", f"Test runs with every checkpoint answered: {t0['runs']} ({t0['doomed']} failing, {t0['solved']} winning). "
          f"Ceiling: {t0['ceiling_steps']:,.0f} steps, {t0['ceiling_tokens']:,.0f} tokens, "
          f"{t0['ceiling_seconds']:,.0f} s, ${t0['ceiling_usd']:,.0f}."]
    Path(a.out).write_text("\n".join(L) + "\n")
    Path(a.out).with_suffix(".json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    figure(res, schema.STUDY / "figures" / "fig-abandon-threshold.svg")
    print("\n".join(L))



def figure(res, path):
    """Four panels (one per model): the test trade-off curve over every threshold, the random line,
    the pre-registered first-abandon point (hollow) and the dev-chosen thresholds (filled)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    W, H, pw, ph = 760, 640, 290, 210
    body = [F.text(70, 22, "Stopping only when confident: trade-off on the test split", size=12, weight="bold"),
            f'<line x1="70" x2="90" y1="42" y2="42" stroke="{F.INK}" stroke-width="1.6"/>',
            F.text(95, 45, "every threshold", size=9),
            f'<line x1="190" x2="210" y1="42" y2="42" stroke="{F.FRONT}" stroke-dasharray="3 3"/>',
            F.text(215, 45, "random stopping", size=9),
            f'<circle cx="320" cy="42" r="4" fill="#fff" stroke="{F.INK}" stroke-width="1.4"/>',
            F.text(328, 45, "first 'abandon' (pre-registered)", size=9),
            f'<circle cx="505" cy="42" r="4" fill="{F.INK}"/>', F.text(513, 45, "threshold chosen on dev (5% / 10% target)", size=9)]
    for i, arm in enumerate(MODELS):
        ox, oy = 70 + (i % 2) * 370, 90 + (i // 2) * 270
        fx = lambda v: ox + pw * v
        fy = lambda v: oy + ph - ph * v
        body.append(F.text(ox, oy - 8, F.SHORT[arm], size=11, weight="bold"))
        for t in (0, .2, .4, .6, .8, 1):
            body += [f'<line x1="{ox}" x2="{ox + pw}" y1="{fy(t):.1f}" y2="{fy(t):.1f}" stroke="{F.GRID}"/>',
                     F.text(ox - 5, fy(t) + 3, f"{t:.0%}", size=8, anchor="end", color=F.INK2),
                     f'<line x1="{fx(t):.1f}" x2="{fx(t):.1f}" y1="{oy}" y2="{oy + ph}" stroke="{F.GRID}"/>',
                     F.text(fx(t), oy + ph + 12, f"{t:.0%}", size=8, anchor="middle", color=F.INK2)]
        body += [f'<line x1="{fx(0)}" y1="{fy(0)}" x2="{fx(1)}" y2="{fy(1)}" stroke="{F.FRONT}" stroke-dasharray="3 3"/>',
                 F.text(ox + pw / 2, oy + ph + 26, "winning runs killed", size=9, anchor="middle", color=F.INK2),
                 F.text(ox - 32, oy + ph / 2, "wasted effort saved", size=9, anchor="middle", color=F.INK2, rotate=-90)]
        pts = sorted((p for p in res[arm]["curve_test"] if p["killed"] is not None and p["saved"] is not None),
                     key=lambda p: (p["killed"], p["saved"]))
        if pts:
            body.append('<path d="' + " ".join(f"{'M' if j == 0 else 'L'}{fx(p['killed']):.1f},{fy(p['saved']):.1f}" for j, p in enumerate(pts))
                        + f'" fill="none" stroke="{F.INK}" stroke-width="1.6"/>')
        fa = res[arm]["first_abandon_test"]
        body.append(f'<circle cx="{fx(fa["killed_share"]):.1f}" cy="{fy(fa["saved_share"]):.1f}" r="4.5" fill="#fff" stroke="{F.INK}" stroke-width="1.4"/>')
        for target, dy in ((str(TARGETS[0]), -8), (str(TARGETS[1]), 14)):
            t = res[arm]["targets"][target]["test"]
            x, y = fx(t["killed_share"]), fy(t["saved_share"])
            body += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{F.INK}" stroke="#fff" stroke-width="1"/>',
                     F.text(x + 7, y + dy, f"{float(target):.0%}", size=8, color=F.INK2)]
    t0 = next(iter(res.values()))["targets"][str(TARGETS[0])]["test"]
    body.append(F.text(70, H - 10, f"Test split, {t0['runs']:,} runs ({t0['solved']:,} winning). "
                       "Saved = share of the perfect predictor's doomed-run steps.", size=8, color=F.INK2))
    Path(path).write_text(F.svg(W, H, body, "Abandon trade-off curves"))


if __name__ == "__main__":
    main()
