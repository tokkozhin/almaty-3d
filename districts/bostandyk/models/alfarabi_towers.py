"""Высотные дома зоны: десять башен «Мега Тауэр», Capital Tower, R-House, Seven Hills, «Айгерим».
Контуры — OSM; башни «Мега Тауэр» 5–8 поставлены по снимку Esri, в OSM они сдвинуты. Высоты — из данных города, ритм окон и форма верха — на глаз по фотографиям."""
import zonekit;zonekit.footprints('alfarabi-west')
from districts.kits.alfarabi_west import *
from zone_signs import sign,on
# ==================== «Мега Тауэр»: квадрат со срезанными углами, на углах круглые эркеры-башенки, внизу каменный цоколь
WIN=(.42,.25,.82,.3);BAL=(.86,.34,.93,1.1)
def mega(id,x0,y0,name,H):
    S=25.6;c=(x0+S/2,y0+S/2);k=2.7;P=[(k,0),(S-k,0),(S,k),(S,S-k),(S-k,S),(k,S),(0,S-k),(0,k)];p=orient(Polygon([(x0+u,y0+v) for u,v in P]));T0=H-2.2;G=4.6;n=24
    for a,b in edges(p):
        long=math.dist(a,b)>6
        if long:
            fl=(T0-G)/n;ZB=G+3*fl;m=max(1,round(math.dist(a,b)/2.9))
            with made(TERRACOTTA):bays(a,b,G,ZB,3,2.9,[BAL,WIN,WIN,WIN]);bays(a,b,-2,G,1,2.9,[(.8,.32,.88,.5)])   # коричневый кирпич до пятого этажа
            with made(PLASTER):bays(a,b,ZB,T0,n-3,2.9,[BAL,WIN,WIN,WIN])   # кремовая плитка; персиковые простенки ниже — цвет стен дома из walls.json
            g=Face(a,b,-2,T0)
            for k in range(m):
                j=int(abs(k-(m-1)/2));u0,u1=(k+.27)/m,(k+.73)/m
                if j in(0,2) or k in(0,m-1):
                    for r in range(3,n):z=G+r*fl;g.box(u0-.12/m if j==0 else u0,u1+.12/m if j==0 else u1,z-.12*fl,z+(.3 if j==0 else .23)*fl,0,.2 if j==0 or k in(0,m-1) else .05)
            f=Face(a,b,-2,T0)
            for u in(-1.6,1.6):f.box(.5+u/f.L-.02,.5+u/f.L+.02,G,T0+1,0,.55)   # пилоны средней оси до карниза
            for u in(-.36,-.21,.21,.36):f.box(.5+u-.01,.5+u+.01,26.,T0-13,0,.18)
        else:
            with made(TERRACOTTA):wall(a,b,-2,G+3*(T0-G)/n)
            with made(PLASTER):wall(a,b,G+3*(T0-G)/n,T0)
    mat(PLASTER)
    for z,h,o in((G-.3,.6,.5),(G+3*(T0-G)/n-.3,.7,.55),(25.6,.8,.6),(T0-15.6,.5,.45),(T0-.5,.7,.8)):belt(p,z,h,o)
    side(p,T0,H);roof(p,T0,2.2,.5)
    for sx in(0,1):
        for sy in(0,1):   # угловые башенки: балконы полукругом, сверху парапет с зубцами и шатёр
            q=(x0+(1.9 if sx==0 else S-1.9),y0+(1.9 if sy==0 else S-1.9));z=T0-15.3;lathe(*q,[(.6,z-2.4),(2.3,z)],16);lathe(*q,[(1.75,z),(1.75,H+1)],16)
            for r in range(5):v=z+r*3.06;lathe(*q,[(1.75,v),(2.35,v),(2.35,v+1.05),(2.2,v+1.05),(2.2,v+.1),(1.75,v+.1)],16,False)
            lathe(*q,[(1.75,H+.6),(2.6,H+1),(2.6,H+1.5),(1.7,H+1.5),(1.5,H+2.2),(0,H+3.4)],16,False)
            for t in range(8):e=t*np.pi/4;ext(rect(q[0]+2.4*math.cos(e),q[1]+2.4*math.sin(e),.5,.5,math.degrees(e)),H+1.5,H+2.1)
    mat()
    m=lambda u0,v0,u1,v1,z,h:(lambda r:(ext(r,z,z+h),roof(r,z+h,.5,.35)))(box(x0+u0,y0+v0,x0+u1,y0+v1))
    m(4.8,9,20.8,16.6,T0,3.4);m(10.6,16.6,15,S-2.8,T0,3.4)   # Т-образная надстройка
    ext(box(x0+9.3,y0-2.4,x0+16.3,y0),3.6,4.1,True)
    for u in(9.7,15.9):ext(box(x0+u-.2,y0-2.2,x0+u+.2,y0-1.8),-2,3.6)
    if name[-1] in '34' and '1' not in name.split()[-1]:   # крышные вывески смотрят на Розыбакиева (панорама 2024)
        a,b=(x0+S+.2,y0+4),(x0+S+.2,y0+S-4);at=on(a,b)
        with made(METAL):[beam(at(u,H,-.1),at(u,H+5.2,-.1),.14) for u in np.linspace(.5,S-8.5,6)]+[beam(at(.2,z,-.1),at(S-8.2,z,-.1),.12) for z in(H+1.6,H+4.6)]
        if name[-1]=='3':logo(a,b,.1,.4,(3.4,H+4.2,3.2),(6.4,H+1.8,3.1))
        else:sign(at,'Coca-Cola',(S-8)/2,H+1.8,3.,'times',SIGN_R,center=True)
    done(id,name,*c)
