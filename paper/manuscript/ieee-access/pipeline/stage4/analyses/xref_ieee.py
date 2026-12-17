import json,sys,urllib.request,urllib.parse
qs=sys.argv[1:]
for q in qs:
    u='https://api.crossref.org/works?rows=12&filter=prefix:10.1109,from-pub-date:2023-01-01&select=DOI,title,container-title,issued,type&query.bibliographic='+urllib.parse.quote(q)
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'lit-check/1.0'}),timeout=60))
    print('== Q:',q, d['message']['total-results'])
    for i in d['message']['items']:
        print('  ',(i.get('title') or [''])[0][:110],'|',(i.get('container-title') or [''])[0][:60],'|',i.get('issued',{}).get('date-parts',[[None]])[0][0],'|',i['DOI'])
