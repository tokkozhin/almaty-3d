"""Пешеходная Панфилова от Кабанбай батыра до Арбата: дома по обеим сторонам, метрополитен (84), Old Square (98), кафе у сквера.
План — OSM, вид — панорамы Яндекса 2024. «Акку» — по спутнику 23.10.2025: на панорамах там стройка. Источники — panfilova_walk.sources.json"""
import zonekit;zonekit.footprints((4080,5300,4500,6700))
from districts.kits.arbat import *
def at(i):p=orient(fp(i).simplify(.35));c=mid(p);return p,At(*c,ANG),c
some=lambda *q:(lambda m:[k for k in range(m) if k in q or k-m in q])
# ==================== 74: четыре этажа, арочные окна внизу, выступающий портал, рыжая скатная крыша
p,A,C=at('w27482311')
bld(p,A,C,17.6,3,5.4,dict(step=3.9,w=.42,lo=.2,hi=.76),{'w':dict(extra=pilasters(11.6,1.,.35,AUTO))},corn=.8,base='arch',cmat=AUTO,pit=.42,plinth=TERRACOTTA)
g=(-12.4,-4,-9.4,4);a,b=A.side('w',*g);wall(a,b,rise(C,p),5.6,[arch(4,.5,2.6,4.3,0,6)],.8);[wall(*A.side(k,*g),rise(C,p),5.6) for k in 'sn'];roof(A.box(*g),5.6,.5,.25);finish('w27482311','Панфилова, 74',C)
# ==================== 80 и Гоголя 77/85: серый кирпич, сплошные ленты балконов, магазины внизу
band_=lambda m:[k for k in range(m) if k%7!=5]
for i,n,H,name in(('w27482308',5,19.6,'Панфилова, 80'),('w27482307',6,23.7,'Гоголя, 77/85')):
    p,A,C=at(i);s=dict(step=3.5,w=.52,cross=0,bal=dict(cols=band_,glaze=.3,out=1.15,wide=1.))
    bld(p,A,C,H,n,4.,dict(step=3.5,w=.42,cross=0),{'w':s,'e':s} if n==5 else {'s':s,'n':s},corn=.5,base='shop',cmat=CONCRETE);finish(i,name,C)
# ==================== 109: жёлтый корпус с белыми наличниками и приподнятым входом, рядом персиковый
p,A,C=at('w244071236');bld(p,A,C,14.6,3,4.4,dict(step=3.35,w=.46,trim=.12),{},corn=.8,pit=.4)
g=(-7.2,-6,8,7.5);q=A.box(*g);a,b=A.side('e',*g);side(q,4.4,16.6);z=base_at(C,a,b)
with made(ACCENT):side(q,rise(C,q),z)
shops(a,b,z,5.2,4.5,.8,ACCENT,1.4,0,seed=3)
with made(WHITE):
    band(q,5.,5.5,.35);band(q,16.,16.6,.5);L=math.dist(a,b)
    for r in range(3):pan(a,b,U([box(L/2-5.6,6.2+r*3.5,L/2-.4,7.1+r*3.5),box(L/2+.4,6.2+r*3.5,L/2+5.6,7.1+r*3.5)]),0,.35)
