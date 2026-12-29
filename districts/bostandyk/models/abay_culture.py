"""Знаковые места зоны «Абая»: цирк, Центральный стадион, Дворец спорта, музей Кастеева, Дворец бракосочетания, Никольский собор, «Целинный», телевышка.
Контуры — OSM, сверены по снимку Esri 2025-10-23; ярусы, ритм окон и форма крыш — на глаз по фотографиям из открытых источников, высоты оценочные."""
import zonekit;zonekit.footprints('abay')
from districts.kits.abay import *
TAU=2*math.pi
def pol(c,r,t,z=None):p=(c[0]+r*math.cos(t),c[1]+r*math.sin(t));return p if z is None else[*p,z]
# ==================== цирк: два кольца под вогнутым шатром с «барабаном» наверху
C=(2051.9,4176.1);n=72
lathe(*C,[(31.2,-3),(31.2,4.6)],n,False);lathe(*C,[(31.2,4.6),(34.2,4.9),(34.2,6.1),(33.7,6.1),(33.7,5.5),(32.2,5.5)],n,False)   # стеклянный низ и балкон
lathe(*C,[(32.2,5.5),(32.2,10.6)],n,False);lathe(*C,[(32.2,10.6),(34.4,11.1),(34.4,14.8),(33.7,14.8),(33.7,14.1),(29.6,14.1)],n,False)
for k in range(n):   # стойки двух ярусов
    t=(k+.5)*TAU/n;big=k%2==0
    for r,z0,z1,w in((31.35,-2,4.7,.35),(32.45,5.5,10.8,.6 if big else .22)):ext(rect(*pol(C,r,t),.7 if big and r>32 else .3,w,math.degrees(t)),z0,z1)
    if big:ext(rect(*pol(C,33.9,t),1.1,.55,math.degrees(t)),5.,11.2)
for z in(1.9,8.):r=31.2 if z<5 else 32.2;lathe(*C,[(r,z-.1),(r+.14,z-.1),(r+.14,z+.1),(r,z+.1)],n,False)
prof=[(29.8,14.1),(29.8,14.9)]+[(29.8-24.8*s,14.9+7.6*(.55*s+.45*s**3)) for s in np.linspace(0,1,11)[1:]]   # вогнутый шатёр
lathe(*C,[prof[0],prof[1]],n,False);R=prof[1:]
for (r0,z0),(r1,z1) in zip(R[:-1],R[1:]):   # чешуя: каждый пояс граней сдвинут на полшага
    j=R.index((r0,z0));m=48
    for k in range(m):
        a,b,h=(k+.5*(j%2))*TAU/m,(k+1+.5*(j%2))*TAU/m,(k+.5+.5*(j%2))*TAU/m;e=.22;P,Q,S,V=pol(C,r0,a,z0),pol(C,r0,b,z0),pol(C,r1,h,z1),pol(C,r1,h+TAU/m,z1);M=pol(C,(r0*2+r1)/3,h,(z0*2+z1)/3+e)
        T([[P,Q,M],[Q,S,M],[S,P,M],[Q,V,S]])
for k in range(24):t=k*TAU/24;ext(rect(*pol(C,31.6,t),4.2,.35,math.degrees(t)),14.1,14.95)
lathe(*C,[(5,22.5),(4.2,23.6),(4.1,25),(4.7,26.3),(6,27.3),(6.1,27.9),(5.6,27.9),(4.4,26.6),(3.6,26.4),(0,26.4)],36)
for k in range(24):t=k*TAU/24;beam(pol(C,5,t,22.6),pol(C,4.2,t,24.9),.12)
for i in('p589','p590','p591'):g=fp(i);ext(g,3.6,4.5,True);[ext(disc(*q[:2],.25,8),-2,3.6) for q in g.exterior.coords[:-1:3]]
for i,h in(('p588',8.),('p586',11.),('p587',8.),('w1456279296',18.)):low(C,fp(i),h,4.,max(1,round(h/3.8)))
q=U([fp('p584').buffer(.05),fp('p585').buffer(.05)]);[ext(g,-3,h) for g,h in((q,15.),)]
for i in('p593','p594'):ext(fp(i),-3,3.)
finish('w1456279296','Казахский государственный цирк',C)
# ---- белая мачта с часами на площади
M=(2019.4,4217.4)
ext(disc(*M,5,24),-1,.7)
for k,h in((0,27.),(1,24.),(2,21.5)):
    p=pol(M,1.25,k*TAU/3+.4);beam([*p,0],[*p,h],.75);lathe(*p,[(.37,h),(0,h+1.6)],8)
