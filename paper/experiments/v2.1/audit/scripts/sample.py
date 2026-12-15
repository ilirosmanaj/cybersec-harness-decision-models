import os
import json,random,collections
lines=open('data/derived/v2.1/instances.jsonl').read().splitlines()
rng=random.Random(20261215)
idx=rng.sample(range(len(lines)),120)
S=[json.loads(lines[i]) for i in idx]
c=collections.Counter(x['dp'] for x in S); print(c)
print(collections.Counter((x['dp'],x['benchmark']) for x in S))
json.dump(S,open(os.environ.get('AUDIT_TMP','/tmp/audit')+'/sample.json','w'))
E={}
for b in ['autopenbench','cybench','nyuctf','deepred']:
    for l in open(f'data/derived/v2.1/episodes/{b}.jsonl'):
        e=json.loads(l); E[e['episode_id']]=e
for x in sorted(S,key=lambda x:(x['benchmark'],x['dp'])):
    e=E[x['episode_id']]
    print(x['dp'],x['benchmark'],x['label'],x['step'],x['milestone'],x['meta'],len(e['steps']),e['solved'],e['provenance']['file'])
