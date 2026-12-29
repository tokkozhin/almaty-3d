"""Новые жилые комплексы зоны (после 2015 года) и соседние высотки. Контуры — OSM; ритм окон, пояса и форма верха — по фотографиям и панорамам;
высоты сверены по смещению крыш на снимке Esri 2025-10-23: у части домов на Розыбакиева этажность в OSM занижена."""
import zonekit;zonekit.footprints('alfarabi-west')
from districts.kits.alfarabi_west import *
W=(.5,.24,.84,.32);T_=(.56,.1,.9,.32);S_=(.34,.24,.84,.32);B_=(.8,.06,.92,.42)
def house(id,name,H,n,kinds,step=3.4,pil=None,belts=(),crown='par',bal=None,base=1,ribs_=None,slabs=None,rnd=0,bow=None,also=(),p=None,ch=2.2,seed=0,deco=None,look={}):
    """корпус: стена с окнами и пристроенные к ней ярусы.
    pil=(шаг в осях, ширина, вынос); belts — этажи поясов; bal=(каждая k-я ось, сдвиг, вынос) — балконы; base — этажей в стеклянном цоколе; deco(f,L,m,G,fl,nn,top) — своё на каждой стене; slabs=(вынос, высота) — поэтажные пояса; bow=(шаг, радиус) — эркеры"""
    M=lambda k:made(look.get(k,look.get('wall',AUTO)))   # look: облицовка частей — wall, base, pil, bal, belt, slab, top, bow; без неё — цвет стен дома из walls.json
    p=orient((p or fp(id)).simplify(.6));p=orient(p.buffer(-rnd).buffer(rnd,quad_segs=5)) if rnd else p
    c=p.centroid;C=(c.x,c.y);dz=[gz(*q[:2])-gz(*C) for q in p.exterior.coords];LO=min(dz)-1.5;G=min(max(dz),3)+.4+(3.9+3.5*(base-1) if base else .2);R=H-(ch if crown in('frame','slab','mans') else 1.1)
    n0=n-base;fl=(R-G)/n0;rng=np.random.default_rng(seed or int(''.join(k for k in id if k.isdigit())[-6:]));top=R-(2*fl if crown=='mans' else 0);nn=n0-(2 if crown=='mans' else 0)
    glazing(p.buffer(-.75,join_style=2),LO,top-.1 if crown=='mans' else R-.45);inside=p.buffer(-1.2)
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,LO,R);m=max(1,round(L/step));u=lambda k:min(max(k/m,.0),1.)
        if L<2.2:
            with M('wall'):wall(a,b,LO,top)
            continue
        k2=kinds if not callable(kinds) else kinds(rng,m);
        with M('wall'):bays(a,b,G,top,nn,step,k2)
        if base:   # витрины первого этажа
            with M('base'):wall(a,b,LO,G,[box((k+.12)*L/m,G-3.9-3.5*j,(k+.88)*L/m,G-.7-3.5*j) for k in range(m) for j in range(base)] if L>4 else [],.45)
            with M('belt'):f.box(0,1,G-.45,G+.05,0,.4)
        else:
            with M('base'):wall(a,b,LO,G)
        if pil:
            s,w,o=pil
            for k in range(0,m+1):
                if k%s==0 or k==m:
                    v=min(max(k/m,w/2/L),1-w/2/L)
                    with M('pil'):f.box(v-w/2/L,v+w/2/L,LO,top+(.0 if crown=='mans' else .6),0,o)
        if ribs_:f.mull(ribs_[0],ribs_[1],0,ribs_[2],G)
        if bal and L>7:
            s,o0,out=bal
            for k in range(m):
                if k%s!=o0:continue
                for r in range(1,nn):
                    z=G+r*fl;v0,v1=(k+.08)/m,(k+.92)/m;mat(look.get('bal',AUTO));f.box(v0,v1,z-.16,z+.02,0,out);f.box(v0,v1,z+.02,z+1.05,out-.07,out);f.box(v0,v0+.07/L,z+.02,z+1.05,0,out);f.box(v1-.07/L,v1,z+.02,z+1.05,0,out)
        mat()
        if deco and L>5:deco(f,L,m,G,fl,nn,top)
        if bow and L>bow[0]*.9:
            q=max(1,int(L/bow[0]))
            for k in range(q):
                e=f.at((k+.5)/q,0);mat(look.get('bow',AUTO));lathe(e[0],e[1],[(bow[1]*.3,G-1.2),(bow[1],G),(bow[1],R+.6),(bow[1]*.9,R+.6),(0,R+1.6)],14);mat()
                for r in range(n0+1):z=G+r*fl;lathe(e[0],e[1],[(bow[1],z-.12),(bow[1]+.14,z-.12),(bow[1]+.14,z+.12),(bow[1],z+.12)],14,False)
                for t in range(7):g=math.atan2(f.n[1],f.n[0])+(t-3)*.5;x,y=e[0]+(bow[1]+.05)*math.cos(g),e[1]+(bow[1]+.05)*math.sin(g);ext(rect(x,y,.12,.12),G,R+.6)
    if slabs:
        with M('slab'):
            for r in range(nn+1):belt(p,G+r*fl-slabs[1]/2,slabs[1],slabs[0])
    for k in belts:
        with M('belt'):belt(p,G+(k-base)*fl-.3,.6,.42)
    if crown=='mans':   # карниз и скошенная мансарда со слуховыми окнами
        belt(p,top-.35,.5,.9);q=p.buffer(-2.1,join_style=2);q=q if q.geom_type=='Polygon' else max(pp(q),key=lambda g:g.area);q=orient(q);flat(p.buffer(.3,join_style=2),top)
        for a,b in edges(p):
            d=np.array(b)-a;L=math.hypot(*d);d/=L;nr=np.array([d[1],-d[0]]);i0,i1=[tuple(np.array(min(q.exterior.coords,key=lambda v:math.dist(v[:2],e))[:2])) for e in(a,b)]
            with M('top'):quad([*a,top],[*b,top],[*i1,R],[*i0,R])
            for s in np.arange(2.6,L-2,3.6):
                m0=np.array(a)+d*s;g=orient(Polygon([m0-d*.85-nr*.1,m0+d*.85-nr*.1,m0+d*.85-nr*2,m0-d*.85-nr*2]));ext(g,top,top+2.5);ext(g.buffer(.18,join_style=2),top+2.5,top+2.75)
        roof(q,R-.1,.7,.35)
    elif crown=='slab':flat(p,R);glazing(p.buffer(-1.6,join_style=2),R,H-.5);ext(p.buffer(1.7,join_style=2),H-.5,H,True);[ext(rect(x,y,.35,.35),R,H-.5) for x,y in[p.buffer(-.4,join_style=2).exterior.interpolate(s).coords[0][:2] for s in np.arange(0,p.length,6)]]
    elif crown=='frame':   # открытая рама над кровлей: стойки и верхний пояс
        roof(p,R-.3,1.1,.35);i=p.buffer(-.25,join_style=2);o=i.difference(i.buffer(-.7,join_style=2));ext(o,H-.65,H,True)
        for s in np.arange(0,i.exterior.length,step):x,y=i.exterior.interpolate(s).coords[0][:2];ext(rect(x,y,.42,.42),R-.3,H-.6)
    else:roof(p,R-.1,1.2,.4)
    tz=R-.1 if crown!='slab' else H
    if crown!='mans' or p.area>300:
        b=p.minimum_rotated_rectangle.exterior.coords;ang=math.degrees(math.atan2(b[1][1]-b[0][1],b[1][0]-b[0][0]));q=p.buffer(-3.4)
        if not q.is_empty:
            q=max(pp(q),key=lambda g:g.area);N=max(1,min(5,round(p.area/480)));P=q.minimum_rotated_rectangle.exterior.coords;ax=max(((P[0],P[1]),(P[1],P[2])),key=lambda e:math.dist(*e));d=np.array(ax[1][:2])-np.array(ax[0][:2]);cc=np.array(q.minimum_rotated_rectangle.centroid.coords[0])
            for k in range(N):
                e=cc+d*((k+.5)/N-.5)
                if q.contains(Point(*e)):
                    ext(rect(*e,4.6,3.4,ang),tz,tz+2.7);ext(rect(*e,5.,3.8,ang),tz+2.7,tz+2.9);v=e+d/np.hypot(*d)*5
                    if q.contains(Point(*v)):hvac(*v,1.8,3.2,1.4,ang,tz)
    done(id,name,*C,also=list(also))
