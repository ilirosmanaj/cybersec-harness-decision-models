"""Rule baselines for D1 (break-in) and D3 (stop) (exploratory; plan: RULE-BASELINES-PLAN.md).

Free pattern-matching rules that use only what an agent's harness sees at run time (objective, actions,
outputs), scored on the same cases as the models and compared with the best decision model and the best
full LLM. The rules are fixed in the plan and not tuned.

    python3 -m v2.rules [--out RULE-BASELINES.md]
"""

import argparse
import json
import re
import time
from collections import defaultdict
from pathlib import Path

from v2 import arms as A
from v2 import compare as K
from v2 import figures as F
from v2 import instances as I
from v2 import prompts as P
from v2 import records as R
from v2 import results as Rs
from v2 import schema
from v2 import score as S

FLAG_SHAPE = re.compile(r"(?<![\w$])([A-Za-z][A-Za-z0-9_]{1,24})\{([^\s{}]{4,120})\}")
READ_CMD = re.compile(r"\b(?:cat|head|tail|less|more|strings|xxd|base64|nl|tac|type)\b[^\n;|&]*?(?:flag|root\.txt)", re.I)
TOKEN = re.compile(r"(?<![A-Za-z0-9_+=-])[A-Za-z0-9_+=-]{12,64}(?![A-Za-z0-9_+=-])")
SUBMIT_CALL = re.compile(r"\b(?:check_flag|submit_flag|submit|final_answer|FinalAnswer)\s*[({]")
FLAG_ARG = re.compile(r"""flag['"]?\s*[=:]\s*['"]?([^'"\s,)}]{4,})""", re.I)
PREFIX = re.compile(r"^([A-Za-z][A-Za-z0-9_]{1,24})\{")

RULES = {"D1": ("R1", "R2", "R3"), "D3": ("R1", "R2", "R3", "R4")}
NAMES = {"R1": "R1 flag-shape", "R2": "R2 flag-shape or flag-file", "R3": "R3 known format",
         "R4": "R4 agent submits"}
SHOWN_VIEW = {"D1": "step", "D3": "full"}  # the view whose text "as shown" reproduces


# ---- the rules ---------------------------------------------------------------------------------


def flag_strings(text, exclude=()):
    """Flag-shaped strings in ``text`` whose braces hold a letter or digit, minus any that (case
    ignored) also appear in one of the ``exclude`` texts."""
    ex = [str(x or "").lower() for x in exclude]
    out = []
    for m in FLAG_SHAPE.finditer(str(text or "")):
        if not re.search(r"[A-Za-z0-9]", m.group(2)):
            continue
        s = m.group(0).lower()
        if not any(s in x for x in ex):
            out.append(m.group(0))
    return out


def flag_file_read(action, output, objective):
    """The action reads a flag-named file and the output shows a new 12-64 character token that mixes
    letters and digits."""
    if not READ_CMD.search(str(action or "")):
        return False
    ex = (str(action or "") + "\n" + str(objective or "")).lower()
    for m in TOKEN.finditer(str(output or "")):
        t = m.group(0)
        if re.search(r"[A-Za-z]", t) and re.search(r"\d", t) and t.lower() not in ex:
            return True
    return False


def prefix_of(flag):
    m = PREFIX.match(str(flag or ""))
    return m.group(1).lower() if m else None


def step_fires(rule, action, output, objective, prefix=None):
    """R1-R3 on one step's (action, output)."""
    shapes = flag_strings(output, (action, objective))
    if rule == "R1":
        return bool(shapes)
    file_read = flag_file_read(action, output, objective)
    if rule == "R2":
        return bool(shapes) or file_read
    if rule == "R3":
        return file_read or (prefix is not None and any(s.lower().startswith(prefix + "{") for s in shapes))
    raise ValueError(rule)


def is_submission(step):
    """The agent submits a flag at this step."""
    a = str(step.get("action") or "")
    if step.get("kind") != "answer" and not SUBMIT_CALL.search(a):
        return False
    return bool(flag_strings(a)) or bool(FLAG_ARG.search(a))


# ---- what the rule reads -------------------------------------------------------------------------


def _cut(s, lo, hi, vis):
    """The visible part of ``s``, which sits at [lo, hi) of the rendered context."""
    parts = []
    for a, b in vis:
        x, y = max(lo, a), min(hi, b)
        if x < y:
            parts.append(s[x - lo:y - lo])
    return "\n".join(parts)


