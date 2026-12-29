"""Парк 28 панфиловцев и рядом: Дом офицеров, музей народных инструментов, Мемориал Славы, «Арасан», «Отырар», «Кызыл-Тан», колоннада парка Горького.
Контуры и высоты частей — OSM; ярусы, ритм и форма крыш — на глаз по фотографиям, сами фотографии в проект не копировались."""
import zonekit;zonekit.footprints('old-center')
from districts.kits.old_center import *
# ==================== Дом офицеров: изогнутый корпус, каменные простенки внизу, нависающий бетонный ярус, сквозной портал со скульптурной группой
gate=orient(fp('w1456470549').simplify(.3));C=mid(gate);H=16.4;bt=-6.5
def bar_(p,h,low=0.):
    p=orient(p.simplify(.5));glazing(p.buffer(-1.0,join_style=2),bt,h-.2);side(p,bt,1.4);z1=h-5
    for a,b in edges(p):
        L=math.dist(a,b)
        if L<4 or U([gate,*OTH]).buffer(.6).contains(Point((a[0]+b[0])/2,(a[1]+b[1])/2)) and L<20:Face(a,b,1.4,h).pane(m=AUTO);continue
        f=Face(a,b,0,h);m=max(1,round(L/3.4))
        for k in range(m+1):u=min(max(k/m,.45/L),1-.45/L);f.box(u-.45/L,u+.45/L,1.4,z1,-1,.0)   # простенки
        for k in range(m):
            f.box((k+.2)/m,(k+.8)/m,1.4,2.6,-1,-.45)
            for z in np.arange(4.4,z1-.5,3.1):f.box(k/m,(k+1)/m,z,z+.95,-1,-.55)
            f.box((k+.5)/m-.05/L,(k+.5)/m+.05/L,1.4,z1,-1,-.8)
        f.box(0,1,z1,h+.7,-1,.9);n=max(2,round(L/1.7))   # верхний ярус с щелями
        for k in range(n+1):u=min(max(k/n,.3/L),1-.3/L);f.box(u-.3/L,u+.3/L,z1+1.1,h+.2,.9,1.35)
        f.box(0,1,z1,z1+.7,.9,1.2);f.box(0,1,h+.2,h+.9,.9,1.45)
    q=p.buffer(.9,join_style=2);flat(q,h+.3);boxes(p,h+.3,int(p.area),4)
P=[fp(i) for i in('p624','p625','p626')];OTH=[*P,fp('p627')]
for p in P:bar_(p,H)
q=orient(fp('p627').simplify(.4));block(q,bt,1,8.6,2,3.6,.6)
A=At(*C,5.2);u0,v0,u1,v1=-9,-11,9,11;Z=10.6;ext(A.box(u0-.9,v0,u1+.9,v1),Z,H+.9,True)
for s,e in((1,'e'),(-1,'w')):
    a,b=A.side(e,u0-.9,v0,u1+.9,v1);f=Face(a,b,0,H);[f.box((k+.5)/14-.3/f.L,(k+.5)/14+.3/f.L,Z+1.1,H+.2,0,.45) for k in range(14)];f.box(0,1,Z,Z+.8,0,.35);f.box(0,1,H+.2,H+.9,0,.5)
    for v in(-6.6,-2.2,2.2,6.6):x=A(s*8.4,v);ext(rect(*x,1.5,1.1,A.a),bt,Z)
for v in(-6.6,-2.2,2.2,6.6):ext(A.box(u0,v-.4,u1,v+.4),Z-1,Z,True)
fl=-1.0;ext(A.box(u0-1,v0,u1+1,v1),bt,fl);steps(A,'w',u0-4,v0,u0-1,v1,fl,14,.45,.17);steps(A,'e',u1+1,v0,u1+4,v1,fl,12,.45,.17)
r=np.random.default_rng(3);a,b=A.side('w',u0-.9,v0,u1+.9,v1);L=math.dist(a,b)   # скульптурная группа со звездой
for k in range(26):
    x=L/2+r.uniform(-7,7);w=r.uniform(.7,1.6);t=1-abs(x-L/2)/9;z0=13.4+r.uniform(0,.8);pan(a,b,Polygon([(x-w,z0),(x+w,z0+.3),(x+w*.8,z0+3+3*t*r.uniform(.6,1)),(x-w*.6,z0+2.6+3.2*t*r.uniform(.6,1))]),.3,1.2+r.uniform(0,1.5))