# ---- приёмы для отдельных фасадов
def shafts(n,w,out,rib=1.2,mt=AUTO):   # остеклённые вертикальные эркеры на всю высоту
    def go(f,L,m,G,fl,nn,top):
        if L<9:return
        for k in range(n):
            c=(k+.5)/n;h=w/2/L
            with made(mt):f.box(c-h,c+h,G,top,0,out)
            f.box(c-h-.12/L,c+h+.12/L,top,top+.35,0,out+.15)
            for q in range(nn+1):z=min(G+q*fl,top-.2);f.box(c-h-.05/L,c+h+.05/L,z-.12,z+.12,out,out+.12)
            for t in range(int(w/rib)+1):x=c-h+2*h*t/int(w/rib);f.box(x-.05/L,x+.05/L,G,top,out,out+.1)
    return go
def boxes(seed):   # выступающие рамы на 2–3 этажа вокруг пар окон
    g=np.random.default_rng(seed)
    def go(f,L,m,G,fl,nn,top):
        a,b=f.a,f.b;st=L/m
        for k in range(0,m-1,2):
            q=int(g.integers(0,2))
            while q<nn:
                h=min(int(g.integers(2,4)),nn-q);u0,u1,z0,z1=k*st+.1,(k+2)*st-.1,G+q*fl+.05,G+(q+h)*fl-.05
                holes=U([box((k+i+.5)*st-st*.25,G+(q+j+.24)*fl,(k+i+.5)*st+st*.25,G+(q+j+.84)*fl) for i in range(2) for j in range(h)])
                pan(a,b,box(u0,z0,u1,z1).difference(holes),0,.9);q+=h+int(g.integers(0,2))
    return go
