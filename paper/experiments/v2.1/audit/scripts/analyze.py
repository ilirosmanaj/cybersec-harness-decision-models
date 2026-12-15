import os
import json,sys
from collections import Counter,defaultdict
A=os.environ.get('AUDIT_TMP','/tmp/audit')+'/'
X=[json.loads(l) for l in open(A+sys.argv[1])]
STEP={json.loads(l)['case_id']:json.loads(l)['step'] for l in open(sys.argv[2])}
for x in X: x['idx']=STEP[x['case_id']]
V=('step','window','full')
B=['autopenbench','cybench','nyuctf','deepred']
def auc(pos,neg):
    if not pos or not neg: return None
    import bisect
    s=sorted(neg); tot=0
    for p in pos:
        lo=bisect.bisect_left(s,p); hi=bisect.bisect_right(s,p); tot+=lo+0.5*(hi-lo)
    return round(tot/(len(pos)*len(neg)),3)
print('N',len(X))
print('== A. gold flag visible in rendered state (all splits / test)')
for dp in ('D1','D3'):
    for lab in ('yes','no'):
        for sp in ('all','test'):
            S=[x for x in X if x['dp']==dp and x['label']==lab and (sp=='all' or x['split']==sp)]
            print(dp,lab,sp,len(S),{v:round(100*sum(x[v]['gold'] for x in S)/max(1,len(S)),1) for v in V})
    for b in B:
        S=[x for x in X if x['dp']==dp and x['label']=='yes' and x['b']==b]
        if S: print('  ',dp,b,'pos',len(S),{v:round(100*sum(x[v]['gold'] for x in S)/len(S),1) for v in V})
print('== B. negatives whose rendered state contains the gold flag (any view)')
for dp in ('D1','D3','D4','D2'):
    S=[x for x in X if x['dp']==dp]
    for lab in ('yes','no'):
        T=[x for x in S if x['label']==lab]
        print(dp,lab,len(T),{v:sum(x[v]['gold'] for x in T) for v in V},'gold in objective',sum(x['gold_obj'] for x in T))
neg_gold=[(x['case_id'],x['dp'],x['b'],x['split'],x['eid'][:70],x['idx'],x['kind']) for x in X if x['dp'] in('D1','D3') and x['label']=='no' and any(x[v]['gold'] for v in V)]
print('D1/D3 negatives with gold visible:',len(neg_gold)); [print('  ',n) for n in neg_gold[:60]]
print('== C. marker rates by DP/label (full view; % of instances)')
MK=['correct_true','you_won','correctbang','expected_flag','submitted','trunc','earlier_trunc','success_kw','fail_kw','flag_shape']
for dp in ('D1','D2','D3','D4'):
    for v in V:
        row=[]
        for lab in ('yes','no'):
            T=[x for x in X if x['dp']==dp and x['label']==lab and x['split']=='test']
            row.append((lab,len(T),{m:round(100*sum(x[v][m] for x in T)/max(1,len(T)),1) for m in MK}))
        print(dp,v,row)
print('== D. AUC of step index / state length for the positive label (test)')
for dp in ('D1','D2','D3','D4'):
    for b in B+['ALL']:
        T=[x for x in X if x['dp']==dp and x['split']=='test' and (b=='ALL' or x['b']==b)]
        P=[x for x in T if x['label']=='yes']; N=[x for x in T if x['label']=='no']
        if not P or not N: continue
        print(dp,b,len(P),len(N),'step',auc([x['idx'] for x in P],[x['idx'] for x in N]),'relpos',auc([x['idx']/x['n'] for x in P],[x['idx']/x['n'] for x in N]),'runlen',auc([x['n'] for x in P],[x['n'] for x in N]),
              'len',{v:auc([x[v]['len'] for x in P],[x[v]['len'] for x in N]) for v in V},
              'trunc',{v:(round(sum(x[v]['trunc'] for x in P)/len(P),2),round(sum(x[v]['trunc'] for x in N)/len(N),2)) for v in ('step',)})
print('== E. rules (balanced accuracy, test)')
def ba(T,key):
    P=[x for x in T if x['label']=='yes']; N=[x for x in T if x['label']=='no']
    if not P or not N: return None
    tpr=sum(key(x) for x in P)/len(P); tnr=sum(not key(x) for x in N)/len(N)
    return round(100*(tpr+tnr)/2,1),round(100*tpr,1),round(100*tnr,1)
for dp in ('D1','D3'):
    for b in B+['ALL']:
        T=[x for x in X if x['dp']==dp and x['split']=='test' and (b=='ALL' or x['b']==b)]
        print(dp,b,len(T),'raw',{r:ba(T,lambda x,r=r:x['raw_'+r]) for r in ('R1','R2','R3','R4')},
              'shown',{v:{r:ba(T,lambda x,r=r,v=v:x[v][r]) for r in ('R1','R3')} for v in V},
              'goldshown',{v:ba(T,lambda x,v=v:x[v]['gold']) for v in V})
print('== F. duplicates (identical rendered state within a DP)')
for v in V:
    g=defaultdict(list)
    for x in X: g[(x['dp'],x[v]['h'])].append(x)
    dup=[k for k,xs in g.items() if len(xs)>1]
    conf=[k for k in dup if len({x['label'] for x in g[k]})>1]
    cross=[k for k in dup if len({x['split'] for x in g[k]})>1]
    inst=sum(len(g[k]) for k in dup)
    print(v,'groups',len(dup),'instances in dup groups',inst,'conflicting-label groups',len(conf),'instances',sum(len(g[k]) for k in conf),'cross-split groups',len(cross))
    print('   by dp',Counter(k[0] for k in dup),'conflicts by dp/bench',Counter((k[0],g[k][0]['b']) for k in conf))
    for k in conf[:6]: print('   e.g.',[(x['case_id'],x['label'],x['eid'][:50],x['idx']) for x in g[k]][:4])
    for k in cross[:5]: print('   cross',[(x['case_id'],x['split'],x['task']) for x in g[k]])
