import json
PD = '/Users/ilirosmanaj/Documents/PhD-UP/cybersec-harness-decision-models/paper/manuscript/ieee-access/pipeline'
road = json.load(open(PD + '/stage4/authority/revision-roadmap.json'))
pre = {r['item_id']: r for r in json.load(open(PD + '/stage3r/phase1/precommitment.json'))['items']}
route = json.load(open(PD + '/stage3r/work/routing.json'))
for seat in ['EIC', 'R1', 'R2', 'R3']:
    items = []
    for it in road['items']:
        if route[it['id']] != seat:
            continue
        d = {'roadmap_item': it}
        if it['id'] in pre:
            d['phase1_output'] = '<phase1_output>' + json.dumps(pre[it['id']], ensure_ascii=False) + '</phase1_output>'
        else:
            d['phase1_output'] = None
            d['note'] = 'consider item: no Phase-1 record; judge against verification_criteria; applied_criterion not_precommitted'
        items.append(d)
    json.dump({'seat': seat, 'items': items}, open(f'{PD}/stage3r/phase2a/input-{seat}.json', 'w'), indent=1, ensure_ascii=False)
    print(seat, [x['roadmap_item']['id'] for x in items])
