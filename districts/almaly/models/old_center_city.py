"""Городские здания: Дом правительства (КБТУ), Центральная мечеть, Зелёный базар, ЦУМ, «Детский мир».
Контуры и высоты частей — OSM; ярусы и ритм — на глаз по фотографиям, сами фотографии в проект не копировались.
Зелёный базар на реконструкции, здесь его привычный вид с девятью световыми пирамидами."""
import zonekit;zonekit.footprints('old-center')
from districts.kits.old_center import *
# ==================== Дом правительства: портик из десяти каннелированных колонн, тяжёлый карниз, корпуса с вальмовыми крышами, круглый зал
A=At(4155.2,5954.7,5.75);C=(4153.,5985.);bt=-4.5;Z=1.2;H=24.
body=A.box(-37,8.2,34.8,24.8);side(body,bt,Z);u0,v0,u1,v1=-37,8.2,34.8,24.8
for k in'sne':
    a,b=A.side(k,u0,v0,u1,v1);win(a,b,Z,19.6,5,3.7,.4,.28,.78,.35)
a,b=A.side('w',u0,v0,u1,v1);win(a,b,Z,19.6,5,3.7,.4,.28,.78,.35)
F=(-30,0,29.9,8.2)   # портик: пилоны по краям и колонны между ними
for s0,s1 in((F[0],-23.4),(23.4,F[2])):
    p=A.box(s0,0,s1,8.2);side(p,bt,Z)
    for k in'sew':win(*A.side(k,s0,0,s1,8.2),Z,19.6,5,3.3,.4,.28,.78,.35)
ext(A.box(-23.4,-.6,23.4,8.2),bt,Z)
a,b=A.side('s',-23.4,4.6,23.4,8.2);L=math.dist(a,b);n=11
wall(a,b,Z,19.6,[h for k in range(n) for h in(box((k+.5)*L/n-.85,Z+.1,(k+.5)*L/n+.85,6),box((k+.5)*L/n-.85,7.4,(k+.5)*L/n+.85,12.6),box((k+.5)*L/n-.85,14,(k+.5)*L/n+.85,18))],.5)
for k in range(10):
    x=A(-23.4+46.8*(k+.5)/10,1.1);ext(rect(*x,2.3,2.3,A.a),Z,Z+.6);rd(*x,Z+.6,18.8,.85,18);ext(rect(*x,2.3,2.3,A.a),18.8,19.6,True)
    for j in range(12):q=pol(x,.86,j*TAU/12);beam([*q,Z+1.4],[*pol(x,.76,j*TAU/12),18],.1)
top=U([body,A.box(*F)]).buffer(.01);ext(top,19.6,22.4,True);band(top,19.6,20.1,.3);band(top,22.4,23,.7);band(top,23,23.5,1.2);side(top,22.4,23.5);roof(top,23.5,1.2,.5)
for a,b in edges(orient(top.simplify(.1))):
    L=math.dist(a,b)
    if L>6:f=Face(a,b,19.6,24);m=round(L/1.3);[f.box((k+.5)/m-.25/L,(k+.5)/m+.25/L,21.7,22.4,0,.6) for k in range(m)];f.mull(3.6,.6,-.55,.1,24.2);rail([tuple(a),tuple(b)],24.6,.7,1.8)
hip(A,-34,10.5,32,22.5,23.6,3.2,0);beam(A(0,5,23.5),A(0,5,37),.2);T([[A(0,5,36.6),A(3.4,5.4,36.4),A(3.4,5.4,34.6)],[A(0,5,36.6),A(3.4,5.4,34.6),A(0,5,34.6)],[A(0,5,36.6),A(3.4,5.4,34.6),A(3.4,5.4,36.4)],[A(0,5,36.6),A(0,5,34.6),A(3.4,5.4,34.6)]])
steps(A,'s',-24,-3,24,-.6,Z-.1,9,.45,.17)
w=orient(fp('p707').simplify(.4));w=orient(max(pp(w.difference(top.buffer(.05))),key=lambda g:g.area));side(w,bt,Z);h=17.2
for a,b in edges(w):win(a,b,Z,h,4,3.9,.38,.26,.78,.3)
flat(w,h);band(w,h-.9,h-.5,.35);band(w,h-.5,h,.8);band(w,5.2,5.5,.18)
def bar4(p0,p1,wd,rh,ends=(1,1)):   # вальмовая крыша над корпусом по осевой линии
    a=math.degrees(math.atan2(p1[1]-p0[1],p1[0]-p0[0]));B=At(*p0,a);hip(B,0,-wd/2,math.dist(p0,p1),wd/2,h+.02,rh,.5,ends)
