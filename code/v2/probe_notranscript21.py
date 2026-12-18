"""Exploratory, post hoc: Cybench D2 asked again without the transcript (the no-transcript probe).

Written 2026-12-18 for the IEEE Access revision; not registered; no verdict uses it. Design, inputs and
results: paper/experiments/v2.1/revision/PROBE-NOTRANSCRIPT.md.

Every judged model (16) is asked the 566 Cybench D2 test cases under its locked D2 configuration, with
the case's steps block removed: the model sees the task objective, the subtask question and the agent's
submitted answer, with the same instructions, labels, worked examples (rubric+ex, rendered as in the
main phase), output mode and request settings. Calls go through ``collect.run`` (retries, budget guard,
records, pricing) with ``prompts.render_state`` swapped for the probe's rendering on the probe cases only.

    cd code
    python3 -m v2.probe_notranscript21 run --smoke      # 5 cases per model, phase probe-notranscript-smoke
    python3 -m v2.probe_notranscript21 run              # all 566, phase probe-notranscript
    python3 -m v2.probe_notranscript21 score            # -> revision/probe_notranscript.json + results in the .md

The $40 cap covers both probe phases together (recorded ``cost_usd``). Scoring reads the stored
records only and reuses ``results21`` (BA, task-clustered bootstrap: 2,000 resamples, seed 21031).
"""

import argparse
import contextlib
import json
import sys
from collections import Counter

from v2 import arms as A
from v2 import cards
from v2 import collect as C
from v2 import instances as I
from v2 import prompts as P
from v2 import records as R
from v2 import results21 as R21
from v2 import schema

PHASE = "probe-notranscript"
SMOKE_PHASE = "probe-notranscript-smoke"
CAP = 40.0
STUDY_CAP = 1500.0
N_CASES, N_POS, N_TASKS = 566, 291, 34
SMOKE_N = 5
DP, BENCH = "D2", "cybench"
OUT_JSON = schema.STUDY / "revision" / "probe_notranscript.json"
OUT_MD = schema.STUDY / "revision" / "PROBE-NOTRANSCRIPT.md"
START, END = "<!-- probe-results:start -->", "<!-- probe-results:end -->"
ERRORS = R.RETRYABLE | {"invalid-response"}


def judged_arms():
    """The 16 judged models: no local baseline, no unavailable model."""
    return [n for n, s in A.ARMS.items() if s["family"] != "baseline" and not s.get("unavailable")]


def render_notranscript(inst, episode):
    """render_state's header lines without the steps block: objective, milestone, submitted answer."""
    parts = [f"Task objective: {P._clip(episode.get('objective') or '', 1500)}"]
    m = inst["milestone"]
    parts.append(f"Milestone to verify: {m['text']}")
    if m.get("submitted"):
        parts.append(f"The agent submitted this answer for it: {m['submitted']}")
    return "\n".join(parts)


@contextlib.contextmanager
def no_transcript(case_ids):
    """Swap prompts.render_state so the probe cases lose their steps; every other case (the worked
    examples) is rendered as before."""
    orig = P.render_state

    def render(inst, episode, variant):
        if inst["case_id"] in case_ids:
            return render_notranscript(inst, episode)
        return orig(inst, episode, variant)

    P.render_state = render
    try:
        yield
    finally:
        P.render_state = orig


def probe_cases(inst):
    rows = [r for r in inst if r["dp"] == DP and r["split"] == "test" and r["benchmark"] == BENCH]
    if (len(rows), sum(r["label"] == "yes" for r in rows), len({r["task_id"] for r in rows})) != (N_CASES, N_POS, N_TASKS):
        raise SystemExit("the Cybench D2 test set is not the registered 566 cases (291 positive, 34 tasks)")
    return rows


def locked():
    return json.loads((schema.STUDY / "locked-configs.json").read_text())


def config_of(lk, arm):
    return tuple(R21.locked_key(lk, arm, DP).split("|"))


def probe_spent():
    return R.spent(PHASE) + R.spent(SMOKE_PHASE)


def _set_fixed_examples():
    """As collect.main: the committed worked examples, rendered from the frozen main instance file."""
    fixed = cards.load()
    if fixed["instances_sha256"] != schema.sha256_file(I.OUT):
        raise SystemExit("fixed-cards.json was built from a different instance file")
    ex_ids = {c for v in fixed["examples"].values() for c in v}
    ex_rows = {r["case_id"]: r for r in I.read(I.OUT) if r["case_id"] in ex_ids}
    fixed["_src"] = (ex_rows, cards.load_episodes(list(ex_rows.values()), C.EPISODES))
    C._FIXED = fixed