for id,x,y,n,h in(('w253333286',-118.9,-187.3,1,80.7),('w253333289',-95.4,-153.2,2,80.6),('w253333283',-96.1,-75.4,3,80.5),('w253333285',-121.3,-41.9,4,80.3),('w253315389',-146.8,171,5,80.7),('w253315392',-121.7,206.2,6,81.2),('w253315396',-175.5,238.9,7,81.),('w405355227',-111.6,294.5,8,79.9),('w253315379',-63.1,269.,9,80.1),('w253315387',-30.4,294.2,10,80.5)):mega(id,x,y,f'Мега Тауэр, блок {n}',h)
# ==================== Capital Tower: стеклянная пластина с косым верхом, с юга шестиэтажный объём
SW,SE,NE,NW=[np.array(q) for q in((-103.6,381.8),(-72.4,383.1),(-73.9,419.6),(-105.1,418.3))];C=(-88.7,400.7)
Q=lambda s,t:tuple((SW*(1-s)+SE*s)*(1-t)+(NW*(1-s)+NE*s)*t)
rng=np.random.default_rng(4)
def glass(f,fl,z0,step=1.5):   # витраж: перекрытия и вертикальные рёбра вразбежку по этажам
    f.pane();top=min(f.za,f.zb);n=int((max(f.za,f.zb)-z0)/fl)
    f.rows([z0+k*fl for k in range(n+1)],.22,0,.14);m=max(2,round(f.L/step))
    for r in range(n):
        for k in range(m):
            u=(k+rng.choice([.0,.33,.66]))/m;w=.07/f.L;z=z0+r*fl
            if w<u<1-w and z+fl<f.top(u):f.box(u-w,u+w,z,z+fl,0,.3)
    f.box(0,.35/f.L,z0,f.za,0,.3);f.box(1-.35/f.L,1,z0,f.zb,0,.3)
t0=.37;K=[Q(0,t0),Q(1,t0),Q(1,1),Q(0,1)];ZT=[72.8,69.5,64.5,66.5]
for k in range(4):
    j=(k+1)%4;f=Face(K[k],K[j],4.6,ZT[k],ZT[j]);glass(f,3.95,4.6)
    g=Face(K[k],K[j],-2,4.6);g.pane(-.6);g.mull(2.6,.35,-.6,.05)
I=ccw(Polygon(K).buffer(-.5,join_style=2).exterior.coords[:-1]);near=lambda q:ZT[min(range(4),key=lambda k:math.dist(K[k],q))]
ZI=[near(q)-2 for q in I];cap(I,ZI)
for k in range(4):
    j=(k+1)%4;quad([*I[j],ZI[j]],[*I[k],ZI[k]],[*I[k],ZI[k]+2],[*I[j],ZI[j]+2]);q0,q1=min(K,key=lambda q:math.dist(q,I[k])),min(K,key=lambda q:math.dist(q,I[j]));quad([*q0,near(q0)],[*q1,near(q1)],[*I[j],near(q1)],[*I[k],near(q0)])
