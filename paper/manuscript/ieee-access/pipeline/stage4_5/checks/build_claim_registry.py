#!/usr/bin/env python3
"""Stage 4.5 E1: build a claim-registry/1.0 for the final draft (Mode 2, tier ALL).

Population rule (written before building): every sentence, table row and caption from the Abstract to the
end of the appendices that states something about the study, the data or the literature; headings, front
matter (title, authors, affiliations), HTML comments, figure-image lines, table header and rule rows, and
the References list are left out. The statements block (Data availability ... AI use) is included. Sentence boundaries are the ones
the ARS coverage detector uses, so registered spans equal detector sentences byte for byte.

Each claim is then verified by: the two number checkers (quantitative), Phase B (cited), E6 and the
claims audit (verdicts, labels, causal/categorical wording). Kinds are assigned by simple lexical rules and
are display metadata only.

Usage: build_claim_registry.py <draft.md> <out.json>   (run with a Python that has yaml + jsonschema)
"""
import hashlib, importlib.util, json, re, sys
from pathlib import Path

S = Path("/Users/ilirosmanaj/.claude-j/plugins/cache/academic-research-skills/academic-research-skills/3.24.6/scripts/claim_registry_coverage.py")
spec = importlib.util.spec_from_file_location("crc", S); crc = importlib.util.module_from_spec(spec); spec.loader.exec_module(crc)

raw = Path(sys.argv[1]).read_bytes(); text = raw.decode("utf-8")
start = text.index("## Abstract"); ref0 = text.index("## References"); ref1 = text.index("## Appendix A")
offs = crc._char_to_byte_offsets(text)
sec = None; claims = []
heads = [(m.start(), m.group(1)) for m in re.finditer(r"^#{2,3} (.+)$", text, re.M)]
CAUSAL = re.compile(r"\b(because|explain|explains|caus|leads? to|due to|drives?|so that|therefore|thus)\b", re.I)
CATEG = re.compile(r"\b(first|only|every|all|none|no model|never|largest|best|widest|most)\b", re.I)
TREND = re.compile(r"\b(increas|decreas|declin|rises?|falls?|shrinks?|grows?|narrow|widen)", re.I)
for s in crc._sentences(text):
    a = s["start_char"]
    if a < start or (ref0 <= a < ref1):
        continue
    t = s["text"]
    if re.fullmatch(r"\d+\.", t):  # list enumerator split off by the detector
        continue
    if t.startswith("![") or t.startswith("<!--") or re.fullmatch(r"\|?[-:| ]+\|?", t) or t.startswith("| Model | Kind") or t.startswith("| Decision |") or t.startswith("| | ") or t.startswith("| Work |") or t.startswith("| Benchmark |") or t.startswith("| Model | D1"):
        continue
    sec = [h for p, h in heads if p <= a][-1]
    kinds = []
    if re.search(r"\d", re.sub(r"\\cite\{[^}]*\}|`[^`]*`|\b[DHR]\d\b|RQ\d", "", t)): kinds.append("quantitative")
    if CATEG.search(t): kinds.append("categorical")
    if TREND.search(t): kinds.append("trend")
    if CAUSAL.search(t): kinds.append("causal")
    if not kinds: kinds.append("other_factual")
    refs = sorted({k.strip() for m in re.finditer(r"\\cite\{([^}]*)\}", t) for k in m.group(1).split(",")})
    claims.append({"claim_id": f"C{len(claims)+1:04d}", "claim_text": t,
                   "draft_span": {"start_byte": offs[a], "end_byte": offs[s["end_char"]]},
                   "claim_kinds": kinds, "ref_slugs": refs, "writer_anchors": [f"L{s['line']}.s{s['sentence_index']}"],
                   "paper_section": sec, "selection_tier": "ALL"})
reg = {"schema_version": "claim-registry/1.0", "draft_raw_sha256": hashlib.sha256(raw).hexdigest(), "claims": claims}
errs = crc._schema_errors(reg, crc.REGISTRY_SCHEMA_PATH)
assert not errs, errs
for c in claims:
    assert raw[c["draft_span"]["start_byte"]:c["draft_span"]["end_byte"]].decode() == c["claim_text"]
Path(sys.argv[2]).write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n")
from collections import Counter
print(len(claims), "claims;", Counter(k for c in claims for k in c["claim_kinds"]), "; cited:", sum(bool(c["ref_slugs"]) for c in claims))
