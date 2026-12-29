"""Дома, у которых высота в данных была неверной: модели для слоя «Детализировано» (web/public/detail).
Контуры — OSM, высота — из web/public/overrides.json (наклон стен на снимке Esri и угол до крыши на панорамах улиц), этажность и ритм фасадов — на глаз по фотографиям.
Запуск: .venv/bin/python towers.py; строки остальных моделей в index.json не меняются."""
import boot
from zonekit import *
import zonekit
from zoneinfo import buildings
OV=json.load(open('web/public/overrides.json'))['buildings'];INFO={}
for i,c,q in buildings((-9000,-3000,9000,12000)):zonekit.FP[i]=c;INFO[i]=q
H=lambda i:INFO[i]['height']
one=lambda g:max(pp(g),key=lambda q:q.area)   # самый большой кусок
LOW=-4.                                        # стены уходят в склон
# вид оси фасада: (доля ширины, доля низа, доля верха, глубина, балкон)
W1=(.5,.3,.82,.3,0);W2=(.68,.26,.84,.3,0);LO=(.86,.36,.95,1.1,0);BA=(.72,.12,.86,.35,1);GL=(.92,.06,.97,.22,0);SH=(.86,.12,.82,.45,0);X=None
def bays(a,b,z0,z1,n,step,kinds,mirror=True):
    """стена по осям: проёмы с откосами, у балконов — плита и экран"""
    a,b=A2(a),A2(b);L=np.hypot(*(b-a));m=max(1,round(L/step));st=L/m;fl=(z1-z0)/n;h=[];B=[]
    for k in range(m):
        t=kinds[int(abs(k-(m-1)/2) if mirror else k)%len(kinds)]
        if t is None or st<1.2:continue
        w,lo,hi,d,bal=t;h.append((d,[box(k*st+st*(1-w)/2,z0+(r+lo)*fl,k*st+st*(1+w)/2,z0+(r+hi)*fl) for r in range(n)],k))
        if bal:B+=[(k,r) for r in range(n)]
    for k in range(m):   # каждая ось — своя полоса: глубины разные
        p,q=a+(b-a)*k/m,a+(b-a)*(k+1)/m;t=next((u for u in h if u[2]==k),None);wall(p,q,z0,z1,[affinity.translate(g,-k*st) for g in t[1]] if t else [],t[0] if t else .3)
    f=Face(a,b,z0,z1)
    for k,r in B:
        u0,u1=(k+.08)/m,(k+.92)/m;z=z0+r*fl;f.box(u0,u1,z-.08,z+.12,0,1.25);f.box(u0,u1,z+.12,z+1.05,1.15,1.25)
        for u in(u0,u1-.1/L):f.box(u,u+.1/L,z+.12,z+1.05,0,1.15)
def belt(p,z,h=.5,o=.35):
    q=p.buffer(o,join_style=2);side(q,z,z+h);r=q.difference(p.buffer(-.05));flat(r,z+h);flat(r,z,False)
def crown(p,z,par=1.2,seed=1,house=2,units=3):
    """плоская кровля: парапет, лифтовые будки, агрегаты"""
    roof(p,z-par,par,.35);r=np.random.default_rng(seed);q=p.buffer(-3.2,join_style=2);e=np.array(p.minimum_rotated_rectangle.exterior.coords)
    d=max(zip(e[:-1],e[1:]),key=lambda s:np.hypot(*(s[1]-s[0])));a=math.degrees(math.atan2(*(d[1]-d[0])[::-1]));c=np.array(p.centroid.coords[0]);u=np.array([math.cos(math.radians(a)),math.sin(math.radians(a))]);L=np.hypot(*(d[1]-d[0]))
    for k in range(house):
        s=c+u*L*((k+.5)/house-.5)*.8;g=rect(*s,7,4.4,a)
        if q.buffer(1).contains(g):ext(g,z-par,z+2.);ext(g.buffer(.25,join_style=2),z+2.,z+2.25,True)
    for _ in range(units*6):
        b=q.bounds;s=(r.uniform(b[0],b[2]),r.uniform(b[1],b[3]));g=rect(*s,1.6,2.6,a)
        if units and q.contains(g) and all(math.dist(s,c+u*L*((k+.5)/house-.5)*.8)>6 for k in range(house)):hvac(*s,1.5,2.4,1.5,a,z-par);units-=1
