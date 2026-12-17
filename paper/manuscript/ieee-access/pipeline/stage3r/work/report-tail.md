
## Decision Rationale

- **Step 1 (gates).** G0: the manifest is complete and hash-bound, the bundle replays, and the apply-chain witness is `pass`. G1: no silent verdict change; there are 0 adjustments and final verdicts equal Phase 2A on all 45 rows. **G2(a) fires.** DIS-1 is a dissent on a must_fix item, which trips the adjudication bound. Cross-model is not active, so the dissent goes to the user. The emitted state is therefore `user_review_required`, and `reject_recommended` is absent, as the contract requires for a gated emission.
- **Step 2 (base decision, as the checker computes it once G2 clears).** B1 does not fire: no must_fix item is MADE_WORSE and no regression is critical. B2 does not fire: 0 of 12 must_fix items are NOT_ADDRESSED or MADE_WORSE. **B3 fires:** regression NEW-3 has severity `major`. B3 is the first match. **B4 would also fire**, on its own: REV-30 is PARTIALLY_ADDRESSED with `residual_obligation_class: must_fix`. B5 conditions are also present (seven must_fix residuals graded should_fix; six minor regressions).
- **Step 3 (floors).** There are no escalation exceptions. Decision: **Major Revision**; `reject_recommended: false`.
- **Why not Minor.** Two independent B-rules hold the decision at Major. If NEW-3 were judged minor (EIC's original rating before de-duplication), B4 from REV-30 would still give Major. If REV-30's residual were graded should_fix, B3 from NEW-3 would still give Major. Both are small, well-defined fixes, so the second round should be short.
- **What the revision achieved.** It is a substantial revision. Of the 12 required items, 4 are fully met: error-cost premise (REV-25), negative-sampling disclosure (REV-29), D2 constructs (REV-31), and CTF-ABACUS framing (REV-27, subject to DIS-1). The other 8 have mostly small residuals. Of 29 suggested items, 27 have a genuine manuscript change. The two NOT_ADDRESSED items (REV-12 affiliations, REV-14 biographies and reference rendering) need information or a build step that only the authors or Stage 5 can supply. None of the 45 items was made worse.

## Residual Issues

Full list with criteria and targets: `RESIDUAL-ISSUES.md` and `roadmap-r2/revision-roadmap.r2.json`. In short:

- **Must fix (2).**
  - REV-30-R2 (REV-30 residual): report Jev on D1 and rule R2 on D3 at per-step prevalence (in `stage4/analyses/sampling.md`), qualify "For D1 and D3, start with a rule" for D3, and state the reweighting method.
  - REV-NEW-3 (NEW-3): the case-weighted "highest 64.7" in §IV-B is the full-set figure but reads as covering the subset without limit and crash endings, where three upper bounds pass 70.
- **Known leftovers from Stage 4, verified (all confirmed still present).**
  - "break-in detection" in §V-B (B0128): REV-26 residual.
  - "within one point" in §IV-E (B0104), plus "within about three points" in B0128: REV-19 residual.
  - "answer keys" in the novelty statement (B0015), in Table I (B0036, "Answer-key labels"), and in the unchanged title: REV-34 residual. The title change proposed for REV-16/REV-34 was not made; REV-16 itself was judged FULLY_ADDRESSED on its criterion.
- **Should fix and consider.** These are small inconsistencies, missing one-sentence reports, and author-only inputs. Examples: the tuning-family Holm result is only in the letter (REV-17); the Abstract's "all 20 of 156" (REV-18); the D3 near-best gap (REV-23); "Every wording states that the test is authorised" is false for D2 (REV-42); and the DOI, affiliations and biographies (REV-12, 13, 14). Each can also be recorded as an acknowledged limitation where the authors choose.

## Pending Items for the Author (deferral record)

| Pending | What is needed | Effect on decision |
|---|---|---|
| DIS-1 on REV-27 (must_fix), reason `criterion_infeasible_as_written` | Choose `replacement_approved` (accept the R2 seat's manuscript-side reading: B0049 states why grader replies are hidden → REV-27 FULLY_ADDRESSED) or `original_upheld` (re-apply the committed criterion, whose response-letter clause asks the letter to answer the DA's grader-reply scope point; Phase 2B found the letter silent on it → a scoped 2B′ re-application would be needed, likely PARTIALLY_ADDRESSED with a consider residual). | None on the decision: Major Revision under both (checker what-ifs). Changes only REV-27's row. |

## Commitment Ledger Verification (Kong A1)

No row carries a `commitment_extracted` list. Stage 4 ran without the revision-coach Step 3.5 extraction, so there were no per-commitment records to verify and no `COMMITMENT_GAP` or `EVIDENCE_TYPE_UNSPECIFIED` entries arise. The Phase 2B claim-matching layer stands in for it. It found 13 letter claims that overstate the manuscript. They are recorded verbatim as `[LETTER-OVERCLAIM ...]` entries in the sidecar's `post_letter_observations` and summarised below.

## Response-Letter Findings (Phase 2B, decision-inert)

- The letter says 6 items are only partly done. The verified count is 20 PARTIALLY_ADDRESSED and 2 NOT_ADDRESSED. Fourteen partial items are marked "Done", including REV-1, 6, 8, 17, 18, 19, 24, 30, 33, 34, 39, 40 and 42.
- Statements in the letter that are false about the manuscript:
  - REV-18: "The Abstract … now give[s] … (19)". It does not.
  - REV-8: "the text now all report LLM minus decision model". B0108 does not.
  - REV-24: "The Conclusion now cites these figures". It does not.
  - REV-42: "every wording states that the test is authorised". The D2 wordings do not.
- The letter gives no explicit answers to the DA rows (M1–M5) and leaves three Round-1 author questions unanswered. It has no change markup, and its location lists omit the inserted blocks B0175 and B0176.
- The letter says it was prepared by the Stage 4 orchestrator from the author's pre-recorded rule and is not yet author-approved. It also contains pipeline/tooling language that does not belong in a journal response letter.

## What Stage 4' Must Do

1. Work from `roadmap-r2/revision-roadmap.r2.json` (revision-roadmap/1.1, round 2). It has 30 items: 2 must_fix, 24 should_fix, 4 consider. Its base is `stage4/authority/draft.rev1.md` and its block manifest is `roadmap-r2/draft.rev1.block-manifest.json`. It validates with `revision_roadmap.py validate-roadmap` ("revision roadmap ok").
2. Build a new complete author-adjudication sidecar for round 2, triaged explicitly per item. Prior-round choices are not carried forward. Under the pre-recorded rule, REV-32-R2 (the no-transcript Cybench D2 probe) needs new model calls, so it is a `wont_address` candidate with that reason, or it can go to the limitations.
3. Fix the two must_fix items first: REV-30-R2 and REV-NEW-3.
4. Close the text residuals the Stage 4 scope blocked: B0128, B0104, B0015, B0036, and the title in B0001. The title edit raises the apply script's structural flag (heading op), which is a mandatory checkpoint that needs the author's approval.
5. Rewrite the response letter.
   - Correct the 13 overclaims.
   - Answer the DA rows and the unanswered author questions.
   - Answer the DA grader-reply scope point for REV-27 (this would also settle DIS-1 under the original criterion).
   - Remove the tooling language and add the inserted-block locations.
6. Supply the author-only inputs: affiliations, DOI and release tag, biographies. If they are still missing, the paper cannot be submitted.
7. Carry this sidecar (`traceability-sidecar.json`, incl. the frozen NEW-4 `indeterminate` record) through Stage 4' to the Stage 4.5 integrity gate.

## Attachments and Notes

- Checker output: `checker-output.txt` (exit 0). It printed one NOTE: the Round-1 letter's Required Item Details headers do not match the checker's `**R<n>: …**` grammar, so the level-2 letter layer parsed as empty. The 12 letter Acceptance criteria are byte-identical to the roadmap `verification_criteria`, so no criterion text was lost; see `CHECKPOINTS.md` 0.9. It also printed seven advisories asking for a review of overlap between regressions and their nearest roadmap item. Each frozen record carries a non-match rationale, and the dispatching layer already removed the two new issues that were roadmap-traceable (CHECKPOINTS 2.2).
- Advisory script attachments of the Round-1 letter (acronym, suggested-reference, reviewer-claim checks) add no criterion, new issue or verdict here.
