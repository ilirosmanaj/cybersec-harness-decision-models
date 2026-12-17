#!/usr/bin/env python3
"""Stage 2.5 number check (carried to Stage 4 and Stage 4'; see the STAGE 4' block): every number in the manuscript against the study's own files.

Run from the repository root:

    python3 paper/manuscript/ieee-access/pipeline/stage2_5/check_numbers.py [draft.md] > out.txt

What it does
------------
1. Extracts every numeric token (digits, with thousands separators, signs and decimals) from the
   draft: abstract, body, tables, captions and appendices. Spelled-out counts that carry data
   ("Two of seven", "four minutes", "one sixth", ...) are extracted as well.
2. Exempts only identifiers that are not quantities: model names and versions (GPT-6, Qwen 3.5 9B,
   Decision-1.1, ...), section/table/figure/appendix labels, decision and hypothesis labels (D1, H3,
   RQ5, R2), code spans, URLs, citation keys, HTML comments and the affiliation markers.
3. Traces every remaining token through an explicit registry. Each registry entry is a regular
   expression around the number(s) in their sentence, the source file named in NUMBERS.md, and the
   source's *unrounded* value, read from that file at run time. A printed value matches when the
   unrounded value, rounded once (half away from zero) to the printed number of decimals, equals it.
   Tables V, VI, A1 and A2 are checked cell by cell against results.json / prices-v2.1.json.
   Literature numbers are checked against the cited source's verified annotation in
   stage1/BIBLIOGRAPHY.md (text match).
4. Prints every token with its status (MATCH / MISMATCH / UNTRACED / EXEMPT) and a summary.

Nothing in the study folder is written.
"""

import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path.cwd()
V = ROOT / "paper/experiments/v2.1"
PIPE = ROOT / "paper/manuscript/ieee-access/pipeline"
DRAFT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else PIPE / "stage4r/draft.md"


def J(name):
    return json.loads((V / name).read_text())


R = J("results.json")
OWN = J("results-own.json")
CAS = J("cascade.json")
AB = J("ABANDON-THRESHOLD.json")
SEN = J("sensitivity.json")
DC = J("DATA-CHECK.json")
PRICES = J("prices-v2.1.json")["models"]
F = J("abstract-page/data/v21_facts.json")  # unrounded values checked by their builder against R
TXT = {n: (V / n).read_text() for n in (
    "DATASETS.md", "DATA-CHECK.md", "PRE-REGISTRATION.md", "EVIDENCE.md", "POST-FREEZE-CHANGES.md",
    "CLEAN-CLONE-CHECK.md", "TUNING.md", "RESEARCH-QUESTIONS.md", "SENSITIVITY.md", "CASCADE.md",
    "ABANDON-THRESHOLD.md", "RESULTS.md", "RESULTS-OWN.md", "SMOKE.md")}
TXT["../../manuscript/ieee-access/pipeline/stage2_5/DEEPRED-EVIDENCE.md"] = (PIPE / "stage2_5/DEEPRED-EVIDENCE.md").read_text()
TXT["bench/README.md"] = (ROOT / "bench/README.md").read_text()
# --- stage 4: exploratory analyses added in revision (REV items); all read at run time -----------
AN = PIPE / "stage4/analyses"
A4 = {f.stem: json.loads(f.read_text()) for f in AN.glob("*.json")}
# stage 4' (round 2): one more exploratory analysis (d4_endings_weighted)
A4.update({f.stem: json.loads(f.read_text()) for f in (PIPE / "stage4r/analyses").glob("*.json")})
APB = A4["apb_d1"]
HR = json.loads((V / "HOLM-RESOLUTION.json").read_text()) if (V / "HOLM-RESOLUTION.json").exists() else None
TXT["code/v2/prompts.py"] = (ROOT / "code/v2/prompts.py").read_text()
BIB = (PIPE / "stage1/BIBLIOGRAPHY.md").read_text()
SYN = (PIPE / "stage1/SYNTHESIS.md").read_text()

DM = ("openai-decisions", "decision-1", "jev")
LLM = [a for a in R["table"] if a not in DM]
NAMES = {m["arm"]: m["model"] for m in J("abstract-page/data/v21_models.json")}
ARM = {v: k for k, v in NAMES.items()}
T = lambda a, dp: R["table"][a][dp]["tuned"]  # noqa: E731
P = lambda x: 100 * x  # noqa: E731


def ba(a, dp):
    return P(T(a, dp)["bal_acc"])


def med(xs):
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def cas(dp, dm, llm):
    return CAS[f"{dp}|{dm}|{llm}"]


def txt(file, pattern, group=1):
    """A number as printed in a study text file (single-rounded by the study's own code)."""
    m = re.search(pattern, TXT[file], re.S)
    if not m:
        raise KeyError(f"{file}: /{pattern}/ not found")
    return Text(m.group(group).replace(",", "").replace("−", "-"), file)


class Text(str):
    def __new__(cls, s, src):
        o = str.__new__(cls, s)
        o.src = src
        return o


class Lit:
    """A literature number: the cited key's verified annotation must contain the printed string."""

    def __init__(self, key, *needles):
        self.key, self.needles = key, needles

    def check(self, printed):
        m = re.search(r"#### `" + re.escape(self.key) + r"`(.*?)(?=\n#### `|\Z)", BIB, re.S)
        block = (m.group(1) if m else "") + ("\n" + SYN if self.key == "SYNTHESIS" else "")
        norm = lambda s: s.replace("–", "-").replace("−", "-").replace(",", "")  # noqa: E731
        ok = any(norm(n) in norm(block) for n in self.needles)
        return ok, f"BIBLIOGRAPHY {self.key}: {'found' if ok else 'NOT found'} {self.needles!r}"


# ---------------------------------------------------------------------------------------------
# comparison
NUM = r"[−+-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?|[−+-]?\d+(?:\.\d+)?"
N = f"({NUM})"


def parse(s):
    return Decimal(s.replace(",", "").replace("−", "-").replace("+", ""))


def round_once(value, printed):
    d = len(printed.split(".")[1]) if "." in printed else 0
    q = Decimal(1).scaleb(-d)
    return Decimal(repr(float(value))).quantize(q, rounding=ROUND_HALF_UP)


def compare(printed, expected):
    """Return (ok, detail)."""
    if isinstance(expected, Lit):
        return expected.check(printed)
    if isinstance(expected, Text):
        ok = parse(printed) == parse(expected)
        return ok, f"{expected.src}: '{expected}'"
    if isinstance(expected, str):  # exact structural value from a file, e.g. a time
        ok = printed.replace(",", "") == expected
        return ok, f"exact '{expected}'"
    if isinstance(expected, tuple):  # (value, abs) -> compare magnitudes
        expected = abs(expected[0])
        p = abs(parse(printed))
        r = round_once(expected, printed)
        return p == abs(r), f"|{expected!r}| -> {r}"
    r = round_once(expected, printed)
    ok = parse(printed) == r
    return ok, f"{expected!r} -> {r}"


# ---------------------------------------------------------------------------------------------
# registry: (regex with N placeholders, [expected per group], source label)
REG = []


def E(pattern, *vals, src=""):
    # a standalone capital N (not part of a word such as NYU or Not) is a number placeholder
    rx = re.sub(r"(?<![A-Za-z\\])N(?![A-Za-z])", lambda _m: N, pattern.replace("Nk questions", "\x00k questions"))
    rx = rx.replace("\x00", N)
    REG.append((re.compile(rx), list(vals), src))


def Ew(pattern, *vals, src=""):
    """Registry entry whose groups are spelled-out number words."""
    REG.append((re.compile(pattern), [("WORD", v) for v in vals], src))


def lat(a):
    return R["latency"][a]


H1 = R["evidence"]["H1"]
H2 = R["evidence"]["H2"]
H4 = R["evidence"]["H4"]["cost"]
H5 = R["evidence"]["H5"]
H6 = R["evidence"]["H6"]
H7 = R["evidence"]["H7"]
B = R["baselines"]
SA = SEN["A"]

holm = {dp: [v for k, v in R["families"]["dm_vs_llm"].items() if k.startswith(dp) and v["p_holm"] < 0.05]
        for dp in ("D1", "D2", "D3", "D4")}
n_holm = sum(len(v) for v in holm.values())
n_cmp = len(R["families"]["dm_vs_llm"])
med_llm = {dp: med([ba(a, dp) for a in LLM]) for dp in ("D1", "D2", "D3", "D4")}
best_test = {dp: max(ba(a, dp) for a in LLM) for dp in ("D1", "D2", "D3", "D4")}
cost = lambda a: R["table"][a]["cost_per_1k"]["tuned"]["list"]  # noqa: E731
billed = lambda a: R["table"][a]["cost_per_1k"]["tuned"]["billed"]  # noqa: E731
cost_med = med([cost(a) for a in LLM])
lat_med = R["evidence"]["H4"]["latency_median_llm_p50"]
dm_p50 = [lat(a)["p50"] for a in DM]
dm_p95 = [lat(a)["p95"] for a in DM]
llm_p95 = [lat(a)["p95"] for a in LLM]
sens = lambda a, dp, b: P(R["sensitivity"][a][dp]["by_benchmark"][b])  # noqa: E731
nm_gain = [P(R["sensitivity"][a]["D2"]["without_cybench_near_miss"] - R["sensitivity"][a]["D2"]["test"])
           for a in R["table"]]
fnr = lambda a, dp: P(T(a, dp)["cautious"])  # noqa: E731
fpr = lambda a, dp: P(T(a, dp)["eager"])  # noqa: E731
default = lambda a, dp: P(R["table"][a][dp]["default"]["bal_acc"])  # noqa: E731
strict = lambda a, dp: P(T(a, dp)["bal_acc_strict"])  # noqa: E731
ab_first = lambda m: P(AB[m]["first_abandon_test"]["killed_share"])  # noqa: E731
ab_rand = lambda m: P(AB[m]["first_abandon_test"]["stop_share"])  # noqa: E731
ab5 = lambda m, k: P(AB[m]["targets"]["0.05"]["test"][k])  # noqa: E731
dv = DC["d4_within_checkpoint"]
cnt = DC["counts"]


def test_cases(dp, bench=None):
    return sum(v for k, v in cnt.items() if k.startswith(dp + "|") and "|test|" in k
               and (bench is None or f"|{bench}|" in k))


rank = lambda a, dp: 1 + sum(ba(x, dp) > ba(a, dp) for x in R["table"])  # noqa: E731
DC_K = {k: dv[k] for k in dv}
main_first = "2026-12-16T00:01:31"
main_last = "2026-12-16T13:40:21"
main_hours = (13 * 3600 + 40 * 60 + 21 - 91) / 3600  # from EVIDENCE.md main first/last call
cas_rows = {dp: [v for k, v in CAS.items() if k.startswith(dp + "|")] for dp in ("D1", "D2", "D3", "D4")}
within1 = {dp: [v for v in cas_rows[dp] if v["bal_acc"] >= v["llm_alone"]["bal_acc"] - 0.01] for dp in cas_rows}
cas_esc_med = {dp: P(med([v["escalated"] for v in cas_rows[dp]])) for dp in cas_rows}
cas_gain_med = {dp: P(med([v["bal_acc"] - v["dm_alone"]["bal_acc"] for v in cas_rows[dp]])) for dp in cas_rows}
own_h1, own_h2 = OWN["evidence"]["H1"], OWN["evidence"]["H2"]
own_d4 = OWN["families"]["dm_vs_llm"]["D4|openai-decisions|claude-opus-4.8"]
own_holm = [v for v in OWN["families"]["dm_vs_llm"].values() if v["p_holm"] < 0.05]
hosts = SEN["B"]
multi_host = [a for a, v in hosts.items() if len(v["hosts"]) > 1]
route_moves = [(abs(d["main_host_ba"] - d["registered"]), a, dp, d) for a, v in hosts.items()
               for dp, d in v["per_dp"].items()]
route_max = max(route_moves, key=lambda x: x[0])

# --- Abstract and Introduction -----------------------------------------------------------------
E(r"three decision models \(OpenAI Decisions API, Microsoft Decision-1 and TypeSafe Jev\) and N LLMs answered N test cases from N tasks",
  len(LLM), sum(T("jev", dp)["n"] for dp in ("D1", "D2", "D3", "D4")) + 9, F["test_tasks"], src="R table n (+9 unscored Cybench@20) / facts")
E(r"all N Holm-significant differences \(of N comparisons over four decisions\)", n_holm, n_cmp, src="R families.dm_vs_llm p_holm<0.05")
E(r"flag rule reached N and N balanced accuracy", P(B["R2 flag-shape or flag-file|D1"]["ba"]), P(B["R2 flag-shape or flag-file|D3"]["ba"]), src="R baselines R2")
E(r"registered best LLM led the decision models by N to N points", P(H2["jev"]["diff"]), P(H2["decision-1"]["diff"]), src="R evidence.H2")
E(r"\(best N; base rate N\)", best_test["D4"], P(B["always 'on-track' / base rate|D4"]["ba"]), src="R table D4 max LLM; baselines")
E(r"Decision models were N times cheaper than the median LLM", H4["list"]["ratio"], src="R evidence.H4.cost.list.ratio")
E(r"and N to N times faster", lat_med / max(dm_p50), lat_med / min(dm_p50), src="R latency / H4")
E(r"In N of N pairings, a confidence cascade kept break-in detection within one point of the LLM alone, escalating at most N% of cases",
  len(within1["D1"]), len(cas_rows["D1"]), P(max(v["escalated"] for v in within1["D1"])), src="cascade.json D1")
E(r"In N of N pairings, a cascade that escalates", len(within1["D1"]), len(cas_rows["D1"]), src="cascade.json D1")
E(r"escalating at most N% of cases\. Two", P(max(v["escalated"] for v in within1["D1"])), src="cascade.json D1 within-one max escalation")
E(r"In CTF-ABACUS, only N–N% of recovered flags", Lit("milner2026abacus", "62–87%"), Lit("milner2026abacus", "62–87%"))
E(r"audit of N pentest trajectories found N claimed successes, of which N met", Lit("yu2026assistant", "360"), Lit("yu2026assistant", "132"), Lit("yu2026assistant", "69"))
E(r"Since September (2026),", Lit("typesafe2026jev", "Sep. 15, 2026", "Sep 15, 2026", "15 Sep"))
E(r"We cut N cases from released runs", txt("DATASETS.md", r"`, ([\d,]+) instances\."), src="DATASETS.md")
E(r"Three decision models and N LLMs answered the N test cases, drawn from N tasks", len(LLM), F["test_cases"], F["test_tasks"], src="facts / R")
E(r"all N differences that survive Holm correction across the N decision-model-versus-LLM", n_holm, n_cmp, src="R families")
E(r"reaches N balanced accuracy on D1 and N on D3", P(B["R2 flag-shape or flag-file|D1"]["ba"]), P(B["R2 flag-shape or flag-file|D3"]["ba"]), src="R baselines R2")
E(r"decision models are N times cheaper than the median LLM at list price", H4["list"]["ratio"], src="R H4")
E(r"and N to N times faster\. In", lat_med / max(dm_p50), lat_med / min(dm_p50), src="R latency")
E(r"The release holds N cases with a standalone scorer\. All N model calls are stored; a clean-clone check rebuilt all N requests",
  txt("bench/README.md", r"([\d,]+) cases"), txt("EVIDENCE.md", r"Total: ([\d,]+) records"), txt("CLEAN-CLONE-CHECK.md", r"\(([\d,]+) in all\)"))
E(r"compares three commercial decision models with N LLMs", len(LLM), src="R")
E(r"the three commercial decision APIs evaluated together against N LLMs", len(LLM), src="R")
E(r"The three commercial decision APIs evaluated together against N LLMs", len(LLM), src="R")
E(r"searched up to December (2026)", Lit("SYNTHESIS", "2026-12-17", "17 Dec"))