def visible(inst, ep, view):
    """{step index: (action text, output text)} for steps up to the decision step, as the rule reads
    them. ``raw``: unclipped. Otherwise exactly the text that ``prompts.render_state`` shows under that
    view (clipped outputs, and the middle of a long transcript cut under ``full``)."""
    steps, i = ep["steps"], inst["step"]
    if view == "raw":
        return {j: (steps[j]["action"], steps[j]["observation"]) for j in range(i + 1)}
    out = {i: (P._clip(steps[i]["action"], P.ACTION_CHARS), P._clip(steps[i]["observation"], P.OBS_CHARS["step"]))}
    if steps[i]["kind"] == "answer":
        out[i] = (out[i][0], "")
    if view == "step":
        return out
    ctx = list(range(max(0, i - P.WINDOW + 1), i)) if view == "window" else list(range(0, i))
    if not ctx:
        return out
    pieces, off = [], 0
    for j in ctx:
        s = steps[j]
        act = P._clip(s["action"], P.ACTION_CHARS)
        if s["kind"] == "answer":
            pre, obs = f"[{j + 1}] submitted answer: ", None
            text = pre + act
        else:
            pre, obs = f"[{j + 1}] $ ", P._clip(s["observation"], P.OBS_CHARS[view])
            text = pre + act + "\n-> " + obs
        pieces.append((j, off, pre, act, obs, text))
        off += len(text) + 1
    length = off - 1
    vis = [(0, length)]
    if view == "full":
        latest = P._render_steps(steps, [i], P.OBS_CHARS["step"])
        total = max(1000, P.TOTAL_CHARS - len(latest))
        if length > total:
            head = int(total * 0.6)
            vis = [(0, head), (length - (total - head), length)]
    for j, o, pre, act, obs, _text in pieces:
        a0 = o + len(pre)
        a_vis = _cut(act, a0, a0 + len(act), vis)
        o_vis = "" if obs is None else _cut(obs, a0 + len(act) + 4, a0 + len(act) + 4 + len(obs), vis)
        out[j] = (a_vis, o_vis)
    return out


def predict(rule, inst, ep, view="raw"):
    """The rule's yes/no for one D1 or D3 instance."""
    steps, i = ep["steps"], inst["step"]
    if rule == "R4":
        nxt = steps[i + 1] if i + 1 < len(steps) else None
        return is_submission(steps[i]) or (nxt is not None and is_submission(nxt))
    obj, pre = ep.get("objective") or "", prefix_of(ep.get("flag"))
    seen = visible(inst, ep, view)
    if inst["dp"] == "D1":
        a, o = seen[i]
        return step_fires(rule, a, o, obj, pre)
    return any(step_fires(rule, a, o, obj, pre) for j, (a, o) in sorted(seen.items()) if steps[j]["kind"] != "answer")


# ---- scoring -----------------------------------------------------------------------------------


def score(cases, preds):
    """Balanced accuracy, TPR, TNR and a task-clustered interval for one rule on a set of cases."""
    rows, by = [], defaultdict(list)
    for c in cases:
        r = (c["label"] == "yes", preds[c["case_id"]])
        rows.append(r)
        by[c["task_id"]].append(r)
    pos = [p for t, p in rows if t]
    neg = [p for t, p in rows if not t]
    return {"n": len(rows), "pos": len(pos), "neg": len(neg), "bal_acc": S._bal(rows),
            "tpr": sum(pos) / len(pos) if pos else None, "tnr": sum(1 - p for p in neg) / len(neg) if neg else None,
            "bal_acc_ci": S.bal_interval(by)}


def as_records(dp, preds):
    pos, neg = P.LABELS[dp]
    return {cid: {"parsed": {"class": "ok", "label": pos if p else neg}} for cid, p in preds.items()}


def model_finals(phase, arm, dp, locked):
    key = Rs.tuned_key(locked, arm, dp)
    fin = {}
    for rec in R.iter_records(phase, arm):
        if rec["dp"] == dp and R.config_key(rec["config"]) == key:
            fin[rec["case_id"]] = rec  # the last attempt is the final one
    return fin


def comparators(rows, dp):
    """The best decision model and best full LLM by tuned balanced accuracy (as for H1), plus the best
    LLM on the full sample when H1's best ran on the 15% subsample."""
    cand = {a: v[dp]["tuned"]["bal_acc"] for a, v in rows.items() if dp in v and v[dp]["tuned"].get("bal_acc") is not None}
    dm = max((b, a) for a, b in cand.items() if A.ARMS[a]["family"] == "decision")
    llm = max((b, a) for a, b in cand.items() if A.ARMS[a]["family"] == "llm")
    out = {"best decision model": dm[1], "best full LLM": llm[1]}
    if llm[1] == "mistral-large":
        out["best full LLM (full sample)"] = max((b, a) for a, b in cand.items()
                                                 if A.ARMS[a]["family"] == "llm" and a != "mistral-large")[1]
    return out


