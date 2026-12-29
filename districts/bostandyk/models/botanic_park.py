import zonekit;zonekit.footprints((1440,1400,2420,2740))
from zonetools import *
# Ботанический сад, парковые сооружения: перголы, амфитеатр у пруда, японский сад, сакский курган, арка. Источники — botanic_garden.sources.json
pole=lambda x,y,z0,z1,r=.09,n=8:lathe(x,y,[(r,z0),(r,z1)],n)
# ---------- южная пергола, 118 м: белёная решётка на парах колонн, прямой и наклонной; под ней лежаки
A=[(2214.4,1573.4),(2253.2,1581),(2288.7,1606.2),(2317.6,1613.5)];C=(2264,1590);zc=gz(*C);LN=LineString(A);n=round(LN.length/.95)
nrm=[]
for k in range(n+1):
    s=LN.length*k/n;p,q=LN.interpolate(max(0,s-3)),LN.interpolate(min(LN.length,s+3));d=np.array([q.x-p.x,q.y-p.y]);d/=np.hypot(*d);o=LN.interpolate(s);nrm.append((np.array([o.x,o.y]),d,np.array([-d[1],d[0]])))
Z=np.array([gz(*o)-zc for o,_,_ in nrm]);Z=np.convolve(np.pad(Z,8,'edge'),np.ones(17)/17,'valid')
P=lambda k,v,z:(*(nrm[k][0]+nrm[k][2]*v),Z[k]+z)
top=lambda v:3.75-v*.16
with made(PLASTER):
    for k in range(n+1):beam(P(k,-2.25,top(-2.25)),P(k,2.25,top(2.25)),.07,.34)
    for v in np.linspace(-2.1,2.1,6):
        for k in range(0,n,3):j=min(n,k+3);beam(P(k,v,top(v)),P(j,v,top(v)),.07,.34)
    for k in range(2,n,5):limb(P(k,.95,-.4),P(k,.95,top(.95)-.1),.14,.14,8);limb(P(k,.35,-.4),P(k,-1.75,top(-1.75)-.1),.15,.13,8)
prof=[(-1.15,.62),(-.8,.5),(-.35,.36),(.15,.42),(.5,.62),(.8,.98),(1.0,1.25)]
for i,k in enumerate(range(5,n-3,10)):   # лежаки-волны лицом к пруду и горам
    o,d,m=nrm[k]
    for(a,za),(b,zb) in zip(prof[:-1],prof[1:]):
        G=lambda s,v,z:(*(o+d*s+m*(v-.55)),Z[k]+z)
        with made(TIMBER):
            quad(G(-1.15,b,zb),G(-1.15,a,za),G(1.15,a,za),G(1.15,b,zb));quad(G(-1.15,a,za-.06),G(-1.15,b,zb-.06),G(1.15,b,zb-.06),G(1.15,a,za-.06))
            for s,e in((-1.15,1),(1.15,-1)):q=[G(s,a,za-.06),G(s,a,za),G(s,b,zb),G(s,b,zb-.06)];quad(*q);quad(*q[::-1])
        with made(GRAPHITE):
            for t in(0,.5):v,z=a+(b-a)*t,za+(zb-za)*t+.004;beam(G(-1.14,v,z),G(1.14,v,z),.02,.012)
    with made(GRAPHITE):
        for s in(-.8,.8):
            for v,z in((-.7,.42),(.45,.5)):q=o+d*s+m*(v-.55);beam((*q,Z[k]-.3),(*q,Z[k]+z),.06)
done('botanic-pergola','Пергола южного партера, 118 м',*C)
# ---------- перголы розария: порталы из бруса, между ними гирлянды лампочек
for id,a,b in(('botanic-roses-west',(1696.1,2577.4),(1699.6,2545.8)),('botanic-roses-east',(1775.8,2584.4),(1778.6,2552.6))):
    a,b=np.array(a),np.array(b);L=np.hypot(*(b-a));d=(b-a)/L;m=np.array([-d[1],d[0]]);C=tuple((a+b)/2);zc=gz(*C);N=11;W=2.35;H=3.05
    K=[(a+d*L*k/(N-1)) for k in range(N)];z=[gz(*p)-zc for p in K]
    with made(AUTO):
        for p,h in zip(K,z):
            for s in(-1,1):q=p+m*s*W;beam((*q,h-.3),(*q,h+H),.3,.24)
            beam((*(p-m*(W+.15)),h+H-.14),(*(p+m*(W+.15)),h+H-.14),.24,.28)
    with made(GRAPHITE):
        for k in range(N-1):
            for s in(-1.5,0,1.5):p,q=K[k]+m*s,K[k+1]-m*s*.4;beam((*p,z[k]+H-.05),(*((p+q)/2),(z[k]+z[k+1])/2+H-.3),.025);beam((*((p+q)/2),(z[k]+z[k+1])/2+H-.3),(*q,z[k+1]+H-.05),.025)
    with made(LIGHT):
        for k in range(N-1):
            for s in(-1.5,0,1.5):
                for t in(.2,.4,.6,.8):p,q=K[k]+m*s,K[k+1]-m*s*.4;o=p+(q-p)*t;h=z[k]+(z[k+1]-z[k])*t+H-.05-.5*min(t,1-t)-.1;ext(rect(*o,.09,.09),h-.05,h+.05,True)
    done(id,'Пергола розария',*C)
