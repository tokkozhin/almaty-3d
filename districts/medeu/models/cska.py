"""ЦСКА в Самале-1: крытый теннисный манеж (1Г), корпус спортивного клуба армии (Сатпаева, 6Б) и грунтовые корты.
Контуры — OSM, крыши и корты — снимок Esri, фасады — фотографии на карточках Яндекс Карт и панорамы 2024 (cska.sources.json)."""
import zonekit;zonekit.footprints((4920,3840,5230,4120))
from districts.kits.bays import *
from zone_signs import sign
def gable(q,z,h,o=.7,skip=()):
    """двускатная крыша над четырёхугольником: конёк вдоль длинной стороны, свес o; skip — торцы без фронтона"""
    c=[np.array(p) for p in ccw(q.exterior.coords[:-1])]
    if math.dist(c[0],c[1])<math.dist(c[1],c[2]):c=c[1:]+c[:1]
    a,b,d,e=c;u=(b-a)/math.dist(a,b);v=(e-a)/math.dist(a,e);k=h/(math.dist(a,e)/2);P=lambda p,s,t:p+u*s*o+v*t*o
    A,B,D,E=P(a,-1,-1),P(b,1,-1),P(d,1,1),P(e,-1,1);r0,r1=(A+E)/2,(B+D)/2;lo_=z-k*o
    for t,m in((0,AUTO),(-.16,SILVER)):
        f=quads if t==0 else (lambda *g:[quad(*x[::-1]) for x in g])
        with made(m):f(([*A,lo_+t],[*B,lo_+t],[*r1,z+h+t],[*r0,z+h+t]),([*D,lo_+t],[*E,lo_+t],[*r0,z+h+t],[*r1,z+h+t]))
    with made(SILVER):[quad([*p,lo_-.16],[*q_,lo_-.16],[*q_,lo_],[*p,lo_]) for p,q_ in((A,B),(D,E))]
    for i,(p,q_) in enumerate(((b,d),(e,a))):
        if i not in skip:m=(p+q_)/2;T([[[*p,z],[*q_,z],[*m,z+h]]])
# ==================== манеж: высокий зал под синей кровлей, перед ним низкий входной корпус
hall=orient(fp('w240066536'));C=mid(hall);lo=low(C,hall);front=orient(fp('p840'));side_=orient(fp('p841'));hall=orient(Polygon([(5109.3,4048.2),(5181.4,4055.9),(5177.1,4094.3),(5104.2,4086.1)]));HE=8.2;HF=4.6
for a,b in edges(hall):
    L=math.dist(a,b);south=b[0]-a[0]>30;f=Face(a,b,lo,HE);k=max(1,round(L/6))
    wall(a,b,.5,HE,[] if south else [box((j+.25)*L/k,HE-2.1,(j+.75)*L/k,HE-1.1) for j in range(k)],.2)   # верхний ряд окон — оценка
    with made(STONE):wall(a,b,lo,.5)
    with made(SILVER):[f.box(j/k-.05/L,j/k+.05/L,.5,HE,0,.08) for j in range(1,k)]
gable(hall,HE,2.6)
E=list(edges(front));lf=low(C,front);Sf=max(E,key=lambda e:e[1][0]-e[0][0])
for a,b in E:
    L=math.dist(a,b)
    if inside(hall,a,b,.6):continue
    f=Face(a,b,lf,HF)
    with made(STONE):wall(a,b,lf,.25)
    if (a,b)==Sf:   # слева и справа от портика — витраж в бирюзовых рамах, над ним белая полоса
        x0,x1=.40*L,.62*L;facade(a,b,.25,3.1,1,f'F{x0:.2f} F{x1-x0:.2f} F{L-x1-9:.2f} c9',AUTO,GLASS,ACCENT);wall(a,b,3.1,HF)
        with made(ACCENT):f.box(0,1,3.05,3.25,0,.1);f.box((L-6.5)/L,(L-2.5)/L,1.3,2.8,0,.08)
        with made(PANE):f.box((L-6.3)/L,(L-2.7)/L,1.45,2.65,.08,.1)
        q=lambda u,o:tuple(f.at(u/L,0,o)[:2]);por=orient(Polygon([q(x0,0),q(x0,3.6),q(x1,3.6),q(x1,0)]))
        ext(por,3.2,HF+.35,True)
        with made(TERRACOTTA):f.box((x0+.1)/L,(x1-.1)/L,3.35,HF+.95,3.6,3.75)
        with made(TIMBER):[ext(rect(*q(u,3.2),.45,.45,5),lf,3.2) for u in np.linspace(x0+.4,x1-.4,4)]
        with made(CONCRETE):ext(orient(Polygon([q(x0-1.5,0),q(x0-1.5,5.2),q(x1+1.5,5.2),q(x1+1.5,0)])),lf,.12)
        sign(lambda u,z,o:f.at(u/L,z,o),'ЦСКА',(x0+x1)/2,3.75,1.,mat=SIGN_W,off=3.76,center=True)
    else:
        k=max(1,round(L/4));wall(a,b,.25,HF,[box((j+.3)*L/k,1.4,(j+.7)*L/k,2.6) for j in range(k)],.15)
