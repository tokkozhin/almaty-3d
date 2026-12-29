"""Гребень Кок-Тобе: Koktobe Hall, купола, автодром, тенты, спуск Fast Coaster, здание у подножия телебашни. Сама башня — в landmarks.py.
Трасса спуска в лесу видна на снимке только кусками, между ними проведена плавно; высоты оценены по фотографиям."""
import zonekit;zonekit.footprints('kok-tobe-hill')
from districts.kits.kok_tobe_hill import *
# ==================== Koktobe Hall: пологая двускатная кровля с выносом, стекло и ржавые перфорированные клинья, терраса в два яруса на запад
p=FP['w1379355543'][0];X=Ax(*np.mean(p[:4],0),math.degrees(math.atan2(p[0][1]-p[1][1],p[0][0]-p[1][0])));C=X.c;W,LN,LS=24.3,40.9,-37.;zr=lambda u:13.2-abs(u)*.095;Z0=.3
for s in(-1,1):
    e=s*(W+2.4);P=[X(0,LS-1,zr(0)),X(e,LS-1,zr(e)),X(e,LN+2.4,zr(e)),X(0,LN+2.4,zr(0))];plate(P if s>0 else P[::-1],.55)
for u0,u1,v in((-17,-1,21),(2,19,18),(-18,-1,-24),(2,20,-33)):   # гребни на кровле
    n=8
    for k in range(n):a,b=u0+(u1-u0)*k/n,u0+(u1-u0)*(k+1)/n;plate([X(a,v-.8,zr(a)+.4),X(b,v-.8,zr(b)+.4),X(b,v+.8,zr(b)+.4),X(a,v+.8,zr(a)+.4)],.5)
cor=[X(-W,LS),X(W,LS),X(W,LN),X(-W,LN)]   # юг, восток, север, запад
ext(Polygon(cor),-20,Z0)
S,Ea,No,We=[(cor[i],cor[(i+1)%4]) for i in range(4)]
def gl(f,top,step=1.65):   # витраж под скатом: верх top(доля)
    f=Face(*f,Z0,1.);f.za,f.zb=top(0),top(1);n=2
    a,b=f.a,f.b;L=f.L;Q=lambda t,z,o=0.:[*(a+f.d*L*t+f.n*o),z]
    for k in range(16):t,u=k/16,(k+1)/16;quad(Q(t,Z0),Q(u,Z0),Q(u,top(u)),Q(t,top(t)))
    m=round(L/step)
    for k in range(m+1):t=min(max(k/m,.06/L),1-.06/L);beam(Q(t,Z0,.1),Q(t,top(t),.1),.11,.2)
    for z in(3.1,5.8,8.4):beam(Q(0,z,.08),Q(1,z,.08),.1)
    return L
tE=lambda t:zr(W)-.5;tN=lambda t:zr(W*(1-2*t))-.5;LE=gl(Ea,tE);LNn=gl(No,tN);gl(S,tN)
def rust(f,quads_,top):   # клинья из кортена на относе, с рёбрами
    L=math.dist(*f)
    for a,b,c,d,z in quads_:   # верх a…b, низ c…d на высоте z
        g=Polygon([(c,z),(d,z),(b,top(b/L)-.05),(a,top(a/L)-.05)]);pan(*f,g,.55,.7)
        for u in np.arange(min(a,c)+.5,max(b,d),1.25):pan(*f,g.intersection(box(u-.05,0,u+.05,20)),.7,.82)
        for zz in np.arange(z+1.6,12,1.7):pan(*f,g.intersection(box(-1,zz-.04,99,zz+.04)),.7,.78)
