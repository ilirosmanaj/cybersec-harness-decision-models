# Vendored PoPETs 2027 submission template

The files in `template/` are the official PoPETs 2027 LaTeX template, used unmodified. The venue
states that "Other LaTeX document formats/styles are not allowed" and that papers which exploit
formatting to gain space are desk-rejected, so these files must never be edited. `check_submission.py`
re-verifies them against `template/SHA256SUMS` before any upload.

| Item | Value |
|---|---|
| Source | `https://petsymposium.org/files/submission-template-2027.zip` |
| Retrieved | 2026-11-23 |
| Archive SHA-256 | `b1abbcc0832b7860f5fe8d9773088540b0456965a05fd14c3d47b3a8d85ea7d7` |
| Archive size | 175,053 bytes |

The archive also contains `main.tex`, `sample-base.bib` and `sample-franklin.png`, which are the
venue's worked example. They are not vendored: this submission supplies its own `main.tex` and
`references.bib`. Per-file hashes of what is vendored are in `template/SHA256SUMS`.

Anonymity is handled by the document class. `\documentclass[sigconf,anonymous,review]{acmart}`
suppresses the author block and the acknowledgements, so the `anonymous` and `review` options must
stay until the camera-ready.

Build with `pdflatex`, `bibtex`, `pdflatex`, `pdflatex`, with `TEXINPUTS` and `BSTINPUTS` pointed at
`template/`. `latexmk` and `biber` are not installed on this machine; the bibliography goes through
BibTeX and `ACM-Reference-Format.bst`, which is the path the template's own `\bibliographystyle`
selects.
