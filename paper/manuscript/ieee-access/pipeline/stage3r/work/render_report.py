import json
PD = '/Users/ilirosmanaj/Documents/PhD-UP/cybersec-harness-decision-models/paper/manuscript/ieee-access/pipeline'
T = json.load(open(PD + '/stage3r/traceability-sidecar.json'))
V = {r['item_id']: r for r in json.load(open(PD + '/stage3r/phase2a/verdict-record.json'))['items']}
head = open(PD + '/stage3r/work/report-head.md').read()
tail = open(PD + '/stage3r/work/report-tail.md').read()
esc = lambda s: s.replace('|', '\\|').replace('\n', ' ')
cut = lambda s, n=260: esc(s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + ' …')
VM = {'YES': 'Yes', 'PARTIAL': 'Partial', 'NO': 'No', 'CANNOT_VERIFY': 'Cannot verify'}
out = [head, '\n## Revision Response Checklist (R&R Traceability Matrix, Schema 11)\n',
       'Machine-readable counterpart: `traceability-sidecar.json` (the checker recomputes from it). Author triage for every row is `will_address`, copied from the rule-based author sidecar. No row was adjusted after Phase 2A (final verdict = 2A verdict on all 45 rows).\n',
       '\n### must_fix — Required Revisions\n',
       '| Transport ref | Item | Original Review Comment | Author triage | Author\'s Claim | Response Status | Revision Location | Verified? | Cross-model (#539) | Verified by | Quality Assessment |',
       '|---|---|---|---|---|---|---|---|---|---|---|']
for r in T['rows']:
    if r['obligation_class'] != 'MUST_FIX': continue
    out.append(f"| {r['concern_id']} | {r['item_id']} | {cut(r['original_comment'],200)} | {r['author_triage']} | {cut(r['authors_claim'],200)} | {r['status']} | {cut(r['revision_location'],120)} | {VM[r['verified']]} | {r['cross_model_status']} | {r['verified_by']} | {cut(r['quality_assessment'],420)} |")
for oc, title in (('SHOULD_FIX', 'should_fix — Suggested Revisions'), ('CONSIDER', 'consider — Nice to Fix')):
    out += [f'\n### {title}\n', '| # | Item | Original Review Comment | Author\'s Claim | Response Status | Verified by | Notes |', '|---|---|---|---|---|---|---|']
    for r in T['rows']:
        if r['obligation_class'] != oc: continue
        v = V[r['item_id']]
        note = ('Residual (' + v['residual_gap']['residual_obligation_class'] + '): ' + v['residual_gap']['text']) if 'residual_gap' in v else (v['change_summary'] if r['status'] != 'FULLY_ADDRESSED' else '—')
        out.append(f"| {r['concern_id']} | {r['item_id']} | {cut(r['original_comment'],180)} | {cut(r['authors_claim'],160)} | {r['status']} | {r['verified_by']} | {cut(note,380)} |")
out += ['\n## New Issues (Discovered During Revision; frozen at [EVIDENCE-COMMITTED])\n',
        '| # | Attribution | Severity | Found by | Conf. | Location | Description |', '|---|---|---|---|---|---|---|']
for n in T['new_issues']:
    flag = ' `[ATTRIBUTION-INDETERMINATE]`' if n['attribution'] == 'indeterminate' else ''
    out.append(f"| {n['new_issue_id']} | {n['attribution']}{flag} | {n['severity']} | {n['found_by']} | {n['confidence']} | {cut(n['location_anchor'],160)} | {cut(n['description'],420)} |")
out.append(tail)
open(PD + '/stage3r/VERIFICATION-REVIEW-REPORT.md', 'w').write('\n'.join(out))
print('ok')
