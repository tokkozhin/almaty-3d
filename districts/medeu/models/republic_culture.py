"""Центральный музей, телецентр, бывший Фонд Первого Президента, Национальная библиотека, театр Лермонтова, Академия наук.
Контуры — OSM, проверены по снимку Esri; ритм фасадов — по фотографиям, высоты мелких деталей — на глаз."""
import zonekit;zonekit.footprints('republic')
from districts.kits.republic import *
def corners(p):q=ccw(p.minimum_rotated_rectangle);k=min(range(4),key=lambda i:q[i][0]+q[i][1]);return q[k:]+q[:k]   # ЮЗ, ЮВ, СВ, СЗ
def near(q,r):return[min(r,key=lambda v:math.dist(v,a)) for a in q]
def frustum(q,d,z0,z1):   # шатровая крыша с плоским верхом
    r=near(q,ccw(orient(Polygon(q)).buffer(-d,join_style=2)));loft(q,r,z0,z1);flat(Polygon(r),z1);return r
# ==================== Центральный музей: аркады, восьмигранный синий купол и восемь башенок
P=solid(fp('p179'));C=mid(P);lo=low(C,P);H=12.4;p=orient(P.simplify(.4));glazing(p.buffer(-1.1,join_style=2),lo,H-.3)
for a,b in edges(p):
    L=math.dist(a,b);wall(a,b,lo,.8)
    if L<3:wall(a,b,.8,H);continue
    m=max(1,round(L/3.7));s=L/m;wall(a,b,.8,H,[arch((k+.5)*s,1.6,s*.6,8.4,.28) for k in range(m)],1.)
    f=Face(a,b,.8,H)
    for k in range(m+1):u=min(max(k/m,.3/L),1-.3/L);f.box(u-.26/L,u+.26/L,.8,H-1.6,0,.35)
    for k in range(m):u=(k+.5)/m;f.box(u-s*.3/L,u+s*.3/L,5.6,6.1,-1,-.6);f.box(u-.06/L,u+.06/L,1.6,9.4,-1,-.8)
belt(p,H-1.5,.45,.55);belt(p,H-.4,.6,.8);flat(p,H+.1)
t=[mid(fp('p%d'%k)) for k in(171,172,177,178)];frustum(t,5,H+.2,H+2.2)
for u,v in((4771,3772),(4762.,3846)):q=ccw(rect(u,v,14,13,-5));frustum(q,2.5,H+2.1,H+3.6)
O=ccw(orient(fp('w444574821')).buffer(0));x,y=mid(fp('w444574821'));sc=lambda k:[(x+(a-x)*k,y+(b-y)*k) for a,b in O]
side(Polygon(sc(1)),H,H+3.2);belt(Polygon(sc(1)),H+2.8,.5,.4);z=[(1,H+3.2),(.9,H+5.2),(.66,H+7.8),(.36,H+9.4)]
for (a,b),(c,d) in zip(z[:-1],z[1:]):
    loft(sc(a),sc(c),b,d);[beam([*sc(a)[i],b],[*sc(c)[i],d],.35) for i in range(len(O))]
side(Polygon(sc(.34)),H+9.2,H+11);glazed(Polygon(sc(.35)),H+9.3,H+11,1.4,1,.12,.12)
for i in range(len(O)):a,b=sc(.4)[i],sc(.4)[(i+1)%len(O)];T([[[*a,H+11],[*b,H+11],[x,y,H+14.4]]])
flat(Polygon(sc(.4)),H+11,False);finial(x,y,H+14.2,1.1)
for k in range(171,179):   # башенки
    a,b=mid(fp('p%d'%k));lathe(a,b,[(3.4,lo),(3.4,H+1.6),(3.75,H+1.7),(3.75,H+2.3),(3.2,H+2.35)],16,False);lathe(a,b,dome(3.3,4.4,H+2.3,.55,8),20);finial(a,b,H+6.5,.55)
    for j in range(8):g=2*math.pi*j/8+.2;beam([a+3.45*math.cos(g),b+3.45*math.sin(g),lo],[a+3.45*math.cos(g),b+3.45*math.sin(g),H+1.6],.45)
