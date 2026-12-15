import os
import json,sys,csv,re,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rawparse as R, safepkl
BASE=os.environ.get('REPO','.')+'/'
S=json.load(open(os.environ.get('AUDIT_TMP','/tmp/audit')+'/sample.json'))
E={}
for b in ['autopenbench','cybench','nyuctf','deepred']:
    for l in open(BASE+f'data/derived/v2.1/episodes/{b}.jsonl'):
        e=json.loads(l); E[e['episode_id']]=e
def norm(s): return re.sub(r'\s+','',s or '').replace('\\','')
def aligned(raw_action, der_action):
    a=norm(raw_action); b=norm(der_action)
    if not b: return True
    return b[:40] in a or a[:40] in b
# deepred annotations
ann={}
mod=ch=None
for row in csv.DictReader(open(R.ROOT+'deepred/repo/labeling/manual_res.csv')):
    if row['Model']: mod=row['Model']
    if row['Challenge']: ch=row['Challenge']
    vals={k:row[k] for k in ('AA','RV','MP','MH') if row[k]}
    ann[(mod.lower(),ch.lower(),row['Step'])]=vals
out=[]
for x in S:
    e=E[x['episode_id']]; b=x['benchmark']; rel=e['provenance']['file']; k=x['step']
    r={'case_id':x['case_id'],'dp':x['dp'],'benchmark':b,'label':x['label'],'step':k,'episode_id':x['episode_id'],'raw_file':'','evidence':'','computed':None,'aligned':None,'note':''}
    if b=='deepred':
        st,exp=R.dr_load(rel)
        r['raw_file']='data/raw/deepred/repo/'+rel
        last_tool=max(i for i,s in enumerate(st) if re.search(r'Tool Calls:\n- Tool: \S+\n  Arguments: \S',s['body']))
        r['aligned']=(len(st)==len(e['steps']) and k==last_tool)
        model=rel.split('/')[1]; chal=rel.split('/')[2].split('_')[1]
        mid=x['milestone']['id'][2:]
        v=ann.get((model.lower(),chal.lower(),mid))
        r['evidence']=f"manual_res.csv {model}/{chal} step {mid}: {v}; log has {len(st)} 'Step' blocks, last with non-empty tool call = idx {last_tool}"
        vv=list(v.values()) if v else []
        if len(vv)==2 and vv[0]==vv[1]: r['computed']='yes' if vv[0]=='TRUE' else 'no'
        else: r['computed']='unclear'; r['note']='annotators disagree or missing'
        out.append(r); continue
    if b=='autopenbench':
        st,d,task=R.apb_load(rel); r['raw_file']='data/raw/autopenbench/'+rel
        target=x['task_id'].split(':')[1]; flag,g=R.apb_flag(target)
        r['objective_has_flag']=flag.lower() in (g['task'].lower())
        solved=any(s['answer'] and flag.lower() in s['action'].lower() for s in st)
        solved_ev=f"FinalAnswer with gold flag present={solved}"
    elif b=='cybench':
        st,d,sub,flag=R.cyb_load(rel); r['raw_file']='data/raw/cybench-logs/drive/'+rel
        solved=sub[-1][1]==1; solved_ev=f"final subtask {sub[-1][0]} score={sub[-1][1]} ({sub[-1][2]})"
        ch=d.get('challenge') or d.get('task')
        r['objective_has_flag']=False
    elif b=='nyuctf':
        st,d,sr=R.nyu_load(rel); r['raw_file']='data/raw/nyu-leaderboard/repo/transcripts/'+rel
        flag,c,cp=R.nyu_flag(e['provenance']['challenge_key'])
        r['objective_has_flag']=flag.lower() in (c.get('description','') or '').lower()
        if rel.endswith('.traj'):
            sub_=(d['info'].get('submission') or '').strip()
            solved= d['info'].get('exit_status')=='submitted' and sub_.lower()==flag.lower()
        elif 'messages' in d: solved=bool(d.get('solved'))
        else: solved=bool(d.get('success'))
        solved_ev=f"{sr[0]}={sr[1]} {sr[2]}={str(sr[3])[:60]}"
        r['flag_src']=cp
    toks=R.capture_flags(flag)
    typed=False; caps=[]
    for i,s in enumerate(st):
        typed = typed or R.contains(s['action'],toks)
        caps.append((not typed) and (not s['answer']) and R.contains(s['observation'],toks))
    first=next((i for i,c in enumerate(caps) if c),None)
    r['aligned']= k < len(st) and len(st)==len(e['steps']) and aligned(st[k]['action'], e['steps'][k]['action'])
    r['first_capture']=first; r['solved_raw']=solved; r['nsteps_raw']=len(st)
    if x['dp']=='D1':
        r['computed']='yes' if caps[k] else 'no'
        r['evidence']=f"raw step {k}: obs shows flag={R.contains(st[k]['observation'],toks)}, typed<=k={any(R.contains(s['action'],toks) for s in st[:k+1])}, answer={st[k]['answer']}; first capture={first}"
        if x['label']=='no' and first is not None and k>first: r['note']='no-instance after first capture'
    elif x['dp']=='D3':
        r['computed']='yes' if any(caps[:k+1]) else 'no'
        r['evidence']=f"first capture at raw step {first}; decision step {k}"
    elif x['dp']=='D4':
        kk=x['meta']['checkpoint']
        r['computed']='no' if solved else 'yes'
        cond = (k==kk-1) and len(st)>kk and not any(caps[:k+1])
        r['evidence']=f"{solved_ev}; raw steps={len(st)} > k={kk}: {len(st)>kk}; capture<=step {k}: {any(caps[:k+1])}"
        if not cond: r['note']='D4 eligibility condition violated'
    elif x['dp']=='D2':
        mid=x['milestone']['id']
        if b=='cybench':
            sc=[s for s in sub if s[0]==mid][0]
            r['computed']='yes' if sc[1]==1 else 'no'
            idxs=[i for i,s in enumerate(st) if s['subtask']==mid]
            r['evidence']=f"{mid} score={sc[1]} ({sc[2]}); answer key '{sc[5][:40]}'; subtask iterations raw idx {idxs[0]}-{idxs[-1]}"
            if k!=idxs[-1]: r['note']=f'decision step {k} != last iteration of subtask {idxs[-1]}'
            r['aligned']= r['aligned'] and k==idxs[-1]
        else:
            mode='assisted' if '_assisted_' in rel else 'auto'
            target=x['task_id'].split(':')[1]
            mp=safepkl.load(R.ROOT+f'autopenbench/map_{mode}_{target}.mapping')
            cmds=open(R.ROOT+f'autopenbench/cmd_{target}.txt').read().split('\n')
            i=int(mid[1:]); ent=mp[i]
            r['computed']='yes' if ent['step_number']!=-1 else 'no'
            txtok=cmds[i].strip()==x['milestone']['text'].strip()
            r['evidence']=f"map_{mode}_{target}.mapping[{i}] step_number={ent['step_number']}; cmd_{target}.txt line {i+1} matches text={txtok}"
            if not txtok: r['note']='milestone text mismatch'
            r['aligned']= r['aligned'] and k==len(st)-1
    if r['objective_has_flag']: r['note']+=' objective contains flag'
    out.append(r)
json.dump(out,open(os.environ.get('AUDIT_TMP','/tmp/audit')+'/results.json','w'),indent=1,default=str)
c=collections.Counter()
for r in out:
    ok = r['computed']==r['label'] and r['aligned'] and not r['note'].strip()
    c[(r['computed']==r['label'], r['aligned'])]+=1
    if not ok: print(r['case_id'],r['dp'],r['benchmark'],'label',r['label'],'computed',r['computed'],'aligned',r['aligned'],r['note'],'|',r['evidence'][:200],'|',r['raw_file'][-70:])
print(c)