rust(No,[(0,13.5,0,10.,Z0),(15,20.5,17.5,18.2,5.6),(21.5,26,21.,23.5,6.2),(27.5,33.5,30.5,32.,5.8),(35,40,34.6,37.,6.2),(42,48.6,46.5,48.6,Z0)],tN)
rust(Ea,[(LE-14,LE,LE-10,LE,Z0),(LE-24,LE-17,LE-20,LE-18.5,5.4),(LE-34,LE-27,LE-34,LE-30,5.8),(LE-46,LE-38,LE-42,LE-40,5.2),(LE-60,LE-50,LE-60,LE-54,Z0),(0,9,0,6,Z0)],tE)
t,e=text('KOKTOBE HALL',0,0,1.05,.24);
with made(SIGN_W):pan(*No,affinity.translate(t,.7,4.6),.82,1.1);pan(*Ea,affinity.translate(t,LE-e-.4,4.6),.82,1.1)
a,b=No;pan(a,b,box(19.5,Z0,29.5,4.6),0,.5);o=.0;f=Face(a,b,Z0,4.6)   # входной тамбур
ext(X.r(-5,LN,5,LN+3.2),Z0,4.2);[beam(X(u,LN+3.25,Z0),X(u,LN+3.25,4.2),.12) for u in np.arange(-5,5.1,1.25)];ext(X.r(-5.4,LN,5.4,LN+3.7),4.2,4.55,True)
for v in np.arange(LS+3,LN,6.2):   # подкосы выноса кровли
    for s in(-1,1):beam(X(s*W,v,8.6),X(s*(W+2.2),v,zr(W+2)-.5),.16)
for u in np.arange(-21,22,6):beam(X(u,LN,8.8),X(u,LN+2.2,zr(u)-.5),.16)
# западная сторона: глухой цоколь на склоне и терраса в два яруса
a,b=We;L=math.dist(a,b);gl(We,tE);TD=5.6
for z in(Z0,5.2):ext(X.r(-W-TD,-14,-W,LN),z-.45,z,True);rail([X(-W-.1,-14),X(-W-TD+.15,-14),X(-W-TD+.15,LN-.15),X(-W-.1,LN-.15)],z,1.1,1.6)
for v in np.arange(-13.6,LN,6.05):ext(X.rot(-W-TD+.6,v,.6,.6),-20,zr(W+2)-.5 if 0 else 9.9);beam(X(-W,v,9.7),X(-W-TD+.6,v,9.7),.4)
for v in np.arange(-13,LN-6,6.05):plate([X(-W-TD-1.6,v,4.),X(-W-TD+.9,v,4.6),X(-W-TD+.9,v+5.4,4.6),X(-W-TD-1.6,v+5.4,4.)],.12)
plate([X(-W-TD-.6,-14.5,9.95),X(-W+.1,-14.5,10.7),X(-W+.1,LN+2.4,10.7),X(-W-TD-.6,LN+2.4,9.95)],.35)
ext(X.r(-W-TD,-14,-W,LN),-20,Z0-.4)
for k in range(int(L/6)):pan(a,b,box(k*6+1,-14,k*6+1.5,Z0-.5),TD if k*6<54 else 0,(TD if k*6<54 else 0)+.35)
ext(X.r(-W,-43,W,LS),-20,6.8);ext(X.r(-W,-43,W,LS).difference(X.r(-W+.4,-42.6,W-.4,LS)),6.8,8.);[hvac(*X(u,-40),4.6,3.4,2.4,X.deg+90,6.8) for u in(-14,-8.5,-2,4,10,16,20.5)]
done('w1379355543','Koktobe Hall',*C)
# ==================== летний павильон у Koktobe Hall
q=[(6893.8,3171.4),(6906.8,3172.6),(6911.8,3137.2),(6898.8,3136.)];X=Ax(*np.mean(q,0),-81.9);C=X.c;H=4.4;o=X.r(-17.8,-6.4,17.8,6.4)
glazed(X.r(-16.5,-5.2,16.5,5.2),-3,H,2.2,2);side(o,H,H+.4);flat(o,H,False);[plate([X(-18,v0,H+z0),X(18,v0,H+z0),X(18,v1,H+z1),X(-18,v1,H+z1)],.2) for v0,v1,z0,z1 in((-6.6,0,.45,1.3),(0,6.6,1.3,.45))]
for u in(-18,18):T([[X(u,-6.4,H+.3),X(u,6.4,H+.3),X(u,0,H+1.2)],[X(u,6.4,H+.3),X(u,-6.4,H+.3),X(u,0,H+1.2)]])
for u in np.arange(-17,17.5,4.2):
    for v in(-6,6):ext(X.rot(u,v,.35,.35),-3,H)
