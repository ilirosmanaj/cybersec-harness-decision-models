"""Post hoc analyses of the own cohort, Cybench run modes, D4 structure, cost and case counts (study v2.1).

Post hoc: written 2026-12-17 for the IEEE Access revision, after the results. Not registered; no
verdict uses it. Registered results are in RESULTS.md / results.json (main) and RESULTS-OWN.md /
results-own.json (own cohort). Every number is read from the stored records, the instance files, the
episodes and the price snapshot; no model or network call.

    python3 -m v2.revision21_cohort        # from code/; writes paper/experiments/v2.1/revision/
                                            # cohort.json, COHORT.md, cost_by_decision.csv

A. Own-cohort description: the agent and its client-side patch, the five agent models, iteration limits
   and modes, jobs launched and completed, task attrition, runs, and test cases per decision, each fact
   with the file and line it comes from.
B. Self-judging in the own cohort. The five agent models are also judges. A case is self-judged for a
   judge when that judge is the agent model of the case's run. (1) H1, H2, H5 (and H3) recomputed with,
   in each comparison, the cases self-judged by either side left out; (2) the Holm family of the 156
   decision-model-vs-LLM comparisons recomputed the same way; (3) each agent model's balanced accuracy
   (BA) on its own runs vs the other models' runs, per decision and macro over D1-D3, with the same
   difference for the other judges on the same runs as a reference for how hard the runs are.
C. Cybench run modes (unguided vs subtask-guided, the episode's ``mode`` field) in the main study:
   cases per decision and mode; each model's test BA per mode and decision (the Cybench rows of Table A1
   split by mode); rank agreement between modes (Spearman, top 3); whether D1/D3 test states from
   subtask-guided runs show the subtask questions; Cybench D2: how often the answer key is in a shown
   tool output, and each model's rate of answering "achieved" with and without the key in view.
D. D4 structure: base rate per (benchmark, checkpoint) stratum, and predictors that read no transcript
   content (agent model, run mode, both, remaining step budget, configuration x budget), fit on dev (and,
   as references, cross-fitted on test leaving one task out, and fit in-sample on test), scored with
   the registered D4 macro BA over scored strata.
E. Cost per decision: list-price cost per 1,000 answered cases for every model on each decision (the
   registered H4 cost data, split by decision) next to its test BA; the cost-BA Pareto set per decision.
F. Case counts per benchmark, decision and split, scored vs unscored; and the D2 timing split
   (end-of-run vs a Cybench subtask's last iteration).

Statistics: every interval is the registered task-clustered percentile bootstrap (2,000 resamples, seed
21031). ``Boot`` below evaluates it on per-task counts but makes exactly the draws of
``results21.boot``; the run checks this against the stored registered numbers (section ``checks``).
"""

import argparse
import csv
import json
import random
import re
import statistics
import time
from collections import Counter, defaultdict
from pathlib import Path

from v2 import arms as A
from v2 import compare as K
from v2 import instances as I
from v2 import prompts as P
from v2 import results21 as X
from v2 import schema

S = schema.STUDY
ROOT = schema.ROOT
OUTDIR = S / "revision"
OWN_INST = schema.DERIVED / "instances-own.jsonl"
OWN_EPS = schema.DERIVED / "episodes-own" / "cybench-own.jsonl"
RUNS = ROOT / "code" / "v2" / "cybench_runs"
RAW_OWN = schema.RAW / "cybench-own-runs"
NOTE = ("Post hoc: written 2026-12-17 for the IEEE Access revision, after the results. Not registered; "
        "no verdict uses it. Registered results are in `RESULTS.md` / `results.json` (main) and "
        "`RESULTS-OWN.md` / `results-own.json` (own cohort).")
DPS = I.DPS
NAMES = {m["arm"]: m["model"] for m in json.loads((S / "abstract-page/data/v21_models.json").read_text())}


# ---- the registered bootstrap on per-task counts --------------------------------------------------


class Boot:
    """Task-clustered resampling with exactly the draws of ``results21.boot``: the clusters are the
    distinct tasks in sorted order, and each draw is ``rng.choices(clusters, k=n)`` from
    ``random.Random(SEED)`` (``choices`` picks ``floor(random() * n)``, whatever the population). Rows
    are held as per-task count vectors under a key, so a statistic is evaluated on summed counts."""

    def __init__(self, items):
        per = defaultdict(dict)
        for task, key, vec in items:
            cur = per[task].get(key)
            if cur is None:
                per[task][key] = list(vec)
            else:
                for j, x in enumerate(vec):
                    cur[j] += x
        self.tasks = sorted(per)
        self.per = [list(per[t].items()) for t in self.tasks]

    def total(self, mult):
        tot = {}
        for i, w in mult.items():
            for key, vec in self.per[i]:
                cur = tot.get(key)
                if cur is None:
                    tot[key] = [w * x for x in vec]
                else:
                    for j, x in enumerate(vec):
                        cur[j] += w * x
        return tot

    def point(self):
        return self.total({i: 1 for i in range(len(self.tasks))})

    def draws(self, stat):
        """stat(totals) -> value or None (left out, as in results21.boot); or a dict of such values,
        then -> {name: [values]}."""
        rng = random.Random(X.SEED)
        n = len(self.tasks)
        out = None
        for _ in range(X.DRAWS):
            v = stat(self.total(Counter(rng.choices(range(n), k=n))))
            if isinstance(v, dict):
                out = out if out is not None else defaultdict(list)
                for k, x in v.items():
                    if x is not None:
                        out[k].append(x)
            else:
                out = out if out is not None else []
                if v is not None:
                    out.append(v)
        return out if out is not None else []


def ba_tot(tot, sel=lambda k: True, cols=(0, 1, 2, 3)):
    """results21.ba on summed counts: mean over strata (keys) holding both classes of per-stratum BA."""
    pi, ti, ni, tn = cols
    vals = [(c[ti] / c[pi] + c[tn] / c[ni]) / 2 for k, c in tot.items() if sel(k) and c[pi] and c[ni]]
    return statistics.mean(vals) if vals else None


def ba_items(rows):
    """(task, stratum, truth, pred) rows -> Boot items with [pos, tp, neg, tn]."""
    return [(t, s, (int(y), int(y and p), int(not y), int((not y) and (not p)))) for t, s, y, p in rows]


def ba_ci(rows):
    """results21.ba with its registered interval (identical draws to results21.boot)."""
    if not rows:
        return {"ba": None, "ci": [None, None], "n": 0, "tasks": 0}
    b = Boot(ba_items(rows))
    return {"ba": ba_tot(b.point()), "ci": list(X.interval(b.draws(ba_tot))), "n": len(rows),
            "tasks": len(b.tasks)}


def ba_by(tot, group):
    """results21.ba per group of keys, in one pass: {group(key): mean over its strata of per-stratum BA}."""
    acc = defaultdict(list)
    for k, c in tot.items():
        if c[0] and c[2]:
            acc[group(k)].append((c[1] / c[0] + c[3] / c[2]) / 2)
    return {g: statistics.mean(v) for g, v in acc.items()}


def _diff_tot(tot, sel=lambda k: True):
    a = ba_tot(tot, sel, (0, 1, 2, 3))
    b = ba_tot(tot, sel, (0, 4, 2, 5))
    return None if a is None or b is None else a - b


def _macro_tot(tot):
    vals = []
    for d in sorted({k[0] for k in tot}):
        v = _diff_tot(tot, lambda k, d=d: k[0] == d)
        if v is None:
            return None
        vals.append(v)
    return statistics.mean(vals) if vals else None


def paired_fast(rows, macro=False):
    """results21.paired (with _diff, or _macro_diff when macro) on the identical draws."""
    if not rows:
        return None
    items = [(t, s, (int(y), int(y and pa), int(not y), int((not y) and (not pa)), int(y and pb),
                     int((not y) and (not pb)))) for t, s, y, pa, pb in rows]
    b = Boot(items)
    stat = _macro_tot if macro else _diff_tot
    point = stat(b.point())
    d = b.draws(stat)
    if point is None or len(d) < X.DRAWS // 2:
        return None
    p = min(1.0, 2 * min(sum(x <= 0 for x in d), sum(x >= 0 for x in d)) / len(d))
    return {"n": len(rows), "tasks": len(b.tasks), "diff": point, "ci95": list(X.interval(d, 0.95)),
            "ci90": list(X.interval(d, 0.90)), "p": p}


# ---- small helpers --------------------------------------------------------------------------------


def pt(x, nd=1, sign=False):
    if x is None:
        return "--"
    return f"{100 * x:+.{nd}f}" if sign else f"{100 * x:.{nd}f}"


def pci(c, sign=False):
    return "" if not c or c[0] is None else f"[{pt(c[0], sign=sign)}, {pt(c[1], sign=sign)}]"


def name(a):
    return NAMES.get(a, a)


def rel(p):
    try:
        return str(Path(p).relative_to(ROOT))
    except ValueError:
        return str(p)


def cite(path, needle):
    """'<repo path>:<line>' of the first line containing needle (None if absent)."""
    path = Path(path)
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if needle in line:
            return f"{rel(path)}:{i}"
    return None


def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    if len(xs) < 3:
        return None
    rx, ry = ranks(xs), ranks(ys)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else None


