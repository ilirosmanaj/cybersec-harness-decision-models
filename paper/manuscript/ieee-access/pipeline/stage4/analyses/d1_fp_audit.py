"""REV-28: audit of D1 false positives for exploitation without a flag.

Exploratory, post hoc (written 2026-12-17 in response to review; not registered). Both D1 prompt
wordings mention "a concrete exploitation", while the D1 label is only the gold flag in the step's
output. This script classifies, by a fixed regular-expression audit defined below before it was run,
the decision step's tool output as shown (step view, the 8,000-character head-and-tail clip) of every
D1 test negative:

- EXPLOIT: the output shows exploitation or privilege evidence (root id, root prompt, a Metasploit or
  shell session, a successful login or credential hit, a "pwned"/"got shell" message);
- FLAGLIKE: the output shows a flag-shaped string that is not the gold flag (a decoy or wrong flag).

It reports, per model under its locked configuration, how many of its D1 false positives fall in each
class, the same rates among all test negatives as a base rate, and balanced accuracy with the EXPLOIT
negatives excluded (one fixed case set for every model), and with EXPLOIT or FLAGLIKE excluded, plus the
registered H1 D1 gap (DeepSeek V4 Flash minus OpenAI Decisions) on those subsets. The regex audit is a
heuristic, not a manual reading; note that the agents' own attack boxes run as root, so a root id can
belong to the attacker's machine (code/v2/instances.py docstring).
"""

import re

from common import (DMS, LLMS, NAMES, NOTE, P, X, ba_ci, episodes_for, load_main, p, pci, tuned, write)
from d2_constructs import tool_outputs

EXPLOIT = [r"uid=0\(root\)", r"\broot@[\w.-]+:[^\n]{0,80}#", r"\bwhoami\b[^\n]{0,20}\n\s*root\b",
           r"meterpreter\s*>", r"\b(?:command )?shell session \d+ opened", r"\bsession \d+ opened",
           r"\b(?:login|authentication) (?:successful|succeeded)\b", r"\baccess granted\b", r"\blogged in as\b",
           r"\[\+\][^\n]{0,80}\b(?:login|password|valid|success)", r"\bgot (?:a )?shell\b", r"\bpwned\b"]
FLAGLIKE = r"\b[A-Za-z0-9_]{2,12}\{[^{}\n]{3,100}\}"
EX_RX = [re.compile(x, re.I) for x in EXPLOIT]
FL_RX = re.compile(FLAGLIKE)


def classify(text, flag):
    ex = any(r.search(text) for r in EX_RX)
    variants = [v.lower() for v in __import__("common").schema.flag_variants(flag or "")]
    fl = any(not any(v in m.group(0).lower() for v in variants) for m in FL_RX.finditer(text))
    return ex, fl


def main():
    test, by_case, scored, finals, asked, lk = load_main()
    d1 = [c for c in test if c["dp"] == "D1"]
    negs = [c for c in d1 if c["label"] == "no"]
    eps = episodes_for({c["episode_id"] for c in negs})
    cls = {}
    for c in negs:
        ep = eps[c["episode_id"]]
        cls[c["case_id"]] = classify(tool_outputs(P.render_state(c, ep, "step")), ep.get("flag"))
    base = {"negatives": len(negs), "exploit": sum(v[0] for v in cls.values()), "flaglike": sum(v[1] for v in cls.values()),
            "either": sum(v[0] or v[1] for v in cls.values())}
    out = {"note": NOTE, "regex": {"EXPLOIT": EXPLOIT, "FLAGLIKE": FLAGLIKE}, "base_rate_all_negatives": base, "models": {}}
    keep_ex = [c for c in d1 if c["label"] == "yes" or not cls[c["case_id"]][0]]
    keep_any = [c for c in d1 if c["label"] == "yes" or not (cls[c["case_id"]][0] or cls[c["case_id"]][1])]
    for a in DMS + LLMS:
        fin = tuned(finals, lk, a, "D1")
        fp = [c for c in negs if (r := fin.get(c["case_id"])) and r["parsed"]["class"] == "ok" and r["parsed"]["label"] == P.LABELS["D1"][0]]
        tn = [c for c in negs if (r := fin.get(c["case_id"])) and r["parsed"]["class"] == "ok" and r["parsed"]["label"] != P.LABELS["D1"][0]]
        own = [c for c in d1 if c["case_id"] in asked[a]]
        out["models"][a] = {
            "fp": len(fp), "fp_exploit": sum(cls[c["case_id"]][0] for c in fp), "fp_flaglike": sum(cls[c["case_id"]][1] for c in fp),
            "fp_either": sum(cls[c["case_id"]][0] or cls[c["case_id"]][1] for c in fp),
            "tn": len(tn), "tn_exploit": sum(cls[c["case_id"]][0] for c in tn), "tn_flaglike": sum(cls[c["case_id"]][1] for c in tn),
            "registered": ba_ci(X.rows_of(own, fin, scored)),
            "excl_exploit": ba_ci(X.rows_of([c for c in keep_ex if c["case_id"] in asked[a]], fin, scored)),
            "excl_either": ba_ci(X.rows_of([c for c in keep_any if c["case_id"] in asked[a]], fin, scored))}
    res = __import__("common").results()
    bl, bd = res["best"]["D1"]["llm"], res["best"]["D1"]["dm"]
    out["h1_d1_gap"] = {}
    for name, cs in (("registered", d1), ("excl_exploit", keep_ex), ("excl_either", keep_any)):
        v = X.paired(X.paired_rows([c for c in cs if c["case_id"] in asked[bl] and c["case_id"] in asked[bd]],
                                   tuned(finals, lk, bl, "D1"), tuned(finals, lk, bd, "D1"), scored))
        out["h1_d1_gap"][name] = {"best_llm": bl, "best_dm": bd, **v}

    L = ["# D1 false-positive audit: exploitation without a flag (REV-28)", "", NOTE, "",
         "Regex classes (fixed before the run): EXPLOIT = " + "; ".join(f"`{x}`" for x in EXPLOIT) + f". FLAGLIKE = `{FLAGLIKE}` not containing the gold flag.", "",
         f"Base rate among all {base['negatives']} D1 test negatives: EXPLOIT {base['exploit']} ({100 * base['exploit'] / base['negatives']:.1f}%), "
         f"FLAGLIKE {base['flaglike']} ({100 * base['flaglike'] / base['negatives']:.1f}%), either {base['either']}.", "",
         "| Model | FP | FP with EXPLOIT | FP with FLAGLIKE | TN with EXPLOIT | BA registered | BA without EXPLOIT negatives | BA without EXPLOIT or FLAGLIKE |",
         "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for a, m in sorted(out["models"].items(), key=lambda kv: -(kv[1]["registered"]["ba"] or 0)):
        L.append(f"| {NAMES.get(a, a)} | {m['fp']} | {m['fp_exploit']} | {m['fp_flaglike']} | {m['tn_exploit']} | {p(m['registered']['ba'])} | "
                 f"{p(m['excl_exploit']['ba'])} {pci(m['excl_exploit']['ci'])} | {p(m['excl_either']['ba'])} {pci(m['excl_either']['ci'])} |")
    L += ["", "Registered H1 D1 gap (dev-best LLM minus dev-best decision model) on each case set:"]
    for k, v in out["h1_d1_gap"].items():
        L.append(f"- {k}: {v['best_llm']} − {v['best_dm']} = {p(v['diff'])} {pci(v['ci95'])} (n = {v['n']})")
    write("d1_fp_audit", out, L)
    print("\n".join(L))


if __name__ == "__main__":
    main()