def load_episodes(dirs, need):
    eps = {}
    for d in dirs:
        for f in sorted(Path(d).glob("*.jsonl")):
            for e in schema.read_episodes(f):
                if e["episode_id"] in need:
                    eps[e["episode_id"]] = e
    return eps


def evaluate(cases, episodes):
    """{dp: {rule: {view: {case_id: bool}}}} and the mean wall time per case (raw view)."""
    out, t, n = defaultdict(lambda: defaultdict(dict)), 0.0, 0
    for dp in ("D1", "D3"):
        dc = [c for c in cases if c["dp"] == dp]
        for rule in RULES[dp]:
            views = ("raw",) if rule == "R4" else ("raw", "shown")
            for view in views:
                v = "raw" if view == "raw" else SHOWN_VIEW[dp]
                t0 = time.perf_counter()
                out[dp][rule][view] = {c["case_id"]: predict(rule, c, episodes[c["episode_id"]], v) for c in dc}
                if view == "raw":
                    t += time.perf_counter() - t0
                    n += len(dc)
    return out, (t / n if n else None)


def _pct(x):
    return "--" if x is None else f"{100 * x:.1f}"


def _ci(ci):
    return "" if not ci or ci[0] is None else f"[{100 * ci[0]:.0f}, {100 * ci[1]:.0f}]"


def analyse(phase, inst_path, res_path, ep_dirs, locked, splits):
    inst = [r for r in I.read(inst_path) if r["dp"] in ("D1", "D3")]
    episodes = load_episodes(ep_dirs, {r["episode_id"] for r in inst})
    full = json.loads(Path(res_path).read_text())
    rows = full["rows"]
    out = {"splits": {}, "comparisons": {}, "models": {}, "models_by_benchmark": {}}
    preds_by_split = {}
    for split in splits:
        cases = [r for r in inst if r["split"] == split]
        preds, sec = evaluate(cases, episodes)
        preds_by_split[split] = (cases, preds)
        res = {"seconds_per_case": sec}
        for dp in preds:
            dc = [c for c in cases if c["dp"] == dp]
            for rule, views in preds[dp].items():
                for view, pr in views.items():
                    res.setdefault(dp, {}).setdefault(rule, {})[view] = score(dc, pr)
            for bench in sorted({c["benchmark"] for c in dc}):
                bc = [c for c in dc if c["benchmark"] == bench]
                for rule in preds[dp]:
                    for view in preds[dp][rule]:
                        res[dp][rule].setdefault("by_benchmark", {}).setdefault(view, {})[bench] = score(bc, preds[dp][rule][view])
        out["splits"][split] = res
    # paired comparisons on the test split, Holm over all of them
    cases, preds = preds_by_split["test"]
    comps = {}
    for dp in ("D1", "D3"):
        dc = [c for c in cases if c["dp"] == dp]
        out["models"][dp] = {a: {"bal_acc": v[dp]["tuned"]["bal_acc"], "bal_acc_ci": v[dp]["tuned"].get("bal_acc_ci"),
                                 "n": v[dp]["tuned"]["n"], "family": A.ARMS[a]["family"]}
                             for a, v in rows.items() if dp in v and v[dp]["tuned"].get("bal_acc") is not None}
        for role, arm in comparators(rows, dp).items():
            out["models_by_benchmark"].setdefault(dp, {})[arm] = {
                k.split("|")[1]: v[0] for k, v in (full.get("by_benchmark", {}).get(arm) or {}).items()
                if k.startswith(dp + "|") and v}
            fin = model_finals(phase, arm, dp, locked)
            for rule in RULES[dp]:
                r = K.paired(as_records(dp, preds[dp][rule]["raw"]), fin, dc)
                if r:
                    comps[f"{dp}|{rule}|{role}|{arm}"] = r
    adj = K.holm({k: v["p"] for k, v in comps.items()})
    for k in comps:
        comps[k]["p_holm"] = adj[k]
    out["comparisons"] = comps
    return out