mat(WHITE)
w=Face(Q(0,1),Q(0,t0),4.6,66.5,72.8)   # белые балконы у северного края западной стены и три прорези под крышей
for r in range(14):z=8.5+r*3.95;w.box(.0,.13,z,z+1.25,0,1.3)
for z in(52.5,56.5,60.5):w.box(.6,.93,z,z+.35,0,.5);w.box(.6,.93,z+1.9,z+2.25,0,.5)
mat()
K2=[Q(0,0),Q(1,0),Q(1,t0),Q(0,t0)];p2=orient(Polygon(K2));HP=25.5
for k in(0,1,3):f=Face(K2[k],K2[(k+1)%4],4.6,HP);glass(f,4.1,4.6,1.3);g=Face(K2[k],K2[(k+1)%4],-2,4.6);g.pane(-.6);g.mull(2.6,.35,-.6,.05)
flat(p2,4.6,False);flat(Polygon(K),4.6,False);roof(p2,HP-1,1.05,.4);rail([Q(.04,.02),Q(.96,.02),Q(.96,t0-.02)],HP,1.1,2.)
ext(Polygon([Q(.05,.25),Q(.4,.25),Q(.4,t0),Q(.05,t0)]),HP-1,HP+2.8);hvac(*Q(.7,.2),3,6,1.8,2.4,HP-1);hvac(*Q(.55,.12),2.4,4,1.6,2.4,HP-1)
g=Face(Q(0,0),Q(1,0),0,5);g.box(.12,.88,4.7,5.1,0,2.6)   # козырёк входа на тягах
for u in np.linspace(.16,.84,7):beam(g.at(u,5.1,2.4),g.at(u,7.4,0),.09)
sign(g.at and (lambda u,z,o:g.at(u/g.L,z,o)),'SEASON',g.L*.6,HP+.6,1.6,'times',SIGN_O,center=True)
done('w773739602','БЦ Capital Tower',*C)
# ==================== R-House: светлые пилоны и тёмные ленты лоджий, два нижних этажа из камня
W1=(.5,.22,.86,.3);W2=(.8,.36,.94,1.2)
def rhouse(id,H):
    p=fp(id).simplify(.2);c=p.centroid;G=7.4;T0=H-1.6
    for a,b in edges(p):
        bays(a,b,G,T0,15,3.3,[W2,W1,None,W1,W2,W2,W1],3);L=math.dist(a,b);f=Face(a,b,-2,H)
        if L>3:
            with made(STONE):bays(a,b,-2,G,2,3.3,[(.74,.5,.92,.6)])
            m=max(1,round(L/3.3));fl=(T0-G)/15
            with made(GRAPHITE):   # тёмные ограждения лоджий сливаются в ленты
                for k in range(m):
                    if int(abs(k-(m-1)/2))%7 in(0,4,5):[f.box(k/m,(k+1)/m,G+r*fl-.15,G+r*fl+1.05,0,.55) for r in range(15)]
            for k in range(0,m+1,2):u=min(max(k/m,.3/L),1-.3/L);f.box(u-.28/L,u+.28/L,G,H+.9,0,.4)
        else:
            with made(STONE):wall(a,b,-2,G)
    side(p,T0,H)
    with made(STONE):belt(p,G-.3,.7,.8)
    belt(p,T0-3.4*1.0,.35,.55);belt(p,T0,.5,.6);roof(p,T0,1.6,.4);q=p.buffer(-4.5,join_style=2)
    if not q.is_empty:ext(q,T0,H+2.2);roof(q,H+2.2,.4,.3)
    boxes(p,T0,int(H*10),4);done(id,'ЖК R-House',c.x,c.y)
for i,h in(('w1165307925',69.8),('w1165307924',69.9),('w250274801',65.3),('w1576777759',63.9)):rhouse(i,h)
# ==================== Seven Hills: 13 этажей буквой П, высокие окна между пилястрами, выше крыши рама
p=fp('w1120792298').simplify(.6);c=(442,655);H=44.;G=4.8;T0=H-2
for a,b in edges(p):
    L=math.dist(a,b)
    S=max(1,round(L/20));A_,B_=np.array(a[:2]),np.array(b[:2])   # секции около 20 м: рыжие, каждая третья голубая; порядок секций — оценка по фото
    for s in range(S):
        with made((AUTO,ACCENT,AUTO)[s%3] if L>16 else PLASTER):bays(tuple(A_+(B_-A_)*s/S),tuple(A_+(B_-A_)*(s+1)/S),G,T0,12,3.6,[(.46,.12,.9,.3),(.62,.12,.9,.3)],2.6)   # кирпично-рыжие панели, светлые торцы, графитовые пилястры: панорама 2024, Серкебаева, 101
    if L<2.6:wall(a,b,-2,G);continue
    bays(a,b,-2,G,1,3.6,[(.84,.34,.9,.6)]);f=Face(a,b,-2,H);m=max(1,round(L/3.6))
    with made(GRAPHITE):[f.box((u:=min(max(k/m,.25/L),1-.25/L))-(w:=.22 if k%3 else .5)/L,u+w/L,G,H,0,.35 if k%3 else .6) for k in range(m+1)]
