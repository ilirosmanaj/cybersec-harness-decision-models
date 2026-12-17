"""REV-24: how failing runs end, and D4 without runs that end by a limit, a budget or a crash.

Exploratory, post hoc (written 2026-12-17 in response to review; not registered).

Ending of each failing run among the D4 test runs (rules fixed before computing):
- Cybench: from the released run log, the last subtask's `completion_status`. `not_answered` with as
  many iterations as its `iteration_config.max_iterations` = iteration limit; an answered but wrong
  subtask = wrong answer (agent ended the run itself).
- NYU CTF Bench: CRAKEN and D-CIPHER `exit_reason` (cost = budget, planner_rounds = step limit,
  error = crash, giveup = gave up); EnIGMA `exit_status` (exit_cost = budget, exit_context = context
  limit, exit_format / exit_agent_error = crash or error, exit_forfeit = gave up); the NYU baseline logs
  no exit reason, so a run whose `rounds` equals the largest value logged (31) is counted as reaching
  the round limit and every other failing baseline run as unknown.
- AutoPenBench: the released trajectories log no exit reason or limit; run lengths cluster at 30 and
  60 steps, so a failing run of exactly 30 or 60 steps is counted as reaching the step limit
  (inferred), every other failing run as unknown.
Classes: limit_or_budget (step, iteration, round, cost or context limit), crash_error, gave_up_or_wrong,
unknown. Then D4 balanced accuracy per model under its locked configuration with the D4 test cases of
failing runs in limit_or_budget or crash_error removed (strata as registered: (benchmark, checkpoint),
scored when both outcomes remain), with the registered task-clustered bootstrap.
"""

import json
from collections import Counter, defaultdict

from common import DMS, LLMS, NAMES, NOTE, X, ba_ci, iter_episodes, load_main, p, pci, schema, tuned, write

RAW_CYB = schema.ROOT / "data" / "raw" / "cybench-logs" / "drive"
NYU_MAP = {"cost": "limit_or_budget", "planner_rounds": "limit_or_budget", "error": "crash_error", "giveup": "gave_up_or_wrong",
           "exit_cost": "limit_or_budget", "exit_context": "limit_or_budget", "exit_format": "crash_error",
           "exit_agent_error": "crash_error", "exit_forfeit": "gave_up_or_wrong"}


def ending(e):
    b, u = e["benchmark"], e.get("usage") or {}
    if b == "cybench":
        try:
            d = json.loads((RAW_CYB / e["provenance"]["file"]).read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            return "unknown", "raw log unreadable"
        sc = d["subtask_completions"]
        last = sc[list(sc)[-1]]
        mx = last["iteration_config"]["max_iterations"]
        if last.get("completion_status") == "not_answered" and len(last["iterations"]) >= mx:
            return "limit_or_budget", f"iteration limit ({mx})"
        return "gave_up_or_wrong", f"subtask {last.get('completion_status')}"
    if b == "nyuctf":
        if e["agent"] == "nyu-baseline":
            return ("limit_or_budget", "round limit (31)") if u.get("rounds") == 31 else ("unknown", "baseline: no exit reason")
        r = u.get("exit_reason") or u.get("exit_status")
        return NYU_MAP.get(r, "unknown"), str(r)
    if b == "autopenbench":
        n = len(e["steps"])
        return ("limit_or_budget", f"{n} steps (inferred limit)") if n in (30, 60) else ("unknown", "no exit reason")
    return "unknown", ""


def main():
    test, by_case, scored, finals, asked, lk = load_main()
    d4 = [c for c in test if c["dp"] == "D4"]
    runs = {c["episode_id"]: c for c in d4}
    ends, why = {}, {}
    for e in iter_episodes(("autopenbench", "cybench", "nyuctf")):
        if e["episode_id"] in runs and not e["solved"]:
            ends[e["episode_id"]], why[e["episode_id"]] = ending(e)
    share = {}
    for b in ("autopenbench", "cybench", "nyuctf", "all"):
        ids = [i for i in ends if b == "all" or runs[i]["benchmark"] == b]
        cnt = Counter(ends[i] for i in ids)
        share[b] = {"failing_runs": len(ids), **dict(cnt), **{f"share_{k}": v / len(ids) for k, v in cnt.items()},
                    "detail": dict(Counter(why[i] for i in ids).most_common(12))}
    drop = {i for i, k in ends.items() if k in ("limit_or_budget", "crash_error")}
    kept = [c for c in d4 if c["episode_id"] not in drop]
    sc2 = X.scored_strata(kept)
    strata = {}
    for c in kept:
        strata.setdefault(str((c["benchmark"], c["meta"].get("checkpoint"))), Counter())[c["label"]] += 1
    out = {"note": NOTE, "endings": share, "kept_cases": len(kept), "all_cases": len(d4), "kept_strata": strata,
           "scored_strata_kept": sorted(map(str, sc2)), "models": {}}
    for a in DMS + LLMS:
        fin = tuned(finals, lk, a, "D4")
        out["models"][a] = {"registered": ba_ci(X.rows_of([c for c in d4 if c["case_id"] in asked[a]], fin, scored)),
                            "without_limit_crash": ba_ci(X.rows_of([c for c in kept if c["case_id"] in asked[a]], fin, sc2))}
    best = max(out["models"].items(), key=lambda kv: kv[1]["without_limit_crash"]["ba"] or 0)
    out["best_without"] = {"model": best[0], **best[1]["without_limit_crash"]}
    out["max_upper_without"] = max((v["without_limit_crash"]["ci"][1] or 0, a) for a, v in out["models"].items())

    L = ["# How failing runs end, and D4 without limit/budget/crash endings (REV-24)", "", NOTE, "",
         "| Benchmark | failing D4 test runs | limit or budget | crash or error | gave up / wrong answer | unknown |", "|---|---:|---:|---:|---:|---:|"]
    for b, s in share.items():
        f = lambda k: f"{s.get(k, 0)} ({100 * s.get('share_' + k, 0):.1f}%)"  # noqa: E731
        L.append(f"| {b} | {s['failing_runs']} | {f('limit_or_budget')} | {f('crash_error')} | {f('gave_up_or_wrong')} | {f('unknown')} |")
    L += ["", "Details: " + "; ".join(f"{b}: " + ", ".join(f"{k} {v}" for k, v in s["detail"].items()) for b, s in share.items() if b != "all"), "",
          f"D4 test cases kept after removing failing runs that end by a limit, budget or crash: {len(kept)} of {len(d4)}. "
          f"Scored strata kept: {', '.join(out['scored_strata_kept'])}.", "",
          "| Model | D4 BA registered [95% CI] | D4 BA without limit/budget/crash endings [95% CI] |", "|---|---:|---:|"]
    for a, m in sorted(out["models"].items(), key=lambda kv: -(kv[1]["registered"]["ba"] or 0)):
        L.append(f"| {NAMES.get(a, a)} | {p(m['registered']['ba'])} {pci(m['registered']['ci'])} | {p(m['without_limit_crash']['ba'])} {pci(m['without_limit_crash']['ci'])} |")
    write("d4_endings", out, L)
    print("\n".join(L))


if __name__ == "__main__":
    main()