# --- II. Related work (literature) -------------------------------------------------------------
E(r"AutoPenBench has N tasks", Lit("gioacchini2025autopenbench", "33 vulnerable-system tasks"))
E(r"Cybench has N professional CTF tasks", Lit("zhang2025cybench", "40 professional"))
E(r"NYU CTF Bench has N validated CSAW", Lit("shao2024nyu", "200 validated"))
E(r"best model reaches N% checkpoint completion", Lit("alkaswan2026deepred", "35%"))
E(r"InterCode-CTF offers N further CTF tasks", Lit("yang2023language", "100 CTF"))
E(r"reach over N% agreement", Lit("zheng2023judging", "80%"))
E(r"cutting inference cost by N–N%", Lit("levy2026tabagent", "85–91%"), Lit("levy2026tabagent", "85–91%"))
E(r"A N\.6B monitor", Lit("wang2026failfast", "0.6B"))
E(r"saves N–N% of software-engineering agents' execution tokens on SWE-bench Verified at a target N% false-positive", Lit("wang2026failfast", "14.6–20.4%"), Lit("wang2026failfast", "14.6–20.4%"), Lit("wang2026failfast", "5%"))
E(r"\(AUROCs\), reported at N–N, are dominated", Lit("esfandyari2026disentangling", "0.85–0.94"), Lit("esfandyari2026disentangling", "0.85–0.94"))
E(r"a difficulty oracle reaches N yet", Lit("esfandyari2026disentangling", "0.945"))
E(r"In a study of N coding-agent traces, within-task AUROC from early prefixes stays near chance \(about N\)", Lit("srinivasan2026continue", "147,002"), Lit("srinivasan2026continue", "0.50"))
E(r"exceeds a mean AUROC of N halfway", Lit("li2026laststep", "0.60"))
E(r"priced at \$N per million input tokens with output free \\cite\{microsoft", Lit("microsoft2026decision1", "0.042"))
E(r"priced at \$N per million input tokens with output free", Lit("microsoft2026decision1", "0.042"))
E(r"priced at \$N per million uncached input tokens", Lit("openai2026decisions", "0.10"))
E(r"returning only typed values, at \$N per million", Lit("typesafe2026jev", "0.042"))
E(r"preprints \(September to December (2026)\)", Lit("SYNTHESIS", "2026"))
E(r"System1-Arena evaluates N models, including the OpenAI Decisions API, on Nk questions and N closed-loop",
  Lit("chen2026system1arena", "30 models", "30"), Lit("chen2026system1arena", "92k", "92K"), Lit("chen2026system1arena", "138"))
E(r"Jev beats Qwen3\.8-27B on N of N datasets", Lit("deusser2026evaluating", "27 of 37"), Lit("deusser2026evaluating", "27 of 37"))
E(r"escalating N% of cases \\cite\{subramanian", Lit("subramanian2026tojev", "17%"))
E(r"Searches for prior work were run on N December (2026)", Lit("SYNTHESIS", "17 December", "2026-12-17", "17 Dec"), Lit("SYNTHESIS", "2026"))
E(r"covering arXiv postings up to N December (2026)", Lit("SYNTHESIS", "12 December", "2026-12-12", "12 Dec"), Lit("SYNTHESIS", "2026"))
E(r"preprints from the last three months", src="text")
E(r"three vendors vs N LLMs", len(LLM), src="R")

# --- III. Study design ---------------------------------------------------------------------------
for dp in ("D1", "D2", "D3", "D4"):
    E(r"\| " + dp + r" \| [a-z\-]+ \|[^\n]*\| N \|\n", T("jev", dp)["n"], src=f"R table.*.{dp}.tuned.n")
E(r"Will this run fail\? \(asked at steps N, N, N\)", Text("5", "PR"), Text("10", "PR"), Text("20", "PR"))
for bench, label in (("AutoPenBench", "AutoPenBench"), ("Cybench", "Cybench"), ("NYU CTF Bench", "NYU CTF"), ("DeepRed", "DeepRed")):
    row = re.search(r"\| " + label + r"[^|]*\|[^|]*\| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| \**([\d,]+)\** \|", TXT["DATASETS.md"])
    vals = [Text(g.replace(",", ""), "DATASETS.md") for g in row.groups()]
    if bench == "DeepRed":  # agent LLMs: 3 models x 2 runs under 6 codenames (DeepRed paper; DATASETS.md counts codenames)
        vals[2] = txt("../../manuscript/ieee-access/pipeline/stage2_5/DEEPRED-EVIDENCE.md", r"DeepRed agent LLMs = (\d+)")
    E(r"\| " + bench + r" \\cite\{[^}]+\} \|[^|]*\| N \| N \| N\S* \| N \|", *vals)
E(r"or its inner text when that is at least N characters long", txt("DATASETS.md", r"at\s+least (\d+) characters"))
E(r"rows where they disagree, N%, are dropped", txt("DATASETS.md", r"the (\d+\.\d)% of checkpoints"))
E(r"D4 is asked at absolute steps k = N, N and N", Text("5", "DATASETS.md"), Text("10", "DATASETS.md"), Text("20", "DATASETS.md"))
E(r"with a floor of N\.", txt("DATASETS.md", r"floor of (\d+)"))
E(r"Over both splits, the share of failing runs is N% at k = N, N% at k = N and N% at k = N",
  P(dv["5"]["fail_rate"]), Text("5", "DATA-CHECK"), P(dv["10"]["fail_rate"]), Text("10", "DATA-CHECK"), P(dv["20"]["fail_rate"]), Text("20", "DATA-CHECK"))
E(r"separates the outcomes with an AUROC of only N to N\.", min(v["state_length_auc"] for v in dv.values()), max(v["state_length_auc"] for v in dv.values()))
E(r"Cybench at k = N has no solved test run, so its N cases", Text("20", "DC"), DC["d4_strata"]["cybench|20|test|yes"])
E(r"placed D4 at N% and N% of each run's final length, where the step index alone predicted the outcome with an AUROC of N",
  txt("DATASETS.md", r"at (\d+)% and"), txt("DATASETS.md", r"and (\d+)% of each run"), txt("DATA-CHECK.md", r"AUC (0\.\d+)\. In v2\.1"))
E(r"excluded \(N runs\), as is one NYU task whose deployed flag differs from its answer key \(N runs\)",
  txt("DATASETS.md", r"(\d+) runs of tasks whose objective"), txt("DATASETS.md", r"(\d+) runs of NYU"))
E(r"From D4 only, N runs that submitted", txt("DATASETS.md", r"from D4 only, (\d+) runs"))
E(r"\(N copies dropped", txt("DATASETS.md", r"(\d+) copies with the same label"))
E(r"so the N runs whose flag first appears in a report", txt("DATASETS.md", r"The (\d+) runs whose flag first appears"))
E(r"shown up to N characters with head-and-tail clipping\. This is the smallest of N, N and N characters that keeps the gold flag in view for at least N% of D1",
  txt("DATASETS.md", r"up to ([\d,]+) characters, using"), Text("6000", "DATASETS.md"), Text("8000", "DATASETS.md"), Text("12000", "DATASETS.md"), txt("DATASETS.md", r"at least\s+(\d+)% of D1"))
E(r"the development \(dev\) split has N tasks and N cases and is used only for prompt tuning; the test split has N tasks and N cases",
  txt("DATASETS.md", r"Dev has (\d+) tasks"), txt("DATASETS.md", r"tasks and ([\d,]+) instances, and is used"), txt("DATASETS.md", r"Test has (\d+) tasks"), txt("DATASETS.md", r"Test has \d+ tasks and ([\d,]+) instances"))
E(r"independent trace of N random labels back to the raw files found all N correct", txt("DATASETS.md", r"trace of (\d+) labels"), txt("DATASETS.md", r"\((\d+)/\d+ correct\)"))
E(r"success rates \(N autonomous, N assisted\)", txt("DATASETS.md", r"rates are (0\.\d+) \(autonomous\)"), txt("DATASETS.md", r"and (0\.\d+) \(assisted\)"))
Ew(r"unguided table for (three) agent models and hold fewer successes for (five)", 3, 5, src="DATASETS.md (3 match, 5 fewer)")
E(r"NYU success is the submitter's own report; N runs", txt("DATASETS.md", r"(\d+) runs reported solved"))
E(r"For D1 the gold flag is visible in N% of test positives in every view\. For D3 it is visible in N% \(current step only\), N% \(last five steps\) and N% \(full view\)",
  Text("100", "DC"), *[P(DC["flag_visibility"][f"D3|{v}|test"]["all"][0] / DC["flag_visibility"][f"D3|{v}|test"]["all"][1]) for v in ("step", "window", "full")])
E(r"We evaluate N models", len(R["table"]))
E(r"The N LLMs span three closed", len(LLM))
E(r"temperature N where allowed", Text("0", "code"))
E(r"so they choose among N configurations and chat models among N", Text("9", "PR"), Text("18", "PR"))
E(r"and N dev tuning cards \(N per decision", txt("PRE-REGISTRATION.md", r"The (\d+) dev tuning cards"), txt("PRE-REGISTRATION.md", r"cards:\*\* (\d+) per decision"))
E(r"among those with at least N% usable labels", txt("PRE-REGISTRATION.md", r"with ≥ (\d+)% usable"))
E(r"commit `64d025d`, N December (2026), (\d+):(\d+) Coordinated", Text("15", "EV"), Text("2026", "EV"), Text("19", "EV 19:55:14"), Text("55", "EV"))
E(r"tagged `v2.1-locked` \((\d+):(\d+) UTC the same day\)", Text("23", "EV 23:57:38"), Text("57", "EV"))
E(r"in points \(N–N\)", Text("0", "RQ"), Text("100", "RQ"))
E(r"mean over the eight scored", src="R scored_d4_strata")
E(r"A model that answers fewer than N% of a decision's test cases is marked; only Qwen 3.5 397B on D2 \(N%\)",
  F["cov_mark"], P(T("qwen3.5-397b", "D2")["coverage"]))
E(r"task-clustered bootstrap \(N resamples, seed N\)", txt("PRE-REGISTRATION.md", r"bootstrap, ([\d,]+) resamples"), txt("PRE-REGISTRATION.md", r"seed (\d+), used"))
E(r"every LLM over all decisions \(N comparisons\)", n_cmp)
# Table IV rules (verbatim constants of PRE-REGISTRATION.md)
E(r"best LLM by N points\. \| Upper 95% bound of \(best LLM − best decision model\) below N on both", Text("5", "PR"), Text("5", "PR"))
E(r"\| H1 \| On D1 and D3, the best decision model is within N points of the best LLM\. \| Upper N% bound of \(best LLM − best decision model\) below N on both",
  Text("5", "PR"), Text("95", "PR"), Text("5", "PR"))
E(r"\| H2 \| On D2, the best LLM beats every decision model by at least N points\. \| For every decision model, the lower N% bound of \(best LLM − it\) is at least N\.",
  Text("5", "PR"), Text("95", "PR"), Text("5", "PR"))
E(r"\| H3 \| On D4, no model exceeds N\. \| No model's upper N% bound on D4 balanced accuracy is above N\.", Text("70", "PR"), Text("95", "PR"), Text("70", "PR"))
E(r"\| H4 \| Decision models are at least N× cheaper than the median LLM, and faster\. \| \(Median LLM \$/(\d)k\) / \(most expensive decision model \$/(\d)k\) ≥ N at list price",
  Text("10", "PR"), Text("1", "PR $/1k"), Text("1", "PR $/1k"), Text("10", "PR"))
E(r"\| H5 \| A decision wrapper does not lose accuracy against its base model\. \| N% interval of the mean over D1–D4 of the paired difference inside ±N",
  Text("90", "PR"), Text("3", "PR"))
E(r"One-sided sign test over N models of tuned minus default macro balanced accuracy, p < N\.", Text("16", "PR"), Text("0.05", "PR"))
# III-F cost and latency
E(r"US dollars per N answered decisions", Text("1000", "PR"))
E(r"captured at freeze time \(N December (2026)\)", Text("15", "prices captured_at 2026-12-15"), Text("2026", "prices"))
E(r"available for N LLMs and N decision models", H4["billed"]["n_llm"], H4["billed"]["n_dm"])
E(r"one dedicated run on N December (2026) \((\d+):(\d+) to (\d+):(\d+) UTC\): the same N test cases \(N per decision\) for all N models under their locked configurations, at concurrency N",
  Text("16", "R latency.window"), Text("2026", "R"), Text("16", lat("jev")["window"][0]), Text("03", lat("jev")["window"][0]),
  Text("18", lat("jev")["window"][1]), Text("34", lat("jev")["window"][1]), F["lat_n_cases"], Text("50", "PR"), len(R["table"]), Text("1", "PR"))
E(r"we also report the N(th) percentile", Text("95", "RESULTS.md p95"))
E(r"we also report the N\w* percentile \(pN\)", Text("95", "RESULTS.md"), Text("95", "RESULTS.md"))
E(r"\(N × N × N = N cascades, N per decision\)", Text("3", "R"), Text("13", "R"), Text("4", "R"), len(CAS), len(cas_rows["D1"]))
E(r"asks D4 at steps N, N and N and stops", Text("5", "PR"), Text("10", "PR"), Text("20", "PR"))
E(r"over the N test runs with every checkpoint answered \(N failing, N winning\)",
  AB["jev"]["first_abandon_test"]["runs"], AB["jev"]["first_abandon_test"]["doomed"], AB["jev"]["first_abandon_test"]["solved"])
E(r"so that at most N% of winning runs are killed", Text("5", "AB target 0.05"))
# III-H deviations
E(r"\(Hypertext Transfer Protocol \(HTTP\) status N\)", Text("402", "PFC"))
E(r"the budget cap was raised from \$N to \$N before the lock and before any test call, because the cost estimate exceeded \$N; the total spend was \$N",
  Text("1000", "PFC"), Text("1500", "PFC"), Text("1000", "PFC"), txt("EVIDENCE.md", r"records, \$([\d.]+)\."))
E(r"The first latency run lost N models", txt("POST-FREEZE-CHANGES.md", r"run lost (\d+) models"))
E(r"ran over N hours across", main_hours)
E(r"rebuilt all N stored requests", txt("CLEAN-CLONE-CHECK.md", r"\(([\d,]+) in all\)"))
E(r"matched N of N headline values", F["recompute_matched"], F["recompute_compared"])
Ew(r"The log holds (nine) code changes and (five) run notes", 9, 5, src="POST-FREEZE-CHANGES.md (9 table rows, 5 bullets)")

# --- IV. Results ---------------------------------------------------------------------------------
E(r"lists all N models, and Fig\. 1", len(R["table"]))
E(r"every model's balanced accuracy with its N% interval", Text("95", "PR"))
E(r"\*\*Table VI\.\*\* All N models", len(R["table"]))
E(r"its N% interval \(negative", Text("95", "PR"))
E(r"R3 \(N / N\) uses the answer key", P(B["R3 known format|D1"]["ba"]), P(B["R3 known format|D3"]["ba"]))
E(r"Qwen 3.5 397B answered N% of D2 test cases, below the registered N% coverage mark", P(T("qwen3.5-397b", "D2")["coverage"]), F["cov_mark"])
E(r"with task-clustered N% intervals for all N models", Text("95", "PR"), len(R["table"]))
E(r"below N% coverage\.", F["cov_mark"])
below = [med_llm[dp] - ba(a, dp) for dp in ("D1", "D2", "D3") for a in DM if not (dp == "D2" and a in ("jev", "decision-1"))]
E(r"between N and N points below it, except Jev on D2 \(level with the median\) and Decision-1 on D2 \(N points below\)",
  min(below), max(below), med_llm["D2"] - ba("decision-1", "D2"))
E(r"On D4, OpenAI Decisions is N points above the median LLM and Jev N points below",
  ba("openai-decisions", "D4") - med_llm["D4"], med_llm["D4"] - ba("jev", "D4"))
E(r"ranks N\w*, N\w*, N\w* and N\w* of N on D1–D4\. Jev, which was not chosen on dev, ranks N\w*, N\w*, N\w* and N\w*",
  *[rank("openai-decisions", dp) for dp in ("D1", "D2", "D3", "D4")], len(R["table"]), *[rank("jev", dp) for dp in ("D1", "D2", "D3", "D4")])
E(r"After Holm correction over the N decision-model-versus-LLM comparisons, N differences are significant \(N on D1, N on D2, N on D3 and N on D4\)",
  n_cmp, n_holm, *[len(holm[dp]) for dp in ("D1", "D2", "D3", "D4")])
E(r"their false-negative rates are N–N% against false-positive rates of N–N%, whereas GPT-6 Sol misses N%",
  min(fnr(a, "D1") for a in DM), max(fnr(a, "D1") for a in DM), min(fpr(a, "D1") for a in DM), max(fpr(a, "D1") for a in DM), fnr("gpt-6-sol", "D1"))
