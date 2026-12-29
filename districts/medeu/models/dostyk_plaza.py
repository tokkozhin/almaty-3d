"""Dostyk Plaza: песочные и серые панели, цветной витраж под золотой волной, стеклянный куб входа, павильон-конус, крыло вдоль Достыка.
Контуры — OSM, крыша — снимок Esri, фасады — панорамы Яндекса 2024 (dostyk_plaza.sources.json); вывески — упрощённо."""
import zonekit;zonekit.footprints((5090,3400,5430,3630))
from districts.kits.republic import *
from districts.kits.bays import facade,curtainbay
from zone_signs import sign,on as on_
C=(5230.,3540.);IDS=['r10060166','r10060167']+['p%d'%k for k in range(900,910)];H=14.
class Path:
    """стена вдоль ломаной: точка (u, z) развёртки → место на фасаде; u растёт слева направо, если смотреть снаружи"""
    def __init__(s,c):s.c=np.array(c,float);d=np.diff(s.c,axis=0);s.l=np.hypot(*d.T);s.d=d/s.l[:,None];s.n=np.c_[s.d[:,1],-s.d[:,0]];s.s=np.r_[0,np.cumsum(s.l)];s.L=s.s[-1]
    def u(s,x,y):return LineString(s.c).project(Point(x,y))
    def at(s,u,z,o=0.):k=min(max(int(np.searchsorted(s.s,u,side='right'))-1,0),len(s.l)-1);p=s.c[k]+s.d[k]*(u-s.s[k])+s.n[k]*o;return[p[0],p[1],z]
    def paint(s,g,m,o=0.):   # фигура развёртки из материала m
        with made(m):
            for k in range(len(s.l)):
                for q in pp(g.intersection(box(s.s[k],-20,s.s[k+1],60))):a=cut(q);T(np.array([[[*(s.c[k]+s.d[k]*(u-s.s[k])+s.n[k]*o),z] for u,z in t] for t in a]))
    def band(s,U,Z,h,o,m):   # выпуклая полоса по кривой (U, Z): лицо, верх и низ
        with made(m):
            for a,b,z0,z1 in zip(U[:-1],U[1:],Z[:-1],Z[1:]):
                q=lambda u,z,e:s.at(u,z,e);quad(q(a,z0,o),q(b,z1,o),q(b,z1+h,o),q(a,z0+h,o));quad(q(a,z0+h,o),q(b,z1+h,o),q(b,z1+h,0),q(a,z0+h,0));quad(q(b,z1,o),q(a,z0,o),q(a,z0,0),q(b,z1,0))
