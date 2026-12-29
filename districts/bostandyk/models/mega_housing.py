"""Жилые комплексы вокруг MEGA: Amir, 4YOU, Estet, Element. Контуры — OSM; секции и уступы кровель — снимок Esri; фасады — съёмка с дрона на kn.kz
и рендеры застройщиков (mega_housing.sources.json). У каждого ЖК своя «грамматика»: зоны с выносом, оси окон, пояса, завершение."""
import zonekit;zonekit.footprints((-200,440,560,960))
from districts.kits.alfarabi_west import *
# ---------- общие приёмы
def base(p):   # середина, низ стен и отметка пола первого этажа
    c=p.centroid;C=(c.x,c.y);dz=[gz(*q[:2])-gz(*C) for q in p.exterior.coords];return C,min(dz)-1.5,min(max(dz),2.5)
def cut_box(p,*b):   # часть контура в прямоугольнике
    q=[g for g in pp(p.intersection(box(*b))) if g.area>4];return orient(max(q,key=lambda g:g.area).simplify(.3))
def returns(f,u0,u1,o,z0,z1,low=True):   # боковины, верх и низ выступа
    if o<.02:return
    L=f.L;P=lambda u,z,q:f.at(u/L,z,q)
    quad(P(u0,z0,0),P(u0,z0,o),P(u0,z1,o),P(u0,z1,0));quad(P(u1,z0,o),P(u1,z0,0),P(u1,z1,0),P(u1,z1,o));quad(P(u0,z1,o),P(u1,z1,o),P(u1,z1,0),P(u0,z1,0))
    if low:quad(P(u0,z0,0),P(u1,z0,0),P(u1,z0,o),P(u0,z0,o))
def zones(f,u0,u1,o,cuts,mats,holes,d=.35):   # стена поясами: свой материал между отметками cuts
    for z0,z1,m in zip(cuts[:-1],cuts[1:],mats):
        with made(m):strip(f,u0,u1,o,z0,z1,[h for h in holes if z0<=h.centroid.y<z1],d)
def blind(f,u0,u1,o,cuts,mats,holes,d):   # филёнки: ниша с глухой стенкой, а не окно — ночью не горит
    for z0,z1,m in zip(cuts[:-1],cuts[1:],mats):
        with made(m):
            H=[h for h in holes if z0<=h.centroid.y<z1];a=f.a+f.d*u0+f.n*o;b=f.a+f.d*u1+f.n*o;wall(a,b,z0,z1,H,d,back=False)
            for h in H:x0,y0,x1,y1=h.bounds;P=lambda u,z:f.at((u0+u)/f.L,z,o-d);quad(P(x0,y0),P(x1,y0),P(x1,y1),P(x0,y1))
def strip(f,u0,u1,o,z0,z1,holes,d=.35):a=f.a+f.d*u0+f.n*o;b=f.a+f.d*u1+f.n*o;wall(a,b,z0,z1,holes,d)
def fb(f,u0,u1,z0,z1,o0,o1):f.box(u0/f.L,u1/f.L,z0,z1,o0,o1)
def open_top(p,z0,z1,step,w=.5,lo=.25,hi=.8,t=.45,arches=()):
    """сквозной парапет: проёмы насквозь, верхний пояс"""
    p=orient(p);q=p.buffer(-t,join_style=2);h=z1-z0
    for ring,out in((p,1),(q,0)):
        for a,b in edges(orient(ring)):
            if not out:a,b=b,a
            L=math.dist(a,b);m=max(1,round((L+(0 if out else 2*t))/step));st=L/m;H=[box((k+.5-w/2)*st,z0+h*lo,(k+.5+w/2)*st,z0+h*hi) for k in range(m)] if L>3 else []
            a_,d,n,_=frame3(a,b)
            wall(a,b,z0,z1,H,t if out else .01,back=False)
    flat(p.difference(q),z1)
def rail_frame(p,z0,z1,step,w=.5,t=.6):   # открытая рама на кровле: стойки и верхняя балка
    p=orient(p);ext(p.difference(p.buffer(-w,join_style=2)),z1-t,z1,True)
    for a,b in edges(p):
        L=math.dist(a,b);m=max(1,round(L/step))
        for k in range(m):x,y=(np.array(a)*(m-k)+np.array(b)*k)/m;c=p.centroid;v=np.array([c.x-x,c.y-y]);v/=np.hypot(*v);ext(rect(x+v[0]*w*.6,y+v[1]*w*.6,w,w),z0,z1-t)
def cabins(p,z,n=1,s=0):   # выход на кровлю и агрегаты
    b=p.minimum_rotated_rectangle.exterior.coords;e=max(((b[0],b[1]),(b[1],b[2])),key=lambda q:math.dist(*q));d=np.array(e[1][:2])-np.array(e[0][:2]);L=np.hypot(*d);d/=L;a=math.degrees(math.atan2(d[1],d[0]));c=np.array(p.centroid.coords[0]);v=np.array([-d[1],d[0]]);q=p.buffer(-1.6)
    for k in range(n):
        g=c+d*L*((k+.5)/n-.5)
        if q.contains(Point(*g)):ext(rect(*g,5,3.6,a),z,z+2.8);ext(rect(*g,5.5,4.1,a),z+2.8,z+3.05,True)
        for i,(x,y) in enumerate(((5.5,2.2),(-5.5,-2.),(7.5,-2.5))):
            w=g+d*x+v*y
            if q.contains(Point(*w)):hvac(*w,1.5,2.6,1.3,a+90*(i%2),z)
