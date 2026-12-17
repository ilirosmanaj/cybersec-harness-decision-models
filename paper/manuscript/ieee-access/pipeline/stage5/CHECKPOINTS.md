# Stage 5 (FINALIZE): checkpoints and automatic decisions

Run on 2026-12-17 under Ilir's standing authority, because no human was available ("do most questions in
advance and keep writing. I want you to be fully autonomous and when I wake up, to have this ready").
Mode: `academic-paper` format-convert (formatter agent), pipeline Stage 5. Output: IEEE Access LaTeX and
compiled PDF.

## Input

| Item | Path | sha256 |
|---|---|---|
| Accepted draft (Stage 4.5 PASS) | `../stage4_5/draft.md` | `b4149a1fa8aed65821e5ea1cc737fe8eb3e8f7f436ab99172bd878687f7e810e` |
| Bibliography (Stage 4.5) | `../stage4_5/references.bib` | `0d86a848bd730849aba5eb5e8481b7ec6476d772ef0d7bbc1e67e0b5fa016326` |
| Figures | `../../figures/fig1..fig5*.pdf` | unchanged |
| Template | `../../template/` (`ACCESS_latex_template_20260513`) | unchanged |

## Stage 5 entry advisories (run before conversion, on the exact accepted draft)

- **#660 tortured-phrase advisory: `not_checked`.** No phrase-list snapshot was supplied by the user. The
  runtime was run without one and wrote its explicit artifact `tortured_phrase_advisory.json`
  (`check_status: not_checked`, `finding: unresolved`, `reason_code: SNAPSHOT_NOT_PROVIDED`; bound to
  artifact id `stage4_5-draft`, sha256 `b4149a1f…7e810e`, checked/recorded `2026-12-17T05:55:36Z`). It replayed
  with `validate-draft` (exit 0). This is not a clean result. It means that no check was made. It does not block.
- **#672 cross-document advisory: `ADVISORY_UNAVAILABLE:SOURCE_MANIFEST_INVALID`.** Stage 1 produced no
  builder-made `preregistration-artifact/1.0` sidecar, so the two-entry source manifest (accepted draft plus
  sidecar projection) cannot be built. No advisory file was written. Informational only. It does not block.