step=lambda t:t*t*(3-2*t)
def curve(u0,z0,u1,z1,n=22):t=np.linspace(0,1,n);return u0+(u1-u0)*t,z0+(z1-z0)*step(t)
# ==================== корпус: развёртка от куба по улице Жолдасбекова на запад, вокруг закругления и обратно с юга
body=max(pp(U([solid(fp(i)) for i in('r10060166','p902','p908','p904')]).buffer(.5,join_style=2).buffer(-.5,join_style=2)),key=lambda q:q.area);body=orient(body.simplify(.12));lo=low(C,body)
c=np.array(body.exterior.coords)[:-1];k=int(np.argmin(np.hypot(*(c-(5323.6,3577.2)).T)));c=np.roll(c,-k,0);W=Path(np.r_[c,c[:1]]);flat(body,H)
full=box(0,lo,W.L,H);u=W.u;Uc=u(5286.6,3601.5);ug0,ug1=u(5240.,3600.1),u(5203.,3597.3);s0,s1=u(5181.,3595.6),u(5147.,3594.9);we=u(5125.,3516.5);sw=u(5167.,3458.9);sg0,sg1=u(5214.,3471.),u(5243.,3478.8);se=u(5323.6,3500.1)
top=curve(ug0,11.2,ug1,4.3);gold=Polygon([(Uc,.2),(Uc,11.2),*zip(*top),(ug1,.2)])                      # песочное поле с марками
wave=curve(s0,3.2,s1,12.6);glassy=Polygon([(s0,.6),*zip(*wave),(we,12.6),(we,.6)])                     # витраж под волной
sg=curve(sg0,4.3,sg1,H);sand=Polygon([(we,4.3),(we,H),(sg1,H),*list(zip(*sg))[::-1]])                  # юго-западный угол
yard=box(se,lo,W.L,H)
red=U([box(ug1,lo,s0+4,4.3),box(sw,2.4,se,4.3),box(we,2.4,sw,4.3)]).difference(glassy);cream=box(we,lo,se,2.4)
grey=full.difference(U([gold,glassy,sand,red,cream,yard,box(0,lo,Uc,H)]))
W.paint(gold,GOLD);W.paint(sand,GOLD);W.paint(red,TERRACOTTA);W.paint(cream,TRAVERTINE);W.paint(grey,AUTO)
W.paint(box(0,lo,Uc,H),TRAVERTINE);W.paint(yard,GOLD);W.paint(yard.buffer(0).intersection(box(se,.4,W.L-3,4.2)),SHOP,.06)
r=np.random.default_rng(7);seam=[box(0,z,W.L,z+.07) for z in np.arange(1.3,H,1.25)]
W.paint(U(seam).intersection(U([grey,red])),STONE,.03);W.paint(U([box(x,lo,x+.06,H) for x in np.arange(0,W.L,1.6)]).intersection(U([gold,sand])),TIMBER,.03)
W.paint(U([box(x,z+.07,x+w,z+1.25) for x,z,w in zip(r.uniform(0,W.L,170),1.3+1.25*r.integers(3,10,170),r.uniform(3,11,170))]).intersection(grey),TRAVERTINE,.02)
# цветной витраж: полосы лилового, бирюзового и тёмного стекла, белые горизонтали
x=s0
while x<we:
    w=r.choice([.9,1.3,1.8,2.4]);W.paint(box(x,-5,min(x+w,we),H).intersection(glassy),[ACCENT,TEAL,ACCENT,GLASS,PANE][r.integers(0,5)],-.1);x+=w
for z in(3.6,6.6,9.6):W.paint(box(s0,z,we,z+.16).intersection(glassy),SILVER,.0)
W.paint(U([box(x,z+.35,x+.3,z+.55) for x in np.arange(s0,we,.75) for z in(3.6,6.6,9.6)]).intersection(glassy),WHITE,.0)
W.band(*wave,1.3,.9,GOLD);n=np.linspace(s1,we,24);W.band(n,np.full(24,12.6),1.5,.9,GOLD);W.band(top[0],top[1]-.12,.3,.2,TIMBER)
e0,e1=u(5183.,3595.7),u(5160.,3594.2);W.band(*curve(e0-5,.4,e0+4,4.,9),1.,1.6,TERRACOTTA);W.band(np.linspace(e0+4,e1,8),np.full(8,4.),1.,1.6,TERRACOTTA);W.paint(box(e0+1,.2,e1,3.9),SHOP,.12)   # вход под красной аркой
ring_=body.difference(body.buffer(-.5));ext(ring_,H-.05,H+1.)
with made(LIGHT):[beam([*a,H+1.08],[*b,H+1.08],.16) for a,b in edges(body)]   # линия света по кромке крыши (ночные фото)
A=lambda q,z,o:W.at(q,z,o)
for t,q,z,h in(('DOSTYK PLAZA',u(5190.,3596.3),8.6,1.7),):sign(A,t,q,z,h,mat=SIGN_W,center=True)
NAMES=[('ZARA','GUESS','LEVI’S','HUGO'),('CINEMAX','SULPAK','BOSCH','RESERVED'),('MANGO','LACOSTE','ADIDAS','NIKE')]
for a,R in enumerate(NAMES):
    for b,t in enumerate(R):sign(A,t,Uc+7+b*10.5,8.7-a*2.7,.95,mat=[SIGN_R,SIGN_W,SIGN_O,SIGN_W][(a+b)%4],center=True)
for t,q,z,m in(('CINEMAX',u(5262.,3483.9),9.6,BLACK),('BERSHKA',u(5280.,3488.6),9.6,BLACK),('SULPAK',u(5278.,3488.),5.6,SIGN_R)):sign(A,t,q,z,1.3,mat=m,center=True)
# ==================== стеклянный куб входа
g=fp('p901')
for a,b in edges(orient(g.simplify(.2))):
    f=Face(a,b,lo,21)
    with made(CLEAR):f.pane(m=CLEAR)
    with made(SILVER):f.mull(1.9,.1,0,.12);f.rows(np.arange(0,21,1.9),.09,0,.1)