for z,r in((13.5,2.6),(17.5,2.9),(20.,2.3)):lathe(*M,[(r*.8,z),(r,z+.25),(r,z+.8),(r*.8,z+.8),(0,z+.8)],20,False)
for k in range(3):t=k*TAU/3+.4+math.pi/3;p=pol(M,1.9,t);a=pol(p,1.3,t-math.pi/2);b=pol(p,1.3,t+math.pi/2);pan(a,b,Point(1.3,11.2).buffer(1.25,quad_segs=5),-.15,.15)
finish('circus-mast','Мачта с часами у цирка',M)
# ==================== Центральный стадион: чаша по контуру OSM, западная трибуна под навесом, мачты за восточной
C=(2608.4,4091.9);E=fp('r9099497');outer=Polygon(E.exterior);inner=[Polygon(r) for r in E.interiors];field=max(inner,key=lambda g:g.area).buffer(0) if inner else outer.buffer(-24);G=[.0]
far=lambda t,g:max([Point(*C).distance(Point(*q)) for q in (lambda x:[c for w in(x.geoms if hasattr(x,'geoms') else[x]) for c in w.coords])(LineString([C,pol(C,300,t)]).intersection(g.exterior)) ] or [0])
A=[k*TAU/144 for k in range(144)];ro=[far(t,outer) for t in A];ri=[]
for t,o in zip(A,ro):w=o-far(t,field);ri.append(w if 9<w<44 else np.nan)   # проходы и разрывы контура — по соседям
ri=np.array(ri);ok=np.flatnonzero(~np.isnan(ri));ri=np.interp(np.arange(144),np.r_[ok-144,ok,ok+144],np.tile(ri[ok],3));ri=[ro[k]-float(np.median([ri[(k+j)%144] for j in range(-3,4)])) for k in range(144)]
def top(t):   # восточная и западная трибуны выше торцевых
    c=abs(math.cos(t));return 8.6+4.6*max(0,min(1,(c-.55)/.2))
gate=lambda t:any(abs((t-g+math.pi)%TAU-math.pi)<.032 for g in(math.radians(60),math.radians(120),math.radians(-90),math.radians(-52),math.radians(-128)))
N=15;LO=-4
for k in range(144):
    t0,t1=A[k],A[k]+TAU/144;j=(k+1)%144;tm=(t0+t1)/2;gap=gate(tm);h0,h1=top(t0),top(t1)
    if gap:h0=h1=3.
    z=lambda s,h:1.4+(h-1.4)*s
    for m in range(N):
        s0,s1=m/N,(m+1)/N;P=lambda q,s,h:pol(C,(ri[k]+(ro[k]-ri[k])*s) if q==0 else ri[j]+(ro[j]-ri[j])*s,t0 if q==0 else t1,h)
        zz0,zz1=z(s1,h0),z(s1,h1);b0,b1=(z(s0,h0),z(s0,h1)) if m else(-1.5,-1.5)
        quad(P(1,s0,b1),P(0,s0,b0),P(0,s0,zz0),P(1,s0,zz1));quad(P(0,s0,zz0),P(0,s1,zz0),P(1,s1,zz1),P(1,s0,zz1))
    a,b=pol(C,ro[k],t0),pol(C,ro[j],t1);L=math.dist(a,b);H=min(h0,h1)   # наружная стена: арки между пилонами и парапет
    if gap:
        f=Face(a,b,LO,3.);f.pane();f.box(0,.12,3,10.5,-5,.8);f.box(.88,1,3,10.5,-5,.8);f.box(0,1,9.,10.5,-5,.8)
    else:
        wall(a,b,LO,H+1.1,[arch(L/2,-1.,L*.62,H-1.6,.1,6)],1.3);f=Face(a,b,LO,H+1.1);f.box(0,.14,LO,H+1.1,0,.55);f.box(0,1,H-.3,H+.25,0,.7);quad([*b,H+1.1],[*a,H+1.1],[*pol(C,ro[k]-.5,t0),H+1.1],[*pol(C,ro[j]-.5,t1),H+1.1]);quad([*pol(C,ro[j]-.5,t1),H],[*pol(C,ro[k]-.5,t0),H],[*pol(C,ro[k]-.5,t0),H+1.1],[*pol(C,ro[j]-.5,t1),H+1.1])
    if k%6==0 and not gap:   # лестницы между секторами
        for m in range(N):s0=m/N;r=ri[k]+(ro[k]-ri[k])*s0;d=(ro[k]-ri[k])/N;ext(rect(*pol(C,r+d*.25,t0),d*.5,1.1,math.degrees(t0)),z(s0,h0),z(s0,h0)+(h0-1.4)/N*1.5)
