"""Торговые центры, деловые здания и крупные жилые комплексы зоны «Алматы-2»."""
import zonekit;zonekit.footprints('almaty-2')
from districts.kits.almaty_2 import *
# ==================== MEGA Park: ступенчатый корпус, башенки входов, линза кровли, стеклянный овал у площади
p=orient(fp('w247006982').simplify(.6));C=mid(p);E=affinity.rotate(affinity.scale(Point(3050.,6946.).buffer(1,quad_segs=16),57,26.5),6,origin=(3050,6946));el=orient(E)
B=orient(shapely.union_all([p,el.intersection(p.convex_hull),Fr(C,4.8).box(-40,76,-38,38)]).buffer(.6,join_style=2).buffer(-.6,join_style=2));B=orient(Polygon(B.exterior));b=low(C,B);H=11.;F=Fr(C,4.8)
side(B,b,H);roof(B,H,1.1,.5)
for a,q in edges(B):
    L=math.dist(a,q)
    if L<9:continue
    f=Face(a,q,b,H);f.rows(np.arange(1.8,H-1,1.8),.12,0,.08)
    for z in(3.,6.9):f.box(.08,.92,z,z+1.6,0,.22)
    m=round(L/4);[f.box(k/m-.05/L,k/m+.05/L,b,H,0,.1) for k in range(1,m)]
up=orient(max(pp(B.buffer(-11,join_style=2)),key=lambda g:g.area));side(up,H,16.4);belt(up,15.7,.7,.4);roof(up,16.4,.6,.5)
for a,q in edges(up):
    L=math.dist(a,q)
    if L>14:f=Face(a,q,H,16.4);f.mull(6,.5,0,.35)
ed=p.exterior
for x,y in((-41.5,-74),(-5,-73.5),(45.9,-68),(88,-64),(-7.2,76),(33,80),(75,84)):o=(C[0]+x,C[1]+y);t=rect(*o,10,9,5);ext(t,b,H+5.);belt(t,H+4.4,.6,.5)
R=orient(el);zt=19.4;side(R,16.4,zt);belt(R,zt-.5,.8,1.);n=len(R.exterior.coords)-1;pts=np.array(R.exterior.coords)[:-1,:2];o=np.array([3050.,6946.])
for i in range(n):
    j=(i+1)%n
    for k in range(5):
        s0,s1=1-k/5,1-(k+1)/5;h=lambda s:zt+.3+3.*(1-s*s);P=lambda q,s:[*(o+(q-o)*s),h(s)]
        quad(P(pts[i],s0),P(pts[j],s0),P(pts[j],s1),P(pts[i],s1)) if s1>0 else T([[P(pts[i],s0),P(pts[j],s0),[*o,h(0)]]])
G=Fr((3050,6946),6);ext(G.box(-46,46,-1.6,1.6),zt+.6,zt+3.7);[beam(G(x,-1.6,zt+3.75),G(x,1.6,zt+3.75),.14) for x in range(-44,46,4)]
dr=orient(el.intersection(G.box(36,80,-40,40)).buffer(.6));glass(dr,b,zt-.4,2.4,3.4,.22);belt(dr,zt-1.6,1.6,1.2);belt(dr,5.,.7,3.4)
A=[F(88+4*math.sin((k/12)*math.pi)+k*0,-42+k*7.) for k in range(13)]
for k in range(12):   # стеклянный навес вдоль площади
    q0,q1=A[k],A[k+1];i0,i1=(q0[0]-9,q0[1]+.8),(q1[0]-9,q1[1]+.8);quad([*i0,6.4],[*q0,5.4],[*q1,5.4],[*i1,6.4]);quad([*i1,6.3],[*q1,5.3],[*q0,5.3],[*i0,6.3]);beam([*i0,6.45],[*q0,5.45],.18);beam([*q0,5.4],[*q1,5.4],.22);ext(Point(q0[0]-1,q0[1]).buffer(.2,quad_segs=2),b,5.4)