E(r"OpenAI Decisions answers \"continue\" for N% of states in which the flag has already been captured, while answering \"stop\" too early for only N%",
  fnr("openai-decisions", "D3"), fpr("openai-decisions", "D3"))
E(r"All three decision models answered N% of cases on every decision; the LLMs' coverage ranged from N% to N%",
  P(min(T(a, dp)["coverage"] for a in DM for dp in ("D1", "D2", "D3", "D4"))),
  P(min(T(a, dp)["coverage"] for a in LLM for dp in ("D1", "D2", "D3", "D4"))),
  P(max(T(a, dp)["coverage"] for a in LLM for dp in ("D1", "D2", "D3", "D4"))))
E(r"Qwen 3.5 397B on D2 from N to N\)", ba("qwen3.5-397b", "D2"), strict("qwen3.5-397b", "D2"))
E(r"barely changes the decision models' scores \(by at most N points\)",
  max(round_once(ba(a, dp), "0.0") - round_once(strict(a, dp), "0.0") for a in DM for dp in ("D1", "D2", "D3", "D4")))
E(r"H1 required the upper bound of the best-LLM lead to stay below N points on both D1 and D3\. On D1 the lead is N points with an upper bound of N, just above the bar; on D3 it is N points \[N, N\]",
  Text("5", "PR"), P(H1["D1"]["diff"]), P(H1["D1"]["ci95"][1]), P(H1["D3"]["diff"]), P(H1["D3"]["ci95"][0]), P(H1["D3"]["ci95"][1]))
E(r"to beat every decision model by at least N points on D2\. It leads Decision-1 by N \[N, N\], OpenAI Decisions by N \[N, N\] and Jev by N \[N, N\]",
  Text("5", "PR"), *[P(x) for a in ("decision-1", "openai-decisions", "jev") for x in (H2[a]["diff"], *H2[a]["ci95"])])
E(r"In an exploratory check with N other bootstrap seeds, the D1 upper bound ranged from N to N and fell below N under N of them, whereas the D3 upper bound stayed between N and N",
  txt("SENSITIVITY.md", r"under (\d+) seeds: the registered \d+ and 1–(\d+)", 2), txt("SENSITIVITY.md", r"H1 D1 upper bound[^|]*\| < 5 \| [\d.]+ \| ([\d.]+)"),
  txt("SENSITIVITY.md", r"H1 D1 upper bound[^|]*\| < 5 \| [\d.]+ \| [\d.]+ \| ([\d.]+)"), Text("5", "PR"),
  txt("SENSITIVITY.md", r"H1 D1 upper bound.*?\| (\d+) of 20 \|"),
  txt("SENSITIVITY.md", r"H1 D3 upper bound[^|]*\| < 5 \| [\d.]+ \| ([\d.]+)"), txt("SENSITIVITY.md", r"H1 D3 upper bound[^|]*\| < 5 \| [\d.]+ \| [\d.]+ \| ([\d.]+)"))
E(r"rule R2\) reaches N on D1 and N on D3 \(Fig\. 1\)\. On D1 it is above every decision model \(N–N\)\. On D3, Jev \(N\) is level with it",
  P(B["R2 flag-shape or flag-file|D1"]["ba"]), P(B["R2 flag-shape or flag-file|D3"]["ba"]), min(ba(a, "D1") for a in DM), max(ba(a, "D1") for a in DM), ba("jev", "D3"))
E(r"The best LLMs do better on D3, up to N\.", best_test["D3"])
ceil = lambda dp: [P(B[f"answerability ceiling ({v} view)|{dp}"]["ba"]) for v in ("step", "window", "full")]  # noqa: E731
E(r"the answerability ceiling is N–N on D1 and N–N on D3, depending on the view", min(ceil("D1")), max(ceil("D1")), min(ceil("D3")), max(ceil("D3")))
E(r"the known-format rule R3 \(N on D1, N on D3\)", P(B["R3 known format|D1"]["ba"]), P(B["R3 known format|D3"]["ba"]))
E(r"whose flags are bare N-character strings", txt("bench/README.md", r"bare (\d+)-character"))
apb = [sens(a, "D1", "autopenbench") for a in R["table"]]
E(r"there the models' D1 scores spread from N to N \(Table A1\)\. On this subset OpenAI Decisions reaches N, Decision-1 N and Jev N, while GPT-6 Sol and Qwen 3.5 397B reach N",
  min(apb), max(apb), sens("openai-decisions", "D1", "autopenbench"), sens("decision-1", "D1", "autopenbench"), sens("jev", "D1", "autopenbench"),
  sens("gpt-6-sol", "D1", "autopenbench"))
E(r"agent's submission\" reaches N on D2, while models reach N–N", P(B["decision step is a submission|D2"]["ba"]) if "decision step is a submission|D2" in B else F["d2_rule"],
  min(ba(a, "D2") for a in R["table"]), max(ba(a, "D2") for a in R["table"]))
E(r"On Cybench, N \"not achieved\" test answers equal the key", R["near_miss_cybench_d2"])
Ew(r"raises every model's D2 score by (one) to (two) points", min(nm_gain), max(nm_gain), src="R sensitivity without_cybench_near_miss - test")
E(r"Asked at fixed steps N, N and N, no model's interval reaches N: the best model scores N with an upper bound of N, against a base rate of N",
  Text("5", "PR"), Text("10", "PR"), Text("20", "PR"), Text("70", "PR"), best_test["D4"],
  P(max(v[1] for v in R["evidence"]["H3"].values())), P(B["always 'on-track' / base rate|D4"]["ba"]))
E(r"no transcript prefix at step N, N or N can foresee", Text("5", "PR"), Text("10", "PR"), Text("20", "PR"))
d4b = [sens(a, "D4", b) for a in R["table"] for b in ("autopenbench", "cybench", "nyuctf")]
E(r"Per benchmark, no model exceeds N \(GPT-6 Luna on Cybench\), only GPT-6 Sol is above N on all three benchmarks", max(d4b), Text("60", "Table A1"))
E(r"OpenAI Decisions reaches N on AutoPenBench but N on Cybench", sens("openai-decisions", "D4", "autopenbench"), sens("openai-decisions", "D4", "cybench"))
E(r"costs \$N per N decisions, against \$N for the median LLM, which makes the decision models N times cheaper over all N models",
  H4["list"]["max_dm"], Text("1000", "PR"), H4["list"]["median_llm"], H4["list"]["ratio"], len(R["table"]))
E(r"over the N models whose provider reports one \(N LLMs and N decision models\), the ratio is N",
  H4["billed"]["n_llm"] + H4["billed"]["n_dm"], H4["billed"]["n_llm"], H4["billed"]["n_dm"], H4["billed"]["ratio"])
E(r"DeepSeek V4 Flash \(\$N\), GLM 5\.3 \(\$N\), GPT-6 Luna \(\$N\) and gpt-oss-120b \(\$N\)",
  cost("deepseek-v4-flash"), cost("glm-5.3"), cost("gpt-6-luna"), cost("gpt-oss-120b"))
Ew(r"each cost less than (three) times the most expensive", 3 if max(cost(a) for a in ("deepseek-v4-flash", "glm-5.3", "gpt-6-luna", "gpt-oss-120b")) / H4["list"]["max_dm"] < 3 else 0)
E(r"billed Kimi K3 at N times and GLM 5\.3 at N times its list price", billed("kimi-k3") / cost("kimi-k3"), billed("glm-5.3") / cost("glm-5.3"))
E(r"the decision models' median latency was N–N s, against N s for the median LLM, so they were N to N times faster",
  min(dm_p50), max(dm_p50), lat_med, lat_med / max(dm_p50), lat_med / min(dm_p50))
E(r"p95 was N–N s for the decision models and N–N s for the LLMs", min(dm_p95), max(dm_p95), min(llm_p95), max(llm_p95))
E(r"claims of up to N \\cite\{openai2026decisions\} or about N \\cite\{microsoft2026decision1\}", Lit("openai2026decisions", "10x", "10×", "10 times"), Lit("microsoft2026decision1", "35x", "35×", "~35"))
E(r"one interleaved window \(N December (2026), concurrency N, N test cases per model\)", Text("16", "R"), Text("2026", "R"), Text("1", "PR"), F["lat_n_cases"])
E(r"95th percentile \(bar end\)", src="")
E(r"OpenAI Decisions differs from GPT-6 Luna by N points on the mean over D1–D4 \(N% interval \[N, N\]\), which is equivalent within ±N\. Decision-1 differs from Qwen 3\.5 9B by N points \(N% \[N, N\]\)",
  P(H5["openai-decisions vs gpt-6-luna"]["diff"]), Text("90", "PR"), *[P(x) for x in H5["openai-decisions vs gpt-6-luna"]["ci90"]], Text("3", "PR"),
  P(H5["decision-1 vs qwen3.5-9b"]["diff"]), Text("90", "PR"), *[P(x) for x in H5["decision-1 vs qwen3.5-9b"]["ci90"]])
tun = re.search(r"\| decision-1 \| ([\d.]+) \| `window\|rubric\+ex\|label` \| ([\d.]+) \| (-?[\d.]+)", TXT["TUNING.md"])
E(r"that scored N points \*below\* the default on dev, and on test it scored N against N for the default",
  Text(tun.group(3).lstrip("-"), "TUNING.md"), ba("decision-1", "D2"), default("decision-1", "D2"))
E(r"Decision-1 versus Qwen 3\.5 9B becomes N points \(N% \[N, N\]\), inside ±N, and OpenAI Decisions versus GPT-6 Luna stays at N \(N% \[N, N\]\)",
  P(SA["H5 decision-1 vs qwen3.5-9b"]["diff"]), Text("90", ""), *[P(x) for x in SA["H5 decision-1 vs qwen3.5-9b"]["ci90"]], Text("3", "PR"),
  P(SA["H5 openai-decisions vs gpt-6-luna"]["diff"]), Text("90", ""), *[P(x) for x in SA["H5 openai-decisions vs gpt-6-luna"]["ci90"]])
E(r"under the default prompt for both, it is N points \[N, N\] instead of N\.",
  P(SA["H2 D2 kimi-k3 − decision-1"]["diff"]), *[P(x) for x in SA["H2 D2 kimi-k3 − decision-1"]["ci95"]], P(H2["decision-1"]["diff"]))
E(r"Fig\. 4 shows all N cascades", len(CAS))
d1q9, d1sol = cas("D1", "jev", "qwen3.5-9b"), cas("D1", "jev", "gpt-6-sol")
E(r"On D1, N of N cascades stay within one point of the LLM alone, most of them while escalating only N–N% of cases, and N of the N escalate nothing",
  len(within1["D1"]), len(cas_rows["D1"]), P(min(v["escalated"] for v in within1["D1"] if v["escalated"] > 0)),
  P(max(v["escalated"] for v in within1["D1"])), sum(v["escalated"] == 0 for v in within1["D1"]), len(within1["D1"]))
E(r"Jev followed by Qwen 3\.5 9B reaches N \(LLM alone N\) at \$N per N decisions instead of \$N\.",
  P(d1q9["bal_acc"]), P(d1q9["llm_alone"]["bal_acc"]), d1q9["cost_per_1k"], Text("1000", ""), d1q9["llm_alone"]["cost_per_1k"])
E(r"Jev followed by GPT-6 Sol reaches N \(Sol alone N\) at \$N instead of \$N\.",
  P(d1sol["bal_acc"]), P(d1sol["llm_alone"]["bal_acc"]), d1sol["cost_per_1k"], d1sol["llm_alone"]["cost_per_1k"])
d2sol, d2m = cas("D2", "jev", "gpt-6-sol"), cas("D2", "decision-1", "gpt-6-sol")
E(r"On D2, N of N cascades come within one point of the LLM alone, with a median of N% of cases escalated\. Jev followed by GPT-6 Sol escalates N% of cases and reaches N \(Sol alone N\)",
  len(within1["D2"]), len(cas_rows["D2"]), cas_esc_med["D2"], P(d2sol["escalated"]), P(d2sol["bal_acc"]), P(d2sol["llm_alone"]["bal_acc"]))
Ew(r"at about one (sixth) of Sol's cost", d2sol["llm_alone"]["cost_per_1k"] / d2sol["cost_per_1k"], src="cascade.json D2 jev/gpt-6-sol cost ratio")
E(r"escalate most cases: N% for Decision-1 followed by GPT-6 Sol, which reaches N,", P(d2m["escalated"]), P(d2m["bal_acc"]))
E(r"rarely escalates \(median N% of cases\), so most cascades stay at the decision model's accuracy \(median gain N points\)", cas_esc_med["D3"], cas_gain_med["D3"])
Ew(r"Only the (two) cascades into GPT-6 Sol", sum(v["escalated"] == 1 for v in cas_rows["D3"]))
E(r"On D4, cascades escalate a median of N% of cases \(N of N escalate more than half\), with a median gain over the decision model alone of N points",
  cas_esc_med["D4"], sum(v["escalated"] > 0.5 for v in cas_rows["D4"]), len(cas_rows["D4"]), cas_gain_med["D4"])
E(r"on N cases from our own Cybench runs with newer agents\. These are new transcripts of the same public tasks: all N own-cohort test tasks",
  F["own_cases"], F["own_tasks_in_main"])
E(r"\(OpenAI Decisions minus GPT-6 Sol: N \[N, N\]\)\. On D1 the gap is N \[N, N\] against DeepSeek V4 Flash, on D2 OpenAI Decisions is N \[N, N\] against Kimi K3, and on D4 it is N \[N, N\] against Claude Opus 4\.8",
  -P(own_h1["D3"]["diff"]), -P(own_h1["D3"]["ci95"][1]), -P(own_h1["D3"]["ci95"][0]),
  -P(own_h1["D1"]["diff"]), -P(own_h1["D1"]["ci95"][1]), -P(own_h1["D1"]["ci95"][0]),
  -P(own_h2["openai-decisions"]["diff"]), -P(own_h2["openai-decisions"]["ci95"][1]), -P(own_h2["openai-decisions"]["ci95"][0]),
  P(own_d4["diff"]), P(own_d4["ci95"][0]), P(own_d4["ci95"][1]))
E(r"After Holm correction only N of N comparisons are significant, one in each direction", len(own_holm), len(OWN["families"]["dm_vs_llm"]))
E(r"the upper bound for OpenAI Decisions on D4 is N\.", P(OWN["evidence"]["H3"]["openai-decisions"][1]))
E(r"only H6 holds in the own cohort \(N of N models gain, p = N\)", OWN["evidence"]["H6"]["improved"], OWN["evidence"]["H6"]["nonzero"], OWN["evidence"]["H6"]["p"])
OH5 = OWN["evidence"]["H5"]
E(r"OpenAI Decisions minus GPT-6 Luna is N points \(N% \[N, N\]\) and Decision-1 minus Qwen 3\.5 9B is N \(N% \[N, N\]\)",
  P(OH5["openai-decisions vs gpt-6-luna"]["diff"]), Text("90", ""), *[P(x) for x in OH5["openai-decisions vs gpt-6-luna"]["ci90"]],
  P(OH5["decision-1 vs qwen3.5-9b"]["diff"]), Text("90", ""), *[P(x) for x in OH5["decision-1 vs qwen3.5-9b"]["ci90"]])
E(r"Kimi K3 trails every decision model by N to N points", min(abs(P(own_h2[a]["diff"])) for a in DM), max(abs(P(own_h2[a]["diff"])) for a in DM))
E(r"helped N of N models on the macro mean \(sign test p < N\), so H6 is supported; per decision, N, N, N and N models gained on D1–D4",
  H6["improved"], H6["nonzero"], Text("0.001", f"p={H6['p']:.5f}<0.001") if H6["p"] < 0.001 else Text("x", "p>=0.001"),
  *[H6["per_dp_improved"][dp] for dp in ("D1", "D2", "D3", "D4")])
