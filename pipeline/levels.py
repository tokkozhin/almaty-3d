"""Дороги на двух уровнях по всему городу: эстакады, путепроводы, надземные переходы и тоннели из OSM → data/levels.json.
Запуск: python district.py roads — оси и ширины даёт roads.py; дальше результат берёт zone_ground.py. Высоты и уклоны оценочные: в OSM есть только «мост» и «слой».
viaducts: [ширина, пешеходный, ступени, [[x, y, высота над землёй], …], полосы]; полосы — [всего, вперёд, односторонняя, возраст покрытия]; cut: {id линии: [[от, до], …]} — эти куски на земле не рисуются;
tunnels: [ширина, глубина, рампа, крытая часть, рампа, полосы];
cuttings: сооружения со своим профилем (corridor.py) — [[x, y, z полотна, вид, полуширина], …], номера точек с опорами; profiles: {id линии: [[путь, высота над землёй], …]}."""
import boot
import json,math,pickle,collections,glob,heapq,runpy,sys
import numpy as np
from shapely import transform,prepare
from shapely.geometry import LineString,Point,box
from shapely.ops import substring
from shapely.strtree import STRtree
from zoneinfo import xy
import corridor
TYPICAL=dict(motorway=14,trunk=13,primary=11,secondary=9,tertiary=7,unclassified=5.5,residential=5,living_street=4.5,service=4,motorway_link=6,trunk_link=6,primary_link=5.5,secondary_link=5.5,tertiary_link=5)
FOOT=('footway','path','steps','cycleway','pedestrian')
ROAD_H,RAIL_H,FOOT_H=6.,7.2,5.8      # просвет под мостом вместе с плитой
FORCE={}      # линия → высота: подъезд сам над дорогой не проходит, но поднят
# эстакада вылетов аэропорта: высота, длина пандуса с каждого конца; тротуар повторяет её полотно. Всё остальное вокруг (парковка, петля, выезд)
# лежит на земле: иначе высота расходится по общим узлам на парковочные ряды. Мосты к Т2 и переход к Т1 — в моделях зоны airport
DECK={1387592720:(5.6,70,1387592774)};LEVEL0=[(9560,15985,9760,16345),
    (55,115,165,243)]   # паркинг MEGA: проезды лежат на плите, плиту и пандус к Левитана рисует districts/bostandyk/models/mega.py
def by_hand():
    """тоннели, описанные вручную: TUNNELS в districts/<район>/site/<лист>.py → {id линии: длина рампы или None, если линия вся под землёй}"""
    o={}
    for f in sorted(glob.glob('districts/*/site/*.py')):
        if 'TUNNELS' in open(f).read():
            for t,a,b,_,_,l in runpy.run_path(f).get('TUNNELS',[]):o[t]=(None,None);o[a]=(t,l);o[b]=(t,l)
    return o
def side_by_side(tun):
    """Две рампы одной улицы часто сходятся в OSM на общую ось. На деле они идут рядом: раздвигаем оси, чтобы стенка одной не резала полотно другой."""
    R=[(t,k,LineString(t[k])) for t in tun for k in(2,4)];n=0
    for a,(ta,ka,A) in enumerate(R):
        for tb,kb,B in R[a+1:]:
            if ta is tb or math.dist(ta[ka][0],tb[kb][0])<1:continue      # тоннель делится под землёй: въезд у веток общий
            d=A.distance(B);need=(ta[0]+tb[0])/2+.5
            if d>=need*.75:continue
            ca,cb=(math.atan2(g.coords[-1][1]-g.coords[0][1],g.coords[-1][0]-g.coords[0][0]) for g in(A,B))
            if math.cos(ca-cb)<.8:continue      # только попутный спуск: встречные рампы соседних тоннелей лежат на одной полосе
            pa,pb=ta[ka][0],tb[kb][0];side=1 if -math.sin(ca)*(pa[0]-pb[0])+math.cos(ca)*(pa[1]-pb[1])>0 else -1
            def push(g,other,s):
                m=max(3,round(g.length/3));P=[]
                for i in range(m+1):
                    u=g.length*i/m;p=g.interpolate(u);e,f=g.interpolate(max(0,u-2)),g.interpolate(min(g.length,u+2));l=math.hypot(f.x-e.x,f.y-e.y) or 1;nx,ny=-(f.y-e.y)/l*s,(f.x-e.x)/l*s
                    q=other.interpolate(other.project(p));gap=(p.x-q.x)*nx+(p.y-q.y)*ny
                    o=min(need/2,max(0,(need-gap)/2))*min(1,u/8);P.append([round(p.x+nx*o,2),round(p.y+ny*o,2)])
                return P
            ta[ka],tb[kb]=push(A,B,side),push(B,A,-side);n+=1
    return n