# навес: листы на ферме, два пилона с запада
W=[(2520,4084),(2523,4108),(2529,4129),(2535,4153)];I=[(2564.5,4014),(2561.5,4056),(2558,4099),(2555.5,4141)];W=[(2547,4006),(2531,4035)]+W;I=[(2565,4012),(2564,4034),(2561.5,4062),(2559.5,4086),(2557.5,4112),(2555.5,4141)]
mid=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(W,I)]
with made(ACCENT):
    for u,v in zip(range(5),range(1,6)):
        a,b,c,d=[*W[u],19.6],[*I[u],20.6],[*I[v],20.6],[*W[v],19.6];quad(a,b,c,d);e=[[q[0],q[1],q[2]-.35] for q in(a,b,c,d)];quad(*e[::-1]);quad(e[1],e[2],c,b);quad(e[3],e[0],a,d)
        for s in np.linspace(0,1,5)[:-1]:p,q=[np.array(x[u])*(1-s)+np.array(x[v])*s for x in(W,I)];beam([*p,19.8],[*q,20.9],.4)
B0=np.array(mid[0]);B1=np.array(mid[-1]);K=24
with made(WHITE):
    for s in range(K+1):   # пространственная ферма поверх навеса
        q=B0+(B1-B0)*s/K;nrm=np.array([(B1-B0)[1],-(B1-B0)[0]])/math.dist(B0,B1);p=[[*(q+nrm*1.6),21.],[*(q-nrm*1.6),21.],[*q,24.4]]
        beam(p[0],p[1],.22);beam(p[1],p[2],.22);beam(p[2],p[0],.22)
        if s:[beam(o,x,.38) for o,x in zip(old,p)];beam(old[0],p[2],.18);beam(old[1],p[2],.18)
        old=p
with made(ACCENT):
    for s in(.22,.8):
        q=B0+(B1-B0)*s
        for e in(-1.4,1.4):x=(2523.5 if s>.5 else 2531.5);y=q[1]+e;beam([x,y,-3],[x,y,25.5],.9);beam([x,y,25.5],[*q,23.5],.5);beam([x,y,14],[*q,21.],.4)
with made(ACCENT):
    for x,y in((2685,4155),(2696,4129),(2701,4055),(2695,4029)):   # осветительные мачты
        d=np.array([C[0]-x,C[1]-y]);d/=np.hypot(*d);s=np.array([-d[1],d[0]]);b=[np.array([x,y])+d*i+s*j for i,j in((-1.2,-1.2),(1.2,-1.2),(1.2,1.2),(-1.2,1.2))]
        for q in b:beam([*q,-3],[*(q*.35+np.array([x,y])*.65),33],.22)
        for h in np.arange(0,32,4.):
            for i in range(4):f=lambda q,h:[*(q*(1-.65*(h+3)/36)+np.array([x,y])*.65*(h+3)/36),h];beam(f(b[i],h),f(b[(i+1)%4],h+4),.12)
        a,e=np.array([x,y])-s*4.5+d*.6,np.array([x,y])+s*4.5+d*.6;f=Face(e,a,30,35);f.box(0,1,30,35,-.3,0)
        for i in range(7):
            for j in range(4):f.box(i/7+.03,i/7+.115,30.3+j*1.2,31.2+j*1.2,0,.25)
finish('r9099497','Центральный стадион',C)
# ==================== Дворец спорта имени Балуана Шолака: гранитный низ, белые объёмы с вертикальными пазами, вогнутый вход к Абая
C=(2803.5,4257.);A=At(*C,5.4);H=16.5
def grooved(p,h,z0,groups=()):   # глухой белый объём: плиты и пазы
    side(p,rise(C,p),h);roof(p,h,1.,.5)
    for a,b in edges(p):
        L=math.dist(a,b)
        if L<3:continue
        f=Face(a,b,z0,h+1)
        for z in np.arange(z0+2,h,2.):f.box(0,1,z,z+.1,0,.09)
        f.mull(3.2,.1,0,.09,z0)