def touching(f,others):   # стена, закрытая соседней секцией: её высота
    m=f.a+f.d*f.L/2+f.n*.9;return max([h for g,h in others if g.buffer(.4).contains(Point(*m))],default=0)
# ==================== Amir: белый низ в три этажа, кирпич до двух верхних, выступающая середина секции, ажурная рама на кровле
def amir_wall(f,LO,G,R,n,court,sec=31.):
    """секция: две оси, выступ на четыре, две оси; во двор середина — окно, узкое, лоджия, узкое, окно"""
    fl=(R-G)/(n-1);L=f.L;k=max(1,round(L/sec));S=L/k;zf=lambda q:G+(q-1)*fl
    def col(u0,u1,o,w,lo=.2,hi=.8,d=.35,shop=True):
        t=u1-u0;H=[box((t-w)/2,zf(q)+lo*fl,(t+w)/2,zf(q)+hi*fl) for q in range(1,n)] if w else []
        if shop:H.append(box(.3,max(.2,LO+1.7),t-.3,G-.75))
        a,b=(zf(3),zf(n-2)) if n>8 else (zf(2),zf(n-1));zones(f,u0,u1,o,[LO,a,b,R],(PLASTER,AUTO,PLASTER) if o else (PLASTER,GRAPHITE,GRAPHITE),H,d)
    for s in range(k):
        x=s*S;c0,c1=x+S*.225,x+S*.775;e=S*.225/2
        for u in(x,x+e,c1,c1+e):col(u,u+e,0,1.75)
        if court:
            W=[.235,.13,.27,.13,.235];u=c0
            for i,w in enumerate(W):v=u+w*(c1-c0);col(u,v,1.2,(1.9,.85,3.1,.85,1.9)[i],.02 if i==2 else .2,.86 if i==2 else .8,1.3 if i==2 else .35);u=v
            for q in range(1,n):fb(f,c0+.38*(c1-c0),c0+.62*(c1-c0),zf(q)+.02*fl,zf(q)+1.05,1.05,1.12)
        else:
            for i in range(4):col(c0+(c1-c0)*i/4,c0+(c1-c0)*(i+1)/4,1.2,1.95)
            for i in(1,2,3):u=c0+(c1-c0)*i/4;i==2 and fb(f,u-.28,u+.28,G,R,1.2,1.55)
        returns(f,c0,c1,1.2,LO,R+.7)
        a,b=f.at(c0/L,R,1.2)[:2],f.at(c1/L,R,1.2)[:2];wall(a,b,R,R+.7);fb(f,c0-.15,c1+.15,R+.15,R+.7,1.2,1.5)
        for u in(x+e,c1+e):fb(f,u-.5,u+.5,LO,R+.35,0,.95)   # пилястры с орнаментом
        for q in range(4,n,2):   # пояса через два этажа — на выступе, верхний и нижний — по всей секции
            fb(f,c0-.1,c1+.1,zf(q)-.28,zf(q)+.22,1.2,1.42)
        for z,h in((zf(3 if n>8 else 2),.6),(zf(n-2 if n>8 else n-1),.6)):fb(f,x,c0,z-.35,z-.35+h,0,.35);fb(f,c1,x+S,z-.35,z-.35+h,0,.35);fb(f,c0-.1,c1+.1,z-.35,z-.35+h,1.2,1.5)
        fb(f,c0,c1,G-.55,G,1.2,1.6);z=zf(1)
        fb(f,x,c0,R-.1,R+.45,0,.35);fb(f,c1,x+S,R-.1,R+.45,0,.35)
        if court:
            m=(c0+c1)/2;fb(f,m-4.6,m+4.6,G-.9,G-.55,1.2,3.4);[fb(f,m+t-.2,m+t+.2,LO,G-.9,2.9,3.3) for t in(-4.2,4.2)]
def amir_end(f,LO,G,R,n):   # торец: окна у углов, между ними глухие полосы кирпича
    fl=(R-G)/(n-1);L=f.L;e=min(3.4,L*.24);zf=lambda q:G+(q-1)*fl
    for u in(0,L-e):zones(f,u,u+e,0,[LO,zf(3 if n>8 else 2),R],(PLASTER,PLASTER),[box(e/2-.85,zf(q)+.2*fl,e/2+.85,zf(q)+.8*fl) for q in range(1,n)])
    M=L-2*e;w=M/4;z1,z2=zf(3 if n>8 else 2),zf(n-2 if n>8 else n-1);blind(f,e,L-e,0,[LO,z1,R],(PLASTER,AUTO),[box(w*(i+.5)-.75,a+.5,w*(i+.5)+.75,b-.5) for i in range(4) for a,b in((z1,z2),(z2,R))],.14)
    for z in(z1,z2,R+.2):fb(f,0,L,z-.35,z+.25,0,.35)
    fb(f,0,L,G-.5,G,0,.3)