with made(CONCRETE):flat(front.difference(hall),HF)
ext(front.difference(front.buffer(-.3)).difference(hall),HF-.05,HF+.3)
with made(METAL):[hvac(x,y,1.6,2.4,1.2,6,HF) for x,y in((5134,4046),(5157,4048.5))]
ls=low(C,side_)
for a,b in edges(side_):
    if not inside(hall,a,b,.6):L=math.dist(a,b);k=max(1,round(L/5));wall(a,b,ls,3.6,[box((j+.3)*L/k,1.2,(j+.7)*L/k,2.5) for j in range(k)] if L>5 else [],.15)
with made(GRAPHITE):flat(side_,3.6)
W=min(edges(hall),key=lambda e:e[0][0]+e[1][0]);f=Face(*W,lo,HE);L=f.L   # служебный вход с бирюзовым козырьком
with made(ACCENT):f.box(.72,.76,.3,2.6,0,.1);f.box(.7,.79,2.8,3.,0,1.5);f.box(.8,.9,1.3,2.5,0,.08)
done('w240066536','Теннисный центр ЦСКА',*C,also=['p840','p841'])
# ==================== корпус 6Б: светлая плитка, ленточные окна, синие скатные крыши
G={'w':[(4988.2,3943.1),(4929.7,3919.6),(4937.8,3899.8),(4996.2,3923.4)],'n':[(4988.2,3943.2),(4996.2,3923.4),(5049.3,3947.6),(5041.8,3965.)],'s':[(5013.6,3907.),(5022.5,3886.3),(5070.4,3906.4),(5061.1,3927.3)],'m':[(5004.6,3926.9),(5022.5,3886.3),(5031.2,3890.),(5013.3,3932.7)]}
Q={k:orient(Polygon(v)) for k,v in G.items()};U=orient(max(pp(shapely.union_all([q.buffer(.25,join_style=2) for q in Q.values()]).buffer(-.25,join_style=2)),key=lambda q:q.area).simplify(.35));C=(5012.,3925.);lo=low(C,U);z0=.9;HE=z0+7.
N=max((e for e in edges(U) if e[0][0]-e[1][0]>10),key=lambda e:math.dist(*e))
for a,b in edges(U):
    L=math.dist(a,b);f=Face(a,b,lo,HE);south=b[0]-a[0]>30 and a[1]<3895
    with made(STONE):wall(a,b,lo,z0)
    if L<4:wall(a,b,z0,HE);continue
    if south:   # к кортам выходит сплошной ряд высоких окон с белыми стойками
        facade(a,b,z0,HE,2,'c1.2 '+'W@P '*round(L/2.3)+'c1.2',AUTO,win=(1.35,2.3))
    else:
        k=max(1,round(L/12));facade(a,b,z0,HE,2,'c1. '+' '.join(['c.6 '+'W '*4+'c.6']*k)+' c1.',AUTO,win=(1.5,1.7));[f.box(0,1,z,z+.12,0,.07) for z in(z0+3.4,HE-.35)]
gable(Q['w'],HE,2.3,skip=(0,));gable(Q['n'],HE,2.3);gable(Q['m'],HE,1.9);gable(Q['s'],HE,2.3)
f=Face(*N,lo,HE);L=f.L;um=.45*L;q=lambda u,o:tuple(f.at(u/L,0,o)[:2])   # главный вход: лестница и козырёк из синего профлиста
with made(CONCRETE):[ext(orient(Polygon([q(um-6-.2*s,0),q(um-6-.2*s,3.4+.36*s),q(um+6+.2*s,3.4+.36*s),q(um+6+.2*s,0)])),lo,z0-.15*s) for s in range(7)]
with made(PANE):f.box((um-4.6)/L,(um+4.6)/L,z0+.05,z0+2.9,0,.1)
with made(ACCENT):
    ext(orient(Polygon([q(um-6,0),q(um-6,3.3),q(um+6,3.3),q(um+6,0)])),z0+3.1,z0+4.9,True);[f.box((um+u-.04)/L,(um+u+.04)/L,z0+3.1,z0+4.9,3.3,3.38) for u in np.arange(-5.8,6,.4)]
    [ext(rect(*q(um+u,3.),.3,.3,22),lo,z0+3.1) for u in(-5.7,-2.6,2.6,5.7)];[f.box((um+u-.05)/L,(um+u+.05)/L,z0,z0+2.9,.1,.16) for u in(-4.6,-3.,-1.5,0,1.5,3.,4.6)]
