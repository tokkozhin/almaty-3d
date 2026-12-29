"""Точные модели зоны «Тимирязева и Розыбакиева»: выставочный центр «Атакент» — арки, гостиница, молл, павильоны."""
import zonekit;zonekit.footprints('timiryazev')
from districts.kits.timiryazev import *
# ==================== пять стрельчатых арок у входа: пары каменных пилонов и металлический свод
C=(1133.4,2602.8);F=Fr(C,5.);b=min(gz(*F(u,0)) for u in(-24,0,24))-gz(*C)-1
def og(w,h0,h):   # стрельчатый контур: полуширина w, пята h0, вершина h
    A=[(-w,h0)];n=9
    for k in range(1,n):t=k/n;A.append((-w*math.cos(t*math.pi/2)**.85,h0+(h-h0)*math.sin(t*math.pi/2)**.9))
    A.append((0,h));return A+[(-x,z) for x,z in A[-2::-1]]
for k in range(-2,3):
    u=k*9.7;o=og(4.1,9.,17.2);i=og(3.1,8.9,15.6);g=Polygon([(u+x,z) for x,z in o]+[(u+x,z) for x,z in i[::-1]]).buffer(0);slabz(g,F,-2.,2.)
    for s in(-1,1):
        for v in(-1.5,1.5):ext(F.box(u+s*3.6-.75,u+s*3.6+.75,v-.7,v+.7),b,9.);ext(F.box(u+s*3.6-.5,u+s*3.6+.5,v-.95,v+.95),b,8.4)
        belt(F.box(u+s*3.6-.8,u+s*3.6+.8,-2.2,2.2),8.7,.4,.15)
done('atakent-arches','Арки «Атакента»',*C,also=['w1239601596'])
# ==================== Atakent Park Hotel
A=orient(fp('r8810350').simplify(.5));B=orient(fp('r8810352').difference(A.buffer(.3)).buffer(-.2));B=orient(max(pp(B),key=lambda g:g.area).simplify(.5));C=mid(A.union(B));tl=26.
for p,h,n in((A,26.,8),(B,18.4,5)):b=low(C,p);side(p,b,.7);windows(p,.7,4.6,1,4.2,.66,.1,.84,.4);windows(p,4.6,h-1.2,n-1,3.4,.46,.2,.8,.35);belt(p,4.3,.6,.5);belt(p,h-1.6,.6,.7);roof(p,h-1.2,1.1,.4);lifts([p],h-1.2,2.6)
done('r8810350','Atakent Park Hotel',*C,also=['r8810352'])
# ==================== «Атакент Молл»: панели с крупным рисунком, входная башня на углу
p=orient(fp('w51354338').simplify(.7));C=mid(p);b=panels(p,C,13.7,6,3.2,4.4,.35,4);F=Fr(C,5.);q=F.box(76,88,-46,-30);ext(q,b,17.);belt(q,16.2,.8,.4)
for a,c in edges(p):          # лепестки перфорированных панелей
    L=math.dist(a,c)
    if L<30:continue
    f=Face(a,c,b,13.7);m=round(L/13);W=lambda u,z,o=.3:f.at(u/L,z,o)
    for k in range(m):
        s=(k+.5)*L/m;t=np.linspace(0,1,9);l=[(s-6+12*x,5.+7.4*x) for x in t];h=[(s-6+12*x-2.6*math.sin(math.pi*x),5.+7.4*x+1.2*math.sin(math.pi*x)) for x in t]
        for x in range(8):
            if min(l[x][0],h[x][0])>.2 and max(l[x+1][0],h[x+1][0])<L-.2:quad(W(*l[x]),W(*l[x+1]),W(*h[x+1]),W(*h[x]))
vents(p,13.7,10,5,5);done('w51354338','«Атакент Молл»',*C)
# ==================== выставочные павильоны
def expo(i,n,H,seed):p=orient(fp(i).simplify(.8));C=mid(p);panels(p,C,H,6.5,2.6,4.,.45,seed);vents(p,H,7,seed,5);return p,C
p,C=expo('w208913528','Technodom',10.6,7);F=Fr(C,5.);[ext(F.box(u-1.4,u+1.4,v-5,v+5),10.6,11.8) for u in range(-60,70,22) for v in(-34,-4,26)];done('w208913528','Выставочный павильон, Technodom',*C)
p,C=expo('w110555531','Павильон 11',12.,11);done('w110555531','«Атакент», павильон 11',*C)
p=orient(fp('r21844400').simplify(.8));C=mid(p);panels(p,C,12.,6.5,2.6,4.,.4,13);F=Fr(C,5.)
for u0,u1,v0,v1 in((-48,-1,-41,20),(1,78,-58,-39),(-16,36,37,58),(-66,-30,16,44)):   # пологие двускатные кровли корпусов
    along_u=u1-u0>v1-v0;q=orient(F.box(u0,u1,v0,v1));e=[F(u0,v0,12.3),F(u1,v0,12.3),F(u1,v1,12.3),F(u0,v1,12.3)];mu,mv=(u0+u1)/2,(v0+v1)/2;side(q,12.,12.3)
    if along_u:r0,r1=F(u0,mv,15.),F(u1,mv,15.);quads((e[0],e[1],r1,r0),(e[2],e[3],r0,r1));T([[e[1],e[2],r1],[e[3],e[0],r0]])
    else:r0,r1=F(mu,v0,15.),F(mu,v1,15.);quads((e[1],e[2],r1,r0),(e[3],e[0],r0,r1));T([[e[0],e[1],r0],[e[2],e[3],r1]])
done('r21844400','«Атакент-Экспо», главные павильоны',*C)