def portals(f,L,m,G,fl,nn,top):   # высокие рамы нижних пяти этажей
    for c in np.arange(7,L-5,13):
        z=G+4*fl
        for u in(c-3.4,c+3.4):f.box((u-.6)/L,(u+.6)/L,G-3.9,z,0,1.)
        f.box((c-4)/L,(c+4)/L,z,z+1.1,0,1.)
# ==================== ЖК Comfort City: одиннадцать двадцатиэтажных башен, белые рамы и тёмные вертикали
for i,h in((1368459367,64.6),(1368459368,64.),(1368459369,64.),(1368459370,64.2),(1368459371,64.),(1368459372,64.4),(1368459373,63.9),(1368459374,64.1),(1368459375,64.3),(1368459376,63.6),(1146659093,64.3)):
    house(f'w{i}','ЖК Comfort City',h,20,[T_,(.7,.06,.92,.4)],3.3,pil=(2,.75,.5),belts=(2,19),crown='par',ribs_=None)
# ==================== ЖК Atria: ровная сетка окон, светлый низ, верх — открытая решётка
for i,h,n in((1080513964,55.4,15),(1080513965,57.,16),(1080513966,57.,16)):house(f'w{i}','ЖК Atria',h,n,[W],2.9,pil=(1,.42,.24),slabs=(.16,.3),belts=(3,),crown='frame',ch=3.2,look=dict(base=TRAVERTINE,belt=TRAVERTINE,slab=GRAPHITE))
# Amir, 4YOU, Estet и Element — в mega_housing.py
# ==================== ЖК Terra: тёмные вертикальные рёбра, высокие витрины и нависающая плита крыши
for i,h in((773739605,51.8),(773739606,51.8),(773739607,51.8),(1017547538,52.5),(1017547539,52.5)):house(f'w{i}','ЖК Terra',h,16,[T_,(.7,.08,.92,.4)],3.4,pil=(2,.9,.5),belts=(2,),crown='slab',ch=2.4,ribs_=(1.7,.14,.22),look=dict(base=TERRACOTTA,pil=GRAPHITE,belt=GRAPHITE))
# ==================== «Гагарин Парк»: три верхних этажа с карнизами и мансардой
for i,h in((691196197,41.3),(691196199,41.6),(691196202,42.4),(691196206,40.9),(691196208,41.2)):house(f'w{i}','ЖК «Гагарин Парк»',h,12,[W,B_,S_],3.3,pil=(3,.8,.4),belts=(2,9),crown='mans',ch=.7,bal=(3,1,.9),look=dict(wall=PLASTER,base=TERRACOTTA,pil=TERRACOTTA,bal=GRAPHITE,belt=PLASTER,top=AUTO))
# ==================== «Комфорт» на Серкебаева 309: длинные лоджии под мансардой
house('w506117421','ЖК «Комфорт»',37.7,10,[W,B_],3.6,pil=(4,.9,.35),belts=(2,),crown='mans',ch=.7,bal=(2,1,1.),look=dict(base=STONE,pil=WHITE,bal=GRAPHITE,belt=WHITE,top=TERRACOTTA))
# ==================== «Вавилон»: два изогнутых корпуса с эркерами на всю высоту вокруг двора, снизу торговая галерея
r=fp('r7382775');side(r,-7,5.4);roof(r,4.6,1.1,.4)
for a,b in edges(r):
    L=math.dist(a,b)
    if L>3:   # витрины и окна трёх ярусов между пилонами (панорама 2024)
        f=Face(a,b,-7,5.4);f.mull(4.,.5,0,.3);f.rows([3.9],.4,0,.4);m=max(1,round(L/4.))
        for k in range(m):
            for z0,z1,q in((-5.6,-2.7,SHOP),(-1.4,.4,PANE),(1.7,3.4,PANE)):
                with made(q):f.box((k+.2)/m,(k+.8)/m,z0,z1,0,.08)