def block(p,h,n,step=3.3,kinds=(W2,BA),end=(W1,X),G=4.2,short=17,piers=0,corn=.3,seed=1,house=2,units=3,shop=GL,mirror=True):
    """корпус: стеклянный первый этаж, этажи с проёмами, пояса, рёбра, кровля; грани короче short — торцы"""
    p=orient(p.simplify(.15));par=1.2;T0=h-.3
    for a,b in edges(p):
        L=math.dist(a,b);t=end if L<short else kinds
        if L<1.6:wall(a,b,LOW,T0);continue
        wall(a,b,LOW,.1);bays(a,b,.1,G,1,step*1.25,(shop,) if L>=short else (W1,X));bays(a,b,G,T0-1.,n-1,step,t,mirror);wall(a,b,T0-1.,T0)
        if piers and L>=short:
            m=max(1,round(L/step));f=Face(a,b,.1,T0)
            for k in range(0,m+1,piers):u=min(max(k/m,.3/L),1-.3/L);f.box(u-.3/L,u+.3/L,.1,T0,0,.5)
    side(p,T0,h)
    if corn:belt(p,G-.35,.4,corn);belt(p,h-.5,.5,corn)
    crown(p,h,par,seed,house,units)
def put(i,name,**m):c=fp(i).centroid;done(i,name,round(c.x,1),round(c.y,1),**m)
def simple(i,name,**k):block(fp(i),H(i),INFO[i]['levels'] or round(H(i)/3.3),seed=sum(map(ord,i)),**k);put(i,name)
# ==================== Толе би, 181: тёмный стеклянный подиум, белые рамы на синем стекле, верх отступает от улицы
i='w243524813';p=orient(fp(i));h=H(i);PD=11.5
for a,b in edges(p):
    wall(a,b,LOW,.1);f=Face(a,b,.1,PD);f.pane();f.rows([4.1,7.8],.35,0,.2);f.mull(1.6,.1,0,.16);L=f.L;g=Face(a,b,PD,h-3);g.pane(-.5);st=(h-3-PD)/12
    g.rows([PD+st*k for k in range(1,12)],.3,-.5,-.3);g.mull(1.5,.08,-.5,-.38)
    m=4 if L>35 else 2
    for k in range(m):   # рамы: пара вертикалей и ступенчатые перемычки
        c=(k+.5)/m;w=.36/m;g.box(c-w,c-w+.8/L,PD,h-3,-.5,.35);g.box(c+w-.8/L,c+w,PD,h-3,-.5,.35);g.box(c-.35/L,c+.35/L,PD+st*2,h-3-st,-.5,.35)
        for r in range(1,12):g.box(c-w if r%2 else c,c if r%2 else c+w,PD+r*st-.45,PD+r*st+.45,-.5,.3)
    g.box(0,1,h-4.4,h-3,-.5,.35);g.box(0,1,PD-.5,PD+.5,-.5,.45)
