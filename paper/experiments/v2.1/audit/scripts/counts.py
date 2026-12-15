import os
import json,sys
from collections import Counter,defaultdict
sys.path.insert(0,'code')
from v2 import instances as I
rows=I.read()
c=Counter((r['dp'],r['benchmark']) for r in rows)
for dp in I.DPS: print(dp,{b:c[(dp,b)] for b in ['autopenbench','cybench','nyuctf','deepred']}, sum(c[(dp,b)] for b in ['autopenbench','cybench','nyuctf','deepred']))
print('total',len(rows))
sp=Counter(r['split'] for r in rows); print(sp)
tasks=defaultdict(set)
for r in rows: tasks[r['split']].add(r['task_id'])
print({k:len(v) for k,v in tasks.items()}, 'overlap', tasks['dev']&tasks['test'])
lab=Counter((r['dp'],r['benchmark'],r['split'],r['label']) for r in rows)
print(I.summary(rows))
# tasks per benchmark per split
tb=Counter((r['benchmark'],r['split']) for r in {(r['benchmark'],r['split'],r['task_id']):r for r in rows}.values())
print(tb)
own=I.read('data/derived/instances-own.jsonl')
print('own',len(own),Counter((r['dp'],r['split'],r['label']) for r in own))
ot=set(r['task_id'] for r in own); 
print('own tasks',len(ot),'in main test',len(ot&tasks['test']),'in main dev',len(ot&tasks['dev']))
print('own split tasks',Counter(r['split'] for r in {r['task_id']:r for r in own}.values()))