def amir_bar(id,H,n,court,crown=3.6):
    p=orient(fp(id).simplify(.4));C,LO,g=base(p);G=g+4.3;R=H-crown
    for a,b in edges(p):
        f=Face(a,b,LO,R);m=f.a+f.d*f.L/2+f.n*6
        if f.L<4:f.pane(m=AUTO)
        elif f.L>25:amir_wall(f,LO,G,R,n,court is None or Point(*m).distance(Point(*court))<Point(*(m-f.n*12)).distance(Point(*court)))
        else:amir_end(f,LO,G,R,n)
    roof(p,R-.1,.9,.4)
    q=p.minimum_rotated_rectangle.exterior.coords;e=max(((q[0],q[1]),(q[1],q[2])),key=lambda s:math.dist(*s));d=np.array(e[1])-np.array(e[0]);L=np.hypot(*d);ang=math.degrees(math.atan2(d[1],d[0]));k=max(1,round(L/31));B=p.area/L;c=np.array(p.centroid.coords[0])
    for s in range(k):   # рама над серединой каждой секции
        o=c+d*((s+.5)/k-.5);F=rect(*o,L/k*.74,B-3.2,ang);rail_frame(F,R-.1,H,3.4,.75,1.);cabins(F,R-.1,1)
    done(id,'ЖК Amir',*C)
CT=(258,598);mat(PLASTER)   # рамы, пояса и пилястры кремовые; кирпич — цвет дома (AUTO), боковые оси графитовые: панорама 2024, Розыбакиева, 336
for i,h in((1162108777,45.2),(1162108778,44.6)):amir_bar(f'w{i}',h,12,CT)
for i,h in((1162108779,43.4),(1162108780,43.4)):amir_bar(f'w{i}',h,12,None)
amir_bar('w1162108776',27.4,7,None,3.)
def amir_tower(id,H,n=15):
    """квадратная башня: углы ступенями, белые рёбра между осями, верхний этаж глухой, над ним рама с садом"""
    p=orient(fp(id).convex_hull.simplify(1.));C,LO,g=base(p);G=g+4.4;R=H-4.4;fl=(R-G)/(n-1);zf=lambda q:G+(q-1)*fl;i=orient(p.buffer(-1.3,join_style=2))
    for a,b in edges(i):
        f=Face(a,b,LO,R);L=f.L
        if L<6:f.pane(m=AUTO);continue
        c0,c1=L*.19,L*.81;z=(c1-c0)/4
        for k in range(4):
            u=c0+k*z;zones(f,u,u+z,1.3,[LO,zf(2),R],(PLASTER,GRAPHITE),[box(z*.22,zf(q)+.12*fl,z*.78,zf(q)+.84*fl) for q in range(1,n-1)]+[box(z*.2,zf(n-1)+.3,z*.8,R-.6),box(.35,max(.2,LO+1.7),z-.35,G-.7)],.4)
        returns(f,c0,c1,1.3,LO,R)
        for k in range(5):u=c0+k*z;v=min(max(u,c0+.3),c1-.3);fb(f,v-.3,v+.3,LO,R+.3,1.3,1.62)
        for u in(0,c1):
            t=c0/2
            for j in(0,1):strip(f,u+j*t,u+(j+1)*t,0,LO,R,[box(t/2-.75,zf(q)+.12*fl,t/2+.75,zf(q)+.84*fl) for q in range(1,n-1)]+[box(.3,max(.2,LO+1.7),t-.3,G-.7)])
            fb(f,u+t-.45,u+t+.45,LO,R+.2,0,.55)
        for q in(2,3,n-3,n-1):fb(f,c0-.1,c1+.1,zf(q)-.25,zf(q)+.2,1.3,1.75);fb(f,0,c0,zf(q)-.25,zf(q)+.2,0,.3);fb(f,c1,L,zf(q)-.25,zf(q)+.2,0,.3)
        fb(f,c0-.1,c1+.1,R-.2,R+.35,1.3,1.75)
    roof(i,R-.1,1.,.4);q=p.buffer(-4.6,join_style=2);rail_frame(q,R-.1,H,3.1,.7,.9);cabins(q.buffer(-1.5),R-.1,1);x0,y0,x1,y1=i.bounds
    for k in range(5):
        for x,y in((x0+3+k*4.6,y0+3.2),(x0+3+k*4.6,y1-3.2)):
            if i.buffer(-1.4).contains(Point(x,y)):bush(x,y,R-.1,.9,1.5)
    done(id,'ЖК Amir, башня',*C)
for i,h in((1216687602,51.6),(1216687603,51.8),(1216687604,52.)):amir_tower(f'w{i}',h)
for i in(1302848279,1302848280):   # двухэтажные галереи между башнями: тонкие стойки, стекло в глубине, терраса на крыше
    id=f'w{i}';p=orient(fp(id).simplify(.5));C,LO,g=base(p);H=g+9.6;q=p.buffer(-1.3,join_style=2);side(q,LO,H-.8);ext(p,H-.9,H,True);roof(p.buffer(-.2),H,.7,.3)
    for a,b in edges(p):
        L=math.dist(a,b)
        if L<20:continue
        f=Face(a,b,LO,H);m=round(L/3.)
        for k in range(m+1):u=min(max(k*L/m,.3),L-.3);fb(f,u-.3,u+.3,LO,H-.9,-.7,0)
        F=Face(*[tuple(np.array(e)-f.n*1.3) for e in(a,b)],LO,H-.9);F.mull(1.5,.1,0,.12,LO);fb(F,0,F.L,g+4.4,g+5.1,0,.3)
    done(id,'ЖК Amir, галерея',*C)
