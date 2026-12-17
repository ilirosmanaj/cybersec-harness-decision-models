"""Abandonment controller: registered dollar/second outputs and an exploratory net-benefit view (REV-40, REV-45).

Part 1 (registered outputs, surfaced only): the pre-registered first-"abandon" controller's seconds and
dollars saved on failing runs, winning runs killed, and the cost of the decision calls, as computed by
code/v2/abandon.py into paper/experiments/v2.1/ABANDON-THRESHOLD.json (`first_abandon_test`). Seconds
and dollars exist only where the source runs release them (dollars: NYU CTF Bench; seconds: Cybench,
NYU and DeepRed), as the pre-registration states.

Part 2 (exploratory, post hoc, written 2026-12-17 in response to review, REV-45; not registered): for
each controller on the 883 test runs answered at every checkpoint, the agent steps saved on every
stopped run (failing and winning) and the winning runs killed. With V the value of a win in agent
steps, net(V) = steps saved - V x winners killed; break-even V* = steps saved / winners killed (the
controller has positive net benefit only for V < V*). Random stopping at the same stop rate stops each
run at its first checkpoint with probability equal to the stop share (as in abandon.py), so in
expectation net_random(V) = stop_share x (steps after the first checkpoint, all runs) - V x stop_share
x winning runs. We report the V range in which the controller beats random stopping.
Reuses code/v2/abandon.py; reads stored records only.

    cd code && python3 ../paper/manuscript/ieee-access/pipeline/stage4/analyses/controller.py
"""

import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "code"))
from v2 import abandon as AB  # noqa: E402
from v2 import collect as C  # noqa: E402
from v2 import instances as I  # noqa: E402
from v2 import results as Rs  # noqa: E402
from v2 import schema  # noqa: E402

OUT = Path(__file__).resolve().parent
REG = json.loads((schema.STUDY / "ABANDON-THRESHOLD.json").read_text())


def stops(runs, ans, tau, episodes):
    """Per run answered at every checkpoint: (doomed, steps after the stop or None, steps after first ckpt)."""
    rows = []
    for eid, task, doomed, pts in runs:
        if not all(c["case_id"] in ans for c in pts):
            continue
        ep = episodes[eid]
        stop = None
        for c in pts:
            p, _ = ans[c["case_id"]]
            if p is not None and p >= tau:
                stop = c
                break
        after = Rs.effort_after(ep, stop["step"])["steps"] if stop is not None else None
        rows.append({"doomed": doomed, "after": after, "first": Rs.effort_after(ep, pts[0]["step"])["steps"],
                     "total": len(ep["steps"])})
    return rows


def net_view(rows):
    win = [r for r in rows if not r["doomed"]]
    stopped = [r for r in rows if r["after"] is not None]
    killed = sum(1 for r in win if r["after"] is not None)
    saved_all = sum(r["after"] for r in stopped)
    saved_doomed = sum(r["after"] for r in stopped if r["doomed"])
    stop_share = len(stopped) / len(rows)
    first_all = sum(r["first"] for r in rows)
    rnd_saved, rnd_killed = stop_share * first_all, stop_share * len(win)
    o = {"runs": len(rows), "winning": len(win), "killed": killed, "stopped": len(stopped),
         "stop_share": stop_share, "steps_saved_all_stopped": saved_all, "steps_saved_doomed": saved_doomed,
         "steps_lost_on_killed_winners": saved_all - saved_doomed,
         "break_even_V_steps": saved_all / killed if killed else None,
         "random_expected_steps_saved": rnd_saved, "random_expected_killed": rnd_killed,
         "random_break_even_V_steps": rnd_saved / rnd_killed if rnd_killed else None}
    # controller beats random iff saved_all - V*killed > rnd_saved - V*rnd_killed
    dk = killed - rnd_killed
    ds = saved_all - rnd_saved
    if abs(dk) < 1e-12:
        o["beats_random"] = "all V" if ds > 0 else "no V"
    elif dk < 0:  # kills fewer winners than random: better for V > (rnd_saved - saved)/(rnd_killed - killed)
        o["beats_random"] = {"V_greater_than": -ds / -dk if ds < 0 else 0.0}
    else:
        o["beats_random"] = {"V_less_than": ds / dk} if ds > 0 else "no V"
    return o