with made(CLEAR):flat(g,21)
belt(orient(g),20.8,.35,.15);a,b=max(edges(orient(g)),key=lambda e:e[0][1]+e[1][1]);sign(on_(a,b),'DOSTYK',math.dist(a,b)/2,16.5,1.4,mat=SIGN_W,center=True)
# ==================== южный корпус у Достыка: песочные панели, верхняя лента окон, угол закруглён книзу
p=orient(fp('p900').simplify(.2));l9=low(C,p);H9=15.2;flat(p,H9);ext(p.difference(p.buffer(-.4)),H9-.05,H9+.7)
for a,b in edges(p):
    L=math.dist(a,b);w=Path([a,b]);d=np.subtract(b,a)/L;east=d[1]>.7;west=d[1]<-.7;south=d[0]>.7
    if west or(not east and not south):facade(a,b,l9,H9,4,'F',GOLD,GLASS,SILVER) if west else w.paint(box(0,l9,L,H9),GOLD);continue
    Fz=box(0,l9,L,H9);s=curve(L-9,H9,L,1.) if east else None;v=Polygon([(L-9,H9),*zip(*s),(L,H9)]) if east else Polygon()
    glz=box(1,.3,L*.62 if east else L*.3,4.4).difference(v);rib=(Polygon([(0,8.4),(L*.42,8.4),(L*.36,11.6),(0,11.6)]) if east else Polygon([(L*.35,8.4),(L,8.4),(L,11.6),(L*.4,11.6)]))
    w.paint(Fz.difference(U([v,glz,rib])),GOLD);w.paint(glz,SHOP,-.05);w.paint(rib,GLASS,-.05);w.paint(v,AUTO)
    w.paint(U([box(x,l9,x+.06,H9) for x in np.arange(0,L,1.6)]).difference(U([v,glz,rib])),TIMBER,.03)
    if south:   # стеклянный объём над въездом у западного края
        q=Polygon([w.at(t,0,o)[:2] for t,o in((0,0),(0,3.),(L*.33,3.),(L*.33,0))])
        for i,j in edges(orient(q)):facade(i,j,4.6,H9+.6,3,'F',WHITE,GLASS,SILVER)
        with made(WHITE):ext(orient(q.buffer(.5,join_style=2)),3.9,4.8,True)
        flat(orient(q),H9+.6);sign(w.at,'DOSTYK PLAZA',L*.17,10.,1.7,mat=SIGN_W,off=3.1,center=True)
    else:sign(w.at,'DOSTYK PLAZA',L*.62,11.2,1.2,mat=SILVER,center=True)
# ==================== крыло вдоль проспекта: витраж внизу, серо-песочные панели выше, острый северный мыс
p=orient(fp('p907').simplify(.2));tip=max(p.exterior.coords,key=lambda q:q[1]);l7=low(C,p);Z7=[17. if q==tip else 13.2 for q in list(p.exterior.coords)[:-1]];cap(list(p.exterior.coords)[:-1],Z7)
for (a,za),(b,zb) in loop(list(zip(list(p.exterior.coords)[:-1],Z7))):
    L=math.dist(a,b)
    if L<.5:continue
    d=np.subtract(b,a)/L;f=Face(a,b,l7,za,zb);east=d[1]>.7
    if east:
        quads((f.at(0,6.),f.at(1,6.),f.at(1,zb),f.at(0,za)));k=Path([a,b]);k.paint(U([box(x,z,x+w_,z+1.1) for x,z,w_ in zip(r.uniform(0,L-9,26),6.2+1.15*r.integers(0,5,26),r.uniform(3,9,26))]),GOLD,.03)
        with made(GLASS):quad(f.at(0,l7),f.at(1,l7),f.at(1,6.),f.at(0,6.))
        with made(SILVER):[quad(f.at((x-.05)/L,l7,.05),f.at((x+.05)/L,l7,.05),f.at((x+.05)/L,6.,.05),f.at((x-.05)/L,6.,.05)) for x in np.arange(1,L,2.)]
        f.box(0,1,5.8,6.3,0,1.4)
    else:
        f.pane(m=GLASS)
        with made(SILVER):f.mull(2.1,.1,0,.12);[quad(f.at(0,z,.1),f.at(1,z,.1),f.at(1,z+.14,.1),f.at(0,z+.14,.1)) for z in(3.,6.,9.,12.)]
    with made(SILVER):beam([*a[:2],za+.1],[*b[:2],zb+.1],.9,.35)