# ==================== Estet: светлые каменные выступы на всю высоту, между ними кирпич; пояса над 3-м и 11-м этажами; глухие торцы с филёнками
#   узор секции 31 м: число осей, белая ли зона
YARD=(('b',2),('w',1),('l',4),('w',2),('b',1));STREET=(('b',1),('w',4),('b',2),('w',3))
def estet_wall(f,LO,G,R,n,pat,street,zb=5):
    L=f.L;fl=(R-G)/(n-1);zf=lambda q:G+(q-1)*fl;T=sum(k for _,k in pat);st=L/T;u=0
    for t,m in pat:
        o=.95 if t=='w' else 0;x=u
        for k in range(m):
            lo=t=='l' and k==1;nr=t=='l' and k==2;w=.8 if nr else 1.9 if lo else(2.1 if o else 1.8);w=min(w,st*.72)
            if o:   # пять верхних этажей — высокие проёмы через два этажа с тёмной вставкой
                H=[box(st/2-w/2,zf(q)+.2*fl,st/2+w/2,zf(q)+.82*fl) for q in range(1,n-zb)];z=n-zb
                while z<n:
                    e=min(z+2,n);H.append(box(st/2-w/2,zf(z)+.2*fl,st/2+w/2,zf(e)-.18*fl));z=e
            else:H=[box(st/2-w/2,zf(q)+(.04 if lo else .2)*fl,st/2+w/2,zf(q)+(.88 if lo else .82)*fl) for q in range(1,n)]
            H.append(box(st*.12,max(.2,LO+1.7),st*.88,G-.7));zones(f,x,x+st,o,[LO,zf(3),R],(PLASTER,PLASTER if o else AUTO),H,.9 if lo else .4)
            if o:
                z=n-zb
                with made(GRAPHITE):
                    while z+1<n:fb(f,x+st/2-w/2,x+st/2+w/2,zf(z+1)-.2*fl,zf(z+1)+.22*fl,o-.4,o-.15);z+=2
            if lo:[fb(f,x+st/2-w/2,x+st/2+w/2,zf(q)+.04*fl,zf(q)+1.05,-.2,-.12) for q in range(1,n)]
            x+=st
        if o:
            returns(f,u,x,o,LO,R+.9);strip(f,u,x,o,R,R+.9,[]);fb(f,u-.2,x+.2,R+.3,R+.9,o,o+.4)
            for v in(u,x):fb(f,v-.28,v+.28,LO,R,0,o*.55)
            if street:fb(f,u+.2,x-.2,zf(3)-.15,zf(3)+.15,o,o+1.2);fb(f,u+.2,x-.2,zf(3)+.15,zf(3)+1.1,o+1.1,o+1.2)
        for z in(zf(3),zf(n-zb),R):fb(f,u,x,z-.3,z+.35,o,o+.4)
        u=x
def estet_blank(f,LO,G,R,n,zb=5):   # глухой торец: филёнки в каменных рамках
    fl=(R-G)/(n-1);L=f.L;Z=[G+2*fl,G+(n-zb-1)*fl,R];w=L/4;blind(f,0,L,0,[LO,Z[0],R],(PLASTER,AUTO),[box(w*(k+.5)-w*.3,a+1,w*(k+.5)+w*.3,b-.9) for k in range(4) for a,b in zip(Z[:-1],Z[1:])],.18)
    for z in Z:fb(f,0,L,z-.3,z+.35,0,.4)
def estet(id,H,n,near=(),low=False):
    p=orient(fp(id).simplify(.7));C,LO,g=base(p);G=g+4.4;R=H-1.6;Y=Point(45,762)
    for a,b in edges(p):
        f=Face(a,b,LO,R);m=f.a+f.d*f.L/2;t=touching(f,near);out=Point(*(m+f.n*5)).distance(Y)>Point(*m).distance(Y)
        if f.L<5.5:f.pane(m=AUTO);[fb(f,0,f.L,z-.3,z+.35,0,.4) for z in(G+2*(R-G)/(n-1),R)]
        elif low:
            if t>=H-1:f.pane(m=AUTO)
            else:estet_wall(f,LO,G,R,n,(('b',1),('w',5),('b',1)) if f.L>19 else (('b',1),('w',3),('b',1)),out)
        elif f.L>24:
            k=max(1,round(f.L/31));P=STREET if out else YARD;estet_wall(f,LO,G,R,n,(('b',1),('w',5),('b',2),('w',5),('b',1)) if out and 42<f.L<56 else P*k,out)
        else:estet_blank(f,LO,G,R,n)
    roof(p,R-.1,1.1,.5);belt(p,R+.55,.45,.35);cabins(p.buffer(-1),R-.1,max(1,round(p.area/520)));done(id,'ЖК Estet',*C)
