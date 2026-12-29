"""Жилые комплексы зоны «Абая», у которых смотрел фото фасада. Контуры и высоты — OSM; ритм окон и венцы — на глаз, фотографии в проект не копировались.
Остальные дома зоны остаются обычными."""
import zonekit;zonekit.footprints('abay')
from districts.kits.abay import *
TAU=2*math.pi;G_=(.9,.1,.92,.25)   # G_ — сплошная стеклянная вертикаль
def full(g):g=g if g.geom_type=='Polygon' else max(pp(g),key=lambda q:q.area);return orient(Polygon(g.exterior))
def pods(*it):   # низкие части того же комплекса: [(id, высота)]
    def go(p,G,R):
        c=(p.centroid.x,p.centroid.y)
        for i,h in it:
            for q in pp(fp(i).difference(p.buffer(.05))):
                if q.area>30:low(c,orient(q.simplify(.5)),h,4.2,max(1,round(h/4.2)),[(.78,.12,.84,.35)])
    return go
def pillars(w,out,n=2,top_=.8):   # крупные вертикали у краёв стены на всю высоту
    def go(f,L,m,G,fl,nn,top):
        if L<9:return
        for k in range(n):c=(k+.5)/n;f.box(c-w/2/L,c+w/2/L,G,top+top_,0,out)
    return go
def both(*fs):
    def go(*a):[f(*a) for f in fs]
    return go
# ==================== Legenda и дома рядом: кирпич с бежевым, стеклянные торцевые вертикали
for i,h,n in((807148075,52.,16),(765629011,52.,16),(765629010,51.9,16),(1536533052,55.,17),(1144572582,52.2,16),(1144572581,52.,16),(765629012,51.8,16),(765629013,49.3,15),(765629015,49.1,15),(1144572583,49.,15),(807148076,49.,15),(807145266,49.,15),(765629016,49.,15)):
    house(f'w{i}','ЖК Legenda',h,n,[W,T_,W],3.3,pil=(3,.7,.35),belts=(3,n-2),bal=(6,2,1.1),deco=shafts(1,3.2,.7,1.6),crown='frame',ch=2.4)
# ==================== Riverside на Сатпаева
for i,h,n in((1455478075,56.,17),(1455478076,50.2,15),(1455478078,43.,13),(1455478077,32.7,10)):
    house(f'w{i}','ЖК на Сатпаева',h,n,[T_,W],3.4,pil=(2,.8,.45),belts=(3,n-1),bal=(4,1,1.1),crown='frame',ch=2.6)
# ==================== Bukhar Zhyrau Towers: четыре высотки на общем стилобате
def bzt(p,G,R):   # угловые пилоны выше кровли и вторая ступень
    q=p.buffer(-4,join_style=2);side(q,R-.2,R+3.6);roof(q,R+3.6,.7,.4)
    for x,y in ccw(p):ext(rect(x+(p.centroid.x-x)*.05,y+(p.centroid.y-y)*.05,2.2,2.2,-7),0,R+3.)
for i,h,pd in(('w1454936531',72.2,()),('w1454936533',71.5,(('p407',4.6),)),('w1454936537',71.5,(('p409',4.6),)),('p408',71.5,())):
    house(i,'Bukhar Zhyrau Towers',h,22,[G_,W,T_],3.5,p=full(fp(i)),pil=(3,.8,.5),belts=(2,12,21),bal=(5,2,1.1),extra=(lambda p,G,R,pd=pd:(bzt(p,G,R),pods(*pd)(p,G,R))))
# ==================== Tengiz Towers: квадратные башни с полукруглым стеклянным венцом
def tengiz(p,G,R):
    a,b=max(edges(p),key=lambda e:math.dist(*e));d=(np.array(b)-a)/math.dist(a,b);n_=np.array([-d[1],d[0]]);c=np.array([p.centroid.x,p.centroid.y]);r=8.6;N=12
    P=lambda k,v:[*(c+d*r*math.cos(k*math.pi/N)+n_*v),R+5.4*math.sin(k*math.pi/N)]
    for k in range(N):
        quad(P(k,-9),P(k,9),P(k+1,9),P(k+1,-9));T([[P(k,-9),P(k+1,-9),[*(c-n_*9),R]],[P(k+1,9),P(k,9),[*(c+n_*9),R]]])
        for v in(-9,-4.5,0,4.5,9):beam(P(k,v),P(k+1,v),.3)
    for k in range(1,N,2):beam(P(k,-9),P(k,9),.16)