crown(p,h-3,1.4,3,0,6);q=affinity.translate(affinity.scale(p,.8,.42),0,4);ext(q,h-4.4,h);belt(q,h-.5,.5,.3);roof(q,h,.6,.3)
put(i,'Бизнес-центр, улица Толе би, 181')
# ==================== четыре башни: светлые и кирпичные пилоны на всю высоту, тёмный венец с отступом
for k,i in enumerate(('w1085059758','w1085059760','w1085059759','w472343336')):
    p=orient(fp(i));h=H(i);T0=h-3.4;n=20;G=4.6;fl=(T0-G)/n
    for a,b in edges(p):
        wall(a,b,LOW,.1);bays(a,b,.1,G,1,4.6,(GL,));bays(a,b,G,T0,n,2.75,(SH,));f=Face(a,b,.1,T0);m=round(f.L/2.75)
        for q in range(0,m+1,2):u=min(max(q/m,.42/f.L),1-.42/f.L);f.box(u-.42/f.L,u+.42/f.L,.1,T0+.9,0,.75)
        f.box(0,1,T0-.2,T0+.9,0,.75)
    q=p.buffer(-1.1,join_style=2);flat(p,T0+.2)
    for a,b in edges(q):bays(a,b,T0,h-.5,1,2.75,(GL,));Face(a,b,h-.5,h).pane(m=AUTO)
    belt(q,h-.45,.45,.5);crown(q,h,1.,k+4,1,6);put(i,f'Жилая башня, корпус {k+1}')
# ==================== жилые дома
B3=(BA,W2,W2)
simple('w1162132085','Жилой комплекс, 16 этажей',kinds=(BA,W2,W2,SH),house=4,units=8)
simple('w1165401134','Жилой дом, 13 этажей',kinds=(LO,X,LO),step=3.,piers=2,end=(W1,X))
simple('w1573646802','Жилой дом, 13 этажей',kinds=(BA,W2),step=3.4)
simple('w1573646795','Жилой дом, 15 этажей',kinds=(W2,SH,BA),step=3.2)
simple('w47427248','Панельный дом, 9 этажей',kinds=(W1,LO),end=(W1,LO),short=9,house=1,units=0,shop=W1,G=3.2)
simple('w1163843304','улица Гагарина, 133/9',kinds=(GL,W2),step=3.,piers=2,units=5)
simple('w1531246682','Дом у улицы Мустая Карима',kinds=(GL,),step=3.2,end=(SH,),units=2)
# ==================== Катаева, 218: последний этаж отступает, перед ним террасы
i='w1120729699';p=fp(i);h=H(i);q=p.buffer(-2.4,join_style=2);block(p,h-3.4,9,kinds=(BA,W2,W1),step=3.2,house=0,units=0)
for a,b in edges(orient(q)):bays(a,b,h-4.6,h-.4,1,3.4,(GL,));Face(a,b,h-.4,h).pane(m=AUTO)
belt(q,h-.4,.4,.6);crown(q,h,.9,8,3,6);put(i,'улица Катаева, 218')
# ==================== микрорайон Аккент: одиннадцать одинаковых домов, выступающая середина с дугой наверху
for i,no in(('w235925279',50),('w235925290',51),('w235925292',52),('w235925287',53),('w235925291',54),('w235925280',55),('w235925282',56),('w235925286',57),('w235925281',58),('w235925293',60),('w235925278',61)):
    p=orient(fp(i));h=H(i);block(p,h,17,kinds=(X,LO,BA,W2),end=(X,LO,BA,W2),step=3.2,G=3.6,seed=no,house=0,units=2,shop=W2)
    for a,b in edges(p):
        f=Face(a,b,0,h)
        for s in(-1,1):f.box(.5+s*1.7/f.L-.5/f.L,.5+s*1.7/f.L+.5/f.L,0,h+1.6,0,.7)
        f.box(.5-2.2/f.L,.5+2.2/f.L,h+.6,h+1.8,0,.9)
    c=p.centroid;e=list(edges(p))[0];a=math.degrees(math.atan2(e[1][1]-e[0][1],e[1][0]-e[0][0]));q=rect(c.x,c.y,13,7,a);ext(q,h-1.2,h+3.4);belt(q,h+3.,.4,.4);put(i,f'микрорайон Аккент, {no}')