star=Polygon([(L/2+(1.7 if k%2==0 else .7)*math.sin(k*math.pi/5),16.6+(1.7 if k%2==0 else .7)*math.cos(k*math.pi/5)) for k in range(10)]);pan(a,b,star,2,3.1);beam(A(-7,0,H),A(-7,0,H+9),.14)
finish('w1456470549','Дом офицеров',C,['p624','p625','p626','p627'])
# ==================== музей народных музыкальных инструментов: сруб 1908 года с шатровой башней
A=At(5257.3,6428.4,5.3);C=A(0,0);bt=-2.;Z=1.1
def hut(p,h,rh,ends=(1,1),gab=True):   # сруб: цоколь, венцы, окна с наличниками, скатная крыша
    p=orient(p.simplify(.4));side(p,bt,Z)
    for a,b in edges(p):
        L=math.dist(a,b);m=max(1,round(L/3.));H_=[box((k+.5)*L/m-.55,Z+1.,(k+.5)*L/m+.55,Z+3.) for k in range(m)] if L>2.4 else[];wall(a,b,Z,h,H_,.25);f=Face(a,b,Z,h)
        for h_ in H_:x0,y0,x1,y1=h_.bounds;pan(a,b,U([box(x0-.2,y0-.25,x1+.2,y1+.2),Polygon([(x0-.3,y1+.2),(x1+.3,y1+.2),((x0+x1)/2,y1+.75)])]).difference(h_),0,.16)
        X=[0,*[t for h_ in H_ for t in(h_.bounds[0]-.2,h_.bounds[2]+.2)],L]
        for z in np.arange(Z+.15,h-.2,.42):
            for x0,x1 in zip(X[::2],X[1::2]) if Z+.6<z+.2 and z<Z+3.3 else[(0,L)]:f.box(x0/L,x1/L,z,z+.24,0,.08)
    hip(A,*A.bounds(p),h,rh,.8,ends)
def porch(k,u0,v0,u1,v1,h,rh):   # крыльцо с фронтоном на столбах
    for u in(u0+.2,u1-.2):
        for v in(v0+.2,v1-.2):ext(rect(*A(u,v),.32,.32,A.a),bt,h)
    ln=u1-u0>=v1-v0;hip(A,u0,v0,u1,v1,h,rh,.5,(0,0));ext(A.box(u0,v0,u1,v1),bt,Z)