with made(GRAPHITE):side(p,T0,H);belt(p,G-.3,.6,.5);belt(p,H-.5,.55,.7)
roof(p,T0,2,.4)
mat(GRAPHITE)
for x,y in((374,641),(396,658),(420,660),(445,662),(470,664),(495,666),(514,640)):r=rect(x,y,9,5.5,5);ext(r,T0,H+2.6);roof(r,H+2.6,.4,.3)
done('w1120792298','ЖК Seven Hills',*c);mat()
# ==================== «Айгерим»: круглая башня с куполом между двумя дугами домов
C=(127,-692);O=np.array([137.,-700.3]);R=17.3;HW=57.;HT=68.;disc=Point(*O).buffer(R+.8)
LJ=(.84,.34,.93,1.1);WD=(.5,.24,.84,.3)
for ids in(('w364939586','w364939585'),('w364939583','w364939584')):
    p=max(pp(shapely.union_all([fp(i).buffer(.6,join_style=2) for i in ids]).buffer(-.6,join_style=2)),key=lambda g:g.area).simplify(.25);p=orient(p);G=8.6
    mat(PLASTER)
    for a,b in edges(p):
        if disc.contains(LineString([a,b]).interpolate(.5,normalized=True)):wall(a,b,-3,HW);continue
        for k in(0,1):   # у стыка с башней крыло сходится в острый клин: там глухая стена, иначе лоджии прорезают её насквозь
            q=(a,b)[k]
            if disc.buffer(1.5).contains(Point(*q)) and math.dist(a,b)>5:
                m=tuple(np.array(q)+(np.array((b,a)[k])-np.array(q))*3.6/math.dist(a,b))
                if k==0:wall(q,m,-3,HW);a=m
                else:wall(m,q,-3,HW);b=m
        bays(a,b,G,HW,16,3.5,[LJ,WD,WD],2.2);mat(TERRACOTTA);bays(a,b,-3,G,2,3.5,[(.76,.45,.88,.5)],2.2);mat(PLASTER)
    belt(p,G-.3,.7,.6);belt(p,HW-3.3,.3,.3);belt(p,HW-.2,.5,.6);roof(p,HW,1.2,.4);boxes(p,HW,len(ids[0])+int(p.area),6)
for x,y in((69.7,-728.),(83.5,-708.6),(101.4,-694.3),(155.4,-669.8)):   # купольные беседки на крыше
    lathe(x,y,[(2.7,HW-1),(2.7,HW+3.6),(3.1,HW+3.8),(3.1,HW+4.2)],20,False);lathe(x,y,[(2.8*math.cos(t),HW+4.2+2.5*math.sin(t)) for t in np.linspace(0,np.pi/2,8)],20);finial(x,y,HW+6.6,.5)
N=28;pt=lambda r,k:(O[0]+r*math.cos(2*np.pi*k/N),O[1]+r*math.sin(2*np.pi*k/N));tw=orient(Polygon([pt(R,k) for k in range(N)]));G=9.
for k in range(N):
    a,b=pt(R,k),pt(R,k+1)
    bays(a,b,G,HT-6,16,4,[LJ if k%4<2 else (.9,.1,.95,.25)]);wall(a,b,-3,G,[box(.45,1,3.4,4.4),box(.45,5.2,3.4,8.1)],.5)
    if k%2==0:ext(rect(*pt(R+.15,k),.9,.8,360*k/N),G,HT-4.4)
for z,h,o in((G-.4,.8,.7),(HT-6.4,.6,.8)):belt(tw,z,h,o)
flat(tw,HT-6);lathe(*O,[(R-2.6,HT-6),(R-2.6,HT-1.2),(R-1.6,HT-1),(R-1.6,HT-.4)],N,False)
for k in range(N):q=pt(R-2.4,k);beam([*q,HT-6],[*q,HT-1.2],.5)
flat(Point(*O).buffer(R-1.6,12),HT-.4);lathe(*O,[(12.4,HT-.4),(12.4,HT+2.6),(12.9,HT+2.7),(12.9,HT+3.2)],N,False);D=[(12.3*math.cos(t),HT+3.2+7.4*math.sin(t)) for t in np.linspace(0,np.pi/2,12)];lathe(*O,D,40)
for k in range(14):
    t=2*np.pi*k/14
    for (r0,z0),(r1,z1) in zip(D[:-2],D[1:-1]):beam([O[0]+(r0+.05)*math.cos(t),O[1]+(r0+.05)*math.sin(t),z0],[O[0]+(r1+.05)*math.cos(t),O[1]+(r1+.05)*math.sin(t),z1],.22)
finial(*O,D[-1][1]-.2,1.6)
done('w364939582','ЖК «Айгерим»',*C,also=['w364939583','w364939584','w364939585','w364939586'])