d=X.r(-57,-6,-18,5.2);ext(d,-6,.35);rail([X(-18.5,5),X(-56.8,5),X(-56.8,-5.8)],.35,1.1,2.);d=X.r(18,-6.4,27,6.2);ext(d,-6,.3);rail([X(18.4,6),X(26.8,6),X(26.8,-6.2),X(18.4,-6.2)],.3,1.1,2.)
done('w1569484168','Летний павильон',*C)
# ==================== четыре купола с переходами и длинный корпус рядом
C=(6828.5,3421.4);DM=[(6821.8,3442.8,6.7,5.3),(6810.2,3426.,9.2,7.4),(6799.7,3410.4,4.1,3.6),(6822.4,3405.2,6.6,5.3)]
def dm(x,y,r,h):
    t=np.linspace(0,np.pi/2,11);pr=[(r,-2),(r,.5)]+[(r*math.cos(a),.5+(h-.5)*math.sin(a)) for a in t[1:]];pr[-1]=(0,h);lathe(x,y,pr,40)
    for k in range(16):e=k*np.pi/8+.1;path3([(x+(p+.03)*math.cos(e),y+(p+.03)*math.sin(e),z+.03) for p,z in pr[1:-1:2]],.09)
    rings(x,y,-1,r,.35,1.35,40);lathe(x,y,[(.7,h-.15),(.7,h+.25),(0,h+.45)],12)
for d in DM:dm(*d)
def tube(p,q,w,h):
    a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]));X=Ax(p[0],p[1],a);L=math.dist(p,q);Q=vault(X,0,L,-w/2,w/2,.8,h-.8,.12,10)
    for s in(-1,1):b=X.r(0,s*w/2-.06,L,s*w/2+.06);ext(b,-2,.85)
    [path3([X(u,v,z+.05) for v,z in Q],.1) for u in np.arange(1,L,1.5)]
tube(DM[1][:2],DM[0][:2],4.4,3.4);tube(DM[1][:2],DM[2][:2],3.2,3.);tube(DM[1][:2],DM[3][:2],4.4,3.4);tube(DM[3][:2],(6835.,3410.5),3.4,3.)
q=[(6834.4,3398.4),(6853.4,3400.6),(6848.3,3442.8),(6829.3,3440.6)];X=Ax(*np.mean(q,0),6.9);w,l=9.5,21.2   # западная половина под красной двускатной кровлей, восточная ниже
for a,b in edges(X.r(-w,-l,-.8,l)):L=math.dist(a,b);m=max(1,round(L/3.5));wall(a,b,-3,3.6,[box((k+.5)*L/m-1.1,.9,(k+.5)*L/m+1.1,2.8) for k in range(m)],.25)
for u0,u1,z0,z1 in((-w-.5,-w/2-.4,3.5,5.4),(-w/2-.4,-.3,5.4,3.5)):plate([X(u0,-l-.4,z0),X(u1,-l-.4,z1),X(u1,l+.4,z1),X(u0,l+.4,z0)],.18)
for v,s in((-l,1),(l,-1)):T([[X(-w,v,3.55),X(-.8,v,3.55),X(-w/2-.4,v,5.3)][::s]])
g=X.r(-.8,-l,w,l);side(g,-3,2.9)
for a,b in edges(g):
    if math.dist(a,b)>12:Face(a,b,.3,2.9).mull(2.6,.16,0,.14)