w=[(a,b) for a,b in edges(p) if Face(a,b,0,1).n[0]<-.9];a,b=min(w,key=lambda s:abs((s[0][1]+s[1][1])/2-3809));a,b=[A2(v) for v in(a,b)];n=Face(a,b,0,1).n;d=(b-a)/math.dist(a,b);c=(a+b)/2   # лестница запада
for k in range(6):q=[c-d*13,c+d*13,c+d*13+n*(3+k*1.1),c-d*13+n*(3+k*1.1)];e=orient(Polygon(q));z=.8-k*.45;side(e,z-1.8,z);flat(e,z)
done('p179','Центральный государственный музей',*C,also=['w444574821']+['p%d'%k for k in range(171,179)])
# ==================== телецентр: каменные «сталактиты» по верху и портал
p0,p1=fp('w1457184895'),fp('p656');M=orient(max(pp(U([p0,p1]).buffer(.3,join_style=2).buffer(-.3,join_style=2)),key=lambda q:q.area));M=solid(M);C=mid(M);H=18.;lo=low(C,M);B=solid(orient(M.buffer(-2.2,join_style=2).simplify(1.6)))
glazing(B.buffer(-.7,join_style=2),lo,H-3)
for a,b in edges(B):
    L=math.dist(a,b)
    if L<4:wall(a,b,lo,H-3);continue
    wall(a,b,lo,0);bays(a,b,0,H-4,4,2.6,[(.5,.12,.9,.6)]);wall(a,b,H-4,H-3)
side(M,12.6,H);belt(M.simplify(.8),H-.5,.6,.35);flat(M,H+.1);flat(M.difference(B),12.6,False)
v=ccw(M)   # остриё под каждым зубцом
for i in range(len(v)):
    a,b,c=A2(v[i-1]),A2(v[i]),A2(v[(i+1)%len(v)])
    d,e=b-a,c-b
    if d[0]*e[1]-d[1]*e[0]>.15 and max(math.dist(a,b),math.dist(b,c))<4:
        g=(a+c)/2;k=b+(g-b)*1.9;t=[*(b+(g-b)*.9),8.6];T([[[*b,12.6],[*a,12.6],t],[[*c,12.6],[*b,12.6],t],[[*k,12.6],[*c,12.6],t],[[*a,12.6],[*k,12.6],t]])
north=max(edges(B),key=lambda s:(s[0][1]+s[1][1])/2+(-99 if math.dist(*s)<20 else 0));f=Face(*north,lo,H);L=f.L
f.box(.5-7/L,.5+7/L,lo,11.5,0,3.4);f.box(.5-8/L,.5+8/L,10.6,12,0,4.2);f.box(.5-9/L,.5+9/L,lo,.3,0,8)
for k in range(8):u=.5+(k-3.5)*1.7/L;f.box(u-.1/L,u+.1/L,.3,10.4,3.4,3.8)
glazing(p1.buffer(-2.5,join_style=2),H,H+2.6);roof(p1.buffer(-2.5,join_style=2),H+2.6,.5,.4)
r=mid(p1);hvac(r[0]-10,r[1],3.5,7,1.8,-5,H+2.6);hvac(r[0]+10,r[1],3.5,7,1.8,-5,H+2.6)
done('w1457184895','Казахский телецентр',*C,also=['p656'])
# ==================== бывший Фонд Первого Президента: ступенчатый план, складчатые опоры, стеклянный купол
p=solid(fp('p657'));C=mid(p);lo=low(C,p);H=17.;inn=p.buffer(-2.6,join_style=2);glazed(inn,lo,H-3,2.1,3,.16,.3)
for a,b in edges(p):
    L=math.dist(a,b);f=Face(a,b,lo,H);n=max(1,round(L/4.6));f.box(0,1,H-3.4,H,-2.6,0);f.box(0,1,lo,.4,-2.6,.4);a,d,m=A2(a),f.d,f.n
    for k in range(n+1):   # опора-складка: острый клин наружу, расширяется кверху
        u=min(max(k*L/n,.8),L-.8);o=a+d*u;Q=lambda w,e,z:[[*(o-d*w-m*1.2),z],[*(o+m*e),z],[*(o+d*w-m*1.2),z]];b0,b1=Q(.45,-.2,lo),Q(1.5,.25,H-3.4)
        quad(b0[0],b0[1],b1[1],b1[0]);quad(b0[1],b0[2],b1[2],b1[1]);quad(b0[2],b0[0],b1[0],b1[2])
