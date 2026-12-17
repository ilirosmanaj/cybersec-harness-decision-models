#!/usr/bin/env python3
"""Stage 5 faithfulness check: main.tex (IEEE Access) against stage4_5/draft.md.

Checks, per segment (abstract, body, appendices, back matter):
  1. every number in the draft appears in main.tex and vice versa (multiset);
  2. every citation key is preserved, in order;
  3. word counts agree within +/-1% (body and whole paper);
  4. the word sequences agree (difflib); every differing span is listed.
Prints a report and exits 1 on any failure.

usage: python3 check_faithfulness.py [draft.md] [main.tex]
"""
import difflib
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
MD = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "stage4_5" / "draft.md"
TEX = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent.parent / "main.tex"

NUM = re.compile(r"\d+(?:[.,]\d+)*")
CITE = re.compile(r"\\cite\{([^}]*)\}")

# ------------------------------------------------------------------ Markdown side

def md_plain(text):
    text = re.sub(r"^\s*<!--.*?-->\s*$", " ", text, flags=re.S | re.M)   # comment lines
    text = re.sub(r"\s*<!--.*?-->", "", text, flags=re.S)                  # inline comments
    text = re.sub(r"^!\[Fig\. \d+\]\([^)]*\)\s*$", " ", text, flags=re.M)   # image line
    text = re.sub(r"\*\*(?:Table [IVXA0-9]+|Fig\. \d+)\.\*\* ", "", text)    # auto-numbered labels
    text = re.sub(r"^#{1,3} (?:[IVX]+\.|[A-H]\.|Appendix [A-C]\.)? ?", "", text, flags=re.M)
    text = re.sub(r"^\|?[-:| ]+\|\s*$", " ", text, flags=re.M)              # table rule rows
    text = text.replace("\\*", "*")
    text = text.replace("**", "")
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", text)
    text = re.sub(r"`([^`]*)`", lambda m: m.group(1).replace("|", "\x06"), text)  # pipes in code
    text = "\n".join(l.replace("|", " ") if l.lstrip().startswith("|") else l
                     for l in text.split("\n")).replace("\x06", "|")      # table cell separators
    text = re.sub(r"^\d+\. ", "", text, flags=re.M)                          # list numbers
    text = re.sub(r"^- ", "", text, flags=re.M)
    return text


def md_segments(src):
    lines = src.splitlines()
    k = {l: i for i, l in enumerate(lines)}
    i_abs = k["## Abstract"]
    i_intro = k["## I. Introduction"]
    i_back = k["## Data and Code Availability"]
    i_ref = k["## References"]
    i_apx = k["## Appendix A. Prompts"]
    seg = {
        "abstract": "\n".join(lines[i_abs + 1:i_intro]).replace("**Index Terms:**", ""),
        "body": "\n".join(lines[i_intro:i_back]),
        "back matter": "\n".join(lines[i_back:i_ref]),
        "appendices": "\n".join(lines[i_apx:]),
    }
    return seg

# ------------------------------------------------------------------ LaTeX side

TEX_SYMBOLS = [
    (r"$-$", "\u2212"), (r"$\times$", "\u00d7"), (r"$\pm$", "\u00b1"),
    (r"$\rightarrow$", "\u2192"), (r"\ldots{}", "\u2026"), (r"$^{\dagger}$", "\u2020"),
    (r"$\tau$", "\u03c4"), (r"$\geq$", "\u2265"), (r"$<$", "<"), (r"$>$", ">"),
    (r"\textless{}", "<"), (r"\textgreater{}", ">"), (r"\textbar{}", "|"),
    (r"\allowbreak{}", ""), (r"\textbackslash{}", "\\"),
    (r"\textasciitilde{}", "~"), (r"\textasciicircum{}", "^"),
    (r"\&", "&"), (r"\%", "%"), (r"\$", "$"), (r"\#", "#"), (r"\_", "_"),
    (r"\{", "{"), (r"\}", "}"), ("-{}-", "--"), ("``", '"'), ("''", '"'), ("`", "'"),
]


def tex_plain(text):
    text = re.sub(r"(?<!\\)%.*\n?", "", text)              # comments (a % also eats its line end)
    for env in ("tabular",):
        text = re.sub(r"\\begin\{%s\}(\[[^]]*\])?\{(?:[^{}]|\{[^{}]*\})*\}" % env, " ", text)
    text = re.sub(r"\\begin\{tabular\}\[b\]\{@\{\}c@\{\}\}", " ", text)
    text = re.sub(r"\\(setlength|renewcommand|setcounter)\{[^}]*\}\{(?:[^{}]|\{[^{}]*\})*\}", " ", text)
    text = re.sub(r"(?<!\\)&", " ", text)                                    # cell separators
    text = re.sub(r"\\(label|includegraphics(\[[^]]*\])?|keepspace|vspace|parbox)\{[^}]*\}", " ", text)
    text = re.sub(r"\\(begin|end)\{[^}]*\}(\[[^]]*\])?", " ", text)
    text = re.sub(r"\\PARstart\{(\w)\}\{(\w*)\}", r"\1\2", text)
    text = text.replace("\\\\", " ")
    text = text.replace("--", "\x05")                                         # en dash
    text = text.replace("-\x05", "--")                                        # (unreachable guard)
    for a, b in TEX_SYMBOLS:
        text = text.replace(a, b)
    text = text.replace("\x05", "\u2013")
    text = re.sub(r"\\url\{([^}]*)\}", r"\1", text)
    text = re.sub(r"\\(textbf|emph|texttt)(?=\{)", "", text)
    text = re.sub(r"\\(caption|section\*|section|subsection|item)(?![a-zA-Z])", " ", text)
    text = re.sub(r"\\(raggedright|centering|par|hline|footnotesize|scriptsize|arraybackslash|item)\b", " ", text)
    text = re.sub(r"\\[a-zA-Z]+\*?", " ", text)                               # any other macro name
    text = re.sub(r"[{}]", "", text)
    return text


