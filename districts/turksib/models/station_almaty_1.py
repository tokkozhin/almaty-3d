"""Точные модели зоны «Алматы-1»: вокзал после реконструкции 2026 года, MART и MART Village, армянская церковь."""
import zonekit;zonekit.footprints('almaty-1')
from districts.kits.almaty_1 import *
# ==================== вокзал: белые сужающиеся колонны под большой плитой, стекло, закруглённый павильон к перрону с деревянными рёбрами
p0=fp('w52889950');C=mid(p0);b=low(C,p0);F=Fr(C,-22.1);H=13.2;Wt=.45
body=F.box(-70,70,-13.5,16.5);glass(body,b,9.6,3.1,4.6,.15);slab=orient(shapely.union_all([F.box(-73.5,73.5,-19,17.5),Point(*F(-69,13)).buffer(8.4,quad_segs=6),Point(*F(69,13)).buffer(8.4,quad_segs=6)]));ext(slab,9.6,H,True);belt(slab,H-.5,.5,.5);roof(slab,H,.6,.5)
for a,q in edges(slab):
    L=math.dist(a,q)
    if L>20:f=Face(a,q,9.6,H);f.mull(1.5,.35,0,.22)
for k in range(17):      # колонны площади: широкие кверху
    u=-70+k*8.75;A,B=[[F(u-w,-15.6-d,z),F(u+w,-15.6-d,z),F(u+w,-15.6+d,z),F(u-w,-15.6+d,z)] for w,d,z in((.75,.8,b),(1.35,1.9,9.6))];[quad(A[i],A[(i+1)%4],B[(i+1)%4],B[i]) for i in range(4)]
for s in(-1,1):          # круглые лестничные башни по торцам
    x,y=F(s*69,13);lathe(x,y,[(6.2,b),(6.2,9.6)],24,False);[beam([x+6.3*math.cos(t),y+6.3*math.sin(t),b],[x+6.3*math.cos(t),y+6.3*math.sin(t),9.6],.22) for t in np.linspace(0,2*np.pi,17)[:-1]]
arc=[F(*q) for q in arc3((-30,16.5),(-2,31.),(27,16.5),26)];bay=orient(Polygon(arc));glass(bay,b,H-1.2,1.6,5.2,.2);out=orient(Polygon([F(*q) for q in arc3((-35,16.5),(-2,34.5),(32,16.5),40)]));flat(out,H-1.2,False);side(out,H-1.2,H-.5);flat(out,H-.5)
cc=np.array(F(-2,0))
for x,y in out.exterior.coords[1:-2]:    # деревянные рёбра карниза
    v=np.array([x,y])-cc;v/=np.hypot(*v);q=np.array([x,y]);beam([*(q-v*4.2),H-1.5],[*(q+v*.5),H-.1],.32,.5)
belt(bay,4.8,1.,.9)
for k in range(15):
    if k!=6:ext(F.box(-16+k*2.1,-14.6+k*2.1,-18.6,-18.3),H+.7,H+2.5,True)
q=F.box(37,51,24,58);side(q,b,6.8);z=6.8;e=[F(37,24,z),F(51,24,z),F(51,58,z),F(37,58,z)];r0,r1=F(44,24,z+2.6),F(44,58,z+2.6);quads((e[1],e[2],r1,r0),(e[3],e[0],r0,r1));T([[e[0],e[1],r0],[e[2],e[3],r1]])    # выход к переходу
for u,v in((-50,0),(-20,3),(10,-2),(40,2)):ext(F.box(u-1.6,u+1.6,v-1.6,v+1.6),H,H+1.1)
done('w52889950','Вокзал Алматы-1',*C)
# ==================== MART: длинный корпус и MART Village с клиновидным козырьком и двумя куполами
p=orient(fp('w53104052').simplify(.6));C=mid(p);panels(p,C,13.6,7,3,4.6,.55,3);vents(p,13.6,9,3,25);done('w53104052','ТРЦ MART',*C)
p=orient(fp('w772752024').simplify(.8));C=mid(p);b=panels(p,C,14.2,8,3.2,4.4,.4,5)
for x,y,r in((5090,15070),(5178,15078)) and((5051+27,15057+22,9.),(5165,15096,12.)):lathe(x,y,[(r,14.2),(r,15.6),(r*.92,16.4),(r*.6,18.2),(r*.25,19.1),(0,19.3)],28,False)
for x,y,w,l,a in((5120,15090,5,16,-70),(5140,15095,5,16,-70),(5150,15050,6,17,-20),(5168,15040,6,22,-15),(5165,15018,6,24,-15),(5102,15045,6,14,35),(5122,15030,6,14,35)):q=rect(x,y,w,l,a);q.within(p) and(ext(q,14.2,15.8),belt(q,15.6,.2,.15))
i=min(p.exterior.coords,key=lambda q:q[1]+abs(q[0]-5116)*.4);n=np.array([-.45,-.89]);t=np.array([.89,-.45]);o=np.array(i[:2])    # козырёк входа расширяется к площади
A=[o-t*9,o+t*9,o+t*14+n*17,o-t*14+n*17];z0,z1=(8.,8.,6.6,6.6),(9.2,9.2,10.4,10.4);bt=[(*q,z) for q,z in zip(A,z0)];tp=[(*q,z) for q,z in zip(A,z1)]
if Polygon(A).exterior.is_ccw is False:bt,tp=bt[::-1],tp[::-1]
quad(*tp);quad(*bt[::-1]);[quad(bt[k],bt[(k+1)%4],tp[(k+1)%4],tp[k]) for k in range(4)];[ext(Point(*(o+t*s+n*14)).buffer(.45,quad_segs=3),b,6.7) for s in(-9,9)]
vents(p,14.2,8,6,25);done('w772752024','ТРЦ MART Village',*C)
# ==================== армянская церковь: двускатная кровля, арочный портал, шатровая главка
p=orient(fp('w370333058').simplify(.3));C=mid(p);b=low(C,p);F=Fr(C,-21);side(p,b,3.6);belt(p,3.3,.3,.4);flat(p,3.6);h=orient(F.box(-11.6,12.6,-6.4,8.4));side(h,b,5.);e=[F(-12.2,-7,4.9),F(13.2,-7,4.9),F(13.2,9,4.9),F(-12.2,9,4.9)];r0,r1=F(-12.2,1,9.2),F(13.2,1,9.2);quads((e[0],e[1],r1,r0),(e[2],e[3],r0,r1));T([[e[1],e[2],r1],[e[3],e[0],r0]])
for a,q in edges(h):
    L=math.dist(a,q);m=max(1,round(L/3.6));wall(a,q,b,5.,[arch((k+.5)*L/m,1.2,1.2,2.8,0) for k in range(m)],.25)
x,y=F(-8,1);lathe(x,y,[(1.9,8.),(1.9,11.2),(2.3,11.2),(2.3,11.5),(0,15.2)],8,False);beam([x,y,15],[x,y,17],.16);beam([*F(-8,.4),16.3],[*F(-8,1.6),16.3],.16)
done('w370333058','Церковь Святого Карапета',*C)