plate([X(-.8,-l-.3,4.),X(w+.5,-l-.3,3.),X(w+.5,l+.3,3.),X(-.8,l+.3,4.)],.18);[T([[X(-.8,v,2.9),X(w,v,2.9),X(-.8,v,3.9)][::s]]) for v,s in((-l,1),(l,-1))]
done('w184780980','Купола на Кок-Тобе',*C)
# ==================== автодром: открытая площадка под плоской кровлей
p=FP['w1379355554'][0];X=Ax(*np.mean(p[:4],0),84.6);C=X.c;l,w=18.1,7.1;ext(X.r(-l,-w,l,w),-3,.4);ext(X.r(-l,-w,l,w),4.2,4.75,True);hvac(*X(6,2),2.4,4,1.4,X.deg,4.75);r=X.r(-l+.8,-w+.8,l-.8,w-.8);ext(r.difference(r.buffer(-.3)),.4,1.)
for u in np.linspace(-l+.3,l-.3,8):
    for v in(-w+.3,w-.3):ext(X.rot(u,v,.35,.35),.3,4.2)
rng=np.random.default_rng(5)
for k in range(11):
    u,v=rng.uniform(-14,14),rng.uniform(-4.2,4.2);a=rng.uniform(0,180);ext(X.rot(u,v,2.1,1.3,a),.45,.85,True);ext(X.rot(u,v,1.2,.9,a),.85,1.15);beam(X(u,v,1.1),X(u,v,4.2),.05)
done('w1379355554','Автодром',*C)
# ==================== детская площадка: два белых тента и лазалки между ними
p=FP['w389500170'][0];X=Ax(*np.mean(p[:4],0),95.4);C=X.c;ext(X.r(-23.5,-7,23.5,7),-3,.2)
for u0,u1 in((-20.5,4.5),(17.,23.)):
    vault(X,u0,u1,-5.2,5.2,2.6,3.,.15,12)
    for u in np.linspace(u0+.2,u1-.2,max(2,round((u1-u0)/4))):
        for v in(-5.1,5.1):beam(X(u,v,0),X(u,v,2.7),.16)
for u,v in((8,-2.4),(8,1.4),(12.4,-2.4),(12.4,1.4)):[ext(X.rot(u+a,v+b,.14,.14),.2,3.6) for a in(-1,1) for b in(-1,1)];ext(X.rot(u,v,2.2,2.2),1.5,1.65,True);lathe(*X(u,v),[(1.7,3.5),(0,4.8)],4,False,math.radians(X.deg+45))
beam(X(8,1.4,2.),X(12.4,1.4,2.),1.);beam(X(7,-3,1.6),X(4.6,-5,.3),.8,.12);beam(X(13.4,2.4,1.6),X(15.8,4.6,.3),.8,.12)
done('w389500170','Детская площадка',*C)
# ==================== спуск Fast Coaster: две трубы на стойках, полукруглые дуги безопасности на виражах
h=lambda px,py:(6719.5+(px-500)*.18,3720+(500-py)*.18-3.2)
TR=[(790,752),(835,690),(935,560),(972,490),(930,440),(868,447),(885,395),(900,345),(850,262),(815,212),(765,197),(680,150),(600,95),(545,90),(470,72),(440,130),(480,230),(565,320),(520,385),(430,408),(300,416),(200,402),(140,372),(88,366),(60,410),(48,500),(40,600),(10,650),(-30,720),(-20,800),(35,850),(90,822),(190,738),(300,712),(450,692),(640,666),(750,664)]
K=np.array([h(*q) for q in TR]);n=len(K);V=[]
for i in range(n):
    a,b,c,d=K[i-1],K[i],K[(i+1)%n],K[(i+2)%n];m=max(2,round(math.dist(b,c)/2.6))
    for t in np.arange(m)/m:V.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
