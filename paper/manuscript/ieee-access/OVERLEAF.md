# Using this manuscript in Overleaf

The manuscript is `main.tex` + `references.bib` + `figures/`. The supplementary material (`supplementary/`) is a separate PDF and is uploaded to the submission system on its own. It uses the IEEE Access class (`ieeeaccess.cls`),
pdfLaTeX and BibTeX (`IEEEtran.bst`).

## Steps

1. Open the IEEE Access template on Overleaf:
   https://www.overleaf.com/latex/templates/ieee-access-latex-template/cdxrhtbjgszv
2. Click **Open as Template**. This creates a private project that holds the class, the IEEE fonts and the logos
   (`ieeeaccess.cls`, `spotcolor.sty`, `t1-*.pfb/.tfm/.map`, `*.fd`, `logo.png`, `notaglinelogo.png`,
   `bullet.png`).
3. Put the manuscript in. You can do it either way:
   - **Replace:** open `access.tex`, select all, and paste the whole content of `main.tex`. The main document
     stays `access.tex`.
   - **Upload:** upload `main.tex`. Then open **Menu → Main document** and select `main.tex`.
4. Upload `references.bib` to the project root. The name must stay `references.bib`, because `main.tex` calls
   `\bibliography{references}`.
5. Upload the folder `figures/` with the six PDFs the paper uses (`fig0_loop.pdf`, `fig_glance.pdf`, `fig1_ba_ci.pdf`, `fig2_cost_accuracy.pdf`,
   `fig3_latency.pdf`, `fig4_cascade.pdf`) and the subfolder `figures/authors/` with the four photographs
   (`osmanaj.png`, `krasniqi.jpg`, `fetahaj.jpg`, `rexha.jpg`). Use **New folder → figures**, then
   **Upload** into it. `make_figures.py` and `fig0_loop.tex` are not needed; `fig5_abandon.pdf` and `fig6_calibration.pdf` belong to the supplement. Do not add `\usepackage{tikz}` to
   `main.tex`: in this class it inserts a blank page after every page.
6. Open **Menu → Compiler** and choose **pdfLaTeX**. XeLaTeX and LuaLaTeX do not work with this class.
7. Click **Recompile**. Overleaf runs BibTeX and the extra passes by itself. The result is 26 pages.

If something goes wrong:

- **BibTeX cannot find `IEEEtran.bst`.** Upload `template/IEEEtran.bst` from this folder. Overleaf's TeX Live
  normally has it already.
- **Overleaf's template is an older class version and the layout differs.** Upload `template/ieeeaccess.cls`
  and `template/spotcolor.sty` from this folder (version `ACCESS_latex_template_20260513`). Keep the project
  private: the IEEE fonts and logos are not redistributable (see `template/NOTES.md`).
- **`Font shape T1/formata/m/sl undefined` warnings.** Ignore them. IEEE's own sample produces them too.

## Placeholders to fill before submission

They are marked `\TBD{...}` (printed in bold as [TBD: ...]) and `% [AUTHOR INPUT NEEDED]` / `% [AUTHOR CONFIRM]` in
`main.tex`. Search for `TBD` and `AUTHOR`. The full list, with what each item needs, is
`pipeline/revision-ieee/AUTHOR-CHECKLIST.md`.

1. `\history{...}` and `\doi{...}`: keep the template's placeholders. IEEE fills them in.
2. Affiliations: the University of Prishtina faculty or department and postal code; the Kosova Cyber Team street
   address and postal code.
3. `\IEEEmembership{...}`: add it after an author's name only if that author is an IEEE member.
4. Data and Code Availability: the Zenodo DOI and release tag, once the repository and the tags `v2.1-freeze` and
   `v2.1-locked` are public.
5. Biographies (4): degrees with field, institution and year; current position; research interests. To add a
   photograph (1 × 1.25 in), replace `IEEEbiographynophoto` with
   `\begin{IEEEbiography}[{\includegraphics[width=1in,height=1.25in,clip,keepaspectratio]{photo.png}}]{Name}`.
   Keep `\EOD` at the end of the last biography, or the class stops with an error.
6. Acknowledgment: confirm the AI-use disclosure (models, versions, level of use per section).
