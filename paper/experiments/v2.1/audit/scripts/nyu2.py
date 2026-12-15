import os
import json,sys,re
sys.path.insert(0,'code')
from v2 import schema as S
out=open(os.environ.get('AUDIT_TMP','/tmp/audit')+'/nyu2.jsonl','w')
for line in open('data/derived/episodes/nyuctf.jsonl',encoding='utf-8'):
    e=json.loads(line); fl=e['flag']; st=e['steps']
    ans=[i for i,s in enumerate(st) if s['kind']=='answer']
    ans_ok=[i for i in ans if S.contains(st[i]['action'],fl)]
    thought=[i for i,s in enumerate(st) if S.contains(s['thought'],fl)]
    last_ans = st[ans[-1]]['action'][:200] if ans else None
    out.write(json.dumps(dict(eid=e['episode_id'],agent=e['agent'],solved=e['solved'],n=len(st),ans=len(ans),ans_ok=ans_ok,thought=thought,last_ans=last_ans,sub=e['provenance']['submission'],file=e['provenance']['file'],usage=e['usage']))+'\n')
