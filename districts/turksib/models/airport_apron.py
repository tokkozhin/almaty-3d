"""Точные модели зоны «Аэропорт»: VIP-терминал, ангары, офисы Air Astana, самолёты на стоянках."""
import zonekit;zonekit.footprints('airport')
from districts.kits.airport import *
# ==================== VIP-терминал: два крыла, портал со стрельчатой аркой, полуротонда к перрону, башенка-фонарь
p0=fp('w1178246200');C=mid(p0);b=low(C,p0);F=Fr(C,-64.8);H=9.4
w=orient(F.box(-48.8,48.8,-11.2,9.4));side(w,b,.6);windows(w,.6,H-1.2,2,3.9,.42,.2,.8,.35);belt(w,.4,.35,.25);belt(w,4.6,.3,.15);belt(w,H-1.7,.6,.6);roof(w,H-1.2,.9,.4)
e=[F(-48,-10.4,H-.4),F(48,-10.4,H-.4),F(48,8.6,H-.4),F(-48,8.6,H-.4)];r0,r1=F(-40,-1,H+2.6),F(40,-1,H+2.6);quads((e[0],e[1],r1,r0),(e[2],e[3],r0,r1));T([[e[1],e[2],r1],[e[3],e[0],r0]])
q=orient(F.box(-8.5,8.5,-14.6,-6));Hp=13.4
for a,c in edges(q):
    L=math.dist(a,c);wall(a,c,b,Hp,[arch(8.5,.1,8.2,10.2,.35,12)] if L>15 and((a[0]+c[0])/2-C[0])*F.n[0]+((a[1]+c[1])/2-C[1])*F.n[1]<-12 else [],1.)
belt(q,Hp-1.1,.5,.4);belt(q,Hp-.5,.5,.7);roof(q,Hp,.7,.4);[beam(F(k*1.35,-13.7,.2),F(k*1.35,-13.7,9.6-abs(k)*1.5),.16) for k in(-2,-1,0,1,2)]
ro=orient(Polygon([F(*k) for k in arc3((-17,9.4),(0,17.),(17,9.4),20)]));glazing(ro.buffer(-1.6),b,H-1.2);ext(ro,H-1.6,H-.4,True);belt(ro,H-.6,.4,.4);[lathe(*k[:2],[(.55,b),(.42,1),(.38,H-2),(.6,H-1.6)],10) for k in ro.buffer(-.8).exterior.coords[2:-3:2]]
k=[tuple(q[:2]) for q in ro.buffer(.5,join_style=2).exterior.coords[:-1]];at=lambda q:((q[0]-F.C[0])*F.n[0]+(q[1]-F.C[1])*F.n[1],(q[0]-F.C[0])*F.d[0]+(q[1]-F.C[1])*F.d[1])
arc=sorted([q for q in k if at(q)[0]>9.2],key=lambda q:-at(q)[1]);arc=[F(17.6,0),*arc,F(-17.6,0)];T([[(*p,H+(2.4 if j==0 else 0)),(*q,H+(2.4 if j==len(arc)-2 else 0)),F(-1,0,H+4.6)] for j,(p,q) in enumerate(zip(arc,arc[1:]))])   # веер кровли от башни к карнизу
for s_ in(-1,1):quad(*((F(s_*8.5,-6.2,H-.4),F(s_*8.5,-1,H+2.),F(0,-1,Hp+.4),F(0,-6.2,Hp+.4))[::-s_]))
x,y=F(-1,0);ext(rect(x,y,6.4,6.4,25),H-1,16.);belt(rect(x,y,6.4,6.4,25),15.6,.5,.5);lathe(x,y,[(2.6,16.),(2.6,17.4),(2.9,17.4),(2.9,17.7),(1.7,17.7)],8,False);[ext(Point(x+2.2*math.cos(t),y+2.2*math.sin(t)).buffer(.26,quad_segs=2),17.7,20.8) for t in np.linspace(0,2*np.pi,9)[:-1]];lathe(x,y,[(0,20.8),(2.9,20.8),(2.9,21.3),(2.,21.6),(1.9,22.4),(1.1,23.8),(.35,24.6),(.2,27.),(0,27.4)],16)
done('w1178246200','VIP-терминал',*C)
# ==================== ангары и офисы
def hangar(id,name,H,rise=2.6,bays=2,door=1):
    p=orient(fp(id).simplify(.8));C=mid(p);b=low(C,p);c=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4];d=[c[1]-c[0],c[2]-c[1]];L=[np.hypot(*k) for k in d];k=int(L[1]>L[0]);a=math.degrees(math.atan2(d[k][1],d[k][0]));F=Fr(C,a);l,w=L[k]/2-.4,L[1-k]/2-.4;q=orient(F.box(-l,l,-w,w));side(q,b,H)
    for s,t in edges(q):
        f=Face(s,t,b,H);f.mull(5.,.3,0,.2);f.rows([H*.55],.3,0,.2);N=math.dist(s,t)
        if N>w*2.2:m=round(N/11);[f.box((j+.06)/m,(j+.94)/m,.2,H*.72,0,.35) for j in range(m) if j%2==0 or door]
    for j in range(bays):      # пологие своды поперёк длинной оси
        u0,u1=-l+2*l*j/bays,-l+2*l*(j+1)/bays;X=np.linspace(u0,u1,9);z=lambda u:H+rise*(1-((u-(u0+u1)/2)/((u1-u0)/2))**2)
        for s,t in zip(X[:-1],X[1:]):quad(F(s,-w,z(s)),F(t,-w,z(t)),F(t,w,z(t)),F(s,w,z(s)));T([[F(s,-w,H),F(t,-w,H),F(t,-w,z(t))],[F(s,-w,H),F(t,-w,z(t)),F(s,-w,z(s))],[F(t,w,H),F(s,w,H),F(s,w,z(s))],[F(t,w,H),F(s,w,z(s)),F(t,w,z(t))]])
    belt(q,H-.5,.6,.35);done(id,name,*C)
