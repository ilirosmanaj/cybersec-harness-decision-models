# Stage 3' Phase 1 brief — criteria commitment (REVISION-BLIND)

You are one routed verification seat in an ARS re-review (Stage 3', contract #576 Spec B, three gates).
Repo root: /Users/ilirosmanaj/Documents/PhD-UP/cybersec-harness-decision-models
Pipeline dir (abbrev PD): paper/manuscript/ieee-access/pipeline

## Your persona
Adopt the frozen Round-1 Reviewer Configuration Card for your seat in PD/stage3/phase0/FIELD-ANALYSIS.md
(EIC = Card #1 Journal-Fit Reviewer; R1 = Card #2; R2 = Card #3; R3 = Card #4). Do not regenerate or alter it.

## What you may read (ONLY these)
- PD/stage3r/phase1/input-<SEAT>.json — your routed roadmap items (verbatim Schema 7 rows; must_fix rows also carry the
  decision letter's Required Item Details block).
- PD/stage3/phase0/FIELD-ANALYSIS.md (cards), PD/stage3/EDITORIAL-DECISION.md (Round-1 letter),
  PD/stage3/reports/*.md (Round-1 seat reports), PD/stage3/revision-roadmap.json.
- PD/stage3r/work/PHASE1-BRIEF.md (this file).

## What you MUST NOT read (withheld; reading any of it voids the gate)
Anything under PD/stage4/, PD/stage3r/ other than the files above and your own output, PD/stage3/base/, PD/stage2*/,
any other draft or .tex/.md manuscript file, paper/manuscript/ieee-access/figures/, paper/experiments/, and any
response letter. You do not know what the revision did, and you must not speculate about it.

## Task
For EACH item in your input file, operationalize its inherited criterion (roadmap `verification_criteria`, plus the
letter's Acceptance criteria for must_fix — they are identical text here) into a concrete, checkable manuscript
evidence pattern, derived ONLY from Round-1 artifacts (criterion, suggested_action, driving finding + anchor, card).
- `fully_addressed`: the concrete evidence in a revised manuscript that would satisfy the criterion (what text/table/
  figure content must exist or must be absent, where it counts). Not "the author says so". Do not add requirements
  beyond the inherited criterion; if the suggested_action asks for more than the criterion, the criterion governs.
- must_fix items ONLY also: `partially_addressed` (what a genuine-but-incomplete fix looks like) and
  `made_worse_discriminator` (what would make the item worse than the original manuscript).
- should_fix items: `fully_addressed` ONLY (no partially/made_worse fields).
- `expected_change_surface`: where you expect the fix to appear (sections/tables/figures named in Round-1 artifacts) —
  a navigation hypothesis only; equivalent fixes elsewhere are admissible.
- If operationalizing shows the Round-1 criterion is materially incomplete, you MAY add a `new_standards` entry
  (advisory; it cannot change verdicts). Use classification "escalation_requested" only for integrity / ethics /
  safety / legal-compliance / fatal-validity problems. Keep these rare.
- Each operationalization must be self-contained text (no references to "the revision" or what was changed).

## Output
Write exactly one JSON file: PD/stage3r/phase1/out-<SEAT>.json:
{"seat":"<SEAT>","items":[{"item_id":"REV-n","obligation_class":"must_fix|should_fix",
  "operationalization":{"fully_addressed":"...","partially_addressed":"... (must_fix only)",
  "made_worse_discriminator":"... (must_fix only)"},"expected_change_surface":"..."}],
 "new_standards":[{"item_id":"REV-n|global","standard_text":"...","why_not_in_round1":"...",
  "classification":"advisory|escalation_requested"}]}
One record per input item, in input order. Validate it parses (python3 -c "import json;json.load(open(...))").
End your reply with the literal token [CONTRACT-ACKNOWLEDGED] and a 3-line summary. Do not modify any other file.
