"""Площадь Республики: акимат, монумент Независимости, подземный центр «Алмалы» с навесами, две дуги торговых корпусов и парные башни.
Контуры — OSM, проверены по снимку Esri; ритм фасадов — по фотографиям, высоты мелких деталей — на глаз."""
import zonekit;zonekit.footprints('republic')
from districts.kits.republic import *
# ==================== акимат: главный корпус на север, два крыла, зал заседаний во дворе
C=(4356.,3870.);M=merge('r3244397','p643','p644','p645','p646','p647','p650','p651')
def office(p,H,n,att):   # высокие пилоны во всю высоту, утопленные окна, тяжёлый аттик с рельефом
    lo=low(C,p);G=1.;top=H-att;glazing(p.buffer(-.9,join_style=2),lo,H-.5)
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,lo,H);wall(a,b,lo,G)
        if L<5:wall(a,b,G,H);continue
        bays(a,b,G,top,n,3.3,[(.6,.24,.86,.6)]);wall(a,b,top,H);m=max(1,round(L/3.3))
        for k in range(m+1):
            u=min(max(k/m,.4/L),1-.4/L);f.box(u-.38/L,u+.38/L,G,top,0,.75);f.box(u-.62/L,u+.62/L,top-1.1,top,0,1.)
        for k in range(m):u=(k+.5)/m;f.box(u-1.05/L,u+1.05/L,top+.7,H-.7,.0,.22);f.box(u-.35/L,u+.35/L,top+1.1,H-1.1,.22,.42)
        f.box(0,1,top,top+.35,0,1.1);f.box(0,1,G-.3,G+.15,0,.9)
    belt(p,H-.35,.6,.9);roof(p,H,.9,.5)
office(M,26,7,3.6);boxes(M,26,3,7)
for i,s in(('p648',4),('p649',5)):p=fp(i);office(p,23.5,6,2.8);boxes(p,23.5,s,4)
p=solid(fp('p653'));lo=low(C,p);glazing(p.buffer(-.7,join_style=2),lo,16)
for a,b in edges(p):bays(a,b,lo,16,3,3.4,[(.5,.2,.85,.5)],2.5)
roof(p,16,.8);p=fp('p652');glazed(p,16,19.6,2.2,2);belt(p,19.6,.6,.7);roof(p,20.2,.6)
for i in('p654','p655'):p=fp(i);glazing(p.buffer(-.6,join_style=2),4,15);[bays(a,b,4,15,3,3.,[(.7,.2,.85,.4)],3) for a,b in edges(p)];flat(p,4,False);roof(p,15,.6)
e=[(a,b) for a,b in edges(M) if math.dist(a,b)>30];a,b=max(e,key=lambda s:s[0][1]+s[1][1]);f=Face(a,b,-3,26);f.box(.42,.58,3.,3.7,0,6.5)   # портал со стороны площади и флаг
for u in(.43,.47,.53,.57):q=f.at(u,0,5.8);ext(rect(q[0],q[1],.8,.8),-4,3)
q=f.at(.5,0,-4);beam([q[0],q[1],26],[q[0],q[1],38],.22);quad([q[0],q[1],35.6],[q[0]+3.6,q[1]+.3,35.6],[q[0]+3.6,q[1]+.3,37.8],[q[0],q[1],37.8]);quad([q[0],q[1],37.8],[q[0]+3.6,q[1]+.3,37.8],[q[0]+3.6,q[1]+.3,35.6],[q[0],q[1],35.6])
done('r3244397','Акимат города Алматы',*C,also=['p%d'%k for k in range(643,656)])
# ==================== монумент Независимости: стела с «Золотым воином» на крылатом барсе
C=X,Y=4335.4,4105.4
for r,h in((21.5,.15),(8,.45),(6.6,.85),(5.2,1.3)):lathe(X,Y,[(r,-1.6),(r,h),(0,h)],48,False)
sq=lambda w,a=0:ccw(rect(X,Y,w,w,a))
for w0,w1,z0,z1 in((3.9,3.7,1.3,3.4),(2.9,2.55,3.4,15.6),(2.55,2.3,15.6,17.4)):loft(sq(w0),sq(w1),z0,z1);flat(Polygon(sq(w1)),z1)
for z,w,h in((3.4,3.9,.4),(7.4,3.0,.3),(11.4,2.95,.3),(15.3,3.1,.45),(17.2,3.3,.5),(17.7,2.7,.7)):ext(rect(X,Y,w,w),z,z+h,True)
for a,b in edges(rect(X,Y,2.75,2.75)):   # тамги-медальоны на гранях
    f=Face(a,b,3.6,15.6)
    for z in(5.8,9.6,13.4):pan(a,b,Point(1.37,z).buffer(.95).difference(Point(1.37,z).buffer(.6)),0,.2);pan(a,b,box(1.27,z-.6,1.47,z+.6).union(box(.77,z-.1,1.97,z+.1)),0,.14)
