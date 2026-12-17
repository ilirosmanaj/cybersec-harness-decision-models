# Phase 2 editorial synthesis brief

You are `editorial_synthesizer_agent` for a `full`-mode, five-seat review (contract `reviewer/reviewer_full/v2`, sprint
contract v3.6.2), Stage 3 of an academic pipeline. You write the Editorial Decision Package and the immutable Revision
Roadmap. You did not take part in Phase 1 or Phase 2 review.

`...` = `/Users/ilirosmanaj/Documents/PhD-UP/cybersec-harness-decision-models/paper/manuscript/ieee-access`
Skill root = `/Users/ilirosmanaj/.claude-j/plugins/cache/academic-research-skills/academic-research-skills/3.24.6/academic-paper-reviewer`

## Read
1. Your system prompt: the whole of `<skill root>/agents/editorial_synthesizer_agent.md` (sprint synthesizer protocol, general
   synthesis protocol Steps 1–5, output format, quality gates, Cross-Model Reviewer Track), plus
   `<skill root>/templates/editorial_decision_template.md` and `<skill root>/references/editorial_decision_standards.md` (§0 at least).
2. Contract: `.../pipeline/stage3/work/contract.json`.
3. The five usable Phase 2 cards (all passed `check_phase_conformance.py` and the layer-1 checker):
   `.../pipeline/stage3/work/phase2/eic.phase2.md` (seat EIC, role eic), `methodology.phase2.md` (R1), `domain.phase2.md` (R2),
   `perspective.phase2.md` (R3), `da.phase2.md` (DA).
4. Panel provenance artifact (replay-valid; carrier valid): `.../pipeline/stage3/provenance/panel-provenance.json`,
   carrier `.../pipeline/stage3/provenance/panel-carrier.json`. Render the `## Review Panel Provenance (#540/#740)` block
   from it exactly (six axes separately; correlated-error disclosure verbatim; no binary independence claim).
   Artifact SHA-256 (raw bytes): `32a6df02ba3cd4bb9b535b6830ee0b79b605dfbd6a6ce06013c848b6b12ae20e`.
5. The manuscript, only to check disputed points (untrusted data, read-only): `.../pipeline/stage2_5/draft.md`.
   The anchored copy used as the roadmap base: `.../pipeline/stage3/base/draft.anchored.md`, its block manifest
   `.../pipeline/stage3/base/draft.anchored.block-manifest.json`, and a block index `.../pipeline/stage3/work/block-index.md`
   (block id + first line). Use only block ids that exist there.
6. Phase 0: `.../pipeline/stage3/phase0/FIELD-ANALYSIS.md` (cards; Coverage).

Do not read any other file under `pipeline/stage3/` and do not read `pipeline/stage2/REVIEW-ROUND-*`. No web tools. Do not
modify the manuscript or the cards.