for u,v in((-60,-20),(-60,0),(-60,20),(-20,-48),(10,-50),(40,-48),(-15,50),(25,52),(50,54)):hvac(*F(u,v),3,7,2.2,5,16.4)
inside=[i for i in FP if i!='w247006982' and Polygon(FP[i][0]).buffer(0).intersection(B).area>.6*Polygon(FP[i][0]).buffer(0).area]
done('w247006982','MEGA Park',*C,also=inside+['w1522239857'])
# ==================== ЖК «Арбат»: каре с двумя стеклянными барабанами на северных углах
p=orient(fp('w50655486').simplify(.5));C=mid(p);b=low(C,p);H=41.;side(p,b,.6);grid(p,.6,8.,2,4.4,.6,.12,.5);grid(p,8.,H-1.2,11,3.3,.8,.4,.4,0,3);belt(p,7.6,.6,.8);belt(p,H-8.,.45,.5);belt(p,H-1.6,.7,.8);roof(p,H-1.2,1.3,.4)
F=Fr(C,5.4)
for q in((-61.5,30.2),(54.1,41.6)):
    q=np.array(q);w=np.array([0 if q[0]>0 else 0,-1.]);k=q+(np.array([5.5,-5.]) if q[0]<0 else np.array([-5.,-5.6]));o=(C[0]+k[0],C[1]+k[1]);D=orient(Point(*o).buffer(8.4,quad_segs=7));glass(D,b,H+2.,2.,3.05,.18);roof(D,H+2.,.8,.4)
    for z in(7.8,H-8,H+1.4):belt(D,z,.6,.5)
    lathe(*o,[(6.6,H+5.4),(7.4,H+5.4),(7.4,H+6.),(6.6,H+6.),(6.6,H+5.4)],28,False);[beam([o[0]+7*math.cos(t),o[1]+7*math.sin(t),H+2],[o[0]+7*math.cos(t),o[1]+7*math.sin(t),H+5.4],.32) for t in np.linspace(0,2*np.pi,21)[:-1]]
for u,v in((-46,-30),(-46,-5),(-46,15),(-20,16),(5,18),(28,20),(47,20),(47,0),(47,-25),(43,-42)):r=rect(*F(u,v),6,4.4,5);r.within(p) and(ext(r,H-1.2,H+2.2),belt(r,H+2.,.3,.3))
done('w50655486','ЖК «Арбат»',*C)
# ==================== Abylai Khan Plaza: деревянная рама-карниз, ленты окон, скруглённый угол в ламелях
p=orient(fp('w378695072').simplify(.35));C=mid(p);b=low(C,p);H=33.5;L_=lambda x,y:(C[0]+x,C[1]+y);co=Polygon([L_(*q) for q in((37.6,-5.8),(33,-17.3),(27.6,-22),(21.3,-25.2),(18,-14),(28,-4))]).buffer(1.2,quad_segs=4)
ribbon(p,H-2.,8,3.2,0,4.6,.62,.6,.12,0.,b);belt(p,4.3,.5,.4);F=Fr(C,5.5)
f=[F.box(-66,20,-28.6,-18.),F.box(27.,40.6,-8.5,50.)]
for q in f:ext(q,H-1.,H+.4,True)
for a,q,m in((L_(-62.6,-33.6),L_(20.6,-25.6),12),(L_(37.9,-5.),L_(33.,52.4),8)):          # тонкие стойки рамы и солнцезащита по этажам
    g=Face(a,q,b,H);[g.box(max(0,k/m-.003),min(1,k/m+.003),b,H-1,.6,2.2) for k in range(m+1)];[g.box(0,1,z,z+.12,.1,1.5) for z in np.arange(8.2,H-3,3.36)]