E1,E2=[(fp(i),55.) for i in('w1162108781','w1162108783')]
for i,h,n in((1162108781,54.4,16),(1162108782,55.,16),(1162108783,55.3,16),(1165582301,54.6,16),(1573927548,54.6,16),(1573927547,54.6,16)):estet(f'w{i}',h,n)
estet('w1573927549',45.4,13,[E1],True);estet('w1165582305',46.,13,[E2],True)
mat(TRAVERTINE)   # панели песочные, вставки графитовые и рыжие (рыжий — цвет дома): панорама 2024, Тажибаевой, 157
# ==================== Element: светлые панели, тёмные колонны лоджий, цветные вставки, прорези в высоком парапете, лес вентшахт на кровле
def element(id,H=44.4,n=13,seed=0):
    p=orient(fp(id).convex_hull.simplify(1.));C,LO,g=base(p);G=g+3.6;R=H-3.3;fl=(R-G)/(n-1);zf=lambda q:G+(q-1)*fl;r=np.random.default_rng(seed);q=orient(p.buffer(-.4,join_style=2))
    for a,b in edges(p):
        f=Face(a,b,LO,H);L=f.L;s=L/26.
        if L<6:f.pane(m=AUTO);continue
        A=abs(f.n[0])>.7   # восток и запад: сплошная колонна лоджий; север и юг: ленты окон
        ax=[2.3,5.7,20.4,23.6];w=1.5;u0,u1=(8.4*s,17.6*s);S=lambda u,q0,q1:box(u,zf(q0),u,zf(q1))
        win={(k,j):box(x*s-w/2,zf(j)+.24*fl,x*s+w/2,zf(j)+.8*fl) for k,x in enumerate(ax) for j in range(1,n)};top=[box(8.6*s,R+.35,10.*s,H-.55),box(11*s,R+.35,16.2*s,H-.55)] if not A else [box(17.6*s,R-.2,18.9*s,H-.55)]
        base_=[box(x*s-1.1,max(.2,LO+1.7),x*s+1.1,G-.6) for x in ax]
        strip(f,0,u0,0,LO,R,[h for (k,j),h in win.items() if k<2]+base_[:2])
        strip(f,u1,L,0,LO,R,[affinity.translate(h,-u1) for (k,j),h in win.items() if k>1]+[affinity.translate(h,-u1) for h in base_[2:]])
        if A:   # колонна: утопленное остекление, тёмные простенки и экраны
            strip(f,u0,u1,0,LO,R,[box(.2,zf(1)+.1,u1-u0-.2,R-.35),box(.8,max(.2,LO+1.7),u1-u0-.8,G-.6)],.8)
            with made(TERRACOTTA):[fb(f,u0+.2,u1-.2,zf(j)-.25,zf(j)+.95,-.8,-.12) for j in range(1,n)]
            for k in range(1,6):u=u0+(u1-u0)*k/6;fb(f,u-.08,u+.08,G,R-.3,-.8,-.3)
        else:
            H_=[];rr=0
            for j in range(1,n):sh=(0,0,1.6,1.6,0,0,1.6,0,0,1.6,0,0,0)[j];H_.append(box(.3+sh*(j%2),zf(j)+.22*fl,u1-u0-.3-sh*(1-j%2),zf(j)+.8*fl))
            strip(f,u0,u1,0,LO,R,H_+[box(.8,max(.2,LO+1.7),u1-u0-.8,G-.6)],.5)
            for h in H_:
                x0,z0,x1,z1=h.bounds;m=round((x1-x0)/1.5)
                for k in range(1,m):u=u0+x0+(x1-x0)*k/m;fb(f,u-.06,u+.06,z0,z1,-.5,-.38)
        # цветные вставки: рельеф из прямоугольников «плюсом», окна остаются открытыми
        e1,e2=ax[0]*s,ax[1]*s;e3,e4=ax[2]*s,ax[3]*s;t=1.55*s
        for P,mt in zip(([(e3-t,9,e4+t*.6,10.9),(e3-t,7.4,e3+t,11.6)],[(e1-t*.6,6,e2+t,8)],[(e4-t,2,e4+t*.6,5),(e3-t,3,e4,4)],[(e1-t*.7,2,e1+t,4)] if A else [(e2-t,10,e2+t,12)]),(GRAPHITE,AUTO,GRAPHITE,AUTO)):
            G_=U([box(x0,zf(z0),x1,zf(z1)) for x0,z0,x1,z1 in P]).difference(U([h.buffer(.12,join_style=2) for h in win.values()]));
            with made(mt):pan(a,b,G_,0,.16)
        for (k,j),h in win.items():   # корзины кондиционеров
            if (k+j)%2 or j%3==0:x0,z0,x1,z1=h.bounds;fb(f,x0+.2,x1-.2,z0-.72,z0-.08,0,.42)
        wall(a,b,R,H,top,.4,back=False)
    for a,b in edges(q):   # изнанка парапета с теми же прорезями
        f=Face(a,b,R,H);L=f.L
        if L<6:continue
        A=abs(f.n[0])>.7;s=(L+.8)/26.;m=[(17.6,18.9)] if A else [(8.6,10.),(11,16.2)];z=R-.2 if A else R+.35
        wall(b,a,R-.3,H,[box(L-(y*s-.4),z,L-(x*s-.4),H-.55) for x,y in m],.02,back=False)
    flat(p.difference(q),H);flat(q,R-.25)
    for z in(G-.35,):belt(p,z,.4,.25)
    e=max(edges(p),key=lambda e:math.dist(*e));d=(np.array(e[1])-np.array(e[0]));d/=np.hypot(*d);v=np.array([-d[1],d[0]]);ang=math.degrees(math.atan2(d[1],d[0]));c=np.array(C)
    K=rect(*c,7,4.2,ang);ext(K.difference(K.buffer(-.4,join_style=2)),R-.3,R+2.6,True);flat(K,R+.4)
    for x,y in((-6.5,4.5),(-5,4.5),(-7,-1),(-7,-2.6),(-2.6,6.5),(1.6,6.6),(3.2,6.6),(6.8,3.8),(6.8,2.2),(7,-3.6),(5.4,-3.6),(1.4,-6.4),(-.2,-6.4),(-4.4,-6.2)):o=c+d*x+v*y;ext(rect(*o,1.25,1.25,ang),R-.3,R+2.5,True)
    done(id,'ЖК Element',*C)