def main(LN):
    HAND=by_hand();OWN={*corridor.ROADS,*corridor.WALKS,*corridor.LINKS};MANUAL=set(HAND)|OWN      # OWN — сооружение со своим профилем: corridor.py
    O=pickle.load(open('data/all/osm.pkl','rb'));C=transform(pickle.load(open('data/all/adm.pkl','rb'))['city'],lambda c:np.c_[xy(c[:,0],c[:,1])]).buffer(3000);prepare(C)
    import roads;WD=roads.csv_widths()[0];paint=lambda i:[*LN[i]['lanes'][:2],int(LN[i]['lanes'][2]),4] if i in LN else [1,1,1,4]   # полосы идут по ходу линии
    W={};at=collections.defaultdict(list)
    for i,t,p in O['way']:
        h=t.get('highway');rail=t.get('railway') in('rail','light_rail','narrow_gauge')
        if len(p)<2 or t.get('area')=='yes' or not(h in TYPICAL or h in FOOT or rail):continue
        g=LN[i]['g'] if i in LN else LineString([xy(a,b) for _,a,b in p])
        if g.length<.5 or not C.contains(Point(g.coords[0])):continue
        n=LN[i]['n'] if i in LN else [q[0] for q in p];W[i]=(t,g,n)
        for k in{n[0],n[-1],*n}:at[k].append(i)
    car=lambda i:W[i][0].get('highway') in TYPICAL
    bridge=lambda i:W[i][0].get('bridge','no')!='no' and 'highway' in W[i][0]
    level=lambda i:int(W[i][0].get('layer','1' if bridge(i) else '-1' if W[i][0].get('tunnel')=='yes' else '0').split(';')[0]) if W[i][0].get('layer','0').lstrip('-').split(';')[0].isdigit() else 0
    I=list(W);T=STRtree([W[i][1] for i in I]);width=lambda i:LN[i]['w'] if i in LN else WD.get(i,TYPICAL.get(W[i][0].get('highway'),2.6))
    # цепочки мостов: соседние отрезки одного моста
    chain={}
    for i in W:
        if not bridge(i) or i in chain:continue
        q=[i];chain[i]=i
        while q:
            a=q.pop()
            for k in(W[a][2][0],W[a][2][-1]):
                for b in at[k]:
                    if b not in chain and bridge(b) and car(b)==car(a):chain[b]=i;q.append(b)
    groups=collections.defaultdict(list)
    for a,b in chain.items():groups[b].append(a)
    out=[];cut=collections.defaultdict(list);stat=collections.Counter();done_=set();HP={}   # HP: линия → высота в метрах пути
    def turn(i,node,j):   # угол излома при переходе с i на j в общем узле
        def d(k,away):
            g,n=W[k][1],W[k][2];m=min(12,g.length);a,b=(g.coords[0],g.interpolate(m)) if n[0]==node else(g.coords[-1],g.interpolate(g.length-m));b=b.coords[0];return math.atan2(b[1]-a[1],b[0]-a[0])+(0 if away else math.pi)
        a=(d(j,1)-d(i,0)+math.pi)%(2*math.pi)-math.pi;return abs(math.degrees(a))
    def profile(i,f,steps=None):   # f(s) — высота в метрах пути; кусок выше 5 см уходит в эстакаду
        if i in done_:return
        done_.add(i);HP[i]=f;g=W[i][1];S=sorted({0.,g.length,*np.arange(0,g.length,6.),*(g.project(Point(c)) for c in g.coords)});P=[(s,f(s)) for s in S];run=[]
        for s,h in P+[(None,0)]:
            if s is not None and h>.05:run.append((s,h));continue
            if run:
                a,b=run[0][0],run[-1][0];lo=max([q for q,_ in P if q<a],default=a);hi=min([q for q,_ in P if q>b],default=b);R=([(lo,0.)] if lo<a else [])+run+([(hi,0.)] if hi>b else [])
                if R[-1][0]-R[0][0]>1:
                    pts=[[*(round(v,2) for v in g.interpolate(q).coords[0]),round(k,2)] for q,k in R];t=W[i][0];out.append([width(i),not car(i),t.get('highway')=='steps' if steps is None else steps,pts,paint(i)]);cut[i].append([round(R[0][0],2),round(R[-1][0],2)])
                run=[]
    # ---- пересечения моста с тем, что под ним. Общий узел — не пересечение, но съезд, который петлёй уходит под свой же мост, считается
    def under(G,foot):
        S=set(G);R=[]
        for i in G:
            g=W[i][1]
            for j in T.query(g,predicate='intersects'):
                b=I[j]
                if b in S or level(b)>=max(1,level(i)) or W[b][0].get('tunnel')=='yes' or W[b][0].get('highway') in FOOT:continue
                x=g.intersection(W[b][1]);common=[Point(W[b][1].coords[W[b][2].index(k)]) for k in set(W[b][2])&set(W[i][2])]
                for q in getattr(x,'geoms',[x]):
                    q=q.centroid
                    if not any(q.distance(c)<3 for c in common):R.append((i,b,g.project(q),W[b][1].project(q),'railway' in W[b][0]))
        return R
    ease=lambda u:(lambda t:t*t*(3-2*t))(min(1,max(0,u)))      # плавные переломы
    # ---- автомобильные: одна высота в каждом узле графа, поэтому мост, съезды и улицы сходятся без ступенек.
    # Доля высоты = путь до земли / (путь до земли + путь до верха); земля — нижняя дорога, перекрёсток в одном уровне или конец спуска
    X=[x for G in groups.values() if car(G[0]) for x in under(G,False) if x[0] not in DECK and x[0] not in OWN]
    force=[i for i in FORCE if i in W and car(i)]
    ends_={i:W[i][1].length for i in W if car(i)}
    deep={i for i in ends_ if W[i][0].get('tunnel')=='yes' and i not in OWN};pit={k for i in deep for k in(W[i][2][0],W[i][2][-1])}   # дорога в тоннель на эстакаду не поднимается
    N={}                          # линия → [(путь, узел)]
    near_=STRtree([W[i][1].interpolate(s) for i,_,s,_,_ in X]+[W[i][1].centroid for i in force])
    extra=collections.defaultdict(list)
    for q,(i,b,s,r,rail) in enumerate(X):
        extra[i].append((s,('x',q)))
        if car(b):extra[b].append((r,('y',q)))
    for i in force:extra[i].append((W[i][1].length/2,('f',i)))
    adj=collections.defaultdict(list);pos_={}
    for i in ends_:
        g=W[i][1]
        if i in deep or i in OWN:continue
        if not len(near_.query(g,predicate='dwithin',distance=420)):continue
        acc=0;c=list(g.coords);L=[(0.,W[i][2][0])]
        for k in range(1,len(c)):acc+=math.dist(c[k-1],c[k]);L.append((acc,W[i][2][k]))
        L+=[(s,('s',i,s)) for s in np.arange(6,g.length-2,6.)]+extra[i];L.sort(key=lambda q:q[0]);N[i]=L
        for (s,u),(r,v) in zip(L,L[1:]):
            d=r-s;w=d*(.4 if bridge(i) else 1);adj[u].append((v,w,d));adj[v].append((u,w,d))      # по самому мосту высота теряется медленнее
    def spread(src,lim):
        D={k:0. for k in src};q=[(0.,n,k) for n,k in enumerate(src)];n=len(q);heapq.heapify(q)
        while q:
            d,_,u=heapq.heappop(q)
            if d>D[u]:continue
            for v,w,_ in adj[u]:
                e=d+w
                if e<lim and e<D.get(v,1e9):D[v]=e;n+=1;heapq.heappush(q,(e,n,v))
        return D
    tops=[(('x',q),(RAIL_H if x[4] else ROAD_H),(width(x[1]) if car(x[1]) else 5)/2+4) for q,x in enumerate(X)]+[(('f',i),FORCE[i],W[i][1].length*.4) for i in force]
    LEN=lambda H:min(210,H*21);reach=[spread([k],LEN(14)+m) for k,_,m in tops]
    low_={('y',q) for q,x in enumerate(X) if car(x[1]) and not bridge(x[1]) and x[1] not in FORCE}
    # перекрёсток в одном уровне: к мосту примыкает улица под углом
    cross=set()
    for k in {n for i in N for n in W[i][2]}:
        J=[b for b in at[k] if car(b)]
        if len(J)<2 or any(bridge(b) for b in J):continue
        E=[b for b in J if k in(W[b][2][0],W[b][2][-1])];thru=[b for b in J if b not in E]
        side_=[b for b in E if W[b][0].get('highway')!='service' and not W[b][0]['highway'].endswith('_link') and all(turn(c,k,b)>45 for c in E if c!=b)]
        if len(thru)>1 or(len(J)>2 and side_) or(thru and side_):cross.add(k)
    dead={W[i][2][e] for i in N for e in(0,-1) if len([b for b in at[W[i][2][e]] if car(b)])==1 and W[i][0]['highway']=='service'}   # тупик у дома стоит на земле
    hgt={};HT=[t[1] for t in tops]
    for it in range(9):
        Dt={}
        for (k,_,m),R,H in zip(tops,reach,HT):
            for u,d in R.items():
                d=max(0,d-m)
                if d<LEN(H):Dt.setdefault(u,[]).append((d,H))
        best={u:min(L) for u,L in Dt.items()}
        top0={u for u,(d,_) in best.items() if d==0}
        gnd=({k for k in pit if k in best}|{k for k in dead if best.get(k,(0,))[0]>4}|{k for k in low_ if best.get(k,(99,))[0]>=45}|{k for k in cross if k in best and best[k][0]>=60}|{v for u in best for v,_,_ in adj[u] if v not in best})-top0
        Dg=spread(list(gnd),1e4) if gnd else {}
        hgt={}
        for u,L in Dt.items():
            d=best[u][0];g=Dg.get(u,1e4);w=[1/(a+.5)**2 for a,_ in L];hgt[u]=ease(g/(g+d) if g+d else 1)*sum(a*b[1] for a,b in zip(w,L))/sum(w)
        new=[max(HT[q],hgt.get(('y',q),0)+(RAIL_H if x[4] else ROAD_H)) if q<len(X) else HT[q] for q,x in enumerate(X+force)]
        if max([abs(a-b) for a,b in zip(new,HT)] or [0])<.1:break
        HT=[min(v,19.) for v in new]
    # предел уклона 8 %: крутой съезд удлиняется, но у нижней дороги высота растёт не быстрее 16 %, иначе пропадёт просвет
    lift=dict(hgt);q=[(-h,n,u) for n,(u,h) in enumerate(hgt.items()) if h>.05];n=len(q);heapq.heapify(q);low_=(low_|dead)&gnd;Dl=spread(list(low_),200) if low_ else {}
    while q:
        h,_,u=heapq.heappop(q);h=-h
        if h<lift.get(u,0)-1e-9:continue
        for v,_,d in adj[u]:
            e=h-.08*d
            if v in Dl:e=min(e,hgt.get(v,0.)+.16*Dl[v])
            if e>lift.get(v,0.)+.01:lift[v]=e;n+=1;heapq.heappush(q,(-e,n,v))
    hgt=lift
    for i,(H,R,walk) in DECK.items():
        g=W[i][1];f=lambda s,L=g.length,H=H,R=R:H*ease(min(s,L-s)/R);profile(i,f)
        if walk in W:profile(walk,lambda s,g=g,w=W[walk][1],f=f:f(g.project(w.interpolate(s))))
    done_.update(i for i in W if any(W[i][1].intersects(box(*b)) for b in LEVEL0) and 'railway' not in W[i][0])
    done_.update(OWN,corridor.GROUND)
    for i,L in N.items():
        S=[s for s,_ in L];Z=[hgt.get(u,0.)*ease((hgt.get(u,0.)-.25)/.9) for _,u in L]   # горбик ниже 25 см остаётся на земле
        if max(Z)>.05:profile(i,lambda s,S=S,Z=Z:float(np.interp(s,S,Z)))
    stat['автомобильных пересечений']=len(X)
    # ---- пешеходные: тротуар вдоль эстакады идёт вровень с ней, отдельный мост — полка с лестницами на концах
    decks=[i for i in HP];DT=STRtree([W[i][1] for i in decks])
    def beside(i):   # высота соседнего полотна, если линия идёт вдоль него
        g=W[i][1];n=max(3,int(g.length/6));S=[g.length*k/n for k in range(n+1)];Z=[];ok=0
        for s in S:
            p=g.interpolate(s);J=[decks[j] for j in DT.query(p.buffer(16)) if W[decks[j]][1].distance(p)<width(decks[j])/2+6];b=min(J,key=lambda j:W[j][1].distance(p),default=None);r=None if b is None else W[b][1].project(p)
            q=None if b is None else W[b][1].interpolate(min(W[b][1].length,r+1)),W[b][1].interpolate(max(0,r-1)) if b is not None else None
            if b is not None:
                u=np.subtract(q[0].coords[0],q[1].coords[0]);e=np.subtract(g.interpolate(min(g.length,s+1)).coords[0],g.interpolate(max(0,s-1)).coords[0]);ok+=abs(u@e)>.8*np.hypot(*u)*np.hypot(*e)
            Z.append(HP[b](r) if b is not None else 0.)
        return (S,Z) if ok>=.7*(n+1) and max(Z)>.3 else None
    for i in W:
        if W[i][0].get('highway') in FOOT and W[i][0]['highway']!='steps' and len(DT.query(W[i][1].buffer(10))):
            q=beside(i)
            if q and bridge(i) and any(np.interp(s,*q)<4.5 for _,_,s,_,_ in under([i],True)):q=None
            if q:profile(i,lambda s,q=q:float(np.interp(s,*q)));stat['тротуаров вдоль эстакад']+=1
    for G in groups.values():
        G=[i for i in G if i not in done_]
        if not G or car(G[0]):continue
        U=under(G,True)
        if not U:continue
        S=set(G);stat['пешеходных']+=1
        H=max((RAIL_H if rail else FOOT_H)+(HP[b](r) if b in HP else 0) for _,b,_,r,rail in U)
        for i in G:profile(i,lambda s,H=H:H)
    # каждый висячий пешеходный конец получает лестницу: из OSM, на первых метрах продолжения или, если его нет, приставную
    roads=lambda l,i:any(car(I[j]) and HP.get(I[j],lambda s:0)(W[I[j]][1].project(l.interpolate(.6,normalized=True)))<3 for j in T.query(l,predicate='intersects'))
    for i in [i for i in HP if not car(i)]:
        for f,k in((True,W[i][2][0]),(False,W[i][2][-1])):
            g=W[i][1];H=HP[i](0. if f else g.length)
            level_=lambda b:HP[b](W[b][1].project(Point(g.coords[0 if f else -1])))
            if H<.4 or any(b!=i and b in HP and abs(level_(b)-H)<.5 for b in at[k]):continue
            J=[b for b in at[k] if b!=i and not car(b) and 'highway' in W[b][0] and not bridge(b) and b not in done_ and k in(W[b][2][0],W[b][2][-1])]
            st=[b for b in J if W[b][0]['highway']=='steps' and W[b][1].length>=H*.9] or sorted([b for b in J if W[b][1].length>=H*1.6],key=lambda b:-W[b][1].length)[:1]
            for b in st:
                c,n=W[b][1],W[b][2];fst=n[0]==k;stairs=W[b][0]['highway']=='steps';ramp=not stairs and c.length>H*11;L=min(c.length,H*2.4 if not ramp else H*12)
                profile(b,lambda s,L=L,c=c,fst=fst,H=H:H*max(0,1-(s if fst else c.length-s)/L),steps=not ramp)
            if st:stat['лестниц по OSM']+=1;continue
            p=np.array(g.coords[0 if f else -1]);u=p-np.array(g.interpolate(min(3,g.length) if f else max(0,g.length-3)).coords[0]);u/=np.hypot(*u)+1e-9;L=H*2.2;R=[]
            for v in(u,np.array([-u[1],u[0]]),np.array([u[1],-u[0]])):
                l=LineString([p,p+v*L]);R.append((roads(l,i),l))
            l=min(R,key=lambda r:r[0])[1];stat['лестниц приставных']+=1
            out.append([width(i),True,True,[[*(round(v,2) for v in l.interpolate(t,normalized=True).coords[0]),round(H*(1-t),2)] for t in(0,.5,1)],[1,1,1,4]])
    # ---- проверка: просвет в каждом пересечении и перепад в каждом узле
    if '-v' in sys.argv:
        Tn={i for i in W if W[i][0].get('tunnel') in('yes','building_passage','covered')};ok=[i for i in W if (car(i) or 'railway' in W[i][0]) and i not in Tn]
        for i in ok:
            for j in T.query(W[i][1],predicate='intersects'):
                b=I[j]
                if b<=i or b in Tn or not(car(b) or 'railway' in W[b][0]) or('railway' in W[i][0] and 'railway' in W[b][0]) or set(W[i][2])&set(W[b][2]):continue
                p=W[i][1].intersection(W[b][1]).centroid;z=[HP.get(k,lambda s:0)(W[k][1].project(p)) for k in(i,b)]
                if abs(z[0]-z[1])<4:print('без просвета',i,b,[round(v,1) for v in z],[W[k][0].get('highway','рельсы')+' '+W[k][0].get('bridge','-')+' '+W[k][0].get('layer','-') for k in(i,b)],round(p.x),round(p.y))
    lowc=[(round(HP.get(i,lambda s:0)(s)-HP.get(b,lambda s:0)(r),1),i,b) for i,b,s,r,rail in X if HP.get(i,lambda s:0)(s)-HP.get(b,lambda s:0)(r)<5]
    print('просвет меньше 5 м:',len(lowc),sorted(lowc)[:12])
    # ---- тоннели: цепочка подземных отрезков и по рампе с каждой стороны
    low=lambda i:car(i) and W[i][0].get('highway')!='service' and(W[i][0].get('tunnel')=='yes' or level(i)<0) and i not in MANUAL
    tun=[];used=set()
    def grow(i,end):   # продолжить путь за концом: список линий, пока подземные
        L=[];a=i;node=W[i][2][-1 if end else 0]
        while 1:
            on=[b for b in at[node] if b!=a and b not in used and car(b) and node in(W[b][2][0],W[b][2][-1]) and turn(a,node,b)<30]
            if not on:return L,None,node
            b=min(on,key=lambda b:turn(a,node,b))
            if low(b) or(W[b][1].length<30 and any(low(c) for c in at[W[b][2][-1] if W[b][2][0]==node else W[b][2][0]] if c!=b)):L.append(b);used.add(b);a,node=b,(W[b][2][-1] if W[b][2][0]==node else W[b][2][0]);continue
            return L,b,node
    def line(ids,node):
        P=[]
        for i in ids:
            g,n=W[i][1],W[i][2];c=list(g.coords);c=c if n[0]==node else c[::-1];node=n[-1] if n[0]==node else n[0];P+=c if not P else c[1:]
        return LineString(P)
    def heading(ids,node,i):   # линия i идёт вдоль пути ids от узла node или навстречу
        for j in ids:
            fw=W[j][2][0]==node
            if j==i:return fw
            node=W[j][2][-1] if fw else W[j][2][0]
    def turned(i,fw):n,f,one,age=paint(i);return [n,f if fw or one else n-f,one if fw or not one else 2,age]   # 2 — движение навстречу оси
    for i in W:
        if i in used or not low(i) or W[i][0].get('tunnel')!='yes':continue
        used.add(i);B,b,nb=grow(i,0);F_,f,nf=grow(i,1);ids=B[::-1]+[i]+F_;mid=line(ids,nb)
        if mid.length<22 or b is None or f is None:stat['тоннелей пропущено']+=1;continue
        def ramp(j,node):      # открытая рампа: до перекрёстка, не длиннее 60 м
            P=[];L=0;a=j;n0=node
            while L<60:
                g,n=W[a][1],W[a][2];fw=n[0]==n0;c=g if fw else g.reverse();ln=c.length;lim=ln
                for m in n[1:-1]:
                    if any(q!=a and car(q) for q in at[m]):s=c.project(Point(g.coords[n.index(m)]));lim=min(lim,s)
                use=min(lim,60-L);s=substring(c,0,use);P+=list(s.coords)[1 if P else 0:];cutr.append((a,[0,use] if fw else [ln-use,ln]));L+=use
                if use<ln-.01:break
                n0=n[-1] if fw else n[0];on=[q for q in at[n0] if q!=a and car(q)]
                if len(on)!=1 or n0 not in(W[on[0]][2][0],W[on[0]][2][-1]) or turn(a,n0,on[0])>30:break
                a=on[0]
            return LineString(P) if len(P)>1 else None
        cutr=[];A,Z=ramp(b,nb),ramp(f,nf)
        if A is None or Z is None or min(A.length,Z.length)<18:stat['тоннелей пропущено']+=1;continue
        for a,s in cutr:cut[a].append([round(v,2) for v in s])
        for a in ids:cut[a].append([0,round(W[a][1].length,2)])
        r=lambda g:[[round(x,2),round(y,2)] for x,y in g.coords];A,mid,Z=r(A),r(mid),r(Z);A[0]=mid[0];Z[0]=mid[-1]
        tun.append([round(max(width(i),6),1),5.6 if min(LineString(A).length,LineString(Z).length)>40 else 4.6,A,mid,Z,turned(i,heading(ids,nb,i))]);stat['тоннелей']+=1
    # ---- улица ныряет под железнодорожный мост: пути остаются вровень с землёй, дорога уходит вниз
    dive=collections.defaultdict(list)
    for i in W:
        if 'railway' in W[i][0] and W[i][0].get('bridge','no')!='no':
            for j in T.query(W[i][1],predicate='intersects'):
                b=I[j]
                if car(b) and W[b][0].get('tunnel')!='yes' and b not in cut:dive[b].append(W[b][1].project(W[i][1].intersection(W[b][1]).centroid))
    for b,Q in dive.items():
        g=W[b][1];a0,a1=max(0,min(Q)-5),min(g.length,max(Q)+5);P=[]
        for up in(True,False):      # путь от портала до поверхности
            a,fw,s,L,C=b,up,(a1 if up else a0),0,[];K=[]
            while L<58:
                c,n=W[a][1],W[a][2];lim=c.length if fw else 0.
                for m in n[1:-1]:
                    if any(q!=a and car(q) for q in at[m]):
                        r=c.project(Point(c.coords[n.index(m)]))
                        if (r-s)*(1 if fw else -1)>.5:lim=min(lim,r) if fw else max(lim,r)
                e=min(lim,s+58-L) if fw else max(lim,s-58+L)
                if abs(e-s)>.1:C+=list(substring(c,s,e).coords)[1 if C else 0:];K.append((a,sorted((s,e))));L+=abs(e-s)
                end=c.length if fw else 0.
                if abs(e-end)>.1:break
                node=n[-1] if fw else n[0];on=[q for q in at[node] if q!=a and car(q)]
                if len(on)!=1 or node not in(W[on[0]][2][0],W[on[0]][2][-1]) or turn(a,node,on[0])>30 or on[0] in cut or on[0] in dive:break
                a=on[0];fw=W[a][2][0]==node;s=0. if fw else W[a][1].length
            P.append((L,C,K))
        if min(p[0] for p in P)<16:stat['проездов под рельсами пропущено']+=1;print('под рельсами не хватает места',b,[round(p[0]) for p in P],[round(v) for v in g.interpolate(Q[0]).coords[0]]);continue
        r=lambda C:[[round(x,2),round(y,2)] for x,y in C];mid=r(substring(g,a0,a1).coords)
        for _,_,K in P:
            for a,(u,v) in K:cut[a].append([round(u,2),round(v,2)])
        cut[b].append([round(a0,2),round(a1,2)]);A,Z=r(P[1][1]),r(P[0][1]);A[0]=mid[0];Z[0]=mid[-1]
        tun.append([round(max(width(b),6),1),5.2 if min(P[0][0],P[1][0])>38 else 4.4,A,mid,Z,turned(b,True)]);stat['проездов под рельсами']+=1
    for i,(t,l) in HAND.items():     # на улице над ручным тоннелем и на его рампах краски нет
        if i in W:
            L=W[i][1].length;cut[i]=[[0,round(L,2)]] if t is None else [[0,round(min(l,L),2)]] if W[i][2][0] in(W[t][2][0],W[t][2][-1]) else [[round(max(0,L-l),2),round(L,2)]]
    from zonekit import gz
    via,own,prof,walls=corridor.build(W,gz,width,paint);out+=via;cut.update(own)
    for i in LN:     # подземные проезды, которые карта не рисует: разметки от них на поверхности быть не должно
        if i not in cut and LN[i]['t'].get('tunnel') in('yes','building_passage'):cut[i]=[[0,round(LN[i]['g'].length,2)]];stat['подземных без рамп']+=1
    stat['рамп раздвинуто']=side_by_side(tun)
    json.dump(dict(viaducts=out,cut=cut,tunnels=tun,cuttings=walls,profiles=prof),open('data/levels.json','w'));print(dict(stat),'кусков эстакад',len(out))
if __name__=='__main__':
    import roads;roads.main()