bar4((4108.5,5963),(4098.9,6068.2),16.6,3.6);bar4((4198.4,5971.5),(4187.4,6076.4),17,3.6);bar4((4106,6021.6),(4190,6029.6),10.4,3.);bar4((4148.6,6026),(4144.9,6054.4),20,3.8)
c=mid(fp('p706'));r=8.3;lathe(*c,[(r,h),(r,20.6),(r+.7,20.9),(r+.7,21.4),(r-.3,21.4),(0,24.4)],40,False);[ext(rect(*pol(c,r+.02,k*TAU/20),.35,.7,k*18),h,20.8) for k in range(20)]
finish('r3206854','Дом правительства (КБТУ)',C,['p706','p707'])
# ==================== Центральная мечеть: мраморные стены с высокими арками, портал, золотой купол, четыре башенки и минарет
A=At(4957.,7411.7,4.35);C=(4957.,7411.7);bt=-2.6;Z=1.5;H=14.6
p=orient(Polygon(fp('p9').exterior).simplify(.35));ext(p.buffer(1.6,join_style=2),bt,Z);por=fp('p7').buffer(.4)
for a,b in edges(p):
    L=math.dist(a,b)
    if L<4 or por.contains(Point((a[0]+b[0])/2,(a[1]+b[1])/2)):wall(a,b,Z,H);continue
    m=max(1,round(L/4.7));s=L/m;Q=[]
    for k in range(m):Q+=[arch((k+.5)*s,Z+.5,s*.56,8.1,.35,7),arch((k+.5)*s,Z+9.7,s*.26,2.1,.35,4)]
    wall(a,b,Z,H,Q,.9)
    for q in Q[::2]:pan(a,b,q.buffer(.32).difference(q).intersection(box(0,Z+.5,L,H)),0,.18)
    for k in range(m):   # узорная решётка окон
        f=Face(a,b,Z,H);u=(k+.5)*s;[f.box((u+d-.05)/L,(u+d+.05)/L,Z+.5,Z+7.6,-.85,-.6) for d in(-s*.14,0,s*.14)];[f.box((u-s*.28)/L,(u+s*.28)/L,z,z+.1,-.85,-.6) for z in(3.6,5.4,7.)]
    f=Face(a,b,Z,H+2);n=max(2,round(L/1.15))
    for k in range(n):f.box((k+.16)/n,(k+.84)/n,H+.6,H+1.5,-.45,.12)   # зубцы парапета
band(p,Z+8.9,Z+9.2,.18);band(p,H-.7,H-.3,.35);band(p,H-.3,H+.05,.6);roof(p,H,.6,.45)
c=mid(fp('w1458254422'));R=9.7;lathe(*c,[(R+1.6,H),(R+1.6,H+1.4),(R+.6,H+1.4)],40,False);N=24
lathe(*c,[(R*.95,H+1.4),(R*.95,H+5.2),(R*1.05,H+5.4),(R*1.05,H+6),(R*.98,H+6)],48,False)
for k in range(N):
    t=k*TAU/N;q=pol(c,R*.97,t);ext(rect(*q,.5,.55,math.degrees(t)),H+1.4,H+5.3);q2,q3=pol(c,R*.955,t+.2),pol(c,R*.955,t+.06);pan(q3,q2,arch(math.dist(q2,q3)/2,H+1.9,.95,2.9,.3,4),0,.12)
