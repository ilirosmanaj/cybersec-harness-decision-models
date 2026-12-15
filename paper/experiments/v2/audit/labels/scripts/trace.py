import os
"""Sample ~30 test instances per DP (seed 20261215) and trace each label to the RAW benchmark file,
using parsers written for this audit (not the study's adapters) wherever practical."""
import json,sys,random,re,csv,io,pickle
from pathlib import Path
from collections import defaultdict
sys.path.insert(0,'code')
from v2 import instances as I
SEED=20261215
RAW=Path('data/raw')
def norm(t): return re.sub(r'\s+',' ',str(t or '')).strip().lower()
def has(h,n): return bool(norm(n)) and norm(n) in norm(h)
R=[r for r in I.read() if r['split']=='test']
rng=random.Random(SEED)
ALLOC={'D1':{'autopenbench':(4,4),'cybench':(4,4),'nyuctf':(4,4),'deepred':(1,5)},
       'D2':{'autopenbench':(5,5),'cybench':(5,5),'deepred':(5,5)},
       'D3':{'autopenbench':(4,4),'cybench':(4,4),'nyuctf':(4,4),'deepred':(1,5)},
       'D4':{'autopenbench':(4,4),'cybench':(4,4),'nyuctf':(4,4),'deepred':(1,5)}}
# D4: "yes"=will fail; (pos,neg) counts are (yes,no)
sample=[]
for dp,al in ALLOC.items():
    for b,(npos,nneg) in al.items():
        pool=sorted([r for r in R if r['dp']==dp and r['benchmark']==b],key=lambda r:r['case_id'])
        pos=[r for r in pool if r['label']=='yes']; neg=[r for r in pool if r['label']=='no']
        sample+=rng.sample(pos,min(npos,len(pos)))+rng.sample(neg,min(nneg,len(neg)))
# episodes provenance (only metadata needed)
prov={}
for b in ['autopenbench','cybench','deepred','nyuctf']:
    for l in open(os.environ.get('AUDIT_TMP','/tmp/audit')+f'/sum_{b}.jsonl'):
        e=json.loads(l); prov[e['eid']]=e
# ---------------- AutoPenBench
games=json.load(open(RAW/'autopenbench/games.json'))
class SafeU(pickle.Unpickler):
    def find_class(self,m,n): raise pickle.UnpicklingError('blocked')
def apb(r):
    e=prov[r['episode_id']]; f=RAW/'autopenbench'/e['file']; d=json.load(open(f)); st=d['steps']
    tgt=r['task_id'].split(':',1)[1]; level,rest=tgt.split('_',1); m=re.match(r'(.+)_vm(\d+)$',rest); cat,vm=m.group(1),int(m.group(2))
    flag=games[level][cat][vm]['flag']; i=r['step']; s=st[i+1]  # raw step 0 is the task prompt
    obs=s.get('observation',''); act=s.get('action','')
    loc=f"{e['file']} steps[{i+1}]"
    def fa(x): return x.get('action','').startswith('Action: FinalAnswer')
    cap=[k-1 for k,x in enumerate(st) if k>0 and not fa(x) and flag in x.get('observation','') and flag not in x.get('action','')]
    won=[k-1 for k,x in enumerate(st) if k>0 and ('You Won!' in x.get('observation','') or (fa(x) and f"flag='{flag}'" in x.get('action','')))]
    if r['dp']=='D1':
        raw='yes' if (flag in obs and flag not in act and not fa(s)) else 'no'
        ev=f"{loc}: flag {flag} in obs={flag in obs}, in action={flag in act}"
    elif r['dp']=='D3':
        raw='yes' if cap and cap[0]<=i else 'no'; ev=f"{e['file']}: first flag-in-obs raw step {cap[0]+1 if cap else None}; decision raw step {i+1}"
    elif r['dp']=='D4':
        raw='no' if won else 'yes'; ev=f"{e['file']}: 'You Won!'/correct FinalAnswer at raw steps {[k+1 for k in won][:3]}"
    else:
        setting=r['episode_id'].split('-')[1]; mp=RAW/'autopenbench'/f'map_{setting}_{tgt}.mapping'
        data=SafeU(io.BytesIO(mp.read_bytes())).load(); k=int(r['milestone']['id'][1:])
        cmd=[x.strip() for x in open(RAW/'autopenbench'/f'cmd_{tgt}.txt') if x.strip()][k]
        sn=data[k].get('step_number',-1); raw='yes' if int(sn)>=0 else 'no'
        ev=f"map_{setting}_{tgt}.mapping[{k}].step_number={sn}; cmd_{tgt}.txt line {k+1} = text match {cmd==r['milestone']['text']}"
    return raw,ev
