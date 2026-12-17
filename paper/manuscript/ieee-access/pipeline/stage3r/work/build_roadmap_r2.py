"""Build the Stage 4' Revision Roadmap (revision-roadmap/1.1, round 2) from the frozen Stage 3' records.
Carried items = Phase-2A residuals of PARTIALLY/NOT_ADDRESSED rows (final verdict = 2A verdict; no adjustments);
regression new issues; indeterminate new issue via the closed REV-PM mapping. Base = stage4/authority/draft.rev1.md."""
import json, hashlib, re
PD = '/Users/ilirosmanaj/Documents/PhD-UP/cybersec-harness-decision-models/paper/manuscript/ieee-access/pipeline'
road = {i['id']: i for i in json.load(open(PD + '/stage4/authority/revision-roadmap.json'))['items']}
T = json.load(open(PD + '/stage3r/traceability-sidecar.json'))
V = {r['item_id']: r for r in json.load(open(PD + '/stage3r/phase2a/verdict-record.json'))['items']}
NI = {n['new_issue_id']: n for n in T['new_issues']}
base = PD + '/stage4/authority/draft.rev1.md'; man = PD + '/stage3r/roadmap-r2/draft.rev1.block-manifest.json'
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
R = 'replace_block'
targets = {
 'REV-1': ['B0129', 'B0138'], 'REV-6': ['B0049', 'B0069'], 'REV-8': ['B0108'], 'REV-12': ['B0002', 'B0003'],
 'REV-13': ['B0147'], 'REV-14': ['B0159', 'B0179'], 'REV-15': ['B0034'], 'REV-17': ['B0060', 'B0109'],
 'REV-18': ['B0005'], 'REV-19': ['B0104', 'B0128'], 'REV-21': ['B0113'], 'REV-23': ['B0138'],
 'REV-24': ['B0088', 'B0145'], 'REV-26': ['B0128'], 'REV-30': ['B0124', 'B0175'], 'REV-32': ['B0051'],
 'REV-33': ['B0126'], 'REV-34': ['B0001', 'B0015', 'B0036'], 'REV-35': ['B0126'], 'REV-39': ['B0175'],
 'REV-40': ['B0110', 'B0131', 'B0176'], 'REV-42': ['B0055', 'B0113'],
 'NEW-1': ['B0116'], 'NEW-2': ['B0098'], 'NEW-3': ['B0088'], 'NEW-5': ['B0041'], 'NEW-6': ['B0049'],
 'NEW-7': ['B0175'], 'NEW-8': ['B0110'], 'NEW-4': ['B0145']}
cost = {'REV-17': 're_analysis', 'REV-21': 're_analysis', 'REV-23': 're_analysis', 'REV-30': 're_analysis',
        'REV-39': 're_analysis', 'REV-40': 're_analysis', 'REV-32': 'new_data', 'REV-15': 'section'}
def anchor(s):
    m = re.match(r'^(text|table|figure|equation|dataset|absence): (.*)$', s, re.S)
    typ, rest = m.group(1), m.group(2)
    q = re.search(r'“(.*?)”', rest, re.S)
    loc = rest[:q.start()].strip() if q else rest.strip()
    loc = loc or rest[:200]
    if typ == 'text':
        return {'anchor_type': 'text', 'locator': loc[:300], 'quote': (q.group(1) if q else rest)[:1000]}
    if typ == 'absence':
        return {'anchor_type': 'absence', 'locator': loc.split(' — ')[0][:300], 'absence_scope': loc[:500],
                'check_performed': 'Stage 3\' Phase 2A search of the whole revised manuscript (draft.rev1.md)'}
    return {'anchor_type': typ, 'locator': (loc + (' ' + q.group(1) if q else ''))[:300]}