P=[(R*q,z) for q,z in((.97,0),(1.03,.1),(1.045,.2),(1.02,.33),(.95,.47),(.83,.6),(.66,.73),(.46,.84),(.25,.93),(.08,.985),(.02,1))];P=[(a,H+6+b*10.6) for a,b in P];lathe(*c,P,48)
for k in range(24):
    q=[[*pol(c,a+.03,k*TAU/24),z] for a,z in P[:-1]];[beam(a,b,.14) for a,b in zip(q[:-1],q[1:])]
finial(*c,H+16.4,1.5)
def tower(c,z0,r,Z_,dz):   # гранёный ствол, балкон на сталактитах, фонарь из колонок, купол
    lathe(*c,[(r*1.12,z0),(r*1.12,z0+.6),(r,z0+.9),(r*.93,Z_-1.2),(r*1.25,Z_),(r*1.38,Z_+.15),(r*1.38,Z_+.4),(0,Z_+.4)],8,False,math.pi/8)
    pts=[pol(c,r*1.28,k*TAU/16) for k in range(16)];rail(pts,Z_+.4,.95,1.,True);z=Z_+.4;lathe(*c,[(r*.5,z),(r*.5,z+dz)],8,False);[ext(rect(*pol(c,r*.82,k*TAU/8),.34,.34,k*45),z,z+dz) for k in range(8)];lathe(*c,[(r*1.02,z+dz-.35),(r*1.15,z+dz-.2),(r*1.15,z+dz+.2),(r*.9,z+dz+.2)],16,False);flat(disc(c,r,16),z+dz-.35,False);return z+dz+.2
for i in('p4','p3','p5','p2'):x=mid(fp(i));z=tower(x,bt,2.3,17.8,2.7);onion(x,1.95,z,3.,20,.5)
x=mid(fp('p6'));lathe(*x,[(2.6,H),(2.6,H+3.4),(2.9,H+3.6),(2.9,H+4)],20,False);cupola(x,2.7,H+4,3.2,12,24,.5)
x=mid(fp('p1'));z=tower(x,bt,2.9,17.6,.1);z=tower(x,z,2.35,29.6,.1);z=tower(x,z,1.75,34.4,2.8);onion(x,1.6,z,3.4,20,.6)
q=orient(fp('p10'));ext(q,bt,9);band(q,8.5,9,.25)
q=orient(fp('p8'));glass(q,H,H+1.6,2,(),.12,.1,False);B_=A.bounds(q);hip(A,*B_,H+1.6,2.2,.2)   # световой фонарь
q=orient(fp('p7'));b_=A.bounds(q);g=(b_[0],b_[1]-.6,b_[2]+1.6,b_[3]+.6);a,b=A.side('e',*g);L=math.dist(a,b);n1=arch(L/2,Z,6.4,12.2,.4,10);wall(a,b,bt,20.4,[n1],3.2,True);[wall(*A.side(k,*g),bt,20.4) for k in'swn'];flat(A.box(*g),20.4)
pan(a,b,box(1.2,Z,L-1.2,19.4).difference(box(1.9,Z-1,L-1.9,18.7)),0,.3);pan(a,b,n1.buffer(.5).difference(n1).intersection(box(0,Z,L,20)),0,.25);band(A.box(*g),19.7,20.4,.4)
a2,b2=A.side('e',g[0],g[1],g[2]-3.1,g[3]);pan(a2,b2,arch(L/2,Z,3.,5.2,.4,6).buffer(.3).difference(arch(L/2,Z,3.,5.2,.4,6)),0,.2)
steps(A,'e',g[2],g[1]-2,g[2]+3,g[3]+2,Z,8,.45,.17)
finish('w1458254422','Центральная мечеть',C,['p9','p1','p2','p3','p4','p5','p6','p7','p8','p10'])
# ==================== Зелёный базар: витрины внизу, нависающий верх с лентой окон, девять световых пирамид
p=orient(Polygon(fp('r20040804').exterior));C=mid(p);bt=-3.4;q=p.buffer(-2.2,join_style=2);A=At(*C,4.8)
glass(q,.3,4.6,2.2,(3.4,),.16,.12,False);side(q,bt,.3);side(p,4.4,6.);flat(p,4.4,False);glazing(p.buffer(-.5,join_style=2),6,8);flat(p.difference(p.buffer(-.5,join_style=2)),6);ext(p,8,9.4,True);band(p,9.2,9.6,.3)
for a,b in edges(p):
    L=math.dist(a,b);f=Face(a,b,4.4,9.4)
    if L<2:f.pane(m=AUTO);continue
    m=max(1,round(L/2.2))
    for k in range(m+1):u=min(max(k/m,.12/L),1-.12/L);f.box(u-.12/L,u+.12/L,6,8,-.5,.08)
    n=max(1,round(L/6.6))
    for k in range(n+1):u=min(max(k/n,.35/L),1-.35/L);f.box(u-.35/L,u+.35/L,-1.5,4.4,-1.1,-.4)   # опоры навеса