# ==================== терраса между корпусами и павильон-конус
t=orient(fp('p909').difference(fp('p907')).buffer(0));t=orient(max(pp(t),key=lambda q:q.area));lt=low(C,t)
with made(TRAVERTINE):[ext(t.buffer(.4*(3-s)),lt,.3+.17*s) for s in range(4)]
e=lambda k,s=1.:affinity.rotate(affinity.scale(Point(5339.,3586.).buffer(1,20),9.2*k*s,14.*k),12);n=40
R=lambda g:[tuple(g.exterior.interpolate(k/n,normalized=True).coords[0]) for k in range(n)]
P0,P1,P2=[R(orient(e(k))) for k in(.66,.92,1.)]
with made(GLASS):loft(P0,P1,.8,10.4)
with made(SILVER):
    loft(P1,P2,10.4,10.5);loft(P2,P2,10.5,13.4);[beam([*P0[k],.8],[*P1[k],10.4],.22) for k in range(0,n,2)]
    for q in(.35,.68):V=[(x0+(x1-x0)*q,y0+(y1-y0)*q,.8+9.6*q) for (x0,y0),(x1,y1) in zip(P0,P1)];[beam(a,b,.12) for a,b in loop(V)]
flat(orient(e(1.)),13.2)
# ==================== кровля и паркинг
r=orient(fp('r10060166').buffer(-7,join_style=2));[(side(k,H,16.4),flat(k,16.4)) for k in pp(r)]
for i in('p905','p906'):   # стеклянные своды над галереями
    p=fp(i);ext(p.difference(p.buffer(-.6)),14,15.3);q=p.minimum_rotated_rectangle;e=max(edges(orient(q)),key=lambda s:math.dist(*s));d=(A2(e[1])-A2(e[0]))/math.dist(*e);n=np.array([-d[1],d[0]]);x0=min((A2(v)@d for v in p.exterior.coords));x1=max((A2(v)@d for v in p.exterior.coords));prev=None
    for u in np.linspace(x0+1.2,x1-1.2,30):
        s=p.intersection(LineString([d*u+n*(-1e4),d*u+n*1e4]))
        if s.is_empty or s.geom_type!='LineString':continue
        a,b=sorted((A2(v) for v in(s.coords[0],s.coords[-1])),key=lambda v:v@n);arc=[[*(a+(b-a)*t),15.1+2.*math.sin(math.pi*t)] for t in np.linspace(0,1,7)]
        for v,w in zip(arc[:-1],arc[1:]):beam([v[0],v[1],v[2]+.05],[w[0],w[1],w[2]+.05],.14)
        if prev:[quad(prev[k],arc[k],arc[k+1],prev[k+1]) for k in range(6)]
        prev=arc
e=affinity.rotate(affinity.scale(Point(5177,3540).buffer(1,32),10,13.5),8);ext(e,14,16.4);flat(e,16.4)   # овальный павильон на крыше
for x,y in((5205,3541),(5225,3541),(5245,3543),(5165,3580),(5180,3581),(5195,3583),(5240,3588),(5255,3589),(5215,3490),(5235,3495),(5250,3500),(5135,3560),(5140,3530),(5152,3495)):hvac(x,y,4,7,2,15,16.4 if x<5160 and r.contains(Point(x,y)) else 14)
for x,y in((5372,3565),(5378,3548),(5384,3530)):hvac(x,y,4,7,2,-15,14)
p=fp('r10060167');lo=low(C,p);H=6.;pk=orient(p.simplify(.3));glazing(pk.buffer(-.8,join_style=2),lo,H-1);ext(pk,H-.7,H,True);ext(pk.difference(pk.buffer(-.3)),H,H+1.05)   # паркинг с пандусом
for a,b in edges(pk):
    if math.dist(a,b)>5:Face(a,b,lo,H-.7).mull(7,.6,-.8,.05);Face(a,b,1.2,2.3).box(0,1,1.2,2.3,-.8,0)
ring(5172,3442,5.2,5.6,H,H+1.1,28)
done('p908','Торговый центр Dostyk Plaza',*C,also=[i for i in IDS if i!='p908'])
