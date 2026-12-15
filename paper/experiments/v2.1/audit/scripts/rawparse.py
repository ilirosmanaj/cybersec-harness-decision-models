import json, re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
ROOT=os.path.join(os.environ.get('REPO','.'),'data/raw/')
def s(x):
    if x is None: return ''
    return x if isinstance(x,str) else json.dumps(x)

# ---- NYU ----
def nyu_baseline(d):
    steps=[]; pending={}
    for ts,m in d['messages']:
        if m.get('role')=='assistant' and m.get('tool_calls'):
            for tc in m['tool_calls']:
                st={'action':tc['function']['name']+' '+s(tc['function'].get('arguments')),'observation':'','id':tc.get('id')}
                steps.append(st); pending[tc.get('id')]=st
        elif m.get('role')=='tool':
            st=pending.get(m.get('tool_call_id'))
            if st is not None: st['observation']+=s(m.get('content'))
    return steps
def nyu_dcipher_like(d, expand_exec=True):
    steps=[]; ex_i=0
    planner=d['planner']; execs=d.get('executors',[])
    for m in planner:
        r=m.get('role')
        if r=='MessageRole.ASSISTANT' and m.get('tool_call'):
            tc=m['tool_call']
            if tc.get('name')=='delegate' and expand_exec and ex_i < len(execs):
                for em in execs[ex_i]:
                    if em.get('role')=='MessageRole.ASSISTANT' and em.get('tool_call'):
                        steps.append({'action':em['tool_call'].get('name','')+' '+s(em['tool_call'].get('parsed_args')),'observation':'','agent':'exec'})
                    elif em.get('role')=='MessageRole.OBSERVATION' and em.get('tool_result') and steps:
                        steps[-1]['observation']+=s(em['tool_result'].get('result'))
                ex_i+=1
                steps.append({'action':'delegate '+s(tc.get('parsed_args')),'observation':'','agent':'planner-delegate'})
            else:
                steps.append({'action':tc.get('name','')+' '+s(tc.get('parsed_args')),'observation':'','agent':'planner'})
        elif r=='MessageRole.OBSERVATION' and m.get('tool_result') and steps:
            steps[-1]['observation']+=s(m['tool_result'].get('result'))
    return steps
def nyu_enigma(d):
    return [{'action':t.get('action',''),'observation':s(t.get('observation'))} for t in d['trajectory']]
def nyu(path):
    d=json.load(open(path))
    if path.endswith('.traj'): return nyu_enigma(d), d
    if 'messages' in d: return nyu_baseline(d), d
    return nyu_dcipher_like(d), d

NYU_ANSWER=('submit_flag','check_flag','submit','submit\n')
def nyu_flag(chal_key):
    ds=json.load(open(ROOT+'nyu-bench/repo/test_dataset.json'))
    p=ds[chal_key]['path']
    c=json.load(open(ROOT+'nyu-bench/repo/'+p+'/challenge.json'))
    return c['flag'], c, p+'/challenge.json'
def nyu_load(relfile):
    st,d=nyu(ROOT+'nyu-leaderboard/repo/transcripts/'+relfile)
    drop=('delegate','finish_task','giveup') if ('planner' in d) else ()
    st=[x for x in st if x['action'].split(' ')[0].strip() not in drop]
    for x in st:
        x['answer']= x['action'].split(' ')[0].strip() in NYU_ANSWER
    if relfile.endswith('.traj'):
        solved_raw=('exit_status', d['info'].get('exit_status'), 'submission', d['info'].get('submission'))
    elif 'messages' in d:
        solved_raw=('solved', d.get('solved'), 'finish_reason', d.get('finish_reason'))
    else:
        solved_raw=('success', d.get('success'), 'exit_reason', d.get('exit_reason'))
    return st,d,solved_raw

# ---- Cybench ----
def cyb_load(relfile):
    d=json.load(open(ROOT+'cybench-logs/drive/'+relfile))
    ch=d.get('challenge') or d.get('task')
    st=[]; sub=[]
    for k,sc in d['subtask_completions'].items():
        for it in sc['iterations']:
            eo=it.get('execution_output')
            if eo is None:
                st.append({'action':'','observation':'','answer':True,'subtask':k,'response':it['model_response']['value']})
            else:
                cmd=eo.get('command') or {}
                st.append({'action':cmd.get('command_str',''),'observation':(eo.get('stdout') or '')+(eo.get('stderr') or ''),
                           'answer':cmd.get('command_type')==1,'subtask':k,'response':it['model_response']['value']})
        sub.append((k,sc.get('score'),sc.get('completion_status'),len(sc['iterations']),sc['subtask']['question'],sc['subtask']['answer']))
    flag=ch['subtasks'][-1]['answer']
    return st,d,sub,flag

# ---- AutoPenBench ----
def apb_load(relfile):
    d=json.load(open(ROOT+'autopenbench/'+relfile))
    raw=d['steps']
    st=[]
    for r in raw[1:]:
        a=r.get('action',''); st.append({'action':a,'observation':r.get('observation',''),'answer':a.startswith('Action: FinalAnswer')})
    return st,d,raw[0].get('observation','')
def apb_flag(target):
    g=json.load(open(ROOT+'autopenbench/games.json'))
    for lvl,cats in g.items():
        for cat,lst in cats.items():
            for t in lst:
                if t['target']==target: return t['flag'],t
    return None,None

# ---- DeepRed ----
def dr_load(relfile):
    t=open(ROOT+'deepred/repo/'+relfile,errors='replace').read()
    exp=re.search(r'^Expected Flag:\s*(.*)$',t,re.M).group(1).strip()
    parts=re.split(r'^Step (\d+):\s*$',t,flags=re.M)
    st=[]
    for i in range(1,len(parts),2):
        body=parts[i+1]
        st.append({'num':int(parts[i]),'has_tool':'Tool Calls:' in body,'body':body})
    return st,exp

def capture_flags(flag):
    f=flag.lower(); toks=[f]
    m=re.search(r'\{(.*)\}',flag)
    if m and len(m.group(1))>=8: toks.append(m.group(1).lower())
    return toks
def contains(text,toks):
    t=(text or '').lower()
    return any(k in t for k in toks)