def main():
    locked = json.loads((schema.STUDY / "locked-configs.json").read_text())
    inst = I.read(I.OUT)
    test_runs = AB.runs_of(inst, "test")
    episodes = AB.load_episodes(C.EPISODES, {r[0] for r in test_runs})
    mean_steps = statistics.mean(len(episodes[r[0]]["steps"]) for r in test_runs)
    win_steps = statistics.mean(len(episodes[r[0]]["steps"]) for r in test_runs if not r[2])
    res = {"note": "Part registered (ABANDON-THRESHOLD.json first_abandon_test); part exploratory post hoc 2026-12-17 (REV-45).",
           "registered": {}, "net_benefit": {}, "mean_steps_per_test_run": mean_steps,
           "mean_steps_per_winning_test_run": win_steps}
    for arm in AB.MODELS:
        fa = REG[arm]["first_abandon_test"]
        res["registered"][arm] = {k: fa[k] for k in ("runs", "solved", "doomed", "killed", "killed_share",
                                                     "saved_steps", "ceiling_steps", "saved_seconds", "ceiling_seconds",
                                                     "saved_usd", "ceiling_usd", "decision_cost_usd", "saved_share", "stop_share")}
        lab = AB.labels_as_conf("main", arm, locked)
        conf = AB.answers("main", arm, locked)
        tau = REG[arm]["targets"]["0.05"]["tau"]
        tau = AB.NEVER if tau is None else tau
        for name, ans, t in (("first_abandon", lab, 0.5), ("threshold_5pct", conf, tau)):
            v = net_view(stops(test_runs, ans, t, episodes))
            ref = fa if name == "first_abandon" else REG[arm]["targets"]["0.05"]["test"]
            v["check_matches_registered_file"] = (v["killed"] == ref["killed"] and v["steps_saved_doomed"] == ref["saved_steps"]
                                                  and v["runs"] == ref["runs"])
            res["net_benefit"][f"{arm}|{name}"] = v
    (OUT / "controller.json").write_text(json.dumps(res, indent=1) + "\n")

    L = ["# Abandonment controller: registered outputs and net-benefit view", "",
         "## Registered outputs (pre-registered first-\"abandon\" controller, test, 883 runs)", "",
         "Source: `paper/experiments/v2.1/ABANDON-THRESHOLD.json`, key `<model>.first_abandon_test` (computed by "
         "`code/v2/abandon.py`). Dollars only where runs release them (NYU CTF Bench); seconds where released "
         "(Cybench, NYU, DeepRed). Ceiling = a perfect predictor stopping every failing run at its first checkpoint.", "",
         "| Model | Winners killed | Steps saved (failing runs) | Seconds saved / ceiling | Dollars saved / ceiling | Decision-call cost |",
         "|---|---:|---:|---:|---:|---:|"]
    for arm, r in res["registered"].items():
        L.append(f"| {arm} | {r['killed']}/{r['solved']} ({100 * r['killed_share']:.1f}%) | {r['saved_steps']:,} / {r['ceiling_steps']:,} | "
                 f"{r['saved_seconds']:,.0f} / {r['ceiling_seconds']:,.0f} | ${r['saved_usd']:,.2f} / ${r['ceiling_usd']:,.2f} | "
                 f"${r['decision_cost_usd']:.4f} |")
    L += ["", "## Net benefit (exploratory, post hoc, 2026-12-17, REV-45; not registered)", "",
          f"V = value of one win in agent steps. Mean steps per test run {mean_steps:.1f}; per winning run {win_steps:.1f}. "
          "Steps saved count every stopped run (a killed winner's remaining steps included). The controller has "
          "positive net benefit only for V below the break-even V*.", "",
          "| Controller | Stopped | Winners killed | Steps saved (all stopped) | Break-even V* (steps) | Random, same rate: V* | Beats random when | Matches registered file |",
          "|---|---:|---:|---:|---:|---:|---|---|"]
    for k, v in res["net_benefit"].items():
        be = "--" if v["break_even_V_steps"] is None else f"{v['break_even_V_steps']:.0f}"
        rb = "--" if v["random_break_even_V_steps"] is None else f"{v['random_break_even_V_steps']:.0f}"
        br = v["beats_random"] if isinstance(v["beats_random"], str) else (
            (("all V ≥ 0" if v['beats_random']['V_greater_than'] == 0 else f"V > {v['beats_random']['V_greater_than']:.0f}") if "V_greater_than" in v["beats_random"]
            else f"V < {v['beats_random']['V_less_than']:.0f}"))
        L.append(f"| {k} | {v['stopped']} | {v['killed']}/{v['winning']} | {v['steps_saved_all_stopped']:,} | {be} | {rb} | {br} | "
                 f"{'yes' if v['check_matches_registered_file'] else 'NO'} |")
    L.append("")
    (OUT / "controller.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