belt(p,H-3.4,.5,.3);belt(p,H-.5,.6,.5);roof(p,H,.7,.5)
c=fp('w1457521812');x,y=mid(c);lathe(x,y,[(15.2,H-.1),(15.2,H+1.8),(14.6,H+2),(12.4,H+2)],56,False);ball(x,y,H+2,12.4,6.2,48,24,5,10,.14);lathe(x,y,[(1.3,H+8),(1.3,H+8.8),(0,H+9.1)],16)
A=At(x,y,-5)
for u in(-9,9):
    for v in(-18.5,-27,-35.5):q=ccw(A.box(u-2.3,v-2.3,u+2.3,v+2.3));side(Polygon(q),H,H+.8);k=A(u,v);[T([[[*q[i],H+.8],[*q[(i+1)%4],H+.8],[*k,H+2.2]]]) for i in range(4)]
for u in(-19,19):hvac(*A(u,19),4,6,2,85,H)
s=corners(p);f=Face(*max([e for e in edges(p) if Face(*e,0,1).n[1]<-.9],key=lambda e:-e[0][1]),lo,H);[f.box(.3-k*.03,.7+k*.03,lo,.4-k*.18,0,3+k*.8) for k in range(3)]
done('p657','Фонд Первого Президента (бывший)',*C,also=['w1457521812'])
# ==================== Национальная библиотека: белые рёбра во всю высоту, два внутренних двора
p=orient(fp('p692').simplify(.3));C=mid(p);lo=low(C,p);H=15.
glazing(p.buffer(-1.4,join_style=2),lo,H-2)
for a,b in edges(p):
    L=math.dist(a,b);f=Face(a,b,lo,H)
    if L<6:wall(a,b,lo,H);continue
    f.box(0,1,H-3.2,H,-1.4,0);f.box(0,1,lo,.6,-1.4,0);f.rows([4.2,8.],.7,-1.4,-.5)
    m=max(1,round(L/2.7))
    for k in range(m+1):u=min(max(k/m,.25/L),1-.25/L);f.box(u-.22/L,u+.22/L,.6,H-3.2,-1.4,.35)
    f.mull(1.35,.16,0,.22,H-2.9)
belt(p,H-.4,.5,.3);roof(p,H,.8,.45);boxes(p,H,5,4)
a,b=max((e for e in edges(solid(p)) if math.dist(*e)>40),key=lambda e:e[0][1]+e[1][1]);f=Face(a,b,lo,H);L=f.L;f.box(.5-9/L,.5+9/L,4.4,5.2,0,5);f.box(.5-11/L,.5+11/L,lo,.3,0,8);[f.box(.5+u/L-.3/L,.5+u/L+.3/L,0,4.4,4,4.6) for u in(-8,-3,3,8)]
for i,h in(('r19950012',9),('p691',7)):
    q=fp(i);glazing(q.buffer(-.7,join_style=2),lo,h-.2)
    for a,b in edges(q):bays(a,b,lo,h,2,3.,[(.66,.3,.8,.5)],4)
    roof(q,h,.7,.4)
