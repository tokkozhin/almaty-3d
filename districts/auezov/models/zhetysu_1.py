"""Жетысу-1: змейка девятиэтажек вдоль Момышулы. Контуры и высоты — карта, фасад — панорамы Яндекса 2024 (zhetysu_1.sources.json).
Секция 17,5 м: лоджия, окно, узкое окно, окно, лоджия. Короткий дом — одна секция, средний — две, дальше три и четыре."""
import zonekit;zonekit.footprints((-4480,1980,-4220,2510))
from zonetools import *
heights((-4480,1980,-4220,2510))
AX=(3.0,3.7,2.8,3.7,3.0);N=9
def hood(u0,u1,z0,z1,r,n=6):   # проём с дугой сверху: r — высота дуги
    c,w=(u0+u1)/2,(u1-u0)/2;return Polygon([(u0,z0),(u1,z0),*((c+w*math.cos(math.pi*k/n),z1-r+r*math.sin(math.pi*k/n)) for k in range(n+1))])
def plate(f,g,o0,o1,L):   # плоская фигура (u в метрах, z) с толщиной
    P=lambda q,o:[*f.at(q[0]/L,q[1],o)]
    for p in pp(g):
        T(np.array([[P(v,o1) for v in t] for t in cut(p)]));p=orient(p)
        for r in[p.exterior,*p.interiors]:
            c=np.array(r.coords)[:,:2]
            for s,t in zip(c[:-1],c[1:]):quad(P(s,o1),P(s,o0),P(t,o0),P(t,o1))
def bow(f,L,u,w,d,z0,z1,n=6):   # полукруглое ограждение или остекление лоджии
    e=[(u-w*math.cos(math.pi*k/n),d*math.sin(math.pi*k/n)) for k in range(n+1)];p=Polygon([f.at(a/L,0,o)[:2] for a,o in e]);ext(p,z0,z1,True)
def sash(f,L,u0,u1,z0,z1,n,o=-.2,w=.09):   # белые переплёты: только лицевые полоски
    with made(PLASTER):
        for a,b,c,d in[(u0,u1,z0,z0+w),(u0,u1,z1-w,z1),*((u-w/2,u+w/2,z0,z1) for u in np.linspace(u0+w/2,u1-w/2,n+1))]:quad(f.at(a/L,c,o),f.at(b/L,c,o),f.at(b/L,d,o),f.at(a/L,d,o))
def facade(a,b,G,LO,top,H,flat_,doors):
    L=math.dist(a,b);f=Face(a,b,LO,H);s=max(1,round(L/17.5));k=L/s/sum(AX);fl=(top-G)/N;holes=[];white=[];u=0
    for q in range(s):
        for j,x in enumerate(AX):
            x*=k;c=u+x/2
            for r in range(N):
                z=G+r*fl
                if j in(0,4):
                    w=x*.39;g=hood(c-w,c+w,z+(.12 if flat_ or r<N-3 else .1),z+fl*.86,.55 if flat_ else .8);holes.append(g)
                    up=not flat_ and r>=N-3
                    if up:
                        with made(PLASTER):bow(f,L,c,w*1.12,.95,z-.12,z+.98)
                        with made(PANE):bow(f,L,c,w*1.02,.80,z+.98,z+2.12)
                        with made(PLASTER):bow(f,L,c,w*1.12,.95,z+2.12,z+2.3)
                        
                    else:
                        sash(f,L,c-w,c+w,z+.95,z+fl*.62,3)
                        with made(PLASTER):
                            f.box((c-w-.05)/L,(c+w+.05)/L,z-.05,z+1.,.1,.3)
                            if flat_:f.box((c-.4)/L,(c+.4)/L,z+.15,z+.8,.3,.38)
                else:
                    w=(.52 if j==2 else .92)
                    if j==2 and r==0 and doors:holes.append(box(c-.75,LO+.2,c+.75,G+1.3));continue
                    holes.append(box(c-w,z+.85,c+w,z+2.25));sash(f,L,c-w,c+w,z+.85,z+2.25,1 if j==2 else 2)
            if j in(0,4):   # белая вертикаль лоджий с аркой над последним этажом
                e=hood(c-x*.5,c+x*.5,G-.25,H-.25,1.2 if not flat_ else .3);white.append(e)
            u+=x
        if not flat_:   # терракотовые вставки в поясе окон трёх верхних этажей
            u0=u-L/s+AX[0]*k;W=[(AX[1]*k/2,.92),(AX[1]*k+AX[2]*k/2,.52),((AX[1]+AX[2]+AX[3]/2)*k,.92)];end=sum(AX[1:4])*k
            for r in range(N-3,N):
                z=G+r*fl;P=[.15]+[v for c,w in W for v in(c-w,c+w)]+[end-.15]
                with made(TERRACOTTA):
                    for i in range(0,8,2):f.box((u0+P[i])/L,(u0+P[i+1])/L,z+.85,z+2.25,0,.05)
        if doors:   # портал подъезда: белая арка с козырьком
            c=u-L/s/2;g=hood(c-1.9,c+1.9,LO+.1,G+2.5,1.5).difference(hood(c-1.05,c+1.05,LO,G+1.55,.8))
            with made(PLASTER):plate(f,g,0,1.1,L)
    with made(TRAVERTINE):wall(a,b,LO,H,holes,.32)
    O=shapely.union_all(holes)
    with made(PLASTER):plate(f,shapely.union_all(white).difference(O),0,.1,L)
    with made(TIMBER):   # ржавые швы панелей: через этаж и по краям секций
        for r in range(2,N+1,2):f.box(0,1,G+r*fl-.04,G+r*fl+.04,0,.03)