for k,i in enumerate((963,964,965,966,967,968,969)):element(f'w578745{i}',44.2,seed=k)
element('w578745971',44.8,seed=9)
mat(PLASTER)   # камень кремовый, кирпич — цвет дома (AUTO), корзины и межэтажные вставки тёмные: панорамы 2024, Розыбакиева, 310А и Кожанова
# ==================== 4YOU. Comfort: кирпичная сетка, белый верх «пикселями», арки в два этажа. Business: белые простенки, тёмные вертикали, корзины
def you_wall(f,LO,G,R,n,kind,rng,hid=0,arches=True):
    """n — этажей над двухэтажным цоколем; hid — высота, до которой стену закрывает соседняя секция"""
    L=f.L;m=max(1,round(L/3.4));st=L/m;fl=(R-G)/n;zf=lambda q:G+q*fl;q0=0
    if hid>G:q0=min(n,int(math.ceil((hid-G)/fl)))
    if L<3:f.pane(m=AUTO);return
    if hid:strip(f,0,L,0,LO,zf(q0),[])
    if not hid:   # цоколь: арки через две оси или стойки
        A=max(1,round(L/6.8));w=L/A;H=[]
        for k in range(A):
            c=(k+.5)*w;h=w*.36
            if kind=='c' and arches:H.append(Polygon([(c-h,max(-.4,LO+1.2)),(c+h,max(-.4,LO+1.2)),(c+h,G-2.4)]+[(c+h*math.cos(t),G-2.4+1.4*math.sin(t)) for t in np.linspace(0,np.pi,9)[1:-1]]+[(c-h,G-2.4)]))
            else:H+=[box(c-h,max(-.4,LO+1.2),c+h,G/2+.1),box(c-h,G/2+.9,c+h,G-.9)]
        strip(f,0,L,.18,LO,G,H,.7);returns(f,0,L,.18,LO,G);fb(f,0,L,G-.35,G+.1,.18,.45)
        if kind=='c' and arches:[fb(f,(k+.5)*w-w*.36,(k+.5)*w+w*.36,G/2-.35,G/2+.35,-.5,-.1) for k in range(A)]
    if q0>=n:return
    if kind=='c':   # граница белого и кирпича ступенями
        top=2;D=[];d=top+int(rng.integers(0,3));side_=rng.random()<.5
        for k in range(m):D.append(max(top,d));d-=1 if k%2 else 0
        if not side_:D=D[::-1]
        for k in range(m):
            zw=max(q0,n-D[k]);u=k*st;w=st*.52
            if zw>q0:zones(f,u,u+st,0,[zf(q0),zf(zw)],(AUTO,),[box(st/2-w/2,zf(q)+.2*fl,st/2+w/2,zf(q)+.82*fl) for q in range(q0,zw)],.35)
            H=[];q=zw
            while q<n:e=min(q+2,n);H.append(box(st/2-w/2,zf(q)+.14*fl,st/2+w/2,zf(e)-.1*fl));q=e
            strip(f,u,u+st,.24,zf(zw),R,H,.5);returns(f,u,u+st,.24,zf(zw),R)
            with made(GRAPHITE):[fb(f,u+st/2-w/2,u+st/2+w/2,zf(q)-.18*fl,zf(q)+.2*fl,-.26,-.02) for q in range(zw+1,n,2)]
            for q in range(q0,n):
                if (k+q//4)%2==0:
                    with made(BLACK):fb(f,u+st/2-w*.36,u+st/2+w*.36,zf(q)+.0*fl,zf(q)+.22*fl,.0,.5 if q<zw else .62)
    else:
        for k in range(m):
            u=k*st;w=st*.5;H=[];q=q0
            while q<n:e=min(q+3 if q>q0 else q0+2,n);H.append(box(st/2-w/2,zf(q)+.1*fl,st/2+w/2,zf(e)-.12*fl));q=e
            strip(f,u,u+st,0,zf(q0),R,H,.45)
            for q in range(q0,n):
                with made(GRAPHITE):
                    if q>q0:fb(f,u+st/2-w/2,u+st/2+w/2,zf(q)-.14*fl,zf(q)+.24*fl,-.45,-.16)
                    if (k+q//5)%2:fb(f,u+st/2-w*.42,u+st/2+w*.42,zf(q)-.02*fl,zf(q)+.2*fl,-.16,.42)
def you(id,name,parts,kind,green=(),arches=True,seed=1):
    """parts — [(контур, высота, этажей над цоколем)]; green — номера секций с садом на крыше"""
    W=orient(U([p for p,_,_ in parts]).buffer(.05,join_style=2).buffer(-.05,join_style=2));C,LO,g=base(W if W.geom_type=='Polygon' else parts[0][0]);rng=np.random.default_rng(seed)
    for k,(p,H,n) in enumerate(parts):
        G=g+6.9;R=H-1.7
        for a,b in edges(p):f=Face(a,b,LO,R);you_wall(f,LO,G,R,n,kind,rng,min(touching(f,[(q,h) for j,(q,h,_) in enumerate(parts) if j!=k]),R),arches)
        flat(p,R-.1);open_top(p.buffer(.24,join_style=2) if kind=='c' else p,R-.02,H,3.4,.52,.2,.78)
        if k in green:
            q=p.buffer(-2.2,join_style=2);x0,y0,x1,y1=q.bounds;cabins(q,R-.1,1)
            for x in np.arange(x0,x1,2.7):
                for y in np.arange(y0,y1,2.9):
                    if q.contains(Point(x,y)) and rng.random()<.4:bush(x+rng.random(),y+rng.random(),R-.1,.8,1.3)
        else:cabins(p.buffer(-1.4),R-.1,max(1,round(p.area/520)))
    done(id,name,*C)
def hip(p,z0,z1,k=.35):   # шатёр со срезанным верхом
    e=ccw(p);c=np.array(p.centroid.coords[0]);t=[tuple(c+(np.array(v)-c)*k) for v in e]
    with made(ACCENT):loft(e,t,z0,z1);flat(Polygon(t),z1);flat(p,z0,False)   # бирюзовая кровля
def lantern(p,z,east=1):
    """верх кирпичной башни: тёмный аттик с карнизами, голубой шатёр и квадратный бельведер с арками"""
    q=orient(p.buffer(-2.,join_style=2).simplify(.5))
    for a,b in edges(q):
        L=math.dist(a,b);m=max(1,round(L/3.2));st=L/m;wall(a,b,z,z+5.4,[box((k+.26)*st,z+1.2,(k+.74)*st,z+4) for k in range(m)],.3)
    flat(q,z+5.4);belt(q,z+4.7,.7,.55);belt(q,z+.2,.4,.3);hip(orient(q.buffer(.1,join_style=2)),z+5.4,z+10.2,.36)
    r=q.minimum_rotated_rectangle;b=r.exterior.coords;e=max(((b[0],b[1]),(b[1],b[2])),key=lambda s:math.dist(*s));d=np.array(e[1])-np.array(e[0]);L=np.hypot(*d);d/=L;B=q.area/L;ang=math.degrees(math.atan2(d[1],d[0]));s=min(8.8,B*.62)
    o=d*(1 if d[0]*east+d[1]*.01>0 else -1);m0=np.array(q.centroid.coords[0]);c=m0+o*(L*.5-s*.5-.15);K=orient(rect(*c,s,s,ang));t=z+12.
    for a,b in edges(K):   # фонарь у самого карниза: в каждой стене арка почти во всю высоту
        w=s*.27;y=t-.9-w;wall(a,b,z+5.2,t,[Polygon([(s/2-w,z+6),(s/2+w,z+6)]+[(s/2+w*math.cos(v),y+w*math.sin(v)) for v in np.linspace(0,np.pi,13)]),],.35)
        f=Face(a,b,z+5.2,t);fb(f,s/2-.1,s/2+.1,z+6,t-1,-.3,-.1);fb(f,s/2-w,s/2+w,y-.1,y+.1,-.3,-.1)
    belt(K,t-.3,.45,.3);hip(orient(K.buffer(.3,join_style=2)),t,t+5.2,.52);ext(orient(rect(*c,s*.56,s*.56,ang)),t+5.1,t+5.8,True)
    v=np.array([-o[1],o[0]])   # трубы на скатах
    for x,y in((-.1,.27),(-.1,-.27),(-.3,.2),(-.3,-.2)):ext(orient(rect(*(m0+o*L*x+v*B*y),.9,.9,ang)),z+6.,z+9.6,True)
def brick_tower(id,name,p,H,n,rest=(),seed=1,east=1,arches=False):
    """кирпичная башня 4YOU: сетка окон в светлых рамах, выступ на высоту 14 этажей, углы выше кровли; rest — примыкающие секции"""
    rest=list(rest);W=orient(U([p]+[q for q,_,_ in rest]).buffer(.05,join_style=2).buffer(-.05,join_style=2));C,LO,g=base(W);G=g+6.9;R=H;fl=(R-G)/n;zf=lambda q:G+q*fl;rng=np.random.default_rng(seed)
    for a,b in edges(p):
        f=Face(a,b,LO,R);L=f.L
        if L<3:f.pane(m=AUTO);continue
        hid=touching(f,[(q,h) for q,h,_ in rest]);q0=min(n,int(math.ceil((hid-G)/fl))) if hid else 0;m=max(3,round(L/3.2));st=L/m;w=st*.52
        if hid:strip(f,0,L,0,LO,zf(q0),[])
        else:strip(f,0,L,.25,LO,G,[box((k+.16)*st,z0,(k+.84)*st,z1) for k in range(m) for z0,z1 in((max(-.4,LO+1.2),G/2),(G/2+.8,G-.9))],.6);returns(f,0,L,.25,LO,G);fb(f,0,L,G-.4,G+.15,.25,.55)
        c0,c1=(1,m-1) if m>4 else(0,m)
        for k in range(m):
            o=.5 if c0<=k<c1 and not hid else 0;qt=n-2 if o else n
            zones(f,k*st,(k+1)*st,o,[zf(q0),zf(qt)],(AUTO,),[box(st/2-w/2,zf(q)+.18*fl,st/2+w/2,zf(q)+.84*fl) for q in range(q0,qt)],.35)
            if o:zones(f,k*st,(k+1)*st,0,[zf(qt),R],(AUTO,),[box(st/2-w/2,zf(q)+.18*fl,st/2+w/2,zf(q)+.84*fl) for q in range(qt,n)],.35)
            for q in range(q0,qt):
                if (k+q//6)%3==0:
                    with made(BLACK):fb(f,(k+.5)*st-w*.36,(k+.5)*st+w*.36,zf(q)-.04*fl,zf(q)+.17*fl,o,o+.45)
        if not hid and m>4:
            with made(AUTO):returns(f,c0*st,c1*st,.5,G,zf(n-2))
            fb(f,c0*st-.15,c1*st+.15,zf(n-2)-.1,zf(n-2)+.3,.5,.75)
        fb(f,0,L,R-.25,R+.25,0,.35)
    flat(p,R);i=p.buffer(-.45,join_style=2);ext(p.difference(i),R-.05,R+1.)
    with made(GRAPHITE):lantern(p,R,east)   # аттик и фонарь тёмные
    for k,(q,h,m) in enumerate(rest):
        r=h-1.7
        for a,b in edges(q):f=Face(a,b,LO,r);you_wall(f,LO,G,r,m,'c',rng,min(touching(f,[(p,H)]+[(s,z) for j,(s,z,_) in enumerate(rest) if j!=k]),r),arches)
        flat(q,r-.1);open_top(q.buffer(.24,join_style=2),r-.02,h,3.4,.52,.2,.78);cabins(q.buffer(-1.4),r-.1,max(1,round(q.area/520)))
    done(id,name,*C)
bx=cut_box;CF,BS='ЖК 4YOU, Comfort','ЖК 4YOU, Business'
s_=lambda i:orient(fp(i).simplify(.5))
# --- Comfort 1 и 2, Розыбакиева
brick_tower('w1085047505',CF+', башня',s_('w1085047505'),50.,15,seed=3)
p=s_('w1069048962');you('w1069048962',CF,[(p,32.4,8)],'c',seed=4)
p=s_('w1069048964');S,N_=bx(p,0,0,999,697.6),bx(p,0,697.6,999,999);you('w1069048964',CF,[(S,33.,8),(N_,35.6,9)],'c',green=(0,),seed=5)
p=s_('w1069048963');A,M,Q=bx(p,0,0,271.5,692.5+8),bx(p,271.5,0,299.5,702),bx(p,299.5,0,999,999)
brick_tower('w1069048963',CF+', башня',M,50.,15,[(A,33.,8),(bx(Q,0,0,999,718),38.6,10),(bx(Q,0,718,999,747),35.6,9),(bx(Q,0,747,999,999),32.6,8)],seed=6)
# --- Comfort 3 и 4, Радостовца и Серкебаева
p=s_('w1120764661');T_=bx(p,0,0,424.5,999);brick_tower('w1120764661',CF+', башня',T_,53.,16,[(bx(p,424.5,0,999,999),36.,9)],seed=7)
p=s_('w1120764662');you('w1120764662',CF,[(bx(p,0,868,999,999),35.6,9),(bx(p,0,838,999,868),36.4,9),(bx(p,0,0,999,838),36.4,9)],'c',seed=8)
you('w1120764663',CF,[(s_('w1120764663'),36.4,9)],'c',seed=9)
you('w1120764664',CF,[(s_('w1120764664'),36.,9)],'c',seed=10);brick_tower('w1120764668',CF+', башня',s_('w1120764668'),52.,16,seed=11)
# --- Business 1: башня с уступом, корпус вдоль Розыбакиева и дом во дворе
p=orient(fp('r14245348').simplify(.8));T_=bx(p,0,842,999,999);x0=T_.bounds[0];you('r14245348',BS,[(bx(T_,x0+7,0,999,999),53.4,14),(bx(T_,0,0,x0+7,999),46.6,12),(bx(p,0,809,999,842),33.6,8),(bx(p,0,0,999,809),34.6,8)],'b',seed=12)
you('w1025735433',BS,[(s_('w1025735433'),33.2,8)],'b',seed=13)
# --- Business 2: угловой корпус, ступени к бульвару
p=s_('w1069048961');you('w1069048961',BS,[(bx(p,0,0,257,999),34.,8),(bx(p,257,0,287.5,999),53.6,14),(bx(p,287.5,866,999,999),43.6,11),(bx(p,287.5,836,999,866),37.2,9),(bx(p,287.5,0,999,836),34.,8)],'b',seed=14)
# --- Business 3 и 4 у бульвара
for i,h,n in((1120764665,54.6,15),(1120764666,43.5,11),(1120764667,34.6,8),(1162110009,36.4,9)):you(f'w{i}',BS,[(s_(f'w{i}'),h,n)],'b',green=(0,) if i==1162110009 else (),seed=i%97)
p=s_('w1162110010');you('w1162110010',BS,[(bx(p,0,767,999,999),36.4,9),(bx(p,0,734,999,767),39.6,10),(bx(p,0,0,999,734),54.6,15)],'b',seed=15)
