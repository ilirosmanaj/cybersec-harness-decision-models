#!/usr/bin/env python3
"""Stage 5 converter: stage4_5/draft.md -> ../../main.tex (IEEE Access class).

Format-only conversion. Text is carried over as written; only Markdown syntax is
turned into LaTeX, special characters are escaped, and tables/figures get an
IEEE Access float layout (per-table layout specs below). Re-run to regenerate.

usage: python3 md2tex.py [draft.md] [main.tex]
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "stage4_5" / "draft.md"
DST = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent.parent / "main.tex"

# ---------------------------------------------------------------- inline text

def esc_plain(s: str) -> str:
    """Escape LaTeX specials in plain text (no markup inside)."""
    s = s.replace("\\", "\x00BS\x00")
    for a, b in [("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"),
                 ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"),
                 ("^", r"\textasciicircum{}")]:
        s = s.replace(a, b)
    s = s.replace("\x00BS\x00", r"\textbackslash{}")
    return s


UNICODE = [
    ("\u2212", "$-$"),          # minus sign
    ("\u2013", "--"),           # en dash
    ("\u00d7", r"$\times$"),
    ("\u00b1", r"$\pm$"),
    ("\u2192", r"$\rightarrow$"),
    ("\u2026", r"\ldots{}"),
    ("\u2020", r"$^{\dagger}$"),
    ("\u03c4", r"$\tau$"),
    ("\u2265", r"$\geq$"),
    ("<", r"$<$"),
    (">", r"$>$"),
]


def code(s: str) -> str:
    """Inline code -> \\texttt, with break points after | / . - in long ids."""
    t = esc_plain(s)
    t = t.replace("<", r"\textless{}").replace(">", r"\textgreater{}")
    t = t.replace("|", r"\textbar{}\allowbreak{}")
    t = t.replace("/", r"/\allowbreak{}")
    t = t.replace("-", r"-\allowbreak{}")
    return r"\texttt{" + t + "}"


def inl(s: str) -> str:
    keep = []

    def stash(x):
        keep.append(x)
        return f"\x01{len(keep) - 1}\x02"

    s = s.replace(r"\*", "\x03")                               # escaped asterisk
    s = re.sub(r"\s*<!--(.*?)-->", lambda m: stash("%\n% " + m.group(1).strip() + "\n"), s)
    s = re.sub(r"\\cite\{([^}]*)\}",
               lambda m: stash(r"\cite{" + re.sub(r"\s+", "", m.group(1)) + "}"), s)
    s = re.sub(r"`([^`]+)`", lambda m: stash(code(m.group(1))), s)
    s = re.sub(r"https?://[^\s<)\x01]+", lambda m: stash(r"\url{" + m.group(0) + "}"), s)
    s = esc_plain(s)
    s = s.replace("--", "-{}-")                                # literal ASCII double hyphen
    for a, b in UNICODE:
        s = s.replace(a, b)
    s = re.sub(r'"([^"]*)"', r"``\1''", s)                     # double quotes
    s = re.sub(r"(^|(?<=[\s(]))'", "`", s)                      # opening single quote
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\\emph{\1}", s)
    s = s.replace("\x03", "*")
    s = re.sub(r"\x01(\d+)\x02", lambda m: keep[int(m.group(1))], s)
    return s

# ---------------------------------------------------------------- tables

def split_row(line: str):
    """Split a Markdown table row on | outside backticks."""
    cells, cur, in_code = [], "", False
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    for ch in body:
        if ch == "`":
            in_code = not in_code
        if ch == "|" and not in_code:
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
    cells.append(cur.strip())
    return cells


R = r">{\raggedright\arraybackslash}"
# Per-table float layout: env, size, colsep (pt), column spec, header bold
TABLES = {
    "I":   dict(env="table*", size=r"\footnotesize", sep=4,
                cols=R + "p{3.4cm}" + R + "p{5.0cm}" + R + "p{8.4cm}"),
    "II":  dict(env="table*", size=r"\footnotesize", sep=3,
                cols="l" + R + "p{1.4cm}" + R + "p{3.3cm}" + R + "p{3.3cm}" + R + "p{6.4cm}" + "r"),
    "III": dict(env="table*", size=r"\footnotesize", sep=3,
                cols=R + "p{2.9cm}" + R + "p{2.2cm}" + "rrrr" + R + "p{6.3cm}"),
    "IV":  dict(env="table*", size=r"\footnotesize", sep=4,
                cols="l" + R + "p{7.6cm}" + R + "p{9.0cm}"),
    "V":   dict(env="table*", size=r"\footnotesize", sep=4,
                cols=R + "p{2.2cm}" + "rrr" + "r" + "rr" + R + "p{4.6cm}"),
    "VI":  dict(env="table", size=r"\scriptsize", sep=2.2,
                cols="lcrrrrrrr"),
    "VII": dict(env="table*", size=r"\footnotesize", sep=4,
                cols="l" + R + "p{1.8cm}" + R + "p{2.0cm}" + R + "p{12.4cm}"),
    "A1":  dict(env="table*", size=r"\scriptsize", sep=3.2,
                cols="l" + "r" * 12),
    "A2":  dict(env="table*", size=r"\scriptsize", sep=2,
                cols=R + "p{1.7cm}" + "c" + R + "p{3.3cm}" + R + "p{1.5cm}" + "rr" + R + "p{7.1cm}"),
}
# Two-line headers for the wide numeric tables (layout only; same words)
HEADER_SPLIT = {
    "V": ["Decision", "OpenAI\\\\Decisions", "Decision-1", "Jev", "Rule\\\\baseline*",
          "Median\\\\LLM", "Best LLM\\\\(test)", "Registered gap [95\\% CI]\\\\(dev-best LLM)"],
}


def render_table(tid, caption, rows, notes):
    spec = TABLES[tid]
    hdr = rows[0]
    body = rows[2:]
    n = len(hdr)
    out = [rf"\begin{{{spec['env']}}}[!t]", r"\centering",
           rf"\caption{{{inl(caption)}}}", rf"\label{{tab:{tid}}}",
           spec["size"], rf"\setlength{{\tabcolsep}}{{{spec['sep']}pt}}",
           r"\renewcommand{\arraystretch}{1.15}",
           rf"\begin{{tabular}}{{{spec['cols']}}}", r"\hline"]
    if tid in HEADER_SPLIT:
        cells = []
        for h in HEADER_SPLIT[tid]:
            if "\\\\" in h:
                h = r"\begin{tabular}[b]{@{}c@{}}" + h + r"\end{tabular}"
            cells.append(h)
        out.append(" & ".join(cells) + r" \\ \hline")
    else:
        out.append(" & ".join(inl(c) for c in hdr) + r" \\ \hline")
    for r in body:
        out.append(" & ".join(inl(c) for c in r) + r" \\")
    out.append(r"\hline")
    out.append(r"\end{tabular}")
    for note in notes:
        out.append(r"\par\vspace{3pt}\parbox{\linewidth}{\raggedright " + inl(note) + "}")
    out.append(rf"\end{{{spec['env']}}}")
    return "\n".join(out)

# ---------------------------------------------------------------- figures

FIGWIDE = {"fig1_ba_ci", "fig2_cost_accuracy", "fig4_cascade"}


def render_figure(path, caption, num):
    stem = Path(path).stem
    env = "figure*" if stem in FIGWIDE else "figure"
    width = r"\textwidth" if env == "figure*" else r"0.9\columnwidth"
    pos = "!t"
    return "\n".join([rf"\begin{{{env}}}[{pos}]", r"\centering",
                      rf"\includegraphics[width={width}]{{figures/{stem}.pdf}}",
                      rf"\caption{{{inl(caption)}}}", rf"\label{{fig:{num}}}",
                      rf"\end{{{env}}}"])

# ---------------------------------------------------------------- blocks

def convert(lines, first_par_dropcap=False, hoist=None):
    out = []
    i = 0
    dropcap_done = not first_par_dropcap
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1
            continue
        if s.startswith("<!--"):                     # ARS/author comments -> LaTeX comments
            out.append("% " + s.replace("<!--", "").replace("-->", "").strip())
            i += 1
            continue
        m = re.match(r"^(#{2,3}) (?:([IVX]+|[A-H])\. )?(.*)$", s)
        if m:
            level, title = m.group(1), m.group(3)
            cmd = "section" if level == "##" else "subsection"
            nxt = next((l.strip() for l in lines[i + 1:] if l.strip()), "")
            if level == "##" and nxt.startswith("### "):
                out.append(r"\keepspace{9\baselineskip}")   # section + subsection + 2 lines
            out.append(rf"\{cmd}{{{inl(title)}}}")
            i += 1
            continue
        m = re.match(r"^\*\*Table ([IVXA0-9]+)\.\*\* (.*)$", s)
        if m:
            tid, cap = m.group(1), m.group(2)
            i += 1
            while not lines[i].strip():
                i += 1
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            notes = []
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            while j < len(lines) and (lines[j].startswith("\\*") or lines[j].startswith("\u2020")):
                notes.append(lines[j].strip())
                j += 1
                i = j
                while j < len(lines) and not lines[j].strip():
                    j += 1
            (hoist if hoist is not None else out).append(render_table(tid, cap, rows, notes))
            continue
        m = re.match(r"^!\[Fig\. (\d+)\]\(([^)]+)\)$", s)
        if m:
            num, path = m.group(1), m.group(2)
            i += 1
            while not lines[i].strip():
                i += 1
            cm = re.match(r"^\*\*Fig\. \d+\.\*\* (.*)$", lines[i].strip())
            assert cm, lines[i]
            out.append(render_figure(path, cm.group(1), num))
            i += 1
            continue
        if re.match(r"^\d+\. ", s):
            out.append(r"\begin{enumerate}")
            while i < len(lines) and re.match(r"^\d+\. ", lines[i].strip()):
                out.append(r"\item " + inl(re.sub(r"^\d+\. ", "", lines[i].strip())))
                i += 1
            out.append(r"\end{enumerate}")
            continue
        if s.startswith("- "):
            out.append(r"\begin{itemize}")
            while i < len(lines) and lines[i].strip().startswith("- "):
                out.append(r"\item " + inl(lines[i].strip()[2:]))
                i += 1
            out.append(r"\end{itemize}")
            continue
        # paragraph (one line per paragraph in the draft)
        para = inl(s)
        if not dropcap_done:
            mm = re.match(r"^(\w)(\w*)(.*)$", para, re.S)
            para = rf"\PARstart{{{mm.group(1)}}}{{{mm.group(2)}}}{mm.group(3)}"
            dropcap_done = True
        out.append(para)
        out.append("")
        i += 1
    return "\n".join(out)


def section_slice(lines, start_pat, end_pat):
    a = next(k for k, l in enumerate(lines) if re.match(start_pat, l))
    b = next(k for k, l in enumerate(lines) if k > a and re.match(end_pat, l)) if end_pat else len(lines)
    return lines[a:b]

# ---------------------------------------------------------------- assemble

def main():
    lines = SRC.read_text(encoding="utf-8").splitlines()
    abstract = next(l for k, l in enumerate(lines) if k > lines.index("## Abstract") and l.strip())
    kw = next(l for l in lines if l.startswith("**Index Terms:**"))
    kw = kw.replace("**Index Terms:**", "").strip()

    body = section_slice(lines, r"^## I\. Introduction", r"^## Data and Code Availability")
    back = section_slice(lines, r"^## Data and Code Availability", r"^## References")
    apx = section_slice(lines, r"^## Appendix A\.", None)

    body_tex = convert(body[1:], first_par_dropcap=True)
    body_tex = r"\section{Introduction}" + "\n" + body_tex

    back_tex = convert(back)
    back_tex = re.sub(r"\\section\{", r"\\section*{", back_tex)

    apx_lines = [re.sub(r"^## Appendix [A-C]\. ", "## ", l) for l in apx]
    apx_tables = []
    apx_tex = convert(apx_lines, hoist=apx_tables)
    # Appendix tables are defined at the start of the appendices so that the
    # full-width floats land on the page that carries Appendices B and C.
    apx_tex = "\n".join(apx_tables) + "\n\n" + apx_tex

    front = FRONT.replace("@@ABSTRACT@@", inl(abstract)).replace("@@KEYWORDS@@", inl(kw))
    tex = "\n".join([
        front,
        body_tex,
        r"% ------------------------------------------------------------ appendices",
        r"\appendices",
        r"\setcounter{table}{0}",
        r"\renewcommand{\thetable}{A\arabic{table}}",
        apx_tex,
        r"% ------------------------------------------------------------ back matter (unnumbered, before the references)",
        back_tex,
        BACKEND,
    ])
    tex = re.sub(r"\n{3,}", "\n\n", tex)
    DST.write_text(tex, encoding="utf-8")
    print(f"wrote {DST}")


FRONT = r"""% Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents?
% IEEE Access manuscript. Generated at ARS pipeline Stage 5 from
% pipeline/stage4_5/draft.md by pipeline/stage5/md2tex.py (format-only conversion).
% Build with pdfLaTeX + BibTeX (see README.md / OVERLEAF.md).
\documentclass{ieeeaccess}
\usepackage{cite}
\usepackage{amsmath,amssymb,amsfonts}
\usepackage{algorithmic}
\usepackage{graphicx}
\usepackage{textcomp}
\usepackage{array}
\usepackage{url}
\def\UrlBreaks{\do\/\do-\do.\do_}
% The class sets the medium series to "n"; map Courier's n/n shape to m/n (silences a font warning).
\makeatletter\input{t1pcr.fd}\makeatother
\DeclareFontShape{T1}{pcr}{n}{n}{<->ssub*pcr/m/n}{}
% The manuscript text refers to Tables I-VII (Roman), as in the Stage 4.5 draft; the class
% default would print TABLE 1-7. Switch to \arabic and update the text references if preferred.
\renewcommand{\thetable}{\Roman{table}}
% Keep section headings off the foot of a column (layout only; same as needspace.sty).
\makeatletter
\newcommand{\keepspace}[1]{\par\penalty-100\begingroup\setlength{\dimen@}{#1}%
  \dimen@ii\pagegoal\advance\dimen@ii-\pagetotal
  \ifdim\dimen@>\dimen@ii\ifdim\dimen@ii>\z@\vfil\fi\penalty-10000\fi\endgroup}
% The class sets the heading colour in vertical mode, which leaves a legal page break between a
% section heading and the subsection heading below it. Apply the same colours inside the heading.
\def\acc@colored#1{\def\@hangfrom##1{\setbox\@tempboxa\hbox{{\color{#1}##1}}%
  \hangindent\wd\@tempboxa\noindent\box\@tempboxa\color{#1}}\uppercase}
\def\section{\@startsection{section}{1}{1pt}{-1pc plus -1pt minus -1pt}%
  {0.001pt}{\raggedright\sectionAfont\acc@colored{accessblue}}}
\def\subsection{\@startsection{subsection}{2}{1pt}{-1pc plus -1pt minus -1pt}%
  {1pt}{\raggedright\sectionBfont\acc@colored{greycolor}}}
\let\accsection\section
\renewcommand{\section}{\keepspace{6\baselineskip}\accsection}
\let\accsubsection\subsection
\renewcommand{\subsection}{\if@nobreak\else\keepspace{5\baselineskip}\fi\accsubsection}
\makeatother

\begin{document}
% Placeholders kept from the IEEE Access template; IEEE fills in the dates and the DOI.
\history{Date of publication xxxx 00, 0000, date of current version xxxx 00, 0000.}
\doi{10.1109/ACCESS.2024.0429000}

\title{Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A Pre-Registered Evaluation Against Benchmark Answer Keys}
\author{\uppercase{Ilir Osmanaj}\authorrefmark{1},
\uppercase{Shqiperim Krasniqi}\authorrefmark{1},
\uppercase{Kastriot Fetahaj}\authorrefmark{2}, AND
\uppercase{Blerim Rexha}\authorrefmark{1}}

% [VERIFY AFFILIATION]: faculty/department, postal code
\address[1]{University of Prishtina, Prishtina, Kosovo (e-mail: ilir.osmanaj@student.uni-pr.edu; shqiperim.krasniqi2@student.uni-pr.edu; blerim.rexha@uni-pr.edu)}
% [VERIFY AFFILIATION]: full organisation name and address
\address[2]{Kosova Cyber Team, Prishtina, Kosovo (e-mail: kastriot.fetahaj@kosova-cyber-team.com)}
\tfootnote{This research received no external funding.}

\markboth
{Osmanaj \headeretal: Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents}
{Osmanaj \headeretal: Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents}

\corresp{Corresponding author: Ilir Osmanaj (e-mail: ilir.osmanaj@student.uni-pr.edu).}

\begin{abstract}
@@ABSTRACT@@
\end{abstract}

\begin{keywords}
@@KEYWORDS@@
\end{keywords}

\titlepgskip=-21pt

\maketitle
"""

BACKEND = r"""% ------------------------------------------------------------ references
\bibliographystyle{IEEEtran}
\bibliography{references}

% ------------------------------------------------------------ biographies
% [AUTHOR BIO NEEDED]: IEEE Access biographies (with photographs, 1 x 1.25 in, if available:
% replace IEEEbiographynophoto by IEEEbiography[{\includegraphics[width=1in,height=1.25in,clip,keepaspectratio]{photo.png}}]).
% [AUTHOR INPUT NEEDED, REV-14]: biographies require information only the authors hold.
\begin{IEEEbiographynophoto}{Ilir Osmanaj}
% [AUTHOR BIO NEEDED]
Biography to be provided by the author.
\end{IEEEbiographynophoto}

\begin{IEEEbiographynophoto}{Shqiperim Krasniqi}
% [AUTHOR BIO NEEDED]
Biography to be provided by the author.
\end{IEEEbiographynophoto}

\begin{IEEEbiographynophoto}{Kastriot Fetahaj}
% [AUTHOR BIO NEEDED]
Biography to be provided by the author.
\end{IEEEbiographynophoto}

\begin{IEEEbiographynophoto}{Blerim Rexha}
% [AUTHOR BIO NEEDED]
Biography to be provided by the author.\EOD
\end{IEEEbiographynophoto}

\end{document}
"""

if __name__ == "__main__":
    main()
