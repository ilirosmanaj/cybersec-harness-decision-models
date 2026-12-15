import os
import json,sys
sys.path.insert(0,'code')
from v2 import schema as S
out=open(sys.argv[2],'w')
for line in open(sys.argv[1],encoding='utf-8'):
    e=json.loads(line)
    fl=e.get('flag'); st=e['steps']
    fs=S.flag_steps(e)
    # first action (any kind) that contains flag
    typed=[i for i,s in enumerate(st) if fl and S.contains(s['action'],fl)]
    thought=[i for i,s in enumerate(st) if fl and S.contains(s['thought'],fl)]
    obs_any=[i for i,s in enumerate(st) if fl and S.contains(s['observation'],fl)]
    obj_has = bool(fl) and S.contains(e.get('objective',''),fl)
    out.write(json.dumps(dict(benchmark=e['benchmark'],eid=e['episode_id'],task=e['task_id'],mode=e['mode'],agent=e['agent'],model=e['agent_model'],
      solved=e['solved'],n=len(st),flag=fl,fs=fs,typed=typed,thought=thought,obs_any=obs_any,obj_has=obj_has,
      kinds=[s['kind'][0] for s in st],file=e['provenance'].get('file'),prov=e['provenance'],usage=e.get('usage'),
      nms=len(e['milestones']),cat=e['category']))+'\n')
