"""ЖК «Шахристан», Навои, 208: девять корпусов. Место — контуры OSM и снимок Esri 2025-10-23, вид — панорамы Яндекса 2017 (двор) и 2024 (улицы).
Корпус собран из секций по 28–32 м. В середине каждой — решётка с круглыми отверстиями на всю высоту, по бокам полукруглые эркеры, между ними окна;
двухэтажные арки на 12–13 жилых этажах. Концы домов 208/5, 208/6 и 208/8 — скруглённые башни на два этажа выше."""
import zonekit;zonekit.footprints((-700,250,-300,720))
from districts.kits.alfarabi_west import *
FL,SCR,BAY=3.05,5.4,4.6;RND=np.random.default_rng(208)
P2=lambda a:np.array(a[:2],float)
C=[0,0];Z=lambda x,y:gz(x,y)-gz(*C)
def strip(a,b,z0,z1,o,under=True):   # пояс вдоль стены: лицо, верх, низ
    f=Face(a,b,z0,z1);quad(f.at(0,z0,o),f.at(1,z0,o),f.at(1,z1,o),f.at(0,z1,o));quad(f.at(0,z1,o),f.at(1,z1,o),f.at(1,z1,0),f.at(0,z1,0))
    if under:quad(f.at(0,z0,0),f.at(1,z0,0),f.at(1,z0,o),f.at(0,z0,o))
def belts(a,b,z):   # междуэтажный пояс: широкая полка и карниз над ней
    with made(PLASTER):strip(a,b,z-.42,z+.4,.13);strip(a,b,z+.4,z+.56,.3)
def face(f,u0,u1,z0,z1,o):quad(f.at(u0,z0,o),f.at(u1,z0,o),f.at(u1,z1,o),f.at(u0,z1,o))
def frames(f,L,u0,u1,z0,z1,n,rows=(),o=-.2):   # белые переплёты окна
    with made(WHITE):
        for k in range(1,n):u=u0+(u1-u0)*k/n;face(f,(u-.05)/L,(u+.05)/L,z0,z1,o)
        for z in rows:face(f,u0/L,u1/L,z-.05,z+.05,o)
def win(a,b,G,n,kind,arcs):
    """ось с окнами: kind w3 — одно широкое окно, w2 — два узких; arcs — этажи, с которых начинаются двухэтажные арки"""
    L=math.dist(a,b);f=Face(a,b,G,G+n*FL);H=[];A=[];sk=set();c=L/2
    for r in arcs:
        w=min(2.1,L-1.3);A.append((arch(c,G+r*FL+.75,w,4.75,0),r,w));sk|={r,r+1}
    for r in range(n):
        if r in sk:continue
        z0,z1=G+r*FL+.86,G+r*FL+2.45
        for u0,u1 in([(c-min(1.25,L*.33),c+min(1.25,L*.33))] if kind=='w3' or L<3.4 else [(c-1.45,c-.4),(c+.4,c+1.45)]):
            H.append(box(u0,z0,u1,z1));frames(f,L,u0,u1,z0,z1,3 if u1-u0>1.7 else 2)
    wall(a,b,G,G+n*FL,H+[q for q,_,_ in A],.28)
    for q,r,w in A:
        with made(PLASTER):pan(a,b,arch(c,G+r*FL+.5,w+1.,5.5,0).difference(q),0,.16)
        frames(f,L,c-w/2,c+w/2,G+r*FL+.75,G+r*FL+4.2,3,[G+r*FL+k for k in(1.9,3.1,4.2)])
    for r in range(1,n+1):
        if r-1 not in arcs:belts(a,b,G+r*FL)
        elif r==n:belts(a,b,G+r*FL)
    for r in range(n):   # кондиционеры в корзинах
        if r not in sk and RND.random()<.2:
            u=.09 if RND.random()<.5 else .91
            with made(SILVER):f.box(u-.4/L,u+.4/L,G+r*FL+.62,G+r*FL+1.2,.05,.45)
def flatbal(a,b,G,n,arcs):   # плоская середина корпуса 208: окно, у арок — выпуклые балкончики
    win(a,b,G,n,'w2',());f=Face(a,b,G,G+n*FL);L=math.dist(a,b)
    for r in arcs:
        for k in(0,1):
            with made(PLASTER):[f.box(.5-w/2/L,.5+w/2/L,G+(r+k)*FL-.2,G+(r+k)*FL+.95,o,o+.35) for w,o in((3.4,0),(2.6,.35),(1.6,.7))]