with made(PANE):[pan(a,b,U([box(L/2-5.6,7.1+r*3.5,L/2-.4,8.9+r*3.5),box(L/2+.4,7.1+r*3.5,L/2+5.6,8.9+r*3.5)]),0,.06) for r in range(3)]
roof(q,16.6,.5,.3);text(a,b,'UIB',4.75,1.1,.5,SIGN_W,back=TEAL,off=.4);finish('w244071236','Панфилова, 109',C)
p,A,C=at('w387403884');bld(p,A,C,14.7,3,4.4,dict(step=3.5,w=.42,trim=.12),{'e':dict(base='shop',shop=dict(step=4.4,lit=.7))},corn=.7);finish('w387403884','Панфилова, 109, северный корпус',C,['m3c614025a6d6'])
# ==================== Гоголя 87: кремовый угловой дом, магазины с красными вывесками, ограждение на крыше
p,A,C=at('w166814191');s=dict(base='shop',shop=dict(step=4.3,pier=1.3,lit=.8),bal=dict(cols=lambda m:[k for k in range(m) if k%9==4],glaze=0,mat=WHITE))
bld(p,A,C,15.6,3,4.6,dict(step=3.3,w=.4,trim=.1),{'s':s,'e':dict(s,bal=None)},corn=.9,pit=.34);rail([tuple(c) for c in p.buffer(-.4).exterior.coords],15.7,.8,2.4);finish('w166814191','Гоголя, 87',C)
# ==================== 113: семь этажей над высокой террасой, гранёные эркеры, терракотовый карниз
p,A,C=at('w50304652');H=23.7
bld(p,A,C,H,6,4.6,dict(step=3.35,w=.44),{},corn=0,base='shop',cmat=AUTO)
for s in 'ew':
    a,b=A.side(s,-8.7,-33.4,8.7,33.4);f=Face(a,b,0,1)
    for u in(.13,.36,.64,.87):
        c=np.array(a)+(np.array(b)-a)*u;n=f.n;d=f.d;P=orient(Polygon([c-d*2.6,c-d*1.6+n*1.3,c+d*1.6+n*1.3,c+d*2.6]));side(P,4.6,H);flat(P,4.6,False);flat(P,H)
        for z in np.arange(5.5,H-2,3.18):
            with made(PANE):side(P.buffer(.04,join_style=2),z,z+1.7)
            with made(WHITE):[ext(Point(*(c+d*w+n*1.33)).buffer(.07,quad_segs=1),z,z+1.7) for w in(-1.6,-.5,.5,1.6)]
with made(TERRACOTTA):band(p,H-.9,H+.1,.7)
g=A.box(-11.5,33.4,11.5,37.6);side(g,rise(C,g),3);flat(g,3)
with made(ACCENT):side(g.buffer(.08,join_style=2),rise(C,g),2.9)
rail([A(-11.3,33.6),A(-11.3,37.4),A(11.3,37.4),A(11.3,33.6)],3.,1.,1.6);a=A.box(-10,33.4,10,36.6)
with made(GRAPHITE):ext(a,8.2,8.9,True)
with made(WHITE):[rd(*A(u,36),3,8.2,.28,12) for u in(-9,-4.5,0,4.5,9)]
finish('w50304652','Панфилова, 113',C)
# ==================== 84: метрополитен — наклонная стеклянная грань, кремовая башня с мелкими окнами, мост над проездом, терракотовые пилоны
p,A,C=at('w50568024');bt=rise(C,p);H=30.;hole=dict(step=3.2,w=.24,lo=.42,hi=.68,d=.3,bars=(),cross=0)
n_=A.poly((-1.5,-2),(11,-2),(10.8,35),(1,37));side(n_,bt,3.6)   # северный корпус
for a,b in edges(n_):upper(a,b,3.6,H,8,**hole)
roof(n_,H,.9,.5)
W=[A(-9.4,-2),A(-9.4,43),A(-1.5,37),A(-1.5,-2)];K=[A(-3,-2),A(-3,38),A(-1.5,37),A(-1.5,-2)];Zt=24.   # наклонная стена к улице
q0,q1=[*W[1],1.],[*W[0],1.];t0,t1=[*K[1],Zt],[*K[0],Zt]
with made(TEAL):quad(q0,q1,t1,t0);T([[q1,[*W[3],1.],[*W[3],Zt]],[q1,[*W[3],Zt],t1]]);T([[[*W[2],1.],q0,t0],[[*W[2],1.],t0,[*W[2],Zt]]])
side(orient(Polygon(W)),bt,1.);T([[t0,t1,[*W[3],Zt]],[t0,[*W[3],Zt],[*W[2],Zt]]])
with made(METAL):
    for u in np.linspace(0,1,22):beam([*(np.array(q0)*(1-u)+np.array(q1)*u)],[*(np.array(t0)*(1-u)+np.array(t1)*u)],.12)
    for v in np.linspace(0,1,11):beam([*(np.array(q0)*(1-v)+np.array(t0)*v)],[*(np.array(q1)*(1-v)+np.array(t1)*v)],.12)
m_=A.box(-5,-15.5,4,-1.5);glazing(m_.buffer(-.5,join_style=2),7,H-4)   # мост над проездом во двор
for k in range(6):z=7+k*3.4;ext(m_,z,z+1.7,True)
flat(m_,H-4)
with made(ACCENT):
    for v0,v1 in((-3.6,-.8),(-17,-14.4)):ext(A.box(-9.6,v0,-3.4,v1),bt,H-1.5)