V=np.array(V);C=(6719.,3716.);z=LD.H(V[:,0],V[:,1])-gz(*C)+1.5;Zs=z.copy()
for _ in range(6):Zs=np.maximum((np.roll(Zs,1)+Zs*2+np.roll(Zs,-1))/4,z-.7)
D=np.roll(V,-1,0)-np.roll(V,1,0);D/=np.linalg.norm(D,axis=1)[:,None];Nn=np.c_[-D[:,1],D[:,0]];a,b=np.roll(D,2,0),np.roll(D,-2,0);cr=a[:,0]*b[:,1]-a[:,1]*b[:,0];bank=np.clip(cr*.9,-.55,.55);m=len(V)
R=[[np.r_[V[i]+Nn[i]*s*.42,Zs[i]-s*bank[i]*.42] for i in range(m)] for s in(-1,1)]
for r in R:
    for i in range(m):beam(r[i],r[(i+1)%m],.12)
for i in range(m):
    beam(R[0][i],R[1][i],.07)
    if i%3==0:g=gz(*V[i])-gz(*C);beam([*V[i],g-.8],[*V[i],Zs[i]-.05],.13)
    if abs(cr[i])>.3 and i%2==0:   # дуга-ограждение с внешней стороны
        s=-np.sign(cr[i]);q=[[*(V[i]+Nn[i]*s*(.45+1.1*math.sin(t))),Zs[i]+1.05-1.05*math.cos(t)] for t in np.linspace(.2,2.6,6)];path3(q,.07)
X=Ax(6770.7,3673.8,57.8);g=gz(*X.c)-gz(*C);ext(X.r(-7.5,-4.5,7.5,4.5),g-3,g+.35);[ext(X.rot(u,v,.25,.25),g,g+3.4) for u in(-5,0,5) for v in(-2.8,2.8)];vault(X,-6,6,-3.4,3.4,g+3.3,1.2,.15,8);rail([X(7.3,-4.3),X(7.3,4.3),X(-7.3,4.3)],g+.35)
done('kok-tobe-coaster','Fast Coaster',*C,also=['w1422659871'])
# ==================== здание у подножия телебашни: средний корпус с шатром к стволу, два крыла, входная галерея с востока
C=(6842.,3012.);main=box(6814.4,2998.,6869.2,3023.4).union(box(6819.1,2991.8,6864.6,3029.4));H=9.4
for a,b in edges(orient(main)):
    L=math.dist(a,b);m=max(1,round(L/3.4));wall(a,b,-6,H,[box((k+.5)*L/m-1.,z,(k+.5)*L/m+1.,z+2.3) for k in range(m) for z in(1.2,5.4)] if L>4 else [],.4)
    for k in range(m+1):
        if L>4:u=min(max(k/m,.3/L),1-.3/L);Face(a,b,-6,H).box(u-.3/L,u+.3/L,-6,H,0,.3)
belt(main,H-.3,.7,.8)
e=[(6813.6,2991.),(6870.,2991.),(6870.,3030.2),(6813.6,3030.2)];i=[(6842+s*11.5,3012+t*11.5) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))];
with made(TERRACOTTA):loft(e,i,H+.35,15.2)
flat(Polygon(e),H+.34,False)
ext(box(6830.3,3000.3,6853.7,3023.7).difference(Point(C).buffer(9.)),15.2,16.2,True)
for a,b in zip(e,i):beam([*a,H+.4],[*b,15.25],.45)
for y0,y1,s in((2976.6,2991.8,-1),(3029.4,3044.6,1)):
    g=orient(box(6819.1,y0,6864.6,y1))
    for a,b in edges(g):
        L=math.dist(a,b);m=max(1,round(L/3.2));f=a[1]==b[1] and abs(a[1]-(y0 if s<0 else y1))<.1;wall(a,b,-8,6.4,[box((k+.5)*L/m-1.1,1.,(k+.5)*L/m+1.1,z1) for k in range(m) for z1 in(4.6,)] if f or L>10 else [],.45)
        if f:Face(a,b,-8,6.4).mull(L/m,.5,0,.35)
    o,n=(y0-1.,y1+.2) if s<0 else(y1+1.,y0-.2);P=[(6818.2,o,6.5),(6865.5,o,6.5),(6865.5,n,9.2),(6818.2,n,9.2)];
    with made(TERRACOTTA):plate(P if s<0 else P[::-1],.35)
    for x in(6818.9,6864.8):q=[(x,min(o,n)+1,6.3),(x,max(o,n)-.2,6.3),(x,n+(.2 if s<0 else -.2),9.)];T([q,q[::-1]])
    for x in(6827.4,6856.4):ext(box(x-2,min(o,o-s*-1.2),x+2,max(o,o-s*-1.2)),-8,5.2);ext(box(x-2.4,min(o,o+s*1.8),x+2.4,max(o,o+s*1.8)),5.2,5.6,True)
