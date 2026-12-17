"""Assemble the Phase-2A verdict-record artifact from the four routed-seat outputs (mechanical).
Optional: work/phase2a-merge.json {"drop": [provisional ids merged into another seat's record as duplicates]}."""
import json, sys, os
sys.path.insert(0, '/Users/ilirosmanaj/.claude-j/plugins/cache/academic-research-skills/academic-research-skills/3.24.6')
from scripts import check_re_review_synthesis as c
PD = '/Users/ilirosmanaj/Documents/PhD-UP/cybersec-harness-decision-models/paper/manuscript/ieee-access/pipeline'
road = json.load(open(PD + '/stage4/authority/revision-roadmap.json'))
pre = json.load(open(PD + '/stage3r/phase1/precommitment.json'))
merge = json.load(open(PD + '/stage3r/work/phase2a-merge.json')) if os.path.exists(PD + '/stage3r/work/phase2a-merge.json') else {'drop': []}
seats = {s: json.load(open(f'{PD}/stage3r/phase2a/out-{s}.json')) for s in ['EIC', 'R1', 'R2', 'R3']}
by_item = {}; seat_of = {}
dis_map = {}; dissents = []; nis = []; escs = []; prov = {}
for s, d in seats.items():
    for x in d.get('dissents', []):
        nid = f'DIS-{len(dissents) + 1}'; dis_map[x['provisional_id']] = nid
        prec = next(p for p in pre['items'] if p['item_id'] == x['item_id'])
        dissents.append({'dissent_id': nid, 'item_id': x['item_id'], 'criterion_hash': c.canonical_hash(prec),
                         'reason_code': x['reason_code'], 'original_operationalization': x['original_operationalization'],
                         'replacement_operationalization': x['replacement_operationalization'],
                         'evidence': x['evidence'], 'decision_impact_note': x['decision_impact_note']})
for s, d in seats.items():
    for x in d['items']:
        r = {'item_id': x['item_id'], 'verdict': x['verdict']}
        if x['verdict'] == 'CANNOT_VERIFY': r['cannot_verify_reason'] = x['cannot_verify_reason']
        else: r['evidence_anchor'] = x['evidence_anchor']
        r['change_summary'] = x['change_summary']
        if x['verdict'] == 'PARTIALLY_ADDRESSED': r['residual_gap'] = x['residual_gap']
        r['verified_by'] = s
        ac = x['applied_criterion']
        r['applied_criterion'] = 'dissented:' + dis_map[ac.split(':', 1)[1]] if ac.startswith('dissented:') else ac
        assert x['item_id'] not in by_item, x['item_id']
        by_item[x['item_id']] = r
    for x in d.get('new_issues', []):
        if x['provisional_id'] in merge['drop']: continue
        nid = f'NEW-{len(nis) + 1}'; prov[nid] = x['provisional_id']
        nis.append({'new_issue_id': nid, 'description': x['description'], 'location_anchor': x['location_anchor'],
                    'severity': x['severity'], 'found_by': s, 'confidence': int(x['confidence']),
                    'competence_basis': x['competence_basis'], 'attribution': x['attribution'],
                    'attribution_evidence': x['attribution_evidence'], 'nearest_roadmap_item': x['nearest_roadmap_item'],
                    'non_match_rationale': x['non_match_rationale']})
    for x in d.get('escalations', []):
        e = {'exception_id': f'ESC-{len(escs) + 1}', 'escalation_class': x['escalation_class'], 'reason_code': x['reason_code'],
             'evidence_anchor': x['evidence_anchor'], 'why_round1_missed_it': x['why_round1_missed_it'],
             'mechanical_decision_impact': x['mechanical_decision_impact'], 'approval_state': 'pending'}
        escs.append(e)
items = [by_item[it['id']] for it in road['items']]
art = {'contract_version': '1.1', 'round_id': pre['round_id'], 'precommitment_hash': c.canonical_hash(pre),
       'items': items, 'new_issues': nis, 'dissents': dissents, 'escalation_exceptions': escs}
c.validate_verdict_record(art)
json.dump(art, open(PD + '/stage3r/phase2a/verdict-record.json', 'w'), indent=1, ensure_ascii=False)
json.dump(prov, open(PD + '/stage3r/work/new-issue-provisional-map.json', 'w'), indent=1)
from collections import Counter
cls = {it['id']: it['obligation_class'] for it in road['items']}
print('phase2a ok; verdict_record_hash', c.canonical_hash(art))
for oc in ['must_fix', 'should_fix', 'consider']:
    print(oc, dict(Counter(r['verdict'] for r in items if cls[r['item_id']] == oc)))
print('new issues', len(nis), Counter((n['attribution'], n['severity']) for n in nis), 'dissents', len(dissents), 'esc', len(escs))