s_=A.box(-11,-39.3,8.8,-14.6);bld(s_,A,C,24.6,6,4.6,dict(step=3.5,w=.38),{'w':dict(base='shop')},corn=.5,cmat=AUTO)
with made(ACCENT):[ext(A.box(-11.8,v,-10.8,v+1.),.5,24.) for v in(-18.4,-15.4)]
gl=A.box(-11.6,-17.4,-10.9,-15.4);glass(gl,4.6,23.8,1.,np.arange(7.6,23,3.2),.1,.1)
a,b=A(-9.65,-.8),A(-9.65,-3.6);f=Face(a,b,0,1)   # вертикальная вывеска сверху вниз
for k,ch in enumerate('МЕТРОПОЛИТЕН'):sign(lambda s,z,o:f.at(s/f.L,z,o),ch,1.4,25.5-k*1.5,1.05,'bold',SIGN_W,.12,.05,True)
finish('w50568024','Панфилова, 84',C)
# ==================== вход в метро «Жибек Жолы»: терракотовый павильон с порталом из тёмного камня
p,A,C=at('w1237164613');bt=rise(C,p);side(p,bt,6.4);roof(p,6.4,.6,.4)
a,b=A.side('n',-9,8,4,11.2);g=A.box(-9,8,4,11.2)
with made(STONE):wall(a,b,bt,7.6,[box(3,.4,10,4.6)],2.4,back=False);[wall(*A.side(k,-9,8,4,11.2),bt,7.6) for k in 'ew'];flat(g,7.6)
f=Face(a,b,.4,4.6);L=f.L
with made(SHOP):quad(f.at(3/L,.4,-2.3),f.at(10/L,.4,-2.3),f.at(10/L,4.6,-2.3),f.at(3/L,4.6,-2.3))
text(a,b,'ЖІБЕК ЖОЛЫ',5.5,.62,.5,SIGN_W);steps(A,'n',-6.5,10.8,2.5,11.6,.4,3);finish('w1237164613','Метро «Жибек Жолы», вход',C)
# ==================== 92/63: высокая пластина со ступенчатыми балконами и двухэтажный торговый зал
p,A,C=at('w50568009');hall=A.box(-16.1,-26.6,10.9,11);bt=rise(C,hall)
for k,(a,b) in zip('senw',[A.side(k,-16.1,-26.6,10.9,11) for k in 'senw']):
    z=min(base_at(C,a,b),1.8)
    with made(TERRACOTTA):wall(a,b,bt,z)
    shops(a,b,z,4.9,4.6,.6,ACCENT,1.,.7,seed=ord(k));L=math.dist(a,b);wall(a,b,4.9,11.6,[box(.8,6.3,L-.8,7.7)],.3)
    with made(WHITE):Face(a,b,6.3,7.7).mull(1.5,.1,-.3,-.18)
