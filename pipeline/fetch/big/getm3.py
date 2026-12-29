import json,urllib.request,urllib.parse,time
d=json.load(open('data/big/mr.json'))['elements'];r={e['id']:e for e in d};M=["https://overpass-api.de/api/interpreter","https://overpass.private.coffee/api/interpreter"]
for b in('43.20,77.04,43.22,77.12','43.22,77.04,43.242,77.12','43.20,77.12,43.242,77.195'):
    for i in range(6):
        try:
            e=json.loads(urllib.request.urlopen(urllib.request.Request(M[i%2],urllib.parse.urlencode({'data':f'[out:json][timeout:50];way["highway"]({b});out body geom qt;'}).encode(),{'User-Agent':'map-prototype/1.0'}),timeout=55).read())['elements'];r.update({x['id']:x for x in e});print(b,len(e),flush=True);break
        except Exception as x:print(str(x)[:40],flush=True);time.sleep(5+3*i)
json.dump(dict(elements=list(r.values())),open('data/big/mr.json','w'));print(len(r))
