# Stage 3' (RE-REVIEW) checkpoint log

Run date: 2026-12-17. Branch `stage1-research-results-pack`. Nothing committed; the manuscript was not modified.

**Who decided.** Ilir Osmanaj (principal author) was asleep. His standing instruction, relayed by the pipeline
orchestrator: "do most questions in advance and keep writing. I want you to be fully autonomous and when I wake up,
to have this ready". The orchestrator's dispatch adds: on a `user_review_required` deferral, record it and give the
decision the checker supports otherwise; no cross-model check (not consented). Every decision below was made by the
Stage 3' dispatching session (Claude) under that authority. None is a live author or editor choice.

## 0. Setup and input binding

| # | Checkpoint | Automatic decision | Basis |
|---|---|---|---|
| 0.1 | Mode | Contract-governed re-review (#576 Spec B, contract 1.1). Not legacy. | Stage 3' default; `ARS_RE_REVIEW_LEGACY` not set. |
| 0.2 | Cross-model | `cross_model_active: false`. Every must_fix row carries `cross_model_status: not_configured`; the single-family disclosure applies. | User has not consented to cross-model; dispatch says so. |
| 0.3 | Yardstick | Round-1 cards reused (`stage3/phase0/FIELD-ANALYSIS.md`); field analyst not re-run. | Yardstick continuity. |
| 0.4 | Revised manuscript binding | `stage4/authority/draft.rev1.md` (anchored). It equals `stage4/draft.md` byte for byte once the `<!--block:...-->` markers are removed (checked). | The bundle's `final_draft` is the anchored file; the checker requires that binding. |
| 0.5 | Original manuscript binding | `stage4/authority/base/draft.anchored.md` (byte-identical to `stage3/base/draft.anchored.md`). | Bundle pre-round draft. |
| 0.6 | Round-1 findings binding | The manifest takes one file per key, so a small index `stage3r/inputs/round1-findings.index.json` binds the five seat reports by sha256. | Schema shape. |
| 0.7 | Author sidecar | Used as the author sidecar of record although it was produced from the author's pre-recorded rule, not per-item choices (its provenance file says so). | Orchestrator dispatch. |
| 0.8 | Pre-flight | Manifest schema, apply-chain witness (`pass`), bundle replay (`revision evidence bundle ok`), bundle/manifest binding, author-sidecar load (45 records), and Round-1 provenance carrier replay (`PASS`) all checked before Phase 1. | Contract step 1. |
| 0.9 | Letter layer (level-2 criteria) | The Round-1 letter's Required Item Details headers read `**R1 (REV-1; ...)**`, while the checker's grammar expects `**R1: ...**`. The checker therefore parses zero blocks and requires the letter fields to be absent from the Phase-1 records. The 12 letter Acceptance criteria were compared with the roadmap `verification_criteria` and are byte-identical, so no criterion content is lost. The seats still saw the letter blocks. | Checker grammar; recorded as Round-1 template drift (not a manuscript issue). |

## 1. Phase 1 — criteria commitment (revision-blind)

| # | Checkpoint | Decision |
|---|---|---|
| 1.1 | Execution shape | Four separate subagents, one per routed seat (EIC 15, R1 8, R2 12, R3 6 must_fix/should_fix items), each given only its routed roadmap rows, the letter blocks, the Round-1 reports and its frozen card. All run on the same model family as the session (Claude). Blindness to the revision was enforced by instruction (the subagents have file access); each reported reading only the allowed files. |
| 1.2 | Routing | First non-DA label of the verbatim `reviewer` field (§10 grammar); consider items → EIC. Every label mapped to a card seat: `Routing: card_mapped`. |
| 1.3 | Assembly | The dispatching layer copied `roadmap_text`, `source_reviewer` and normalized labels mechanically from the roadmap; the seats wrote only the operationalizations and expected surfaces. Schema lint passed first time (no retry). 41 records. |
| 1.4 | New standards | 4 advisory (NS-1 REV-1 Abstract/§I scope; NS-2 REV-26 verbatim locked prompts; NS-3 REV-30 conversion method; NS-4 REV-39 prevalence). None requested escalation. Advisory records cannot change any verdict. |
| 1.5 | Commit | `phase1/precommitment.json`, precommitment_hash `954aabf948ccaad01765eee26453d9ebbbb487fa67229f55b4df483dd435446d`. [CONTRACT-ACKNOWLEDGED] |

## 2. Phase 2A — evidence verdict (persuasion-blind)

| # | Checkpoint | Decision |
|---|---|---|
| 2.1 | Execution shape | Four separate seat subagents (EIC 19 items incl. the 4 consider items; R1 8; R2 12; R3 6). Inputs: committed Phase-1 records (fenced), original and revised anchored drafts, a mechanical block diff (`phase2a/block-diff.md`: 54 changed, 5 new, 1 deleted block), patch and apply report, study files and `stage4/analyses`. Withheld: the response letter, `stage4/CHECKPOINTS.md`, `NUMBERS.md`, `LIT-SEARCH.md`, `check_numbers.out.txt`, the author sidecar. Same model family. Each seat reported respecting the withholding list and checking every quoted anchor against `draft.rev1.md`. |
| 2.2 | New-issue de-duplication (dispatching layer, before commit) | 13 seat records → 8. Dropped as duplicates: EIC-NEW-1 (= R2-NEW-2), EIC-NEW-4 (= R1-NEW-1; the R1 record and its `major` severity kept, EIC had `minor`), R2-NEW-1 (= R3-NEW-1). Dropped as traceable to a roadmap item (goalpost guard): EIC-NEW-2 ("break-in detection" in B0128 is REV-26's residual; the block is unchanged), EIC-NEW-5 (Abstract "20 of 156" ambiguity is REV-18's residual). Details in `work/phase2a-merge.json`; provisional→final ids in `work/new-issue-provisional-map.json`. The dispatching layer spot-checked the one `major` regression (NEW-3) against `stage4/analyses/d4_strata.md` and `d4_endings.md`: confirmed. |
| 2.3 | Dissent | One: DIS-1 on REV-27 (must_fix), `criterion_infeasible_as_written`. The committed criterion asks that the response letter answer the DA's grader-reply scope point, and the letter is withheld at 2A. The seat applied a manuscript-side replacement and gave FULLY_ADDRESSED. A dissent on a must_fix item trips the adjudication bound. Cross-model is off, so the dissent must go to the user (G2(a)). It cannot be adjudicated by the dispatching layer. |
| 2.4 | Escalations | None. |
| 2.5 | Commit | `phase2a/verdict-record.json`, verdict_record_hash `a17de345a490f725b397c92db1045d3813d13dc860f1984fd1fe299ec036b4f5`. Lint passed first time. [EVIDENCE-COMMITTED]. Tally: must_fix 4 FULLY / 8 PARTIALLY; should_fix 15 FULLY / 12 PARTIALLY / 2 NOT; consider 4 FULLY. New issues: 1 major regression, 6 minor regressions, 1 minor indeterminate. |

## 3. Phase 2B — claim matching (letter revealed)

| # | Checkpoint | Decision |
|---|---|---|
| 3.1 | Execution shape | One dedicated integration subagent (Journal-Fit Reviewer persona, wire label EIC) with the committed 2A artifact, the response letter (untrusted), both drafts and the study files. It was told not to propose an adjustment on REV-27 (pending dissent), and to re-verify every letter pointer in the manuscript. |
| 3.2 | Adjustments | **None.** No letter pointer led to a manuscript change that 2A missed. Final verdict = 2A verdict on all 45 rows, so G1 is trivially clean. |
| 3.3 | Letter findings | 13 letter overclaims, recorded as `[LETTER-OVERCLAIM …]` entries in `post_letter_observations`, plus 14 other observations. All are decision-inert seeds for the next round. The schema has no field for overclaims, so the dispatching layer appended them to that list verbatim. |
| 3.4 | Post-2B passes | (i) Critical-rebuttal pass: none (no `valid_rebuttal`; no item has critical severity). (ii) Dissent adjudication: not available (cross-model off); DIS-1 goes to the user. (iii) Divergence: none (no cross-model verdicts). |
| 3.5 | Commit | [MATRIX-COMMITTED]. Sidecar `traceability-sidecar.json`, revision 1. Author fields (triage, targets, claim authorizations) were copied mechanically from the author sidecar. |

## 4. Checker and decision

| # | Checkpoint | Decision |
|---|---|---|
| 4.1 | Checker | `check_re_review_synthesis.py` ran with every manifest file and `--letter` plus `--apply-report`, before any outcome was surfaced. Result: `re-review synthesis ok … decision_state 'user_review_required', apply_chain_witness 'pass'`, exit 0 (`checker-output.txt`). It printed one NOTE (letter blocks did not parse; see 0.9) and seven advisories asking for a review of regression-to-roadmap overlap. Those were reviewed: each record has a non-match rationale, and the two roadmap-traceable records were already removed (2.2). |
| 4.2 | Deferral (`user_review_required`) | **Recorded, not waited on** (standing instruction). The pending item is DIS-1 on REV-27. No user answer was fabricated: the sidecar of record stays at revision 1 with no adjudication. |
| 4.3 | Decision the checker supports otherwise | **Major Revision.** Two hypothetical revision-2 sidecars (`work/whatif/`, each rationale marked "HYPOTHETICAL — NOT a user answer") cover the two adjudication outcomes. Both pass the checker with `decision_state 'Major Revision'`. The driver is B3 (NEW-3 major regression), and B4 (REV-30 must_fix residual) would fire on its own. `reject_recommended` is false. |
| 4.4 | Routing of the outcome | Stage 3' → coaching → Stage 4'. The orchestrator proceeds on Major Revision under the standing instruction. Residual coaching (Socratic) is skipped, since the author is asleep; this counts as "just fix it" only within the standing instruction and must be confirmed by the author later. |
| 4.5 | Severity override | None. The dispatching layer did not change any seat's verdict, residual grade or severity. The one de-duplication choice that bears on the decision kept R1's `major` over EIC's `minor` for NEW-3. It is disclosed (2.2). The decision would be Major under either severity, because B4 holds independently. |

## 5. Round-2 roadmap (for Stage 4')

| # | Checkpoint | Decision |
|---|---|---|
| 5.1 | Content | `roadmap-r2/revision-roadmap.r2.json`, revision-roadmap/1.1 round 2, 30 items (2 must_fix, 24 should_fix, 4 consider). It holds the 22 residuals of PARTIALLY/NOT_ADDRESSED rows (obligation = Stage 3' re-grade; NOT_ADDRESSED keep their class), the 7 regressions (major → must_fix, minor → should_fix), and NEW-4 as REV-PM-1 (consider, SINGLE-VERIFIER) by the closed mapping. |
| 5.2 | Base | `stage4/authority/draft.rev1.md`. A block manifest was generated by `ars_anchorize_draft.py` on a scratch copy; the copy stayed byte-identical ("already anchored", 178 blocks). Validated: `revision roadmap ok`. |
| 5.3 | Deviation | The closed REV-PM mapping sets `source_refs.ordinal = <n>`, which collided with an R1 carried item's source position, and the validator requires unique positions. The REV-PM source ref therefore takes the next free ordinal for its seat. |
| 5.4 | Not carried | DIS-1/REV-27 is not an item. It is listed in `dissenting_opinions` until the author adjudicates it. |
| 5.5 | For Stage 4' | A new, complete author sidecar must be built for round 2; prior-round choices are not carried forward. REV-32-R2 needs new model calls, so under the pre-recorded rule it is a `wont_address` or limitation candidate. The title (B0001) is a heading op, which raises the structural flag and is a mandatory author checkpoint. |

## 6. For the author on waking

1. Adjudicate DIS-1 (REV-27): `replacement_approved` or `original_upheld`. Either way the decision stays Major Revision.
2. Confirm that skipping the Stage 3' residual coaching is acceptable, or ask for it.
3. Everything in Stage 4's "for the author" list is still open: title approval, affiliations, DOI/release tag/public repository, biographies, whether to run the Cybench D2 probe, and a manual IEEE Xplore search.
4. The response letter overstates completion: 13 claims do not match the manuscript. It must be rewritten before submission.
