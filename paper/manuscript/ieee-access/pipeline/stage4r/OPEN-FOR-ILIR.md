# Open for Ilir (Stage 4')

Only you can settle these. Everything else in round 2 was decided by your pre-recorded rule (see
`CHECKPOINTS.md`). Nothing is committed.

## Needs your information

1. **Affiliations (REV-12).** Department, postal address and code for both authors. The two
   `[VERIFY AFFILIATION]` comments are still in the front matter.
2. **Archive and repository (REV-13).** Archival DOI (e.g. Zenodo), the exact release tag, and making the
   repository public. The `[VERIFY]` comment in Data and Code Availability names what is missing.
3. **Biographies and photographs (REV-14).** The placeholder after Table A2 marks where they go. The
   reference list is generated from `references.bib` when the IEEE template is built (Stage 5).
4. **Manual IEEE Xplore / DBLP search (REV-15, EIC Q4).** Automated access was refused. If you run it, note
   the terms and the result for §II-G.

## Needs your decision

5. **Title (REV-16/34).** It still says "…Against Benchmark Answer Keys". The body no longer calls all labels
   answer keys (NYU outcomes are submitter-reported; AutoPenBench milestones are GPT-4o matches corrected by
   hand). Proposed: "Commercial Decision-Model APIs or LLMs for the In-Loop Decisions of Offensive-Security
   Agents? A Pre-Registered Evaluation Against Benchmark Labels". Approve, edit or keep.
6. **No-transcript probe on Cybench D2 (REV-32).** It needs new calls to every model (about 566 cases ×
   the models you choose). The paper and the letter say it was not run.
7. **REV-27 / DIS-1.** The Stage 3' dissent on whether the round-1 letter answered DA M5 is yours to
   adjudicate. This round added the scope clause to §III-B ("the D1 and D3 results describe that setting")
   and the letter now answers M5, marked "Partly done".
8. **§I results summary (REV-PM-1).** §I still says the 20 significant comparisons all favour the LLM,
   without "3 of 13 favour a decision model if non-answers count as wrong". The Abstract, §IV-F and §VII
   have it. §I was not an authorised target; adding about 12 words there is a one-line fix at the next edit.

## Please check before the letter goes out

9. **The letter is a draft in your voice.** `RESPONSE-TO-REVIEWERS.md` starts with a banner line to delete.
   Two things in it are not in the manuscript:
   - The example deployments given for DA M5 (a CTF with limited or penalised submissions, an agent deciding
     whether to keep exploring before it submits, a laboratory target without a checker). These are an
     argument you must be willing to make.
   - The D2 refusal counts in the answer to R3 Q4 (GPT-6 Sol 36, Claude Opus 4.8 0), from
     `stage4/analyses/nonanswers.json`.
10. **Length.** Body 9,896 words, abstract 250, both just under the limits. Any addition (items 5, 8) needs a
    matching cut.
