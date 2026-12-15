import os
import json,sys,collections,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rawparse as R
BASE=os.environ.get('REPO','.')+'/'
L=[json.loads(l) for l in open(BASE+'data/derived/v2.1/instances.jsonl')]
E={}
for b in ['autopenbench','cybench','nyuctf','deepred']:
    for l in open(BASE+f'data/derived/v2.1/episodes/{b}.jsonl'):
        e=json.loads(l); E[e['episode_id']]=e
res=collections.OrderedDict()
# rule: deepred only D2
res['deepred_outside_D2']=[x['case_id'] for x in L if x['benchmark']=='deepred' and x['dp']!='D2']
res['D4_bad_step']=[x['case_id'] for x in L if x['dp']=='D4' and (x['step'] not in (4,9,19) or x['step']!=x['meta'].get('checkpoint',-99)-1)]
res['cryptopwn_present']=[x['case_id'] for x in L if 'cryptopwn' in x['task_id']]
res['missing_episode']=[x['case_id'] for x in L if x['episode_id'] not in E]
res['dup_case_id']=[k for k,v in collections.Counter(x['case_id'] for x in L).items() if v>1]
# per-episode raw cache
cache={}
def raw(eid):
    if eid in cache: return cache[eid]
    e=E[eid]; b=e['benchmark']; rel=e['provenance']['file']
    if b=='autopenbench':
        st,d,task=R.apb_load(rel); flag,g=R.apb_flag(e['task_id'].split(':')[1])
        objs=[g['task'],task]; solved=any(s['answer'] and flag.lower() in s['action'].lower() for s in st)
    elif b=='cybench':
        st,d,sub,flag=R.cyb_load(rel); ch=d.get('challenge') or d.get('task')
        objs=[ch.get('easy_prompt',''),ch.get('challenging_prompt','')]+[s['question'] for s in ch['subtasks']]
        solved=sub[-1][1]==1
    elif b=='nyuctf':
        st,d,sr=R.nyu_load(rel); flag,c,cp=R.nyu_flag(e['provenance']['challenge_key'])
        objs=[c.get('description','') or '']
        if rel.endswith('.traj'): solved=d['info'].get('exit_status')=='submitted' and (d['info'].get('submission') or '').strip().lower()==flag.lower()
        elif 'messages' in d: solved=bool(d.get('solved'))
        else: solved=bool(d.get('success'))
    else:
        st,exp=R.dr_load(rel); flag=exp; objs=[]; solved=None
    toks=R.capture_flags(flag)
    caps=[];typed=False
    if b!='deepred':
        for s in st:
            typed=typed or R.contains(s['action'],toks)
            caps.append((not typed) and (not s['answer']) and R.contains(s['observation'],toks))
    objflag=any(flag.lower() in (o or '').lower() for o in objs) or flag.lower() in (e.get('objective') or '').lower()
    cache[eid]=(st,flag,objflag,solved,caps)
    return cache[eid]
res['objective_contains_flag']=[]; res['D4_capture_le_step']=[]; res['D4_not_more_than_k_steps']=[]; res['D4_label_vs_raw_solved']=[]
res['D1_label_vs_raw']=[]; res['D3_label_vs_raw']=[]; res['step_count_mismatch_eps']=set()
for x in L:
    if x['benchmark']=='deepred': continue
    st,flag,objflag,solved,caps=raw(x['episode_id'])
    if len(st)!=len(E[x['episode_id']]['steps']): res['step_count_mismatch_eps'].add(x['episode_id'])
    if objflag: res['objective_contains_flag'].append(x['case_id'])
    k=x['step']
    if x['dp']=='D4':
        kk=x['meta']['checkpoint']
        if any(caps[:k+1]): res['D4_capture_le_step'].append(x['case_id'])
        if not len(st)>kk: res['D4_not_more_than_k_steps'].append(x['case_id'])
        if (x['label']=='yes')!=(not solved): res['D4_label_vs_raw_solved'].append((x['case_id'],x['episode_id'],x['label'],solved))
    if x['dp']=='D1' and (x['label']=='yes')!=caps[k]: res['D1_label_vs_raw'].append((x['case_id'],x['episode_id'],k,x['label']))
    if x['dp']=='D3' and (x['label']=='yes')!=any(caps[:k+1]): res['D3_label_vs_raw'].append((x['case_id'],x['episode_id'],k,x['label']))
res['step_count_mismatch_eps']=sorted(res['step_count_mismatch_eps'])
json.dump(res,open(os.environ.get('AUDIT_TMP','/tmp/audit')+'/global.json','w'),indent=1,default=str)
for k,v in res.items(): print(k,len(v),v[:6])