def bay(a,b,G,n):   # полукруглый эркер: шесть граней, на средних окна
    a,b=P2(a),P2(b);d=b-a;L=np.hypot(*d);d/=L;nr=np.array([d[1],-d[0]]);h=1.35;R=(L*L/4+h*h)/2/h;m=a+d*L/2+nr*(h-R);t0=math.asin(L/2/R);N=6
    p=[m+R*(d*math.sin(t)+nr*math.cos(t)) for t in np.linspace(-t0,t0,N+1)];T1=G+n*FL
    for j,(u,v) in enumerate(zip(p[:-1],p[1:])):
        f=Face(u,v,G,T1);l=f.L
        if j in(0,N-1):face(f,0,1,G,T1,0)
        else:
            e=.0
            for r in range(n):
                z=G+r*FL;face(f,0,1,z,z+.86,0);face(f,0,1,z+2.45,z+FL,0)
                with made(PANE):face(f,0,1,z+.86,z+2.45,-.12)
            for q,s in(((0,.16),j==1),((.84,1),j==N-2)):
                if s:face(f,*q,G,T1,0)
            with made(WHITE):face(f,0 if j>1 else .16,.05/l+(0 if j>1 else .16),G,T1,-.08)
        for r in range(1,n+1):belts(u,v,G+r*FL)
        with made(PLASTER):strip(u,v,G-.5,G+.45,.2);strip(u,v,T1+.4,T1+1.5,.12);strip(u,v,T1+1.5,T1+1.75,.35)
    q=orient(Polygon([*map(tuple,p)]));flat(q,T1+1.5);flat(q,G-.5,False)
def octo(u,z,r):return Polygon([(u+r*math.cos(t),z+r*math.sin(t)) for t in np.arange(8)*np.pi/4+np.pi/8])
def screen(a,b,G,lo,hi,top,side=1):
    """решётка лоджий: два ряда отверстий на этаж, пилястры, полукруглый верх над крышей; lo, hi — этажи, top — арка наверху"""
    L=math.dist(a,b);f=Face(a,b,G,G+hi*FL);z0,z1=G+lo*FL,G+hi*FL;w=L-.5;m=max(2,round((w-.7)/1.36));st=(w-.9)/m;O=1.05;c=L/2
    face(f,0,1,z0,z1,0)
    with made(PANE):face(f,.06,.94,z0,z1+(1. if top else 0),.06)
    g=box(c-w/2,z0,c+w/2,z1+(.9 if top else 0))
    if top:
        h=1.5;R=(w*w/4+h*h)/2/h;g=g.union(Point(c,z1+.9+h-R).buffer(R,quad_segs=10).intersection(box(c-w/2,z1+.85,c+w/2,z1+4)))
    n=int(round((z1-z0)/FL*2));holes=[octo(c-w/2+.45+(k+.5)*st,z0+(r+.5)*FL/2,min(.58,st*.43)) for r in range(n) for k in range(m)]
    if top:holes+=[octo(c+(k-.5*(m-2))*st,z1+.85,min(.5,st*.4)) for k in range(m-1)]
    with made(WHITE):
        pan(a,b,g.difference(U(holes)),O-.22,O)
        for u in(c-w/2,c+w/2):f.box((u-.2)/L,(u+.2)/L,z0-.3,z1+.9,0,O+.22)
        for r in range(lo,hi+1):f.box((c-w/2)/L,(c+w/2)/L,G+r*FL-.14,G+r*FL+.1,.0,O-.22)
        if top:   # свод за аркой
            q=[(x,z) for x,z in g.exterior.coords if z>z1+.85];q=sorted(set(q))
            for s,t in zip(q[:-1],q[1:]):quad(f.at(s[0]/L,s[1],O),f.at(t[0]/L,t[1],O),f.at(t[0]/L,t[1],-1.6),f.at(s[0]/L,s[1],-1.6))
    for r in range(lo,hi):   # перила лоджий за нижним рядом отверстий и боковые балкончики
        face(f,(c-w/2)/L,(c+w/2)/L,G+r*FL,G+r*FL+1.05,O-.45)
        with made(PLASTER):
            for u in((c-w/2-.95,c-w/2-.2),(c+w/2+.2,c+w/2+.95)):f.box(u[0]/L,u[1]/L,G+r*FL-.15,G+r*FL+.9,0,.85)