for i in range(934,943):
    s=orient(fp(f'p{i}').simplify(.3));c=mid(s);side(s,9.4,10.6);band(s,10.3,10.7,.25);v=[tuple(x) for x in np.array(s.exterior.coords)[:-1,:2]];t=[(c[0]+(x-c[0])*.05,c[1]+(y-c[1])*.05) for x,y in v];loft(v,t,10.6,16.2)
    for j in range(4):
        a,b=np.array(v[j]),np.array(v[(j+1)%4]);cc=np.array(c);beam([*a,10.65],[*c,16.3],.24)
        for e in(.25,.5,.75):   # переплёт граней
            m0=a+(b-a)*e;h=1-abs(e-.5)*2;beam([*m0,10.7],[*(m0+(cc-m0)*h*.98 if e==.5 else (a if e<.5 else b)+(cc-(a if e<.5 else b))*.5),10.7+5.5*(h if e==.5 else .5)],.1)
        for e in(.25,.5,.75):beam([*(a+(cc-a)*e),10.7+5.5*e],[*(b+(cc-b)*e),10.7+5.5*e],.1)
gaps=p.difference(U([fp(f'p{i}').buffer(.1) for i in range(934,943)]));flat(gaps,9.42);boxes(gaps,9.4,4,7)
q=orient(fp('p944').difference(p.buffer(.3)));q=orient(max(pp(q),key=lambda s:s.area).simplify(.3));block(q,bt,.3,6,1,4.2,.6,w=.62,hi=.7);boxes(q,6,3,8)   # торговые ряды вокруг
q=orient(fp('p945').difference(p.buffer(.3)));q=orient(max(pp(q),key=lambda s:s.area).simplify(.3));block(q,bt,.2,3.4,1,3.4,.3,w=.6)
finish('r20040804','Зелёный базар',C,[*[f'p{i}' for i in range(934,943)],'p944','p945'])
# ==================== ЦУМ: каменный корпус 1960-х к проспекту Абылай хана и новая стеклянная часть к Арбату
A=At(4008.7,6742.3,5.87);C=A(0,0);bt=-2.6;V=37.2;um=8.;H=20.7
W_=(-48.4,-V,um,V);E_=(um,-V,48.4,V);S_=A.box(*W_)
for k in'swn':
    a,b=A.side(k,*W_);L=math.dist(a,b);m=round(L/5.2);s=L/m;Q=[]
    for j in range(m):c=(j+.5)*s;Q+=[box(c-1.95,.5,c+1.95,4.6),box(c-1.35,6.2,c+1.35,9.7),box(c-1.35,10.4,c+1.35,13.9),*[box(c+d-.55,16.2,c+d+.55,17.9) for d in(-1.25,1.25)]]
    wall(a,b,bt,H-1.6,Q,.55);f=Face(a,b,0,H)
    for j in range(m):c=(j+.5)*s;pan(a,b,box(c-1.75,5.9,c+1.75,14.3).difference(box(c-1.35,6.2,c+1.35,13.9)),0,.22);[f.box((c+d-.07)/L,(c+d+.07)/L,6.2,13.9,-.5,-.25) for d in(-.45,.45)];f.box((c-1.35)/L,(c+1.35)/L,9.7,10.4,-.02,.08)
    f.box(0,1,5,5.35,0,.3);f.box(0,1,15,15.35,0,.3);n=round(L/1.5);[f.box((j+.5)/n-.2/L,(j+.5)/n+.2/L,H-2.2,H-1.6,0,.75) for j in range(n)]