done('p692','Национальная библиотека',*C,also=['r19950012','p691'])
# ==================== театр Лермонтова: белые складчатые панели, стеклянный вестибюль, сценическая коробка
p=fp('w51267943');C=mid(p);lo=low(C,p);H=13.;q=corners(p);ground=p.buffer(-2.8,join_style=2);glazed(ground,lo,5,2.2,2,.16,.3);flat(p,4.6,False)
for a,b in edges(p):   # складки: вершины попеременно выступают
    f=Face(a,b,4.6,H);n=2*round(f.L/2.6);v=[f.at(k/n,0,.75 if k%2 else 0) for k in range(n+1)]
    for s,t in zip(v[:-1],v[1:]):quad([*s[:2],4.6],[*t[:2],4.6],[*t[:2],H-.8],[*s[:2],H-.8])
    for z,up in((H-.8,True),(4.6,False)):[T([[[*v[k][:2],z],[*v[k+1][:2],z],[*v[k+2][:2],z]][::1 if up else -1]]) for k in range(0,n-1,2)]
    m=round(f.L/7.5);[f.box(max(k/m-.35/f.L,0),min(k/m+.35/f.L,1),lo,4.7,-1.6,-.9) for k in range(m+1)]
belt(p,H-.8,.9,.9);flat(p,H+.1);ext(p.difference(p.buffer(-.5)),H,H+.7)
A=At(4230.7,4630,-5.2);s=A.box(-11,-11,11,11);side(s,H,21);roof(s,21,.8,.5);ribs(ccw(s),H,20.6,3.2,.3,.5);k=ccw(A.box(-2.4,-6,2.4,6));hip(k,21.1,1.8,.1);boxes(orient(p.difference(s.buffer(4))),H+.1,8,4)
a,b=q[0],q[1];f=Face(a,b,lo,H);f.box(.25,.75,3.9,4.7,0,4.5);f.box(.2,.8,lo,.3,-2.8,7);[f.box(u-.3/f.L,u+.3/f.L,.3,3.9,3.6,4.2) for u in(.28,.43,.57,.72)]
done('w51267943','Театр имени Лермонтова',*C)
# ==================== Академия наук: портал на север, крылья под вальмовыми крышами, южный вход с аркой
IDS=['r19894300']+['p%d'%k for k in range(397,405)];C=(4960.,4920.)
def classic(p,H,n,skip=2.5,z0=0.):   # рустованный низ, окна с наличниками, карниз
    lo=low(C,p);glazing(p.buffer(-.4,join_style=2),lo,H-.3)
    for a,b in edges(p):
        L=math.dist(a,b);wall(a,b,lo,z0);f=Face(a,b,lo,H)
        if L<skip:wall(a,b,z0,H);continue
        bays(a,b,z0,H-1.,n,3.5,[(.38,.26,.8,.35)]);wall(a,b,H-1.,H);fl=(H-1-z0)/n;f.box(0,1,z0+fl-.1,z0+fl+.25,0,.25)
    belt(p,H-.9,.4,.45);belt(p,H-.4,.5,.85)
g=U([fp(i) for i in IDS if i not in('r19894300','p397')]).buffer(.4,join_style=2).buffer(-.4,join_style=2)
for k in pp(g):classic(orient(k.simplify(.3)),14.,3);flat(k,14.1)
def bar_(a,b,w,h=3.6,z=14.1):   # крыша над крылом: ось a→b, ширина w
    a,b=A2(a),A2(b);d=(b-a)/math.dist(a,b);n=np.array([-d[1],d[0]])*w/2;hip([a-n,b-n,b+n,a+n],z,h,.7)