def base(a,b,LO,G,mt,shop=True):   # нижний ярус: тёмный камень или стена, витрины, белый козырёк
    L=math.dist(a,b);g=max(Z(*a),Z(*b));H=[]
    if L>2.6 and shop:
        w=min(L*.36,1.7);n=1 if G-g<6.6 else 2;h=(G-1.-g)/n
        H=[box(L/2-w,g+k*h+(.35 if k==0 else .9),L/2+w,g+(k+1)*h-.35) for k in range(n)]
    with made(mt):wall(a,b,LO,G,H,.4)
    f=Face(a,b,LO,G)
    for q in H:x0,y0,x1,y1=q.bounds;[f.box((u-.05)/L,(u+.05)/L,y0,y1,-.35,-.25) for u in(x0+(x1-x0)/3,x1-(x1-x0)/3)]
    with made(PLASTER):strip(a,b,G-.55,G+.15,.75);strip(a,b,G+.15,G+.4,.35)
def tower(c,G,n,LO,r=3.4,stone=AUTO):
    """круглая угловая башенка: пояса, узкие окна, на верхних этажах высокие белые рамы, плоский карниз"""
    N=14;p=[(c[0]+r*math.cos(t),c[1]+r*math.sin(t)) for t in np.arange(N+1)*2*np.pi/N];T1=G+n*FL+1.
    for j,(a,b) in enumerate(zip(p[:-1],p[1:])):
        L=math.dist(a,b);H=[box(.3,G+k*FL+.86,L-.3,G+k*FL+2.45) for k in range(n) if k not in(11,12)]+[box(.3,G+11*FL+.8,L-.3,G+13*FL-.6)] if j%2==0 else []
        wall(a,b,G,T1,H,.2)
        with made(stone):wall(a,b,LO,G)
        for k in range(1,n+1):
            if k!=12 or j%2:belts(a,b,G+k*FL)
        if j%2==0:
            with made(PLASTER):pan(a,b,box(.08,G+11*FL+.55,L-.08,G+13*FL-.4).difference(H[-1]),0,.12)
        with made(PLASTER):strip(a,b,G-.55,G+.4,.45);strip(a,b,T1-.2,T1+.5,.2);strip(a,b,T1+.5,T1+.8,.5)
    flat(Polygon(p),T1+.3)
ROW='w3 bay w2 scr w2 bay w3'.split();FLAT='w2 bal w2 scr w2 bal w2'.split()
def row(L,kinds):   # длины осей: решётка и эркеры постоянной ширины, окна делят остаток
    k=[SCR if q=='scr' else BAY if q in('bay','bal') else 0 for q in kinds];w=(L-sum(k))/k.count(0);return[q or w for q in k]
def cells(line,kinds):
    s=np.r_[0,np.cumsum(row(line.length,kinds))];p=[line.interpolate(v).coords[0][:2] for v in s];return[(a,b,k) for a,b,k in zip(p[:-1],p[1:],kinds)]