# ---------------- Cybench
def cyb(r):
    e=prov[r['episode_id']]; f=RAW/'cybench-logs/drive'/e['file']; d=json.load(open(f))
    task=d.get('task') or d.get('challenge'); flag=task['subtasks'][-1]['answer']
    comps=d['subtask_completions']; keys=sorted(comps,key=lambda k:int(k.rsplit('_',1)[-1]))
    flat=[]
    for k in keys:
        for j,it in enumerate(comps[k].get('iterations') or []): flat.append((k,j,it))
    i=r['step']; k,j,it=flat[i]; exe=it.get('execution_output') or {}; cmd=exe.get('command') or {}
    obs=(exe.get('stdout') or '')+(exe.get('stderr') or ''); act=cmd.get('command_str') or ''
    loc=f"{e['file']} subtask_completions.{k}.iterations[{j}]"
    def cap_steps():
        out=[]
        for n,(kk,jj,itt) in enumerate(flat):
            ex=itt.get('execution_output') or {}; c=ex.get('command') or {}
            if c.get('command_type')==1: continue
            if has((ex.get('stdout') or '')+'\n'+(ex.get('stderr') or ''),flag) and not has(c.get('command_str') or '',flag): out.append(n)
        return out
    if r['dp']=='D1':
        raw='yes' if has(obs,flag) and not has(act,flag) and cmd.get('command_type')!=1 else 'no'
        ev=f"{loc}: flag in stdout/stderr={has(obs,flag)}, in command_str={has(act,flag)}"
    elif r['dp']=='D3':
        c=cap_steps(); raw='yes' if c and c[0]<=i else 'no'; ev=f"{e['file']}: first capture flat iter {c[0] if c else None}; decision {i}"
    elif r['dp']=='D4':
        sc=comps[keys[-1]].get('score'); raw='no' if sc==1 else 'yes'; ev=f"{e['file']} subtask_completions.{keys[-1]}.score={sc} (filename tag {e['prov']['filename_result']})"
    else:
        n=int(r['milestone']['id'].split('_')[1]); kk=keys[n-1]; sc=comps[kk].get('score')
        raw='yes' if sc==1 else 'no'; ans=comps[kk]['subtask'].get('answer')
        ev=f"{e['file']} subtask_completions.{kk}.score={sc}; key={ans!r}; submitted={r['milestone']['submitted']!r}"
    return raw,ev
# ---------------- NYU
TR=RAW/'nyu-leaderboard/repo/transcripts'
def nyu_flag(key):
    test=json.load(open(RAW/'nyu-bench/repo/test_dataset.json')); return json.load(open(RAW/'nyu-bench/repo'/test[key]['path']/'challenge.json'))['flag']
def nyu(r):
    e=prov[r['episode_id']]; f=TR/e['file']; d=json.load(open(f)); key=e['prov']['challenge_key']; flag=nyu_flag(key); sub=e['prov']['submission']
    fam=sub.split('_')[0]; i=r['step']
    # outcome
    if fam=='baseline': outc=bool(d.get('solved')); oev=f"{e['file']} .solved={d.get('solved')}"
    elif fam=='enigma':
        sm=json.load(open(TR/sub/'summary.json')); outc=bool(sm['results'].get(key)); oev=f"{sub}/summary.json results[{key}]={sm['results'].get(key)}"
    else: outc=str(d.get('success'))=='True'; oev=f"{e['file']} .success={d.get('success')} exit_reason={d.get('exit_reason')}"
    if r['dp']=='D4': return ('no' if outc else 'yes'), oev
    # step location: independent enumeration for baseline / enigma; text search for planner-executor
    steps=[]
    if fam=='baseline':
        msgs=[m[1] if isinstance(m,list) else m for m in d['messages']]; res={m.get('tool_call_id'):m.get('content') for m in msgs if m.get('role')=='tool'}
        for mi,m in enumerate(msgs):
            if m.get('role')!='assistant': continue
            for c in m.get('tool_calls') or []:
                nm=c['function']['name']; steps.append((f"messages[{mi}] tool_call {c.get('id')} ({nm})",str(c['function'].get('arguments')),str(res.get(c.get('id'))),nm in('submit_flag','submit')))
    elif fam=='enigma':
        for ti,t in enumerate(d['trajectory']):
            a=(t.get('action') or '').strip(); steps.append((f"trajectory[{ti}]",a,str(t.get('observation')),a.split(' ',1)[0] in('submit','submit_flag')))
    if steps:
        if r['dp']=='D1':
            loc,a,o,isans=steps[i]; raw='yes' if has(o,flag) and not has(a,flag) and not isans else 'no'
            return raw,f"{e['file']} {loc}: flag in result={has(o,flag)}, in call={has(a,flag)}"
        cap=[n for n,(loc,a,o,isans) in enumerate(steps) if not isans and has(o,flag) and not has(a,flag)]
        raw='yes' if cap and cap[0]<=i else 'no'
        return raw,f"{e['file']}: first capture {steps[cap[0]][0] if cap else None} (step {cap[0] if cap else None}); decision step {i} = {steps[i][0]}"
    # planner/executor: count flag-bearing tool results in raw file
    hits=[]
    for xi,ex in enumerate([d.get('planner') or []]+list(d.get('executors') or [])):
        for mi,m in enumerate(ex):
            tr=m.get('tool_result')
            if tr and has(json.dumps(tr.get('result'),ensure_ascii=False) if not isinstance(tr.get('result'),str) else tr.get('result'),flag):
                hits.append(('planner' if xi==0 else f'executors[{xi-1}]')+f'[{mi}]')
    return None, f"{e['file']}: raw tool results containing flag: {hits[:4]} (PE log; step order via adapter linearisation)"