hall=A.box(-28,-52,27,48);bt=rise(C,hall);side(hall,bt,H);roof(hall,H,.9,.6)
for s in(-1,1):   # длинные стены зала: рёбра
    x=27 if s>0 else -28;a,b=(A(x,-52),A(x,48)) if s>0 else(A(x,48),A(x,-52));f=Face(a,b,9,H);f.mull(4.5,.5,0,.55);f.rows([13.],.5,0,.3)
for p in(A.box(-28,48,-15.5,59.5),A.box(16,48,27.5,59.5)):   # пилоны у входа
    grooved(p,17.5,3.2);side(p.buffer(.25,join_style=2),bt,3.2);flat(p.buffer(.25,join_style=2),3.2)
    c=p.centroid;f=Face(A(*( -15.5,59.5) if c.x<C[0] else(27.5,59.5)),A(*(-28,59.5) if c.x<C[0] else(16,59.5)),3.2,17.5)
    for u in(.42,.5,.58):f.box(u-.02,u+.02,6,16.2,0,.35)
arc=[(-15.5,54),(-8,52.6),(0,52.1),(8,52.6),(16,54)]
for z0,z1,o in((11.2,17.2,3.2),(4.6,11.2,0)):   # вогнутый аттик с надписью и стекло под ним
    P=[A(u,v+o) for u,v in arc][::-1]
    for a,b in zip(P[:-1],P[1:]):
        f=Face(a,b,z0,z1);f.pane(m=AUTO if o else GLASS)
        if o:f.box(0,1,z1-.5,z1,0,.35);f.box(0,1,z0,z0+.6,0,.35);f.box(.12,.88,14.2,15.1,0,.15)
        else:f.mull(1.6,.12,0,.3);f.rows([6.2,7.8,9.4],.12,0,.2)
g=A.poly(*[(u,v+3.2) for u,v in arc],(16,48),(-15.5,48));flat(g,17.2);flat(g,11.2,False);ext(A.box(-15.5,48,16,52),bt,4.6)
for u in np.linspace(-12,12.5,6):ext(A.box(u-.6,55.5,u+.6,57),bt,4.8);
cp=[(u,58.+8.5*math.cos((u-.25)/17*math.pi/2)) for u in np.linspace(-15.5,16,13)]   # дугой изогнутый стеклянный козырёк
for (u0,v0),(u1,v1) in zip(cp[:-1],cp[1:]):
    a,b,c,d=[*A(u0,54),7.4],[*A(u1,54),7.4],[*A(u1,v1),5.2],[*A(u0,v0),5.2];quad(d,c,b,a);quad(*[[*q[:2],q[2]-.15] for q in(a,b,c,d)]);beam(c,d,.35);beam(a,d,.2)
    beam([*A(u1,54),7.4],c,.2)
for i,h in(('p709',11.),('p711',11.),('p710',11.)):p=fp(i);(grooved(p,h,3.) if i!='p710' else None);side(p.buffer(.2,join_style=2),bt,3.);flat(p.buffer(.2,join_style=2),3.)
s=A.box(-36,-54,44,-31.5).intersection(fp('w51275649').buffer(1));s=max(pp(s),key=lambda g:g.area);low(C,s,12.5,4.2,3)
for i in('p712','p713'):ext(fp(i),bt,3.)
boxes(A.box(-26,-50,25,46),H,44,5)
for k in range(5):ext(A.box(-13-k*.35,59.6,14+k*.35,66+k*.5),bt,1.2-k*.24)   # терраса и ступени перед входом
finish('w51275649','Дворец спорта имени Балуана Шолака',C)
# ==================== музей искусств имени Кастеева: зубчатые стены, щели верхнего света, ряды фонарей, стеклянная пирамида
C=(2230.5,3785.2);A=At(2228.1,3802.4,5.4);p=fp('p583');rings=[Polygon(r) for r in p.interiors];yard=max(rings,key=lambda g:g.area) if rings else Polygon()
body=orient(Polygon(p.exterior).difference(U([g for g in rings if g.area>60]) if [g for g in rings if g.area>60] else Polygon()));H=11.6;bt=rise(C,body)
if body.geom_type!='Polygon':body=max(pp(body),key=lambda g:g.area)
flat(body.buffer(-.4),H);ext(body.difference(body.buffer(-.4)),H-.05,H+.8);side(body,bt,H)
for a,b in edges(body):
    L=math.dist(a,b);f=Face(a,b,bt,H+.8)
    if L>.9:f.box(0,1,7.1,7.5,0,.12);f.box(0,1,H-.2,H+.8,0,.1)
    if L>4:f.mull(2.4,.12,0,.1,1.)