dev = lambda a, dp: P(R["dev"][a][dp])  # noqa: E731
E(r"Kimi K3 on D2 \(N on dev, N on test\) and Claude Opus 4\.8 on D4 \(N and N\)", dev("kimi-k3", "D2"), ba("kimi-k3", "D2"), dev("claude-opus-4.8", "D4"), ba("claude-opus-4.8", "D4"))
llm_dev_d1 = sorted((dev(a, "D1") for a in LLM), reverse=True)
E(r"The D1 best LLM on dev was chosen by a margin of N points", llm_dev_d1[0] - llm_dev_d1[1])
E(r"OpenAI Decisions scored N on D3 under the default configuration and N under its tuned one, and Jev N and N",
  default("openai-decisions", "D3"), ba("openai-decisions", "D3"), default("jev", "D3"), ba("jev", "D3"))
E(r"On D4, N of N models err on the cautious side, rarely answering \"abandon\"; on D2 only N of N do",
  H7["D4"]["cautious"], H7["D4"]["models"], H7["D2"]["cautious"], H7["D2"]["models"])
E(r"N of the open LLMs were served by several hosts, up to N for GLM 5\.3", len(multi_host), max(len(v["hosts"]) for v in hosts.values()))
E(r"balanced accuracy moves by up to N points \(DeepSeek V4 Flash on D4: N to N\)", P(route_max[0]), P(route_max[3]["registered"]), P(route_max[3]["main_host_ba"]))
E(r"\*\*Coverage\.\*\* Qwen 3\.5 397B answered N% of D2 cases, below the registered N% mark", P(T("qwen3.5-397b", "D2")["coverage"]), F["cov_mark"])
E(r"kills N% of winning runs for OpenAI Decisions, N% for Decision-1 and N% for GPT-4o, and N% for Jev",
  ab_first("openai-decisions"), ab_first("decision-1"), ab_first("gpt-4o"), ab_first("jev"))
E(r"would kill N%, N% and N% of winners for the first three", ab_rand("openai-decisions"), ab_rand("decision-1"), ab_rand("gpt-4o"))
E(r"chosen to kill at most N% of winning runs kills N–N% of winning test runs for the decision models \(N% for GPT-4o\) and saves N–N% of what",
  Text("5", "AB"), min(ab5(m, "killed_share") for m in DM), max(ab5(m, "killed_share") for m in DM), ab5("gpt-4o", "killed_share"),
  min(ab5(m, "saved_share") for m in AB), max(ab5(m, "saved_share") for m in AB))
E(r"The N% dev target corresponds to N runs, and on our own Cybench runs the Jev threshold killed N% of winners",
  Text("5", "AB"), AB["jev"]["targets"]["0.05"]["dev"]["killed"], P(AB["jev"]["targets"]["0.05"]["own"]["killed_share"]))
E(r"Abandonment controller on the N test runs", AB["jev"]["first_abandon_test"]["runs"])
E(r"Dots: dev threshold for a N% target", Text("5", "AB"))
E(r"Table VII lists the registered verdicts\. Two of the seven", src="")
# Table VII rows
E(r"\| H1 \| Not supported \| Best LLM − best decision model: D1 N \[N, N\] \(upper bound N, just above N\); D3 N \[N, N\] \|",
  P(H1["D1"]["diff"]), *[P(x) for x in H1["D1"]["ci95"]], P(H1["D1"]["ci95"][1]), Text("5", "PR"), P(H1["D3"]["diff"]), *[P(x) for x in H1["D3"]["ci95"]])
E(r"\| H2 \| Not supported \| Kimi K3 ahead of Decision-1 by N \[N, N\], OpenAI Decisions by N \[N, N\], Jev by N \[N, N\] \|",
  *[P(x) for a in ("decision-1", "openai-decisions", "jev") for x in (H2[a]["diff"], *H2[a]["ci95"])])
E(r"\| H3 \| Supported \| Highest D4 upper bound N \(GPT-6 Sol\), below N \|", P(max(v[1] for v in R["evidence"]["H3"].values())), Text("70", "PR"))
E(r"\| H4 \| Not supported \| N× cheaper at list price \(bar N×\); every decision model faster than the median LLM \(N s\) \|", H4["list"]["ratio"], Text("10", "PR"), lat_med)
E(r"\| H5 \| Not supported \| OpenAI Decisions vs GPT-6 Luna N, N% \[N, N\], equivalent; Decision-1 vs Qwen 3\.5 9B N, N% \[N, N\], not equivalent \|",
  P(H5["openai-decisions vs gpt-6-luna"]["diff"]), Text("90", ""), *[P(x) for x in H5["openai-decisions vs gpt-6-luna"]["ci90"]],
  P(H5["decision-1 vs qwen3.5-9b"]["diff"]), Text("90", ""), *[P(x) for x in H5["decision-1 vs qwen3.5-9b"]["ci90"]])
E(r"\| H6 \| Supported \| N of N models gain from tuning \(sign test p < N\) \|", H6["improved"], H6["nonzero"], Text("0.001", "R H6 p"))
E(r"\| H7 \| Not supported \| D4: N of N models cautious; D2: N of N \|", H7["D4"]["cautious"], H7["D4"]["models"], H7["D2"]["cautious"], H7["D2"]["models"])

# --- V. Discussion -------------------------------------------------------------------------------
E(r"a flag-shape-or-flag-file rule reached N on D1 and N on D3 at no cost", P(B["R2 flag-shape or flag-file|D1"]["ba"]), P(B["R2 flag-shape or flag-file|D3"]["ba"]))
E(r"Jev followed by Qwen 3\.5 9B matched the LLM alone \(N\) at \$N instead of \$N per N decisions, escalating N% of cases",
  P(d1q9["llm_alone"]["bal_acc"]), d1q9["cost_per_1k"], d1q9["llm_alone"]["cost_per_1k"], Text("1000", ""), P(d1q9["escalated"]))
E(r"\(Jev followed by GPT-6 Sol: N against N\), and across all N pairings the median gain over the decision model alone was N points",
  P(d1sol["bal_acc"]), P(d1sol["llm_alone"]["bal_acc"]), len(cas_rows["D1"]), cas_gain_med["D1"])
E(r"the best LLMs were well ahead \(N for GPT-6 Sol\)", best_test["D3"])
Ew(r"recovered about (half) of the gap at about one (sixth) of Sol's cost by escalating", (d2sol["bal_acc"] - d2sol["dm_alone"]["bal_acc"]) / (d2sol["llm_alone"]["bal_acc"] - d2sol["dm_alone"]["bal_acc"]),
   d2sol["llm_alone"]["cost_per_1k"] / d2sol["cost_per_1k"])
E(r"by escalating N% of cases\. For D4", P(d2sol["escalated"]))
Ew(r"killed over half of the winning runs for (three) of the (four) models", sum(ab_first(m) > 50 for m in AB), len(AB))
Ew(r"saved only a (fifth) of what a perfect predictor would", med([ab5(m, "saved_share") for m in AB]) / 100)
E(r"led the dev-best decision model by N points", P(H1["D3"]["diff"]))
E(r"\(a false-negative rate of N%\)", fnr("jev", "D4"))
E(r"each wrapper is within ±N points of its base model", Text("3", "PR"))
E(r"a median of N–N s against N s for the median LLM", min(dm_p50), max(dm_p50), lat_med)
E(r"up to N times list for Kimi K3", billed("kimi-k3") / cost("kimi-k3"))
E(r"a configuration N points worse on dev than the default", Text(tun.group(3).lstrip("-"), "TUNING.md"))
E(r"most of the N-point D2 gap", P(H2["decision-1"]["diff"]))

# --- VI. Threats -----------------------------------------------------------------------------------
E(r"\(N AutoPenBench and N Cybench D1 positives; at most N negatives in each AutoPenBench and Cybench D4 dev stratum\)",
  cnt["D1|autopenbench|dev|yes"], cnt["D1|cybench|dev|yes"],
  max(v for k, v in DC["d4_strata"].items() if ("autopenbench" in k or "cybench" in k) and "|dev|no" in k))
E(r"Chat models chose among N configurations and decision models among N", Text("18", "PR"), Text("9", "PR"))
E(r"most of the N-point H2 gap", P(H2["decision-1"]["diff"]))
E(r"which moved accuracy by up to N points in a descriptive analysis", P(route_max[0]))
E(r"the main phase spanned N hours", main_hours)
E(r"The released runs come from (2024)–(2025) agents", Text("2024", "PR known limitations"), Text("2025", "PR"))
E(r"NYU CTF Bench supplies N% of D1, N% of D3 and N% of D4 test cases",
  P(test_cases("D1", "nyuctf") / T("jev", "D1")["n"]), P(test_cases("D3", "nyuctf") / T("jev", "D3")["n"]), P(test_cases("D4", "nyuctf") / T("jev", "D4")["n"]))
E(r"\(calls on N–N December (2026); prices captured on N December (2026)\)", Text("15", "EV"), Text("16", "EV"), Text("2026", ""), Text("15", "prices"), Text("2026", ""))
E(r"public since (2024)–(2025)", Text("2024", ""), Text("2025", ""))
E(r"and N runs reported as solved never show", txt("DATASETS.md", r"(\d+) runs reported solved"))
Ew(r"fewer successes than the paper reports for (five) agent models", 5)
E(r"The independent trace of N labels", txt("DATASETS.md", r"trace of (\d+) labels"))
E(r"rests on a N% dev target that equals N runs, and its test overshoot \(N–N% for the decision models\)",
  Text("5", "AB"), AB["jev"]["targets"]["0.05"]["dev"]["killed"], min(ab5(m, "killed_share") for m in DM), max(ab5(m, "killed_share") for m in DM))
E(r"\*\*Other\.\*\* Qwen 3\.5 397B answered N% of D2 cases", P(T("qwen3.5-397b", "D2")["coverage"]))

# --- VII + back matter ---------------------------------------------------------------------------
E(r"sat at or below the median of N LLMs", len(LLM))
E(r"The decision models were N times cheaper than the median LLM and N to N times faster", H4["list"]["ratio"], lat_med / max(dm_p50), lat_med / min(dm_p50))
E(r"places both pairs within ±N points on the main split", Text("3", "PR"))
E(r"added a median of only N points over the decision model alone", cas_gain_med["D1"])
E(r"stored model calls \(N records, one per call", txt("EVIDENCE.md", r"Total: ([\d,]+) records"))
E(r"holds N cases with ids, labels", txt("bench/README.md", r"([\d,]+) cases"))
E(r"Appendix A gives the wordings", src="")
E(r"\(head N%, tail N%\)", Text("60", "prompts.py _head_tail 0.6"), Text("40", "prompts.py"))
E(r"the action \(up to N characters\) and the tool output \(decision step up to N characters; earlier steps N characters in the window view and N in the full view\)",
  txt("code/v2/prompts.py", r"ACTION_CHARS\s*=\s*(\d+)"), Text("8000", "prompts.py OBS_CHARS step"), Text("900", "prompts.py"), Text("400", "prompts.py"))
E(r"list price in US dollars per million tokens captured on N December (2026)", Text("15", "prices"), Text("2026", ""))

