"""Дворец школьников.
Контуры — OSM, проверены по снимку Esri; ритм фасадов — по фотографиям, высоты мелких деталей — на глаз."""
import zonekit;zonekit.footprints('republic')
from districts.kits.republic import *
def of_(m,L):
    with made(m):[beam(a,b,.2) for a,b in L]
# ==================== Дворец школьников: золотой купол, круглый корпус, дуги с белыми барабанами, башня обсерватории
C=(5445.,4015.);X,Y=mid(fp('r15531439'))
def wing(p,H,n=3,step=4.2,att=2.4,seed=0,dep=.9,blank=2.6):   # дуговой корпус: вертикальные пилоны, утопленные окна, тяжёлый белый верх
    lo=low(C,p);p=orient(p.simplify(.25));glazing(p.buffer(-dep,join_style=2),lo,H-.4)
    for a,b in edges(p):
        L=math.dist(a,b);wall(a,b,H-att,H)
        if L<blank:wall(a,b,lo,H-att);continue
        wall(a,b,lo,0);bays(a,b,0,H-att,n,step,[(.72,.16,.86,dep)]);m=max(1,round(L/step));f=Face(a,b,0,H)
        for k in range(m+1):u=min(max(k/m,.35/L),1-.35/L);f.box(u-.32/L,u+.32/L,0,H-att,0,.6)
    belt(p,H-att,.4,.75);belt(p,H-.4,.5,.4);roof(p,H,.8,.45)
    if seed:boxes(p,H,seed,3)
main=fp('p334');wing(main,19,4,4.4,3,1,blank=9)
for k in range(319,334):
    i='p%d'%k
    if i not in FP or k==319:continue
    p=fp(i);x,y=mid(p);r=math.sqrt(p.area/math.pi);lathe(x,y,[(r,18.8),(r,21.4),(r*.86,22.),(0,22.5)],18,False)   # круглые фонари
r=fp('p319');side(r,low(C,r),21);flat(r,21)
wing(fp('p335'),17,3,4.4,2.6,2);wing(fp('p336'),16,2,5.,4.5,3);wing(fp('p343'),12,2,4.2,2.2);wing(fp('p340'),16,3,4.2,2.4)
for i,h in(('p341',12),('p318',14)):p=fp(i);side(p,low(C,p),h);roof(p,h,.7,.35)
p=fp('p317');side(p,low(C,p),23);roof(p,23,.8,.4);ribs(ccw(p),15,23,3.4,.5,.6)   # сценическая коробка театра
p=solid(fp('p344'));lo=low(C,p);glazing(p.buffer(-1,join_style=2),lo,11.4);ext(p,11.2,13,True);belt(p,12.4,.6,.35)
for a,b in edges(p.simplify(.4)):
    if math.dist(a,b)>2.2:Face(a,b,lo,11.2).mull(2.4,.5,-1,.35)
g=fp('p342');side(g,lo,16.5);flat(g,16.5)   # внешняя стена-лента вокруг зала
for a,b in edges(g.simplify(.3)):
    if math.dist(a,b)>2:Face(a,b,2,16.5).mull(1.7,.4,0,.55)
ring(X,Y,11.7,13.,12.9,15.2,48);lathe(X,Y,[(11.6,13),(11.6,17.5),(12.1,17.6),(12.1,18.3),(11.5,18.4)],48,False);[beam([X+11.9*math.cos(t),Y+11.9*math.sin(t),13],[X+11.9*math.cos(t),Y+11.9*math.sin(t),17.8],.45) for t in np.linspace(0,2*math.pi,33)[:-1]]
pr=[(a,18.4+z) for a,z in((11.5,0),(11.4,2.2),(10.9,4.6),(9.9,7.2),(8.4,9.5),(6.3,11.6),(3.8,13.1),(1.6,14.1),(0,14.5))]
with made(GOLD):lathe(X,Y,pr[:7],48)   # купол: золотая чешуя, макушка тёмная
with made(GRAPHITE):lathe(X,Y,pr[6:],48)
for k in range(24):
    t=2*math.pi*k/24;q=[[X+(a+.05)*math.cos(t),Y+(a+.05)*math.sin(t),z+.05] for a,z in pr[:-1]];of_(GOLD if k%2 else TIMBER,[(a,b) for a,b in zip(q[:7],q[1:7])])
finial(X,Y,32.6,1.)
p=fp('p315');x,y=mid(p);lo=low(C,p);side(p.buffer(.4),lo,31)   # башня обсерватории: ствол, площадка, купол
for k in range(8):t=2*math.pi*k/8;beam([x+3.5*math.cos(t),y+3.5*math.sin(t),lo],[x+3.5*math.cos(t),y+3.5*math.sin(t),32],.7)
lathe(x,y,[(3.4,30.5),(4.9,32),(4.9,33.2),(0,33.2)],32,False);ring(x,y,4.6,4.8,33.2,34.2,32);lathe(x,y,[(3.7,33.2),(3.7,35.6),(3.5,37),(2.7,38.6),(1.4,39.7),(0,40)],32);beam([x-.45,y-3.75,34.5],[x-.45,y-1.4,39.7],.35)
p=fp('p316');side(p,lo,27);flat(p,27)
P=(5410.,3996.)   # козырёк главного входа во внутренней дуге
ext(affinity.rotate(box(5400,3985,5420,3994),12,origin=P),4.6,5.4,True)
for u in(-8,-3,3,8):t=math.radians(12);ext(rect(P[0]+u*math.cos(t)+.8,P[1]-4+u*math.sin(t),.8,.8,12),-3,4.7)
done('r15531439','Дворец школьников',*C,also=['p%d'%k for k in range(315,345) if 'p%d'%k in FP])
