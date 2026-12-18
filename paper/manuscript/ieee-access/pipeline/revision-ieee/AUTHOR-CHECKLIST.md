# Author checklist before submitting to IEEE Access

Items only the authors can supply or decide. In `main.tex` they are marked `\TBD{...}` (printed in
bold as [TBD: ...]) or with `% [AUTHOR INPUT NEEDED]` / `% [AUTHOR CONFIRM]` comments. Search for
`TBD` and `AUTHOR`; none may remain at submission.

## In the manuscript

- [ ] **Affiliations** (`\address[1]`, `\address[2]`): University of Prishtina faculty or department and
      postal code; Kosova Cyber Team street address and postal code.
- [ ] **IEEE membership**: add `\IEEEmembership{...}` after an author's name only if that author is a member.
- [ ] **ORCID iDs**, if the submission system asks for them (also add them to `CITATION.cff` and
      `.zenodo.json` in the study repository).
- [ ] **Biographies** (4, required): degrees with field, institution and year; current position; research
      interests. Photographs (1 × 1.25 in) are optional; keep `\EOD` after the last biography.
- [ ] **AI-use disclosure** (Acknowledgment): confirm the model and version (Claude Opus 5.5 via Claude Code
      with the Academic Research Skills plugin), the sections, and the level of use. Remove the
      `% [AUTHOR CONFIRM]` comment.
- [ ] **Data and Code Availability**: replace `\TBD{Zenodo DOI and release tag}` once the archive exists.
- [ ] **Title**: the revision uses "...for the *Harness* Decisions of..." (the review plan proposed
      "Control"; "harness" also covers D2, which is a grading decision). Change it if you prefer.
- [ ] **Article type** in the submission system (regular research article fits the framing).

## Repository and archive (outward-facing; not done by the revision)

- [ ] Make the study repository and the tags `v2.1-freeze` and `v2.1-locked` public (they exist on the
      remote; the repository is private now).
- [ ] Push the `ieee-revision` branch of the study repository (local commits only so far) and merge it
      where you want the revision analyses to live.
- [ ] Deposit a release on Zenodo (`.zenodo.json` and `CITATION.cff` are prepared) and put the DOI in the paper.
- [ ] Archive the vendor pages that carry the tested prices and claims (OpenAI Decisions, Microsoft
      Decision-1 and its Learn page, TypeSafe Jev, OpenRouter model pages) with an archive service, and
      cite the snapshot URLs in `references.bib` (review item #37).
- [ ] Before making this paper repository public, remove the IEEE template fonts and logos from
      `template/` (review item #48); they are not redistributable.

## Optional, needs new model calls (not run: the revision used stored records only)

- [ ] No-transcript probe on the 566 Cybench D2 cases (about 2,800 calls, a few dollars): bounds how much
      milestone grading rests on recalled answers (review item #19).
- [ ] Authorization-wording ablation for refusals (review item #71).
- [ ] Budget-aware D4 prompt (review item #68; future work in the paper).
- [ ] Re-check the venue versions of the references that predate the revision (review item #36; only the
      eight added references were checked in this revision). Not a model call, but not done here.

## Submission files

- [ ] `main.pdf` (or the Overleaf build): 26 pages.
- [ ] `supplementary/supplementary.pdf`: upload as supplementary material.
- [ ] Figures as separate files if the system asks: `figures/fig0_overview.pdf` … `fig6_calibration.pdf`
      (vector PDF, fonts embedded, text ≥ 8 pt at print size).