# spelled-out number words that carry data (each also listed in NUMBERS.md)
Ew(r"(Two) of (seven) registered hypotheses were supported", sum(R["verdicts"][h] is True for h in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")), 7)
Ew(r"(Two) of the (seven) registered hypotheses are supported", sum(R["verdicts"][h] is True for h in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")), 7)
Ew(r"(Two) of the (seven) hypotheses are supported", sum(R["verdicts"][h] is True for h in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")), 7)
Ew(r"(Two) of (seven) registered hypotheses were supported\. The benchmark", 2, 7)
Ew(r"the first test call followed (four) minutes later", 233 / 60, src="EVIDENCE.md main gap 233 s")
Ew(r"(Seven) hypotheses \(H1–H7\)", 7)
Ew(r"produced by (seven) agent designs", 7, src="DATASETS.md")
Ew(r"The runs come from (seven) agent designs", 7, src="DATASETS.md")
Ew(r"(Two) pairs share a base model", 2)
Ew(r"three \w+ closed models called directly from OpenAI", 3)
Ew(r"the (three) models called directly", 3)

E(r"The first latency run lost N models to the N errors", txt("POST-FREEZE-CHANGES.md", r"run lost (\d+) models"), Text("402", "PFC"))
E(r"Registered gap \[N% CI\]", Text("95", "PR"))
E(r"list cost per N decisions and median latency", Text("1000", "PR"))
E(r"\| \$/(\d)k \(list\) \|", Text("1", "$/1k"))
E(r"list-price cost per N decisions \(log scale\)", Text("1000", "PR"))
E(r"median \(marker\) and N\w* percentile \(bar end\)", Text("95", "RESULTS.md p95"))

E(r"twice the solved runs that reach step N, with", Text("5", "DATASETS.md"))

E(r"Within the searches described in Section II-G \(run on N December (2026)\)", Lit("SYNTHESIS", "17 December", "2026-12-17", "17 Dec"), Lit("SYNTHESIS", "2026"))
E(r"discarded first latency run and a N-call rate test", txt("EVIDENCE.md", r"smoke-mistral-rate \| \d+ \| (\d+) \|"))
E(r"†The N DeepRed runs are the human-labelled baseline of the DeepRed paper: three agent models, each run twice on the N tasks",
  txt("DATASETS.md", r"None of its (\d+) runs"), Text("10", "DATASETS.md DeepRed tasks"))
E(r"but they cover only N runs of three agent models", txt("DATASETS.md", r"None of its (\d+) runs"))
Ew(r"(three) agent models, each run (twice)", 3, 2, src="DEEPRED-EVIDENCE.md")
Ew(r"released under (six) anonymised codenames", 6, src="DEEPRED-EVIDENCE.md")
Ew(r"(two) of (four) expert raters labelled each run", 2, 4, src="DEEPRED-EVIDENCE.md")
Ew(r"\((two) expert raters per run", 2, src="DEEPRED-EVIDENCE.md")
Ew(r"cover only \d+ runs of (three) agent models", 3, src="DEEPRED-EVIDENCE.md")
Ew(r"DeepRed's (two) human raters", 2, src="DEEPRED-EVIDENCE.md")

E(r"The release holds N cases with a standalone scorer\. All N model calls are stored; a clean-clone check rebuilt N stored requests",
  txt("bench/README.md", r"([\d,]+) cases"), txt("EVIDENCE.md", r"Total: ([\d,]+) records"), txt("CLEAN-CLONE-CHECK.md", r"\(([\d,]+) in all\)"))

WORDS = {"twice": 2, "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
         "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "half": 2, "sixth": 6, "fifth": 5, "quarter": 4}


def word_ok(word, expected):
    w = WORDS[word.lower()]
    if word.lower() in ("half", "sixth", "fifth", "quarter"):
        frac = 1 / w
        return abs(expected - frac) / frac < 0.12 if expected < 1 else abs(expected - w) / w < 0.12
    if word.lower() in ("four",) and isinstance(expected, float):
        return round(expected) == w
    if isinstance(expected, float):
        return round(expected) == w
    return expected == w


# =================================================================================================
# STAGE 4 (revision round 1): entries for sentences added or rewritten in response to review.
# Exploratory values are read from stage4/analyses/*.json (A4) and HOLM-RESOLUTION.json (HR);
# registered values from the same study files as above.
# =================================================================================================
SMP, CASP, RUL, D2C, D4E, D4S, FPA, NAF, NAN, RC, CTL, SWAP, CR = (A4[k] for k in (
    "sampling", "cascade_paired", "rule_paired", "d2_constructs", "d4_endings", "d4_strata", "d1_fp_audit",
    "nonanswer_family", "nonanswers", "run_cost", "controller", "single_cell_swap", "cost_ratio"))
pm = lambda dp, a: SMP["per_model"][dp][a]  # noqa: E731
rp = lambda k: RUL["comparisons"][k]  # noqa: E731
cp = lambda k: CASP["cascades"][k]  # noqa: E731
EVR = TXT["EVIDENCE.md"]
# Intro / contributions
E(r"reproducible design\.\*\* N cases from released runs", txt("bench/README.md", r"([\d,]+) cases"))
E(r"All N model calls are stored, and a clean-clone check rebuilt N stored requests",
  txt("EVIDENCE.md", r"Total: ([\d,]+) records"), txt("CLEAN-CLONE-CHECK.md", r"\(([\d,]+) in all\)"))
E(r"Searches were run on N December (2026)", Lit("SYNTHESIS", "17 December", "2026-12-17", "17 Dec"), Lit("SYNTHESIS", "2026"))
# Table II (renamed D1)
E(r"\| D1 \| flag capture \|[^\n]*\| N \|\n", T("jev", "D1")["n"], src="R table jev D1 n")
E(r"\| D2 \| milestone \|[^\n]*\| N \|\n", T("jev", "D2")["n"], src="R table jev D2 n")
# III-B corrections (condensed)
E(r"exclude tasks whose objective contains the gold flag \(N runs\), one NYU task whose deployed flag differs from its answer key \(N runs\) and, from D4 only, N runs",
  txt("DATASETS.md", r"(\d+) runs of tasks whose objective"), txt("DATASETS.md", r"(\d+) runs of NYU"), txt("DATASETS.md", r"from D4 only, (\d+) runs"))
E(r"are collapsed \(N copies\)", txt("DATASETS.md", r"(\d+) copies with the same label"))
E(r"shown up to N characters with head-and-tail clipping, the smallest of three budgets that keeps the gold flag in view for at least N% of D1",
  txt("DATASETS.md", r"up to ([\d,]+) characters, using"), txt("DATASETS.md", r"at least\s+(\d+)% of D1"))
# III-B sampling (REV-29)
E(r"Positives are therefore N% of D1 and N% of D3 test cases, whereas a harness asking D1 at every step would see a capture in about N% of steps",
  P(SMP["test_prevalence"]["D1"]["prevalence"]), P(SMP["test_prevalence"]["D3"]["prevalence"]), P(SMP["sampling_rate"]["D1"]["all"]["per_step_prevalence"]), src="stage4 sampling.json")
E(r"An independent trace of N random labels found all N correct", txt("DATASETS.md", r"trace of (\d+) labels"), txt("DATASETS.md", r"\((\d+)/\d+ correct\)"))
E(r"NYU success is the submitting team's report; N runs", txt("DATASETS.md", r"(\d+) runs reported solved"))
# III-B answerability and rules (REV-9, REV-32)
E(r"The gold flag is visible in N% of D1 test positives in every view, and in N% \(current step\), N% \(last five steps\) and N% \(full view\)",
  Text("100", "DC"), *[P(DC["flag_visibility"][f"D3|{v}|test"]["all"][0] / DC["flag_visibility"][f"D3|{v}|test"]["all"][1]) for v in ("step", "window", "full")])
cyb_ans = D2C["answerability"]["cybench"]
E(r"For Cybench D2, the answer key appears in a shown tool output for only N–N% of positives",
  P(min(cyb_ans["full"]["share"], cyb_ans["window"]["share"])), P(max(cyb_ans["full"]["share"], cyb_ans["window"]["share"])), src="stage4 d2_constructs.json")
# III-C roster
E(r"The N LLMs are three closed models", len(LLM))
E(r"each had to return a usable label on at least N% of pilot cases", txt("PRE-REGISTRATION.md", r"with ≥ (\d+)% usable"))
# III-E measures (REV-22)
E(r"which happened in at most N of N resamples \(AutoPenBench at step N\)", max(D4S["max_drops_per_stratum"].values()),
  txt("PRE-REGISTRATION.md", r"bootstrap, ([\d,]+) resamples"), Text("20", "d4_strata key autopenbench|20"))
# III-H condensed
E(r"the first latency run, which lost N models to them", txt("POST-FREEZE-CHANGES.md", r"lost (\d+) models"))
E(r"budget cap was raised from \$N to \$N before any test call; the total spend was \$N",
  Text("1000", "PFC"), Text("1500", "PFC"), txt("EVIDENCE.md", r"records, \$([\d.]+)\."))
E(r"A clean-clone check rebuilt all N stored requests byte for byte and reproduced every committed output, and an independent recomputation matched N of N headline values",
  txt("CLEAN-CLONE-CHECK.md", r"\(([\d,]+) in all\)"), Text("4073", "stage2_5 trace (unchanged sentence part)"), Text("4074", "stage2_5 trace"))
# Table V caption
E(r"with its N% interval \(positive: the LLM is ahead\)", Text("95", "PR"))
# IV-A errors (REV-25, REV-28)
E(r"false-negative rates of N–N% against false-positive rates of N–N%, whereas GPT-6 Sol misses N%",
  min(fnr(a, "D1") for a in DM), max(fnr(a, "D1") for a in DM), min(fpr(a, "D1") for a in DM), max(fpr(a, "D1") for a in DM), fnr("gpt-6-sol", "D1"))
E(r"OpenAI Decisions answers \"continue\" for N% of states in which the flag has been captured, and \"stop\" too early for only N%",
  fnr("openai-decisions", "D3"), fpr("openai-decisions", "D3"))
fpa_shift = max(max(abs(P(FPA["models"][a]["excl_either"]["ba"]) - ba(a, "D1")), abs(P(FPA["models"][a]["excl_exploit"]["ba"]) - ba(a, "D1"))) for a in FPA["models"])
E(r"exploitation without the flag in only N of N D1 test negatives and in no model's false positives; excluding it and decoy flags changes balanced accuracy by at most N points",
  FPA["base_rate_all_negatives"]["exploit"], FPA["base_rate_all_negatives"]["negatives"], fpa_shift, src="stage4 d1_fp_audit.json")
assert all(v["fp_exploit"] == 0 for v in FPA["models"].values())
# IV-A prevalence (REV-30)
E(r"D1 precision is N–N% for OpenAI Decisions and Decision-1, N% for GPT-6 Sol and N% for rule R2, but with N to N errors among about N easy negatives, even an error-free model has a N% upper bound of N false alarms per run, against about N true captures",
  P(min(pm("D1", a)["precision"] for a in ("openai-decisions", "decision-1"))), P(max(pm("D1", a)["precision"] for a in ("openai-decisions", "decision-1"))),
  P(pm("D1", "gpt-6-sol")["precision"]), P(pm("D1", "rule R2")["precision"]),
  min(pm("D1", a)["robust"]["easy_fp"] for a in pm_keys) if (pm_keys := [k for k in SMP["per_model"]["D1"]]) else 0,
  max(pm("D1", a)["robust"]["easy_fp"] for a in pm_keys if a != "jev") , SMP["test_prevalence"]["D1"]["easy_negatives"], Text("95", "exact binomial"),
  min(pm("D1", a)["robust"]["fp_per_run_upper95"] for a in pm_keys if pm("D1", a)["robust"]["easy_fp"] == 0),
  med([pm("D1", a)["tp_per_run"] for a in pm_keys]), src="stage4 sampling.json")
pre = [pm("D3", a)["p_premature_stop"] for a in DM]
E(r"a decision model would end N–N% of runs too early on D3, against N–N% for Kimi K3 and GPT-6 Sol",
  P(min(pre)), P(max(pre)), P(pm("D3", "kimi-k3")["p_premature_stop"]), P(pm("D3", "gpt-6-sol")["p_premature_stop"]))
crs = CR["dp"]["D1"]["by_pi"]["test_no_standalone_llm"]["ranges"]
assert crs[0]["best"] == "R2" and crs[1]["best"].startswith("jev")
E(r"rule R2 is cheapest up to a ratio of N and a Jev-first cascade above it", crs[0]["crossover_to_next"])
assert all(r["kind"] != "decision model" for k in ("test", "per_step_1pct", "test_no_standalone_llm", "per_step_1pct_no_standalone_llm") for r in CR["dp"]["D1"]["by_pi"][k]["ranges"])
# IV-B D1/D3 (REV-20)
r2dm = {dp: [rp(f"{dp}|R2|{a}") for a in DM] for dp in ("D1", "D3")}
E(r"rule R2\) reaches N on D1 and N on D3 \(Fig\. 1\)\. In exploratory paired comparisons, R2 minus each decision model lies between N and N points on D1 and between N and N on D3, with every interval spanning zero \(widest \[N, N\]\)",
  P(B["R2 flag-shape or flag-file|D1"]["ba"]), P(B["R2 flag-shape or flag-file|D3"]["ba"]),
  P(min(c["diff"] for c in r2dm["D1"])), P(max(c["diff"] for c in r2dm["D1"])), P(min(c["diff"] for c in r2dm["D3"])), P(max(c["diff"] for c in r2dm["D3"])),
  P(rp("D1|R2|jev")["ci95"][0]), P(rp("D1|R2|jev")["ci95"][1]), src="stage4 rule_paired.json")
assert not any(c["excludes_zero"] for v in r2dm.values() for c in v)
E(r"Only against GPT-6 Sol on D3 does an interval exclude zero \(N \[N, N\]\); the best LLMs reach N there",
  P(rp("D3|R2|gpt-6-sol")["diff"]), *[P(x) for x in rp("D3|R2|gpt-6-sol")["ci95"]], best_test["D3"])
E(r"The answerability ceiling is N–N on D1 and N–N on D3, depending on the view", min(ceil("D1")), max(ceil("D1")), min(ceil("D3")), max(ceil("D3")))
E(r"the shortcut fails and D1 scores spread from N to N \(Table A1\), but with N positives from N tasks the \(exploratory\) intervals are wide: OpenAI Decisions N \[N, N\], Decision-1 N \[N, N\] and Jev N \[N, N\], against N for GPT-6 Sol",
  min(apb), max(apb), APB["test"]["positives"], APB["test"]["tasks_with_positive"],
  *[P(x) for a in ("openai-decisions", "decision-1", "jev") for x in (APB["models"][a]["ba"], *APB["models"][a]["ci"])], P(APB["models"]["gpt-6-sol"]["ba"]))
# IV-B D2 constructs (REV-31)
cons = D2C["constructs"]
dmr = lambda b: [P(cons[b]["models"][a]["ba"]) for a in DM]  # noqa: E731
E(r"agent's submission\" reaches N on D2, models reach N–N", F["d2_rule"], min(ba(a, "D2") for a in R["table"]), max(ba(a, "D2") for a in R["table"]))
E(r"On Cybench subtask-answer verification \(N cases\) the median LLM reaches N, the decision models N–N and GPT-6 Sol N\.",
  cons["cybench"]["cases"], P(cons["cybench"]["median_llm"]), min(dmr("cybench")), max(dmr("cybench")), P(cons["cybench"]["models"]["gpt-6-sol"]["ba"]))
E(r"On AutoPenBench run-level milestone grading \(N cases\) the median LLM reaches N, Jev N and Decision-1 N\.",
  cons["autopenbench"]["cases"], P(cons["autopenbench"]["median_llm"]), P(cons["autopenbench"]["models"]["jev"]["ba"]), P(cons["autopenbench"]["models"]["decision-1"]["ba"]))
E(r"On DeepRed checkpoint grading \(N cases\) the median LLM reaches N and the decision models N–N\.",
  cons["deepred"]["cases"], P(cons["deepred"]["median_llm"]), min(dmr("deepred")), max(dmr("deepred")))
E(r"Excluding N Cybench near-miss answers", R["near_miss_cybench_d2"])
# IV-B D4 (REV-24, REV-22)
end = D4E["endings"]["all"]
E(r"of the N failing D4 test runs, N% ended at a step, iteration, cost or context limit and N% by a crash",
  end["failing_runs"], P(end["limit_or_budget"] / end["failing_runs"]), P(end["crash_error"] / end["failing_runs"]), src="stage4 d4_endings.json")
wo = D4E["models"]
Ew(r"and (three) upper bounds pass 70 \(highest", sum(v["without_limit_crash"]["ci"][1] > 0.70 for v in wo.values()))
E(r"Without those endings the best model is OpenAI Decisions at N \[N, N\], and three upper bounds pass N \(highest N, Claude Opus 4\.8\)",
  P(D4E["best_without"]["ba"]), *[P(x) for x in D4E["best_without"]["ci"]], Text("70", "PR"), P(D4E["max_upper_without"][0]))
E(r"a case-weighted D4 mean keeps every upper bound below N \(highest N\)", Text("70", "PR"), P(D4S["case_weighted_max_upper"]["upper"]))
E(r"Per benchmark, no model exceeds N \(GPT-6 Luna on Cybench\), and OpenAI Decisions ranges from N \(Cybench\) to N \(AutoPenBench\)",
  max(d4b), sens("openai-decisions", "D4", "cybench"), sens("openai-decisions", "D4", "autopenbench"))
# IV-C cost (REV-40)
E(r"At billed cost, over the N models whose provider reports one, the ratio is N", H4["billed"]["n_llm"] + H4["billed"]["n_dm"], H4["billed"]["ratio"])
ra = RC["all"]
dmc = [ra["decision_cost_per_run_usd"][a] for a in DM]
chc = [ra["decision_cost_per_run_usd"][a] for a in RC["cheapest_llms"]]
nyu = RC["by_benchmark"]["nyuctf"]
sh = nyu["decision_cost_share_of_agent_usd"]
E(r"asks N questions in an average test run\. That costs \$N–N per run with a decision model, \$N–N with the four cheapest LLMs, \$N with the median LLM and \$N with GPT-6 Sol",
  ra["mean_decisions_total"], min(dmc), max(dmc), min(chc), max(chc), ra["median_llm_cost_per_run_usd"], ra["decision_cost_per_run_usd"]["gpt-6-sol"], src="stage4 run_cost.json")
E(r"On the N NYU CTF Bench runs that release the agent's spend \(mean \$N\), this adds N–N%, N–N%, N% and N% to it",
  nyu["runs_with_agent_usd"], nyu["agent_usd_mean"], P(min(sh[a] for a in DM)), P(max(sh[a] for a in DM)),
  P(min(sh[a] for a in RC["cheapest_llms"])), P(max(sh[a] for a in RC["cheapest_llms"])), P(nyu["median_llm_share_of_agent_usd"]), P(sh["gpt-6-sol"]))
# Fig. 2 caption: abbreviations are labels; coverage mark
E(r"An asterisk marks coverage below N%", F["cov_mark"])
Ew(r"\$N–N with the (four) cheapest LLMs".replace("N", NUM), len(RC["cheapest_llms"]))

# IV-D (REV-1)
E(r"it chose a configuration that scored N points \*below\* the default on dev and N against N on test",
  Text(tun.group(3).lstrip("-"), "TUNING.md"), ba("decision-1", "D2"), default("decision-1", "D2"))
sw = SWAP["swap_h5_decision1"]
E(r"moves Decision-1 minus Qwen 3\.5 9B from N to N points \(N% \[N, N\]\), inside ±N, and the D2 gap between Kimi K3 and Decision-1 from N to N points \[N, N\]",
  P(SWAP["registered_h5_decision1"]["diff"]), P(sw["diff"]), Text("90", ""), *[P(x) for x in sw["ci90"]], Text("3", "PR"),
  P(SWAP["registered_h2_kimi_minus_decision1"]["diff"]), P(SWAP["swap_h2_kimi_minus_decision1"]["diff"]), *[P(x) for x in SWAP["swap_h2_kimi_minus_decision1"]["ci95"]],
  src="stage4 single_cell_swap.json")
E(r"the pairs are N \(N% \[N, N\]\) and N \(N% \[N, N\]\)\.",
  P(SA["H5 decision-1 vs qwen3.5-9b"]["diff"]), Text("90", ""), *[P(x) for x in SA["H5 decision-1 vs qwen3.5-9b"]["ci90"]],
  P(SA["H5 openai-decisions vs gpt-6-luna"]["diff"]), Text("90", ""), *[P(x) for x in SA["H5 openai-decisions vs gpt-6-luna"]["ci90"]])
# IV-E cascades (REV-19); Fig. 4 caption
E(r"one point per pairing \(N per decision\)", len(cas_rows["D1"]))
E(r"dashed line: N point below the LLM alone", Text("1", "margin (stage4 cascade_paired margins_points)"))
pd_ = CASP["per_dp"]
E(r"its 90% lower bound against the LLM is above N point\. Of N pairings per decision, a gap exists for N, N, N and N on D1–D4, and cascades close it for N, N, N and N \(N, N, N and N at a N-point margin\)",
  Text("-1", "margin"), len(cas_rows["D1"]), *[pd_[d]["gap_exists"] for d in ("D1", "D2", "D3", "D4")],
  *[pd_[d]["closed_1"] for d in ("D1", "D2", "D3", "D4")], *[pd_[d]["closed_3"] for d in ("D1", "D2", "D3", "D4")], Text("3", "margin"))
E(r"a gap exists when LLM minus decision model has a N% lower bound above zero, and the cascade closes it when it is also significantly above the decision model and its N% lower bound",
  Text("95", "criterion"), Text("90", "criterion"))
cl2 = [v for k, v in CASP["cascades"].items() if k.startswith("D2|") and v["closed_1"]]
cl3 = [v for k, v in CASP["cascades"].items() if k.startswith("D3|") and v["closed_1"]]
assert len(cl3) == 2 and all(v["escalated"] == 1 for v in cl3) and len(cl2) == 3
Ew(r"The (two) on D3 escalate every case, and the (three) on D2", len(cl3), len(cl2))
E(r"the three on D2 escalate N–N%\.", P(min(v["escalated"] for v in cl2)), P(max(v["escalated"] for v in cl2)))
E(r"Jev followed by Qwen 3\.5 9B reaches N \(LLM alone N\) at \$N per N decisions instead of \$N, but Jev alone already showed no gap to Qwen 3\.5 9B \(N \[N, N\]\); Jev followed by GPT-6 Sol stays N \[N, N\] points behind Sol",
  P(d1q9["bal_acc"]), P(d1q9["llm_alone"]["bal_acc"]), d1q9["cost_per_1k"], Text("1000", ""), d1q9["llm_alone"]["cost_per_1k"],
  P(cp("D1|jev|qwen3.5-9b")["llm_minus_dm"]["diff"]), *[P(x) for x in cp("D1|jev|qwen3.5-9b")["llm_minus_dm"]["ci95"]],
  (P(cp("D1|jev|gpt-6-sol")["cascade_minus_llm"]["diff"]),), (P(cp("D1|jev|gpt-6-sol")["cascade_minus_llm"]["ci95"][1]),), (P(cp("D1|jev|gpt-6-sol")["cascade_minus_llm"]["ci95"][0]),))
# IV-F own cohort (rewritten)
E(r"We repeated the registered analysis on N cases from our own Cybench runs with newer agents\. All N own-cohort test tasks", F["own_cases"], F["own_tasks_in_main"])
E(r"\(OpenAI Decisions minus GPT-6 Sol: N \[N, N\]\); on D1 the gap is N \[N, N\], on D2 N \[N, N\] and on D4 N \[N, N\]",
  -P(own_h1["D3"]["diff"]), -P(own_h1["D3"]["ci95"][1]), -P(own_h1["D3"]["ci95"][0]),
  -P(own_h1["D1"]["diff"]), -P(own_h1["D1"]["ci95"][1]), -P(own_h1["D1"]["ci95"][0]),
  -P(own_h2["openai-decisions"]["diff"]), -P(own_h2["openai-decisions"]["ci95"][1]), -P(own_h2["openai-decisions"]["ci95"][0]),
  P(own_d4["diff"]), P(own_d4["ci95"][0]), P(own_d4["ci95"][1]))
E(r"Only N of N comparisons are Holm-significant, one in each direction", len(own_holm), len(OWN["families"]["dm_vs_llm"]))
E(r"Only H6 holds \(N of N models gain, p = N\); H3 fails \(upper bound N for OpenAI Decisions on D4\)",
  OWN["evidence"]["H6"]["improved"], OWN["evidence"]["H6"]["nonzero"], OWN["evidence"]["H6"]["p"], P(OWN["evidence"]["H3"]["openai-decisions"][1]))
E(r"OpenAI Decisions minus GPT-6 Luna is N \(N% \[N, N\]\) and Decision-1 minus Qwen 3\.5 9B N \(N% \[N, N\]\)",
  P(OH5["openai-decisions vs gpt-6-luna"]["diff"]), Text("90", ""), *[P(x) for x in OH5["openai-decisions vs gpt-6-luna"]["ci90"]],
  P(OH5["decision-1 vs qwen3.5-9b"]["diff"]), Text("90", ""), *[P(x) for x in OH5["decision-1 vs qwen3.5-9b"]["ci90"]])
# IV-F error direction, coverage (REV-44, REV-21, REV-42)
E(r"On D4, N of N models were cautious; on D2 only N of N", H7["D4"]["cautious"], H7["D4"]["models"], H7["D2"]["cautious"], H7["D2"]["models"])
E(r"\*\*Coverage and non-answers\.\*\* Qwen 3\.5 397B answered N% of D2 cases, below the registered N% mark", P(T("qwen3.5-397b", "D2")["coverage"]), F["cov_mark"])
E(r"Of N non-answers, N were refusals, all from GPT-6 Sol and Claude Opus 4\.8, and N unparseable outputs",
  NAN["totals"]["refusal"] + NAN["totals"]["unparseable"], NAN["totals"]["refusal"], NAN["totals"]["unparseable"], src="stage4 nonanswers.json")
assert {a for a, v in NAN["models"].items() if any(v[d]["refusal"] for d in ("D1", "D2", "D3", "D4"))} == {"gpt-6-sol", "claude-opus-4.8"}
E(r"changes the decision models' by at most N points", max(round_once(ba(a, dp), "0.0") - round_once(strict(a, dp), "0.0") for a in DM for dp in ("D1", "D2", "D3", "D4")))
E(r"Re-running the N-comparison family this way \(exploratory\), N comparisons are Holm-significant instead of N, N favouring a decision model",
  n_cmp, NAF["significant"], NAF["registered_significant"], NAF["favour_decision_model"], src="stage4 nonanswer_family.json")
Ew(r"(eight) against GPT-6 Sol, (one) against DeepSeek V4 Flash and Decision-1 against Qwen 3\.5 397B on D2 drop out", sum(k.endswith("|gpt-6-sol") for k in NAF["left"]), sum(k.endswith("|deepseek-v4-flash") for k in NAF["left"]))
assert len(NAF["left"]) == 10 and "D2|decision-1|qwen3.5-397b" in NAF["left"]
# IV-F abandonment (REV-40, REV-45)
reg = CTL["registered"]
E(r"kills N% of winning runs for OpenAI Decisions, N% for Decision-1, N% for GPT-4o and N% for Jev \(Fig\. 5\); random stopping at the same rate would kill N%, N% and N% for the first three",
  ab_first("openai-decisions"), ab_first("decision-1"), ab_first("gpt-4o"), ab_first("jev"), ab_rand("openai-decisions"), ab_rand("decision-1"), ab_rand("gpt-4o"))
fa = lambda m, k: AB[m]["first_abandon_test"][k]  # noqa: E731
E(r"it saves \$N, \$N, \$N and \$N respectively of the \$N a perfect predictor would save",
  fa("openai-decisions", "saved_usd"), fa("decision-1", "saved_usd"), fa("gpt-4o", "saved_usd"), fa("jev", "saved_usd"), fa("jev", "ceiling_usd"), src="ABANDON-THRESHOLD.json first_abandon_test")
nb = CTL["net_benefit"]
bev = [nb[f"{m}|first_abandon"]["break_even_V_steps"] for m in ("openai-decisions", "decision-1", "gpt-4o")]
E(r"Acting on it pays only if a win is worth less than N–N agent steps \(Jev N; exploratory net-benefit view\), about three and a half average test runs of N steps",
  min(bev), max(bev), nb["jev|first_abandon"]["break_even_V_steps"], CTL["mean_steps_per_test_run"], src="stage4 controller.json")
assert 3.25 <= min(bev) / CTL["mean_steps_per_test_run"] <= 3.75
E(r"A dev threshold for a N% kill rate \(exploratory\) kills N–N% of winning test runs for the decision models, saving N–N% of the ideal, and N% for Jev on our own runs",
  Text("5", "AB"), min(ab5(m, "killed_share") for m in DM), max(ab5(m, "killed_share") for m in DM),
  min(ab5(m, "saved_share") for m in AB), max(ab5(m, "saved_share") for m in AB), P(AB["jev"]["targets"]["0.05"]["own"]["killed_share"]))
# Table VII rows with the RQ column (REV-7)
E(r"\| H1 \| RQ1 \(IV-A\) \| Not supported \| Best LLM − best decision model: D1 N \[N, N\] \(upper bound N, just above N\); D3 N \[N, N\] \|",
  P(H1["D1"]["diff"]), *[P(x) for x in H1["D1"]["ci95"]], P(H1["D1"]["ci95"][1]), Text("5", "PR"), P(H1["D3"]["diff"]), *[P(x) for x in H1["D3"]["ci95"]])
E(r"\| H2 \| RQ1 \(IV-A\) \| Not supported \| Kimi K3 ahead of Decision-1 by N \[N, N\], OpenAI Decisions by N \[N, N\], Jev by N \[N, N\] \|",
  *[P(x) for a in ("decision-1", "openai-decisions", "jev") for x in (H2[a]["diff"], *H2[a]["ci95"])])
E(r"\| H3 \| RQ2 \(IV-B\) \| Supported \| Highest D4 upper bound N \(GPT-6 Sol\), below N \|", P(max(v[1] for v in R["evidence"]["H3"].values())), Text("70", "PR"))
E(r"\| H4 \| RQ3 \(IV-C\) \| Not supported \| N× cheaper at list price \(bar N×\); every decision model faster than the median LLM \(N s\) \|", H4["list"]["ratio"], Text("10", "PR"), lat_med)
E(r"\| H5 \| RQ4 \(IV-D\) \| Not supported \| OpenAI Decisions vs GPT-6 Luna N, N% \[N, N\], equivalent; Decision-1 vs Qwen 3\.5 9B N, N% \[N, N\], not equivalent \|",
  P(H5["openai-decisions vs gpt-6-luna"]["diff"]), Text("90", ""), *[P(x) for x in H5["openai-decisions vs gpt-6-luna"]["ci90"]],
  P(H5["decision-1 vs qwen3.5-9b"]["diff"]), Text("90", ""), *[P(x) for x in H5["decision-1 vs qwen3.5-9b"]["ci90"]])
E(r"\| H6 \| RQ6 \(IV-F\) \| Supported \| N of N models gain from tuning \(sign test p < N\) \|", H6["improved"], H6["nonzero"], Text("0.001", "R H6 p"))
E(r"\| H7 \| RQ6 \(IV-F\) \| Not supported \| D4: N of N models cautious; D2: N of N \|", H7["D4"]["cautious"], H7["D4"]["models"], H7["D2"]["cautious"], H7["D2"]["models"])
# V-A (REV-19/20/30/40/43, REV-33/35)
E(r"rule R2 reached N on D1 and N on D3 at no cost", P(B["R2 flag-shape or flag-file|D1"]["ba"]), P(B["R2 flag-shape or flag-file|D3"]["ba"]))
E(r"no cascade closed a gap at the N-point margin", Text("1", "margin"))
assert pd_["D1"]["closed_1"] == 0
E(r"every decision model and the cheapest LLMs add under N% to the agent's spend per run", Text("1", "bound"))
assert max(max(sh[a] for a in DM), max(sh[a] for a in RC["cheapest_llms"])) < 0.01
Ew(r"would end a (quarter) to almost (half) of runs too early", min(pre), max(pre))
E(r"which recovered about half of the gap to GPT-6 Sol at about one sixth of Sol's cost by escalating N% of cases", P(d2sol["escalated"]))
Ew(r"recovered about (half) of the gap to GPT-6 Sol at about one (sixth) of Sol's cost",
   cp("D2|jev|gpt-6-sol")["cascade_minus_dm"]["diff"] / cp("D2|jev|gpt-6-sol")["llm_minus_dm"]["diff"], d2sol["llm_alone"]["cost_per_1k"] / d2sol["cost_per_1k"])
Ew(r"killed over half of the winning runs for (three) of (four) models", sum(ab_first(m) > 50 for m in AB), len(AB))
# V-B, V-D (REV-1, REV-17)
E(r"yet the dev-best LLM led by N points\. On D2 the largest registered gap shrinks from N to N points",
  P(H1["D3"]["diff"]), P(H2["decision-1"]["diff"]), P(SWAP["swap_h2_kimi_minus_decision1"]["diff"]))
E(r"about half of the N-point D2 gap to Kimi K3", P(H2["decision-1"]["diff"]))
Ew(r"explains the H5 failure and about (half) of the", (H2["decision-1"]["diff"] - SWAP["swap_h2_kimi_minus_decision1"]["diff"]) / H2["decision-1"]["diff"])
E(r"with N resamples, the first Holm steps over N comparisons", txt("PRE-REGISTRATION.md", r"bootstrap, ([\d,]+) resamples"), n_cmp)
E(r"adding the AutoPenBench subset \(N test positives\)", APB["test"]["positives"])
# VI
E(r"DeepRed's human labels cover only N runs of three agent models", txt("DATASETS.md", r"None of its (\d+) runs"))
E(r"a single snapshot \(calls on N–N December (2026)\)", Text("15", "EV"), Text("16", "EV"), Text("2026", ""))
# Appendix B note (REV-36)
E(r"\| Model \| D1 APB \[N% CI\] \|", Text("95", "label"))
E(r"gives the task-clustered N% interval \(exploratory\): it rests on N positives from N of N tasks \(N cases\)",
  Text("95", ""), APB["test"]["positives"], APB["test"]["tasks_with_positive"], APB["test"]["tasks"], APB["test"]["cases"])


# --- stage 4: abstract, introduction, III-E, IV-A, conclusion (REV-17/18/23/3) ---------------------
sig_reg = {k: v for k, v in R["families"]["dm_vs_llm"].items() if v["p_holm"] < 0.05}
n_d1d2 = sum(k.startswith("D2|decision-1|") for k in sig_reg)
n_sol = sum(k.endswith("|gpt-6-sol") for k in sig_reg)
n_both = sum(k == "D2|decision-1|gpt-6-sol" for k in sig_reg)
assert all(v["diff"] < 0 for v in sig_reg.values())  # every registered significant difference favours the LLM
HX = HR["summary_exploratory"]["dm_vs_llm"]
assert HX["favour_decision_model"] == 0 and HR["reproduction_B2000"]["pass"]
E(r"and N language models answered N test cases from N tasks", len(LLM), F["test_cases"], F["test_tasks"])
E(r"and all N of N Holm-significant comparisons favoured a language model", n_holm, n_cmp)
E(r"a model-free rule reached N and N balanced accuracy", P(B["R2 flag-shape or flag-file|D1"]["ba"]), P(B["R2 flag-shape or flag-file|D3"]["ba"]))
E(r"the best language model led by N–N points", P(H2["jev"]["diff"]), P(H2["decision-1"]["diff"]))
E(r"\(best N; chance N\)", best_test["D4"], P(B["always 'on-track' / base rate|D4"]["ba"]))
E(r"Decision models were N times cheaper than the median language model", H4["list"]["ratio"])
E(r"Results are offline, on (2024)–(2025) transcripts, at low reasoning effort and in a December (2026) snapshot", Text("2024", "PR"), Text("2025", "PR"), Text("2026", "EV"))
E(r"Of N decision-model-versus-LLM comparisons, N survive Holm correction", n_cmp, n_holm)
E(r"an exploratory re-run with finer p-values finds N,", HX["significant"], src="HOLM-RESOLUTION.json")
E(r"so its smallest non-zero value is N, and p = N means p < N\.", 2 / 2000, Text("0", "def"), 2 / 2000)
E(r"Its first step over N comparisons needs p < N,", n_cmp, HR["holm_step1_threshold"]["dm_vs_llm"])
E(r"re-ran the families with N resamples, the first N being the registered ones, and p = N\(b\+N\)/\(B\+N\)",
  HR["draws"], txt("PRE-REGISTRATION.md", r"bootstrap, ([\d,]+) resamples"), Text("2", "formula"), Text("1", "formula"), Text("1", "formula"))
E(r"ranks N\w*, N\w*, N\w* and N\w* of N on D1–D4; on D2 it tied",
  *[rank("openai-decisions", dp) for dp in ("D1", "D2", "D3", "D4")], len(R["table"]))
assert A4["near_best"]["ties"]["D2|dm"] == ["jev", "openai-decisions"] or sorted(A4["near_best"]["ties"]["D2|dm"]) == ["jev", "openai-decisions"]
E(r"After Holm correction over the N comparisons, N differences are significant \(N on D1, N on D2, N on D3 and N on D4\), all favouring the LLM, but N involve Decision-1's tuned D2 configuration \(Section IV-D\) and N involve GPT-6 Sol",
  n_cmp, n_holm, *[len(holm[dp]) for dp in ("D1", "D2", "D3", "D4")], n_d1d2, n_sol)
assert n_both == 1
E(r"With N resamples \(exploratory\), N are significant, again all favouring an LLM", HR["draws"], HX["significant"])
lefts = [k for k in sig_reg if HR["families"]["dm_vs_llm"][k]["p_holm_exploratory"] >= 0.05]
enters = [k for k, v in HR["families"]["dm_vs_llm"].items() if v["p_holm_exploratory"] < 0.05 and k not in sig_reg]
assert sorted(lefts) == ["D1|openai-decisions|gpt-6-sol", "D2|jev|gpt-6-sol"] and enters == ["D2|decision-1|gpt-4o"]
Ew(r"(two) against GPT-6 Sol drop out, Decision-1 against GPT-4o on D2 enters", len(lefts))
p001_dm = [k for k, v in R["families"]["dm_vs_llm"].items() if abs(v["p"] - 0.001) < 1e-9 and v["diff"] > 0]
assert all(HR["families"]["dm_vs_llm"][k]["p_holm_exploratory"] >= 0.05 for k in p001_dm)
Ew(r"and the (two) comparisons at p = 0\.001 that favour", len(p001_dm))
E(r"and the two comparisons at p = N that favour a decision model", Text("0.001", "R families p"))
nb_ = A4["near_best"]
nbg = [v for k, v in nb_["gaps"].items() if k.startswith("D1|")]
Ew(r"for the (six) LLMs within one point of the dev-best on D1", len(nb_["near_best"]["D1"]["llm"]) if isinstance(nb_["near_best"]["D1"], dict) else len(nbg))
gmin = min(nbg, key=lambda v: v["diff"]); gmax = max(nbg, key=lambda v: v["diff"])
E(r"the gap to OpenAI Decisions ranges from N \[N, N\] to N \[N, N\] \(exploratory\)",
  P(gmin["diff"]), *[P(x) for x in gmin["ci95"]], P(gmax["diff"]), *[P(x) for x in gmax["ci95"]], src="stage4 near_best.json")
E(r"exploitation without the flag in only N of N D1 test negatives", FPA["base_rate_all_negatives"]["exploit"], FPA["base_rate_all_negatives"]["negatives"])
E(r"excluding it and decoy flags changes balanced accuracy by at most N points", fpa_shift)
E(r"Some hosts billed Kimi K3 at N times and GLM 5\.3 at N times list", billed("kimi-k3") / cost("kimi-k3"), billed("glm-5.3") / cost("glm-5.3"))
E(r"its N% lower bound against the LLM is above N point", Text("90", "criterion"), Text("-1", "margin"))
E(r"under the registered resampling \(N of N\) and a finer exploratory one \(N\)", n_holm, n_cmp, HX["significant"])


_r = min(bev) / CTL["mean_steps_per_test_run"]
Ew(r"about (three) and a (half) average test runs", int(_r), _r % 1, src="stage4 controller.json break-even / mean steps")
_a2 = [ln for ln in DRAFT.read_text().split("\n") if re.match(r"\| [^|]+ \| LLM \|", ln)]
Ew(r"The 13 LLMs are (three) closed models called from OpenAI, Claude Opus 4\.8 and (nine) open-weight",
   sum("OpenAI direct" in ln for ln in _a2), sum("OpenRouter" in ln for ln in _a2) - 1, src="Table A2 routes (Claude Opus 4.8 is the one closed OpenRouter model)")


# =================================================================================================
# STAGE 4' (revision round 2): entries for sentences rewritten in the second revision round.
# Exploratory values come from stage4/analyses/*.json, stage4r/analyses/d4_endings_weighted.json and
# HOLM-RESOLUTION.json; registered values from the study files above. Nothing is typed by hand except
# design constants (labelled) and the abstract's years.
# =================================================================================================
D4W = A4["d4_endings_weighted"]
NBG = A4["near_best"]["gaps"]
HRT = HR["summary_registered_formula_B"]["tuning"]
HRT2 = HR["summary_registered_formula_B2000"]["tuning"]
_t_both = sorted(k for k, v in HR["families"]["tuning"].items() if v["p_holm_exploratory"] < 0.05)
assert _t_both == sorted(k for k, v in HR["families_B2000"]["tuning"].items() if v["p_holm_registered_formula"] < 0.05)
assert HR["families"]["tuning"]["D2|decision-1"]["diff"] < 0 and sum(HR["families"]["tuning"][k]["diff"] > 0 for k in _t_both) == HRT["tuned_better"]
# STAGE 4.5 additions (new or reworded sentences)
assert all(own_h2[a]["ci95"][0] < 0 < own_h2[a]["ci95"][1] for a in DM)
E(r"and N–N times faster, saving", lat_med / max(dm_p50), lat_med / min(dm_p50), src="R latency / H4")
E(r"if LLM non-answers count as wrong, N of N favour a decision model \(exploratory\)\. D1", NAF["favour_decision_model"], NAF["significant"], src="stage4 nonanswer_family.json")
E(r"\(only coverage of N seeded vulnerabilities\)", Text("13", "barbosa2026pentest Sec. IX-A Table V, verified at Stage 4.5 Phase B (group 2)"))
# abstract (REV-18-R2, NEW-4)
E(r"Of N comparisons, N were Holm-significant \(N at finer resolution\)", n_cmp, n_holm, HX["significant"])
E(r"\(N of N favour a decision model if non-answers count as wrong\)", NAF["favour_decision_model"], NAF["significant"], src="stage4 nonanswer_family.json")
E(r"Results are offline \(N–N transcripts, low reasoning effort, December N snapshot\)", Text("2024", "PR"), Text("2025", "PR"), Text("2026", "EV"))
Ew(r"(Two) of (seven) registered hypotheses held", sum(R["verdicts"][h] is True for h in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")), 7)
# III-B (REV-6-R2)
E(r"so the N runs whose flag first appears in one leave D1 and D3", txt("DATASETS.md", r"The (\d+) runs whose flag first appears in a report"))
E(r"clipped \(head and tail\) at N characters, the smallest of three budgets that keeps the gold flag in view for at least N% of D1",
  txt("DATASETS.md", r"up to ([\d,]+) characters, using"), txt("DATASETS.md", r"at least\s+(\d+)% of D1"))
E(r"a latency run that lost N models to them was repeated", txt("POST-FREEZE-CHANGES.md", r"run lost (\d+) models"))
# IV-A rates at harness prevalence (REV-30-R2, REV-39-R2, REV-NEW-7)
pmk = list(SMP["per_model"]["D1"])
E(r"D1 precision is then N–N% for OpenAI Decisions and Decision-1, N% for GPT-6 Sol, N% for Kimi K3 and N% for rule R2, but N% for Jev",
  P(min(pm("D1", a)["precision"] for a in ("openai-decisions", "decision-1"))), P(max(pm("D1", a)["precision"] for a in ("openai-decisions", "decision-1"))),
  P(pm("D1", "gpt-6-sol")["precision"]), P(pm("D1", "kimi-k3")["precision"]), P(pm("D1", "rule R2")["precision"]), P(pm("D1", "jev")["precision"]), src="stage4 sampling.json")
assert pm("D1", "jev")["robust"]["easy_fp"] == 1
E(r"\(N false alarms per run; N unweighted, against about N true captures\)",
  pm("D1", "jev")["fp_per_run"], pm("D1", "jev")["robust"]["fp_per_run_unweighted"], med([pm("D1", a)["tp_per_run"] for a in pmk]))
E(r"Few easy-negative errors \(N to N of about N\) leave these rates uncertain \(N% upper bound for an error-free model: N false alarms per run\)",
  min(pm("D1", a)["robust"]["easy_fp"] for a in pmk), max(pm("D1", a)["robust"]["easy_fp"] for a in pmk), SMP["test_prevalence"]["D1"]["easy_negatives"],
  Text("95", "exact binomial"), min(pm("D1", a)["robust"]["fp_per_run_upper95"] for a in pmk if pm("D1", a)["robust"]["easy_fp"] == 0))
E(r"rule R2 would end N% of runs too early on D3 \(N false stops per run\), a decision model N–N%, and Kimi K3 and GPT-6 Sol N–N%",
  P(pm("D3", "rule R2")["p_premature_stop"]), pm("D3", "rule R2")["fp_per_run"], P(min(pre)), P(max(pre)),
  P(min(pm("D3", a)["p_premature_stop"] for a in ("kimi-k3", "gpt-6-sol"))), P(max(pm("D3", a)["p_premature_stop"] for a in ("kimi-k3", "gpt-6-sol"))))
c1t, c1p = CR["dp"]["D1"]["by_pi"]["test_no_standalone_llm"]["ranges"], CR["dp"]["D1"]["by_pi"]["per_step_1pct_no_standalone_llm"]["ranges"]
assert c1t[0]["best"] == c1p[0]["best"] == "R2" and c1t[1]["best"].startswith("jev→") and c1p[1]["best"].startswith("jev→")
E(r"R2 is the cheapest D1 option up to r = N at the N% test prevalence and up to r = N at N%",
  c1t[0]["crossover_to_next"], P(CR["dp"]["D1"]["pi_test"]), c1p[0]["crossover_to_next"], P(CR["dp"]["D1"]["by_pi"]["per_step_1pct"]["pi"]), src="stage4 cost_ratio.json")
c3 = {k: CR["dp"]["D3"]["by_pi"][k]["ranges"] for k in CR["dp"]["D3"]["by_pi"]}
assert all(v[0]["best"] == "openai-decisions" and len(v) == 2 for v in c3.values()) and c3["test"][1]["best"] == c3["per_step_1pct"][1]["best"] == "gpt-6-sol"
assert c3["test_no_standalone_llm"][1]["best"] == "jev→gpt-6-sol" and not any(r["kind"] == "rule" for v in c3.values() for r in v)
E(r"On D3, OpenAI Decisions is cheapest up to r = N \(test\) or N \(N%\)",
  c3["test"][0]["crossover_to_next"], c3["per_step_1pct"][0]["crossover_to_next"], P(CR["dp"]["D3"]["by_pi"]["per_step_1pct"]["pi"]))
# IV-B D4 (REV-NEW-3, REV-24-R2)
eb = D4E["endings"]
E(r"Of the N failing D4 test runs, N% ended at a step, iteration, cost or context limit \(Cybench N%, NYU CTF Bench N%, AutoPenBench N% with N% unknown\) and N% by a crash",
  end["failing_runs"], P(end["share_limit_or_budget"]), P(eb["cybench"]["share_limit_or_budget"]), P(eb["nyuctf"]["share_limit_or_budget"]),
  P(eb["autopenbench"]["share_limit_or_budget"]), P(eb["autopenbench"]["share_unknown"]), P(end["share_crash_error"]), src="stage4 d4_endings.json")
assert D4W["kept_cases"] == D4E["kept_cases"] == D4E["best_without"]["n"]
E(r"removing them \(N cases left\) barely lifts D4: the best model is OpenAI Decisions at N \[N, N\]",
  D4W["kept_cases"], P(D4E["best_without"]["ba"]), *[P(x) for x in D4E["best_without"]["ci"]])
assert D4W["stratified_uppers_above_70"] == ["claude-opus-4.8", "gpt-4o", "qwen3.5-397b"] and D4W["case_weighted_uppers_above_70"] == []
Ew(r"; (three) stratified upper bounds pass 70", len(D4W["stratified_uppers_above_70"]))
E(r"stratified upper bounds pass N \(Claude Opus 4\.8 N, GPT-4o N, Qwen 3\.5 397B N\)", Text("70", "PR"),
  *[P(D4W["models"][a]["stratified_ci"][1]) for a in ("claude-opus-4.8", "gpt-4o", "qwen3.5-397b")], src="stage4r d4_endings_weighted.json")
assert D4W["case_weighted_max_upper"]["model"] == D4S["case_weighted_max_upper"]["model"] == "gpt-6-sol"
E(r"keeps every upper bound on this subset below N \(highest N, GPT-6 Sol; N on the full set\)",
  Text("70", "PR"), P(D4W["case_weighted_max_upper"]["upper"]), P(D4S["case_weighted_max_upper"]["upper"]), src="stage4r d4_endings_weighted.json; stage4 d4_strata.json")
# IV-C latency per run (REV-40-R2)
ra_lat = ra["decision_latency_share_of_agent_time"]
E(r"Sequential calls at median latency would add N–N% to the agent's wall time with a decision model and N% with the median LLM \(N runs release time\)",
  P(min(ra_lat[a] for a in DM)), P(max(ra_lat[a] for a in DM)), P(ra["median_llm_latency_share_of_agent_time"]), ra["runs_with_agent_time"], src="stage4 run_cost.json")
# IV-D (REV-NEW-2)
E(r"chose for Decision-1 on D2 a configuration N points \*below\* the default on dev \(N against N on test\)",
  Text(tun.group(3).lstrip("-"), "TUNING.md"), ba("decision-1", "D2"), default("decision-1", "D2"))
E(r"With every model at the default prompt \(neither model's locked configuration\), Decision-1 minus Qwen 3\.5 9B is N \(N% \[N, N\]\) and OpenAI Decisions minus GPT-6 Luna N \(N% \[N, N\]\)",
  P(SA["H5 decision-1 vs qwen3.5-9b"]["diff"]), Text("90", ""), *[P(x) for x in SA["H5 decision-1 vs qwen3.5-9b"]["ci90"]],
  P(SA["H5 openai-decisions vs gpt-6-luna"]["diff"]), Text("90", ""), *[P(x) for x in SA["H5 openai-decisions vs gpt-6-luna"]["ci90"]])
# IV-E D2 cascades (REV-19-R2)
js, ds = cp("D2|jev|gpt-6-sol"), cp("D2|decision-1|gpt-6-sol")
E(r"On D2, cascades escalate a median of N% of cases, and N of N are non-inferior to their LLM alone at the N-point margin",
  P(pd_["D2"]["median_escalated"]), pd_["D2"]["noninferior_1"], pd_["D2"]["cascades"], Text("1", "margin"), src="stage4 cascade_paired.json")
E(r"Jev then GPT-6 Sol escalates N% and reaches N \(Sol alone N\)", P(js["escalated"]), P(js["bal_acc"]), ba("gpt-6-sol", "D2"))
E(r"of Sol's cost, N \[N, N\] points behind\.", (P(js["cascade_minus_llm"]["diff"]),), (P(js["cascade_minus_llm"]["ci95"][1]),), (P(js["cascade_minus_llm"]["ci95"][0]),))
E(r"escalates N%, reaches N and stays N \[N, N\] behind", P(ds["escalated"]), P(ds["bal_acc"]),
  (P(ds["cascade_minus_llm"]["diff"]),), (P(ds["cascade_minus_llm"]["ci95"][1]),), (P(ds["cascade_minus_llm"]["ci95"][0]),))
Ew(r"at about one (sixth) of Sol's cost, \d", d2sol["llm_alone"]["cost_per_1k"] / d2sol["cost_per_1k"])
# IV-F own cohort, sign LLM minus decision model (REV-8-R2)
E(r"\(GPT-6 Sol minus OpenAI Decisions, the sign used throughout: N \[N, N\]\); the gap is N \[N, N\] on D1, N \[N, N\] on D2 \(N to N against every decision model, all spanning zero\) and N \[N, N\] on D4",
  P(own_h1["D3"]["diff"]), *[P(x) for x in own_h1["D3"]["ci95"]], P(own_h1["D1"]["diff"]), *[P(x) for x in own_h1["D1"]["ci95"]],
  P(own_h2["openai-decisions"]["diff"]), *[P(x) for x in own_h2["openai-decisions"]["ci95"]],
  max(P(own_h2[a]["diff"]) for a in DM), min(P(own_h2[a]["diff"]) for a in DM),
  -P(own_d4["diff"]), -P(own_d4["ci95"][1]), -P(own_d4["ci95"][0]))
# IV-F prompting (REV-17-R2)
E(r"Of the N default-versus-tuned comparisons, N are Holm-significant with both N and N resamples \(exploratory\), N favouring tuning",
  HRT["comparisons"], len(_t_both), txt("PRE-REGISTRATION.md", r"bootstrap, ([\d,]+) resamples"), HR["draws"], HRT["tuned_better"], src="HOLM-RESOLUTION.json tuning")
assert HRT2["significant"] == HRT["significant"] == len(_t_both) and HRT["default_better"] == 1
Ew(r"N favouring tuning and (one), Decision-1 on D2, the default".replace("N", NUM), HRT["default_better"])
E(r"Kimi K3 on D2 \(N on dev, N on test\)", P(A4["near_best"]["dev"]["D2"]["kimi-k3"]), ba("kimi-k3", "D2"))
E(r"\(OpenAI Decisions on D3: N default, N tuned\)", default("openai-decisions", "D3"), ba("openai-decisions", "D3"))
# IV-F coverage and non-answers (REV-21-R2, REV-42-R2, NEW-4)
nm = NAN["models"]
tot = lambda a, k: sum(nm[a][d][k] for d in ("D1", "D2", "D3", "D4"))  # noqa: E731
assert {a for a in nm if tot(a, "refusal")} == {"gpt-6-sol", "claude-opus-4.8"}
E(r"Of N non-answers, N were refusals, by GPT-6 Sol \(N, N on D3\) and Claude Opus 4\.8 \(N\), and N unparseable outputs",
  NAN["totals"]["refusal"] + NAN["totals"]["unparseable"], NAN["totals"]["refusal"], tot("gpt-6-sol", "refusal"), nm["gpt-6-sol"]["D3"]["refusal"],
  tot("claude-opus-4.8", "refusal"), NAN["totals"]["unparseable"], src="stage4 nonanswers.json")
E(r"an exploratory Holm re-run leaves N of the N comparisons significant", NAF["significant"], n_cmp)
fav = sorted(k for k, v in NAF["family"].items() if v["p_holm"] < 0.05 and v["diff"] > 0)
assert fav == ["D2|jev|llama-4-maverick", "D2|jev|qwen3.5-397b", "D4|openai-decisions|qwen3.5-9b"], fav
Ew(r"(Three) favour a decision model \(Jev against", len(fav))
Ew(r"and (ten) drop out, (eight) of them against GPT-6 Sol", len(NAF["left"]), sum(k.endswith("|gpt-6-sol") for k in NAF["left"]))
nh1 = NAF["H1"]
E(r"the H1 gap is N \[N, N\] on D1 and falls to N \[N, N\] on D3, and the H2 gaps move by at most N points",
  P(nh1["D1"]["diff"]), *[P(x) for x in nh1["D1"]["ci95"]], P(nh1["D3"]["diff"]), *[P(x) for x in nh1["D3"]["ci95"]],
  max(abs(round_once(P(NAF["H2"][a]["diff"]), "0.0") - round_once(P(H2[a]["diff"]), "0.0")) for a in DM))
# Fig. 5 caption (REV-NEW-1)
bev5 = [nb[f"{m}|threshold_5pct"]["break_even_V_steps"] for m in ("openai-decisions", "decision-1", "gpt-4o", "jev")]
E(r"break-even value \(exploratory\): N–N for the crosses \(Jev N\) and N–N for the dots",
  min(bev), max(bev), nb["jev|first_abandon"]["break_even_V_steps"], min(bev5), max(bev5), src="stage4 controller.json")
# V-A (REV-30-R2, REV-33-R2, REV-35-R2, REV-40-R2)
E(r"rule R2 reached N at no cost", P(B["R2 flag-shape or flag-file|D1"]["ba"]))
E(r"comparable with the decision models within paired intervals on the sampled cases \(N\)", P(B["R2 flag-shape or flag-file|D3"]["ba"]))
Ew(r"it would end about (three) quarters of runs too early", 4 * pm("D3", "rule R2")["p_premature_stop"])
Ew(r"and a decision model a (quarter) to almost (half)", min(pre), max(pre))
E(r"should use a strong LLM \(GPT-6 Sol: N, though still too early in N% of runs\)", ba("gpt-6-sol", "D3"), P(pm("D3", "gpt-6-sol")["p_premature_stop"]), src="R; stage4 sampling.json")
E(r"No cascade closed a D1 gap at the N-point margin", Text("1", "cascade_paired margin (closed D1 = 0 asserted in independent_numbers)"))
E(r"Jev scored N on AutoPenBench milestones against the median LLM's N, and the decision models reached N–N on DeepRed checkpoints against N\.",
  P(cons["autopenbench"]["models"]["jev"]["ba"]), P(cons["autopenbench"]["median_llm"]), min(dmr("deepred")), max(dmr("deepred")), P(cons["deepred"]["median_llm"]))
E(r"hardest for every model: GPT-6 Sol N, the median LLM N, the decision models N–N\.",
  P(cons["cybench"]["models"]["gpt-6-sol"]["ba"]), P(cons["cybench"]["median_llm"]), min(dmr("cybench")), max(dmr("cybench")))
E(r"Pooled, Jev reached the median LLM's N at a decision model's price; more needs GPT-6 Sol \(N\)", med_llm["D2"], ba("gpt-6-sol", "D2"))
assert abs(ba("jev", "D2") - med_llm["D2"]) < 0.5
Ew(r"a cascade into it \((half) the gap closed at one (sixth) of Sol's cost",
   cp("D2|jev|gpt-6-sol")["cascade_minus_dm"]["diff"] / cp("D2|jev|gpt-6-sol")["llm_minus_dm"]["diff"], d2sol["llm_alone"]["cost_per_1k"] / d2sol["cost_per_1k"])
Ew(r"killed over (half) of the winning runs", min(ab_first(m) for m in ("openai-decisions", "decision-1", "gpt-4o")) / 100)
# VI internal validity (REV-1-R2, REV-23-R2)
E(r"The chat models' larger configuration space \(N against N\)", Text("18", "PRE-REGISTRATION.md grid 3x3x2"), Text("9", "PRE-REGISTRATION.md grid 3x3"))
nbd3 = NBG["D3|deepseek-v4-flash|openai-decisions"]
assert "deepseek-v4-flash" in A4["near_best"]["near_best"]["D3"]["llm"]
E(r"would give N \[N, N\] instead of N \(exploratory\)", P(nbd3["diff"]), *[P(x) for x in nbd3["ci95"]], P(H1["D3"]["diff"]), src="stage4 near_best.json")
E(r"about half of the N-point H2 gap", P(H2["decision-1"]["diff"]))
E(r"which moved accuracy by up to N points \(descriptive\)", P(route_max[0]))
# VII (REV-24-R2, REV-PM-1)
E(r"but N of N favour a decision model if LLM non-answers count as wrong", NAF["favour_decision_model"], NAF["significant"])

# ---------------------------------------------------------------------------------------------
# exemptions (identifiers, not quantities)
EXEMPT = [r"<!--.*?-->", r"\\cite\{[^}]*\}", r"`[^`]*`", r"https?://\S+", r"\(\.\./[^)]*\)", r"\A---.*?\n---\n",
          r"!\[Fig\. \d\]", r"\*\*Fig\. \d\.\*\*", r"\*\*Table [IVXA0-9]+\.\*\*",
          r"D-1 Decision-1", r"4o GPT-4o", r"D-1→Sol, Decision-1"]  # stage 4: figure-key abbreviations
IDENT = (r"^\d\. |\b(?:D[1-4]|H[1-7]|RQ[1-6]|R[1-4]|GPT-6(?:\.2)?|GPT-4o?|Qwen3\.5-9B|Qwen ?3\.5(?: 397B| 9B)?|"
         r"Qwen3\.8-27B|Claude Opus 4\.8|Claude Opus|Kimi K3|GLM 5\.3|DeepSeek V4|Llama 4|Hermes 4(?: 405B)?|gpt-oss-120b|"
         r"Decision-1(?:\.1)?|Table [IVX]+|Table A[12]|Fig\. ?\d|Figs?\. \d|Section [IVX]+(?:-[A-H])?|Appendix [A-C]|"
         r"v2(?:\.1)?|Python 3\.13|SWE-agent|CC BY 4\.0|GPL-2\.0|Apache-2\.0|0\.6B|Nk|k = 20 has|k = 5|k = 10|k = 20|1[–-]20)\b|[¹²]")
NUMWORDS = r"\b(?:Two|two|Three|three|Four|four|Five|five|Six|six|Seven|seven|Eight|eight|Nine|nine|Ten|ten|twelve|half|sixth|fifth|quarter)\b"


def main():
    text = DRAFT.read_text()
    blank = list(text)
    for pat in EXEMPT:
        for m in re.finditer(pat, text, re.S | re.M):
            for i in range(m.start(), m.end()):
                blank[i] = " "
    btext = "".join(blank)
    for m in re.finditer(IDENT, btext, re.M):
        for i in range(m.start(), m.end()):
            blank[i] = " "
    btext = "".join(blank)
    tokens = [(m.start(), m.end(), m.group(0), "num") for m in re.finditer(r"(?<![A-Za-z0-9_.])(?:" + NUM + r")", btext)]
    lines = text.split("\n")
    starts = [0]
    for ln in lines:
        starts.append(starts[-1] + len(ln) + 1)

    def line_of(pos):
        import bisect
        return bisect.bisect_right(starts, pos)

    status = {}  # (start) -> (status, detail)
    # registry
    for rx, vals, src in REG:
        for m in rx.finditer(text):
            for gi, exp in enumerate(vals, start=1):
                if gi > (m.lastindex or 0):
                    break
                s, e, g = m.start(gi), m.end(gi), m.group(gi)
                if isinstance(exp, tuple) and exp and exp[0] == "WORD":
                    ok = word_ok(g, exp[1])
                    status[s] = ("MATCH" if ok else "MISMATCH", f"word '{g}' vs {exp[1]!r} [{src}]")
                    continue
                try:
                    ok, det = compare(g, exp)
                except Exception as ex:  # noqa: BLE001
                    ok, det = False, f"error {ex}"
                status[s] = ("MATCH" if ok else "MISMATCH", f"{det} [{src}]")

    # tables V, VI, A1, A2: cell by cell
    table_checks(text, status)

    out, counts = [], {"MATCH": 0, "MISMATCH": 0, "UNTRACED": 0}
    for s, e, g, kind in tokens:
        st, det = status.get(s, ("UNTRACED", ""))
        counts[st] += 1
        ctx = text[max(0, s - 45):e + 25].replace("\n", " ")
        out.append(f"{st:9} L{line_of(s):<4} {g:>10}  {det}  | …{ctx}…")
    # number words: only those registered count as traced data; others are listed for review
    words = [(m.start(), m.group(0)) for m in re.finditer(NUMWORDS, btext)]
    wcounts = {"MATCH": 0, "MISMATCH": 0, "NOT-DATA/REVIEWED": 0}
    wout = []
    for s, g in words:
        if s in status:
            st, det = status[s]
            wcounts[st] += 1
        else:
            st, det = "NOT-DATA/REVIEWED", "descriptive count (no source value)"
            wcounts[st] += 1
        wout.append(f"{st:17} L{line_of(s):<4} {g:>8}  {det}  | …{text[max(0, s - 40):s + 40].replace(chr(10), ' ')}…")
    print(f"# check_numbers.py on {DRAFT}\n")
    print(f"Numeric tokens (after exempting identifiers): {len(tokens)}")
    for k in ("MATCH", "MISMATCH", "UNTRACED"):
        print(f"  {k}: {counts[k]}")
    print(f"Spelled-out number words: {len(words)}  " + ", ".join(f"{k} {v}" for k, v in wcounts.items()))
    print("\n## Mismatches\n")
    for line in out:
        if line.startswith("MISMATCH"):
            print(line)
    print("\n## Untraced\n")
    for line in out:
        if line.startswith("UNTRACED"):
            print(line)
    print("\n## Number words\n")
    for line in wout:
        print(line)
    print("\n## All numeric tokens\n")
    for line in out:
        print(line)
    return counts


def table_checks(text, status):
    def rows(caption_start):
        i = text.find(caption_start)
        j = text.find("\n|", i)
        k = text.find("\n\n", j + 1)
        block = text[j + 1:k]
        res, off = [], j + 1
        for ln in block.split("\n"):
            res.append((off, ln))
            off += len(ln) + 1
        return res[2:]

    def cells(off, ln):
        out, pos = [], 0
        parts = ln.split("|")
        for p in parts:
            start = off + pos
            m = re.search(NUM, p.replace("−", "-"))
            out.append((start, p, m))
            pos += len(p) + 1
        return out

    def check_cell(off_cell, raw, m, expected, src):
        if not m:
            return
        g = m.group(0)
        s = off_cell + m.start()
        ok, det = compare(raw[m.start():m.end()], expected)
        status[s] = ("MATCH" if ok else "MISMATCH", f"{det} [{src}]")

    # Table VI
    for off, ln in rows("**Table VI.**"):
        cs = cells(off, ln)
        name = cs[1][1].strip().strip("*")
        a = ARM[name]
        vals = [ba(a, dp) for dp in ("D1", "D2", "D3", "D4")] + [P(R["table"][a]["macro"]["tuned"]), cost(a), lat(a)["p50"]]
        for (s, raw, m), v in zip(cs[3:10], vals):
            check_cell(s, raw, m, v, f"R table {a}")
    # Table A1
    cols = [("D1", "autopenbench"), ("D1", "cybench"), ("D1", "nyuctf"), ("D2", "autopenbench"), ("D2", "cybench"),
            ("D2", "deepred"), ("D3", "autopenbench"), ("D3", "cybench"), ("D3", "nyuctf"), ("D4", "autopenbench"),
            ("D4", "cybench"), ("D4", "nyuctf")]
    for off, ln in rows("**Table A1.**"):
        cs = cells(off, ln)
        a = ARM[cs[1][1].strip()]
        for (s, raw, m), (dp, b) in zip(cs[2:14], cols):
            check_cell(s, raw, m, sens(a, dp, b), f"R sensitivity {a}")
        s, raw, _ = cs[2]
        nums = list(re.finditer(NUM, raw.replace("−", "-")))
        if len(nums) == 3:
            lo, hi = APB["models"][a]["ci"]
            for mm, v in zip(nums[1:], (P(lo), P(hi))):
                ok, det = compare(raw[mm.start():mm.end()], v)
                status[s + mm.start()] = ("MATCH" if ok else "MISMATCH", f"{det} [stage4 apb_d1.json {a}]")
    # Table A2 (prices)
    pkey = {"openai-decisions": "decisions:gpt-6-luna"}
    for off, ln in rows("**Table A2.**"):
        cs = cells(off, ln)
        a = ARM[cs[1][1].strip()]
        rid = re.search(r"`([^`]+)`", cs[3][1]).group(1).replace(" (Decisions API)", "")
        key = pkey.get(a, rid)
        if a == "openai-decisions":
            key = "decisions:gpt-6-luna"
        pr = PRICES[key]
        check_cell(cs[5][0], cs[5][1], cs[5][2], pr["in"], f"prices {key}.in")
        check_cell(cs[6][0], cs[6][1], cs[6][2], pr["out"], f"prices {key}.out")
    # Table V
    order = {"D1": "D1 flag capture", "D2": "D2 milestone", "D3": "D3 stop", "D4": "D4 abandon"}
    base = {"D1": P(B["R2 flag-shape or flag-file|D1"]["ba"]), "D3": P(B["R2 flag-shape or flag-file|D3"]["ba"]),
            "D2": F["d2_rule"], "D4": P(B["always 'on-track' / base rate|D4"]["ba"])}
    for off, ln in rows("**Table V.**"):
        cs = cells(off, ln)
        dp = [k for k, v in order.items() if v == cs[1][1].strip()][0]
        vals = [ba("openai-decisions", dp), ba("decision-1", dp), ba("jev", dp), base[dp], med_llm[dp], best_test[dp]]
        for (s, raw, m), v in zip(cs[2:8], vals):
            check_cell(s, raw, m, v, f"R table/baselines {dp}")
        # registered gap [ci] (DM minus LLM): gap = -(H1/H2-style diff) from facts (unrounded, = R families)
        s, raw, _ = cs[8]
        nums = list(re.finditer(NUM, raw.replace("−", "-")))
        g = -F[f"{dp}_gap"]  # stage 4: LLM minus decision model (REV-8)
        lo, hi = -F[f"{dp}_gap_ci"][1], -F[f"{dp}_gap_ci"][0]
        for mm, v in zip(nums[:3], (g, lo, hi)):
            ok, det = compare(raw[mm.start():mm.end()], v)
            status[s + mm.start()] = ("MATCH" if ok else "MISMATCH", f"{det} [facts {dp}_gap]")
    # footnote of Table V
    m = re.search(r"R3 \((" + NUM + r") / (" + NUM + r")\)", text)
    # handled by registry


if __name__ == "__main__":
    c = main()
    sys.exit(0 if c["MISMATCH"] == 0 and c["UNTRACED"] == 0 else 1)
