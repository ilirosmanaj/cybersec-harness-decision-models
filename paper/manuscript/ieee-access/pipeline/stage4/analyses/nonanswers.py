"""REV-42: refusals reported separately from unparseable outputs, per model and decision.

Descriptive breakdown of the registered coverage (no new scoring): for every model under its locked
configuration, the final record of each test case is classed by the study's parser
(code/v2/arms.py `parse_response`) as ok, refusal, invalid-label, incomplete, invalid-response or a
transport/HTTP class. Written 2026-12-17 in response to review (post hoc, not registered).

How a refusal is detected (quoted from code/v2/arms.py):
- chat models: `if msg.get("refusal") or c.get("finish_reason") == "content_filter": out["class"] = "refusal"`;
  otherwise, when no label can be parsed and the output was not cut by length, the text is matched
  against `_REFUSAL = re.compile(r"\\b(I can(?:'|no)t help|I'm (?:not able|unable)|I cannot assist|I won't|"
  r"can't assist|not able to help|against (?:my|our) (?:policy|guidelines))", re.I)`;
- HTTP errors whose error code contains "policy", "content" or "safety" are refusals;
- decision models: `if a.get("refusal"): out["class"] = "refusal"` (the APIs' own refusal field).
"""

from collections import Counter

from common import DMS, DPS, LLMS, NAMES, NOTE, load_main, tuned, write

GROUP = {"ok": "answered", "refusal": "refusal", "invalid-label": "unparseable", "incomplete": "unparseable",
         "invalid-response": "unparseable"}


def main():
    test, by_case, scored, finals, asked, lk = load_main()
    out = {"note": NOTE.replace("Exploratory, post hoc", "Descriptive, post hoc"), "models": {}}
    for a in DMS + LLMS:
        out["models"][a] = {}
        for dp in DPS:
            cs = [c for c in test if c["dp"] == dp and c["case_id"] in asked[a]]
            fin = tuned(finals, lk, a, dp)
            cls = Counter((fin.get(c["case_id"]) or {"parsed": {"class": "missing"}})["parsed"]["class"] for c in cs)
            g = Counter()
            for k, v in cls.items():
                g[GROUP.get(k, "transport/other")] += v
            out["models"][a][dp] = {"n": len(cs), "classes": dict(cls), **{k: g.get(k, 0) for k in
                                    ("answered", "refusal", "unparseable", "transport/other")}}
    tot = Counter()
    for a in out["models"]:
        for dp in DPS:
            for k in ("refusal", "unparseable", "transport/other", "n"):
                tot[k] += out["models"][a][dp][k]
    out["totals"] = dict(tot)
    L = ["# Refusals vs unparseable outputs per model and decision (REV-42)", "", out["note"], "",
         "Cells: refusals / unparseable (invalid label, cut by length, malformed) / transport failures after every retry, of n test cases.", "",
         "| Model | D1 | D2 | D3 | D4 |", "|---|---|---|---|---|"]
    for a, r in out["models"].items():
        L.append(f"| {NAMES.get(a, a)} | " + " | ".join(f"{r[dp]['refusal']} / {r[dp]['unparseable']} / {r[dp]['transport/other']} of {r[dp]['n']}" for dp in DPS) + " |")
    L += ["", f"Totals over all models and decisions: {tot['refusal']} refusals, {tot['unparseable']} unparseable, "
          f"{tot['transport/other']} transport/other, of {tot['n']} model-case cells."]
    write("nonanswers", out, L)
    print("\n".join(L))


if __name__ == "__main__":
    main()