for i,pd in(('w1455478128',(('p432',12.),)),('p430',()),('w1455478134',(('p433',10.2),)),('w1455478141',(('p435',10.2),)),('p434',())):
    house(i,'Tengiz Towers',62.5,19,[G_,W,W],3.4,p=full(fp(i)),pil=(2,.7,.4),belts=(2,18),bal=(4,3,1.),tops='none',extra=(lambda p,G,R,pd=pd:(tengiz(p,G,R),pods(*pd)(p,G,R))))
# ==================== «Жастар» и дома на Муканова: сдвоенные башни со скруглёнными эркерами и куполами
def crownd(r):
    def go(p,G,R):
        c=p.centroid;c=(c.x,c.y);lathe(*c,[(r,R-.2),(r,R+2.8),(r+.5,R+2.9),(r+.5,R+3.4)]+[(r*math.cos(a),R+3.4+r*.75*math.sin(a)) for a in np.linspace(0,math.pi/2,7)],24)
        for k in range(12):
            q=[(*(c[0]+(r*math.cos(a)+.04)*math.cos(k*TAU/12),c[1]+(r*math.cos(a)+.04)*math.sin(k*TAU/12)),R+3.4+r*.75*math.sin(a)) for a in np.linspace(0,1.4,5)];[beam(a,b,.14) for a,b in zip(q[:-1],q[1:])]
        finial(*c,R+3.2+r*.75,1.)
    return go
def parts(a,b):return full(U([fp(f'p{k}') for k in range(a,b+1) if f'p{k}' in FP]).buffer(.4,join_style=2).buffer(-.4,join_style=2))
for i,a,b,h,n in(('w51276004',249,255,66.,20),('w1370943063',256,262,66.,20),('w51275999',263,265,72.,22)):
    house(i,'ЖК «Жастар»',h,n,[W,T_],3.3,p=parts(a,b),pil=(4,.6,.3),belts=(2,n-2),rnd=1.6,bow=(17.,2.6),tops='none',extra=crownd(4.4))
for i,a,b in(('w1370943054',245,246),('w1370943055',247,248)):
    house(i,'Муканова, 241',62.5,19,[W,T_],3.3,p=parts(a,b),pil=(3,.6,.3),slabs=(.14,.3),belts=(2,17),rnd=1.4,bal=(4,1,1.),tops='none',extra=crownd(4.2))
# ==================== Novella, «Куат», Lamiya: скруглённые углы и волнистые лоджии
house('w776232525','ЖК Novella',46.,14,[T_,W,G_],3.4,rnd=3.,pil=(3,.8,.4),belts=(2,12),bal=(5,2,1.2),crown='frame',ch=2.6)
for i in(51268749,246799637,1368459360,1368459359):house(f'w{i}','ЖК «Куат»',46.,14,[W,T_],3.3,bow=(16.,2.8),belts=(2,13))
for i in(111,110,112):
    house(f'r18594{i}','ЖК Lamiya',43.,13,[T_,(.8,.1,.9,.35)],3.4,rnd=2.4,slabs=(.7,.45),belts=(2,),crown='slab',ch=2.4)
P0=fp('r18594108');C=(P0.centroid.x,P0.centroid.y);ho=U([fp(f'r18594{k}') for k in(110,111,112)]).buffer(.1)
for q in pp(P0.difference(ho)):
    if q.area>30:low(C,orient(q.simplify(.6)),9.3,4.4,2,[(.82,.08,.88,.4)])
finish('r18594108','ЖК Lamiya, стилобат',C)
# ==================== «Керемет»: кирпич и бежевая штукатурка, стеклянные вертикали, венец-рама
HI=dict([(f'w1369959{k}',(43.,13)) for k in(757,755,751)]+[(f'w1369959{k}',(52.,16)) for k in(748,750,749)]+[('w241001545',(52.,16)),('w767782447',(64.,20)),('w1369959744',(40.,12))]+[(k,(35.7,11)) for k in('w767782449','w1369959746','w1369959747')])
for i in[f'w1369959{k}' for k in(*range(744,745),*range(746,770))]+['w241001545','w767782447','w767782448','w767782449']:
    if i not in FP:continue
    h,n=HI.get(i,(32.7,10));house(i,'ЖК «Керемет»',h,n,[W,T_,W],3.4,pil=(4,.8,.35),belts=(3,n-1),bal=(5,2,1.),deco=shafts(1,3.,.6,1.5),crown='frame' if n>11 else 'par',ch=2.4)
