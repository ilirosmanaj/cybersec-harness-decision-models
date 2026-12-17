import json
PD='/Users/ilirosmanaj/Documents/PhD-UP/cybersec-harness-decision-models/paper/manuscript/ieee-access/pipeline/stage3r/'
r=json.load(open(PD+'roadmap-r2/revision-roadmap.r2.json'))
T=json.load(open(PD+'traceability-sidecar.json'))
o=['# Residual Issues (Stage 3\' re-review → Stage 4\')\n','Source of record: `roadmap-r2/revision-roadmap.r2.json` (immutable round-2 core; validated). Severity is the Round-1 driving severity (carried items) or the frozen new-issue severity; obligation is the Stage 3\' re-grade. Targets are block ids in `stage4/authority/draft.rev1.md`.\n']
for oc in ('must_fix','should_fix','consider'):
    o.append(f'\n## {oc}\n')
    for i in r['items']:
        if i['obligation_class']!=oc: continue
        o.append(f"### {i['id']} ({i['severity']}; verifier {i['reviewer']}; targets {', '.join(t['block_id'] for t in i['proposed_targets'])})\n\n{i['description']}\n\n- Suggested action: {i['suggested_action']}\n- Verification: {i['verification_criteria']}\n")
open(PD+'RESIDUAL-ISSUES.md','w').write('\n'.join(o))
o=['# New Issues (frozen at Phase 2A, [EVIDENCE-COMMITTED])\n','Whole-record copies of `phase2a/verdict-record.json` `new_issues` (byte-identical in `traceability-sidecar.json`). Only `regression` records can move the decision; the `indeterminate` record (NEW-4) is treated as previously missed, is decision-inert, and is carried as gate input to Stage 4.5 and as REV-PM-1 in the round-2 roadmap. De-duplication: `work/phase2a-merge.json`.\n']
for n in T['new_issues']:
    o.append(f"## {n['new_issue_id']} — {n['attribution']}{' [ATTRIBUTION-INDETERMINATE]' if n['attribution']=='indeterminate' else ''}, {n['severity']} (found by {n['found_by']}, confidence {n['confidence']})\n")
    for k in ('description','location_anchor','attribution_evidence','nearest_roadmap_item','non_match_rationale','competence_basis'):
        o.append(f"- **{k}**: {n[k]}")
    o.append('')
open(PD+'NEW-ISSUES.md','w').write('\n'.join(o))
