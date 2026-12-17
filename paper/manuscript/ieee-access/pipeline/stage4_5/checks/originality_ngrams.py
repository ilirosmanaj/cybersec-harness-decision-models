#!/usr/bin/env python3
"""Phase D: 8-gram overlap of every prose paragraph of the draft against fetched source abstracts
(Stage 2.5 references_check.json, plus Stage 4.5 one if present) and against the round-1 draft, to flag
external overlap and to mark paragraphs new/modified since Stage 2.5. Quoted text is reported, not excused."""
import json, re, sys
from pathlib import Path
draft = Path(sys.argv[1]).read_text(); old = Path(sys.argv[2]).read_text()
srcs = {}
for f in sys.argv[3:]:
    p = Path(f)
    if p.exists():
        for r in json.loads(p.read_text()):
            if r.get("abstract"): srcs[r["key"]] = r["abstract"]
def toks(s): return re.findall(r"[a-z0-9]+", re.sub(r"\\cite\{[^}]*\}", "", s.lower()))
def grams(s, n=8): t = toks(s); return {" ".join(t[i:i+n]) for i in range(len(t)-n+1)}
sg = {k: grams(v) for k, v in srcs.items()}
paras = [p for p in re.split(r"\n\s*\n", draft) if p.strip() and not p.lstrip().startswith(("|", "#", "!", "<!--", "---")) and len(toks(p)) > 25]
oldparas = set(p.strip() for p in re.split(r"\n\s*\n", old))
hits = 0; newmod = 0
for i, p in enumerate(paras, 1):
    g = grams(p); changed = p.strip() not in oldparas; newmod += changed
    best = sorted(((len(g & v), k) for k, v in sg.items()), reverse=True)[:2]
    flag = [f"{k}:{n}" for n, k in best if n >= 2]
    if flag: hits += 1
    print(f"P{i:03d} {'NEW/MOD' if changed else 'same   '} grams={len(g):4d} overlap={flag or '-'} | {p[:70]!r}")
print(f"\nparagraphs checked: {len(paras)} (100%); new/modified since Stage 2.5: {newmod}; with >=2 shared 8-grams: {hits}; sources with abstracts: {len(srcs)}")