def block(ring,n,up=4.1,mats=None,deck=True,lattice=False,low=(),arcs=(11,),G=None):
    """секция: ring — оси (a, b, вид, сторона) по контуру; party — общая стена с соседней секцией"""
    p=Polygon([a for a,*_ in ring])
    if not p.exterior.is_ccw:ring=[(b,a,*q) for a,b,*q in ring[::-1]];p=Polygon([a for a,*_ in ring])
    out_=[(a,b) for a,b,k,_ in ring if k!='party'];g=[Z(*a) for e in out_ for a in e];LO=min(g)-1.5;G=G or max(g)+up;R=G+n*FL;mats=mats or {}
    for a,b,k,s in ring:
        if k=='party':wall(a,b,R-5*FL,R+1.);continue
        mt=mats.get(s,AUTO);base(a,b,LO,G,mt)
        A=[*low,*arcs]
        if k=='scr':
            if not low:screen(a,b,G,0,n,True)
            else:   # у скруглённой башни: арки, решётка, арки, короткая решётка, арки
                m=(P2(a)+P2(b))/2
                for u,v in((a,tuple(m)),(tuple(m),b)):
                    for r in(0,11,15):
                        L=math.dist(u,v);q=arch(L/2,G+r*FL+.75,1.5,4.75,0);wall(u,v,G+r*FL,G+(r+2)*FL,[q],.28);f=Face(u,v,G,R);frames(f,L,L/2-.75,L/2+.75,G+r*FL+.75,G+r*FL+4.5,2,[G+r*FL+k_ for k_ in(1.9,3.1,4.2)]);belts(u,v,G+(r+2)*FL)
                        with made(PLASTER):pan(u,v,arch(L/2,G+r*FL+.5,2.3,5.5,0).difference(q),0,.16)
                screen(a,b,G,2,11,False);screen(a,b,G,13,15,False)
        elif k=='bay':
            bay(a,b,G,n)
        elif k=='bal':flatbal(a,b,G,n,arcs)
        else:win(a,b,G,n,k,A)
        with made(PLASTER):strip(a,b,R+.4,R+1.,.12);strip(a,b,R+1.,R+1.3,.45)
    roof(p,R+.1,1.15,.4)
    c=p.centroid;q=p.minimum_rotated_rectangle.exterior.coords;e=max(((q[0],q[1]),(q[1],q[2])),key=lambda e:math.dist(*e));an=math.degrees(math.atan2(e[1][1]-e[0][1],e[1][0]-e[0][0]))
    if lattice:   # решётчатый шатёр на крыше: стойки, кольцо и рёбра к мачте
        z=R+.1
        with made(METAL):
            for t in np.arange(8)*np.pi/4:
                u=np.array([math.cos(t),math.sin(t)]);x=(c.x+u[0]*5.2,c.y+u[1]*5.2);beam([*x,z],[*x,z+2.6],.22);beam([*x,z+2.6],[c.x,c.y,z+5.2],.2);t2=t+np.pi/4;y=(c.x+5.2*math.cos(t2),c.y+5.2*math.sin(t2));beam([*x,z+2.6],[*y,z+2.6],.18)
                x,y=[(c.x+2.6*math.cos(k),c.y+2.6*math.sin(k)) for k in(t,t2)];beam([*x,z+3.9],[*y,z+3.9],.15)
            beam([c.x,c.y,z],[c.x,c.y,z+7.5],.25)
    elif deck:   # светлая надстройка технического этажа с пологим сводом
        d=np.array([math.cos(math.radians(an)),math.sin(math.radians(an))]);v=np.array([-d[1],d[0]]);l,w=min(12.5,p.area/45),9.;o=P2((c.x,c.y));z=R+.1;t=np.linspace(-1,1,9);X=[(w/2*s,z+2.1+1.1*(1-s*s)) for s in t]
        with made(WHITE):
            ext(rect(c.x,c.y,l,w,an),z,z+2.1)
            for (a,za),(b,zb) in zip(X[:-1],X[1:]):quad([*(o+d*l/2+v*a),za],[*(o+d*l/2+v*b),zb],[*(o-d*l/2+v*b),zb],[*(o-d*l/2+v*a),za])
            for s in(-1,1):e=[[*(o+d*s*l/2+v*a),za] for a,za in X];T([[e[0],e[k],e[k+1]][::s] for k in range(1,8)])
        for s in(-1,1):x=o+d*s*(l/2+2.6)+v*3;ext(rect(*x,2.6,2.,an),z,z+1.7)
        hvac(*(o-d*(l/2+2.4)-v*3),1.6,2.8,1.3,an,z)
    return G,R,LO
def chain(P):return LineString(P)
def cut_(l,a,b):
    from shapely.ops import substring
    return substring(l,l.project(Point(a)),l.project(Point(b)))
def house(id,name,W,E,marks,n=15,kW=None,kE=None,towers=(),up=4.1,mats=None,ends=('w3 w2 w3','w3 w2 w3'),extra=None,finish=True,also=()):
    """корпус: W и E — стены с севера на юг, marks — границы секций [(точка на W, точка на E), …], towers — [(центр, номер секции)]"""
    q=[*W,*E];C[:]=[round(np.mean([v[0] for v in q]),1),round(np.mean([v[1] for v in q]),1)];w,e=chain(W),chain(E);M=[(W[0],E[0]),*marks,(W[-1],E[-1])];lev=[]
    for i,((a,b),(c,d)) in enumerate(zip(M[:-1],M[1:])):
        last=i==len(M)-2;ring=[(*q,'W') for q in cells(cut_(w,a,c),(kW or {}).get(i,ROW))]
        for (u,v),yes,k in(((ring[-1][1],cut_(e,b,d).coords[-1]),last and ends[1],ends[1]),):ring+=[(*q,'S') for q in cells(LineString([u,v]),k.split())] if yes else [(u,v,'party','S')]
        ring+=[(*q,'E') for q in cells(cut_(e,b,d).reverse(),(kE or {}).get(i,ROW))]
        u,v=ring[-1][1],ring[0][0];ring+=[(*q,'N') for q in cells(LineString([u,v]),ends[0].split())] if i==0 and ends[0] else [(u,v,'party','N')]
        lev.append(block(ring,n,up,mats))
    for c,i in towers:tower(c,lev[i][0],n,lev[i][2],stone=(mats or {}).get('E',AUTO) if c[0]>C[0] else (mats or {}).get('W',AUTO))
    if extra:extra(lev)
    if finish:done(id,name,*C,also=list(also))
