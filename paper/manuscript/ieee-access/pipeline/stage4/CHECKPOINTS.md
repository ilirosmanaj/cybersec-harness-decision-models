# Stage 4 (REVISE) checkpoint log

Run date: 2026-12-17. Branch `stage1-research-results-pack`, nothing committed.

**Who decided.** The principal author was asleep and could not be asked. Before sleeping he gave a
standing instruction ("do most questions in advance and keep writing. I want you to be fully
autonomous and when I wake up, to have this ready") and a triage rule. The orchestrator relayed both
verbatim in the Stage 4 dispatch. Every decision below was made **by the Stage 4 orchestrator (Claude),
either mechanically from that pre-recorded rule or as an editorial choice inside the scope it allows.
None of them is a live author choice.** Items the author must look at are collected in section 6.

## 1. Authority and chain start

| # | Checkpoint | Automatic decision | Basis |
|---|---|---|---|
| 1.1 | Roadmap triage (45 items: 12 `must_fix`, 29 `should_fix`, 4 `consider`) | All 45 → `will_address`; 0 `wont_address`; 0 `not_on_point` | Pre-recorded rule. `must_fix` read as "required", and `should_fix`/`consider` as "suggested". No suggested item as a whole needs new model calls or a change to a registered analysis. Every new analysis was run offline and labelled exploratory. No item misreads the manuscript. |
| 1.2 | Authorized targets per item | Each item's full reviewer-proposed target set | The maximum the contract allows. The patch uses a subset (section 3). |
| 1.3 | Sidecar provenance | `author-adjudication.json` built by `revision_roadmap.py build-adjudication` from `author-choices-input.json`. Event id `AUTHOR-EVENT-PRERECORDED-TRIAGE-RULE`. Its input file `authority/author-event-prerecorded-rule.md` states that the decisions are rule-based and were produced by the orchestrator. | The schema fixes `source` to `explicit_session_user_message`. The provenance file explains that this value does not mean a per-item author choice. |
| 1.4 | Integrity-pass receipt for the chain start | Materialized by the orchestrator from `stage2_5/INTEGRITY-REPORT.md` ("PASS WITH NOTES", no open SERIOUS or MEDIUM) and bound to the Stage 3 anchored base | Stage 2.5 did not emit a receipt artifact. With the block markers removed, the anchored base equals `stage2_5/draft.md` byte for byte (checked). See `authority/RECEIPT-PROVENANCE.md`. |
| 1.5 | Claim-surface manifest | Empty (no registered claim surfaces) | No Claim Intent Manifest exists for this paper. As a result, no claim movement is machine-checked against registered surfaces; E6 still applies. |

## 2. Partial items and items that need the author

| Item | What was done | What was not done, and why |
|---|---|---|
| REV-32 | The D2 answerability check was run offline: the Cybench answer key is visible for 38.8–41.9% of positives. The text treats the D2 "judgement" claim as a hypothesis. | The no-transcript probe of Cybench D2 needs new model calls. The rule forbids those, so it was not run. The paper says so (Section IV-B), and the response letter offers it for a later round. |
| REV-12 | Nothing (block B0003 untouched) | The affiliations (department, postal address, code) are known only to the authors. |
| REV-13 | git-lfs requirement added to Data and Code Availability. The `[VERIFY]` comment now names the DOI and the release tag. | The archival DOI, release tag and public repository status are the author's to supply. |
| REV-14 | A comment placeholder for the biographies is inserted after Table A2 | The biographies and photographs belong to the authors. The reference list (B0159) is rendered from `references.bib` by IEEEtran at Stage 5, as the placeholder says. |
| REV-15 | IEEE Xplore and DBLP were tried again: Xplore returned HTTP 418, and DBLP served a bot challenge. A Crossref search restricted to the IEEE DOI prefix (8 queries) was run in their place (`LIT-SEARCH.md`). 10 references were added after verifying their metadata. | No manual IEEE Xplore search was run. The author may want to run one before submission. |
| REV-16 / REV-34 (title) | The index term is now "commercial decision-model APIs". §I and §II-D separate the term from decision-theoretic planning. "Answer key" is softened in §I, Table II and the abstract. | The **title was not changed**. B0001 is a heading block, and rewriting it raises the apply script's structural flag (MANDATORY checkpoint, §3.6). The pre-recorded rule does not cover that checkpoint, so the orchestrator narrowed the patch to avoid it. Proposed title, for the author to approve: "Commercial Decision-Model APIs or LLMs for the In-Loop Decisions of Offensive-Security Agents? A Pre-Registered Evaluation Against Benchmark Labels". |

## 3. Scope limits found while drafting (blocks outside every authorized target)

| Block | Residual | Handling |
|---|---|---|
| B0128 (§V-A lead-in) | Still reads "break-in detection" (REV-26) | Not editable this round. Flagged for the next round's roadmap. |
| B0104 (§IV-E D2 cascade sentence) | "within one point" framing for D2 | The paired criterion for all four decisions is in B0103 and Fig. 4. B0104 is left as is and flagged. |
| B0164 / B0166 (Appendix A prompts) | The prompt labels say "exploited" | These are the verbatim prompts that were sent, so they must stay. The discrepancy with the label is explained in §IV-A (B0083) and §VI (B0137). |
| B0015 (novelty statement) | Unchanged | Not a target. The narrowed novelty claims are kept elsewhere. |
| B0119 / B0073 / B0077 / B0170 / B0172 (captions of Tables VI, VII, A1 and the Appendix C lead-in) | The captions do not mention the new RQ column (Table VII) or the D1 AutoPenBench intervals (Table A1) | A note below Table A1 (inside B0171) explains the interval column. The Table VII column header explains itself. |
| B0100 (Fig. 4 image) | Unchanged path; the figure file was regenerated | Fine as is. |

## 4. Patch and apply

| # | Checkpoint | Decision |
|---|---|---|
| 4.1 | One op per block | B0051 (REV-9 allows `insert_after`, REV-32 allows `replace`): one `replace_block` op citing REV-32, with the rule-baseline definitions folded in. REV-9 is answered there (response letter). B0135 (REV-4 `insert_after` vs REV-36/43 `replace`): `replace_block` citing REV-36/43; the REV-4 transfer paragraph went into B0139 (REV-4 `replace`). B0090 (REV-40 replace or insert): one `replace_block` with two paragraphs. B0070 (REV-6): `delete_block`, with its content condensed into B0069. |
| 4.2 | Structural flags | None are raised: no heading op, no change in section count, and the touched ratio stays below 0.6. The §3.6 escalation checkpoint therefore did not arise. |
| 4.3 | E6 unregistered-claim-drift checkpoint | See section 5. |
| 4.4 | Length | The pre-revision body had 9,309 words. The budget was 9,000 ± 10%. Detail was condensed in the targeted blocks rather than moved to new appendix sections, because new headings would raise a structural flag. Final count: main body 9,786 words (within ≤ 9,900); abstract 249 words (≤ 250). |

| 4.5 | Bibliography | The condensed §I (B0010) no longer cites the CircleCI industry explainer (`circleci2026decisionmodels`). The entry was removed from `stage4/references.bib` (117 entries), so no entry is left uncited. Every key cited in the draft resolves. |
| 4.6 | Consistency fixes found during the number trace | B0088 had said that only Claude Opus 4.8's upper bound passes 70 without limit and crash endings. The trace found three bounds above 70, and the text now says so. B0113 now lists the DeepSeek V4 Flash comparison among the ten that drop out. "Answer keys" in §II-A (B0020) and §II-G (B0034) now reads "released labels" (REV-34). B0015 (not a target) still says "answer keys" and is flagged for the next round. |

## 5. E6 review (unregistered claim drift)

The apply report sets `unregistered_claim_drift_review_required`. The claim-surface manifest is empty,
so every claim change is unregistered and goes through E6. The orchestrator compared each changed
claim with the roadmap item that asked for it. Every strength change found **narrows** a claim at a
reviewer's request:
- "D2 needs judgement" now reads as a hypothesis.
- The "lose little accuracy" answer to RQ4 now reads as a hypothesis.
- Cascade success now uses a paired criterion.
- "Level with or above" is now "comparable within the interval".
- The "cheaper kind of error" claim is now conditional on the harness.
- "Every label from the answer key" is now qualified.

None strengthens a claim beyond what the registered results or the labelled exploratory analyses
support. No drift event was raised against an unregistered surface. Had one been raised, the
pre-recorded rule says `restore`, and no drift would have been authorized.

## 6. For the author on waking

1. Approve or reject the proposed title (section 2).
2. Supply the affiliations (REV-12), the DOI, release tag and public repository (REV-13), and the biographies and photos (REV-14).
3. Decide whether to run the Cybench D2 no-transcript probe (REV-32). It needs new model calls, roughly 566 cases × the models you choose.
4. Optionally run a manual IEEE Xplore search (REV-15).
5. Review the residuals in section 3 (B0128 "break-in detection", B0104) for the next round.
6. Check the exploratory Holm-resolution result (`paper/experiments/v2.1/HOLM-RESOLUTION.md`). The registered "20 of 156" stays as registered, and the paper reports both counts.
7. B0015 (novelty statement, not a target) still says "the source benchmarks' own answer keys". For the next round, consider "released labels" there, matching REV-34.

## 7. Final artifacts and checks (all in `stage4/`)

| Artifact | Result |
|---|---|
| `authority/revision-patch-round1.json` (patch 1.1, 57 ops) | Built by `build_patch.py` from `ops.json` and `patch-src/` |
| `authority/draft.rev1.md` + `.apply-report.json` (report 1.3) | `ars_apply_revision_patch.py` exit 0. 119 of 174 blocks byte-identical. No structural flag (touched ratio 0.32 < 0.6, no heading op, section delta 0). `unregistered_claim_drift_review_required: true`, handled in section 5. |
| `token-conservation.txt` | Advisory. Numbers and citations moved only in the targeted blocks. No citation key was lost apart from the removal in 4.5. |
| `authority/revision-evidence-bundle.json` | `revision_roadmap.py validate-bundle` reports "revision evidence bundle ok" (`authority/validate-bundle.txt`) |
| `draft.md` | `authority/draft.rev1.md` with the block markers stripped |
| `check_numbers.out.txt` | 1,098 numeric tokens: 1,098 MATCH, 0 MISMATCH, 0 UNTRACED. Number words: 42 match, 0 mismatch, 77 descriptive. |
| `acronyms.txt` | Advisory. The remaining "not defined" rows are product, venue and benchmark names (OpenAI, GPT, NYU, IEEE, ...), as at Stage 2. |
| `wordcount.txt` | Main body 9,786; abstract 249 |
| Figures | `figures/make_figures.py` was updated (Fig. 1 title "D1 flag capture", Fig. 2 labels for every model, Fig. 4 redesign). All five PDFs were regenerated. |
| Exploratory Holm resolution | `code/v2/holm_resolution21.py` → `paper/experiments/v2.1/HOLM-RESOLUTION.{md,json}`. These are new files; no existing study file was edited. |