roof(hall,11.6,.6,.4);boxes(hall,11.6,4,3);sl=A.box(-17.8,11,19.3,24.2)
bld(sl,A,C,27.5,7,4.6,dict(step=3.4,w=.4),{'s':dict(bal=dict(cols=lambda m:[k for k in range(m) if k%2],glaze=.2,out=1.3,mat=AUTO))},corn=.4,cmat=AUTO)
ex=A.box(11,-11.6,21.3,.4);ext(ex,bt,4.6);roof(ex,4.6,.5,.3);finish('w50568009','Панфилова, 92/63',C,['m17ddb4ab7fa1'])
# ==================== 98А: четыре этажа серой каменной крошки, широкие белые окна, рыжий пояс под крышей
p,A,C=at('w41725524');bld(p,A,C,15.4,3,4.2,dict(step=5.2,w=.8,lo=.24,hi=.78,bars=(.17,.34,.5,.66,.83),cross=.7),{},corn=0,cmat=AUTO)
with made(ACCENT):q=p.buffer(.4,join_style=2);side(q,15.4,17.);flat(q.difference(p),15.4,False);roof(q,17,.3,.3)
finish('w41725524','Панфилова, 98А',C)
# ==================== 98, Old Square: каменная башня с лоджиями и пилонами, гранёное стекло к Казыбек би с большим вырезом
p,A,C=at('w41725527');bt=rise(C,p);H=33.;N_=orient(p.intersection(A.box(-30,2,30,60)).buffer(0));S_=orient(p.intersection(A.box(-30,-60,30,2)).buffer(0))
N_=orient(max(pp(N_),key=lambda g:g.area));S_=orient(max(pp(S_),key=lambda g:g.area))
bld(N_,A,C,H,8,6.4,dict(step=3.1,w=.42,lo=.24,hi=.78,bars=(.5,),cross=.6),{'w':dict(extra=pilasters(6.2,1.5,.55,ACCENT),bal=dict(cols=lambda m:[k for k in range(m) if k%4 in(1,2)],rows=range(2,7),glaze=0,mat=WHITE,out=.75,h=.95))},corn=1.1,base='win',cmat=TRAVERTINE)
with made(TRAVERTINE):band(N_,14.4,14.9,.7);band(N_,29.4,29.9,.6)
side(S_,bt,4.2);ext(S_.buffer(.8,join_style=2).difference(S_.buffer(-.3)),4.2,5.6,True);glass(S_,5.6,H-1,1.5,np.arange(8.6,H-2,3.),.12,.12,False)
with made(WHITE):band(S_,H-1.6,H,.5)
roof(S_,H,.8,.5)
for k in(1,2,3):hvac(*A(4,-24+k*11),4,7,2.4,ANG,H)
a,b=A.side('s',-3.9,-37.6,24.6,-36.3);L=math.dist(a,b)   # вырез: тёмная гранёная ниша в белой раме, экран над входом
with made(WHITE):pan(a,b,Polygon([(2,6),(L-1,6),(L-1,30),(9,30)]).difference(Polygon([(5,7),(L-3,7),(L-3,28),(11,28)])),-.6,1.2)
with made(BLACK):pan(a,b,Polygon([(5,7),(L-3,7),(L-3,28),(11,28)]),-.6,.1);pan(a,b,box(11,13,24,20),.1,.7)
with made(SIGN_B):pan(a,b,box(11.4,13.4,23.6,19.6),.7,.74)
w=[(x,y) for x,y in edges(S_) if way(A,x,y)=='w' and math.dist(x,y)>20]
if w:
    a,b=w[0];L=math.dist(a,b)
    with made(WHITE):Face(a,b,0,1).box(0,1,11.8,14.4,.1,1.1)
    text(a,b,'OLD SQUARE',12.5,1.2,.5,SIGN_W,'serif',1.1)
finish('w41725527','Old Square, Панфилова, 98',C)
# ==================== Казыбек би 50 и Панфилова 100: конструктивизм 1930-х, скруглённый угол с лентой окон и балконом
for i,name in(('w552793458','Казыбек би, 50'),('w552793456','Панфилова, 100')):
    p,A,C=at(i);bld(p,A,C,13.2,2,4.6,dict(step=3.8,w=.44,lo=.2,hi=.76,bars=(.33,.66),cross=.7),{'w':dict(base='shop',shop=dict(step=4.6,pier=1.8,lit=.5,awn=.4)),'n':dict(base='shop',shop=dict(step=4.8,pier=2,lit=.4))} if i[-1]=='8' else {},corn=.6,cmat=AUTO,pit=.36)
    if i[-1]=='8':
        c=np.array(A(-19.6,5.4));P=[tuple(c+7.4*np.array([math.cos(math.radians(t+ANG)),math.sin(math.radians(t+ANG))])) for t in range(80,191,10)];q=orient(Polygon([*P,tuple(c)]));side(q,rise(C,q),1);glazing(q,1,3.6,SHOP);side(q,3.6,14.6)
        with made(WHITE):band(q,14,14.7,.5);band(q,8.6,8.9,.9);band(q,4.6,4.9,.3)
        with made(PANE):r=q.buffer(.05,join_style=2);side(r,6,8.1);side(r,10,12.2)
        with made(WHITE):[ext(Point(*x).buffer(.16),4.9,14) for x in P[::2]]
        with made(ACCENT):side(q.buffer(.1,join_style=2),3.5,4.5)
        roof(q,14.7,.3,.3);rail(P,8.9,.9,1.4)
    finish(i,name,C,['m21a4e7edd253','ma344f3a768cb'] if i[-1]=='8' else ())
