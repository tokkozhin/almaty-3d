"""Гостиницы, вузы, торговые и деловые здания зоны «Абая». Контуры — OSM; ритм фасадов и форма верха — на глаз по фотографиям, сами фотографии в проект не копировались.
Высота «Глобуса» снижена с 83 до 66 м: смещение крыши на снимке 2025-10-23 (около 0,31 м на метр высоты, проверено по соседним башням) даёт 65 м."""
import zonekit;zonekit.footprints('abay')
from districts.kits.abay import *
TAU=2*math.pi
def pol(c,r,t):return c[0]+r*math.cos(t),c[1]+r*math.sin(t)
def drum(c,r,z0,z1,n=32,fl=3.3,mu=1,o=.14):   # круглая остеклённая башня: пояса и стойки
    lathe(*c,[(r,z0),(r,z1),(0,z1)],n,False)
    for z in np.arange(max(z0,0)+fl,z1,fl):lathe(*c,[(r,z-.35),(r+o,z-.35),(r+o,z+.35),(r,z+.35)],n,False)
    for k in range(0,n,mu):t=k*TAU/n;ext(rect(*pol(c,r+.05,t),.22,.16,math.degrees(t)),max(z0,0),z1)
def cupola(c,r,z,h=1.,n=24):   # купол с рёбрами и шпилем
    lathe(*c,[(r*1.06,z),(r*1.06,z+.5)]+[(r*math.cos(a),z+.5+r*h*math.sin(a)) for a in np.linspace(0,math.pi/2,8)],n)
    for k in range(12):
        t=k*TAU/12;q=[(*pol(c,r*math.cos(a)+.03,t),z+.5+r*h*math.sin(a)) for a in np.linspace(0,1.4,5)]
        for a,b in zip(q[:-1],q[1:]):beam(a,b,.14)
    finial(*c,z+.4+r*h,.8)
# ==================== Национальный банк (бывший): шесть этажей, пояса и вертикальные рёбра, арка на крыше
p=fp('w51337330');C=(p.centroid.x,p.centroid.y);bt=rise(C,p);H=24.;glazing(p.buffer(-1.,join_style=2),bt,H);glazing(p.buffer(-.9,join_style=2),bt,4.6);q=p.buffer(.5,join_style=2)
for z0,z1 in((4.4,5.8),(15.4,16.6),(20.4,H+1)):ext(q.difference(p.buffer(-1.05,join_style=2)),z0,z1,True)
flat(p,H)
for a,b in edges(p):
    L=math.dist(a,b);m=max(2,round(L/3.));f=Face(a,b,0,H)
    for k in range(m):
        c=(k+.5)/m;w=.66/L;f.box(c-w,c+w,5.8,15.4,-1,.25) if k%4 else f.box(c-w*.35,c+w*.35,5.8,15.4,-1,.0);f.box(c-w*.8,c+w*.8,16.6,20.4,-1,.1)
    for z in(9.,12.2):f.box(0,1,z,z+.3,-1,-.6)
    for k in range(0,m,2):c=(k+.02)/m+.3/L;f.box(c-.28/L,c+.28/L,bt,4.4,-.9,.2)
for i in('p614','p615'):
    if i in FP:ext(fp(i),bt,1.2)