q=orient(body.simplify(2.2))   # верхний ряд узких окон между зубцами
for a,b in edges(q):
    L=math.dist(a,b)
    if L>14:f=Face(a,b,7.6,H-.3);m=int(L/3.1);[f.box((k+.36)/m,(k+.64)/m,8.1,H-.8,-.3,.35) for k in range(m)]
for i in list(range(504,582)):
    i=f'p{i}'
    if i not in FP:continue
    g=fp(i);c=g.centroid;ext(g,H,H+1.1);r=ccw([v[:2] for v in g.exterior.coords[:-1]]);loft(r,[(c.x+(x-c.x)*.25,c.y+(y-c.y)*.25) for x,y in r],H+1.1,H+2.4);flat(Polygon([(c.x+(x-c.x)*.25,c.y+(y-c.y)*.25) for x,y in r]),H+2.4)
g=fp('r418680');r=ccw([v[:2] for v in g.exterior.coords[:-1]]);c=(g.centroid.x,g.centroid.y);ext(g.buffer(.5,join_style=2),H,H+1.4);Z0,Z1=H+1.4,H+13.2   # пирамида: стекло, рёбра и горизонтали
for a,b in loop(r):
    T([[[*a,Z0],[*b,Z0],[*c,Z1]]]);beam([*a,Z0],[*c,Z1],.4)
    for s in np.linspace(0,1,12)[1:-1]:m=np.array(a)*(1-s)+np.array(b)*s;k=min(s,1-s)*2;e=np.array(a if s<.5 else b);w=(np.array(c)-e)*k+e;beam([*m,Z0],[*w,Z0+(Z1-Z0)*k],.14)
    for s in np.linspace(0,1,9)[:-1]:u,v=[np.array(x)*(1-s)+np.array(c)*s for x in(a,b)];beam([*u,Z0+(Z1-Z0)*s],[*v,Z0+(Z1-Z0)*s],.14)
beam([*c,Z1-.4],[*c,Z1+4],.12)
g=fp('p582');ext(g,3.9,5.6,True);b=g.minimum_rotated_rectangle.buffer(-1.6,join_style=2)   # навес главного входа на квадратных столбах
v=np.array(b.exterior.coords[:4])[:,:2]
for s in(0,.33,.66,1):
    for a,e in((v[0],v[1]),(v[3],v[2])):w=a+(e-a)*s;ext(rect(*w,1.1,1.1,5.4),bt,3.9)
finish('r418680','Музей искусств имени Кастеева',C)
# ==================== Дворец бракосочетания: круглый корпус, второй этаж за бетонной решёткой, верхний барабан
C=(2275.,4404.6);n=64
lathe(*C,[(15.6,-2),(15.6,3.6)],n,False);lathe(*C,[(15.6,3.6),(17.4,3.7),(17.4,4.6),(16.8,4.6),(16.8,8.8),(17.6,8.9),(17.6,10.2),(17.1,10.2),(17.1,9.7),(7.6,9.7)],n,False)
for k in range(n):
    t0,t1=k*TAU/n,(k+1)*TAU/n;a,b=pol(C,17.25,t0),pol(C,17.25,t1);f=Face(a,b,4.6,8.9);v=k%2   # решётка: уголки и перекладины вразбежку
    f.box(0,.1,4.6,8.9,-.2,.05);f.box(.1,1,4.9+v*.55,5.05+v*.55,-.2,.05);f.box(.45,.55,5.05+v*.55,6.5,-.2,.05);f.box(.1,.55,6.4+v*.3,6.55+v*.3,-.2,.05);f.box(.55,1,7.2-v*.4,7.35-v*.4,-.2,.05);f.box(.7,.8,7.3-v*.4,8.9,-.2,.05);f.box(.1,.7,8.2,8.35,-.2,.05)
    if k%2==0:ext(rect(*pol(C,15.7,t0),.4,.25,math.degrees(t0)),-2,3.6)