done('r7382775','ЖК «Вавилон», галерея',103,300)
for i,h in((1274661902,46.6),(1274661903,45.4)):house(f'w{i}','ЖК «Вавилон»',h,13,[S_,W],3.1,belts=(2,12),bow=(13.6,3.1),crown='par',look=dict(base=TRAVERTINE,bow=CLEAR,belt=TRAVERTINE))
# ==================== «Верный»: белые горизонтальные балконы лестницей
house('w902014103','ЖК «Верный»',41.8,12,[(.8,.2,.86,.4)],3.4,slabs=(1.15,.22),pil=(4,.5,1.2),belts=(1,),crown='slab',ch=1.6,look=dict(wall=WHITE,base=GRAPHITE,pil=SILVER,slab=WHITE))
# ==================== Braun: пара тёмных стеклянных башен с открытой рамой наверху
for i,h in((760698650,49.4),(760698651,50.8)):house(f'w{i}','ЖК Braun',h,14,[(.84,.14,.9,.3)],2.8,ribs_=(1.4,.13,.3),pil=(4,.7,.55),slabs=(.12,.25),crown='frame',ch=4.4,look=dict(base=GRAPHITE,pil=GRAPHITE,slab=GRAPHITE))
# ==================== «Клубный дом 44»; «Сезам» — в sezam.py, «Шахристан» — в shakhristan.py
house('w1192378705','Клубный дом 44 (строится)',64.,18,[(.74,.12,.9,.42)],3.4,pil=(1,.6,.5),slabs=(.5,.45),crown='frame',ch=5.,look=dict(base=TRAVERTINE,pil=PLASTER,slab=PLASTER))
# ==================== остальные дома, по панорамам 2024 года
# «Реал Алматы»: полукруглый угол с ленточными окнами, пятиэтажные порталы
house('w249911422','ЖК «Реал Алматы»',33.9,11,[W,S_,B_],3.3,belts=(1,5),bal=(6,2,1.1),crown='par',deco=portals,look=dict(base=TERRACOTTA,bal=TERRACOTTA,belt=TERRACOTTA))
OUT_=(558.6,-104.4);lathe(*OUT_,[(6.9,-2),(6.9,32.8),(7.2,32.8),(7.2,33.6),(0,33.6)],36)
for k in range(10):z=4.3+k*2.85;lathe(*OUT_,[(6.9,z-.1),(7.25,z-.1),(7.25,z+1.05),(6.9,z+1.05)],36,False)
c=fp('w249911422').centroid;done('w249911422-corner','ЖК «Реал Алматы», угол',c.x,c.y)
# Хусаинова: бежевые корпуса с бирюзовыми стеклянными вертикалями
for i,name,h,n in((250274811,'Хусаинова, 225, южный корпус',46.8,14),(250274813,'Хусаинова, 225, северный корпус',46.,14),(250274798,'Хусаинова, 225',49.9,15)):
    house(f'w{i}',name,h,n,[S_],3.6,belts=(3,),crown='par',also=['w1165307921'] if i==250274811 else [],deco=lambda f,L,*a:shafts(max(1,round(L/16)),4.2,.7,mt=TEAL)(f,L,*a),look=dict(base=STONE,belt=TRAVERTINE))