# ---------- круглый амфитеатр у лебединого пруда: светлые ступени с деревянным сиденьем, открыт к воде
C=(1719,2415.6);x,y=C
def sector(r0,r1,a0,a1,n=30):t=np.radians(np.linspace(a0,a1,n));return Polygon([(x+r1*np.cos(k),y+r1*np.sin(k)) for k in t]+[(x+r0*np.cos(k),y+r0*np.sin(k)) for k in t[::-1]])
with made(TRAVERTINE):ext(Point(x,y).buffer(3.1,10),-1,.52)
for i,(r0,r1,h) in enumerate(((3.1,4.3,.88),(4.3,5.5,1.3),(5.5,6.7,1.72))):
    q=sector(r0,r1,-168,78)
    with made(TRAVERTINE):ext(q,-1.,h)
    with made(TIMBER):ext(sector(r0-.05,r0+.62,-168,78),h,h+.07)
done('botanic-amphitheatre','Амфитеатр у пруда',*C)
# ---------- японский сад: чайный домик, бамбуковая ограда, настил и чёрный горбатый мостик
C=(1910,2701);F=Fr(C,8);S=2.3
with made(TIMBER):ext(F.box(-3.1,3.1,-3.1,3.1),-1,.28)
with made(WHITE):
    for a,b in edges(orient(F.box(-S,S,-S,S))):
        L=math.dist(a,b);k=np.array(F(0,-S))-(np.array(a)+np.array(b))/2;front=np.hypot(*k)<.1
        wall(a,b,.28,2.7,[Point(L/2,1.5).buffer(.72,10)] if not front else[box(L/2-.8,.28,L/2+.8,2.3)],.15)
with made(TIMBER):
    for u in(-S,S):
        for v in(-S,S):beam(F(u,v,.2),F(u,v,2.75),.2)
    for v in(-S,S):beam(F(-S,v,2.68),F(S,v,2.68),.18);beam(F(v,-S,2.68),F(v,S,2.68),.18)
O=[(-3.5,-3.5),(3.5,-3.5),(3.5,3.5),(-3.5,3.5)];I=[(u*.42,v*.42) for u,v in O];J=[(u*.05,v*.05) for u,v in O]
for a,b,z0,z1 in((O,I,2.6,3.7),(I,J,3.7,5.)):loft([F(*p) for p in a],[F(*p) for p in b],z0,z1)
flat(F.box(-3.5,3.5,-3.5,3.5),2.58,False);pole(*F(0,0),4.9,5.4,.12,8)
with made(TIMBER):
    for u in np.arange(-6.5,6.6,.24):
        if abs(u)>3.4:q=F(u,3.6);z=gz(*q)-gz(*C);pole(*q,z-.3,z+1.7,.055,5)
    for z in(.5,1.45):beam(F(-6.6,3.6,z),F(-3.4,3.6,z),.07);beam(F(3.4,3.6,z),F(6.6,3.6,z),.07)
done('botanic-tea','Чайный домик',*C)
a,b=np.array((1883.,2662.5)),np.array((1886.2,2678.5));C=tuple((a+b)/2);zc=gz(*C);L=np.hypot(*(b-a));d=(b-a)/L;m=np.array([-d[1],d[0]]);N=26
hz=lambda t:gz(*(a+d*L*t))-zc+.12+1.05*math.sin(math.pi*t)
with made(GRAPHITE):
    for k in range(N):
        for s in(-1.1,1.1):p,q=a+d*L*k/N+m*s,a+d*L*(k+1)/N+m*s;beam((*p,hz(k/N)-.12),(*q,hz((k+1)/N)-.12),.16,.26);beam((*p,hz(k/N)+.95),(*q,hz((k+1)/N)+.95),.09)
        if k%3==0 or k==N-1:
            for s in(-1.1,1.1):p=a+d*L*(k+.5)/N+m*s;beam((*p,hz(k/N)),(*p,hz((k+.5)/N)+(1.15 if k%6==0 else .95)),.1)
with made(TIMBER):
    for k in range(N*2):t=(k+.5)/N/2;p=a+d*L*t;beam((*(p-m*1.05),hz(t)+.04),(*(p+m*1.05),hz(t)+.04),.27,.06)
done('botanic-bridge','Мостик японского сада',*C)
# ---------- сакский курган: насыпь и каменные стелы вокруг
C=(1691.5,2262.5);zc=gz(*C);x,y=C
lathe(x,y,[(10.4,-1.),(9.6,.35),(8,1.05),(5.6,1.85),(2.8,2.35),(0,2.5)],32)
r=np.random.default_rng(7)
with made(STONE):
    for k in range(34):
        t=2*math.pi*k/34;h=r.uniform(.35,.8);p=(x+10.7*math.cos(t),y+10.7*math.sin(t));z=gz(*p)-zc;q=rect(*p,r.uniform(.5,.9),r.uniform(.4,.7),math.degrees(t)+r.uniform(-15,15));loft(ccw(q.exterior.coords[:-1]),ccw(q.buffer(-.1,join_style=2).exterior.coords[:-1]),z-.3,z+h);flat(q.buffer(-.1,join_style=2),z+h)
    for i,u in enumerate((-3,-1.4,.2,1.9,3.4)):
        p=(1689+u,2250.2-.2*abs(u));z=gz(*p)-zc;h=[1.3,1.8,2.3,1.6,1.2][i];q=rect(*p,.6,.24,r.uniform(-12,12));t=q.buffer(-.07,join_style=2);loft(ccw(q.exterior.coords[:-1]),ccw(t.exterior.coords[:-1]),z-.3,z+h);flat(t,z+h)
done('botanic-kurgan','Сакский курган',*C)