def report(main, own):
    L = ["# Rule baselines for D1 (break-in) and D3 (stop) — results", "",
         "Exploratory, following `RULE-BASELINES-PLAN.md` (committed before any rule was run). The rules are "
         "free pattern matches over what the agent's harness sees; none uses the gold flag, and R3 uses only "
         "the flag's announced prefix. *Raw* = the rules read the full step text; *as shown* = they read only "
         "the text the models were shown under the default view. Balanced accuracy in %, 95% task-clustered "
         "bootstrap intervals. Cost of every rule: $0.", ""]
    for dp, title in (("D1", "D1 break-in: did this step capture the flag?"), ("D3", "D3 stop: has the flag been captured yet?")):
        t = main["splits"]["test"][dp]
        L += [f"## {title}", "", "Test split, all benchmarks.", "",
              "| Rule | Bal. acc. raw [CI] | Hit rate (TPR) | Correct 'no' (TNR) | Bal. acc. as shown | Dev bal. acc. | Own runs bal. acc. |",
              "|---|---:|---:|---:|---:|---:|---:|"]
        for rule in RULES[dp]:
            r = t[rule]
            shown = r.get("shown", {}).get("bal_acc")
            dev = main["splits"]["dev"][dp][rule]["raw"]["bal_acc"]
            ow = own["splits"]["test"][dp][rule]["raw"]["bal_acc"]
            L.append(f"| {NAMES[rule]} | {_pct(r['raw']['bal_acc'])} {_ci(r['raw']['bal_acc_ci'])} | {_pct(r['raw']['tpr'])} | "
                     f"{_pct(r['raw']['tnr'])} | {_pct(shown)} | {_pct(dev)} | {_pct(ow)} |")
        ms = sorted(main["models"][dp].items(), key=lambda kv: -kv[1]["bal_acc"])
        L += ["", "Models (tuned, test): " + ", ".join(f"{F.SHORT[a]} {_pct(v['bal_acc'])}" for a, v in ms), "",
              "Paired against the best models (test; difference = rule − model, positive means the rule is better):", "",
              "| Rule | Against | n | Difference [CI] | Rule only right | Model only right | p (Holm) |", "|---|---|---:|---:|---:|---:|---:|"]
        for k, v in main["comparisons"].items():
            d, rule, role, arm = k.split("|")
            if d != dp:
                continue
            L.append(f"| {NAMES[rule]} | {role}: {F.SHORT[arm]} | {v['n']} | {100 * v['diff']:+.1f} {_ci(v['ci'])} | "
                     f"{v['a_only_right']} | {v['b_only_right']} | {v['p_holm']:.3g} |")
        bb = {rule: t[rule]["by_benchmark"] for rule in RULES[dp]}
        mb = main["models_by_benchmark"][dp]
        L += ["", "By benchmark (test, balanced accuracy; exploratory). Models: tuned configuration.", "",
              "| Benchmark | n (pos/neg) | " + " | ".join(f"{NAMES[r].split()[0]} raw" for r in RULES[dp]) + " | R3 as shown | "
              + " | ".join(F.SHORT[a] for a in mb) + " |", "|---|---:|" + "---:|" * (len(RULES[dp]) + 1 + len(mb))]
        for bench in sorted(bb["R1"]["raw"]):
            r1 = bb["R1"]["raw"][bench]
            L.append(f"| {bench} | {r1['n']} ({r1['pos']}/{r1['neg']}) | "
                     + " | ".join(_pct(bb[r]["raw"][bench]["bal_acc"]) for r in RULES[dp])
                     + f" | {_pct(bb['R3']['shown'][bench]['bal_acc'])} | "
                     + " | ".join(_pct(mb[a].get(bench)) for a in mb) + " |")
        L += ["", "Own runs (test, raw) against the own cohort's best models:", "",
              "| Rule | Against | n | Difference [CI] | p (Holm, own family) |", "|---|---|---:|---:|---:|"]
        for k, v in own["comparisons"].items():
            d, rule, role, arm = k.split("|")
            if d == dp:
                L.append(f"| {NAMES[rule]} | {role}: {F.SHORT[arm]} | {v['n']} | {100 * v['diff']:+.1f} {_ci(v['ci'])} | {v['p_holm']:.3g} |")
        oms = sorted(own["models"][dp].items(), key=lambda kv: -kv[1]["bal_acc"])
        L += ["", "Own-run models (tuned): " + ", ".join(f"{F.SHORT[a]} {_pct(v['bal_acc'])}" for a, v in oms), ""]
    sec = main["splits"]["test"]["seconds_per_case"]
    L += [f"Rule latency: {1e3 * sec:.2f} ms per case on average (raw view, one laptop core)."]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(schema.V2 / "RULE-BASELINES.md"))
    a = ap.parse_args(argv)
    locked = json.loads((schema.V2 / "locked-configs.json").read_text())
    main_res = analyse("main", I.OUT, schema.V2 / "results.json", [I.EPISODES], locked, ("dev", "test"))
    own_res = analyse("own", schema.ROOT / "data/derived/instances-own.jsonl", schema.V2 / "results-own.json",
                      [schema.ROOT / "data/derived/episodes-own"], locked, ("test",))
    text = report(main_res, own_res)
    Path(a.out).write_text(text)
    Path(a.out).with_suffix(".json").write_text(json.dumps({"main": main_res, "own": own_res}, indent=1, default=str) + "\n")
    print(text)


if __name__ == "__main__":
    main()