with made(ACCENT):
    z=18.4;beam([X-2.3,Y,z+.9],[X+1.7,Y,z+1.3],1.05,1.15);beam([X+1.5,Y,z+1.4],[X+2.6,Y,z+2.2],.8);lathe(X+2.9,Y,[(0,z+1.9),(.55,z+2.3),(.5,z+2.7),(0,z+2.95)],10)   # барс
    for u,v in((-2,.4),(-1.6,-.4),(1.3,.4),(1.7,-.4)):beam([X+u,Y+v,z+.8],[X+u+(.9 if u>0 else -.7),Y+v,z-.2],.35)
    beam([X-2.3,Y,z+1],[X-3.7,Y,z+2.1],.22)
    for s in(-1,1):   # крылья
        w=[[X+.7,Y+s*.4,z+1.6],[X-.5,Y+s*.5,z+1.4],[X-1.9,Y+s*2.3,z+3.3],[X-.7,Y+s*2.,z+3.]];quad(*w);quad(*w[::-1])
    person(X,Y,z+1.6,6.);lathe(X,Y,[(.42,z+7.2),(.3,z+8),(.05,z+9.6),(0,z+9.7)],10);beam([X+.9,Y,z+5.6],[X+2.3,Y,z+6.6],.28);beam([X+2.3,Y,z+6.4],[X+2.3,Y,z+8.],.12)   # высокий шлем, рука с соколом
for x,y,h in((4325,4097,3.8),(4346.6,4098.6,3.8),(4344,4117.5,3.8),(4324,4116.5,3.8)):
    ext(rect(x,y,2.4,2.4,20),-1.6,1.5)
    with made(ACCENT):person(x,y,1.5,h)
    ext(rect(x,y+1.2,1.2,1.2),1.5,2.6)   # семья и всадники на низких постаментах
G=(4333.6,4109);t=np.radians(np.linspace(18,162,11))   # полукруглая стена с десятью рельефами
ring(*G,21.8,22.9,-2,2.5,40,16,164)
for k in range(10):
    P=lambda g:(G[0]+21.8*math.cos(g),G[1]+21.8*math.sin(g));a,b=P(t[k+1]-.03),P(t[k]+.03);f=Face(b,a,0,2.2);f=f if (f.n@(np.array(G)-f.a))>0 else Face(a,b,0,2.2);f.box(0,1,.35,2.15,-.1,.28)
    for u in(.18,.4,.62,.84):
        with made(ACCENT):f.box(u-.06,u+.06,.5,1.5+.35*((k+int(u*10))%2),.28,.45)
done('monument-independence','Монумент Независимости',*C)
# ==================== «Алмалы»: стеклянный купол, крылья-навесы и павильоны
C=X,Y=4343.4,4024.
ring(X,Y,9.6,11.2,-1.5,.9,48)
with made(TEAL):ball(X,Y,.7,9.6,5.6,40,20,6,10,.13)
ring(X,Y,14.6,15.2,-1.5,.5,48)
for i in('w1456902028','w1456902029'):   # перфорированный белый навес на стойках, под ним стена амфитеатра
    p=fp(i);ext(p.difference(p.buffer(-.9)),5.1,5.75,True);q=p.minimum_rotated_rectangle;yy=np.arange(p.bounds[1]+1.5,p.bounds[3]-1,1.5)
    for k,y in enumerate(yy):
        for s in pp(p.intersection(box(p.bounds[0]-1,y,p.bounds[2]+1,y+.38))):ext(s,5.25,5.6,True)
    m=[p.intersection(LineString([(p.bounds[0]-1,y),(p.bounds[2]+1,y)])) for y in yy[1::3]]
    for l in m:
        if l.is_empty or l.length<3:continue
        for u in(.18,.82):v=l.interpolate(u,normalized=True);lathe(v.x,v.y,[(.22,-3),(.22,5.2)],10)
for i in('w1456902026','w1456902025','w1456902021','w1456902023','w1456902024','w1456902022'):
    p=fp(i);glazing(p.buffer(-1.1,join_style=2),-3,4.6)
    with made(ACCENT):ribs(ccw(p.buffer(-1.1,join_style=2).simplify(.3)),-1.,4.6,.7,.25,.14)
    ext(p,4.6,5.5,True);flat(p.buffer(-1),5.52);boxes(p,5.5,int(i[-1]),2)