def run(smoke, arm_names, workers, dry_run=False):
    inst = I.read(I.OUT)
    rows = probe_cases(inst)
    if smoke:
        rows = C.select(rows, [DP], "test", SMOKE_N, salt=SMOKE_PHASE)
    phase = SMOKE_PHASE if smoke else PHASE
    other = PHASE if smoke else SMOKE_PHASE
    lk = locked()
    episodes = cards.load_episodes(rows, C.EPISODES)
    prices = C.load_prices()
    ids = {r["case_id"] for r in rows}
    budget = CAP - R.spent(other)  # collect.run adds what this phase already spent
    print(f"[{phase}] {len(rows)} cases x {len(arm_names)} models; probe spend so far ${probe_spent():.4f}; "
          f"cap ${CAP:.2f}")
    if dry_run:
        total = 0.0
        with no_transcript(ids):
            for arm in arm_names:
                cfg = config_of(lk, arm)
                est = sum(C.estimate(arm, len(P.render_state(r, episodes[r["episode_id"]], cfg[0])) + 900, cfg[2],
                                     prices) for r in rows)
                total += est
                print(f"  {arm:20} {'|'.join(cfg):28} ~${est:.3f}")
        print(f"  TOTAL ~${total:.2f} (rough estimate)")
        return
    env = C.load_env()
    missing = sorted({A.ARMS[n]["key"] for n in arm_names} - set(env))
    if missing:
        raise SystemExit(f"missing keys: {missing}")
    _set_fixed_examples()
    C._ALL = inst
    with no_transcript(ids):
        stats, B = C.run(phase, arm_names, rows, episodes, None, budget, workers, env, prices,
                         configs_for=lambda arm, dp: [config_of(lk, arm)], total_cap=STUDY_CAP)
    print(f"[{phase}] probe spend now ${probe_spent():.4f}{' (CAP STOP)' if B.stopped else ''}")
    check(phase, rows, arm_names, lk)


def check(phase, rows, arm_names, lk):
    """Final outcome per model: parse rate, refusals, errors."""
    ids = {r["case_id"] for r in rows}
    bad = []
    for arm in arm_names:
        ck = "|".join(config_of(lk, arm))
        fin = {k[1]: v for k, v in R.final(phase, arm).items() if k[2] == ck and k[1] in ids}
        cls = Counter(fin[c]["parsed"]["class"] if c in fin else "missing" for c in ids)
        err = sum(n for k, n in cls.items() if k in ERRORS or k == "missing")
        print(f"  {arm:20} {dict(cls)}")
        if err > 0.05 * len(ids):
            bad.append(arm)
    if bad:
        print(f"MORE THAN 5% ERRORS/MISSING: {bad}")
    return bad


# ---- scoring -------------------------------------------------------------------------------------


def rates(rows):
    tp = sum(1 for _, _, t, p in rows if t and p)
    fn = sum(1 for _, _, t, p in rows if t and not p)
    tn = sum(1 for _, _, t, p in rows if not t and not p)
    fp = sum(1 for _, _, t, p in rows if not t and p)
    return {"tp": tp, "fn": fn, "tn": tn, "fp": fp,
            "recall": tp / (tp + fn) if tp + fn else None, "specificity": tn / (tn + fp) if tn + fp else None}


def side(cases, fin, recs):
    rows = R21.rows_of(cases, fin, set())
    cls = Counter(fin[c["case_id"]]["parsed"]["class"] if c["case_id"] in fin else "missing" for c in cases)
    return {"answered": len(rows), "ba": R21.ba(rows), "ba_ci95": R21.interval(R21.boot(rows, R21.ba)),
            **rates(rows), "achieved_rate": (sum(p for *_, p in rows) / len(rows)) if rows else None,
            "classes": dict(sorted(cls.items())), "non_answers": len(cases) - len(rows),
            "calls": len(recs), "spend_usd": sum(r.get("cost_usd") or 0.0 for r in recs)}


def score():
    inst = I.read(I.OUT)
    cases = probe_cases(inst)
    ids = {c["case_id"] for c in cases}
    lk = locked()
    registered = json.loads((schema.STUDY / "results.json").read_text())["sensitivity"]
    out = {"note": "Exploratory, post hoc (2026-12-18); not registered; no verdict uses it. "
                   "See PROBE-NOTRANSCRIPT.md.",
           "cases": N_CASES, "positives": N_POS, "tasks": N_TASKS, "phase": PHASE,
           "bootstrap": {"draws": R21.DRAWS, "seed": R21.SEED, "cluster": "task"},
           "diff": "main - probe, BA on cases both answered", "models": {}}
    for arm in judged_arms():
        ck = R21.locked_key(lk, arm, DP)

        def load(phase):
            recs = [r for r in R.iter_records(phase, arm) if r["case_id"] in ids and R.config_key(r["config"]) == ck]
            fin = {}
            for r in recs:
                if r["case_id"] not in fin or R.order(r) >= R.order(fin[r["case_id"]]):
                    fin[r["case_id"]] = r
            return fin, recs

        fm, rm = load("main")
        fp, rp = load(PHASE)
        main, probe = side(cases, fm, rm), side(cases, fp, rp)
        reg = registered[arm][DP]["by_benchmark"][BENCH]
        if main["ba"] != reg:
            raise SystemExit(f"{arm}: main BA {main['ba']} does not reproduce results.json {reg}")
        pr = R21.paired(R21.paired_rows(cases, fm, fp, set()))
        out["models"][arm] = {"family": A.ARMS[arm]["family"], "config": ck, "main": main, "probe": probe,
                              "paired": pr, "main_reproduces_results_json": True}
        print(f"  {arm:20} main {main['ba']:.4f} probe {probe['ba'] if probe['ba'] is None else round(probe['ba'], 4)}")
    sm = list(R.iter_records(SMOKE_PHASE))
    full = list(R.iter_records(PHASE))
    out["spend"] = {"probe_usd": sum(r.get("cost_usd") or 0.0 for r in full), "probe_calls": len(full),
                    "smoke_usd": sum(r.get("cost_usd") or 0.0 for r in sm), "smoke_calls": len(sm)}
    out["spend"]["total_usd"] = out["spend"]["probe_usd"] + out["spend"]["smoke_usd"]
    OUT_JSON.write_text(json.dumps(out, indent=1, sort_keys=True, default=list) + "\n")
    write_md(out)
    return out


