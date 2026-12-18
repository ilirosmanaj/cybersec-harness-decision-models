#!/usr/bin/env python3
"""IEEE revision number trace: every number in main.tex must come from a source.

A number in main.tex passes if it appears
  (a) in the pre-revision main.tex (git HEAD of the paper repo, which passed the Stage 4.5
      integrity check), or
  (b) in a study output: any .md/.json/.csv under the study's paper/experiments/v2.1 (including
      revision/) and paper/experiments/v2/CYBENCH-OWN-RUNS.md, with JSON/CSV floats also matched
      after rounding (x and 100x, to 0-3 decimals).
Numbers that pass neither are listed with their context for a manual check. Structural numbers
(LaTeX lengths, years in citations, label names) are skipped.

usage: python3 trace_numbers.py <study-worktree> [main.tex]
"""
import csv, json, re, subprocess, sys
from pathlib import Path

STUDY = Path(sys.argv[1])
TEX = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / "main.tex"
NUM = re.compile(r"(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d+)?|(?<![\w.])\d+(?:\.\d+)?")

def strip_tex(s):
    s = re.sub(r"(?m)^%.*$", " ", s)
    s = re.sub(r"(?<!\\)%.*", " ", s)
    s = re.sub(r"\\(?:cite|ref|label|url|includegraphics|bibliography|bibliographystyle|usetikzlibrary|input)\{[^}]*\}", " ", s)
    s = re.sub(r"\[[^\]]*(?:pt|cm|in|mm|em|ex|baselineskip|width)[^\]]*\]", " ", s)
    s = re.sub(r"\{-?[\d.]+(?:pt|cm|in|mm|em|ex)\}", " ", s)
    s = re.sub(r"p\{[\d.]+cm\}", " ", s)
    s = re.sub(r"\\(?:setlength|renewcommand|arraystretch|tabcolsep|keepspace|setcounter)\S*(\{[^}]*\})*", " ", s)
    s = re.sub(r"\\[a-zA-Z]+", " ", s)
    return s

def nums(text):
    out = []
    for m in NUM.finditer(text):
        tok = m.group(0).replace(",", "")
        out.append((tok, m.start()))
    return out

def norm(tok):
    try:
        f = float(tok)
    except ValueError:
        return {tok}
    forms = {tok}
    if "." in tok:
        forms.add(tok.rstrip("0").rstrip("."))
    return forms

def json_numbers(obj, acc):
    if isinstance(obj, dict):
        for v in obj.values(): json_numbers(v, acc)
    elif isinstance(obj, list):
        for v in obj: json_numbers(v, acc)
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        add_float(obj, acc)

def add_float(x, acc):
    for v in (x, x * 100):
        for d in range(0, 4):
            r = round(v, d)
            acc.add(f"{r:.{d}f}")
            acc.add(f"{abs(r):.{d}f}")

def main():
    tex = TEX.read_text()
    head = subprocess.run(["git", "-C", str(TEX.parent), "show", "HEAD:main.tex"], capture_output=True, text=True).stdout
    known = set()
    for t, _ in nums(strip_tex(head)): known |= norm(t)
    roots = [STUDY / "paper/experiments/v2.1", STUDY / "paper/experiments/v2/CYBENCH-OWN-RUNS.md"]
    files = []
    for r in roots:
        if r.is_file(): files.append(r)
        elif r.is_dir():
            files += [p for p in r.rglob("*") if p.suffix in (".md", ".json", ".csv") and "records" not in p.parts]
    for p in files:
        try:
            txt = p.read_text(errors="ignore")
        except Exception:
            continue
        if p.stat().st_size > 30_000_000:
            continue
        for t, _ in nums(txt): known |= norm(t)
        if p.suffix == ".json":
            try: json_numbers(json.loads(txt), known)
            except Exception: pass
        elif p.suffix == ".csv":
            for row in csv.reader(txt.splitlines()):
                for c in row:
                    try: add_float(float(c), known)
                    except ValueError: pass
    # Numbers derived from a source by a stated computation (checked by hand, recomputed here).
    dm = json.loads((STUDY / "paper/experiments/v2.1/revision/dm.json").read_text())["A"]["decision_models"]
    known.add(str(sum(v["argmax"]["n"] for v in dm.values())))      # 20,098 answers (12 DM x decision cells)
    known.add(str(sum(v["argmax"]["ties"] for v in dm.values())))   # 97 probability ties among them
    body = strip_tex(tex)
    missing = []
    for t, pos in nums(body):
        if norm(t) & known: continue
        if re.fullmatch(r"20\d\d", t) or len(t) == 1: continue
        ctx = re.sub(r"\s+", " ", body[max(0, pos - 70):pos + 40])
        missing.append((t, ctx))
    print(f"numbers checked: {len(nums(body))}; untraced: {len(missing)}")
    for t, ctx in missing:
        print(f"  {t:>10}  ...{ctx}...")
    return 0

if __name__ == "__main__":
    sys.exit(main())