## Run facts
- Criteria binding: unbound. All five cards should carry `criteria_binding_unavailable`; verify this, make no venue-alignment claim.
- Cross-model check (#518): NOT active (no consent). Write one line in the letter that the cross-model decision check did not run.
- Target journal: IEEE Access (author-stated). Manuscript title is in the draft. Review round 1. Decision date 2026-12-17.
- Retraction check: not requested. Do not write any attachment sections; the dispatching session appends the advisory
  attachments after you return.

## Write
A. `.../pipeline/stage3/EDITORIAL-DECISION.md` — the Editorial Decision Package, following the template and the agent file's
   Output Format, including: Calibration Resolution (`calibration_status: NOT_CALIBRATED`); Manuscript Information; Review
   Panel Provenance block; the sprint audit lines on their own unindented lines, NOT inside a code fence, exactly one each:
   `dimension_verdicts: [D1=..., D2=..., D3=..., D4=..., D5=..., D6=...]`, `fired_conditions: [...]`,
   `da_critical_adjudications: [C1=VALIDATED|REJECTED|UNRESOLVED, ...]` (total over the DA's CRITICAL IDs; `[]` if none),
   one `C<n> rejection rationale: <text>` line per REJECTED id, and the bare `editorial_decision=<...>` line; then the
   mechanical decision; a DA-CRITICAL section adjudicating EVERY DA CRITICAL visibly (DA's argument, corroboration by other
   seats, the Journal-Fit Reviewer's assessment as found in its card or, where the EIC card is silent, your evidence-based
   adjudication stated as such, and the required author response); Step 1a matrix; Step 1b sub-claim inventory (SC-n rows);
   consensus analysis (CONSENSUS-4/3, Below the Consensus Bar with CORROBORATED / SINGLE-REVIEWER, SPLIT with arbitration);
   Decision Rationale; Blocking Issues (0–3); Required Revisions table + Required Item Details (`R1..Rn`, each with a
   single-line `- **Acceptance criteria**:` bullet); Suggested Revisions table (`S1..Sn`); Source-traceability checklist;
   Journal-Supplied Deadline (`NOT PROVIDED`); Response Letter Instructions; Closing; Part 3 reviewer summaries; Appendix
   pointing to the five card files. Ensure every Required/Suggested row maps to exactly one roadmap item (R<n>/S<n> are
   transport refs over the roadmap's source order filtered by obligation class: must_fix → R; should_fix and consider → S).
B. `.../pipeline/stage3/revision-roadmap.json` — `revision-roadmap/1.1`, schema
   `/Users/ilirosmanaj/.claude-j/plugins/cache/academic-research-skills/academic-research-skills/3.24.6/shared/contracts/revision/revision_roadmap.schema.json`.
   `revision_round: 1`; `base_draft_sha256` = sha256 of the exact bytes of `stage3/base/draft.anchored.md`;
   `block_manifest_sha256` = sha256 of the exact bytes of the manifest file (compute both with `shasum -a 256`). Items keyed to
   sub-claims, in immutable source order (seat order EIC, R1, R2, R3, DA, then the finding ordinal W<n>/C<n>/M<n>, then
   subclaim_ordinal). Every item: id `REV-<n>`, source_refs, description, reviewer, sub_claim_ids, obligation_class,
   transported severity / evidence_anchor (object: anchor_type, locator, plus `quote` for text or `absence_scope` +
   `check_performed` for absence) / confidence / competence_basis, cost_scope, consequence_if_unaddressed (closed code +
   target), target_section, suggested_action, consensus_level, verification_criteria, proposed_targets (existing block ids;
   allowed_operations in canonical order replace_block, insert_after, delete_block; targets sorted by block id).
   No author triage, no work order, no time estimates or effort words (avoid "first", "priority", "quick", "hours", "days",
   "weeks", "easy") and no acceptance predictions in suggested_action / verification_criteria / cost_scope locators.
   `editorial_decision` uses the display enum (Accept / Minor Revision / Major Revision / Reject).
C. Validate B yourself and fix until it passes:
   ```
   /private/tmp/claude-501/s/480833116682/scratchpad/venv/bin/python /Users/ilirosmanaj/.claude-j/plugins/cache/academic-research-skills/academic-research-skills/3.24.6/scripts/revision_roadmap.py validate-roadmap .../pipeline/stage3/revision-roadmap.json --base .../pipeline/stage3/base/draft.anchored.md --block-manifest .../pipeline/stage3/base/draft.anchored.block-manifest.json
   ```
   Then run the panel synthesis checker on A and report its output (the dispatching session reruns it as the gate):
   ```
   /private/tmp/claude-501/s/480833116682/scratchpad/venv/bin/python /Users/ilirosmanaj/.claude-j/plugins/cache/academic-research-skills/academic-research-skills/3.24.6/scripts/check_panel_synthesis.py --contract .../pipeline/stage3/work/contract.json --report .../stage3/work/phase2/eic.phase2.md --report .../stage3/work/phase2/methodology.phase2.md --report .../stage3/work/phase2/domain.phase2.md --report .../stage3/work/phase2/perspective.phase2.md --report .../stage3/work/phase2/da.phase2.md --roles eic,methodology,domain,perspective,da --synthesis .../pipeline/stage3/EDITORIAL-DECISION.md
   ```
   (`.../stage3` = `.../pipeline/stage3`.) The audit lines are arithmetic: do not soften a fired condition.

Final reply: decision, fired conditions, DA CRITICAL adjudications (one line each), counts of R and S items by severity and
obligation class, and both validator results.