# ==================== Толе би 55, бывший Казпотребсоюз: высокий цоколь, арочные двери, белые наличники, угловая башня с восьмигранным верхом
p,A,C=at('w50568015')
bld(p,A,C,16.6,3,3.9,dict(step=3.6,w=.4,lo=.2,hi=.8,trim=.14),{'w':dict(extra=pilasters(10.8,.8,.2)),'s':dict(extra=pilasters(10.8,.8,.2))},corn=1.,pit=.4)
g=(-56,-23,-46.4,-13.4);q=A.box(*g);side(q,rise(C,q),1.2)
for k in 'senw':a,b=A.side(k,*g);L=math.dist(a,b);hs=[box(L/2-.8,6.6,L/2+.8,9),box(L/2-.8,10.8,L/2+.8,13),arch(L/2,15.4,1.9,3.8,0,7)]+([arch(L/2,1.2,2.6,3.8,0,7)] if k in 'sw' else []);wall(a,b,1.2,21,hs,.4);frames(a,b,hs,.4)
with made(WHITE):[ext(A.box(u-.6,v-.6,u+.6,v+.6),1.2,20.6) for u in(g[0]+.4,g[2]-.4) for v in(g[1]+.4,g[3]-.4)];band(q,20.2,21,.7);band(q,14.2,14.7,.3)
flat(q,21);c=A((g[0]+g[2])/2,(g[1]+g[3])/2);lathe(*c,[(4,21),(4,23.6),(4.5,23.7),(4.5,24.1),(3.6,24.1),(2.2,26.2),(0,27)],8,False,math.pi/8+math.radians(ANG));beam([*c,26.8],[*c,31],.16)
steps(A,'w',-57,-21,-56,-15,.9,5,.36,.16);finish('w50568015','Толе би, 55',C)
# ==================== 104, 108, Толе би 64, Кабанбай батыра 83, Богенбай батыра 132: сталинские дома — пилястры, балконы с балясинами, скатные крыши
def classic(i,name,H,n,zb,st,sides={},also=(),**k):
    p,A,C=at(i);bld(p,A,C,H,n,zb,{'step':3.5,'w':.4,'trim':.1,**st},sides,**{'corn':.8,'pit':.38,**k});return p,A,C,name,i,also
few=dict(cols=lambda m:[k for k in range(m) if k%6==3],glaze=.05,mat=WHITE,out=1.)
def end(q):finish(q[4],q[3],q[2],q[5])
end(classic('w1458336086','Панфилова, 104',14.6,3,4.2,{},{'w':dict(extra=pilasters(9,1.),bal=dict(few,cols=some(1,-2)))}))
end(classic('w1458336085','Толе би, 64',12.6,2,4.4,{},{'n':dict(base='shop',extra=pilasters(9,1.),bal=few)}))
s=dict(extra=pilasters(10.4,1.1,.35),bal=few)
end(classic('w1458336083','Панфилова, 108',15.6,3,4.2,{},{'w':dict(s,base='shop',shop=dict(lit=.5,awn=.5,step=4.2)),'s':dict(s,base='shop')}))
end(classic('w51008162','Кабанбай батыра, 83',15.,3,4.2,{},{'w':dict(bal=dict(few,mat=METAL)),'s':dict(base='shop',shop=dict(lit=.6),bal=dict(few,mat=METAL))}))
q=classic('w51008188','Богенбай батыра, 132',13.6,2,5.,{'step':3.6},{'w':dict(extra=pilasters(3.6,.7,.3)),'n':dict(extra=pilasters(3.6,.7,.3),base='shop')},['p1044']);p,A,C=q[:3]
e,_,c=at('p1044');z=.4;side(e,rise(C,e),z);zz=gz(*c)-gz(*C)   # одноэтажный пристрой: терракотовая «Сафар» и чёрный ресторан с навесом
for k,(a,b) in enumerate(edges(e)):
    L=math.dist(a,b)
    if L>4:shops(a,b,z,4.9,4.4,.5,BLACK if (a[1]+b[1])/2<c[1] else ACCENT,1.3,.4,seed=k+2)
    else:wall(a,b,z,4.9)
