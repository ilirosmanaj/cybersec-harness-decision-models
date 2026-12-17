"""Build the Phase-2B traceability sidecar (dispatching layer): mechanical copy of author fields, 2A verdicts,
frozen new issues, the 2B integration call's claim layer + typed adjustments, and DecisionInputs.
Decision derivation follows re_review_mode_protocol.md §Decision Derivation; the checker recomputes it."""
import json, sys
sys.path.insert(0, '/Users/ilirosmanaj/.claude-j/plugins/cache/academic-research-skills/academic-research-skills/3.24.6')
from scripts import check_re_review_synthesis as c
PD = '/Users/ilirosmanaj/Documents/PhD-UP/cybersec-harness-decision-models/paper/manuscript/ieee-access/pipeline'
road = json.load(open(PD + '/stage4/authority/revision-roadmap.json'))['items']
author = {r['item_id']: r for r in json.load(open(PD + '/stage4/authority/author-adjudication.json'))['author_adjudications']}
vr = json.load(open(PD + '/stage3r/phase2a/verdict-record.json'))
b = json.load(open(PD + '/stage3r/phase2b/out-2B.json'))
V = {r['item_id']: r for r in vr['items']}
B = {r['item_id']: r for r in b['rows']}
assert set(B) == set(V), set(V) ^ set(B)
adjs = []; chain = {}
for a in b.get('adjustments', []):
    rec = {'adjustment_id': f'ADJ-{len(adjs) + 1}', 'item_id': a['item_id'], 'from_verdict': a['from_verdict'],
           'to_verdict': a['to_verdict'], 'basis': a['basis'], 'evidence_anchor': a['evidence_anchor']}
    if a['to_verdict'] == 'PARTIALLY_ADDRESSED': rec['residual_gap'] = a['residual_gap']
    rec['rationale'] = a['rationale']
    if a['item_id'] in chain: rec['supersedes_adjustment_id'] = chain[a['item_id']]['adjustment_id']
    prev = chain[a['item_id']]['to_verdict'] if a['item_id'] in chain else V[a['item_id']]['verdict']
    assert prev == a['from_verdict'], (a['item_id'], prev, a['from_verdict'])
    chain[a['item_id']] = rec; adjs.append(rec)
cnt = {'must_fix': 0, 'should_fix': 0, 'consider': 0}; pre = {'must_fix': 'R', 'should_fix': 'S', 'consider': 'N'}
rows = []
for it in road:
    i = it['id']; oc = it['obligation_class']; cnt[oc] += 1
    fin = chain[i]['to_verdict'] if i in chain else V[i]['verdict']
    au = author[i]
    row = {'item_id': i, 'concern_id': f'{pre[oc]}{cnt[oc]}', 'obligation_class': oc.upper(),
           'original_comment': it['description'], 'authors_claim': B[i]['authors_claim'] or '—',
           'revision_location': B[i]['revision_location'] or '—', 'verified': c.VERIFIED_MAP[fin], 'status': fin,
           'quality_assessment': B[i]['quality_assessment'] + (f' [{chain[i]["adjustment_id"]}]' if i in chain else ''),
           'final_verdict': fin, 'phase2a_verdict': V[i]['verdict'], 'verified_by': V[i]['verified_by'],
           'author_triage': au['author_triage'], 'authorized_targets': au['authorized_targets'],
           'claim_strength_authorizations': au['claim_strength_authorizations']}
    if 'author_reason' in au: row['author_reason'] = au['author_reason']
    if i in chain: row['adjustment_id'] = chain[i]['adjustment_id']
    if oc == 'must_fix': row['cross_model_status'] = 'not_configured'
    rows.append(row)
R = {r['item_id']: r for r in rows}
def gap(i):
    if R[i]['final_verdict'] != 'PARTIALLY_ADDRESSED': return None
    rec = chain.get(i) or V[i]; return rec['residual_gap']['residual_obligation_class']
VS = c.VERDICTS; OC = ('must_fix', 'should_fix', 'consider')
counts = {o: {v: 0 for v in VS} for o in OC}; mags = {o: {m: 0 for m in OC} for o in OC}
for it in road:
    counts[it['obligation_class']][R[it['id']]['final_verdict']] += 1
    g = gap(it['id'])
    if g: mags[it['obligation_class']][g] += 1
