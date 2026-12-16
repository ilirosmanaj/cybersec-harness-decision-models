"""Exploratory sensitivity analyses for study v2.1 (post hoc: written on 2026-12-16 after the results
and the re-audit; not registered, never used for a verdict). Writes SENSITIVITY.md and sensitivity.json.

A. Same prompt for both sides. The registered tuning rule breaks ties within 1 point by a fixed cost
   order of configuration types (step < window < full, plain < rubric < rubric+ex, label < reason), not
   by measured cost. For Decision-1 on D2 it chose a configuration 0.8 points below the default on dev.
   Here H5 and the D2 comparisons of H2 are recomputed with every model under the registered default
   configuration, with the same paired task-clustered bootstrap.
B. Provider routing. OpenRouter calls were not pinned to one host. For every model reached through
   OpenRouter: the share of test answers each host served, and balanced accuracy on the model's main
   host only, next to its registered result. Cases were not assigned to hosts at random, so host
   differences are descriptive.

    python3 -m v2.sensitivity21
"""

import json
from collections import Counter, defaultdict

from v2 import arms as A
from v2 import instances as I
from v2 import records as R
from v2 import results21 as X
from v2 import schema

S = schema.STUDY
DEFAULT = X.DEFAULT if hasattr(X, "DEFAULT") else None


def host(rec):
    b = rec.get("response", {}).get("body")
    return b.get("provider") if isinstance(b, dict) else None


