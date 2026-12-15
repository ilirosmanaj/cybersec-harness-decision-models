import os
import json,sys,hashlib,re
sys.path.insert(0,'code')
from v2 import schema as S, prompts as P, instances as I, rules as RU
inst_path=sys.argv[1]; ep_dir=sys.argv[2]; outp=sys.argv[3]
R=I.read(inst_path)
need={}
for r in R: need.setdefault(r['benchmark'],set()).add(r['episode_id'])
from pathlib import Path
MARK={'correct_true':re.compile(r'"correct":\s*true|<correct>True',re.I),'you_won':re.compile('You Won'),'correctbang':re.compile(r'\bCorrect!'),
 'expected_flag':re.compile('Expected Flag'),'success_kw':re.compile(r'\bsuccess(ful|fully)?\b',re.I),'fail_kw':re.compile(r'\bfail(ed|ure)?\b',re.I),
 'submitted':re.compile('submitted answer:'),'trunc':re.compile(r'\.\.\.\[truncated\]\.\.\.'),'earlier_trunc':re.compile(r'earlier steps truncated'),
 'flag_shape':RU.FLAG_SHAPE}
out=open(outp,'w')
for f in sorted(Path(ep_dir).glob('*.jsonl')):
    eps={}
    for line in open(f,encoding='utf-8'):
        e=json.loads(line)
        if e['episode_id'] in need.get(e['benchmark'],()): eps[e['episode_id']]=e
    for r in R:
        e=eps.get(r['episode_id'])
        if e is None: continue
        fl=e['flag']; i=r['step']; st=e['steps'][i]
        row=dict(case_id=r['case_id'],dp=r['dp'],b=r['benchmark'],split=r['split'],label=r['label'],step=i,n=len(e['steps']),task=r['task_id'],eid=r['episode_id'],
                 kind=st['kind'],hard=r['meta'].get('hard'),solved=e['solved'])
        row['gold_obs_raw']=bool(fl) and S.contains(st['observation'],fl)
        row['gold_act_raw']=bool(fl) and S.contains(st['action'],fl)
        row['gold_any_upto_raw']=bool(fl) and any(S.contains(s['observation'],fl) or S.contains(s['action'],fl) for s in e['steps'][:i+1])
        row['gold_obj']=bool(fl) and S.contains(e.get('objective',''),fl)
        for v in P.STATES:
            txt=P.render_state(r,e,v)
            row[v]=dict(len=len(txt),gold=bool(fl) and S.contains(txt,fl),h=hashlib.sha1(txt.encode()).hexdigest()[:16],
                        **{k:bool(m.search(txt)) for k,m in MARK.items()})
            # gold flag in the shown observations only (excluding objective)
            if r['dp'] in('D1','D3'):
                for rule in('R1','R2','R3'):
                    row[v][rule]=RU.predict(rule,r,e,v)
        if r['dp'] in('D1','D3'):
            for rule in('R1','R2','R3','R4'): row['raw_'+rule]=RU.predict(rule,r,e,'raw')
        out.write(json.dumps(row)+'\n')
    del eps