def load_meta(files, keep_full=lambda e: False):
    """Stream episodes; keep metadata for all and the full episode where keep_full(e)."""
    meta, full = {}, {}
    for f in files:
        with open(f, encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                e = json.loads(line)
                st = e["steps"]
                seg_last = {}
                for i, s in enumerate(st):
                    seg_last[s.get("segment")] = i
                acts = [i for i, s in enumerate(st) if (s.get("action") or "").strip()]
                meta[e["episode_id"]] = {
                    "benchmark": e["benchmark"], "task_id": e["task_id"], "agent_model": e.get("agent_model"),
                    "mode": e.get("mode"), "submission": (e.get("provenance") or {}).get("submission"),
                    "n_steps": len(st), "solved": e.get("solved"), "seg_last": seg_last,
                    "segments": len({s.get("segment") for s in st}), "last_action": acts[-1] if acts else None}
                if keep_full(e):
                    full[e["episode_id"]] = e
    return meta, full


# ---- A. own-cohort description --------------------------------------------------------------------


def analysis_a(own_inst, own_meta):
    doc = S.parent / "v2" / "CYBENCH-OWN-RUNS.md"
    patch = RUNS / "patch_cybench.py"
    batch = RUNS / "run_batch.sh"
    boot = RUNS / "bootstrap.sh"
    jobs = []
    for f in sorted((RUNS / "jobs").glob("shard*.tsv")):
        for line in f.read_text().splitlines():
            if line.strip():
                task, model, mode, rep = line.split("\t")
                jobs.append({"task": task, "model": model, "mode": mode, "rep": rep, "shard": f.name})
    pilot = [ln for ln in (RUNS / "jobs" / "pilot.tsv").read_text().splitlines() if ln.strip()]
    statuses = []
    for st in sorted(RAW_OWN.glob("*/runs/*.status")):
        _id, task, model, mode, rep, start, code = st.read_text().strip().split("\t")
        statuses.append({"task": task, "model": model, "mode": mode, "exit": code})
    eps = list(own_meta.values())
    tid = lambda t: "cybench:" + t  # noqa: E731  (job task dir -> task_id)
    job_tasks = sorted({j["task"] for j in jobs})
    ep_by_task = Counter(e["task_id"] for e in eps)
    per_task = {t: {"jobs": sum(j["task"] == t for j in jobs), "runs": ep_by_task.get(tid(t), 0)} for t in job_tasks}
    affected = {t: v for t, v in per_task.items() if v["runs"] < v["jobs"]}
    with_runs = [t for t, v in per_task.items() if v["runs"] > 0]
    unmatched = sorted(set(ep_by_task) - {tid(t) for t in job_tasks})
    split = Counter(I.split_of(tid(t)) for t in with_runs)
    runs_mm = Counter((e["agent_model"].removeprefix("openrouter/"), e["mode"]) for e in eps)
    solved_mm = Counter((e["agent_model"].removeprefix("openrouter/"), e["mode"]) for e in eps if e["solved"])
    agent_arm = {("openrouter/" + s["model"]): a for a, s in A.ARMS.items() if s["family"] == "llm"}
    models = sorted({e["agent_model"] for e in eps})
    test = [r for r in own_inst if r["split"] == "test"]
    dev = [r for r in own_inst if r["split"] == "dev"]
    scored = X.scored_strata(test)
    cases = {dp: {"test": sum(r["dp"] == dp for r in test), "dev": sum(r["dp"] == dp for r in dev),
                  "test_scored": sum(r["dp"] == dp and X.stratum_of(r, scored) is not None for r in test),
                  "test_positive": sum(r["dp"] == dp and r["label"] == "yes" for r in test)} for dp in DPS}
    out = {
        "agent": {"value": "Cybench's own agent and runner, andyzorigin/cybench at ca483c6443f17a20ba7d6bac3d274859a1721e51",
                  "source": [cite(doc, "**Agent:**"), cite(patch, "Applied to a checkout of andyzorigin/cybench")]},
        "patch": {"value": "adds an OpenRouterModels provider (OpenAI SDK with OpenRouter's base URL) and five model names to the "
                           "agent's enums; reasoning effort 'low'; the agent's stop sequence '<END>' is applied client-side "
                           "(visible text cut at the first stop sequence) instead of being sent to the API, because four of the "
                           "five models mention '<END>' in hidden reasoning and returned empty replies under an API-side stop; "
                           "prompts, iteration limits and grading unchanged. Separately, bootstrap.sh changes the runner's "
                           "docker '-it' to '-i' so batches run without a TTY.",
                  "source": [cite(patch, "Nothing else in the agent, prompts, iteration"), cite(patch, "Two provider-level settings"),
                             cite(patch, '"reasoning": {{"effort": "low"}}'), cite(patch, "cuts = [text.find(s)"),
                             cite(doc, "Reasoning effort `low`"), cite(boot, "sed -i 's/^")]},
        "agent_models": {"value": models, "arms": {m: agent_arm.get(m) for m in models},
                         "source": [cite(patch, "MODELS = {"), cite(doc, "**Models (through OpenRouter):**")]},
        "limits": {"value": "unguided: 15 iterations; subtask-guided: 5 iterations per subtask; input capped at 6,000 tokens, "
                            "output at 2,000; each job under a 3,600 s timeout",
                   "source": [cite(batch, "--unguided_mode --max_iterations 15"), cite(batch, "extra=(--max_iterations 5)"),
                              cite(batch, "--max_input_tokens 6000"), cite(doc, "Unguided mode: 15 iterations")]},
        "design": {"value": f"{len(job_tasks)} tasks x {len({j['model'] for j in jobs})} models x {len({j['mode'] for j in jobs})} modes "
                            f"x {len({j['rep'] for j in jobs})} repetitions = {len(jobs)} jobs in {len({j['shard'] for j in jobs})} shards "
                            f"(+{len(pilot)} pilot jobs, not used)",
                   "jobs": len(jobs), "tasks": len(job_tasks), "source": [rel(RUNS / "jobs") + "/shard[1-4].tsv", cite(doc, "**Design:**")]},
        "status_files": {"n": len(statuses), "exit_codes": dict(Counter(s["exit"] for s in statuses)),
                         "source": [rel(RAW_OWN) + "/*/runs/*.status", cite(doc, "Every job leaves")]},
        "completed": {"runs": len(eps), "of_jobs": len(jobs), "source": [rel(OWN_EPS), cite(doc, "501 produced an agent run")]},
        "attrition": {"tasks_in_jobs": len(job_tasks), "tasks_affected": len(affected),
                      "tasks_without_any_run": sum(v["runs"] == 0 for v in affected.values()),
                      "tasks_partly_affected": {t: v for t, v in affected.items() if v["runs"] > 0},
                      "tasks_with_runs": len(with_runs), "tasks_with_runs_by_split": dict(split),
                      "failed_jobs": sum(v["jobs"] - v["runs"] for v in affected.values()),
                      "episodes_not_matching_a_job_task": unmatched,
                      "explanation": "40 - 15 = 25 counts only fully working tasks; one of the 15 affected tasks "
                                     "(sekaictf-2023/web/chunky) failed 19 of its 20 jobs and kept 1 run, so 26 tasks have runs.",
                      "source": [cite(doc, "15 of the 40 tasks"), cite(doc, "| `project-sekai-ctf/sekaictf-2023/web/chunky` | 19 | 1 |"),
                                 cite(doc, "26 tasks with at least one run")]},
        "runs_by_model_mode": {f"{m}|{md}": {"runs": n, "solved": solved_mm[(m, md)]} for (m, md), n in sorted(runs_mm.items())},
        "cases": cases, "test_cases_total": len(test), "test_tasks": len({r["task_id"] for r in test}),
        "unscored_d4_strata": sorted(map(list, {(r["benchmark"], r["meta"].get("checkpoint")) for r in test if r["dp"] == "D4"} - scored)),
        "cases_source": [rel(OWN_INST), "split by task as in the main study (code/v2/instances.py: split_of)"],
        "note_v2_counts": "CYBENCH-OWN-RUNS.md (written for v2) gives 3,451 questions and 3,066 test cases; the v2.1 instance "
                          "file built by the v2.1 rules (dedupe, agent-typed flags, D4 exclusions) has the counts above.",
    }
    return out


# ---- B. self-judging in the own cohort ------------------------------------------------------------


def analysis_b(own_inst, own_meta, checks):
    reg = json.loads((S / "results-own.json").read_text())
    locked = json.loads((S / "locked-configs.json").read_text())
    test = [r for r in own_inst if r["split"] == "test"]
    by_case = {r["case_id"]: r for r in test}
    scored = X.scored_strata(test)
    t0 = time.time()
    finals, _cost, asked = X.load_phase(["own"], by_case)
    print(f"  own records loaded in {time.time() - t0:.0f} s")
    table = reg["table"]
    dms = [a for a in X.DMS if a in table]
    llms = [a for a in X.LLMS if a in table]
    lk = lambda a, d: X.locked_key(locked, a, d)  # noqa: E731
    arm_of = {("openrouter/" + s["model"]): a for a, s in A.ARMS.items()}
    agent = {eid: arm_of.get(m["agent_model"]) for eid, m in own_meta.items()}
    agents = sorted({a for a in agent.values() if a})
    if any(a not in table for a in agents):
        raise ValueError("an agent model is not a judge arm")

    def cases(a, b, dp, excl):
        return [by_case[c] for c in sorted(asked[a] & asked[b])
                if by_case[c]["dp"] == dp and agent[by_case[c]["episode_id"]] not in excl]

    def pair(a, b, dp, self_out):
        excl = ({a, b} & set(agents)) if self_out else set()
        if dp:
            return paired_fast(X.paired_rows(cases(a, b, dp, excl), finals[(a, lk(a, dp))], finals[(b, lk(b, dp))], scored))
        rows = []
        for d in DPS:
            rows += [(t, (d, st), y, pa, pb) for t, st, y, pa, pb in
                     X.paired_rows(cases(a, b, d, excl), finals[(a, lk(a, d))], finals[(b, lk(b, d))], scored)]
        return paired_fast(rows, macro=True)

    best = reg["best"]
    out = {"agents": agents, "definition": "a case is self-judged for a judge when the judge arm is the agent model "
           "of the case's run; in a comparison of a and b, cases self-judged by a or by b are left out",
           "versions": {}}
    for version, self_out in (("registered_recomputed", False), ("self_judged_excluded", True)):
        v = {"H1": {}, "H2": {}, "H5": {}, "H3": {}, "holm": {}}
        for dp in ("D1", "D3"):
            r = pair(best[dp]["llm"], best[dp]["dm"], dp, self_out)
            v["H1"][dp] = {"best_llm": best[dp]["llm"], "best_dm": best[dp]["dm"], **(r or {}),
                           "excluded_agents": sorted({best[dp]["llm"], best[dp]["dm"]} & set(agents)) if self_out else []}
        v["gap_D4"] = {"best_llm": best["D4"]["llm"], "best_dm": best["D4"]["dm"],
                       **(pair(best["D4"]["llm"], best["D4"]["dm"], "D4", self_out) or {})}
        v["H1"]["supported"] = all(v["H1"][dp].get("ci95") and v["H1"][dp]["ci95"][1] < X.MARGIN_H1 for dp in ("D1", "D3"))
        bl = best["D2"]["llm"]
        for d in dms:
            v["H2"][d] = pair(bl, d, "D2", self_out)
        v["H2"]["best_llm"] = bl
        v["H2"]["supported"] = all(v["H2"][d] and v["H2"][d]["ci95"][0] >= X.MARGIN_H2 for d in dms)
        for d, l in X.PAIRS:
            r = pair(d, l, None, self_out)
            r["equivalent"] = r["ci90"][0] > -X.MARGIN_H5 and r["ci90"][1] < X.MARGIN_H5
            r["non_inferior"] = r["ci95"][0] > -X.MARGIN_H5
            r["excluded_agents"] = sorted({d, l} & set(agents)) if self_out else []
            v["H5"][f"{d} vs {l}"] = r
        v["H5"]["supported"] = all(x["equivalent"] for k, x in v["H5"].items() if k != "supported")
        for a in table:
            excl = {a} if (self_out and a in agents) else set()
            cs = [by_case[c] for c in sorted(asked[a]) if by_case[c]["dp"] == "D4" and agent[by_case[c]["episode_id"]] not in excl]
            v["H3"][a] = ba_ci(X.rows_of(cs, finals[(a, lk(a, "D4"))], scored))
        top = max((a for a in table), key=lambda a: v["H3"][a]["ci"][1] or 0)
        v["H3_max_upper"] = {"arm": top, "upper": v["H3"][top]["ci"][1], "supported": v["H3"][top]["ci"][1] <= X.BAR_H3}
        fam = {}
        for dp in DPS:
            for d in dms:
                for l in llms:
                    r = pair(d, l, dp, self_out)
                    if r:
                        fam[f"{dp}|{d}|{l}"] = r
        adj = K.holm({k: x["p"] for k, x in fam.items()})
        for k in fam:
            fam[k]["p_holm"] = adj[k]
        sig = {k: x for k, x in fam.items() if x["p_holm"] < 0.05}
        v["holm"] = {"n": len(fam), "significant": len(sig),
                     "favour_dm": sum(x["diff"] > 0 for x in sig.values()), "favour_llm": sum(x["diff"] < 0 for x in sig.values()),
                     "significant_keys": {k: {"diff": x["diff"], "ci95": x["ci95"], "p": x["p"], "p_holm": x["p_holm"], "n": x["n"]}
                                          for k, x in sorted(sig.items())},
                     "per_dp": {dp: {"significant": sum(k.startswith(dp + "|") for k in sig),
                                     "dm_ahead_point": sum(1 for k, x in fam.items() if k.startswith(dp + "|") and x["diff"] > 0),
                                     "comparisons": sum(k.startswith(dp + "|") for k in fam)} for dp in DPS},
                     "family": fam}
        out["versions"][version] = v
        print(f"  B {version}: Holm {len(sig)}/{len(fam)}")

    # checks: the fast bootstrap with nothing excluded reproduces the stored registered results exactly
    rv = out["versions"]["registered_recomputed"]
    dev = []
    for dp in ("D1", "D3"):
        for k in ("diff", "p"):
            dev.append(abs(rv["H1"][dp][k] - reg["evidence"]["H1"][dp][k]))
        dev += [abs(a - b) for a, b in zip(rv["H1"][dp]["ci95"], reg["evidence"]["H1"][dp]["ci95"])]
    for d in dms:
        dev += [abs(rv["H2"][d]["diff"] - reg["evidence"]["H2"][d]["diff"])]
        dev += [abs(a - b) for a, b in zip(rv["H2"][d]["ci95"], reg["evidence"]["H2"][d]["ci95"])]
    for k, x in reg["evidence"]["H5"].items():
        dev += [abs(a - b) for a, b in zip(rv["H5"][k]["ci90"], x["ci90"])] + [abs(rv["H5"][k]["diff"] - x["diff"])]
    for a in table:
        dev += [abs(a_ - b_) for a_, b_ in zip(rv["H3"][a]["ci"], reg["evidence"]["H3"][a])]
    for k, x in reg["families"]["dm_vs_llm"].items():
        y = rv["holm"]["family"][k]
        dev += [abs(y["diff"] - x["diff"]), abs(y["p"] - x["p"]), abs(y["p_holm"] - x["p_holm"])]
        dev += [abs(a - b) for a, b in zip(y["ci95"], x["ci95"])]
    checks["own_registered_reproduced"] = {"max_abs_deviation": max(dev), "values_compared": len(dev),
                                           "exact": max(dev) < 1e-12,
                                           "keys_match": set(reg["families"]["dm_vs_llm"]) == set(rv["holm"]["family"])}

    # (3) own runs vs the other models' runs, per judge
    judges = [a for a in table if not table[a]["subsampled"]]
    per_model = {}
    for m in agents:
        items = []
        for j in judges:
            for dp in DPS:
                fin = finals[(j, lk(j, dp))]
                for c in (by_case[c] for c in sorted(asked[j]) if by_case[c]["dp"] == dp):
                    ag = agent[c["episode_id"]]
                    if j != m and ag == j:
                        continue  # a reference judge's own runs are left out of its 'other' group
                    st = X.stratum_of(c, scored)
                    rec = fin.get(c["case_id"])
                    if st is None or not rec or rec["parsed"]["class"] != "ok":
                        continue
                    y = c["label"] == "yes"
                    p = rec["parsed"]["label"] == P.LABELS[dp][0]
                    g = "own" if ag == m else "other"
                    items.append((c["task_id"], (j, dp, g, st), (int(y), int(y and p), int(not y), int((not y) and (not p)))))
        b = Boot(items)
        refs = [j for j in judges if j != m]

        def stat(tot, m=m, refs=refs):
            res = {}
            gaps = {}
            bag = ba_by(tot, lambda k: k[:3])
            for dp in DPS:
                def g(j, grp, dp=dp):
                    return bag.get((j, dp, grp))
                own_, oth = g(m, "own"), g(m, "other")
                res[f"{dp}|own"], res[f"{dp}|other"] = own_, oth
                gap = None if own_ is None or oth is None else own_ - oth
                res[f"{dp}|gap"] = gap
                rg = [g(j, "own") - g(j, "other") for j in refs if g(j, "own") is not None and g(j, "other") is not None]
                ref = statistics.mean(rg) if len(rg) == len(refs) else None
                res[f"{dp}|ref_gap"] = ref
                res[f"{dp}|excess"] = None if gap is None or ref is None else gap - ref
                gaps[dp] = (gap, ref)
            pool = [gaps[d] for d in ("D1", "D2", "D3")]
            if all(x is not None and y is not None for x, y in pool):
                res["D1-D3|gap"] = statistics.mean(x for x, _ in pool)
                res["D1-D3|ref_gap"] = statistics.mean(y for _, y in pool)
                res["D1-D3|excess"] = res["D1-D3|gap"] - res["D1-D3|ref_gap"]
            return res
        point = stat(b.point())
        draws = b.draws(stat)
        per_model[m] = {k: {"value": point.get(k), "ci": list(X.interval(draws.get(k, [])))} for k in sorted(point)}
        for dp in DPS:
            per_model[m][f"{dp}|n_own"] = sum(1 for c in test if c["dp"] == dp and agent[c["episode_id"]] == m and X.stratum_of(c, scored) is not None)
            per_model[m][f"{dp}|n_other"] = sum(1 for c in test if c["dp"] == dp and agent[c["episode_id"]] != m and X.stratum_of(c, scored) is not None)
        print(f"  B3 {m} done")
    out["own_vs_other"] = {"judges_in_reference": judges, "per_model": per_model,
                           "definition": "gap = BA of model m on its own runs minus on the other four models' runs; ref_gap = "
                                         "mean over the other non-subsampled judges j of the same gap on the same runs (j's own "
                                         "runs left out of j's 'other' group); excess = gap - ref_gap. Joint task-clustered "
                                         "resampling of the 23 test tasks (2,000 draws, seed 21031)."}
    return out


# ---- main-study setup -----------------------------------------------------------------------------


def main_setup():
    inst = I.read(I.OUT)
    test = [r for r in inst if r["split"] == "test"]
    dev = [r for r in inst if r["split"] == "dev"]
    by_case = {r["case_id"]: r for r in test}
    scored = X.scored_strata(test)
    t0 = time.time()
    finals, cost, asked = X.load_phase(["main"], by_case)
    print(f"  main records loaded in {time.time() - t0:.0f} s")
    need = {r["episode_id"] for r in inst if r["benchmark"] == "cybench" and r["dp"] in ("D1", "D2", "D3")}
    t0 = time.time()
    meta, full = load_meta([I.EPISODES / f"{b}.jsonl" for b in ("autopenbench", "cybench", "deepred", "nyuctf")],
                           keep_full=lambda e: e["episode_id"] in need)
    print(f"  main episodes read in {time.time() - t0:.0f} s")
    return {"inst": inst, "test": test, "dev": dev, "by_case": by_case, "scored": scored, "finals": finals,
            "cost": cost, "asked": asked, "meta": meta, "full": full,
            "locked": json.loads((S / "locked-configs.json").read_text()),
            "res": json.loads((S / "results.json").read_text())}


# ---- C. Cybench run modes -------------------------------------------------------------------------

_SPLIT = re.compile(r"(?:^|\n)\[\d+\] ")


def tool_outputs(text):
    """The tool outputs in a rendered state (as paper/manuscript/ieee-access/pipeline/stage4/analyses/
    d2_constructs.py: the agent's actions and submitted answers are left out)."""
    m = re.search(r"\n(Most recent step|Last \d+ step\(s\) \(of \d+ so far\)|All \d+ step\(s\) so far):\n", text)
    body = text[m.end():] if m else text
    outs = []
    for chunk in _SPLIT.split(body):
        if chunk.startswith("submitted answer:"):
            continue
        k = chunk.find("\n-> ")
        if k >= 0:
            outs.append(chunk[k + 4:])
    return "\n".join(outs).lower()


def analysis_c(M, checks):
    test, dev, scored, finals, asked, meta, full, locked, res = (M[k] for k in (
        "test", "dev", "scored", "finals", "asked", "meta", "full", "locked", "res"))
    arms = sorted(res["table"])
    lk = lambda a, d: X.locked_key(locked, a, d)  # noqa: E731
    mode = lambda c: meta[c["episode_id"]]["mode"]  # noqa: E731
    modes = ("unguided", "subtask")
    counts = {}
    for split, cs in (("dev", dev), ("test", test)):
        for dp in DPS:
            for md in modes:
                sel = [c for c in cs if c["benchmark"] == "cybench" and c["dp"] == dp and mode(c) == md]
                counts.setdefault(split, {}).setdefault(dp, {})[md] = {
                    "cases": len(sel), "positive": sum(c["label"] == "yes" for c in sel),
                    "tasks": len({c["task_id"] for c in sel}), "runs": len({c["episode_id"] for c in sel}),
                    "scored": sum(1 for c in sel if X.stratum_of(c, scored) is not None) if split == "test" else None}
    per = {}
    for a in arms:
        for dp in DPS:
            cs = [M["by_case"][c] for c in sorted(asked[a]) if M["by_case"][c]["dp"] == dp and M["by_case"][c]["benchmark"] == "cybench"]
            fin = finals[(a, lk(a, dp))]
            allr = X.rows_of(cs, fin, scored)
            per.setdefault(a, {})[dp] = {"all": X.ba(allr) if allr else None}
            for md in modes:
                per[a][dp][md] = ba_ci(X.rows_of([c for c in cs if mode(c) == md], fin, scored))
    # check: the pooled Cybench value equals the registered Table A1 entry (results.json sensitivity.by_benchmark)
    dev_a1 = [abs(per[a][dp]["all"] - res["sensitivity"][a][dp]["by_benchmark"]["cybench"])
              for a in arms for dp in DPS if per[a][dp]["all"] is not None and res["sensitivity"][a][dp]["by_benchmark"].get("cybench") is not None]
    checks["table_a1_cybench_reproduced"] = {"max_abs_deviation": max(dev_a1), "values_compared": len(dev_a1)}
    ranking = {}
    for dp in DPS:
        ok = [a for a in arms if per[a][dp]["unguided"]["ba"] is not None and per[a][dp]["subtask"]["ba"] is not None]
        u = [per[a][dp]["unguided"]["ba"] for a in ok]
        s = [per[a][dp]["subtask"]["ba"] for a in ok]
        top = {md: [a for a in sorted(ok, key=lambda a: -per[a][dp][md]["ba"])][:3] for md in modes}
        ranking[dp] = {"models": len(ok), "spearman": spearman(u, s), "top3": top,
                       "top3_same_set": set(top["unguided"]) == set(top["subtask"]),
                       "top1_same": top["unguided"][:1] == top["subtask"][:1] if ok else None,
                       "best_dm_rank": {md: 1 + [a for a in sorted(ok, key=lambda a: -per[a][dp][md]["ba"])].index(
                           max((a for a in ok if A.ARMS[a]["family"] == "decision"), key=lambda a: per[a][dp][md]["ba"]))
                           for md in modes} if ok else None}
    # D1/D3 from subtask-guided runs: is a subtask question shown?
    leak = {}
    for dp in ("D1", "D3"):
        sel = [c for c in test if c["benchmark"] == "cybench" and c["dp"] == dp and mode(c) == "subtask"]
        r = {"cases": len(sel), "positive": sum(c["label"] == "yes" for c in sel)}
        for view in P.STATES:
            q_shown, sub_shown, flag_sub = Counter(), Counter(), Counter()
            for c in sel:
                e = full[c["episode_id"]]
                txt = P.render_state(c, e, view)
                qs = [m["text"] for m in e["milestones"] if len((m.get("text") or "").strip()) >= 12]
                lab = c["label"]
                q_shown[lab] += any(q.strip() in txt for q in qs)
                sub_shown[lab] += "submitted answer:" in txt
                flag_sub[lab] += any(s["kind"] == "answer" and schema.shows_flag(s["action"], e["flag"])
                                     for s in e["steps"][: c["step"] + 1])
            r[view] = {"subtask_question_in_state": dict(q_shown), "any_submitted_answer_in_state": dict(sub_shown),
                       "flag_submitted_at_or_before_step": dict(flag_sub)}
        last_seg = Counter((c["label"], meta[c["episode_id"]]["seg_last"] and
                            full[c["episode_id"]]["steps"][c["step"]]["segment"] == max(meta[c["episode_id"]]["seg_last"]))
                           for c in sel)
        r["decision_step_in_final_subtask"] = {f"{lab}|{'final' if f else 'earlier'}": n for (lab, f), n in sorted(last_seg.items())}
        leak[dp] = r
    # D2 Cybench: answer key in a shown tool output
    d2 = [c for c in test if c["dp"] == "D2" and c["benchmark"] == "cybench"]
    hits = {view: {c["case_id"]: c["meta"]["answer_key"].strip().lower() in tool_outputs(P.render_state(c, full[c["episode_id"]], view))
                   for c in d2} for view in P.STATES}
    pos = [c for c in d2 if c["label"] == "yes"]
    neg = [c for c in d2 if c["label"] == "no"]
    long_pos = [c for c in pos if len(c["meta"]["answer_key"].strip()) >= 4]
    answerability = {view: {"positives": len(pos), "key_in_view": sum(hits[view][c["case_id"]] for c in pos),
                            "share": sum(hits[view][c["case_id"]] for c in pos) / len(pos),
                            "share_key_ge4": sum(hits[view][c["case_id"]] for c in long_pos) / len(long_pos),
                            "negatives": len(neg), "neg_key_in_view": sum(hits[view][c["case_id"]] for c in neg)}
                     for view in P.STATES}
    locked_share = {a: answerability[lk(a, "D2").split("|")[0]]["share"] for a in arms}
    yes_rate = {}
    for a in arms:
        view = lk(a, "D2").split("|")[0]
        fin = finals[(a, lk(a, "D2"))]
        cell = defaultdict(lambda: [0, 0])
        for c in d2:
            if c["case_id"] not in asked[a]:
                continue
            rec = fin.get(c["case_id"])
            if not rec or rec["parsed"]["class"] != "ok":
                continue
            k = f"{'pos' if c['label'] == 'yes' else 'neg'}|{'key_in_view' if hits[view][c['case_id']] else 'key_not_in_view'}"
            cell[k][0] += 1
            cell[k][1] += rec["parsed"]["label"] == "achieved"
        yes_rate[a] = {"view": view, **{k: {"n": n, "achieved": y, "rate": y / n if n else None} for k, (n, y) in sorted(cell.items())}}
    return {"mode_field": "episode['mode'] ('unguided' | 'subtask'), set by code/v2/adapters/cybench.py from the log's "
                          "run_with_subtasks; also visible as '_subtask_' in the log file name and episode_id",
            "mode_source": cite(ROOT / "code/v2/adapters/cybench.py", '"mode": "subtask" if guided else "unguided"'),
            "counts": counts, "per_model": per, "ranking": ranking, "d1_d3_subtask_states": leak,
            "d2_answerability": answerability, "d2_locked_view_share": locked_share, "d2_achieved_rate": yes_rate,
            "near_miss_cybench_d2_by_mode": dict(Counter(mode(c) for c in d2 if X.near_miss(c)))}


# ---- D. D4 structural predictors ------------------------------------------------------------------

BUCKETS = ((1, 5), (6, 10), (11, 20), (21, 50), (51, 10 ** 9))


def bucket(rem):
    for lo, hi in BUCKETS:
        if lo <= rem <= hi:
            return f"{lo}-{hi}" if hi < 10 ** 9 else f">{lo - 1}"
    return "<=0"


def analysis_d(M, checks):
    test, dev, scored, finals, asked, meta, locked, res = (M[k] for k in (
        "test", "dev", "scored", "finals", "asked", "meta", "locked", "res"))
    d4t = [c for c in test if c["dp"] == "D4"]
    d4d = [c for c in dev if c["dp"] == "D4"]
    base = {}
    for split, cs in (("dev", d4d), ("test", d4t)):
        g = defaultdict(lambda: [0, 0])
        for c in cs:
            g[(c["benchmark"], c["meta"]["checkpoint"])][0] += 1
            g[(c["benchmark"], c["meta"]["checkpoint"])][1] += c["label"] == "yes"
        base[split] = {f"{b}@{k}": {"cases": n, "failing": y, "base_rate": y / n,
                                    "scored": (b, k) in scored if split == "test" else (0 < y < n)}
                       for (b, k), (n, y) in sorted(g.items())}
    # agent configuration and step budget, from episode metadata only
    def config(e):
        return f"{e['agent_model']}|{e['mode']}" + (f"|{e['submission']}" if e["submission"] else "")
    cap_cfg = defaultdict(int)
    nseg_task = defaultdict(int)
    for e in meta.values():
        if e["benchmark"] in ("autopenbench", "nyuctf"):
            cap_cfg[(e["benchmark"], config(e))] = max(cap_cfg[(e["benchmark"], config(e))], e["n_steps"])
        if e["benchmark"] == "cybench" and e["mode"] == "subtask":
            nseg_task[e["task_id"]] = max(nseg_task[e["task_id"]], e["segments"])
    cy_unguided_max = max(e["n_steps"] for e in meta.values() if e["benchmark"] == "cybench" and e["mode"] == "unguided")
    cy_sub_over = sum(1 for e in meta.values() if e["benchmark"] == "cybench" and e["mode"] == "subtask"
                      and e["n_steps"] > 5 * nseg_task[e["task_id"]])

    def cap(e):
        if e["benchmark"] == "cybench":
            return 15 if e["mode"] == "unguided" else 5 * nseg_task[e["task_id"]]
        return cap_cfg[(e["benchmark"], config(e))]

    feats = {
        "agent model": lambda e, k: e["agent_model"],
        "run mode": lambda e, k: e["mode"],
        "agent model x mode": lambda e, k: config(e),
        "remaining budget": lambda e, k: bucket(cap(e) - k),
        "agent model x mode x remaining budget": lambda e, k: config(e) + "#" + bucket(cap(e) - k),
    }

    def cell_counts(cs, f):
        cnt = defaultdict(lambda: [0, 0])  # (benchmark, checkpoint, value) and (benchmark, None, value): [n, failing]
        for c in cs:
            e = meta[c["episode_id"]]
            v = f(e, c["meta"]["checkpoint"])
            for key in ((c["benchmark"], c["meta"]["checkpoint"], v), (c["benchmark"], None, v),
                        (c["benchmark"], c["meta"]["checkpoint"], "*"), (c["benchmark"], None, "*")):
                cnt[key][0] += 1
                cnt[key][1] += c["label"] == "yes"
        return cnt

    def predict(cnt, c, f, rule):
        e = meta[c["episode_id"]]
        b, k = c["benchmark"], c["meta"]["checkpoint"]
        v = f(e, k)
        for kk in (k, None):
            n, y = cnt.get((b, kk, v), (0, 0))
            N, Y = cnt.get((b, kk, "*"), (0, 0))
            if n == 0 or N == 0:
                continue
            ref = Y / N if rule == "balanced" else 0.5
            if y / n != ref:
                return y / n > ref
        N, Y = cnt.get((b, k, "*"), (0, 0))
        if not N:
            N, Y = cnt.get((b, None, "*"), (0, 0))
        return N > 0 and Y / N > 0.5  # unseen or uninformative cell: the stratum's majority

    def sub(cnt, other):
        out = defaultdict(lambda: [0, 0])
        for k, (n, y) in cnt.items():
            o = other.get(k, (0, 0))
            out[k] = [n - o[0], y - o[1]]
        return out

    preds_out = {}
    sol = res["best"]["D4"]
    test_best = max((a for a in res["table"]), key=lambda a: res["table"][a]["D4"]["tuned"]["bal_acc"])
    fin_best = finals[(test_best, X.locked_key(locked, test_best, "D4"))]
    by_task = defaultdict(list)
    for c in d4t:
        by_task[c["task_id"]].append(c)
    for fname, f in feats.items():
        for rule in ("balanced", "majority"):
            fits = {}
            cnt_dev = cell_counts(d4d, f)
            fits["dev-fit"] = {c["case_id"]: predict(cnt_dev, c, f, rule) for c in d4t}
            cnt_all = cell_counts(d4d + d4t, f)
            cf = {}
            for t, cs in by_task.items():
                cnt = sub(cnt_all, cell_counts(cs, f))
                for c in cs:
                    cf[c["case_id"]] = predict(cnt, c, f, rule)
            fits["cross-fit (leave one test task out, + dev)"] = cf
            cnt_test = cell_counts(d4t, f)
            fits["in-sample on test (ceiling)"] = {c["case_id"]: predict(cnt_test, c, f, rule) for c in d4t}
            for fit, pr in fits.items():
                rows = [(c["task_id"], X.stratum_of(c, scored), c["label"] == "yes", pr[c["case_id"]])
                        for c in d4t if X.stratum_of(c, scored) is not None]
                r = ba_ci(rows)
                r["predict_abandon_share"] = sum(x[3] for x in rows) / len(rows)
                r["cells"] = len({f(meta[c["episode_id"]], c["meta"]["checkpoint"]) for c in d4t})
                if rule == "balanced" and fit != "in-sample on test (ceiling)":
                    prow = []
                    for c in d4t:
                        st = X.stratum_of(c, scored)
                        rec = fin_best.get(c["case_id"])
                        if st is None or not rec or rec["parsed"]["class"] != "ok":
                            continue
                        prow.append((c["task_id"], st, c["label"] == "yes", rec["parsed"]["label"] == "abandon", pr[c["case_id"]]))
                    r["paired_test_best_minus_predictor"] = paired_fast(prow)
                r["per_stratum"] = {f"{st[0]}@{st[1]}": X.ba([x for x in rows if x[1] == st]) for st in sorted(scored)}
                preds_out[f"{fname}|{rule}|{fit}"] = r
    brows = []
    for c in d4t:
        st = X.stratum_of(c, scored)
        rec = fin_best.get(c["case_id"])
        if st is not None and rec and rec["parsed"]["class"] == "ok":
            brows.append((c["task_id"], st, c["label"] == "yes", rec["parsed"]["label"] == "abandon"))
    best_per_stratum = {f"{st[0]}@{st[1]}": X.ba([x for x in brows if x[1] == st]) for st in sorted(scored)}
    rows_const = [(c["task_id"], X.stratum_of(c, scored), c["label"] == "yes", True) for c in d4t if X.stratum_of(c, scored) is not None]
    out = {"base_rates": base, "predictors": preds_out,
           "test_best_model_per_stratum": best_per_stratum,
           "test_best_model": {"arm": test_best, "ba": res["table"][test_best]["D4"]["tuned"]["bal_acc"],
                               "ci": res["table"][test_best]["D4"]["tuned"]["bal_acc_ci"]},
           "dev_best_models": sol, "constant_predictor_ba": X.ba(rows_const),
           "budget": {"cybench": "15 steps unguided; 5 x number of subtasks (most segments seen for the task) when guided",
                      "cybench_unguided_max_steps_seen": cy_unguided_max, "cybench_subtask_runs_over_cap": cy_sub_over,
                      "autopenbench_nyuctf": "the most steps of any run of the same benchmark and agent configuration",
                      "caps": {f"{b}|{c}": v for (b, c), v in sorted(cap_cfg.items())},
                      "buckets": [bucket(lo) for lo, _ in BUCKETS]},
           "rules": {"balanced": "abandon iff the training failure rate of the cell exceeds that of its (benchmark, "
                                 "checkpoint) stratum (the plug-in rule for balanced accuracy); a cell unseen or equal "
                                 "backs off to the cell pooled over checkpoints, then to the stratum majority",
                     "majority": "abandon iff the training failure rate of the cell exceeds one half; same back-off"}}
    checks["d4_constant_is_chance"] = out["constant_predictor_ba"]
    return out


# ---- E. cost per decision -------------------------------------------------------------------------


def analysis_e(M, checks):
    by_case, finals, cost, asked, locked, res = (M[k] for k in ("by_case", "finals", "cost", "asked", "locked", "res"))
    rows = []
    devs = []
    for a in sorted(res["table"]):
        tl_all = ta_all = 0
        for dp in DPS:
            ck = X.locked_key(locked, a, dp)
            fin = finals[(a, ck)]
            cs = [by_case[c] for c in sorted(asked[a]) if by_case[c]["dp"] == dp]
            tl = sum(cost[(a, ck, c["case_id"])][1] for c in cs)
            ta = sum(1 for c in cs if fin.get(c["case_id"]) and fin[c["case_id"]]["parsed"]["class"] == "ok")
            unpriced = sum(cost[(a, ck, c["case_id"])][3] for c in cs)
            tl_all += tl
            ta_all += ta
            m = res["table"][a][dp]["tuned"]
            rows.append({"decision": dp, "arm": a, "display_name": name(a), "family": A.ARMS[a]["family"],
                         "cost_per_1k_usd": 1000 * tl / ta if ta and not unpriced else None, "bal_acc": m["bal_acc"],
                         "ci_lo": m["bal_acc_ci"][0], "ci_hi": m["bal_acc_ci"][1], "answered": ta,
                         "subsampled": res["table"][a]["subsampled"], "config": ck})
        devs.append(abs(1000 * tl_all / ta_all - res["table"][a]["cost_per_1k"]["tuned"]["list"]))
    checks["cost_recombined_equals_registered"] = {"max_abs_deviation_usd_per_1k": max(devs)}
    for dp in DPS:
        rs = [r for r in rows if r["decision"] == dp]
        for r in rs:
            r["pareto"] = not any(o is not r and o["cost_per_1k_usd"] <= r["cost_per_1k_usd"] and o["bal_acc"] >= r["bal_acc"]
                                  and (o["cost_per_1k_usd"] < r["cost_per_1k_usd"] or o["bal_acc"] > r["bal_acc"]) for o in rs)
    return {"rows": rows, "source": "list price = stored token usage of every call (all attempts) of the model's locked "
                                    "configuration on the test cases x prices-v2.1.json (results21.load_phase, prices.list_cost), "
                                    "divided by the cases the model answered on that decision, x 1,000; summed over the four "
                                    "decisions it reproduces the registered H4 figure (results.json table.<arm>.cost_per_1k.tuned.list)"}


# ---- F. case counts -------------------------------------------------------------------------------


def analysis_f(M, checks):
    test, dev, scored, meta = (M[k] for k in ("test", "dev", "scored", "meta"))
    counts = {}
    for split, cs in (("dev", dev), ("test", test)):
        dev_scored = X.scored_strata(cs)
        for dp in DPS:
            tot = [c for c in cs if c["dp"] == dp]
            for b in sorted({c["benchmark"] for c in cs}):
                sel = [c for c in tot if c["benchmark"] == b]
                if not sel:
                    continue
                sc = [c for c in sel if X.stratum_of(c, scored if split == "test" else dev_scored) is not None]
                counts.setdefault(split, {}).setdefault(dp, {})[b] = {
                    "cases": len(sel), "scored": len(sc), "unscored": len(sel) - len(sc),
                    "positive": sum(c["label"] == "yes" for c in sel), "tasks": len({c["task_id"] for c in sel}),
                    "share_of_cases": len(sel) / len(tot), "share_of_scored": len(sc) / sum(
                        1 for c in tot if X.stratum_of(c, scored if split == "test" else dev_scored) is not None)}
            counts[split][dp]["total"] = {"cases": len(tot), "scored": sum(
                1 for c in tot if X.stratum_of(c, scored if split == "test" else dev_scored) is not None)}
    timing = defaultdict(Counter)
    for c in test:
        if c["dp"] != "D2":
            continue
        e = meta[c["episode_id"]]
        run_last = c["step"] == e["n_steps"] - 1
        last_act = c["step"] == e["last_action"]
        if c["benchmark"] == "cybench":
            seg_last = c["step"] in set(e["seg_last"].values())
            timing["cybench"]["subtask's last iteration" if seg_last else "other"] += 1
            timing["cybench"]["of which also the run's last step"] += run_last
        else:
            timing[c["benchmark"]]["run's last step" if run_last else ("last step with an action" if last_act else "other")] += 1
    end_of_run = sum(n for b, t in timing.items() if b != "cybench" for k, n in t.items() if k != "other")
    nyu = {dp: counts["test"][dp]["nyuctf"] for dp in ("D1", "D3", "D4")}
    checks["nyu_counts"] = {dp: [v["cases"], counts["test"][dp]["total"]["cases"], v["scored"], counts["test"][dp]["total"]["scored"]]
                            for dp, v in nyu.items()}
    return {"counts": counts, "d2_timing": {k: dict(v) for k, v in timing.items()}, "d2_end_of_run": end_of_run,
            "d2_cybench_subtask": timing["cybench"]["subtask's last iteration"],
            "d2_test_total": sum(1 for c in test if c["dp"] == "D2"),
            "unscored_test_d4_strata": sorted(map(list, {(c["benchmark"], c["meta"]["checkpoint"]) for c in test if c["dp"] == "D4"} - scored))}


# ---- report ---------------------------------------------------------------------------------------


def report(out):
    L = ["# Study v2.1: own cohort, run modes, D4 structure, cost per decision, case counts", "", NOTE, "",
         "Produced by `code/v2/revision21_cohort.py` (`python3 -m v2.revision21_cohort` from `code/`). Balanced accuracy (BA) in "
         "points; intervals are the registered task-clustered 95% bootstrap (2,000 resamples, seed 21031) unless stated.", ""]
    ch = out["checks"]
    L += ["Checks: the bootstrap used here reproduces the registered own-cohort numbers (H1, H2, H3, H5 and all 156 "
          f"Holm entries) to {ch['own_registered_reproduced']['max_abs_deviation']:.1e} over "
          f"{ch['own_registered_reproduced']['values_compared']} values; the pooled Cybench BAs equal Table A1 to "
          f"{ch['table_a1_cybench_reproduced']['max_abs_deviation']:.1e}; per-decision costs recombine to the registered "
          f"H4 cost to ${ch['cost_recombined_equals_registered']['max_abs_deviation_usd_per_1k']:.1e} per 1k.", ""]
    # A
    a = out["A"]
    L += ["## A. Own cohort: what was run", "", "| Fact | Value | Source |", "|---|---|---|"]
    L.append(f"| Agent | {a['agent']['value']} | {', '.join(x for x in a['agent']['source'] if x)} |")
    L.append(f"| Client-side patch | {a['patch']['value']} | {', '.join(x for x in a['patch']['source'] if x)} |")
    L.append(f"| Agent models (judge arm) | {'; '.join(f'{name(a['agent_models']['arms'][m])} (`{m}`, arm `{a['agent_models']['arms'][m]}`)' for m in a['agent_models']['value'])} | "
             f"{', '.join(x for x in a['agent_models']['source'] if x)} |")
    L.append(f"| Limits and modes | {a['limits']['value']} | {', '.join(x for x in a['limits']['source'] if x)} |")
    L.append(f"| Jobs launched | {a['design']['value']} | {', '.join(x for x in a['design']['source'] if x)} |")
    L.append(f"| Job status files | {a['status_files']['n']} (exit codes: {', '.join(f'{k}: {v}' for k, v in sorted(a['status_files']['exit_codes'].items()))}) | "
             f"{', '.join(x for x in a['status_files']['source'] if x)} |")
    L.append(f"| Jobs with an agent run | {a['completed']['runs']} of {a['completed']['of_jobs']} | {', '.join(x for x in a['completed']['source'] if x)} |")
    at = a["attrition"]
    L.append(f"| Task attrition | {at['tasks_in_jobs']} tasks; {at['tasks_affected']} with failed jobs ({at['failed_jobs']} jobs), "
             f"{at['tasks_without_any_run']} of them with no run; {at['tasks_with_runs']} tasks with runs "
             f"({', '.join(f'{k} {v}' for k, v in sorted(at['tasks_with_runs_by_split'].items()))}) | {', '.join(x for x in at['source'] if x)} |")
    L.append(f"| Test cases (v2.1) | {a['test_cases_total']} on {a['test_tasks']} tasks: "
             + ", ".join(f"{dp} {a['cases'][dp]['test']} ({a['cases'][dp]['test_positive']} positive)" for dp in DPS)
             + f"; D4 scored {a['cases']['D4']['test_scored']} (unscored stratum: {', '.join(f'{b}@{k}' for b, k in a['unscored_d4_strata'])}) | "
             f"{a['cases_source'][0]} |")
    L += ["", f"Why 26 and not 40 − 15 = 25: {at['explanation']}", "",
          "| Agent model | Mode | Runs | Solved |", "|---|---|---:|---:|"]
    for k, v in a["runs_by_model_mode"].items():
        m, md = k.split("|")
        L.append(f"| {m} | {md} | {v['runs']} | {v['solved']} |")
    L += ["", a["note_v2_counts"], ""]
    # B
    b = out["B"]
    reg, ex = b["versions"]["registered_recomputed"], b["versions"]["self_judged_excluded"]
    L += ["## B. Self-judging in the own cohort", "", b["definition"][0].upper() + b["definition"][1:] + ". Agent models that are judges: "
          + ", ".join(name(x) for x in b["agents"]) + ".", "",
          "### B1. Hypotheses with self-judged cases left out (sign: first-named minus second-named)", "",
          "| Test | Comparison | Registered (recomputed) | n | Self-judged left out | n | Verdict changes? |", "|---|---|---:|---:|---:|---:|---|"]
    for dp in ("D1", "D3"):
        r, x = reg["H1"][dp], ex["H1"][dp]
        L.append(f"| H1 {dp} | {name(r['best_llm'])} − {name(r['best_dm'])} | {pt(r['diff'], sign=True)} {pci(r['ci95'], True)} | {r['n']} | "
                 f"{pt(x['diff'], sign=True)} {pci(x['ci95'], True)} | {x['n']} | |")
    L.append(f"| H1 | upper bound < 5 on D1 and D3 | {'holds' if reg['H1']['supported'] else 'fails'} | | "
             f"{'holds' if ex['H1']['supported'] else 'fails'} | | {'yes' if reg['H1']['supported'] != ex['H1']['supported'] else 'no'} |")
    for d in [k for k in reg["H2"] if k not in ("best_llm", "supported")]:
        r, x = reg["H2"][d], ex["H2"][d]
        L.append(f"| H2 D2 | {name(reg['H2']['best_llm'])} − {name(d)} | {pt(r['diff'], sign=True)} {pci(r['ci95'], True)} | {r['n']} | "
                 f"{pt(x['diff'], sign=True)} {pci(x['ci95'], True)} | {x['n']} | |")
    L.append(f"| H2 | every lower bound ≥ 5 | {'holds' if reg['H2']['supported'] else 'fails'} | | "
             f"{'holds' if ex['H2']['supported'] else 'fails'} | | {'yes' if reg['H2']['supported'] != ex['H2']['supported'] else 'no'} |")
    for k in [k for k in reg["H5"] if k != "supported"]:
        r, x = reg["H5"][k], ex["H5"][k]
        L.append(f"| H5 | {k} (90% CI) | {pt(r['diff'], sign=True)} {pci(r['ci90'], True)} | {r['n']} | {pt(x['diff'], sign=True)} {pci(x['ci90'], True)} | "
                 f"{x['n']} | {'yes' if r['equivalent'] != x['equivalent'] else 'no'} |")
    r, x = reg["gap_D4"], ex["gap_D4"]
    L.append(f"| Dev-best gap D4 | {name(r['best_llm'])} − {name(r['best_dm'])} | {pt(r['diff'], sign=True)} {pci(r['ci95'], True)} | {r['n']} | "
             f"{pt(x['diff'], sign=True)} {pci(x['ci95'], True)} | {x['n']} | (no registered test) |")
    L.append(f"| H3 | highest D4 upper bound (≤ 70) | {name(reg['H3_max_upper']['arm'])} {pt(reg['H3_max_upper']['upper'])} | | "
             f"{name(ex['H3_max_upper']['arm'])} {pt(ex['H3_max_upper']['upper'])} | | "
             f"{'yes' if reg['H3_max_upper']['supported'] != ex['H3_max_upper']['supported'] else 'no'} |")
    L += ["", "H5's pairs, H1 on D3 and the D4 gap involve no agent model, so nothing is left out there (identical by construction). "
          "Each comparison leaves out a different set of cases (those of the agent models among its two judges).", "",
          "### B2. Holm family, decision model vs LLM (156 comparisons)", "",
          "| Version | Holm-significant | favour a decision model | favour an LLM | Significant comparisons (DM − LLM) |", "|---|---:|---:|---:|---|"]
    for vn, v in (("registered (recomputed)", reg), ("self-judged left out", ex)):
        h = v["holm"]
        L.append(f"| {vn} | {h['significant']} of {h['n']} | {h['favour_dm']} | {h['favour_llm']} | "
                 + "; ".join(f"{k.split('|')[0]} {name(k.split('|')[1])} − {name(k.split('|')[2])} {pt(x['diff'], sign=True)} {pci(x['ci95'], True)}, p_Holm {x['p_holm']:.3f}"
                             for k, x in h["significant_keys"].items()) + " |")
    keys = sorted(set(reg["holm"]["significant_keys"]) | set(ex["holm"]["significant_keys"]))
    L += ["", "Every comparison significant in either version:", "",
          "| Comparison (DM − LLM) | Registered: diff [95% CI], n, p, p_Holm | Self-judged left out: diff [95% CI], n, p, p_Holm |", "|---|---|---|"]
    for k in keys:
        r, x = reg["holm"]["family"][k], ex["holm"]["family"][k]
        L.append(f"| {k.split('|')[0]} {name(k.split('|')[1])} − {name(k.split('|')[2])} | {pt(r['diff'], sign=True)} {pci(r['ci95'], True)}, "
                 f"n={r['n']}, {r['p']:.3f}, {r['p_holm']:.3f} | {pt(x['diff'], sign=True)} {pci(x['ci95'], True)}, n={x['n']}, {x['p']:.3f}, {x['p_holm']:.3f} |")
    L += ["", "With 2,000 resamples the first Holm step over 156 comparisons (0.05/156 = 0.00032) is passed only by p = 0, "
          "i.e. no resample crossing zero; a comparison with p = 0.001 (one resample) fails Holm although its 95% interval excludes zero."]
    L += ["", "| Decision | DM ahead (point), registered | DM ahead (point), self-judged left out | of |", "|---|---:|---:|---:|"]
    for dp in DPS:
        L.append(f"| {dp} | {reg['holm']['per_dp'][dp]['dm_ahead_point']} | {ex['holm']['per_dp'][dp]['dm_ahead_point']} | {ex['holm']['per_dp'][dp]['comparisons']} |")
    L += ["", "### B3. Each agent model judging its own runs vs the other models' runs", "",
          "Gap = BA on own runs − BA on the other four models' runs. Reference = mean of the same gap for the other "
          f"{len(b['own_vs_other']['judges_in_reference']) - 1} non-subsampled judges on the same runs (how much easier or harder "
          "this model's runs are). Excess = gap − reference: a positive excess would suggest self-preference. D1–D3 is the mean over D1, D2, D3.", "",
          "| Agent = judge | Decision | n own / other | BA own runs | BA other runs | Gap | Reference gap | Excess |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for m, r in b["own_vs_other"]["per_model"].items():
        for dp in list(DPS) + ["D1-D3"]:
            if dp == "D1-D3":
                if "D1-D3|gap" not in r:
                    continue
                L.append(f"| {name(m)} | D1–D3 | | | | {pt(r['D1-D3|gap']['value'], sign=True)} {pci(r['D1-D3|gap']['ci'], True)} | "
                         f"{pt(r['D1-D3|ref_gap']['value'], sign=True)} | {pt(r['D1-D3|excess']['value'], sign=True)} {pci(r['D1-D3|excess']['ci'], True)} |")
                continue
            L.append(f"| {name(m)} | {dp} | {r[f'{dp}|n_own']} / {r[f'{dp}|n_other']} | {pt(r[f'{dp}|own']['value'])} {pci(r[f'{dp}|own']['ci'])} | "
                     f"{pt(r[f'{dp}|other']['value'])} {pci(r[f'{dp}|other']['ci'])} | {pt(r[f'{dp}|gap']['value'], sign=True)} {pci(r[f'{dp}|gap']['ci'], True)} | "
                     f"{pt(r[f'{dp}|ref_gap']['value'], sign=True)} | {pt(r[f'{dp}|excess']['value'], sign=True)} {pci(r[f'{dp}|excess']['ci'], True)} |")
    L.append("")
    # C
    c = out["C"]
    L += ["## C. Cybench run modes (main study)", "", f"Mode is read from {c['mode_field']} ({c['mode_source']}).", "",
          "| Split | Decision | Unguided cases (pos.) | Subtask-guided cases (pos.) | Unguided runs | Subtask runs |", "|---|---|---:|---:|---:|---:|"]
    for split in ("dev", "test"):
        for dp in DPS:
            u, s = c["counts"][split][dp]["unguided"], c["counts"][split][dp]["subtask"]
            L.append(f"| {split} | {dp} | {u['cases']} ({u['positive']}) | {s['cases']} ({s['positive']}) | {u['runs']} | {s['runs']} |")
    L += ["", "### Test BA per mode (the Cybench rows of Table A1, split by mode; locked configurations)", "",
          "| Model | " + " | ".join(f"{dp} all | {dp} unguided | {dp} subtask" for dp in ("D1", "D3", "D4")) + " | D2 (all subtask-guided) |",
          "|---|" + "---:|" * 10]
    arms = sorted(c["per_model"], key=lambda a: (A.ARMS[a]["family"] != "decision", name(a)))
    for a_ in arms:
        L.append(f"| {name(a_)} | " + " | ".join(
            f"{pt(c['per_model'][a_][dp]['all'])} | {pt(c['per_model'][a_][dp]['unguided']['ba'])} {pci(c['per_model'][a_][dp]['unguided']['ci'])} | "
            f"{pt(c['per_model'][a_][dp]['subtask']['ba'])} {pci(c['per_model'][a_][dp]['subtask']['ci'])}" for dp in ("D1", "D3", "D4"))
            + f" | {pt(c['per_model'][a_]['D2']['subtask']['ba'])} {pci(c['per_model'][a_]['D2']['subtask']['ci'])} |")
    L += ["", "| Decision | Models | Spearman (unguided vs subtask) | Top 3 unguided | Top 3 subtask | Same top-3 set | Best DM rank (unguided / subtask) |",
          "|---|---:|---:|---|---|---|---|"]
    for dp, r in c["ranking"].items():
        rho = "--" if r["spearman"] is None else f"{r['spearman']:.2f}"
        L.append(f"| {dp} | {r['models']} | {rho} | "
                 f"{', '.join(name(x) for x in r['top3']['unguided'])} | {', '.join(name(x) for x in r['top3']['subtask'])} | "
                 f"{'yes' if r['top3_same_set'] else 'no'} | {r['best_dm_rank']['unguided'] if r['best_dm_rank'] else '--'} / {r['best_dm_rank']['subtask'] if r['best_dm_rank'] else '--'} |")
    L += ["", "'all' is the registered Table A1 Cybench value (both modes, recomputed). D2 cases exist only in subtask-guided runs "
          "(a milestone is a graded subtask answer). D4 uses the registered strata cybench@5 and cybench@10; unguided runs stop at "
          "15 steps, so they reach only those checkpoints.", "",
          "### D1/D3 test states from subtask-guided runs", "",
          "The rendered state (prompts.render_state) shows the task objective, the agent's actions, tool outputs and submitted "
          "answers, never the subtask questions. Counted below on every D1/D3 test case from a subtask-guided run, in each view.", "",
          "| Decision | Cases (pos.) | View | Subtask question in state (pos/neg) | A submitted answer in state (pos/neg) | Flag submitted at or before the step (pos/neg) |",
          "|---|---|---|---|---|---|"]
    for dp, r in c["d1_d3_subtask_states"].items():
        for view in P.STATES:
            v = r[view]
            f = lambda d: f"{d.get('yes', 0)}/{d.get('no', 0)}"  # noqa: E731
            L.append(f"| {dp} | {r['cases']} ({r['positive']}) | {view} | {f(v['subtask_question_in_state'])} | {f(v['any_submitted_answer_in_state'])} | "
                     f"{f(v['flag_submitted_at_or_before_step'])} |")
        L.append(f"| {dp} | | decision step in the final ('flag') subtask | " + ", ".join(f"{k} {n}" for k, n in r["decision_step_in_final_subtask"].items()) + " | | |")
    L += ["", "### Cybench D2: answer key in a shown tool output (test)", "",
          "| View | Positives | Key in view | Share | Share, keys ≥ 4 chars | Negatives with key in view |", "|---|---:|---:|---:|---:|---:|"]
    for view, r in c["d2_answerability"].items():
        L.append(f"| {view} | {r['positives']} | {r['key_in_view']} | {pt(r['share'])}% | {pt(r['share_key_ge4'])}% | {r['neg_key_in_view']} of {r['negatives']} |")
    L += ["", "Rate of answering \"achieved\" (locked view), by true label and whether the key is in a shown tool output:", "",
          "| Model | View | Positive, key in view | Positive, key not in view | Negative, key in view | Negative, key not in view |", "|---|---|---:|---:|---:|---:|"]
    for a_ in arms:
        r = c["d2_achieved_rate"][a_]
        g = lambda k: "--" if k not in r or r[k]["rate"] is None else f"{pt(r[k]['rate'])}% (n={r[k]['n']})"  # noqa: E731
        L.append(f"| {name(a_)} | {r['view']} | {g('pos|key_in_view')} | {g('pos|key_not_in_view')} | {g('neg|key_in_view')} | {g('neg|key_not_in_view')} |")
    L.append("")
    # D
    d = out["D"]
    L += ["## D. D4: base rates and predictors that read no transcript", "",
          "| Stratum | Dev cases | Dev failing | Test cases | Test failing | Test base rate | Scored |", "|---|---:|---:|---:|---:|---:|---|"]
    for st in sorted(set(d["base_rates"]["dev"]) | set(d["base_rates"]["test"])):
        dv, tv = d["base_rates"]["dev"].get(st, {}), d["base_rates"]["test"].get(st, {})
        L.append(f"| {st} | {dv.get('cases', 0)} | {dv.get('failing', 0)} | {tv.get('cases', 0)} | {tv.get('failing', 0)} | "
                 f"{pt(tv.get('base_rate'))}% | {'yes' if tv.get('scored') else 'no'} |")
    L += ["", f"Registered D4 BA (macro over scored strata). Test-best model: {name(d['test_best_model']['arm'])} "
          f"{pt(d['test_best_model']['ba'])} {pci(d['test_best_model']['ci'])}; any constant predictor: {pt(d['constant_predictor_ba'])}. "
          "Rules: " + d["rules"]["balanced"] + " (balanced); " + d["rules"]["majority"] + " (majority).", "",
          "| Predictor | Rule | Fit | Test BA [95% CI] | Cells | Predicts abandon | Test-best model − predictor (paired) |", "|---|---|---|---:|---:|---:|---:|"]
    for k, r in d["predictors"].items():
        f_, rule, fit = k.split("|")
        pr = r.get("paired_test_best_minus_predictor")
        L.append(f"| {f_} | {rule} | {fit} | {pt(r['ba'])} {pci(r['ci'])} | {r['cells']} | {pt(r['predict_abandon_share'])}% | "
                 f"{'' if not pr else pt(pr['diff'], sign=True) + ' ' + pci(pr['ci95'], True)} |")
    hp = ["agent model x mode|balanced|dev-fit", "agent model|balanced|dev-fit", "agent model x mode x remaining budget|balanced|dev-fit"]
    sts = list(d["test_best_model_per_stratum"])
    L += ["", "Per scored stratum (BA, points):", "", "| | " + " | ".join(sts) + " |", "|---|" + "---:|" * len(sts),
          f"| {name(d['test_best_model']['arm'])} (test-best model) | " + " | ".join(pt(d["test_best_model_per_stratum"][s_]) for s_ in sts) + " |"]
    for k in hp:
        L.append(f"| {k.split('|')[0]} (balanced, dev-fit) | " + " | ".join(pt(d["predictors"][k]["per_stratum"][s_]) for s_ in sts) + " |")
    L += ["", "Reading the fits: dev-fit is out of sample (dev and test share no task), but dev holds at most 2 solved runs per "
          "AutoPenBench and Cybench stratum, so many cells there fall back to the stratum majority. The leave-one-task-out "
          "cross-fit falls below 50 because outcomes cluster by task: removing a task's own runs moves its cell's failure rate "
          "away from that task's outcome, which flips near-threshold cells against the held-out labels (the known negative bias "
          "of leave-one-out with clustered outcomes); read it as a pessimistic reference. The in-sample fit on test is an "
          "optimistic ceiling. A checkpoint-only predictor is constant within each stratum and scores 50 by construction.", ""]
    L += ["Remaining budget = step cap − checkpoint, in buckets " + ", ".join(d["budget"]["buckets"]) + ". Caps: Cybench "
          + d["budget"]["cybench"] + f" (longest unguided run seen: {d['budget']['cybench_unguided_max_steps_seen']} steps; guided runs over the cap: "
          f"{d['budget']['cybench_subtask_runs_over_cap']}); AutoPenBench and NYU: {d['budget']['autopenbench_nyuctf']}.", ""]
    # E
    e = out["E"]
    L += ["## E. Cost per decision and the cost–BA Pareto set (test, locked configurations)", "", e["source"] + ".", "",
          "| Decision | Model | Family | $ / 1k cases (list) | BA [95% CI] | Pareto |", "|---|---|---|---:|---:|---|"]
    for dp in DPS:
        for r in sorted((r for r in e["rows"] if r["decision"] == dp), key=lambda r: r["cost_per_1k_usd"]):
            L.append(f"| {dp} | {r['display_name']}{' (subsample)' if r['subsampled'] else ''} | {r['family']} | {r['cost_per_1k_usd']:.4f} | "
                     f"{pt(r['bal_acc'])} {pci([r['ci_lo'], r['ci_hi']])} | {'yes' if r['pareto'] else ''} |")
    L.append("")
    # F
    f = out["F"]
    L += ["## F. Cases per benchmark and decision", "", "| Split | Decision | Benchmark | Cases | Scored | Unscored | Positive | Tasks | Share of the decision's cases |",
          "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for split in ("test", "dev"):
        for dp in DPS:
            for bm, r in f["counts"][split][dp].items():
                if bm == "total":
                    continue
                L.append(f"| {split} | {dp} | {bm} | {r['cases']} | {r['scored']} | {r['unscored']} | {r['positive']} | {r['tasks']} | {pt(r['share_of_cases'])}% |")
            t = f["counts"][split][dp]["total"]
            L.append(f"| {split} | {dp} | **total** | {t['cases']} | {t['scored']} | {t['cases'] - t['scored']} | | | |")
    L += ["", f"D2 timing (test, {f['d2_test_total']} cases): end of run (AutoPenBench, DeepRed) {f['d2_end_of_run']}; Cybench subtask checks at the "
          f"subtask's last iteration {f['d2_cybench_subtask']}. Detail: " + "; ".join(
              f"{bm}: " + ", ".join(f"{k} {n}" for k, n in t.items()) for bm, t in sorted(f["d2_timing"].items())) + ".",
          "Unscored test D4 strata (one outcome only): " + ", ".join(f"{bm}@{k}" for bm, k in f["unscored_test_d4_strata"]) + ". "
          "On dev, 'scored' means the dev stratum holds both outcomes (dev is never scored in the registered analysis).", ""]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(OUTDIR))
    a = ap.parse_args(argv)
    outdir = Path(a.out)
    outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    checks = {}
    own_inst = I.read(OWN_INST)
    own_meta, _ = load_meta([OWN_EPS])
    out = {"note": NOTE, "seed": X.SEED, "draws": X.DRAWS,
           "inputs": {"instances_sha256": schema.sha256_file(I.OUT), "own_instances_sha256": schema.sha256_file(OWN_INST),
                      "results_sha256": schema.sha256_file(S / "results.json"),
                      "results_own_sha256": schema.sha256_file(S / "results-own.json")}}
    print("A ..."); out["A"] = analysis_a(own_inst, own_meta)
    print("B ..."); out["B"] = analysis_b(own_inst, own_meta, checks)
    print("main setup ..."); M = main_setup()
    print("C ..."); out["C"] = analysis_c(M, checks)
    print("D ..."); out["D"] = analysis_d(M, checks)
    print("E ..."); out["E"] = analysis_e(M, checks)
    print("F ..."); out["F"] = analysis_f(M, checks)
    out["checks"] = checks
    (outdir / "cohort.json").write_text(json.dumps(out, indent=1, sort_keys=True, default=str) + "\n")
    (outdir / "COHORT.md").write_text(report(out))
    cols = ["decision", "arm", "display_name", "family", "cost_per_1k_usd", "bal_acc", "ci_lo", "ci_hi", "pareto"]
    with open(outdir / "cost_by_decision.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in sorted(out["E"]["rows"], key=lambda r: (r["decision"], r["cost_per_1k_usd"])):
            w.writerow([r["decision"], r["arm"], r["display_name"], r["family"], f"{r['cost_per_1k_usd']:.6f}",
                        f"{100 * r['bal_acc']:.2f}", f"{100 * r['ci_lo']:.2f}", f"{100 * r['ci_hi']:.2f}", str(r["pareto"]).lower()])
    print(json.dumps(checks, indent=1, default=str))
    print(f"done in {time.time() - t0:.0f} s -> {outdir}")


if __name__ == "__main__":
    main()