co=orient(co);slats(co,5.2,H-1.4,.95,.2,.9);glass(co,4.6,H-1.2,2.4,3.4,.15);belt(co,4.4,.9,1.);roof(co,H-1.2,1.6,.4)
for t in co.exterior.coords[::4]:ext(Point(*t[:2]).buffer(.45,quad_segs=3),b,4.6)
for u,v in((-50,-20),(-35,-18),(-15,-16),(0,-14),(20,5),(20,20),(18,35)):hvac(*F(u,v),3,6,2.2,5,H-1.4)
done('w378695072','Abylai Khan Plaza',*C)
# ==================== ТД «Жибек Жолы»: стеклянные пластины с цветными панелями на подиуме
ids=['w635099024','p145','p146','p147'];U=shapely.union_all([fp(i) for i in ids]);C=mid(U);pod=orient(fp('p147').simplify(.5));b=low(C,pod);Z=16.6;side(pod,b,Z);roof(pod,Z,1.1,.4);r=np.random.default_rng(7)
for a,q in edges(pod):
    L=math.dist(a,q)
    if L<8:continue
    f=Face(a,q,b,Z);f.box(0,1,4.4,5.,0,.5);m=max(2,round(L/6))
    for k in range(m):
        f.box((k+.1)/m,(k+.9)/m,.1,4.1,-.1,.1)
        if L>60 and .38<(k+.5)/m<.62:[f.box((k+j/3)/m-.1/L,(k+j/3)/m+.1/L,5,Z,0,.3) for j in range(3)];continue
        for j in range(4):r.random()<.45 and f.box((k+.05)/m,(k+.95)/m,5.2+j*2.8,7.8+j*2.8,0,.16)
twr=[orient(fp('w635099024').simplify(.5)),orient(shapely.union_all([fp(i).buffer(.3,join_style=2) for i in('p145','p146')]).buffer(-.3,join_style=2).simplify(.5))]
for t in twr:
    for g in pp(t):
        g=orient(g);h=38.;glazing(g,b,h,GLASS);roof(g,h,1.1,.4);belt(g,h-.8,.8,.25)
        for a,q in edges(g):
            L=math.dist(a,q)
            if L<4:continue
            f=Face(a,q,0,h);m=round(L/2.6);f.mull(2.6,.12,0,.18);f.rows(np.arange(3.4,h-1,3.45),.3,0,.18)
            for k in range(m):
                for j in range(10):r.random()<.13 and f.box((k+.12)/m,(k+.55)/m,3.8+j*3.45,6.8+j*3.45,0,.24)
        c=g.representative_point();ext(rect(c.x,c.y,8,6,5),h,h+3);hvac(c.x,c.y-9,2.4,5,2,5,h)
done('w635099024','ТД «Жибек Жолы»',*C,also=ids[1:])
# ==================== университеты и офисы на Толе би
def slab(id,name,H,n,bay,blank,sill=.4,base=4.4):
    p=orient(fp(id).simplify(.6));C=mid(p);b=low(C,p);t=H-1.;side(p,b,.7);grid(p,.7,base,1,4,.7,.15,.4);grid(p,base,t,n-1,bay,.6,sill,.45,blank);belt(p,base-.3,.5,.5);belt(p,t-.4,.6,.5);roof(p,t,1.1,.4);return p,C,b,t
p,C,b,t=slab('w50878491','АТУ',40.,12,3.1,22);F=Fr(C,15);ext(F.box(-9,9,-13,-8),3.9,4.6,True);[ext(rect(*F(u,-12.3),.5,.5,15),b,3.9) for u in(-8,-3,3,8)]
[ext(F.box(-20+k*2,-18.9+k*2,-8.6,-8.4),t+1.5,t+3.,True) for k in range(20)];lifts([rect(*F(-18,0),9,9),rect(*F(18,0),9,9)],t);done('w50878491','Алматинский технологический университет',*C)
p,C,b,t=slab('w50876652','АГТУ',32.7,10,3.1,14);lifts([rect(*C,9,9)],t);done('w50876652','АГТУ, Толе би, 109',*C)
p,C,b,t=slab('w241035747','Далич',32.7,10,3.4,6,.35,5.);[hvac(C[0]+x,C[1]+y,2.4,5,2,5,t) for x,y in((-46,-12),(-10,-3),(5,-1),(28,8),(28,-4))];done('w241035747','Бизнес-центр «Далич»',*C)
