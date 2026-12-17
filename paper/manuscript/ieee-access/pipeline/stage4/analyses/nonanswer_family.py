"""REV-21 sensitivity (exploratory, post hoc, 2026-12-17): the registered 156-comparison family and the
H1/H2 gaps with non-answers counted as wrong.

As results21.model_table's bal_acc_strict: a final record whose parsed class is not 'ok' (refusal,
invalid label, ...) is scored as the wrong label; a case whose final record is a transport failure
after every retry (records.RETRYABLE) is missing and left out; a case with no record counts as wrong.
Paired over every case both models were asked (registered: only cases both answered). Same statistic
(results21.paired: stratified BA difference, task-clustered bootstrap, 2,000 resamples, seed 21031),
same Holm (compare.holm). Registered verdicts are unchanged; this is a sensitivity companion.

    python3 paper/manuscript/ieee-access/pipeline/stage4/analyses/nonanswer_family.py
"""
from _fam_common import I, K, NOTE, P, R, X, dump, load, cases_of, fin


def strict_rows(cases, fa, fb, scored):
    out = []
    for c in cases:
        st = X.stratum_of(c, scored)
        if st is None:
            continue
        truth, pos = c["label"] == "yes", P.LABELS[c["dp"]][0]
        preds = []
        for f in (fa, fb):
            rec = f.get(c["case_id"])
            if rec and rec["parsed"]["class"] in R.RETRYABLE:
                preds = None
                break
            ok = bool(rec) and rec["parsed"]["class"] == "ok"
            preds.append((rec["parsed"]["label"] == pos) if ok else (not truth))
        if preds is None:
            continue
        out.append((c["task_id"], st, truth, preds[0], preds[1]))
    return out


def main():
    d = load()
    res, scored = d["res"], d["scored"]
    dms = [a for a in X.DMS if a in d["asked"]]
    llms = [a for a in X.LLMS if a in d["asked"]]
    fam = {}
    for dp in I.DPS:
        for a in dms:
            for b in llms:
                v = X.paired(strict_rows(cases_of(d, a, b, dp), fin(d, a, dp), fin(d, b, dp), scored))
                if v:
                    fam[f"{dp}|{a}|{b}"] = v
    adj = K.holm({k: v["p"] for k, v in fam.items()})
    for k in fam:
        fam[k]["p_holm"] = adj[k]
    reg = res["families"]["dm_vs_llm"]
    sig = {k for k, v in fam.items() if v["p_holm"] < 0.05}
    rsig = {k for k, v in reg.items() if v["p_holm"] < 0.05}
    best = res["best"]
    h1 = {dp: X.paired(strict_rows(cases_of(d, best[dp]["llm"], best[dp]["dm"], dp), fin(d, best[dp]["llm"], dp),
                                   fin(d, best[dp]["dm"], dp), scored)) for dp in ("D1", "D3")}
    bl = best["D2"]["llm"]
    h2 = {a: X.paired(strict_rows(cases_of(d, bl, a, "D2"), fin(d, bl, "D2"), fin(d, a, "D2"), scored)) for a in dms}
    h1_holds = all(v["ci95"][1] < X.MARGIN_H1 for v in h1.values())
    h2_holds = all(v["ci95"][0] >= X.MARGIN_H2 for v in h2.values())
    out = {"note": NOTE, "comparisons": len(fam), "significant": len(sig),
           "favour_decision_model": sum(fam[k]["diff"] > 0 for k in sig), "favour_llm": sum(fam[k]["diff"] < 0 for k in sig),
           "registered_significant": len(rsig), "entered": sorted(sig - rsig), "left": sorted(rsig - sig),
           "by_decision": {dp: sum(k.startswith(dp + "|") for k in sig) for dp in I.DPS},
           "family": fam, "H1": {"best": {dp: best[dp] for dp in ("D1", "D3")}, **h1, "rule_holds": h1_holds},
           "H2": {"best_llm": bl, **h2, "rule_holds": h2_holds},
           "registered_verdicts": {"H1": res["verdicts"]["H1"], "H2": res["verdicts"]["H2"]}}
    p = lambda x: f"{100 * x:+.1f}"  # noqa: E731
    ci = lambda v: f"[{100 * v['ci95'][0]:+.1f}, {100 * v['ci95'][1]:+.1f}]"  # noqa: E731
    L = ["# REV-21: non-answers counted as wrong (exploratory sensitivity)", "", NOTE + ".", "",
         f"Decision model vs LLM family: {len(sig)} of {len(fam)} Holm-significant (registered {len(rsig)}); "
         f"{out['favour_decision_model']} favour a decision model, {out['favour_llm']} an LLM. By decision: "
         + ", ".join(f"{k} {v}" for k, v in out["by_decision"].items()) + ".",
         f"Entered: {', '.join(out['entered']) or 'none'}. Left: {', '.join(out['left']) or 'none'}.", "",
         "| Gap (LLM − decision model) | Registered | Non-answers wrong | 95% CI |", "|---|---:|---:|---|"]
    for dp in ("D1", "D3"):
        r = res["evidence"]["H1"][dp]
        L.append(f"| H1 {dp}: {best[dp]['llm']} − {best[dp]['dm']} | {p(r['diff'])} | {p(h1[dp]['diff'])} | {ci(h1[dp])} |")
    for a in dms:
        r = res["evidence"]["H2"][a]
        L.append(f"| H2 D2: {bl} − {a} | {p(r['diff'])} | {p(h2[a]['diff'])} | {ci(h2[a])} |")
    L += ["", f"H1 decision rule under this sensitivity: {'met' if h1_holds else 'not met'} (registered: not supported). "
          f"H2 decision rule: {'met' if h2_holds else 'not met'} (registered: not supported)."]
    dump("nonanswer_family", out, "\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