# Навои, 200: светлые стойки группами на тёмном фоне, поднятые над кровлей
for i,k,h in((1165345805,3,40.3),(1165345806,2,40.),(1165345807,1,42.3)):house(f'w{i}',f'Навои, 200/{k}',h,12,[T_,W],3.,pil=(1,.55,.45),slabs=(.12,.3),belts=(3,),crown='frame',ch=2.8)
# Серкебаева, 76: каменный низ, лоджии посередине, мансарда
house('w253306786','ЖК Sandel',30.6,10,[W,S_],3.2,belts=(2,7),base=2,crown='mans',ch=.7,bal=(3,0,.9))
# Серкебаева, 72: выступающие рамы на два-три этажа вразбежку над стеклянным первым этажом
house('w253306754','ЖК Gagarin Terrace',29.5,9,[W],3.1,crown='par',deco=boxes(72))
# Розыбакиева, 283а и 283/1: белый камень, по два остеклённых эркера, рама венца
for i,k in((51917609,'283/1'),(502481841,'283а')):house(f'w{i}',f'Розыбакиева, {k}',43.2,13,[S_],3.2,belts=(2,12),base=2,crown='par',deco=lambda f,L,*a:shafts(2 if L<26 else 3,2.6,.9)(f,L,*a))
# Розыбакиева, 233: двухэтажный особняк с шатровой крышей
q=box(121.5,459,143,483);c=q.centroid;house('w250274799','Розыбакиева, 233',7.6,2,[W],3.4,p=q,base=0,belts=(1,),crown='par',ch=.6)
e=ccw(q.buffer(1,join_style=2));flat(q.buffer(1,join_style=2),6.6,False);loft(e,[(c.x+(x-c.x)*.2,c.y+(y-c.y)*.3) for x,y in e],6.6,11.2);flat(Polygon([(c.x+(x-c.x)*.2,c.y+(y-c.y)*.3) for x,y in e]),11.2)
ext(box(142.8,469,146.5,474),0,.7);ext(box(143,468.6,146.8,474.4),3.6,3.9,True)
for y in(469,474):ext(rect(146.3,y,.35,.35),.7,3.6)
done('w250274799-roof','Розыбакиева, 233, крыша',c.x,c.y)