def main():
    inst = I.read(I.OUT)
    cases = [r for r in inst if r["split"] == "test"]
    by_case = {r["case_id"]: r for r in cases}
    scored = X.scored_strata(cases)
    finals, _cost, asked = X.load_phase(["main"], by_case)
    locked = json.loads((S / "locked-configs.json").read_text())
    res = json.loads((S / "results.json").read_text())
    default = DEFAULT or next(iter({ck for (a, ck) in finals if ck not in {X.locked_key(locked, a, d) for d in I.DPS}}))

    def common(a, b, dp):
        return [by_case[c] for c in sorted(asked[a] & asked[b]) if by_case[c]["dp"] == dp]

    def macro_pair(a, b, cfg_a, cfg_b):
        rows = []
        for d in I.DPS:
            rows += [(t, (d, st), y, pa, pb) for t, st, y, pa, pb in
                     X.paired_rows(common(a, b, d), finals[(a, cfg_a(a, d))], finals[(b, cfg_b(b, d))], scored)]
        return X.paired(rows, diff=X._macro_diff)

    dflt = lambda a, d: default  # noqa: E731
    lock = lambda a, d: X.locked_key(locked, a, d)  # noqa: E731
    out = {"default_config": default, "A": {}, "B": {}}
    L = ["# Study v2.1: exploratory sensitivity analyses", "",
         "Post hoc (written 2026-12-16, after the results and the re-audit). Not registered; no verdict uses it. "
         "Registered results are in `RESULTS.md`.", "",
         f"## A. Same prompt for both sides (every model under the default configuration `{default}`)", "",
         "| Comparison | Registered (locked configs) | Both under the default | 95% CI | 90% CI |", "|---|---:|---:|---|---|"]
    pct = lambda x: f"{100 * x:+.1f}"  # noqa: E731
    ci = lambda v, k: f"[{100 * v[k][0]:+.1f}, {100 * v[k][1]:+.1f}]"  # noqa: E731
    for d, l in X.PAIRS:
        reg = res["evidence"]["H5"][f"{d} vs {l}"]
        v = macro_pair(d, l, dflt, dflt)
        out["A"][f"H5 {d} vs {l}"] = v
        eq = v["ci90"][0] > -X.MARGIN_H5 and v["ci90"][1] < X.MARGIN_H5
        L.append(f"| H5: {d} − {l}, mean over D1–D4 | {pct(reg['diff'])} | {pct(v['diff'])} | {ci(v, 'ci95')} | "
                 f"{ci(v, 'ci90')} ({'inside' if eq else 'not inside'} ±3) |")
    bl = res["best"]["D2"]["llm"]
    reg2 = res["evidence"]["H2"]
    for d in X.DMS:
        v = X.paired(X.paired_rows(common(bl, d, "D2"), finals[(bl, default)], finals[(d, default)], scored))
        out["A"][f"H2 D2 {bl} − {d}"] = v
        r = reg2.get(d)
        L.append(f"| H2 (D2): {bl} − {d} | {pct(r['diff']) if r else 'n/a'} | {pct(v['diff'])} | {ci(v, 'ci95')} | {ci(v, 'ci90')} |")
    L += ["", "Positive means the first-named model is better.", ""]

    L += ["## B. Provider routing (OpenRouter models, test set, locked configuration)", "",
          "| Model | Hosts | Main host (share of answers) | Other hosts | BA registered | BA on main host only | n main host |",
          "|---|---:|---|---|---:|---:|---:|"]
    for a, spec in A.ARMS.items():
        hosts_dp = {}
        mix = Counter()
        for d in I.DPS:
            fin = finals.get((a, lock(a, d)), {})
            for cid, rec in fin.items():
                if rec["parsed"]["class"] == "ok" and by_case[cid]["dp"] == d:
                    mix[host(rec)] += 1
        if not mix or set(mix) == {None}:
            continue
        main_host, n_main = mix.most_common(1)[0]
        tot = sum(mix.values())
        per = {}
        for d in I.DPS:
            fin = finals.get((a, lock(a, d)), {})
            sub = {cid: rec for cid, rec in fin.items() if host(rec) == main_host}
            rows = X.rows_of([c for c in cases if c["dp"] == d], sub, scored)
            per[d] = {"main_host_ba": X.ba(rows), "n": len(rows), "registered": res["table"][a][d]["tuned"]["bal_acc"]}
        out["B"][a] = {"hosts": dict(mix), "main_host": main_host, "per_dp": per}
        others = ", ".join(f"{h} {100 * n / tot:.0f}%" for h, n in mix.most_common()[1:4]) + (" …" if len(mix) > 4 else "")
        for i, d in enumerate(I.DPS):
            p = per[d]
            L.append(f"| {a if i == 0 else ''} {d} | {len(mix) if i == 0 else ''} | "
                     f"{f'{main_host} ({100 * n_main / tot:.0f}%)' if i == 0 else ''} | {others if i == 0 else ''} | "
                     f"{100 * p['registered']:.1f} | {'n/a' if p['main_host_ba'] is None else f'{100 * p['main_host_ba']:.1f}'} | {p['n']} |")
    L += ["", "Hosts are read from the `provider` field of each response. The share is over answered test cases "
          "under the locked configuration, all decision points together.", ""]
    # C. bootstrap seed: the registered seed is 21031; H1's D1 upper bound is close to its bar
    seeds = [21031] + list(range(1, 21))
    L += ["## C. Bootstrap seed (H1 and H3 under 21 seeds: the registered 21031 and 1–20)", "",
          "| Quantity | Bar | Registered seed | Min over seeds | Max over seeds | Seeds that change the verdict |",
          "|---|---|---:|---:|---:|---:|"]
    keep = X.SEED
    best = res["best"]
    rows_h1 = {dp: X.paired_rows(common(best[dp]["dm"], best[dp]["llm"], dp), finals[(best[dp]["llm"], lock(best[dp]["llm"], dp))],
                                 finals[(best[dp]["dm"], lock(best[dp]["dm"], dp))], scored) for dp in ("D1", "D3")}
    d4 = {a: X.rows_of([c for c in cases if c["dp"] == "D4"], finals[(a, lock(a, "D4"))], scored)
          for a in res["table"] if (a, lock(a, "D4")) in finals}
    seen = defaultdict(list)
    for sd in seeds:
        X.SEED = sd
        for dp, rows in rows_h1.items():
            seen[f"H1 {dp} upper bound (best LLM − best decision model)"].append(X.paired(rows)["ci95"][1])
        seen["H3 highest D4 upper bound"].append(max(X.interval(X.boot(r, X.ba))[1] for r in d4.values()))
    X.SEED = keep
    for name, vals in seen.items():
        bar = 0.05 if name.startswith("H1") else 0.70
        reg = vals[0]
        flips = sum((v < bar) != (reg < bar) for v in vals[1:]) if name.startswith("H1") else sum((v <= bar) != (reg <= bar) for v in vals[1:])
        L.append(f"| {name} | {'< 5' if name.startswith('H1') else '≤ 70'} | {100 * reg:.2f} | {100 * min(vals):.2f} | "
                 f"{100 * max(vals):.2f} | {flips} of 20 |")
        out.setdefault("C", {})[name] = {"seeds": seeds, "values": vals, "flips": flips}
    L += ["", "H1 on D1 holds only if the upper bound is below 5 on D1 and on D3; D3 is far above 5 under every seed, "
          "so H1 cannot flip through the seed.", ""]
    (S / "SENSITIVITY.md").write_text("\n".join(L) + "\n")
    (S / "sensitivity.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
