# IEEE Access template: notes for the paper writer

Template version: `ACCESS_latex_template_20260513`. See `SOURCE.md` for where it came from. Do not change
any file in this folder. The class must be used as it is.

## Engine: pdfLaTeX only

`ieeeaccess.cls` calls `\pdfmapfile{+ t1-*.map}` to load its bundled Formata, Times LT Std and Giovanni
fonts. `spotcolor.sty` uses `\pdfobj`. So build with **pdflatex**. XeLaTeX, LuaLaTeX and Tectonic are not
supported.

## Compile commands that worked (TeX Live 2026 basic, pdfTeX 1.40.29, macOS)

Packages missing from BasicTeX had to be added to the user tree. This is already done on this laptop:

```
tlmgr --usermode install algorithms courier
```

- `algorithms` provides `algorithmic.sty`, which the sample loads.
- `courier` provides the `pcr` font (Courier) that the class uses for its bold `\mathtt`.
- Other packages used are already present: `cite`, `amsmath`, `xkeyval`, `revtex` (`ltxutil`), `booktabs`
  and the `ieeetran` package.
- `latexmk` and `tectonic` are not installed. Run the passes by hand.

These commands build the sample, run inside a copy of this folder:

```
pdflatex -interaction=nonstopmode -halt-on-error access-sample.tex
pdflatex -interaction=nonstopmode -halt-on-error access-sample.tex
```

The result is 8 pages, 576 x 782.9 pt (the class's own "a4paper" trim of 203.2 x 276.2 mm). All fonts are
embedded, and the output matches `access-sample-official.pdf`.

To build a manuscript in another folder while leaving the template untouched (tested with BibTeX):

```
T=/Users/ilirosmanaj/Documents/PhD-UP/cybersec-harness-decision-models/paper/manuscript/ieee-access/template
export TEXINPUTS="$T//:" TFMFONTS="$T//:" T1FONTS="$T//:" TEXFONTMAPS="$T//:" BSTINPUTS="$T//:"
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

You can instead copy the folder's files next to `main.tex`. For figures, the build also needs `logo.png`,
`notaglinelogo.png` and `bullet.png` on the search path.

Warnings you can ignore, because IEEE's own log has them too:

- `Font shape T1/formata/m/sl undefined`
- `Overfull \hbox (505pt) has occurred while \output is active` (from the header and footer)

## Preamble (from the sample)

```latex
\documentclass{ieeeaccess}   % defaults: a4paper(trim),10pt,twocolumn,twoside,journal
\usepackage{cite}
\usepackage{amsmath,amssymb,amsfonts}
\usepackage{algorithmic}
\usepackage{graphicx}
\usepackage{textcomp}
```

The sample also has a `\usepackage{bm}` block plus `\AtBeginDocument{...}`, which sets up bold math in Times.
Copy it as it is if you need bold math.

- The class does **not** load `hyperref` or `url`, except in the `jtehm` option. Add `\usepackage{url}`, or
  `\usepackage[hidelinks]{hyperref}` last, if you need clickable URLs or `\url{}` line breaking in the
  references. Without one of them, IEEEtran.bst falls back to plain text.
- Other class options: `draftversion` marks overfull boxes. `lineno` is accepted but does nothing in this
  version, so there are no line numbers.

## Front matter, in this order (before `\maketitle`)

```latex
\begin{document}
\history{Date of publication xxxx 00, 0000, date of current version xxxx 00, 0000.}
\doi{10.1109/ACCESS.2024.0429000}          % placeholder; IEEE assigns the real one
\title{Title in Title Case}
\author{\uppercase{First A. Author}\authorrefmark{1}, \IEEEmembership{Member, IEEE},
        AND \uppercase{Second B. Author}\authorrefmark{2}}
\address[1]{Dept., Institution, City, Postcode, Country (e-mail: ...)}
\address[2]{...}
\tfootnote{Funding / support acknowledgement.}
\markboth{Author \headeretal: Short Title}{Author \headeretal: Short Title}  % running head
\corresp{Corresponding author: First A. Author (e-mail: ...).}
\begin{abstract} 150--250 words, one paragraph, no refs/equations/abbreviations. \end{abstract}
\begin{keywords} Alphabetical, comma-separated index terms. \end{keywords}
\titlepgskip=-21pt     % pulls the body up under the keywords box (value from the sample)
\maketitle
\section{Introduction}
\PARstart{T}{his} ...  % drop-cap first word
```

- Author names are written with `\uppercase{...}`. Separate the last two with `AND`, written in capitals as
  in the sample. Use `\IEEEmembership{...}` only if it applies. Otherwise leave it out.
- The volume and year in the footer default to "VOLUME 11, 2023". You can set them with `\vol{..}` and
  `\year{..}`, but leave them as they are for submission. IEEE sets them.
- The page headers draw the IEEE Access logo from `logo.png` (first page) and `notaglinelogo.png` (later
  pages). The ABSTRACT and INDEX TERMS headings and the end mark use `bullet.png`. All three must be findable.

## Body conventions

- Two columns. Section headings use the class style, e.g. `I. INTRODUCTION`. Use `\appendices` for more
  than one appendix, `\section*{Acknowledgment}` for the acknowledgement.
- **Figures:** use the standard `\begin{figure}[!t] \centering \includegraphics[width=\columnwidth]{...}
  \caption{...}\label{...} \end{figure}`, or `figure*` for full width (7.16 in, 181 mm). Single column is
  3.5 in (88 mm). The class also offers
  `\Figure[t!](topskip=0pt,botskip=0pt,midskip=0pt)[width=..]{file}{caption\label{..}}`, which picks
  `figure` or `figure*` from the image width. The sample uses it, but it is optional. Put the caption below
  the figure. Put `\label` after `\caption`, never before.
- **Tables:** `\begin{table}` / `\begin{table*}[!t]`, with the caption **above** the tabular. The sample uses
  `\caption{\textbf{...}}`. Vertical rules are optional, and `booktabs` works. Table notes go in a
  `\multicolumn` row, as in the sample.
- **Equations:** use `align` or `IEEEeqnarray`, not `eqnarray`. Refer to them as "(1)", using `\eqref`.
- Accepted graphics formats: PDF, PNG, EPS (converted), TIFF or MPS. Figures are also uploaded as separate
  files at submission.

## Bibliography

- Use the style `\bibliographystyle{IEEEtran}` with the `IEEEtran.bst` included here (v1.14), plus
  `\bibliography{refs}` and `\usepackage{cite}` for compressed ranges such as [1]-[3]. This was tested with
  article, inproceedings and misc entries.
- The sample itself uses a hand-written `thebibliography`. Either way is accepted. Send the `.bib` file with
  a BibTeX build.

## Biographies (after the references)

- With a photo:
  `\begin{IEEEbiography}[{\includegraphics[width=1in,height=1.25in,clip,keepaspectratio]{photo.png}}]{Name} ... \end{IEEEbiography}`
- Without a photo: `\begin{IEEEbiographynophoto}{Name} ... \end{IEEEbiographynophoto}`. This is supported,
  and the class needs no image for it. A file with only no-photo biographies compiled cleanly.
- The sample puts `\newpage` before the last biography. That is only for page layout.

## `\EOD` is required

Put `\EOD` at the end of the last paragraph of the document, that is, after the last biography or the last
reference. It draws the end-of-document bullet. **Without it the class stops with a `ClassError` at
`\end{document}`.**

## Licence caution

The fonts (`t1-*`) and logos come from IEEE and are commercial or trademarked. Do not include this folder in
any public artifact release. See `SOURCE.md`.
