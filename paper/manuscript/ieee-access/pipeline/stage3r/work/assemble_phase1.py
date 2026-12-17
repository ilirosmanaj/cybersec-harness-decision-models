"""Assemble the Phase-1 precommitment artifact from the four routed-seat outputs (dispatching layer, mechanical)."""
import json, hashlib, sys
sys.path.insert(0, '/Users/ilirosmanaj/.claude-j/plugins/cache/academic-research-skills/academic-research-skills/3.24.6')
from scripts import check_re_review_synthesis as c
PD = '/Users/ilirosmanaj/Documents/PhD-UP/cybersec-harness-decision-models/paper/manuscript/ieee-access/pipeline'
road = json.load(open(PD + '/stage4/authority/revision-roadmap.json'))
man = json.load(open(PD + '/stage3r/input-manifest.json'))
outs = {}
for s in ['EIC', 'R1', 'R2', 'R3']:
    for rec in json.load(open(f'{PD}/stage3r/phase1/out-{s}.json'))['items']:
        outs[rec['item_id']] = rec
items = []; ns = []
for it in road['items']:
    if it['obligation_class'] == 'consider':
        continue
    o = outs[it['id']]
    assert o['obligation_class'] == it['obligation_class'], it['id']
    op = {'fully_addressed': o['operationalization']['fully_addressed']}
    if it['obligation_class'] == 'must_fix':
        op['partially_addressed'] = o['operationalization']['partially_addressed']
        op['made_worse_discriminator'] = o['operationalization']['made_worse_discriminator']
    labels, fail = c.normalize_reviewer_labels(it['reviewer'])
    items.append({'item_id': it['id'], 'obligation_class': it['obligation_class'],
                  # letter fields omitted: the checker parses zero letter blocks (template drift, CHECKPOINTS 0.9)
                  'inherited_criterion': {'roadmap_text': it['verification_criteria']},
                  'operationalization': op, 'expected_change_surface': o['expected_change_surface'],
                  'equivalence_policy': 'allowed', 'source_reviewer': it['reviewer'], 'source_reviewer_labels': labels})
n = 0
for s in ['EIC', 'R1', 'R2', 'R3']:
    for x in json.load(open(f'{PD}/stage3r/phase1/out-{s}.json')).get('new_standards', []):
        n += 1
        ns.append({'new_standard_id': f'NS-{n}', 'item_id': x['item_id'], 'standard_text': x['standard_text'],
                   'why_not_in_round1': x['why_not_in_round1'], 'classification': x['classification']})
art = {'contract_version': '1.1', 'round_id': man['round_id'], 'input_manifest_hash': c.canonical_hash(man),
       'items': items, 'new_standards': ns}
c.validate_precommitment(art)
json.dump(art, open(PD + '/stage3r/phase1/precommitment.json', 'w'), indent=1, ensure_ascii=False)
print('phase1 ok', len(items), 'items', len(ns), 'new standards; precommitment_hash', c.canonical_hash(art))