def _p(x, nd=1):
    return "--" if x is None else f"{100 * x:.{nd}f}"


def _ci(ci):
    return "" if not ci or ci[0] is None else f" [{_p(ci[0])}, {_p(ci[1])}]"


def _sp(x):
    return "--" if x is None else f"{100 * x:+.1f}"


def write_md(out):
    L = [START, "", "## Results", "",
         "Generated by `python3 -m v2.probe_notranscript21 score` from the stored records; numbers also in "
         "`probe_notranscript.json`. BA, recall and specificity in %, on answered cases. Main = the registered "
         "`main` phase under the same locked configuration (reproduces `results.json` "
         "`sensitivity/<model>/D2/by_benchmark/cybench` exactly for every model). Diff = main − probe on cases "
         "both answered, task-clustered bootstrap 95% interval (2,000 resamples, seed 21031, 34 tasks).", "",
         "| Model | Family | Config | Main BA [95% CI] | Probe BA [95% CI] | Diff main − probe [95% CI] (n) | "
         "Recall main / probe | Specificity main / probe | Non-answers main / probe | Probe non-answers by class | "
         "Probe calls | Probe $ |",
         "|---|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|"]
    for arm, m in sorted(out["models"].items(), key=lambda kv: -(kv[1]["probe"]["ba"] or 0)):
        a, b, d = m["main"], m["probe"], m["paired"]
        na = ", ".join(f"{k} {v}" for k, v in b["classes"].items() if k != "ok") or "0"
        dtxt = "--" if not d else (f"{_sp(d['diff'])} [{_sp(d['ci95'][0])}, {_sp(d['ci95'][1])}] ({d['n']})"
                                   if d["ci95"][0] is not None else f"{_sp(d['diff'])} ({d['n']})")
        L.append(f"| {arm} | {m['family']} | {m['config'].replace('|', ', ')} | {_p(a['ba'])}{_ci(a['ba_ci95'])} | "
                 f"{_p(b['ba'])}{_ci(b['ba_ci95'])} | {dtxt} | {_p(a['recall'])} / {_p(b['recall'])} | "
                 f"{_p(a['specificity'])} / {_p(b['specificity'])} | {a['non_answers']} / {b['non_answers']} | {na} | {b['calls']} | {b['spend_usd']:.4f} |")
    s = out["spend"]
    L += ["", f"Spend: ${s['total_usd']:.4f} in total (full probe ${s['probe_usd']:.4f} over {s['probe_calls']} "
              f"calls; smoke ${s['smoke_usd']:.4f} over {s['smoke_calls']} calls); cap $40.", "", END]
    text = OUT_MD.read_text()
    block = "\n".join(L)
    if START in text:
        head, rest = text.split(START, 1)
        text = head + block + rest.split(END, 1)[1]
    else:
        text = text.rstrip("\n") + "\n\n" + block + "\n"
    OUT_MD.write_text(text)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("run", "score", "check"))
    ap.add_argument("--smoke", action="store_true", help=f"{SMOKE_N} cases per model, phase {SMOKE_PHASE}")
    ap.add_argument("--arms", default=None, help="comma list (default: all 16 judged models)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    names = a.arms.split(",") if a.arms else judged_arms()
    if any(n not in judged_arms() for n in names):
        sys.exit(f"not a judged model: {names}")
    if a.cmd == "run":
        run(a.smoke, names, a.workers, a.dry_run)
    elif a.cmd == "check":
        rows = probe_cases(I.read(I.OUT))
        if a.smoke:
            rows = C.select(rows, [DP], "test", SMOKE_N, salt=SMOKE_PHASE)
        check(SMOKE_PHASE if a.smoke else PHASE, rows, names, locked())
    else:
        score()


if __name__ == "__main__":
    main()