A=At(2084.,3829.,95.4)   # эмблема у торца к улице Сатпаева
for k in range(24):a,b=[(*A(8*math.cos(t),6),H+1+5*math.sin(t)) for t in(k*math.pi/24,(k+1)*math.pi/24)];beam(a,b,.4)
for k in range(1,8):t=k*math.pi/8;beam([*A(2*math.cos(t),6),H+1.5+1.2*math.sin(t)],[*A(7.8*math.cos(t),6),H+1+4.9*math.sin(t)],.18)
finish('w51337330','Национальный банк, бывшее здание',C)
# ==================== Satbayev University: главный корпус с объёмными солнцезащитными панелями
p=fp('r19914874');C=(3073.1,3855.6);bt=rise(C,p);A=At(3069.,3859.5,95.2);main=A.box(-65,-8.6,62,8.6);H=31.2;glazing(main.buffer(-.9,join_style=2),bt,H);roof(main,H,1.1,.5);ext(p.difference(main.buffer(1.2,join_style=2)).buffer(-1.5).buffer(1.5,join_style=2),bt,H-3)
for s in(-1,1):
    a,b=(A(-65,-8.6),A(62,-8.6)) if s<0 else(A(62,8.6),A(-65,8.6));f=Face(a,b,0,H);m=30;fl=(H-4.6)/8;f.box(0,1,4.,4.7,-.9,.3);f.box(0,1,H-1.4,H+.6,-.9,.35)
    for k in range(m+1):u=min(max(k/m,.002),.998);f.box(u-.14/f.L,u+.14/f.L,4.6,H-1.4,-.9,.1)
    for r in range(8):
        z=4.6+r*fl*.955;f.box(0,1,z,z+.75,-.9,-.2)
        for k in range(m):   # скошенная панель-«лепесток» в каждой ячейке, через одну развёрнута
            u0,u1=k/m+.1/m,(k+1)/m-.1/m;um=u0+(u1-u0)*(.32 if (k+r)%2 else .68);P=f.at;zb,zt=z+.75,z+fl*.93
            q=[P(u0,zt-.6,-.1),P(u1,zt-.6,-.1),P(um,zt-.95,.85)];T([[P(u0,zt-.95,0),q[2],P(u0,zt-.1,0)],[q[2],P(u1,zt-.95,0),P(u1,zt-.1,0)],[P(u0,zt-.1,0),q[2],P(u1,zt-.1,0)],[P(u0,zt-.95,0),P(u1,zt-.95,0),q[2]]])
    for k in range(m//2):f.box((k+.5)*2/m-.25/f.L,(k+.5)*2/m+.25/f.L,bt,4.,-.9,.1)
for u in(-65,62):a,b=(A(-65,8.6),A(-65,-8.6)) if u<0 else(A(62,-8.6),A(62,8.6));wall(a,b,bt,H);f=Face(a,b,0,H);f.mull(3.4,.14,0,.12);f.rows(np.arange(3.3,H-1,3.3),.12,0,.1)
g=A.box(-9,8.6,9,15);side(g,bt,9);roof(g,9,.4,.3);f=Face(A(9,15),A(-9,15),0,9)   # стеклянный вход к парку с острым «клювом»
f.mull(1.5,.12,0,.2);f.rows([3,5,7],.12,0,.15);x=[A(-1.9,15),A(1.9,15),A(0,18.6)];top_=[*A(0,15.2),17.];T([[[*x[2],bt],[*x[0],bt],top_],[[*x[1],bt],[*x[2],bt],top_]]);[beam([*x[i],bt],top_,.3) for i in range(3)]
for i in('p500','p501','p499','p502'):
    if i=='p500':
        g=fp(i);low(C,g,12.6,3.4,3,[(.5,.24,.8,.35)]);i_=g.buffer(-5.5,join_style=2)
        for a,b in edges(orient(g.simplify(.8))):   # пологая скатная крыша
            if math.dist(a,b)>6:
                d=np.array(b)-a;d=d/np.hypot(*d);n_=np.array([-d[1],d[0]]);quad([*a,13.3],[*b,13.3],[*(np.array(b)-d*5+n_*7),15.6],[*(np.array(a)+d*5+n_*7),15.6])
    else:low(C,fp(i),{'p501':9.,'p499':10.,'p502':6.6}[i],3.6,2)
q=fp('p498');glazing(q.buffer(-.6,join_style=2),bt,31.2);roof(q,31.2,1.,.4)
for a,b in edges(q):bays(a,b,0,31.2,9,3.4,[(.62,.28,.84,.4)]);wall(a,b,bt,0)
g=fp('p503');ext(g,3.6,4.8,True);[ext(disc(*g.exterior.interpolate(s).coords[0][:2],.45,10),bt,3.6) for s in np.arange(1,g.exterior.length,7.)]
finish('r19914874','Satbayev University, главный корпус',C)
# ==================== Rixos Almaty: классический фасад со скруглёнными углами, четыре купола, стеклянная крыша атриума
p=fp('w240991397');C=(3459.7,5319.);bt=rise(C,p);H=30.;A=At(3460.4,5318.6,6.6);p=orient(p.simplify(.5));glazing(p.buffer(-.7),bt,H)
for a,b in edges(p):
    L=math.dist(a,b);f=Face(a,b,0,H);wall(a,b,bt,0)
    big=L>12;bays(a,b,0,7.4,1,4.6 if big else L,[(.7,.06,.84,.6)]);bays(a,b,7.4,26.2,6,2.35 if big else max(1.9,L/2),[(.46,.22,.84,.35)])
    if big:
        m=round(L/4.7)
        for k in range(m+1):   # пилястры нижнего яруса и балконы
            u=min(max(k/m,.5/L),1-.5/L);f.box(u-.5/L,u+.5/L,0,7.2,0,.7);f.box(u-.28/L,u+.28/L,8,25.8,0,.3)
        for k in range(m):
            for r in(1,3,5):z=7.4+r*18.8/6;f.box((k+.18)/m,(k+.82)/m,z-.15,z+.05,0,.95);f.box((k+.18)/m,(k+.82)/m,z+.05,z+.9,.85,.95)
for z,h,o in((7.1,.7,.8),(13.3,.4,.4),(22.7,.45,.5),(26.,.9,1.1)):belt(p,z,h,o)
top_=p.buffer(-1.6);side(top_,26.2,H);flat(p,26.2);roof(top_,H,.9,.4)
for a,b in edges(top_):
    L=math.dist(a,b)
    if L>12:Face(a,b,26.2,H).mull(2.35,1.,0,.35)
at_=A.box(-32,-15,32,22);ext(at_.buffer(.8,join_style=2),H,H+1.2)   # стеклянная скатная крыша
r=[[*A(u,v),H+1.2] for u,v in((-32,-15),(32,-15),(32,22),(-32,22))];k0,k1=[[*A(u,3.5),H+6.4] for u in(-20,20)];quad(r[0],r[1],k1,k0);quad(r[2],r[3],k0,k1);T([[r[1],r[2],k1],[r[3],r[0],k0]])
for s in np.linspace(0,1,23):
    for v,sg in((-15,1),(22,-1)):u=-32+64*s;w=max(.02,min(1,(u+32)/12,(32-u)/12));beam([*A(u,v),H+1.25],[*A(u,v+(3.5-v)*w),H+1.25+5.2*w],.16)
for u,v in((-37.6,-20),(38,-20),(-37.6,21),(38,21)):   # угловые башенки
    c=A(u,v);lathe(*c,[(5.2,24),(5.2,30.6),(5.7,30.8),(5.7,31.5),(4.9,31.5)],28,False);[ext(rect(*pol(c,5.2,k*TAU/12),.5,.45,k*30),26.4,30.6) for k in range(12)];cupola(c,4.8,31.4,.95)
for a,b,o in((A(-9,-26.4),A(9,-26.4),0),(A(-43.6,8),A(-43.6,-8),0)):   # фронтоны
    f=Face(a,b,0,30);f.box(0,1,24.5,28,-3,1.);L=f.L;pan(a,b,Polygon([(-.8,28),(L+.8,28),(L/2,33.4)]),-3,1.3);[f.box(u-.035,u+.035,7.4,24.5,-.5,1.) for u in(.04,.28,.72,.96)]
g=A.box(-54,-5.5,-42,5.5);ext(g,5.2,6.6,True);ext(g.buffer(-.8,join_style=2),6.6,7.6);[ext(rect(*A(u,v),1.1,1.1,6.6),bt,5.2) for u in(-52.8,-47.6) for v in(-4.4,4.4)]   # портик подъезда
finish('w240991397','Rixos Almaty',C)
# ==================== Forum: каменные стены с высокими щелями, стеклянный цилиндр к проспекту, изогнутые белые ленты у площади
p=orient(fp('w634582643').simplify(1.2));C=(3518.,3574.6);bt=rise(C,p);H=24.;cy=(3559.,3673.)
glazing(p.buffer(-.7,join_style=2),bt,H);roof(p,H,1.3,.6)
for a,b in edges(p):
    L=math.dist(a,b);f=Face(a,b,0,H);wall(a,b,bt,0)
    if L<9:wall(a,b,0,H);continue
    m=max(1,round(L/6.4));st=L/m;wall(a,b,0,H,[g for k in range(m) for g in(box((k+.5)*st-.75,6,(k+.5)*st+.75,20.6),box((k+.12)*st,.3,(k+.88)*st,4.4))],.6);f.box(0,1,4.8,5.3,0,.35);f.box(0,1,21.6,22,0,.2)
    for k in range(m+1):u=min(max(k/m,.3/L),1-.3/L);f.box(u-.3/L,u+.3/L,5.3,H+1.2,0,.35)
for r,z0,z1 in((16.4,bt,30.),):   # цилиндр с наклонным верхом
    n=56;zt=lambda t:27.5+4.5*math.cos(t-1.2);P=lambda t,z,q=r:[*pol(cy,q,t),z]
    for k in range(n):
        a,b=k*TAU/n,(k+1)*TAU/n;quad(P(a,z0),P(b,z0),P(b,zt(b)),P(a,zt(a)));beam(P(a,0,r+.1),P(a,zt(a),r+.1),.16)
        quad(P(a,zt(a),r+2.6),P(b,zt(b),r+2.6),P(b,zt(b)+.9,r+2.6),P(a,zt(a)+.9,r+2.6));T([[P(a,zt(a)+.9,r+2.6),P(b,zt(b)+.9,r+2.6),[*cy,28.4]],[P(b,zt(b),r+2.6),P(a,zt(a),r+2.6),[*cy,27.5]]])
        for j in range(1,14):z=j*2.1;z<min(zt(a),zt(b))-.4 and beam(P(a,z,r+.08),P(b,z,r+.08),.12)
for (x,y,h),R0 in(((3514.,3482.,20.),9.5),):   # закруглённый угол у площади: три ленты террас
    for z in(5.,10.4,15.8):lathe(x,y,[(R0,z),(R0+.9,z),(R0+.9,z+1.7),(R0,z+1.7)],32,False);lathe(x,y,[(0,z+.3),(R0,z+.3)][::-1],32,False)
    lathe(x,y,[(R0-2.5,bt),(R0-2.5,18)],32,False);lathe(x,y,[(R0+.4,20.),(R0+.4,21.2),(R0-3,21.2),(R0-3,20),(R0+.4,20)],32,False);[ext(disc(*pol((x,y),R0-.2,k*TAU/12),.28,8),bt,20) for k in range(12)]
path=[(3488,3617),(3522,3651),(3533,3656),(3546,3645),(3555,3608),(3547,3590),(3524,3585.5)]   # остеклённый пассаж на кровле
for a,b in zip(path[:-1],path[1:]):
    a,b=np.array(a,float),np.array(b,float);d=(b-a)/math.dist(a,b);a,b=a-d*2.6,b+d*2.6;L=math.dist(a,b);n_=np.array([-d[1],d[0]])
    for s in range(int(L/4)):
        q0,q1=a+d*s*4,a+d*min((s+1)*4,L)
        for j in range(5):t0,t1=j*math.pi/5,(j+1)*math.pi/5;P=lambda q,t:[*(q+n_*7*math.cos(t)),H+3.2*math.sin(t)+.4];quad(P(q1,t0),P(q0,t0),P(q0,t1),P(q1,t1));beam(P(q0,t0),P(q0,t1),.2)
for x,y,w,l,h in((3440,3569,26,42,5.),(3545,3548,46,54,4.5),(3553,3620,10,22,4)):ext(rect(x,y,w,l,-42 if x<3550 else 4),H,H+h);roof(rect(x,y,w,l,-42 if x<3550 else 4),H+h,.6,.4)
for x,y in((3455,3598),(3466,3608),(3560,3540),(3534,3512),(3525,3504)):hvac(x,y,3,8,2.6,-42,H+(4.5 if x>3530 and y<3560 else 0))
finish('w634582643','ТРЦ Forum',C)
# ==================== Rahat Palace: восьмиугольник вокруг атриума под стеклянным куполом, белые пилоны и арочный верх
p=orient(fp('p488').simplify(.8));C=(1995.3,3951.6);bt=rise(C,p);H=40.;ou=orient(Polygon(p.exterior));glazing(p.buffer(-.9,join_style=2),bt,H-1);flat(p,H-1)
for a,b in edges(ou):
    L=math.dist(a,b);wall(a,b,bt,1.);m=max(1,round(L/3.6));st=L/m
    wall(a,b,1.,H,[g for k in range(m) for g in([box((k+.5)*st-st*.33,1.4,(k+.5)*st+st*.33,5.6)]+[arch((k+.5)*st,6.6,st*.62,H-10.4,.05,5)])],.9)
    f=Face(a,b,1,H)
    for k in range(m):
        for r in range(9):z=9.4+r*3.05;f.box((k+.2)/m,(k+.8)/m,z,z+1.,-.85,-.35)
    for k in range(m+1):u=min(max(k/m,.3/L),1-.3/L);f.box(u-.28/L,u+.28/L,1,H-1.5,0,.35)
for z in(5.8,H-1.6,H-.2):belt(ou,z,.7,.55)
r0,r1=ccw([v[:2] for v in ou.buffer(.4,join_style=2).exterior.coords[:-1]]),ou.buffer(-1.8,join_style=2);ext(ou.difference(r1),H,H+1.4)
c=C;lathe(*c,[(16.9,H-1.2),(16.9,H+1.2)]+[(16.6*math.cos(t),H+1.2+7.*math.sin(t)) for t in np.linspace(0,math.pi/2,9)],24,False)
for k in range(24):
    q=[(*pol(c,16.65*math.cos(t),k*TAU/24),H+1.25+7.*math.sin(t)) for t in np.linspace(0,1.52,8)];[beam(a,b,.2) for a,b in zip(q[:-1],q[1:])]
for t in np.linspace(0,1.3,6)[1:]:r=16.65*math.cos(t);z=H+1.25+7*math.sin(t);lathe(*c,[(r,z-.08),(r+.12,z-.08),(r+.12,z+.1),(r,z+.1)],24,False)
low(C,fp('p489'),8.,4.,2);low(C,fp('p490'),5.,4.6,1);ext(fp('p491'),bt,4.)
g=rect(2030,3954,10,14,5);ext(g,5,6,True);[ext(disc(*g.buffer(-1).exterior.interpolate(s).coords[0][:2],.35,8),bt,5) for s in(0,8,20,28)]
finish('w1455776137','Rahat Palace',C)
# ==================== Regardal: пластина двенадцати этажей под 45°, стеклянная угловая башня с куполом, синий стеклянный низ
p=fp('w1455138968');C=(2837.5,3892.9);LOW=[fp(f'p{k}') for k in range(423,430)];bt=rise(C,U(LOW).convex_hull)
H=42.;p=orient(p);glazing(p.buffer(-.6,join_style=2),bt,H);roof(p,H,1.6,.5)
for a,b in edges(p):
    wall(a,b,bt,5);L=math.dist(a,b);bays(a,b,5,39.6,11,3.1,[(.62,.2,.8,.45)] if L>25 else [None,(.4,.2,.8,.4)]);wall(a,b,39.6,H);f=Face(a,b,5,H);L>25 and f.mull(3.1,.35,0,.35)
belt(p,39.4,.5,.6)
c=(2826.6,3912.2);drum(c,6.6,bt,46.,28,3.15,2);lathe(*c,[(6.6,46),(7.2,46.2),(7.2,47),(5,47),(5,49.6),(5.4,49.8)],28,False);cupola(c,4.9,49.6,.7)
for g in LOW:
    if g.area<60:continue
    h=24. if g.bounds[0]<2841 and g.bounds[1]>2 and g is LOW[1] else 13.;g=orient(g.buffer(.1,join_style=2));glazed(g,bt,h,1.8,int(h/3),.13,.18);roof(g,h,.8,.35)
g=rect(2862,3917,14,8,45);ext(g,5,6.6,True);[ext(disc(*g.buffer(-1).exterior.interpolate(s).coords[0][:2],.5,10),bt,5) for s in np.linspace(0,g.buffer(-1).exterior.length,7)[:-1]]
finish('w1455138968','Regardal Hotel',C)
# ==================== «Байконур»: стеклянная башня на нависающем стилобате
p=orient(fp('r19953594'));C=(2928.2,4339.2);A=At(*C,5.);bt=rise(C,A.box(-24,-24,24,24));H=41.5;glazed(p,8,H-2,1.55,20,.12,.16);ext(p.buffer(.4,join_style=2),H-2,H,True);roof(p.buffer(.4,join_style=2),H,.9,.5);flat(p,8,False)
for a,b in edges(p):f=Face(a,b,8,H);[f.box(0,1,z,z+.45,0,.24) for z in np.arange(11.2,H-3,3.3)];f.box(0,.02,8,H,0,.35);f.box(.98,1,8,H,0,.35)
g=orient(U([fp('p733'),p]).buffer(.05).buffer(-.05).simplify(.5));g=g if g.geom_type=='Polygon' else max(pp(g),key=lambda q:q.area)
lo=g.buffer(-2.6,join_style=2);glazed(orient(lo),bt,4.6,2.2,1);r0=ccw([q[:2] for q in lo.simplify(.4).exterior.coords[:-1]])
flat(g,4.6,False);glazed(g,4.6,9.6,1.8,2);ext(g.buffer(.5,join_style=2),9.6,10.8,True)
g=fp('p734');glazed(g,bt,5.6,2.6,1);ext(g.buffer(.3,join_style=2),5.6,6.8,True)
hvac(*A(-5,2),3,7,2.6,5,H);ext(A.box(2,-6,8,6),H,H+3)
finish('r19953594','Бизнес-центр «Байконур»',C)
# ==================== Holiday Inn: два крыла углом, круглая стеклянная башня на стыке
p=orient(fp('w886766848').simplify(.6));C=(3830.5,3509.2);bt=rise(C,p);c=(3813.6,3507.2)
wings=[orient(Polygon([(3816.5,3503.1),(3822.4,3508.8),(3810.4,3520.9),(3837.8,3547.9),(3850.2,3535.4),(3862.3,3524.1),(3834.4,3495.7),(3825.5,3493.5)])).intersection(p.buffer(.3))]
g=max(pp(wings[0]),key=lambda q:q.area);g=orient(g.simplify(.6));H=32.7;glazing(g.buffer(-.7,join_style=2),bt,H);roof(g,H,1.3,.5)
for a,b in edges(g):
    wall(a,b,bt,5);L=math.dist(a,b);wall(a,b,5,H) if L<3 else bays(a,b,5,H-1.2,8,3.5,[(.78,.3,.84,.4)]);wall(a,b,H-1.2,H)
    if L>9:
        f=Face(a,b,0,H+1);m=max(1,round(L/7));[f.box(min(max(k/m,.5/L),1-.5/L)-.45/L,min(max(k/m,.5/L),1-.5/L)+.45/L,0,H+.6,0,.6) for k in range(m+1)]
belt(g,H-1.3,.6,.8);belt(g,4.7,.6,.7)
lo=p.difference(g.buffer(.05))
for q in pp(lo):
    if q.area>40:low(C,q,7.2,4,2,[(.74,.12,.86,.4)])
drum(c,7.,bt,34.5,32,3.45,2);lathe(*c,[(7,34.5),(7.8,34.8),(7.8,35.8),(6,35.8),(6,38.4),(6.5,38.6),(6.5,39.2),(0,39.6)],32,False)
c=(3801.,3490.8);drum(c,4.5,bt,10,24,3.3,2);lathe(*c,[(4.5,10),(5.2,10.2),(5.2,11),(3,11),(3,12.6),(3.3,12.8),(0,14)],24,False)
finish('w886766848','Holiday Inn Almaty',C)
# ==================== «Глобус»: круглая башня с куполом и арочной галереей, белый корпус рядом
C=(1170.3,4314.9);bt=-1.6;R=22.;n=40;S_=.79
lathe(*C,[(R-.8,bt),(R-.8,59)],n,False);flat(disc(*C,R),59)
for k in range(n):
    t0,t1=k*TAU/n,(k+1)*TAU/n;a,b=pol(C,R,t0),pol(C,R,t1);L=math.dist(a,b);wall(a,b,bt,8,[arch(L/2,0,L*.72,6.8,.05,5)],.7);z=[8+q*3.4 for q in range(16)]
    wall(a,b,8,60,[box(L*(.1 if k%5 else .3),q+.9,L*(.9 if k%5 else .7),q+2.9) for q in z[:15]],.7);f=Face(a,b,8,60);k%5==0 and f.box(0,.16,8,60,0,.6)
for z,o,h in((7.6,.9,.8),(18,.5,.5),(49.,.5,.5),(55.6,.8,.7),(59.4,1.4,1.)):lathe(*C,[(R,z),(R+o,z),(R+o,z+h),(R,z+h)],n,False)
lathe(*C,[(R+.2,60.4),(R-1.4,60.4),(R-1.4,59)],n,False);lathe(*C,[(14.6,59),(14.6,63),(15.4,63.2),(15.4,64.2),(12,64.2)],n,False)
for k in range(24):ext(rect(*pol(C,14.7,k*TAU/24),.5,.5,k*15),59,63)
cupola(C,9.4,63.6,.42,32)
g=orient(fp('p152').simplify(.8));H=47.;glazing(g.buffer(-.6,join_style=2),bt,H);roof(g,H,1.4,.6)
for a,b in edges(g):
    if Point((a[0]+b[0])/2,(a[1]+b[1])/2).distance(Point(*C))<R:continue
    wall(a,b,bt,1);bays(a,b,1,8,1,5,[(.6,.05,.86,.6)],3);bays(a,b,8,H-1.5,11,3.4,[(.5,.24,.82,.35)],2.4);wall(a,b,H-1.5,H)
belt(g,7.6,.7,.7);belt(g,H-1.8,.8,.9)
finish('w192495126','«Глобус»',C)
# ==================== ALT University: две пластины с горизонтальными лентами, зал с козырьком
C=(3030.,4900.3);bt=-2.6
for i,h in(('r21746433',25.2),('p47',25.2)):
    g=orient(fp(i).simplify(1.));glazing(g.buffer(-1.,join_style=2),bt,h);roof(g,h,1.,.5);n=7;st=(h-1)/n
    for a,b in edges(g):
        L=math.dist(a,b);f=Face(a,b,0,h)
        if L<14:wall(a,b,bt,h);continue
        wall(a,b,bt,.8)
        for k in range(n):z=.8+(k+.52)*st*.98;f.box(0,1,z,z+st*.46,-1,.35)
        f.mull(6,.35,-1,-.1);f.mull(1.5,.08,-1,-.8)
for i,h in(('p49',10.2),('p50',10.2),('p54',6.6),('p52',6.6),('p53',6.6),('p55',3.6)):
    if i in FP and fp(i).area>30:low(C,fp(i),h,4.,max(1,round(h/3.4)))
g=orient(fp('p51').simplify(1.));glazing(g.buffer(-2.4,join_style=2),bt,4.4);ext(g,4.4,10.6,True);roof(g,10.6,.7,.4)
for a,b in edges(g):
    f=Face(a,b,4.4,10.6);r=np.random.default_rng(97);L=f.L;[pan(a,b,box(u,5.4,u+r.uniform(.5,1.4),5.4+r.uniform(2.2,3.8)),-.05,.22) for u in np.arange(2,L-3,3.1)];f.box(0,1,9.6,10.6,0,.35)
    for k in range(int(L/5)):q=f.at((k+.5)/int(L/5),0,-.8);ext(rect(q[0],q[1],.45,.45,5),bt,4.4)
c=fp('r21746433').centroid;f=At(3030,4900.3,95.6)
for k,s in enumerate(((-9,0,-5,6),(-5,6,-3.4,0),(-1,6,-1,0),(-1,0,3,0),(4,6,9.5,6),(6.8,6,6.8,0))):beam([*f(s[0],0),26.6+s[1]],[*f(s[2],0),26.6+s[3]],.9)
finish('r21746433','ALT University',C)
# ==================== Olympic Arena и бизнес-центр рядом: стеклянный низ, белый верх, козырёк на гранитных столбах
g=orient(fp('w778821846').simplify(1.));C=(g.centroid.x,g.centroid.y);bt=rise(C,g);A=At(*C,5.);H=16.;glazing(g.buffer(-.3,join_style=2),bt,H);roof(g,H,.8,.6)
for a,b in edges(g):
    f=Face(a,b,bt,H);L=f.L
    if L>10:f.mull(2.1,.12,-.3,.05,0);f.rows([2.4,4.8,7.2,9.6],.12,-.3,.03);f.box(0,1,11.6,H+.8,-.3,.45);f.mull(5,.1,.45,.52,11.6)
    else:f.box(0,1,bt,H+.8,-.3,0)
q=A.box(-12,-44.5,16,-37);ext(q,5,6.4,True);[ext(rect(*A(u,-43.3),1.2,1.2,5),bt,5) for u in np.linspace(-10.8,14.8,6)];ext(A.box(-15,-46,19,-38),bt,1.)
finish('w778821846','Olympic Arena',C)
g=orient(fp('w778821847').simplify(1.));C=(g.centroid.x,g.centroid.y);bt=rise(C,g);H=28.7;glazed(g,bt,H,1.9,8,.13,.15);roof(g,H,1.2,.5)
for a,b in edges(g):
    f=Face(a,b,0,H);[f.box(0,1,z,z+1.15,0,.4) for z in np.arange(3.2,H,3.55)];f.box(0,.03,0,H+1.2,0,.6);f.box(.97,1,0,H+1.2,0,.6)
for v in(-20,0,18):hvac(*At(*C,5)(4,v),3,8,2.4,5,H)
finish('w778821847','Бизнес-центр на Абая, 44/2',C)
# ==================== Bayzak: длинный белый корпус с вертикальными пилонами вдоль дуги Жандосова
g=orient(fp('w51275735').simplify(1.));C=(g.centroid.x,g.centroid.y);bt=rise(C,g);H=21.4;glazing(g.buffer(-.8,join_style=2),bt,H);roof(g,H,1.5,.6)
for a,b in edges(g):
    L=math.dist(a,b);wall(a,b,bt,.6);bays(a,b,.6,4.4,1,4.4,[(.8,.05,.9,.7)],3);bays(a,b,4.4,H-1.4,5,2.9,[(.66,.22,.84,.7)],3);wall(a,b,H-1.4,H)
    if L>12:Face(a,b,4,H+1.4).mull(2.9,.4,0,.6)
belt(g,4.1,.5,.7);finish('w51275735','Бизнес-центр Bayzak',C)