bar_((4903.5,4846),(4897.5,4908),18.2);bar_((4896,4917.4),(4891,4972),19.3);bar_((5034.3,4858),(5027.5,4920.2),18.4);bar_((5026.4,4929.6),(5020.8,4983.6),18.6)
bar_((4894,4861),(4953,4866.5),18,3.4);bar_((4982,4867),(5042,4872.6),18,3.4);bar_((4893,4952.5),(4943.6,4957.2),13,2.8);bar_((4970.8,4962),(5030,4967.4),13.2,2.8);bar_((4966.4,4880),(4957.8,4966),22.4,4.2)
p=fp('r19894300');classic(p,20.,4);hip(corners(p),20.6,3.8,.9);q=corners(p)   # портальный объём
f=Face(q[2],q[3],-2,24);L=f.L;d=2.6   # северная стена: глубокая арка, лоджия с колоннами, аттик
a=f.at(0,0,d);b=f.at(1,0,d);z=lambda u0,u1,z0,z1:box(L*u0,z0,L*u1,z1)
hs=[arch(L/2,.2,8.6,13.6,.18,12)]+[z(.5+(k-3)*.075-.028,.5+(k-3)*.075+.028,15.1,17.8) for k in range(7)]+[z(u-.045,u+.045,s,s+3.) for u in(.13,.87) for s in(2,7,11.4)]
wall(a[:2],b[:2],-2,19.4,hs,1.9);F2=Face(a[:2],b[:2],-2,19.4);e=orient(Polygon([a[:2],b[:2],q[3],q[2]]))
for s,t in(((q[2]),a[:2]),(b[:2],q[3])):wall(s,t,-2,19.4)
flat(e,19.4);F2.box(0,1,19.2,20.,-2.6,.8);F2.box(0,1,14.2,14.7,0,.5);F2.box(.24,.76,20,23.2,-2.6,.1);F2.box(.22,.78,23.1,23.8,-2.8,.5);[quad(F2.at(v,z0,o),F2.at(u,z0,o),F2.at(u,z1,o),F2.at(v,z1,o)) for u,v,z0,z1,o in((.24,.76,20,23.2,-2.6),(.22,.78,23.1,23.8,-2.8),(0,.24,20,20.9,-.6),(.76,1,20,20.9,-.6))];F2.box(0,.24,20,20.9,-.6,.0);F2.box(.76,1,20,20.9,-.6,0)
for k in range(8):u=.5+(k-3.5)*.075;F2.box(u-.012,u+.012,15,17.9,0,.35)
F2.box(.5-2.6/L,.5+2.6/L,-1,6.2,-1.9,-.7);F2.box(.5-3.1/L,.5+3.1/L,6.2,6.9,-1.9,-.4);F2.box(.5-1.2/L,.5+1.2/L,.2,4.6,-.75,-.6);pan(a[:2],b[:2],Point(L/2,10.4).buffer(1.2),-1.9,-1.6)
for u in(.13,.87):pan(a[:2],b[:2],Point(L*u,17.2).buffer(.9).difference(Point(L*u,17.2).buffer(.45)),0,.25)
[F2.box(.5-(7+k)/L,.5+(7+k)/L,-2,.2-k*.35,0,1.8+k*.7) for k in range(3)];m=F2.at(.5,0,-1.2);beam([*m[:2],23.8],[*m[:2],32],.18)
p=fp('p397').simplify(.3);classic(p,19.,4);roof(p,19.2,.9,.5);k=orient(p.minimum_rotated_rectangle.buffer(-6,join_style=2));side(k,19.2,20.4);v=ccw(k);hip(v,20.4,1.6,.1)   # южный корпус: световая кровля и арка входа
q=corners(p);f=Face(q[0],q[1],-1,19);L=f.L;pan(q[0],q[1],arch(L/2,-1,11,13.2,.3,12).difference(arch(L/2,-1,8.2,11.6,.3,12)),-1.5,.6);[f.box(.5+u/L-.1/L,.5+u/L+.1/L,-1,9.5,-1.5,-1.) for u in(-3,-1.5,0,1.5,3)]
done('r19894300','Академия наук',*C,also=IDS[1:])
