import json,sys,urllib.request,urllib.parse,time
qs=[l.strip() for l in open(sys.argv[1]) if l.strip()]
for q in qs:
    u='https://api.crossref.org/works?rows=20&filter=prefix:10.1109,from-pub-date:2023-01-01&select=DOI,title,container-title,issued,type&query.bibliographic='+urllib.parse.quote(q)
    try:
        d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'lit-check/1.0'}),timeout=60))
    except Exception as e:
        print('== Q:',q,'ERR',e); continue
    print('== Q:',q,'| total',d['message']['total-results'])
    for i in d['message']['items']:
        print('  ',(i.get('title') or [''])[0][:120],'|',(i.get('container-title') or [''])[0][:55],'|',i.get('issued',{}).get('date-parts',[[None]])[0][0],'|',i['DOI'])
    time.sleep(1)