hut(fp('p700'),6.2,4.2);hut(fp('p702'),4.8,3.);hut(fp('p703'),4.8,3.)
tw=fp('w50649330');side(tw,Z,9.6);t0=A.bounds(tw)
for a,b in edges(orient(tw)):f=Face(a,b,6,9.4);[f.box(u-.07,u+.07,6.4,8.6,0,.14) for u in(.25,.5,.75)];f.box(0,1,8.8,9.1,0,.2)
for k,(a,b) in enumerate(edges(orient(tw.simplify(.3)))):L=math.dist(a,b);pan(a,b,Polygon([(-.3,9.6),(L+.3,9.6),(L/2,12)]),-.4,.4)
c=A(0,0);side(A.box(-1.6,-1.6,1.6,1.6),10,13.2);hip(A,*t0,9.6,3.4,.9);[ext(rect(*A(u,v),.22,.22,A.a),12.6,14.6) for u in(-1.4,1.4) for v in(-1.4,1.4)];q=A.box(-1.75,-1.75,1.75,1.75);ext(q,13,13.25,True);loft([A(x,y) for x,y in((-2.2,-2.2),(2.2,-2.2),(2.2,2.2),(-2.2,2.2))],[A(x*.32,y*.32) for x,y in((-2.2,-2.2),(2.2,-2.2),(2.2,2.2),(-2.2,2.2))],14.5,17.2)
loft([A(x*.7,y*.7) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[A(x*.06,y*.06) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],17.2,20.6);finial(*c,20.4,.6);flat(A.box(-2.2,-2.2,2.2,2.2),14.5,False)
w=A.bounds(fp('p701'));porch('w',w[0]-2.6,-2.2,w[0]+1.4,2.2,4.4,2.);side(orient(fp('p701').simplify(.4)),bt,4.6);flat(fp('p701'),4.6);steps(A,'w',w[0]-3.6,-1.8,w[0]-2.6,1.8,Z,6,.36,.17)
for i,v in(('p702',None),('p703',None)):   # фронтоны ризалитов к улице
    b=A.bounds(fp(i));m=(b[1]+b[3])/2;a_,b_=A(b[0],m+3.2),A(b[0],m-3.2);pan(a_,b_,Polygon([(-.5,4.8),(6.9,4.8),(3.2,8.2)]),-3.4,.5);hip(A,b[0]-.4,m-3.2,b[0]+6,m+3.2,4.85,3.5,.5,(0,1));finial(*A(b[0]-.3,m),8.2,.35)
finish('w50649330','Музей народных музыкальных инструментов имени Ыкыласа',C,['p700','p701','p702','p703'])
# ==================== Мемориал Славы: горельеф над гранитной стеной, зубцы кремлёвской стены, плита с Вечным огнём
A=At(5131,6368.6,5.4);C=A(0,0);r=np.random.default_rng(28);bt=-1.2
ext(A.box(-2.2,-5,2.4,5),bt,2.5);ext(A.box(-2.6,-5.6,2.9,5.6),bt,.6);pan(A(2.4,-4.6),A(2.4,4.6),box(.4,1.2,8.8,2.1),0,.1)
a,b=A(1.2,-9),A(1.2,9);O=Polygon([(5.4,2.5),(12.6,2.5),(14,4.6),(17.2,6.2),(17.6,8.6),(15,10.2),(12,9.2),(9.4,10.4),(6.4,9.2),(3,10.4),(.4,8.4),(.9,6),(4,4.8)])
for k in range(150):   # рваная бронзовая масса
    x,z=r.uniform(0,18),r.uniform(2.5,10.2)
    if not O.contains(Point(x,z)):continue
    s=r.uniform(.7,1.9);n_=int(r.integers(4,7));g=Polygon([(x+s*r.uniform(.6,1.1)*math.cos(t),z+s*r.uniform(.6,1.1)*math.sin(t)) for t in sorted(r.uniform(0,TAU,n_))]).convex_hull
    if g.area>.4:pan(a,b,g.intersection(O.buffer(.5)),-r.uniform(.8,2.8),r.uniform(.2,1.7))
B=lambda x,z,o:[*(np.array(a)+(np.array(b)-a)/18*x+A.e*o),z]   # фигура панфиловца с раскинутыми руками
beam(B(9,3,2),B(9,7.6,2.6),1.5,1.1);beam(B(9,7.2,2.6),B(5,8.4,2.4),.6);beam(B(9,7.2,2.6),B(13,8.2,2.4),.6);h=B(9,8.4,2.8);lathe(h[0],h[1],[(.1,7.6),(.5,8),(.55,8.6),(.35,9),(0,9.15)],8)
for v in(-3.6,0,3.6):   # зубцы «ласточкин хвост»
    a_,b_=A(-3.4,v-1.6),A(-3.4,v+1.6);pan(a_,b_,Polygon([(0,bt),(3.2,bt),(3.2,12.2),(1.6,10.9),(0,12.2)]),-1.1,0);T([]);a2,b2=A(-4.5,v+1.6),A(-4.5,v-1.6);pan(a2,b2,Polygon([(0,bt),(3.2,bt),(3.2,12.2),(1.6,10.9),(0,12.2)]),-.05,.02)
zf=lambda u,v:gz(*A(u,v))-gz(*C)
z=zf(38,2);ext(A.box(24,-1.3,50,3.9),z-1.5,z+.75);ext(A.box(25,1,28.6,2.6),z+.75,z+1.5);f=A(45,1.3);lathe(*f,[(2.3,z+.75),(2.2,z+.95),(1.1,z+1.05),(.9,z+.85),(0,z+.85)],20)
for k in range(9):t=k*2.4;g=pol(f,.1+.3*(k%3),t);lathe(*g,[(.28,z+.9),(.34,z+1.3),(.12,z+1.9),(0,z+2.3+.2*(k%2))],6)
for k in range(14):   # цепное ограждение
    for v in(-2.4,5.):q=A(24+k*2,v);ext(rect(*q,.16,.16,A.a),z-1,z+.8);k<13 and beam([*q,z+.7],[*A(26+k*2,v),z+.7],.05)
for s in(1,-1):   # низкие гранитные стены по сторонам
    v=1.3+s*13;zz=zf(28,v);ext(A.box(6,v-.5,46,v+.5),zz-2,zz+2.2)
finish('w1458041579','Мемориал Славы',C)
# ==================== «Арасан»: каменные ленты, купола с рёбрами, вход-арка
PT={i:orient(fp(i)) for i in'w50568028 p863 p866 p869 p865 p860 p862 p859 p857 p856 p853 p861 p852 p858 p867 p864 p870 p871 p872 p873'.split()};C=mid(U(list(PT.values())));bt=-3.4
def stone(p,h,slit=0,par=1.):
    p=orient(p.simplify(.15));glazing(p.buffer(-.25,join_style=2),bt,h)
    for z in np.arange(-.6,h-.3,.95):q=p;side(q,z,z+.8);flat(q.difference(p.buffer(-.3,join_style=2)),z+.8);flat(q.difference(p.buffer(-.3,join_style=2)),z,False)
    roof(p,h,par,.5)
    if slit:
        for a,b in edges(p.simplify(.6)):
            L=math.dist(a,b)
            if L>9:
                f=Face(a,b,0,h);m=round(L/slit)
                for k in range(m):u=(k+.5)/m;f.box(u-.55/L,u+.55/L,3,h-3,0,.35);f.box(u-.3/L,u+.3/L,3.6,h-3.6,.35,.5)
stone(PT['p863'],12);stone(PT['p869'],11);stone(PT['p862'],12,7);stone(PT['p864'],12,6);stone(PT['p873'],10);stone(PT['p860'],14.2,0,.6)
for i in('p859','p861','p858'):ext(PT[i],bt,14)
for i in('p870','p871'):ext(PT[i],bt,10)
def big(i,z,h,drum,n):   # барабан с арочными окнами и ребристый купол
    c=mid(PT[i]);r=math.sqrt(PT[i].area/math.pi);cupola(c,r,z,h,n,40,.6,drum)
    for k in range(n):t=(k+.5)*TAU/n;q=pol(c,r*.985,t);ext(rect(*q,.35,r*.16,math.degrees(t)),z+.3,z+drum-.5)
big('w50568028',12.6,6.6,2.2,28);big('p853',12.4,5.,1.6,24);big('p852',12.4,5.,1.6,24);big('p867',8.6,5.2,1.6,22)
ext(PT['p867'].buffer(.8),bt,8.6)
for c in((4656.1,6355.4),(4654.8,6367.1)):cupola(c,5.85,11.,3.6,20,32,.5,1.6);lathe(*c,[(6.3,11),(6.3,12.9),(5.7,12.9)],32,False)   # два купола в правом крыле
for i in('p866','p865','p857','p856'):c=mid(PT[i]);cupola(c,2.7,12.2,1.7,0,20,.3,.6)
g=orient(PT['p872']);bb=At(4596.2,6340,4.9);w=4.9;a,b=bb(-w,-1.5),bb(w,-1.5);wall(a,b,bt,11.4,[arch(w,.8,6,8,0,9)],3.,True);side(bb.box(-w,-1.5,w,8),bt,11.4);flat(bb.box(-w,-1.5,w,8),11.4)
for k in range(1,4):R0=3+k*.55;pan(a,b,U([Point(w,.8+5).buffer(R0,10).intersection(box(-9,5.8,20,20)),box(w-R0,.8,w+R0,5.8)]).difference(U([Point(w,5.8).buffer(R0-.3,10).intersection(box(-9,5.8,20,20)),box(w-R0+.3,.8,w+R0-.3,5.8)])).intersection(box(0,0,2*w,11.2)),0,.5-k*.1)
steps(bb,'s',-5,-6,5,-1.5,.8,14,.42,.17)
finish('w50568028','Оздоровительный центр «Арасан»',C,[i for i in PT if i[0]=='p'])
# ==================== гостиница «Отырар»: арочные окна и округлые балконы, портал-арка, павильоны с фонарями и круглый ресторан
A=At(4783,6572.6,5.2);C=A(0,0);bt=-3.;u0,v0,u1,v1=-43.,-8.2,44.,8.2;H=18.6;fl0=4.6;q=A.box(u0,v0,u1,v1)
for k in'ew':a,b=A.side(k,u0,v0,u1,v1);wall(a,b,bt,H);pil(a,b,0,H,4.1,.4,.25)
for k in'sn':
    a,b=A.side(k,u0,v0,u1,v1);L=math.dist(a,b);m=24;s=L/m;wall(a,b,bt,.6);wall(a,b,.6,fl0,[box((j+.12)*s,.8,(j+.88)*s,fl0-.6) for j in range(m)],.5)
    f=(H-1.6-fl0)/4;wall(a,b,fl0,H,[arch((j+.5)*s,fl0+i*f+.15,s*.62,f*.82,0,4) for j in range(m) for i in range(4)],.9);F_=Face(a,b,0,H)
    for j in range(m):
        for i in range(4):
            if k=='s' and i<2 and 10<=j<=13:continue
            e=F_.at((j+.5)/m,0,-.25);z=fl0+i*f+.05;t=math.atan2(F_.n[1],F_.n[0]);lathe(e[0],e[1],[(.2,z-.45),(1.15,z-.1),(1.25,z+.1),(1.25,z+1.0),(1.1,z+1.0),(0,z+.9)],5,False,t-math.pi/2,0,math.pi)
    for j in range(m+1):x=min(max(j/m,.2/L),1-.2/L);F_.box(x-.2/L,x+.2/L,fl0,H,0,.22)
band(q,fl0-.35,fl0+.1,.35);band(q,H-1.1,H,.45);roof(q,H,.9,.4);boxes(q,H,5,5)
a,b=A(-6.2,v0-5.4),A(6.2,v0-5.4);wall(a,b,bt,12.4,[arch(6.2,.7,7.6,10.4,0,10)],6,True);side(A.box(-6.2,v0-5.4,6.2,v0),bt,12.4);flat(A.box(-6.2,v0-5.4,6.2,v0),12.4);pan(a,b,U([Point(6.2,7.3).buffer(5,12).intersection(box(0,7.3,20,20)),box(1.2,.7,11.2,7.3)]).difference(U([Point(6.2,7.3).buffer(3.8,12).intersection(box(0,7.3,20,20)),box(2.4,0,10,7.3)])),0,.5)
steps(A,'s',-8,v0-8,8,v0-5.4,.7,11,.42,.17)
for s0,s1 in((u0+1,-7.4),(8.6,u1-.6)):
    p=A.box(s0,v0-9,s1,v0);glazing(p.buffer(-.9,join_style=2),bt,4.6);glass(p.buffer(-.9,join_style=2),.6,3.6,1.8,(),.1,.12,False);ext(p,3.5,5.2,True)
    for t in(.36,.72):c=A(s0+(s1-s0)*(t if s0<0 else 1-t),v0-4.6);cupola(c,3,5.2,1.1,10,24,.01,.7,False)
for i,h in(('p993',7.),('p992',10.4)):p=orient(fp(i).simplify(.15));block(p,bt,.6,h,1 if h<8 else 2,3.2,.8,w=.55)
c=mid(fp('p991'));r=13.2;lathe(*c,[(r,10),(r,12.6),(r+.6,12.8),(r+.6,13.5),(r-.2,13.5),(r-.2,13),(0,13)],48,False);[ext(rect(*pol(c,r+.05,k*TAU/40),.3,.24,k*9),10,12.8) for k in range(40)]
for k in range(8):
    t=(k+.5)*TAU/8;g=orient(Polygon([pol(c,2.2,t-.25),pol(c,5.8,t-.3),pol(c,5.8,t+.3),pol(c,2.2,t+.25)]));side(g,13,13.9);v=[tuple(x) for x in np.array(g.exterior.coords)[:-1,:2]];cap(v,[14.6 if math.dist(x,c)<4 else 13.9 for x in v])
finish('w27482812','Гостиница «Отырар»',C,['p991','p992','p993','p994','p995','p996','p997','p998','p999'])
# ==================== «Кызыл-Тан»: торговый дом 1912 года, фронтоны с килевым верхом и шатёр над углом
A=At(4748,6780,5.);p=orient(fp('w27482836').simplify(.3));C=mid(p);bt=-1.8;Z=.8;H=5.6;side(p,bt,Z)
for a,b in edges(p):
    L=math.dist(a,b);big_=L>3;m=max(1,round(L/3.6));win(a,b,Z,H,1,3.6,.44,.18,.78,.3,trim=.18) if big_ else wall(a,b,Z,H)
    if big_:pil(a,b,Z,H,3.6,.45,.2)
def k_gable(a,b,u,w,h,o=.5):   # фронтон с изогнутыми скатами
    L=math.dist(a,b);g=Polygon([(u-w,H),(u+w,H),(u+w,H+.4),(u+w*.62,H+h*.42),(u+w*.3,H+h*.66),(u,H+h),(u-w*.3,H+h*.66),(u-w*.62,H+h*.42),(u-w,H+.4)]);pan(a,b,g,-2.2,o);pan(a,b,g.difference(g.buffer(-.35,join_style=2)),o,o+.3);t=np.array(a)+(np.array(b)-a)/L*u;finial(t[0],t[1],H+h-.1,.55)
E_=sorted(edges(p),key=lambda e:-math.dist(*e));band(p,H-.35,H+.1,.5);B_=A.bounds(p);r_=[A.inv(q) for q in p.exterior.coords]
hip(A,-32.6,-13,21.3,4.2,H+.05,2.7,.5);hip(A,-32.6,-6,-16.8,28.3,H+.04,2.6,.5)   # два крыла углом
q=orient(p.intersection(A.box(-16.6,15.8,-10.4,28.4)));roof(q,H+.1,.5,.3)   # плоская пристройка во дворе
for a,b in edges(p):
    L=math.dist(a,b);n=np.array([b[1]-a[1],a[0]-b[0]])/L
    if n@A.f<-.9 and L>20:
        for t in(.12,.38,.64,.9):k_gable(a,b,L*t,2.6 if t!=.38 else 3.6,2.4 if t!=.38 else 3.6)
    elif n@A.e>.5 and 6<L<14 and A.inv(a)[0]>0:k_gable(a,b,L/2,min(L/2-.3,3.),3)
c=mid(fp('p1000'));t=At(*c,5.);side(t.box(-2.9,-2.9,2.9,2.9),H,9.2);[win(*t.side(k,-2.9,-2.9,2.9,2.9),H+.6,9.2,1,2,.45,.3,.85,.2,'all') for k in'senw'];band(t.box(-2.9,-2.9,2.9,2.9),8.9,9.3,.5)
R=[(3.3,9.3),(3.1,10.6),(2.5,12.2),(1.6,13.6),(1.3,14.4)];S=lambda r,z:[t(x*r,y*r) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
for (r0,z0),(r1,z1) in zip(R[:-1],R[1:]):loft(S(r0,z0),S(r1,z1),z0,z1)
ext(t.box(-1.3,-1.3,1.3,1.3),14.4,14.7);[finial(*t(x,y),14.6,.4) for x in(-1.1,1.1) for y in(-1.1,1.1)];finial(*c,14.6,.9)
finish('w27482836','Торговый дом «Кызыл-Тан»',C,['p1000'])
# ==================== колоннада главного входа парка Горького: два пилона и двойной изогнутый ряд колонн
P0=[(5984.4,6626.4),(5983.2,6619.7),(5991.6,6618.3),(5992.8,6625)];P1=[(5996.6,6642.7),(5997.8,6649.1),(5988.9,6650.7),(5987.8,6644.3)]
E1=LineString([(5992.2,6625.1),(5993.8,6629.4),(5995,6633.8),(5995.3,6638.5),(5995.2,6643)]);W1=LineString([(5985.2,6626.3),(5987.3,6629.6),(5988.7,6633),(5989.4,6640.4),(5988.4,6644.2)]);C=mid(fp('w366926451'));bt=-1.2;ZC=8.3
m_=orient(Polygon([*E1.coords,*list(W1.coords)[::-1]]));ext(m_.buffer(.4),bt,.35);[(ext(m_.buffer(o,join_style=2),z0,z1,True)) for z0,z1,o in((ZC,ZC+.5,.3),(ZC+.5,9.6,.15),(9.6,10,.7),(10,10.7,.2))]
for ln in(E1,W1):
    for k in range(8):
        q=ln.interpolate((k+.5)/8,normalized=True);x=(q.x,q.y);c=ln.centroid;o=np.array(m_.centroid.coords[0]);d=np.array([*(o-np.array(x))]);d=np.array([1,-.2]) if ln is W1 else np.array([-1,.2]);x=np.array(x)+d/np.hypot(*d)*.75;ext(rect(*x,1.25,1.25,8),.35,1.05);rd(*x,1.05,ZC,.48,14)
for P in(P0,P1):
    p=orient(Polygon(P));side(p,bt,10.2);band(p,bt,1.1,.3);band(p,8.2,8.7,.3);band(p,9.6,10.2,.8);ext(p.buffer(-.6,join_style=2),10.2,11.4)
    for a,b in edges(p):
        L=math.dist(a,b);[pan(a,b,box(u,1.1,u+.75,8.2),0,.3) for u in(.25,L-1)]
        if L>6.4:pan(a,b,arch(L/2,1.6,2.2,5.6,0,8).buffer(.3).difference(arch(L/2,1.6,2.2,5.6,0,8)),0,.2)
    c=mid(p);[finial(*(np.array(c)+(np.array(q[:2])-c)*.8),11.3,.5) for q in P];finial(*c,11.4,1)
q=[[*W1.interpolate(t,normalized=True).coords[0],10.7+h] for t,h in((.3,0),(.4,1.4),(.45,1.),(.52,2.8),(.58,1.5),(.63,1.9),(.72,0))];[beam(a,b,.14) for a,b in zip(q[:-1],q[1:])]   # силуэт гор над входом
for t in(.08,.17,.26,.76,.85,.94):x=W1.interpolate(t,normalized=True);y=W1.interpolate(t+.05,normalized=True);beam([x.x,x.y,11.3],[y.x,y.y,11.3],.2,.9)
finish('w366926451','Колоннада парка Горького',C)