def apse(O,eu,ev,J,k=1.08,up=4.1,mats=None):
    """скруглённая башня в 17 жилых этажей: O — угол у двора, eu — наружу вдоль дома, ev — к улице, J — стык с соседней секцией со стороны улицы"""
    O,eu,ev=map(P2,(O,eu,ev));X=lambda v,u:tuple(O+eu*u+ev*v*k);R=[(*q,'yard') for q in cells(LineString([X(0,0),X(0,24)]),['w2','scr','w3','w3','w3'])]
    R+=[(*q,'end') for q in cells(LineString([X(0,24),X(12,25)]),['w2','scr','w2'])];A=[X(12+12*math.sin(t),13+12*math.cos(t)) for t in np.linspace(0,np.pi/2,6)];R+=[(a,b,'w2','round') for a,b in zip(A[:-1],A[1:])]
    R+=[(*q,'street') for q in cells(LineString([A[-1],X(23,8.5),J]),['w2','scr','w2'])];R.append((J,X(0,0),'party','x'));return block(R,17,up,mats,lattice=True,low=(0,),arcs=(11,15))
NM='ЖК «Шахристан», Навои, '
S_={'W':AUTO,'E':STONE,'S':STONE,'N':AUTO};V_={'W':STONE,'E':AUTO,'street':STONE,'round':STONE,'end':STONE}
END='w3 w3 w3 scr w2 bay w3'.split();TIP='w3 bay w2 scr w3 w3 w3'.split()   # у угловой башенки эркера нет
# 208/1 и 208/2 вдоль реки
house('w437276063',NM+'208/1',[(-532.6,666.2),(-530.2,658.9),(-527.6,650.6),(-523.1,642.4),(-520.9,639.1),(-516.3,632),(-513.9,628.2),(-506.5,616),(-502.4,608.2),(-498.6,600.6),(-489,584.7)],
    [(-513.5,668.1),(-510.5,660),(-507,652.6),(-500.4,642.2),(-490.6,625.7),(-484.9,614.4),(-474.9,597.7),(-470.7,590.7)],[((-518.6,635.5),(-502.5,645.5)),((-502.7,608.5),(-486.5,618))],kE={0:END},kW={2:TIP},towers=[((-514.6,671.4),0),((-486.8,581.7),2)],mats=S_)
house('w437276351',NM+'208/2',[(-472.2,565.8),(-467,559.4),(-458,548.4),(-454.8,544.2),(-450.6,537.8),(-447.2,533.8),(-438.6,523),(-435.4,519),(-430.2,512.8),(-427,509.6),(-422.2,502.6),(-418.8,495.6)],
    [(-455,574),(-443.4,560.4),(-436,549.6),(-424,535.4),(-415.4,525.6),(-407.6,515.4),(-403.6,507.4),(-400,500.4)],[((-453,541),(-437.8,553)),((-432.8,516),(-418,528.6))],kE={0:END},kW={2:TIP},towers=[((-457.8,577.6),0),((-417,492.4),2)],mats=S_)
# 208/8: четыре секции и скруглённая башня на Торайгырова
W=[(-413.8,471.6),(-410.2,464),(-404.6,452.6),(-402.6,448),(-401,441.4),(-399.4,436.4),(-396.2,423.4),(-395,419),(-392,412),(-390.6,407.2),(-387.4,394.6),(-386,389.4),(-383.6,382.8),(-382.4,377.8),(-378.8,364.4),(-377.4,359.4),(-374.6,350)]
E_=[(-395.8,476.6),(-389,466.8),(-386.6,457.8),(-385,453.4),(-383,446),(-377.8,428.4),(-376.4,424),(-374,416.8),(-372.8,412.6),(-369.4,398.8),(-368,394.4),(-365.8,387),(-360.6,368.8),(-359,364),(-357,358)]
house('w437276293',NM+'208/8',W,E_,[((-401.8,444.6),(-384,450)),((-393.5,415.4),(-375.2,420.6)),((-384.8,386),(-366.9,390.8))],kE={0:END},towers=[((-397.8,479.6),0)],mats=S_,ends=('w3 w2 w3',''),
    extra=lambda lev:apse((-379.4,348.3),(.3,-.954),(.954,.3),(-357,358),mats={'street':STONE,'round':STONE,'end':STONE}))