lathe(*C,[(7.6,9.7),(7.6,12.2),(8.1,12.3),(8.1,13.4),(7.6,13.4),(7.6,13),(0,13)],48,False)
for k in range(32):ext(rect(*pol(C,7.65,k*TAU/32),.3,.2,k*360/32),9.7,12.3)
A=At(*C,5.4);g=A.box(-5.2,-21.5,5.2,-15);ext(g,3.5,4.4,True)
for s in(-1,1):ext(A.box(s*5-.3,-21.3,s*5+.3,-15),-2,3.5);ext(A.box(s*8.2-2.4,-17.2,s*8.2+2.4,-16.6),-2,3.6)
for k in range(5):ext(A.box(-5.6-k*.35,-22-k*.4,5.6+k*.35,-15.5),-2,.1-k*.15)
finish('w1148828088','Дворец бракосочетания',C)
# ==================== Никольский собор: крыльцо, шатровая колокольня с запада, пятиглавие над средокрестием, глава над алтарём
C=(2928.6,5199.3);A=At(*C,5.6);bt=-2.
def gable_(u0,v0,u1,v1,z,h,o=.6,along=1):   # двускатная крыша; along=1 — конёк вдоль u
    if along:e=[(u0-o,v0-o),(u1+o,v0-o),(u1+o,v1+o),(u0-o,v1+o)];m=(v0+v1)/2;r=[(u0-o,m),(u1+o,m)]
    else:e=[(u1+o,v0-o),(u1+o,v1+o),(u0-o,v1+o),(u0-o,v0-o)];m=(u0+u1)/2;r=[(m,v0-o),(m,v1+o)]
    a,b,c,d=[[*A(*q),z] for q in e];p,q=[[*A(*x),z+h] for x in r];quad(a,b,q,p);quad(c,d,p,q);T([[d,a,p],[b,c,q]]);quad(d,c,b,a)
def onion(u,v,z,r,neck=1.):   # барабан, луковица и крест
    x,y=A(u,v);lathe(x,y,[(r*.62,z),(r*.62,z+1.6*neck),(r*.75,z+1.7*neck),(r*.75,z+1.9*neck),(r*.55,z+1.95*neck)],16);b=z+1.95*neck
    lathe(x,y,[(r*.55,b),(r*.92,b+r*.5),(r,b+r*.95),(r*.86,b+r*1.45),(r*.5,b+r*1.95),(r*.2,b+r*2.4),(r*.08,b+r*2.9),(0,b+r*3)],20)
    t=b+r*2.9;h=max(1.4,r*1.1);beam([x,y,t],[x,y,t+h],.12);d=np.array(A.f);[beam([*(np.array([x,y])-d*w),t+h*k],[*(np.array([x,y])+d*w),t+h*k],.1) for k,w in((.66,h*.27),(.84,h*.14))]
def nave(u0,v0,u1,v1,h,win=3.6,k=1):
    p=A.box(u0,v0,u1,v1);side(p,bt,h);side(p.buffer(.25,join_style=2),bt,1.7);flat(p.buffer(.25,join_style=2),1.7);belt(p,h-.7,.7,.35)
    for a,b in edges(p):
        L=math.dist(a,b);m=max(1,int(L/win))
        for i in range(m):   # окна с полукруглым верхом в белых наличниках
            c=(i+.5)*L/m;q=arch(c,2.9,1.2,2.9,.05,5);pan(a,b,q.buffer(.3,join_style=2).difference(q),0,.22);pan(a,b,q,-.1,.05)
        for c in(.25,L-.25):pan(a,b,box(c-.25,1.7,c+.25,h-.6),0,.18)
