# ARS pipeline run ledger: v2.1 paper (IEEE Access)

Started 2026-12-17. Plan: /Users/ilirosmanaj/.claude-j/plans/ok-so-i-will-happy-backus.md

## Standing authority (Ilir, in his own words, 2026-12-17)

"do most questions in advance and keep writing. I want you to be fully autonomous and when I wake up,
to have this ready"

Pre-recorded answers: entry at Stage 1 (research) then Stage 2 (full); CRediT "usual PhD split"; no
funding; ~9,000 words; outline and reviewer cards approved as generated; Minor/Major -> revise and
re-review; Reject -> stop; integrity items unresolved after 3 rounds -> Acknowledged Limitations +
morning report; outputs LaTeX + compiled PDF only (Stage 6 skipped, no DOCX); fetch official IEEE
Access template.

## Events
- 2026-12-17T01:42:18Z Stage 1 RESEARCH dispatched (deep-research full, literature base). Template fetch dispatched in parallel (authorised by Ilir).
- 2026-12-17T01:47:01Z Template fetched from ieeeaccess.ieee.org (sha256 60c7efc9…); sample compiles with pdflatex (class unchanged). IEEE fonts/logos gitignored (not redistributable).
- 2026-12-17T02:04:37Z Stage 1 done: 76 core + 46 supplementary verified sources, 12 dropped. FINDING: decision-model-vs-LLM comparison, cascades and decision models in agents already exist in recent preprints (closest: Barbosa arXiv:2609.28940; System1-Arena arXiv:2610.21244; Wu et al. arXiv:2611.39088; Li et al. arXiv:2609.26550; Subramanian arXiv:2611.00505; TabAgent arXiv:2602.16429; StopLoss arXiv:2610.25525). Orchestrator re-checked all seven on arxiv.org: all exist with the stated titles. Novelty narrowed to: offensive-security in-loop decisions with benchmark answer-key labels, three vendor APIs together, mid-run failure prediction for security agents, pre-registered design + released benchmark. Auto-continue under standing authority (FULL checkpoint).
- 2026-12-17T02:05:15Z Stage 2 WRITE dispatched (academic-paper full, PCR answers pre-recorded, Stage 1 corpus as literature, numbers only from v2.1 files).
- 2026-12-17T02:41:55Z Stage 2 done: draft.md 9,111 words, 108 refs, 9 tables, 5 figures; evaluator accept_with_dissent_note (round 2) + 5 post-acceptance minor edits; open: affiliations, repo DOI placeholders, DeepRed annotator wording (human vs LLM-assisted) to reconcile. Auto-continue to Stage 2.5 under standing authority.
- 2026-12-17T03:07:48Z Stage 2.5 INTEGRITY: PASS WITH NOTES (2 of 3 rounds, 26 fixes; 959/959 numbers traced; 108/108 refs verified; 7 failure modes CLEAR). DeepRed labels confirmed human (2 of 4 raters, paper's human baseline). Orchestrator corrected study docs (DATASETS.md, bench/README.md, bench/DATASHEET.md: DeepRed 3 agent LLMs; failing shares cover dev+test; AUC 0.465-0.480), logged in POST-FREEZE-CHANGES.md; pages rebuilt. MANDATORY checkpoint passed under standing authority.
- 2026-12-17T03:39:06Z Stage 3 REVIEW: Major Revision (F2; 4/4 scoring seats Major; 0 Critical, 0 DA CRITICAL); 45 roadmap items (12 required Major, 29 suggested should, 4 consider). Same model family for all seats (disclosed). MANDATORY decision applied under standing authority: Major -> Stage 4 revise. Author triage by pre-recorded rule: required items will_address; suggested will_address unless they need new data collection or would change a registered analysis (then wont_address with reason, or addressed as a labelled exploratory analysis).
- 2026-12-17T04:18:18Z Stage 4 REVISE: 45/45 will_address (rule-based triage; 6 partly: D2 transcript-free probe needs new calls; affiliations/DOI/bios need authors; IEEE Xplore manual search; title change deferred). Patch 57 ops, bundle valid, 1,098/1,098 numbers traced, body 9,786 words. Exploratory Holm B=100,000: 19 significant (registered 20 unchanged); logged in POST-FREEZE-CHANGES.md. Leftovers for 4': B0128, B0104, B0015. Auto-continue to Stage 3' under standing authority.
- 2026-12-17T04:36:58Z Stage 3' RE-REVIEW: user_review_required deferral (REV-27 substituted test); checker gives Major under both author answers (what-if runs). Required: REV-30-R2, REV-NEW-3 (§IV-B 64.7). Response letter overclaimed in 13 places. MANDATORY decision applied under standing authority: Major -> Stage 4' (last revision; then 4.5, no further review). REV-27 left for Ilir; title change (heading) left for Ilir.
- 2026-12-17T05:02:08Z Stage 4' RE-REVISE: 25/30 addressed (both required), 5 declined (4 author-only, 1 needs new model calls); 1,150/1,150 numbers traced; body 9,896, abstract 250; title unchanged (needs Ilir); response letter rewritten honestly. Auto-continue to Stage 4.5 under standing authority.
- 2026-12-17T05:53:11Z Stage 4.5 FINAL INTEGRITY: PASS (2 rounds); 1,159/1,159 numbers, 578/578 independent recompute, 118/118 refs, 7 modes CLEAR; 20 claim-strength drifts restored under the pre-recorded 'restore' rule (listed for Ilir's acknowledgement); new prior work Orsdemir et al. arXiv:2611.23947 added (orchestrator verified it exists). Stage 5 entry gate (MANDATORY): proceed under standing authority with the pre-recorded format decision (IEEE citation style; LaTeX + compiled PDF only).
- 2026-12-17T06:11:04Z Stage 5 FINALIZE: main.tex + main.pdf (20 pages, pdfLaTeX, 0 errors, 0 undefined refs); faithfulness 1,793/1,793 numbers, 118 keys, words +0.00%; #660 not_checked, #672 ADVISORY_UNAVAILABLE. Orchestrator viewed pages 1, 7, 8. Stage 6 skipped (pre-recorded). Pipeline complete pending Ilir's open items.

## 2026-12-17, after Stage 5: author edits

- **Title (Ilir: "Maybe we can call it just evaluation, nothing else?").** Changed to "Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A Pre-Registered Evaluation" in `stage4_5/draft.md`, `stage5/md2tex.py` and `main.tex`. Only the title changed; the running head already had no subtitle. This was a direct author edit, not a patch round, and no review read it. Recompiled: 20 pages, 0 errors; faithfulness check PASS (13,739 words, 118 keys). Older stage copies keep the old title as history.
- **Template (Ilir: "please put everything to git, also the template").** `template/.gitignore` no longer excludes the IEEE fonts, logos and official sample PDF, so they are now tracked. They are IEEE's and must be removed before the repository goes public (noted in `template/SOURCE.md` and `README.md`).
