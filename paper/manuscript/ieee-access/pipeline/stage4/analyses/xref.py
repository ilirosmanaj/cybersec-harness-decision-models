import json,sys,urllib.request,urllib.parse
for q in sys.argv[1:]:
    u='https://api.crossref.org/works?rows=5&select=DOI,title,container-title,issued,type,author,page&query.bibliographic='+urllib.parse.quote(q)
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'lit-check/1.0'}),timeout=60))
    print('== Q:',q)
    for i in d['message']['items']:
        au=', '.join((a.get('given','')+' '+a.get('family','')).strip() for a in i.get('author',[])[:6])
        print('  ',(i.get('title') or [''])[0][:100],'|',(i.get('container-title') or [''])[0][:70],'|',i.get('issued',{}).get('date-parts',[[None]])[0][0],'|',i['DOI'],'|',i.get('page'),'|',au)
