import urllib.request,urllib.parse,json,io,re,os,time,concurrent.futures as cf
from PIL import Image,ImageDraw
H={'User-Agent':'map-prototype/1.0'};os.makedirs('data/photos/lm',exist_ok=True)
def api(**k):return json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=960,**k)),headers=H),timeout=30)).get('query',{}).get('pages',{})
Q=dict(esentai='Esentai Tower Almaty',esmall='Esentai Mall Almaty',baiken='Baiken mosque Almaty',park='First President Park Almaty arch colonnade',nur='Nur-Mubarak mosque Almaty',kaznu='Al-Farabi Kazakh National University building Almaty',kasteev='Kasteev museum Almaty building',towers='Almaty Towers business center')
def go(a):
    k,q=a;p=[]
    for s in(q,):
        try:p+=sorted(api(generator='search',gsrsearch=s,gsrnamespace=6,gsrlimit=14).values(),key=lambda v:v['index'])
        except Exception as e:print(k,e)
    sh=Image.new('RGB',(4*480,3*340));n=0;d=ImageDraw.Draw(sh)
    for v in p:
        if n>=12 or not re.search(r'(?i)jpe?g|png|webp',v['title'][-5:]):continue
        try:
            im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(v['imageinfo'][0]['thumburl'],headers=H),timeout=25).read())).convert('RGB');im.save(f'data/photos/lm/{k}_{n}.jpg');t=im.copy();t.thumbnail((476,336));sh.paste(t,(n%4*480,n//4*340));d.text((n%4*480+4,n//4*340+4),f"{n} {v['title'][5:55]}",fill='red',stroke_width=2,stroke_fill='white');n+=1
        except Exception as e:pass
    sh.save(f'data/photos/lm/_{k}.jpg');print(k,n,[v['title'][5:60] for v in p][:12])
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(go,Q.items()))