def block(i,no,flat_=False,doors='',also=()):
    p=orient(fp(i).simplify(.5));c=p.centroid;C=(c.x,c.y);dz=[gz(*q[:2])-gz(*C) for q in p.exterior.coords];LO=min(dz)-1.2;G=min(max(dz),1.5)+1.;H=HT[i][0];top=H-2.
    glazing(p.buffer(-.62,join_style=2),LO,H-.5)
    r=np.array(p.minimum_rotated_rectangle.exterior.coords);m=max(np.hypot(*(r[1:]-r[:-1]).T))
    for a,b in edges(p):
        L=math.dist(a,b);d=np.subtract(b,a)/L;n=(d[1],-d[0]);side_='wnes'[max(range(4),key=lambda k:np.dot(n,((-1,0),(0,1),(1,0),(0,-1))[k]))]
        if L>m*.8:facade(a,b,G,LO,top,H,flat_,side_ in doors)
        else:   # глухой торец из панелей
            f=Face(a,b,LO,H)
            with made(TRAVERTINE):wall(a,b,LO,H)
            with made(TIMBER):
                for q in range(2,N+1,2):z=G+q*(top-G)/N;f.box(0,1,z-.04,z+.04,0,.03)
                for v in(.33,.67):f.box(v-.04/L,v+.04/L,LO,H-1.2,0,.03)
    with made(CONCRETE):roof(p.buffer(-.06,join_style=2),H-.7,.78,.35)
    k=np.argmax(np.hypot(*(r[1:]-r[:-1]).T));o,e=r[k],r[k+1]-r[k];ang=math.degrees(math.atan2(e[1],e[0]));s=max(1,round(m/17.5));cc=np.array(p.minimum_rotated_rectangle.centroid.coords[0])
    for q in range(s):
        v=cc+e*((q+.5)/s-.5);w=v+e/m*5.
        with made(CONCRETE):ext(rect(*v,5.2,3.2,ang),H-.7,H+1.9);ext(rect(*v,5.6,3.6,ang),H+1.9,H+2.1);ext(rect(*w,1.1,.8,ang),H-.7,H+.7)
    done(i,f'Жетысу-1, {no}',*C,also=also)
for i,no in((218,36),(245,35),(244,33),(226,31),(225,29),(224,27),(239,25),(238,23),(235,21),(234,19),(232,17),(231,16)):block(f'w47427{i}',no,doors='we' if no==36 else 'w')
for i,no in((246,37),(227,34),(243,32),(241,30),(240,26),(236,22),(233,18)):block(f'w47427{i}',no)
for i,no in((242,28),(223,24),(222,20),(221,15)):block(f'w47427{i}',no,True)