nave(-9,-6.5,14.5,6.5,8.);gable_(-9,-6.5,14.5,6.5,8,3.2);nave(0,-14,10,14,7.4);gable_(0,-14,10,14,7.4,3.,along=0)
nave(-5,-10.5,14,10.5,5.6);p=A.box(-5.6,-11.1,14.6,11.1);r=ccw([v[:2] for v in p.exterior.coords[:-1]]);i_=ccw([v[:2] for v in A.box(-3,-6,12,6).exterior.coords[:-1]]);loft(r,i_,5.6,7.8)
ap=A.poly(*[(14.5+4.2*math.cos(t),5*math.sin(t)) for t in np.linspace(-math.pi/2,math.pi/2,9)]);side(ap,bt,6);loft(ccw([v[:2] for v in ap.buffer(.4).simplify(.3).exterior.coords[:-1]]),[(A(14.4,0)[0]+(x-A(14.4,0)[0])*.15,A(14.4,0)[1]+(y-A(14.4,0)[1])*.15) for x,y in ccw([v[:2] for v in ap.buffer(.4).simplify(.3).exterior.coords[:-1]])],6,8.6)
ext(A.box(1.5,-3.6,8.7,3.6),9,12.4);belt(A.box(1.5,-3.6,8.7,3.6),12,.5,.3);onion(5.1,0,12.4,2.3)
for u,v in((1.6,-3.6),(8.6,-3.6),(1.6,3.6),(8.6,3.6)):onion(u,v,11.4,1.25,1.1)
onion(15.,0,8.2,1.3)
t=A.box(-15.6,-3.4,-8.8,3.4);side(t,bt,13.6);side(t.buffer(.25,join_style=2),bt,1.7);flat(t.buffer(.25,join_style=2),1.7)   # колокольня
for z in(6.6,10.4,13.2):belt(t,z,.5,.4)
for a,b in edges(t):
    L=math.dist(a,b)
    for z,h,w in((2.9,2.9,1.2),(7.5,2.3,1.1),(11.2,1.7,1.1)):q=arch(L/2,z,w,h,.05,5);pan(a,b,q.buffer(.28,join_style=2).difference(q),0,.22)
t2=A.box(-14.9,-2.7,-9.5,2.7);flat(t.buffer(.4,join_style=2),13.7)
for a,b in edges(t2):L=math.dist(a,b);wall(a,b,13.7,18.4,[arch(L/2,14.8,1.9,2.9,.05,6)],.5)
belt(t2,18.,.6,.55);r=ccw([v[:2] for v in t2.buffer(.6,join_style=2).exterior.coords[:-1]]);x,y=A(-12.2,0);loft(r,[(x+(a-x)*.24,y+(b-y)*.24) for a,b in r],18.5,23.6);onion(-12.2,0,23.4,1.35,1.)
g=A.box(-20.5,-3.6,-15.6,3.6);ext(g,bt,1.7);gable_(-20.5,-3.6,-15.6,3.6,5.6,2.2,.4);[ext(rect(*A(u,v),.5,.5,5.6),1.7,5.6) for u in(-20,-17.6) for v in(-3.1,-1.2,1.2,3.1)]
for k in range(9):ext(A.box(-20.5-(9-k)*.36,-3.2,-20.4,3.2),bt,1.7-(9-k)*.3)
for s in(-1,1):   # боковые крыльца поперечного нефа
    v0,v1=sorted((s*14,s*16.6));ext(A.box(3,v0,7,v1),bt,1.5);gable_(3,v0,7,v1,4.6,1.4,.3,0);[ext(rect(*A(u,s*16.2),.4,.4,5.6),1.5,4.6) for u in(3.3,6.7)]
finish('w27320454','Свято-Никольский собор',C)
# ==================== «Целинный»: белый каменный объём с прорезями, волнистая рифлёная стена под козырьком, стеклянный зал
C=(3013.6,5212.);A=At(*C,-175.4+180);p=fp('w27320455');b=[A.e@(np.array(v[:2])-A.o) for v in p.exterior.coords[:-1]];c_=[A.f@(np.array(v[:2])-A.o) for v in p.exterior.coords[:-1]];u0,u1,v0,v1=min(b)+.4,max(b)-.4,min(c_)+.4,max(c_)-.4;bt=-2.6;H=10.6
main=A.box(u0,v0,u1-9,v1);side(A.box(u0,v0+.0,u1-9,v1),bt,H);roof(main,H,.8,.5)
rng=np.random.default_rng(59)
for a,e in list(edges(main)):   # беспорядочные прорези в плитах
    L=math.dist(a,e);f=Face(a,e,bt,H+.8)
    if L<20:continue
    for z in(2.6,5.2,7.8):f.box(0,1,z,z+.05,0,.05)
    for _ in range(int(L/2.6)):
        u,z=rng.uniform(2,L-3),rng.uniform(1.4,9.4);w,h=((rng.uniform(.8,2.2),.22) if rng.random()<.6 else(.25,rng.uniform(.6,1.4)));pan(a,e,box(u,z,u+w,z+h),-.05,.16)