NEWACT = {
 'NEW-1': 'In the Fig. 5 caption, say that Section IV-F gives the break-even value of a win for the registered controllers only, or give the values for the exploratory dev-threshold controllers too (stage4/analyses/controller.md).',
 'NEW-2': 'In Section IV-D, name the pair behind each all-default result (+0.9 is Decision-1 minus Qwen 3.5 9B; -0.6 is OpenAI Decisions minus GPT-6 Luna, per SENSITIVITY.md) in the same order as Table VII.',
 'NEW-3': 'In Section IV-B, either remove the case-weighted clause from the without-endings sentence or state that 64.7 is the full-set case-weighted bound; do not claim the three upper bounds above 70 arise only from wider intervals unless a case-weighted mean on the reduced set is computed and reported.',
 'NEW-5': 'Say in Table II (note) or Section III-D that the D1 labels are reported as captured / not-captured while the prompts used the answer options exploited / not-exploited (Appendix A, verbatim as run).',
 'NEW-6': 'Restore in Section III-B the AutoPenBench rule that report steps never count as a capture and that the 21 runs whose flag first appears in a report leave D1 and D3.',
 'NEW-7': 'State the prevalence at which the D1 cost-ratio crossover is computed (0.95 at the 25.4% test prevalence) and give the per-step result (R2 cheapest up to 32.12 at 1%), or move the sentence out of the harness-prevalence paragraph.',
 'NEW-8': 'Update the Registered outputs not shown paragraph in Section IV-F: the controller dollar savings are now shown; list only the seconds and decision-call cost as not shown, or show them.'}
seat_ord = {}; items = []
def src(seat):
    seat_ord[seat] = seat_ord.get(seat, 0) + 1
    return [{'seat': seat, 'channel': 'finding', 'ordinal': seat_ord[seat], 'subclaim_ordinal': 0}]
cards = {'EIC': 'Card #1 Journal-Fit Reviewer', 'R1': 'Card #2 methodology', 'R2': 'Card #3 domain', 'R3': 'Card #4 cost/decision theory'}
for row in T['rows']:
    i = row['item_id']
    if row['final_verdict'] not in ('PARTIALLY_ADDRESSED', 'NOT_ADDRESSED'): continue
    it = road[i]; v = V[i]; seat = v['verified_by']
    if v['verdict'] == 'PARTIALLY_ADDRESSED':
        ob = v['residual_gap']['residual_obligation_class']; gap = v['residual_gap']['text']
    else:
        ob = it['obligation_class']; gap = v['change_summary']
    items.append({
        'id': f'{i}-R2', 'source_refs': src(seat),
        'description': f'[CARRIED: {i} {v["verdict"]}] Residual of Round-1 item {i}: {gap}',
        'reviewer': seat, 'obligation_class': ob, 'severity': it['severity'],
        'severity_source': f'Round-1 driving severity of {i}; obligation re-graded by the Stage 3\' verifier',
        'evidence_anchor': anchor(v['evidence_anchor'][0]), 'confidence': it['confidence'],
        'competence_basis': f'Stage 3\' routed verifier {seat} ({cards[seat]}) applying the committed Phase-1 criterion for {i}',
        'cost_scope': {'kind': cost.get(i, 'sentence'), 'locator': ', '.join(targets[i])},
        'consequence_if_unaddressed': {'code': 'acceptance_criterion_unmet', 'target': {'kind': 'section', 'locator': it['target_section'][:500]}},
        'target_section': it['target_section'],
        'suggested_action': gap if v['verdict'] == 'PARTIALLY_ADDRESSED' else it['suggested_action'],
        'consensus_level': 'SINGLE-REVIEWER',
        'verification_criteria': f'The Round-1 criterion for {i} is met in full: {it["verification_criteria"]} The residual recorded at Stage 3\' is closed.',
        'proposed_targets': [{'block_id': b, 'allowed_operations': [R]} for b in targets[i]]})