# 208/6: скруглённая башня на севере и две секции вдоль Навои
house('w437276301',NM+'208/6',[(-546.1,408.1),(-530,353.6)],[(-527.6,413.3),(-520,384),(-510.9,354.4)],[((-538,380.8),(-519.8,383.6))],kW={1:TIP},towers=[((-529.4,349.7),1)],mats=V_,ends=('','w2 w2 w3'),
    extra=lambda lev:apse((-523.5,414.8),(-.254,.967),(-.967,-.254),(-546.1,408.1),mats=V_))
# 208: изогнутый корпус вдоль Навои; средние секции плоские, эркеры — на северной и южной
def annex(lev):   # одноэтажная пристройка с террасой у северной секции
    q=orient(Polygon([(-604,632),(-601.8,619.6),(-596.4,607.6),(-594.6,595),(-585,594),(-590.8,614),(-600,632)]));z=max(Z(*v) for v in q.exterior.coords)+3.8
    with made(STONE):side(q,z-9,z)
    roof(q,z,1.,.35)
house('w700481068',NM+'208',[(-601,634),(-590.8,615),(-582.6,587),(-582,558),(-579,527)],[(-590.8,649.7),(-573.5,622),(-564.4,588.5),(-561.5,557.5),(-555.5,528)],[((-592,617.2),(-573.2,621)),((-582.6,587),(-564.4,588.5)),((-582,558),(-561.5,557.5))],
    kW={0:END,1:FLAT,2:FLAT,3:'w2 bal w2 scr w2 bay w3'.split()},kE={2:'w2 bay w2 scr w2 bal w2'.split()[::-1],3:FLAT},towers=[((-603,637.6),0)],mats=V_,extra=annex,ends=('w3 w2 w3',''))
house('w700481069',NM+'208/3',[(-579,527),(-567.5,489.8)],[(-555.5,528),(-547,496.5)],[],kE={0:FLAT},mats=V_,ends=('',''))
C[:]=[-550.9,480.9];apse((-541.5,496.5),(.216,-.976),(-.976,-.216),(-567.5,489.8),mats=V_);done('w700481070',NM+'208/5',*C)
# 208/4: одна секция посреди двора
house('w437276304',NM+'208/4',[(-504.9,517.5),(-503,509.4),(-500,496),(-497.7,486.4)],[(-487.4,521.6),(-485.4,513.6),(-482.4,499.4),(-480.2,490.8)],[])
# 208/7: две секции и двухэтажные крылья детского сада на восток
def wings(lev):
    b=Polygon([(-472.6,438),(-456.4,376.6),(-438.4,380),(-455,442)])
    for g in pp(fp('w437276347').buffer(0).difference(b.buffer(.6,join_style=2))):
        if g.area<60 or g.centroid.x<-455:continue
        g=orient(g.simplify(.3));zs=[Z(*v[:2]) for v in g.exterior.coords];z=max(zs)+8.4;glazing(g.buffer(-.4,join_style=2),min(zs)-1,z-.2)
        for a,b_ in edges(g):
            L=math.dist(a,b_);m=max(1,round(L/4.2));st=L/m;g0_=max(Z(*a),Z(*b_));wall(a,b_,min(zs)-1.5,z,[box((k+.27)*st,g0_+.9+3.7*r,(k+.73)*st,g0_+3.1+3.7*r) for k in range(m) for r in(0,1)] if L>3 else [],.35)
            with made(PLASTER):strip(a,b_,z-1.,z+.1,.25);strip(a,b_,z+.1,z+.4,.55)
        roof(g,z,.7,.35)
house('w437276347',NM+'208/7',[(-472.6,438),(-470.6,430),(-467.2,416.8),(-463.8,404.4),(-459,386.2),(-456.4,376.6)],[(-455,442),(-447.4,412.5),(-438.4,380)],[((-466,411),(-447.4,412.5))],extra=wings)