band(S_,H-1.6,H-1.2,.9);band(S_,H-1.2,H-.8,1.2);side(S_,H-1.6,H-.8);roof(S_,H-.8,.9,.5)
g=(um,-V,48.4,V);q=A.box(um,-V+2,46.4,V-2);side(q,bt,4.4);glass(q,.3,4.2,2.4,(3.2,),.14,.12,False)
for k in'sen':
    a,b=A.side(k,*g);L=math.dist(a,b);f=Face(a,b,4.2,17.6);f.pane();f.mull(2.,.12,0,.2);f.rows((8.6,13.),.35,0,.25)
    for t0,t1,z0,z1 in((.05,.45,5.4,15.8),(.62,.95,7.2,16.6)):[f.box(t0,t1,z,z+.22,.25,.75) for z in np.arange(z0,z1,.62)]   # ламели
    f.box(0,1,4.2,4.9,0,.6);f.box(0,1,16.9,17.9,0,.7)
    for j in range(round(L/7)+1):x=min(max(j/round(L/7),.4/L),1-.4/L);f.box(x-.35/L,x+.35/L,-1.5,4.2,-1.4,-.7)
flat(A.box(*g),4.2,False);roof(A.box(*g),17.6,.8,.4);side(A.box(um-.3,-V,um,V),17.6,H)
for u,v,wd,l,z,t in((-22,8,22,26,H-.8,4.2),(26,14,18,22,17.6,4),(24,-18,14,16,17.6,3.4)):r_=A.box(u-wd/2,v-l/2,u+wd/2,v+l/2);glass(r_,z,z+t,2.4,(),.14,.12);band(r_,z+t-.4,z+t,.5)
for k,(u,v) in enumerate(((-38,-22),(-8,-24),(36,-4),(12,28))):hvac(*A(u,v),3,8,2.2,A.a,H-.8 if u<um else 17.6)
a,b=A(-48.4,-24),A(-48.4,-V+1);a,b=A(-47.6,-V+14),A(-47.6,-V+2);pan(a,b,box(0,H+1,12,H+5),0,.35);[beam([*A(-46.2,-V+2+k*4,)[:2],H-.8],[*A(-47.5,-V+2+k*4)[:2],H+4],.14) for k in range(4)]   # щит вывески
finish('w112931261','ЦУМ',C)
# ==================== «Детский мир»: стеклянные фасады, глухая каменная вставка, щит на крыше
p=orient(fp('w50459838').simplify(.3));C=mid(p);A=At(*C,4.8);bt=-2.2;H=13.2;x=A.bounds(p);q=p.buffer(-.8,join_style=2)
side(p,bt,.5);side(q,.5,4.2);glass(q,.6,3.9,1.8,(2.9,),.12,.1,False);flat(p,.5)
for a,b in edges(p):
    L=math.dist(a,b);f=Face(a,b,4,H)
    if L<3:f.pane(m=AUTO);continue
    f.pane();f.box(0,1,3.9,4.7,0,.45);f.box(0,1,H-.9,H+.6,0,.4)
    s=.28 if L>30 else 0
    n=max(2,round(L*(1-s)/1.7));[f.box(s+(1-s)*k/n-.05/L,min(1,s+(1-s)*k/n+.07/L),4.7,H-.9,0,.18) for k in range(n)];[f.box(s,1,z,z+.14,0,.14) for z in(6.6,8.3,8.9,10.6)]
    if s:f.box(0,s,4.7,H-.9,0,.5);[f.box(0,s,z,z+.06,.5,.54) for z in(6.5,8.4,10.3)]
flat(p,4,False);roof(p,H,.7,.4);boxes(p,H,9,4)
for k in'sw':a,b=A.side(k,x[0],x[1],x[2],x[3]);L=math.dist(a,b);pan(a,b,box(L*.25,H+1,L*.75,H+3.2),-.6,-.3);[beam([*(np.array(a)+(np.array(b)-a)*t),H],[*(np.array(a)+(np.array(b)-a)*t),H+3],.14) for t in(.3,.5,.7)]
finish('w50459838','«Детский мир»',C)
