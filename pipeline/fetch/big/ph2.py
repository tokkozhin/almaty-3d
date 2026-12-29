import sys;sys.argv=['x'];src=open('pipeline/fetch/big/ph.py').read().split("Q=dict(")[0];exec(src)
T=dict(esentai=((43.2190,76.9286),220,['Esentai Tower','Есентай Тауэр','Esentai Park Almaty','Ritz-Carlton Almaty']),esmall=((43.2185,76.9273),160,['Esentai Mall','Есентай молл']),baiken=((43.2272,76.8916),200,['Байкен мечеть','Baiken mosque','мечеть Байкен Алматы']),park=((43.1933,76.8862),350,['First President Park Almaty','Парк Первого Президента Алматы','Парк имени Первого Президента Республики Казахстан']),nur=((43.2119,76.9171),200,['Нур-Мубарак','Nur Mubarak University']),kaznu=((43.2230,76.9225),450,['КазНУ главный корпус','Al-Farabi Kazakh National University']),kasteev=((43.2357,76.9194),200,['Музей Кастеева','Kasteyev museum']),towers=((43.2372,76.9155),200,['Almaty Towers']),auezov=((43.2411,76.9178),200,['Театр Ауэзова Алматы','Auezov Theater Almaty']),circus=((43.2400,76.9155),300,['Казахский цирк Алматы','Almaty circus']))
def go(a):
    k,((la,lo),r,qs)=a;p={}
    try:
        for v in sorted(api(generator='geosearch',ggscoord=f'{la}|{lo}',ggsradius=r,ggslimit=40,ggsnamespace=6).values(),key=lambda v:v.get('index',0)):p[v['title']]=v
    except Exception as e:print(k,'geo',e)
    S_={}
    for q in qs:
        try:
            for v in sorted(api(generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=10).values(),key=lambda v:v['index']):S_[v['title']]=v
        except Exception as e:print(k,e)
    L=[v for v in list(S_.values())+list(p.values()) if re.search(r'(?i)(jpe?g|png|webp)$',v['title'])];u={v['title']:v for v in L};L=list(u.values());sh=Image.new('RGB',(5*384,4*280));n=0;d=ImageDraw.Draw(sh)
    for v in L[:26]:
        if n>=20:break
        try:im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(v['imageinfo'][0]['thumburl'],headers=H),timeout=20).read())).convert('RGB')
        except Exception:time.sleep(4);continue
        time.sleep(.6)
        im.save(f'data/photos/lm/{k}_{n}.jpg');t=im.copy();t.thumbnail((380,276));sh.paste(t,(n%5*384,n//5*280));d.text((n%5*384+4,n//5*280+4),f"{n} {v['title'][5:48]}",fill='red',stroke_width=2,stroke_fill='white');n+=1
    sh.save(f'data/photos/lm/_{k}.jpg',quality=88);print(k,n)
_api=api
def api(**k):
    for q in range(5):
        time.sleep(3+8*q)
        try:return _api(**k)
        except Exception as e:er=e
    raise er
del T['esentai']
for a in T.items():go(a)