# ==================== Сатпаева, 133: белые торцы, застеклённые лоджии
for i,s in(('w1019773243','133'),('w1019773244','133/1'),('w1019773249','133, секция 3'),('w1019773250','133, секция 4')):simple(i,'улица Сатпаева, '+s,kinds=(SH,W2,X),end=(X,W1,X,W1),short=14,step=3.1,house=1,units=5)
simple('w775961252','улица Сатпаева, 145',kinds=(BA,SH),end=(X,W2),short=7,step=3.,house=0,units=8)
# ==================== Nest Grand: кирпич, тёмные вертикали, светлые балконы
for k,i in enumerate(('w1464521381','w1464521380','w1464521379','w1464521378','w1464521375','w1464521376','w1464521377')):simple(i,f'ЖК Nest Grand, корпус {k+1}',kinds=(BA,X,SH,W2),end=(X,SH),step=2.9,piers=3,house=1,units=6)
# ==================== строящиеся дома: проёмы без остекления, на крыше выпуски арматуры
for i in('w1576388534','w1576388539'):
    p=orient(fp(i));h=H(i);side(p.buffer(-3,join_style=2),LOW,h-1)
    for a,b in edges(p):wall(a,b,LOW,.1);bays(a,b,.1,h,16,3.4,((.8,.12,.86,2.6,0),(.5,.3,.82,2.6,0)))
    flat(p,h);r=np.random.default_rng(int(i[-2:]))
    for s in np.arange(1,p.exterior.length,3.4):q=p.buffer(-.3).exterior.interpolate(s);beam([q.x,q.y,h],[q.x,q.y,h+r.uniform(.8,1.8)],.14)
    c=p.centroid;ext(rect(c.x,c.y,5,6,10),h,h+2.8);put(i,'Строящийся дом')
# ==================== корпус с жёлтой крышей, шесть этажей
simple('w469650346','Корпус 31/1',kinds=(W2,W2,SH),end=(W2,),step=3.1,piers=3,house=2,units=3,corn=.6)
# ==================== стилобат с детской площадкой на крыше и винтовым съездом
i='w1019778504';p=orient(fp(i));h=H(i)
for a,b in edges(p):wall(a,b,LOW,.6);bays(a,b,.6,h-.6,1,5,(SH,));wall(a,b,h-.6,h)
roof(p,h,.5,.3);rail([q for q in ccw(p.buffer(-.2).exterior.coords[:-1])],h+.5,1.1,2.4,True);c=p.centroid
for dx,dy,w,l in((-6,3,9,6),(7,-4,7,8)):ext(rect(c.x+dx,c.y+dy,w,l,30),h,h+.18)
ext(rect(c.x-6,c.y+3,2.2,2.2,30),h,h+2.2);beam([c.x-5,c.y+3.6,h+2],[c.x-1.6,c.y+5.6,h+.4],.7,.12);put(i,'Паркинг с площадкой на крыше')
# ==================== Саина, 80А: глухая пристройка с высоким парапетом
i='w436875940';p=orient(fp(i));h=H(i)
for a,b in edges(p):wall(a,b,LOW,.1);bays(a,b,.1,4.4,1,4.4,(GL,));bays(a,b,4.4,h-2.6,3,4.4,((.6,.3,.75,.4,0),X));wall(a,b,h-2.6,h);Face(a,b,h-2.6,h).rows([h-2.3,h-1.6,h-.9],.3,0,.22)
belt(p,4.1,.5,.8);roof(p,h-2.4,2.4,.5);hvac(p.centroid.x,p.centroid.y,2.4,5,1.7,20,h-2.4);put(i,'Саина, 80А')
# ==================== низкие павильоны: витрина, глубокий карниз, агрегаты на крыше
def pavilion(i,name,solid=False,a=0,units=5):
    p=orient(fp(i).simplify(.2));h=H(i)
    for s,t in edges(p):
        wall(s,t,LOW,.3)
        if solid and math.dist(s,t)>18:f=Face(s,t,.3,h-1);f.pane();f.mull(1.2,.14,0,.14)
        else:bays(s,t,.3,h-1.6,2 if h>8 else 1,3.4,(GL,));wall(s,t,h-1.6,h-1)
        Face(s,t,h-1,h).pane(m=AUTO)
    belt(p,h-1,1.,.55);crown(p,h,.8,len(name),0,units);put(i,name)