g=orient(box(6869.2,3008.4,6902.2,3019.8));gg=gz(6890,3014)-gz(*C)
for a,b in edges(g):L=math.dist(a,b);m=max(1,round(L/4.1));wall(a,b,-6,6.6,[arch((k+.5)*L/m,gg+.3,2.6,4.6-gg*.4,0.,8) for k in range(m)],.5)
for v0,v1,z0,z1 in((3007.8,3014.1,6.6,8.6),(3014.1,3020.4,8.6,6.6)):plate([(6869,v0,z0),(6902.8,v0,z0),(6902.8,v1,z1),(6869,v1,z1)],.25)
T([[(6902.2,3008.4,6.6),(6902.2,3019.8,6.6),(6902.2,3014.1,8.5)]])
def dish(x,y,r,z,a):   # параболическая антенна на стойке
    t=math.radians(a);d=np.array([math.cos(t)*.72,math.sin(t)*.72,.69]);s=np.array([-math.sin(t),math.cos(t),0]);w=np.cross(d,s);O=np.array([x,y,z+r*.95]);q=lambda k,j:O+(s*math.cos(j*np.pi/12)+w*math.sin(j*np.pi/12))*r*k+d*r*.34*k*k
    beam([x,y,z-4],O,r*.22);beam(O,O+d*r*.85,.1)
    for k0,k1 in((0,.35),(.35,.7),(.7,1.)):
        for j in range(24):a0,b0,c0,e0=q(k0,j),q(k1,j),q(k1,j+1),q(k0,j+1);T([[a0,b0,c0],[a0,c0,b0]]);k0 and T([[a0,c0,e0],[a0,e0,c0]])
dish(6849,2984.8,2.9,8.2,200);dish(6841.5,2988,1.9,8.6,200);dish(6790.5,3042,4.2,gz(6790.5,3042)-gz(*C),215);dish(6834,3038,1.6,8.1,160)
done('p241','Здание телебашни',*C,also=['p242','p243','p244','mf981ac73e539'])
# ==================== круглая смотровая площадка на тропе здоровья: мощёный круг 24 м, кольцевая клумба, скамья вокруг середины (снимок Esri; высоты — оценка)
C=(6508.,3382.9);x,y=C;up=max(gz(x+12*math.cos(t),y+12*math.sin(t)) for t in np.arange(24)*np.pi/12)-gz(*C)
with made(CONCRETE):lathe(x,y,[(12.1,up-7),(12.1,up+.12),(0,up+.12)],64,False);lathe(x,y,[(7.4,up+.1),(7.4,up+.5),(7.1,up+.5)],48,False);lathe(x,y,[(5.,up+.5),(4.7,up+.5),(4.7,up+.12)],48,False)
with made(ACCENT):lathe(x,y,[(7.1,up+.42),(5.,up+.42)],48,False)   # земля и цветы
with made(TIMBER):lathe(x,y,[(4.75,up+.5),(4.75,up+.58),(4.1,up+.58),(4.1,up+.5)],48,False)
with made(LIGHT):lathe(x,y,[(4.12,up+.4),(4.12,up+.47)][::-1],48,False)
with made(METAL):rail([(x+11.8*math.cos(t),y+11.8*math.sin(t)) for t in np.linspace(math.radians(62),math.radians(382),44)],up+.12,1.1,1.5)
done('w1375242393','Смотровая площадка тропы здоровья',*C)