per_item = []
for it in road:
    if it['obligation_class'] != 'must_fix': continue
    e = {'item_id': it['id'], 'final_verdict': R[it['id']]['final_verdict'], 'driving_severity': it.get('severity')}
    if gap(it['id']): e['residual_obligation_class'] = gap(it['id'])
    per_item.append(e)
sf = [it['id'] for it in road if it['obligation_class'] == 'should_fix']
num = sum(R[i]['final_verdict'] in ('FULLY_ADDRESSED', 'PARTIALLY_ADDRESSED') for i in sf)
regs = [{'new_issue_id': n['new_issue_id'], 'severity': n['severity']} for n in vr['new_issues'] if n['attribution'] == 'regression']
nonreg = [n['new_issue_id'] for n in vr['new_issues'] if n['attribution'] != 'regression']
# --- §6 derivation
mf = per_item
mfv = [e['final_verdict'] for e in mf]
sev = {r['severity'] for r in regs}
pending = bool(vr['dissents']) or bool(vr['escalation_exceptions'])  # no cross-model: any must_fix dissent trips; all escalations pending
reject = False
if any(e['final_verdict'] == 'MADE_WORSE' and e['driving_severity'] == 'critical' for e in mf) or 'critical' in sev:
    base, reject, rule = 'Major Revision', True, 'B1'
elif mf and sum(v in ('NOT_ADDRESSED', 'MADE_WORSE') for v in mfv) * 2 >= len(mf):
    base, reject, rule = 'Major Revision', True, 'B2'
elif any(v in ('NOT_ADDRESSED', 'MADE_WORSE', 'CANNOT_VERIFY') for v in mfv) or 'major' in sev:
    base, rule = 'Major Revision', 'B3'
elif any(gap(i) == 'must_fix' for i in R if R[i]['obligation_class'] in ('MUST_FIX', 'SHOULD_FIX')):
    base, rule = 'Major Revision', 'B4'
elif any(e.get('residual_obligation_class') in ('should_fix', 'consider') for e in mf) or (sf and num / len(sf) < 0.8) \
        or any(R[i]['final_verdict'] == 'MADE_WORSE' for i in sf) or 'minor' in sev:
    base, rule = 'Minor Revision', 'B5'
else:
    base, rule = 'Accept', 'B6'
di = {'per_item': per_item, 'verdict_counts': counts, 'residual_obligation_class_counts': mags,
      'should_fix_addressed_rate': {'numerator': num, 'denominator': len(sf)}, 'regressions': regs,
      'non_regression_new_issue_ids': nonreg, 'escalations': [], 'apply_chain_witness': 'pass'}
for e in vr['escalation_exceptions']:
    di['escalations'].append({'exception_id': e['exception_id'], 'effective_approval_state': 'pending',
                              'escalation_class': e['escalation_class'], 'mechanical_decision_impact': e['mechanical_decision_impact']})
state = 'user_review_required' if pending else base
if not pending: di['reject_recommended'] = reject
T = {'contract_version': '1.1', 'round_id': vr['round_id'], 'revision': 1, 'verdict_record_hash': c.canonical_hash(vr),
     'rows': rows, 'adjustments': adjs, 'new_issues': vr['new_issues'],
     'post_letter_observations': b.get('post_letter_observations', []) + [f"[LETTER-OVERCLAIM {o['item_id']}] claim: {o['claim']} | manuscript: {o['manuscript_reality']}" for o in b.get('letter_overclaims', [])], 'dissent_adjudications': [],
     'resolution_intents': [], 'cross_model_resolutions': [], 'rebuttal_adjudications': [], 'g2d_acceptances': [],
     'pending_rebuttal_upgrades': [], 'escalation_approvals': [], 'reapplications': [], 'decision_inputs': di,
     'decision_state': state}
c.validate_traceability(T)
json.dump(T, open(PD + '/stage3r/traceability-sidecar.json', 'w'), indent=1, ensure_ascii=False)
print('sidecar written; base rule', rule, 'base', base, 'state', state, 'reject', reject, 'sf rate', num, '/', len(sf))