with made(ACCENT):band(e,4.8,5.6,.25)
roof(e,5.6,.4,.3);a,b=A(-43.2,-32),A(-43.2,-45)
t=[(*A(-39.7,-46),4.6),(*A(-39.7,-30),4.6),(*A(-43.4,-30),3.6),(*A(-43.4,-46),3.6)]
with made(WHITE):quad(*t);quad(*t[::-1]);[beam(A(-43.3,v,.2),A(-43.3,v,3.6),.12) for v in(-45.8,-40.7,-35.3,-30.2)]
end(q)
# ==================== 114: пять этажей каменной крошки, жёлтые и белые балконы, красная линия вывесок над кафе
p,A,C=at('w51008097');b_=dict(cols=lambda m:[k for k in range(m) if k%5 in(1,3)],glaze=.35,out=1.1,alt=lambda k,r:WHITE if (k+r)%4==0 else ACCENT)
bld(p,A,C,18.4,4,4.6,dict(step=3.35,w=.4),{'w':dict(bal=b_),'e':dict(bal=b_)},corn=0,base='shop',cmat=AUTO)
with made(WHITE):band(p,17.6,19.2,.35)
g=A.box(-11.6,14,-6.4,49);[shops(*A.side(k,-11.6,14,-6.4,49),base_at(C,*A.side(k,-11.6,14,-6.4,49)),4.2,4.4,.4,GRAPHITE,.8,.3,seed=4) for k in 'snw'];side(g,rise(C,g),.8)
with made(SIGN_R):a,b=A.side('w',-11.6,14,-6.4,49);Face(a,b,0,1).box(.01,.99,4.3,4.5,0,.1)
with made(TERRACOTTA):band(g,4.2,4.9,.15)
roof(g,4.9,.2,.3);finish('w51008097','Панфилова, 114',C)
# ==================== академия Жургенова: гладкие оливковые стены, вертикальные окна
p,A,C=at('p1047');bld(p,A,C,12.6,2,4.4,dict(step=4.2,w=.44,lo=.2,hi=.86,bars=(.5,),cross=.5),{},corn=.35,cmat=AUTO,pit=.26,over=.4);finish('p1047','Академия искусств имени Жургенова',C)
# ==================== 125: круглый павильон кафе, деревянный венец из реек
p,A,C=at('w510754415');r=9.3;bt=rise(C,p);c=C;q=disc(c,r,36);side(q,bt,.4)
for k in range(12):
    t0,t1=k*TAU/12,(k+1)*TAU/12;P=[pol(c,r,t0+(t1-t0)*j/3) for j in range(4)]
    for a,b in zip(P,P[1:]):
        if k%3==1:
            glazing(orient(Polygon([a,b,c])),.4,3.6,SHOP)
            with made(TIMBER):Face(a,b,.4,3.6).mull(.95,.12,0,.1);Face(a,b,0,1).box(0,1,3.2,3.6,0,.1)
        else:wall(a,b,.4,3.6)
with made(TIMBER):
    lathe(*c,[(r+1.,3.6),(r+1.5,4.1),(r+1.3,4.7),(r-.4,4.9)],48,False)
    for k in range(96):t=k*TAU/96;ext(rect(*pol(c,r+1.1,t),.7,.13,math.degrees(t)),4.1,5.25)
flat(disc(c,r+1.,48),3.6,False);flat(disc(c,r-.4,48),4.9)
with made(WHITE):ext(disc(pol(c,3,2),3.4,20),4.9,6.)
steps(A,'e',9,-2.4,11.6,2.4,.35,3);finish('w510754415','Кафе у Панфилова, 125',C)
# ==================== «Акку»: скруглённый стеклянный треугольник под широкой белой крышей с тёмным краем
p,A,C=at('w1458336073');bt=rise(C,p);q=orient(p.buffer(-2.6).simplify(.15));pl=p.buffer(-1.);ext(pl,bt,.35);glass(q,.35,4.2,2.,(3.2,),.12,.1,False);v=orient(p.buffer(.4).simplify(.12))
with made(ACCENT):side(v,4.2,5.1);flat(v,4.2,False);flat(v.difference(p.buffer(-1.4)),5.1)
with made(WHITE):w=p.buffer(-1.4);side(w,5.1,5.35);flat(w,5.35)
with made(LIGHT):r=q.buffer(1.1);flat(r.difference(q.buffer(.9)),4.18,False)
for u,z in((-12,8),(2,4),(8,-6)):hvac(*A(u,z),2.4,4,1.6,ANG,5.35)
text(*A.side('e',-20,-15,18.95,5),'АҚҚУ',5.3,1.1,.5,SIGN_O);finish('w1458336073','«Акку»',C)