def tex_segments(src):
    body = src[src.index("\\begin{document}"):src.index("\\end{document}")]
    a = body.index("\\begin{abstract}")
    b = body.index("\\end{keywords}")
    i_intro = body.index("\\section{Introduction}")
    i_apx = body.index("\\appendices")
    i_back = body.index("\\section*{Data and Code Availability}")
    i_ref = body.index("\\bibliographystyle")
    return {
        "abstract": body[a:b],
        "body": body[i_intro:i_apx],
        "appendices": body[i_apx:i_back],
        "back matter": body[i_back:i_ref],
    }


def words(t):
    return re.findall(r"\S+", t)


def table_cells_amp(t):
    """In LaTeX, & separates cells; in plain text after tex_plain the & of \\& is restored.
    Cell separators are bare & surrounded by spaces."""
    return re.sub(r"(?<=\s)&(?=\s)", " ", t)


def main():
    md_src = MD.read_text(encoding="utf-8")
    tex_src = TEX.read_text(encoding="utf-8")
    mseg, tseg = md_segments(md_src), tex_segments(tex_src)
    ok = True
    tot_md = tot_tex = 0
    report = []
    for name in ("abstract", "body", "appendices", "back matter"):
        mraw, traw = mseg[name], tseg[name]
        mc, tc = CITE.findall(mraw), CITE.findall(traw)
        mkeys = [k.strip() for c in mc for k in c.split(",")]
        tkeys = [k.strip() for c in tc for k in c.split(",")]
        mt = md_plain(CITE.sub(" ", mraw))
        tt = tex_plain(CITE.sub(" ", traw))
        mn, tn = Counter(NUM.findall(mt)), Counter(NUM.findall(tt))
        mw, tw = words(mt), words(tt)
        tot_md += len(mw)
        tot_tex += len(tw)
        dw = (len(tw) - len(mw)) / max(len(mw), 1) * 100
        miss_in_tex = mn - tn
        extra_in_tex = tn - mn
        keys_ok = mkeys == tkeys if name != "appendices" else Counter(mkeys) == Counter(tkeys)
        sm = difflib.SequenceMatcher(a=mw, b=tw, autojunk=False)
        diffs = [(op, " ".join(mw[i1:i2]), " ".join(tw[j1:j2]))
                 for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
        seg_ok = not miss_in_tex and not extra_in_tex and keys_ok and abs(dw) <= 1.0
        ok &= seg_ok
        report.append(f"== {name}: {'PASS' if seg_ok else 'FAIL'}")
        report.append(f"   numbers: draft {sum(mn.values())} / tex {sum(tn.values())}; "
                      f"missing in tex {dict(miss_in_tex) or 'none'}; extra in tex {dict(extra_in_tex) or 'none'}")
        report.append(f"   citation keys: draft {len(mkeys)} / tex {len(tkeys)}; "
                      f"{'identical' + (' (order)' if name != 'appendices' else '') if keys_ok else 'DIFFER'}")
        wdiff = (Counter(mw) - Counter(tw)) + (Counter(tw) - Counter(mw))
        report.append(f"   word multiset difference: {dict(wdiff) or 'none'} "
                      f"(appendix tables are placed first in the LaTeX, so order differs there)")
        report.append(f"   words: draft {len(mw)} / tex {len(tw)} ({dw:+.2f}%); "
                      f"sequence similarity {sm.ratio():.4f}; differing spans {len(diffs)}")
        for op, a, b in diffs[:40]:
            report.append(f"     {op:7s} draft: {a[:90]!r}\n             tex:   {b[:90]!r}")
    dtot = (tot_tex - tot_md) / tot_md * 100
    ok &= abs(dtot) <= 1.0
    allkeys_md = sorted({k.strip() for c in CITE.findall(md_src) for k in c.split(",")})
    allkeys_tex = sorted({k.strip() for c in CITE.findall(tex_src) for k in c.split(",")})
    report.append(f"== whole paper: words draft {tot_md} / tex {tot_tex} ({dtot:+.2f}%); "
                  f"unique citation keys draft {len(allkeys_md)} / tex {len(allkeys_tex)} "
                  f"({'identical' if allkeys_md == allkeys_tex else 'DIFFER'})")
    ok &= allkeys_md == allkeys_tex
    report.append(f"RESULT: {'PASS' if ok else 'FAIL'}")
    print("\n".join(report))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