hall=A.box(u0+4,v0-.4,u0+30,v0+1);f=Face(A(u0+4,v0-.05),A(u0+38,v0-.05),bt,7.6);f.pane(.15);f.mull(2.2,.14,.1,.45);f.rows([1.,3.4,5.4],.14,.1,.35);f.box(0,1,7.4,8.2,0,1.6)
wv=[(u1-6.2+2.6*math.sin((v-v0)/(v1-v0)*TAU*1.15+.6),v) for v in np.linspace(v0+.5,v1-.5,130)]   # рифлёная волна к улице Масанчи
for k,((a0,b0),(a1,b1)) in enumerate(zip(wv[:-1],wv[1:])):
    o=.0 if k%2 else .32;quad([*A(a0+o,b0),bt],[*A(a1+o,b1),bt],[*A(a1+o,b1),H],[*A(a0+o,b0),H])
    e0,e1=(.32,0) if k%2 else(0,.32);q=[[*A(a0+e0,b0),bt],[*A(a0+e1,b0),bt],[*A(a0+e1,b0),H],[*A(a0+e0,b0),H]];quad(*(q if e1<e0 else q[::-1]))
top_=A.box(u1-9,v0,u1,v1);ext(top_,H-.05,H+.8,True)
for v in(v0,v1):ext(A.box(u1-9.2,min(v,v+(.6 if v==v0 else -.6)),u1-.2,max(v,v+(.6 if v==v0 else -.6))),bt,H)
up=A.box(u0+6,v0+9,u1-22,v1-4);side(up,H,H+4);roof(up,H+4,.4,.3);f=Face(A(u0+6,v0+9),A(u1-22,v0+9),H,H+4);f.mull(1.5,.12,0,.2)
for k in range(4):u=u0+12+k*7;hvac(*A(u,v1-9),2.2,4.5,1.7,5,H+4)
finish('w27320455','Центр современной культуры «Целинный»',C)
# ==================== телевышка на Желтоксан: решётчатая башня с площадками
C=(3907.4,4126.);A=At(*C,5.);w=lambda z:9.2*(1-z/60)**1.35+1.75 if z<60 else 1.75 if z<84 else .7
Z=[0,9,18,26,33,40,46,52,57,62,67,72,78,84];P=lambda z,i:[*A(*[(-1,-1),(1,-1),(1,1),(-1,1)][i%4]*np.array([w(z)]*2)),z]
for z0,z1 in zip(Z[:-1],Z[1:]):
    t=.62 if z0<33 else .4 if z0<60 else .28
    for i in range(4):
        beam(P(z0,i),P(z1,i),t);beam(P(z1,i),P(z1,i+1),t*.6);beam(P(z0,i),P(z1,i+1),t*.45);beam(P(z0,i+1),P(z1,i),t*.45)
        m=(np.array(P(z1,i))+P(z1,i+1))/2;z0<26 and beam(P(z0,i),m,t*.4)
for z in(33,57,72,84):s=w(z)+1.3;q=A.box(-s,-s,s,s);ext(q,z,z+.25,True);rail([v[:2] for v in q.exterior.coords[:-1]],z+.25,1.1,1.2,True)
for i in range(4):ext(rect(*P(0,i)[:2],2,2,5),-2,.6)
for z,r in((60,1.1),(63.5,.9),(69,1.)):   # тарелки
    for i in range(3):x,y,_=P(z,i);lathe(x,y,[(0,z),(r*.7,z+.1),(r,z+.45),(r,z+.55),(0,z+.55)],12)
lathe(*C,[(.7,84),(.7,97),(.4,97.2),(.4,106),(.12,106.3),(.08,110),(0,110)],12)
for z in np.arange(85.5,96,1.5):
    for i in range(4):t=i*TAU/4;ext(rect(*pol(C,1.05,t),.5,.7,math.degrees(t)),z,z+1.1,True)
finish('w1367659975','Телевышка на Желтоксан',C)