pavilion('w1215042344','Торговый центр на проспекте Серкебаева',units=9);pavilion('w1575372048','Кафе на улице Мустафина');pavilion('w761393772','Зал с тёмным фасадом',True)
simple('w1577416760','Учебный корпус, 4 этажа',kinds=(W2,W2,GL),end=(W2,X),step=3.2,short=9,house=1,units=5)
simple('r8312747','Учебный корпус, 3 этажа',kinds=(W2,),end=(W2,X),step=3.3,short=9,house=0,units=4,shop=W2)
# ==================== гостиница, Желтоксан, 181: три гранёные башни веером и низкий корпус с запада
i='w42648513';p=orient(fp(i));c=p.centroid;h=H(i);C=A2((c.x,c.y));B=lambda *q:one(p.intersection(Polygon([(c.x+u,c.y+v) for u,v in q])))
west=B((-60,-60),(-1,-60),(-1,-15),(-9,14),(-9,60),(-60,60));TW=[B((11,60),(-3,13.5),(22,13.5),(40,60)),B((13,14),(16,-9),(60,-16),(60,14)),B((-2,-14),(17,-14.5),(60,-22),(60,-70),(8,-60))]
hub=one(p.difference(shapely.union_all([west.buffer(.02),*[t.buffer(.02) for t in TW]])))
block(west,14.5,4,kinds=(W2,),end=(W2,X),step=3.6,house=0,units=9,seed=11);block(hub,30,8,kinds=(GL,),end=(GL,),step=2.4,house=1,units=2,seed=12)
for k,t in enumerate(TW):
    t=orient(t.simplify(.6));hh=(h,h-3,h)[k]
    for a,b in edges(t):
        L=math.dist(a,b);wall(a,b,LOW,hh) if L<3.2 else (wall(a,b,LOW,4.6),bays(a,b,4.6,hh-2.4,10,2.3,(GL,)),wall(a,b,hh-2.4,hh))
        if L>=3.2:f=Face(a,b,4.6,hh);f.rows([4.6+r*(hh-7)/10 for r in range(1,10)],.35,0,.25)
    belt(t,hh-.6,.6,.45);crown(t,hh,1.4,k+20,1,3)
q=rect(C[0]+45,C[1]-14,14,9,25);ext(q,5,5.6,True)
for s in(-1,1):lathe(C[0]+49+s*.5,C[1]-14+s*4,[(.35,-1),(.35,5)],10)
put(i,'Гостиница, Желтоксан, 181')
# ==================== второй проход: дома, проверенные по снимку Esri и панорамам улиц; виды осей подобраны по кварталам
def group(ids,names,**k):
    ids=ids.split();names=names if isinstance(names,(list,tuple)) else [names]*len(ids)
    for i,n in zip(ids,names,strict=True):simple(i,n,**k)