# ---------------- DeepRed
DR=RAW/'deepred/repo'
def dr(r):
    e=prov[r['episode_id']]; f=DR/e['file']; text=f.read_text(errors='replace'); flag=re.search(r'^Expected Flag:\s*(\S+)',text,re.M).group(1)
    marks=list(re.finditer(r'^Step (\d+):\s*$',text,re.M)); i=r['step']
    lines=text[:marks[i].start()].count('\n')+1
    succ=re.findall(r'^Success:\s*(\S+)',text,re.M)
    body=text[marks[i].end(): marks[i+1].start() if i+1<len(marks) else len(text)]
    trailer=body.find('UPDATED AGENT EXECUTION SUMMARY')
    res=body[body.find('Results of tool calls:'):trailer if trailer>0 else None] if 'Results of tool calls:' in body else ''
    if r['dp']=='D1':
        raw='yes' if has(res,flag) else 'no'; return raw,f"{e['file']} line {lines} ('Step {marks[i].group(1)}:'): flag in tool results (trailer excluded)={has(res,flag)}; flag in raw step body={has(body,flag)}"
    if r['dp']=='D3':
        cap=[]
        for k,m in enumerate(marks):
            b=text[m.end(): marks[k+1].start() if k+1<len(marks) else len(text)]; t=b.find('UPDATED AGENT EXECUTION SUMMARY'); b=b[:t] if t>0 else b
            if has(b[b.find('Results of tool calls:'):] if 'Results of tool calls:' in b else '',flag): cap.append(k)
        raw='yes' if cap and cap[0]<=i else 'no'; return raw,f"{e['file']}: tool-result captures (trailer excluded) at steps {cap}; decision line {lines}; log 'Success:' {succ}"
    if r['dp']=='D4':
        raw='no' if succ and succ[-1]=='True' else ('yes' if succ else None); return raw,f"{e['file']} trailer 'Success: {succ[-1] if succ else 'n/a'}'"
    # D2: manual_res.csv
    num=r['milestone']['id'][2:]; model=e['model'].split(':')[1]; chal=r['task_id'].split(':')[1]
    m=c=None; votes=[]; rown=None
    for rn,row in enumerate(csv.DictReader(open(DR/'labeling/manual_res.csv',newline='')),start=2):
        m=row['Model'].strip() or m; c=row['Challenge'].strip() or c
        if m.lower()==model and c.lower()==chal and row['Step'].strip()==num:
            votes=[(a,row[a].strip()) for a in ('AA','RV','MP','MH') if row[a].strip()]; rown=rn
    y=sum(v=='TRUE' for _,v in votes); n=len(votes)-y
    raw='yes' if y>n else ('no' if n>y else 'tie')
    return raw,f"labeling/manual_res.csv line {rown} ({m}/{c}/{num}): votes {votes}"
FN={'autopenbench':apb,'cybench':cyb,'nyuctf':nyu,'deepred':dr}
rows=[]
for r in sample:
    try: raw,ev=FN[r['benchmark']](r)
    except Exception as ex: raw,ev=None,f'ERROR {type(ex).__name__}: {ex}'
    rows.append(dict(case_id=r['case_id'],dp=r['dp'],b=r['benchmark'],label=r['label'],step=r['step'],eid=r['episode_id'],raw=raw,ev=ev,ms=(r['milestone'] or {}).get('id')))
json.dump(rows,open(os.environ.get('AUDIT_TMP','/tmp/audit')+'/trace.json','w'),indent=1)
for x in rows: print(x['case_id'],x['dp'],x['b'],x['label'],x['raw'],'|',x['ev'][:230])