p=fp('w1456902027');glazed(p,-2,5.,1.4,2);flat(p,5.)
done('almaly','Центр «Алмалы»',*C,also=[f'w14569020{k}' for k in range(21,30)])
# ==================== дуги площади: цоколь-терраса, двухэтажные арки, ряды окон и стеклянный верх
def sea(f,*a):   # бирюзовые вставки и лента над крышей — второй цвет дома
    with made(ACCENT):f(*a)
def arc(ids,name,terr,also):
    p=merge(*ids);C=mid(p);lo=low(C,p);H=23.;glazing(p.buffer(-1.3,join_style=2),lo,H-.6)
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,lo,H);m=max(1,round(L/4.2));st=L/m;wall(a,b,lo,3.2)
        if L<5:wall(a,b,3.2,H-3.4)
        else:
            wall(a,b,3.2,11,[arch((k+.5)*st,3.9,st*.62,6.4,0.) for k in range(m)],1.1)
            for k in range(m):u=(k+.5)/m;sea(f.box,u-st*.31/L,u+st*.31/L,6.3,7.9,-1.1,-.6);sea(f.box,u-st*.31/L,u+st*.31/L,3.4,4.6,-1.1,-.6);f.box(u-.07/L,u+.07/L,3.9,10,-1.1,-.75)
            bays(a,b,11,H-3.4,2,st/2,[(.62,.16,.84,.6)]);h_=(H-14.4)/2
            for k in range(2*m):
                for r in(0,1):sea(f.box,(k+.2)/(2*m),(k+.8)/(2*m),11+r*h_+.16*h_,11+r*h_+.4*h_,-.6,-.35)
            for k in range(m+1):u=min(max(k/m,.5/L),1-.5/L);f.box(u-.42/L,u+.42/L,3.2,H-3.4,0,.55)
            f.box(0,1,10.9,11.3,0,.75)
    belt(p,H-3.4,.7,.9);q=p.buffer(-.7,join_style=2);glazed(q,H-2.7,H,2.1);belt(q,H,.45,.5);flat(q,H+.4);boxes(p,H+.4,len(name),9)
    for a,b in edges(orient(q)):   # экран над крышей: к монументу — бирюзовый с орнаментом, с других сторон белый
        f=Face(a,b,H,H+3);L=f.L;to=np.array([4335.,4040.])-(np.array(a)+np.array(b))/2;front=f.n@to>.35*np.hypot(*to)
        with made(ACCENT if front else WHITE):f.box(0,1,H+.4,H+3.,-.25,0)
    for i in terr:   # терраса со ступенями и ограждением
        t=fp(i);side(t,low(C,t),2.6);flat(t,2.6);r=ccw(t.buffer(-.3,join_style=2));rail(r,2.6,1.,2.4,True)
    done(ids[0],name,*C,also=also)
arc(('w1457790025','p681','p682'),'Дуга площади Республики, западный корпус',['p684'],['p681','p682','p684'])
arc(('w1457790024','p676','p677'),'Бизнес-центр «Республика»',['p679','p680'],['p676','p677','p679','p680'])
# ==================== парные башни: 14 этажей, лоджии уступами, над крышей кольцо вывески
def twin(i,core,podium,name):
    p=solid(fp(i));C=mid(p);lo=low(C,p);H=45.;G=5.;n=13;fl=(H-G)/n;s=p.simplify(.4)
    pd=fp(podium);side(solid(pd),low(C,pd),4.6);flat(solid(pd),4.6)
    glazing(p.buffer(-1.1,join_style=2),lo,H-.3)
    for a,b in edges(p):
        L=math.dist(a,b);bays(a,b,lo,G,1,3.,[(.7,.3,.9,.6)],2.2)
        if L<1.9:wall(a,b,G,H);continue
        f=Face(a,b,G,H);loggia=L>4.5;bays(a,b,G,H,n,3.1 if loggia else 3.6,[(.82,.34,.95,1.) if loggia else (.5,.26,.84,.4)])
        if loggia:
            for r in range(n):f.box(.03,.97,G+r*fl-.12,G+r*fl+1.05,0,.55)
    roof(p,H,1.,.35);q=fp(core);side(q,H,H+4.5);flat(q,H+4.5);r=q.buffer(.8);[sea(Face(a,b,H,H+12).box,0,1,H+5.6,H+11.2,-.4,0) for a,b in edges(orient(r.simplify(.3)))]
    for u in np.arange(0,r.exterior.length,3.2):v=r.buffer(-.25).exterior.interpolate(u);beam([v.x,v.y,H],[v.x,v.y,H+11.4],.22)
    done(i,name,*C,also=[core,podium])
twin('p685','w1457790026','p686','Башня на площади Республики, западная');twin('p687','w1457790027','p688','Башня на площади Республики, восточная')