hangar('w1089613491','Авиаремонтный завод № 405',14.7);hangar('w238534758','Ангар',17.9,3.2,1)
for i,n,H,fl in(('w238534765','Air Astana, офис',17.7,5),('w769274507','Air Astana, второй офис',9.4,2)):
    p=orient(fp(i).simplify(.5));C=mid(p);b=low(C,p);side(p,b,.6);windows(p,.6,H-1,fl,3.2,.6,.24,.84,.35);belt(p,H-1.4,.7,.5);roof(p,H-1,1.,.4);lifts([p],H-1,2.2);done(i,n,*C)
# ==================== самолёты у терминалов и на перроне (положение по снимкам)
C=(9850.,16240.);zc=gz(*C)
def plane(x,y,a,L):
    z=gz(x,y)-zc;F=Fr((x,y),a);k=L/38.;r=1.95*k;h=z+3.6*k;P=lambda u,v,t:F(u*k,v*k,z+t*k);limb(P(19,0,3.3),P(17.6,0,3.45),.15*k,r*.62,12);limb(P(17.6,0,3.45),P(14.6,0,3.6),r*.62,r,12);limb(P(14.6,0,3.6),P(-9,0,3.6),r,r,12);limb(P(-9,0,3.6),P(-19,0,4.7),r,.35*k,12)
    def fin(q,z0,z1,z2):   # тонкое крыло: корень z0, законцовка z1
        q=[P(*c,t) for c,t in q];n=len(q);up=[(c[0],c[1],c[2]+.28*k) for c in q]
        if Polygon([c[:2] for c in q]).exterior.is_ccw is False:q,up=q[::-1],up[::-1]
        quad(*up);quad(*q[::-1]);[quad(q[i],q[(i+1)%n],up[(i+1)%n],up[i]) for i in range(n)]
    for s in(-1,1):
        fin([((5,s*1.5),2.6),((-3.2,s*1.5),2.6),((-6.2,s*17),3.9),((-4.3,s*17),3.9)],0,0,0);fin([((-14,s*.8),4.6),((-17.5,s*.8),4.6),((-19,s*6.4),5.2),((-17.6,s*6.4),5.2)],0,0,0);limb(P(4.4,s*5.8,1.7),P(.2,s*5.8,1.9),1.05*k,.75*k);lathe(*P(4.4,s*5.8,0)[:2],[(0,z+1.7*k),(0,z+1.71*k)],4)
        limb(P(-1.6,s*2.6,0),P(-1.6,s*2.6,2.8),.5*k,.3*k)
    limb(P(13.6,0,0),P(13.6,0,2.4),.35*k,.2*k);A=[P(-12,-.16,5.2),P(-17.6,-.16,5.2),P(-20.4,-.16,11.6),P(-18.2,-.16,11.6)];B=[P(-12,.16,5.2),P(-17.6,.16,5.2),P(-20.4,.16,11.6),P(-18.2,.16,11.6)];quad(*A[::-1]);quad(*B);[quad(A[i],A[(i+1)%4],B[(i+1)%4],B[i]) for i in range(4)]
for x,y,a,L in((9864,16399,205,38),(9908,16365,205,38),(9819,16192,205,36),(9842,16137,205,38),(9874.5,16082,205,38),(9808,16465,202,44),(9571.9,16582.7,114.4,45),(9586.2,16606.6,114.4,30.6),(9619.6,16607.9,114.4,45),(9600.5,16580.5,114.4,20)):plane(x,y,a,L)
done('apt-planes','Самолёты на перроне',*C)
