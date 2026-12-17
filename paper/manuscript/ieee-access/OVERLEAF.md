# Using this manuscript in Overleaf

The manuscript is `main.tex` + `references.bib` + `figures/`. It uses the IEEE Access class (`ieeeaccess.cls`),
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
5. Upload the folder `figures/` with its five PDFs (`fig1_ba_ci.pdf`, `fig2_cost_accuracy.pdf`,
   `fig3_latency.pdf`, `fig4_cascade.pdf`, `fig5_abandon.pdf`). Use **New folder → figures**, then **Upload** into
   it. `make_figures.py` is not needed.
6. Open **Menu → Compiler** and choose **pdfLaTeX**. XeLaTeX and LuaLaTeX do not work with this class.
7. Click **Recompile**. Overleaf runs BibTeX and the extra passes by itself. The result is 20 pages.

If something goes wrong:

- **BibTeX cannot find `IEEEtran.bst`.** Upload `template/IEEEtran.bst` from this folder. Overleaf's TeX Live
  normally has it already.
- **Overleaf's template is an older class version and the layout differs.** Upload `template/ieeeaccess.cls`
  and `template/spotcolor.sty` from this folder (version `ACCESS_latex_template_20260513`). Keep the project
  private: the IEEE fonts and logos are not redistributable (see `template/NOTES.md`).
- **`Font shape T1/formata/m/sl undefined` warnings.** Ignore them. IEEE's own sample produces them too.

## Placeholders to fill before submission

These are all marked with `%` comments in `main.tex`. Search for `VERIFY`, `AUTHOR BIO NEEDED` and
`AUTHOR INPUT NEEDED`.

1. `\history{...}` and `\doi{...}`: keep the template's placeholders. IEEE fills them in.
2. `% [VERIFY AFFILIATION]` (2): University of Prishtina (faculty or department, postal code), and Kosova
   Cyber Team (full organisation name and address).
3. `\IEEEmembership{...}`: add it after an author's name only if that author is an IEEE member. It is not used now.
4. `% [VERIFY: repository public at submission; add archival DOI, e.g., Zenodo, and the release tag]`, in Data
   and Code Availability.
5. `% [AUTHOR BIO NEEDED]` (4): the biographies of all four authors. The sentence "Biography to be provided by
   the author." is a placeholder. To add a photograph (1 × 1.25 in), replace `IEEEbiographynophoto` with
   `\begin{IEEEbiography}[{\includegraphics[width=1in,height=1.25in,clip,keepaspectratio]{photo.png}}]{Name}`.
   Keep `\EOD` at the end of the last biography, or the class stops with an error.
6. Optional: the running head in `\markboth` (a shortened title), and the Roman table numbering (see the
   comment at `\renewcommand{\thetable}`).