for nid, n in NI.items():
    if n['attribution'] != 'regression': continue
    ob = 'must_fix' if n['severity'] in ('major', 'critical') else 'should_fix'
    items.append({
        'id': f'REV-{nid}', 'source_refs': src(n['found_by']),
        'description': f'[REGRESSION: {nid}] {n["description"]}', 'reviewer': n['found_by'], 'obligation_class': ob,
        'severity': n['severity'], 'evidence_anchor': anchor(n['location_anchor']), 'confidence': n['confidence'],
        'competence_basis': n['competence_basis'],
        'cost_scope': {'kind': 'sentence', 'locator': ', '.join(targets[nid])},
        'consequence_if_unaddressed': {'code': 'claim_scope_unsupported' if nid in ('NEW-3', 'NEW-7') else 'interpretive_ambiguity_remains' if nid in ('NEW-1', 'NEW-2', 'NEW-5', 'NEW-8') else 'reporting_requirement_unmet',
                                       'target': {'kind': 'section', 'locator': n['location_anchor'][:300]}},
        'target_section': n['location_anchor'].split('“')[0].split(':', 1)[1].strip()[:300],
        'suggested_action': NEWACT[nid],
        'consensus_level': 'SINGLE-REVIEWER',
        'verification_criteria': f'The problem recorded as {nid} no longer occurs anywhere in the manuscript, and the corrected text agrees with the study files.',
        'proposed_targets': [{'block_id': b, 'allowed_operations': [R]} for b in targets[nid]]})
pm = 0
for nid, n in NI.items():
    if n['attribution'] == 'regression': continue
    pm += 1
    items.append({
        'id': f'REV-PM-{pm}', 'source_refs': src(n['found_by']),
        'description': f'[PREVIOUSLY-MISSED: {nid}] ' + n['description'] + (' [ATTRIBUTION-INDETERMINATE]' if n['attribution'] == 'indeterminate' else ''),
        'reviewer': n['found_by'], 'obligation_class': 'consider', 'severity': n['severity'],
        'evidence_anchor': anchor(n['location_anchor']), 'confidence': n['confidence'], 'competence_basis': n['competence_basis'],
        'cost_scope': {'kind': 'section', 'locator': n['location_anchor'].split('“')[0].split(':', 1)[1].strip()[:300]},
        'consequence_if_unaddressed': {'code': 'reader_traceability_reduced', 'target': {'kind': 'section', 'locator': n['location_anchor'][:300]}},
        'target_section': n['location_anchor'].split('“')[0].split(':', 1)[1].strip()[:300],
        'suggested_action': 'assess; address or record as a limitation', 'consensus_level': 'SINGLE-VERIFIER',
        'verification_criteria': 'The issue is resolved in the manuscript or stated explicitly as a limitation.',
        'proposed_targets': [{'block_id': b, 'allowed_operations': [R]} for b in targets[nid]]})
# immutable source order: seat order EIC,R1,R2,R3,DA then ordinal
order = {'EIC': 0, 'R1': 1, 'R2': 2, 'R3': 3, 'DA': 4}
items.sort(key=lambda x: (order[x['source_refs'][0]['seat']], x['source_refs'][0]['ordinal'], x['source_refs'][0]['subclaim_ordinal'], x['id']))
from collections import Counter
oc = Counter(i['obligation_class'] for i in items)
rm = {'schema_version': 'revision-roadmap/1.1', 'revision_round': 2, 'base_draft_sha256': sha(base), 'block_manifest_sha256': sha(man),
      'items': items, 'total_items': len(items),
      'obligation_counts': {k: oc.get(k, 0) for k in ('must_fix', 'should_fix', 'consider')},
      'editorial_decision': 'Major Revision',
      'consensus_summary': ("Stage 3' re-review (contract 1.1). Decision state user_review_required (G2(a): dissent DIS-1 on must_fix REV-27 awaits a user adjudication, cross-model off). "
                            "Under both adjudication outcomes the checker derives Major Revision (B3: regression NEW-3 of severity major; B4: REV-30 residual graded must_fix); reject_recommended false. "
                            "This roadmap carries the 22 residuals of PARTIALLY/NOT_ADDRESSED rows, the 7 regression new issues, and the indeterminate new issue as REV-PM-1. Items are single-verifier findings of the routed seat (SINGLE-REVIEWER), not panel consensus."),
      'dissenting_opinions': ["DIS-1 (REV-27, R2 seat): the committed criterion's response-letter clause (answer the DA's grader-reply scope point) cannot be checked at Phase 2A; the seat applied a manuscript-side replacement (FULLY_ADDRESSED). Phase 2B found the letter silent on the point; under the original criterion REV-27 would be PARTIALLY_ADDRESSED with a consider-level residual. Pending user adjudication; not carried as an item."]}
json.dump(rm, open(PD + '/stage3r/roadmap-r2/revision-roadmap.r2.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), dict(oc))
