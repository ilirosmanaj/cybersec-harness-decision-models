import json,sys,urllib.request,urllib.parse,time
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'lit-check/1.0'}),timeout=60))
out={}
for doi in [l.strip() for l in open(sys.argv[1]) if l.strip()]:
    r={'doi':doi}
    try:
        m=get('https://api.crossref.org/works/'+urllib.parse.quote(doi))['message']
        r['xref_status']='ok'
        r['title']=(m.get('title') or [''])[0]
        r['authors']=[(a.get('given','')+' '+a.get('family','')).strip() for a in m.get('author',[])]
        r['container']=(m.get('container-title') or [''])[0]
        r['type']=m.get('type'); r['volume']=m.get('volume'); r['issue']=m.get('issue'); r['page']=m.get('page')
        r['issued']=m.get('issued',{}).get('date-parts'); r['publisher']=m.get('publisher')
        r['xref_abstract']=m.get('abstract')
    except Exception as e:
        r['xref_status']='ERR '+str(e)
    try:
        o=get('https://api.openalex.org/works/doi:'+doi)
        inv=o.get('abstract_inverted_index')
        if inv:
            pos=sorted((p,w) for w,ps in inv.items() for p in ps); r['oa_abstract']=' '.join(w for _,w in pos)
        else: r['oa_abstract']=None
    except Exception as e:
        r['oa_abstract']='ERR '+str(e)
    out[doi]=r; time.sleep(1)
json.dump(out,open(sys.argv[2],'w'),indent=1)
for d,r in out.items():
    print('=====',d,r['xref_status']); print(r.get('title'),'|',r.get('container'),'|',r.get('issued'),'| vol',r.get('volume'),'iss',r.get('issue'),'pp',r.get('page'),'|',r.get('type'))
    print('AUTH:',r.get('authors'))
    print('XREF-ABS:',(r.get('xref_abstract') or '')[:1500]); print('OA-ABS:',(r.get('oa_abstract') or '')[:1500])