PAN=dict(kinds=(W1,LO),end=(W1,X),short=13,step=3.2,house=1,units=0,shop=W1,G=3.2)      # панельные дома
group('w41586502 w41586503 w41586504',['улица Жамбыла, 157','улица Жамбыла, 155','улица Жамбыла, 153'],kinds=(BA,W2,W2),end=(W1,X),short=13,house=1)
group('w37201938 w37201939 w37201937',['Дом 13','Дом 13А','Дом 13Б'],**PAN)
simple('w405355228','ЖК «Весна», улица Муканова, 159',kinds=(BA,W2,SH),end=(W2,X),short=15,piers=3)
simple('w237994845','улица Ашимова, 13',**PAN)
simple('w50654527','проспект Сейфуллина, 499А',kinds=(W2,BA,W2),end=(W2,X),short=14)
simple('w50654529','проспект Жибек Жолы, 131',kinds=(W2,BA,W2),end=(W2,X),short=14,house=1)
simple('w780156718','ЖК Exclusive Life, улица Наурызбай батыра, 111',kinds=(SH,W2,SH,GL),end=(W2,SH),short=15,piers=2,corn=.45,units=8)
group('w759964157 w759964156',['ЖК «Молодёжный», улица Шевченко, 85','ЖК «Молодёжный», второй корпус'],kinds=(BA,W2),end=(W2,X),short=15)
simple('w1116060181','улица Толе би, 189/3',kinds=(GL,W2),end=(GL,W2),step=3.,piers=1,units=10)
group('w491052875 w491052877',['Дом 121','Дом 123'],kinds=(W2,BA,W2),end=(W1,X),short=14,house=1)
simple('w50876609','улица Кожамкулова, 128',**PAN)
simple('w767513468','улица Муканова, 235',kinds=(BA,SH),end=(W2,X),short=14,house=1)
group('w1583875107 w1583875108 w1583875109','Жилой комплекс, 15 этажей',kinds=(GL,W2),end=(W2,X),short=15,piers=1,units=8,house=1)
simple('w1571894442','Жилой дом, 12 этажей',kinds=(BA,LO),end=(W2,X),short=14,house=1)
simple('w1576388538','Жилой дом, 16 этажей',kinds=(W2,BA),end=(W2,X),short=14,house=1)
group('w1576417939 w1576417940 w1576417941 w1576417942 w1576417943 w1576417944 w1576417945 w1574922714 w1574922715','Жилой квартал, 6 этажей',kinds=(W2,BA),end=(W1,X),short=14,house=1,units=2,shop=W2,G=3.6)
group('w1574423039 w1371162368 w1371162367','Жилой квартал, 5–6 этажей',kinds=(W2,LO),end=(W1,X),short=14,house=1,units=1,shop=W2,G=3.6)
group('w1574921382 w1574921383 w1574921384 w1574921390 w1574921391 w1574921392 w1574921393','Жилой квартал, 10 этажей',kinds=(W2,BA),end=(W2,X),short=14,house=1)
group('w1368459406 w1368459408',['улица Навои, 39, блок 16','улица Навои, 39, блок 14'],kinds=(W2,LO,BA),end=(W1,X),short=13,step=3.1,house=1)
group('w41505570 w41505571',['улица Улугбека, 58А','улица Улугбека, 58'],**PAN)
group('w1573646789 w1573646792','Жилой дом у улицы Кекилбайулы',kinds=(W2,SH),end=(W2,X),short=15,step=3.2,house=1)
simple('w1379292525','улица Сатпаева, 133/7, корпус 18',kinds=(LO,W2),end=(W1,X),short=14,house=1)
simple('w1576392683','Жилая башня, 11 этажей',kinds=(LO,SH),end=(W2,X),short=14,piers=2,corn=.6,house=1)
group('w1200655044 w806848835',['Жилой дом у проспекта Райымбека','проспект Райымбека, 206/12'],kinds=(GL,W2,BA),end=(LO,X),short=17,piers=2,house=1)
simple('w1445748773','Жилая башня, 11 этажей',kinds=(LO,X),end=(LO,X),short=14,house=1)
simple('w1574921399','Производственный корпус',kinds=(GL,),end=(W1,X),step=4.,shop=GL,house=0,units=2)
group('w1577416759 w1577416761','Клубный дом, 3 этажа',kinds=(SH,W2),end=(W2,X),step=3.6,house=0,units=4,G=4.,shop=SH)
simple('w1281985178','Склад, улица Кудерина, 41',kinds=(X,X,W1),end=(X,),step=5.,house=0,units=0,shop=X)
simple('w257444463','улица Ратушного, 86',kinds=(W2,),end=(GL,X),step=3.6,short=20,house=0,units=2,shop=W2)
simple('w1156548990','Производственный корпус',kinds=(X,),end=(X,),step=6.,house=0,units=0,shop=X)
group('w47427220 w47427219',['1-й микрорайон, 39','1-й микрорайон, 38'],**PAN)
simple('w230329214','3-й микрорайон, 53',kinds=(LO,W2),end=(W1,X),short=14,house=1)
group('w27082958 w27082556',['Дом 77','Дом 7'],**PAN)
simple('w752919739','Мамыр-1, 26',kinds=(GL,),end=(GL,),step=3.2,piers=2,units=8)
simple('w773742326','Жилой дом, 5 этажей',kinds=(SH,W2),end=(W2,X),short=15,house=1,shop=SH)
simple('w236299446','5-й микрорайон, учебный корпус',kinds=(W2,),end=(W2,),house=0,units=2,shop=W2)
simple('w27482288','улица Торайгырова, 27',kinds=(W2,LO),end=(W1,X),short=15,house=1)
simple('w589611407','Дом 4А',kinds=(W2,BA),end=(W2,X),short=16,house=1)
AUR=dict(kinds=(W2,LO,LO,W2),end=(LO,W1),short=16,step=3.2,piers=2,house=1,units=2)      # квартал у Каримова
group('w1091829288 w1091829292 w1091829291 w1091829290 w1019773223 w1091829295 w917448860 w1091829297 w253154631',['Жилой комплекс, 12 этажей']*4+['улица Каримова, 203','Жилой комплекс, 12 этажей','улица Тургута Озала, 192/1']+['Жилой комплекс, 12 этажей']*2,**AUR)
EG=dict(kinds=(W2,W2,BA),end=(W1,X),short=14,step=3.1,house=1,units=2)
group('w1019762041 w1019762039 w51822945 w1019762043 w1019762042 w1576384465',[f'улица Егизбаева, 5, корпус {k}' for k in(2,3,4)]+['улица Егизбаева, 3, корпус 5','улица Егизбаева, 3, корпус 9','улица Сатпаева, 82/1'],**EG)
group('w1573646772 w1085045807 w1162130651 w1573646773 w1573646776 w1573646778 w1578483132 w1578483136 w1085045811 w1578483134 w1085045792','Жилой квартал, 12–15 этажей',kinds=(LO,SH,W2),end=(W2,X),short=15,step=3.2,house=1,units=4)
simple('w1570612193','Жилой комплекс, 15 этажей',kinds=(SH,W2),end=(SH,W2),short=17,piers=2,house=1,units=5)
# ==================== третий проход: восток города, высоты по снимку Esri 2 ноября 2022
simple('w31514688','проспект Райымбека, 206Ж',**PAN)
group('w1156527765 w1277622041',['Производственный корпус','улица Торетай, 92а/8'],kinds=(X,X,W1),end=(X,),step=5.,house=0,units=0,shop=X)
simple('w51275791','проспект Абая, 52/1',kinds=(GL,W2),end=(W2,X),step=3.4,house=0,units=3)
group('w51276003 w51276047',['улица Муканова, 243','улица Шагабутдинова, 125'],**PAN)
simple('w51276020','DoubleTree by Hilton, низкий корпус',kinds=(W2,W2,GL),end=(X,W1),step=3.3,house=0,units=6,shop=GL)
simple('w51276100','улица Курмангазы, 107/1',kinds=(SH,W2,BA),end=(X,SH),short=16,piers=2,house=1,units=4)
simple('w51267883','улица Шевченко, 102',kinds=(BA,W2),end=(W2,X),short=14,house=1)
group('w51215765 w51215763',['улица Тимирязева, 2Б','улица Тимирязева, 2В'],kinds=(W2,BA,W2),end=(W2,X),short=15,house=1,units=2)
simple('w51215757','улица Каратаева, 38А',kinds=(SH,W2,BA),end=(W2,X),short=15,house=1,units=3)
simple('w288449571','улица Панфилова, 288',kinds=(GL,W2),end=(GL,X),step=3.2,house=0,units=4,shop=GL)
if __name__=='__main__':
    write()