sign(lambda u,z,o:f.at(u/L,z,o),'СПОРТИВНЫЙ КЛУБ АРМИИ',um,z0+3.75,.55,mat=SIGN_W,off=3.4,center=True)
done('w228465133','Центральный спортивный клуб армии',*C,also=['p844'])
# ==================== грунтовые корты: ровная площадка по рельефу, разметка, сетки, зелёное ограждение
CC=(5125.,3907.);ZC=gz(*CC)
def courts(p,q,n=3):
    """p, q — середины крайних кортов блока (размеры и места — из данных карты), n — кортов в блоке"""
    p,q=np.array(p,float),np.array(q,float);d=(q-p)/math.dist(p,q);e=np.array([-d[1],d[0]]);A,B=p-d*9.-e*18.3,q+d*9.-e*18.3;D,E=B+e*36.6,A+e*36.6;c=[A,B,D,E]
    h=[gz(*p)-ZC for p in c];up=max(gz(*(A+(B-A)*s+(E-A)*t))-ZC-((h[0]*(1-s)+h[1]*s)*(1-t)+(h[3]*(1-s)+h[2]*s)*t) for s in np.linspace(0,1,13) for t in np.linspace(0,1,9))+.55   # выше зелёной площадки, которую рисует карта
    U_,V_=math.dist(A,B),math.dist(A,E)
    def P(u,v,z=0.):s,t=u/U_,v/V_;q=A+(B-A)*s+(E-A)*t;return[*q,(h[0]*(1-s)+h[1]*s)*(1-t)+(h[3]*(1-s)+h[2]*s)*t+up+z]
    strip=lambda u0,u1,v0,v1,z:[quad(P(u0+(u1-u0)*a/4,v0,z),P(u0+(u1-u0)*(a+1)/4,v0,z),P(u0+(u1-u0)*(a+1)/4,v1,z),P(u0+(u1-u0)*a/4,v1,z)) for a in range(4)]
    with made(TERRACOTTA):[strip(0,U_,V_*k/6,V_*(k+1)/6,0) for k in range(6)]
    with made(CONCRETE):[quad([*p[:2],p[2]-1.6],[*q[:2],q[2]-1.6],q,p) for p,q in loop([P(0,0),P(U_,0),P(U_,V_),P(0,V_)])]
    w=.09
    for k in range(n):
        m=U_*(k+.5)/n;v=V_/2
        with made(WHITE):
            for x in(-5.49,-4.12,4.12,5.49):strip(m+x-w,m+x+w,v-11.89,v+11.89,.03)
            for y in(-11.89,-6.4,6.4,11.89):x=5.49 if abs(y)>7 else 4.12;strip(m-x,m+x,v+y-w,v+y+w,.03)
            strip(m-w,m+w,v-6.4,v+6.4,.03);beam(P(m-6.3,v,1.),P(m+6.3,v,1.),.09,.12)
        with made(GRAPHITE):[beam(P(m+x,v,0),P(m+x,v,1.07),.1) for x in(-6.4,6.4)];[beam(P(m-6.3,v,z),P(m+6.3,v,z),.03) for z in(.2,.4,.6,.8)];[beam(P(m+x,v,.05),P(m+x,v,.95),.03) for x in np.arange(-5.6,6,.8)]
    with made(ACCENT):
        for a,b,M in(((.2,.2),(U_-.2,.2),U_),((U_-.2,.2),(U_-.2,V_-.2),V_),((U_-.2,V_-.2),(.2,V_-.2),U_),((.2,V_-.2),(.2,.2),V_)):
            q=lambda t,z:P(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z);k=round(M/3)
            for j in range(k):beam(q(j/k,0),q(j/k,3.),.09)
            for z in(.15,1.5,3.):beam(q(0,z),q(1,z),.06)
m1=next(i for i in FP if i.startswith('m30454'));m2=next(i for i in FP if i.startswith('m4dcc1'))
for a,b in(((5121.07,3930.79),(5154.37,3944.67)),((5136.3,3893.77),(5170.11,3907.87)),((5080.91,3870.03),(5114.65,3884.24))):courts(a,b)
done(m1,'Теннисные корты ЦСКА',*CC,also=[m2])
