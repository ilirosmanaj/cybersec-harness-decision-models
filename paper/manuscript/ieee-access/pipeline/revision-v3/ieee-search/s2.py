import json,sys,urllib.request,urllib.parse,time
qs=[l.strip() for l in open(sys.argv[1]) if l.strip()]
for q in qs:
    u='https://api.semanticscholar.org/graph/v1/paper/search?limit=100&year=2023-2026&fields=title,venue,year,externalIds&query='+urllib.parse.quote(q)
    for t in range(6):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'lit-check/1.0'}),timeout=60)); break
        except Exception as e:
            d=None; time.sleep(30)
    if d is None: print('== Q:',q,'ERR'); continue
    hits=[p for p in d.get('data',[]) if (p.get('externalIds') or {}).get('DOI','').lower().startswith('10.1109')]
    print('== Q:',q,'| total',d.get('total'),'| IEEE-DOI in top100:',len(hits))
    for p in hits: print('  ',p['title'][:110],'|',(p.get('venue') or '')[:40],'|',p.get('year'),'|',p['externalIds']['DOI'])
    time.sleep(15)