- Join requirement (#660 artifact id/sha == #672 accepted-draft id/sha): not applicable, because #672 produced
  no carrier.

## Formatter gates

- **Cite-time provenance hard gate: pass.** The draft has no `[UNVERIFIED CITATION …]` literal, no
  `<!--ref:…-->` or `<!--anchor:…-->` marker, no `HIGH-WARN-*` annotation and no `severity=HIGH-BLOCK` token.
  The passport has no `terminal_policies`, so the v3.10 stamp gate passes (all advisory).
- **Marker stripping.** The draft's only HTML comments are author placeholders. They became LaTeX `%` comments
  at the same place, as asked. The comment `Generated from references.bib (IEEE style) at Stage 5` was replaced
  by `\bibliography{references}`.
- **Submission-package verifier (#394):** not run in this dispatch. The policy is absent, so it would be advisory.

## Review Status (confirmed under standing authority)

`Formatted early at the user's request: revised after the Round 2 verdict Major Revision; not re-reviewed`

Why this line: Stage 3' (the second review round) returned Major Revision. Stage 4' made the last allowed revision,
and Stage 4.5 verified the result (PASS). No review read the Stage 4'/4.5 draft. Ilir's pre-recorded instruction
(Major -> Stage 4', then 4.5 and no more review, then LaTeX + PDF) is the request to format it in that state.
Do not describe this draft as having passed peer review.

## Automatic decisions (format only; no content was changed)

1. **Citation style IEEE, outputs LaTeX + PDF only.** These were pre-recorded. No DOCX was made, and no Markdown
   deliverable beyond what already exists. Stage 6 is skipped.
2. **Content confirmation (output process Step 4).** Confirmed automatically. `check_faithfulness.py` shows the
   text is word-for-word the draft (see below).
3. **Converter.** `md2tex.py` generates `main.tex` from the draft. It is re-runnable, and `build.sh` regenerates
   and compiles. Special characters are mapped: the minus sign to `$-$`, the en dash to `--`, "×" to `$\times$`.
   Straight double quotes become ``…''. A literal `--` inside the prompt texts stays as two hyphens (`-{}-`).
4. **Back-matter order.** The order is Conclusion, then Appendices A–C (`\appendices`), then the unnumbered
   statements (Data and Code Availability, Ethics Statement, Author Contributions (CRediT), Funding, Conflicts
   of Interest, Use of AI Tools), then References and biographies. This is the IEEE Access order. In the draft
   the appendices came after the reference placeholder.
5. **Funding in `\tfootnote`.** The template's first-page footnote is for support information. It repeats the
   draft's funding sentence ("This research received no external funding."). The Funding section is kept as well.
6. **Running head.** `\markboth` uses "Osmanaj et al.: Decision Models or LLMs for the In-Loop Decisions of
   Offensive-Security Agents", which is the first half of the title. The full title is too long for the header.
   This is layout metadata, not paper text.
7. **Author e-mails** are in the `\address` lines, and the corresponding author is in `\corresp`, as in the template.
8. **Table numbering.** The class prints TABLE 1, 2, … (arabic) by default. The draft's text refers to Tables I–VII,
   so `\thetable` is set to Roman, which keeps captions and text the same. The appendix tables print as A1 and A2.
   To use IEEE Access's arabic numbering instead, delete that line and change the text references (a content edit).
9. **Table layouts.** Tables I–V, VII, A1 and A2 are full width (`table*`). Table VI is one column wide, in
   `\scriptsize`. Fixed-width wrapping columns are used where the cells hold text. Table V has a two-line header.
   Table notes (†, \*) are placed under their tabular inside the float. No cell text was changed.
10. **Appendix tables are defined at the start of the appendices**, so the full-width floats land on the page that
    holds Appendices B and C. Appendix C consists of Table A2 only, as in the draft, so its heading is followed
    directly by the next heading.
11. **Figures.** Figs. 1, 2 and 4 are full width (`figure*`). Figs. 3 and 5 are at 0.9 of the column width. The
    smaller size keeps the "V. Discussion" heading on the same page as its first lines.
12. **Heading-break fix.** The class sets the heading colour in vertical mode. This leaves a legal page break
    between a section heading and the subsection heading below it, and it left "V. DISCUSSION" alone at the foot
    of a column. In the preamble, `\section` and `\subsection` are redefined with the same fonts and colours
    applied inside the heading. A `\keepspace` guard (equivalent to needspace) keeps headings off column feet.
13. **Font warning.** The class asks for Courier at series `n`, so `T1/pcr/n/n` is mapped to `m/n`. This silences the
    only non-template font warning.
14. **Bibliography (`references.bib`), BibTeX-clean under IEEEtran (0 warnings), same 118 keys.**
    - Annotations that are not bibliographic were removed from `note`: "introduces the DeepRed benchmark",
      "Workshop paper; introduces InterCode-CTF", "Oral", "Featured Certification", "Benchmark and Dataset
      Track", "Preprint:", and the author comment on arXiv:2608.29685 (EMNLP 2026 acceptance not confirmed).
    - "arXiv preprint arXiv:NNNN" notes were changed to "arXiv:NNNN", because `howpublished` already says
      "arXiv preprint".
    - "Early access; preprint arXiv:…" was changed to "Early access, arXiv:…".
    - Vendor pages: the `\url{}` moved from `howpublished` into the `url` field, so IEEEtran prints "[Online].
      Available:". The note is now "Accessed: Dec. 17, 2026". The phrase "Vendor documentation" and the
      exact-day publication dates were dropped, and month and year are kept. `{Accessed}` is braced so that
      IEEEtran keeps its capital letter.

## Compile result

pdfLaTeX + BibTeX (`build.sh`, scratch dir `/private/tmp/claude-501/s/480833116682/scratchpad/build`):

- 20 pages, 576 × 782.9 pt (the class's trim). All fonts are embedded.
- 0 errors, 0 undefined references or citations, 0 BibTeX warnings.
- Warnings: only `Font shape T1/formata/m/sl undefined` (×19), which IEEE's own sample also produces.
- Overfull boxes: the 9.27 pt one at `\maketitle` is also in the official sample (from the class). The
  `\output` header and footer ones are known. In the body there is one of 0.97 pt (Table V). None is above 5 pt.
- Float numbering matches the text: Tables I–VII, A1, A2 and Figs. 1–5, in order.
- Pages were checked visually (PNG renders). No table overflows, no stranded headings, and no caption widows.
- Logs: `main.log`, `main.blg`.

## Faithfulness check (`check_faithfulness.py`, output `check_faithfulness.out.txt`): PASS

| Segment | Numbers (draft / tex) | Cite keys | Words (draft / tex) | Word sequence |
|---|---|---|---|---|
| Abstract + index terms | 21 / 21 | 0 / 0 | 268 / 268 | identical |
| Body (I–VII, tables, figure captions) | 1,407 / 1,407 | 191 / 191, same order | 11,609 / 11,609 | identical |
| Appendices A–C | 358 / 358 | 0 / 0 | 1,353 / 1,353 | identical multiset (tables moved to the start) |
| Back-matter statements | 7 / 7 | 1 / 1 | 509 / 509 | identical |
| Whole paper | | 118 unique keys, identical | 13,739 / 13,739 (+0.00%) | |

The title is identical to the draft's H1, and the author order is as instructed.

## Placeholders left for the authors

See `../../README.md` § Placeholders. All are marked in `main.tex` with `% [VERIFY…]`, `% [AUTHOR BIO NEEDED]` or
`% [AUTHOR INPUT NEEDED, REV-14]`. `\history` and `\doi` are the template's placeholders, which IEEE fills in.

## Final artifacts

| File | sha256 |
|---|---|
| `main.tex` | `ff3b2627bfc4db271837f01470b7022883dfbe111f5509249c72fe6f821aacde` |
| `main.pdf` | `2565ae2be551e0b036715d790d236f0657d0acaa7bfeeef165beb44ddf4b10d2` |
| `references.bib` | `0aba4a913d48ae3340837c99ac36510f664c9275e5a29370ff76934dd326b20c` |

Nothing was committed.
