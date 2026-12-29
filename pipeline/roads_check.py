"""Проверка дорог по готовым клеткам карты (web/public/cells): то, что видно глазом как ошибка, считается по всему городу.
Запуск: python roads_check.py [вид …] — таблица по видам и координаты худших мест; полный список — data/roads/check.json."""
import boot
import collections,concurrent.futures as cf,functools,glob,json,math,os,pickle,sys
import numpy as np
from shapely.geometry import LineString,Point,Polygon,box
from shapely import union_all
from shapely.strtree import STRtree
import cells
KINDS=dict(dup='линия рядом с линией (ближе 1,6 м)',cross='линии пересекаются',zebra='зебра на зебре',zline='линия на зебре',stub='обрывок линии короче 5 м',junction='линия через перекрёсток',kink='излом линии',off='линия вне асфальта',
    lane='полоса уже 2,7 м',kerb='бордюр поперёк дороги',deck='эстакада не доходит до улицы',ramp='спуск не доходит до улицы',jump='число полос скачет',count='линий меньше или больше, чем полос',thin='линии ближе 2,3 м друг к другу',bare='многополосная дорога без линий')
LONG=range(0,7);ONE='data/roads/oneway.pickle'
@functools.lru_cache(None)
def oneway():
    with open(ONE,'rb') as f:return [STRtree(q) for q in pickle.load(f)]
def single(p):return len(oneway()[0].query(p,predicate='dwithin',distance=.3))>0   # точка на оси односторонней дороги
def zeb(q):
    x,y,w,a=q[:4];c,s=math.cos(a),math.sin(a);return Polygon([(x+c*u-s*v,y+s*u+c*v) for u,v in((-2,-w/2),(2,-w/2),(2,w/2),(-2,w/2))])
def ang(l):a,b=l.coords[0],l.coords[-1];return math.atan2(b[1]-a[1],b[0]-a[0])
def between(a,b):d=abs(a-b)%math.pi;return min(d,math.pi-d)
def one(f):
    i,j=map(int,os.path.basename(f)[:-6].split('_'));x0,y0,x1,y1=cells.frame(i,j);d=cells.read(f);E=[];M=[]
    add=lambda k,p,v=1.:E.append((k,round(p.x,1),round(p.y,1),round(float(v),1)))
    for q in d['marks']:
        p=[(x0+a/100,y0+b/100) for a,b in zip(q[2::2],q[3::2])]
        if len(p)>1:M.append((q[0],LineString(p)))
    L=[l for c,l in M if c in LONG];K=[c for c,_ in M if c in LONG];T=STRtree(L);edge=lambda p:min(p.x-x0,x1-p.x,p.y-y0,y1-p.y)<1
    for n,l in enumerate(L):
        for m in T.query(l,predicate='dwithin',distance=1.6):
            if m<=n:continue
            o=L[m];q=l.intersection(o.buffer(1.6,cap_style=2));
            if q.length>4 and o.intersection(l.buffer(1.6,cap_style=2)).length>4:add('dup',q.centroid,q.length)
            elif l.crosses(o):add('cross',l.intersection(o).centroid)
        c=np.array(l.coords)
        if l.length<5 and not edge(Point(c[0])) and not edge(Point(c[-1])):add('stub',l.centroid,l.length)
        if len(c)>2:
            v=np.diff(c,axis=0);k=np.hypot(*v.T)>.3;v=v[k];P=c[1:][k];a=np.arctan2(v[:,1],v[:,0]);t=np.abs((np.diff(a)+np.pi)%(2*np.pi)-np.pi)
            if len(t) and t.max()>math.radians(20):add('kink',Point(P[int(t.argmax())]),math.degrees(t.max()))
    Z=[zeb(q) for q in d['crossings']];ZT=STRtree(Z)
    for n,z in enumerate(Z):
        for m in ZT.query(z,predicate='intersects'):
            if m>n and z.intersection(Z[m]).area>.5:add('zebra',z.intersection(Z[m]).centroid,z.intersection(Z[m]).area)
        for m in T.query(z,predicate='intersects'):
            if L[m].intersection(z).length>.6:add('zline',L[m].intersection(z).centroid)
    R=[(r[0],r[1],LineString(r[-1])) for r in d['roads'] if len(r[-1])>1];big={tuple(r[-1][0])+tuple(r[-1][-1]) for r in d['roads'] if r[2]};RT=STRtree([r[2] for r in R])
    for l in L:
        for m in RT.query(l,predicate='crosses'):
            w,n,g=R[m]
            if w<9:continue
            p=l.intersection(g).centroid;s=g.project(p);u=l.project(p)
            if min(s,g.length-s)<10 or min(u,l.length-u)<7:continue      # дорога примыкает сбоку: линии главной идут дальше
            A=LineString([g.interpolate(max(0,s-2)),g.interpolate(s+2)]);B=LineString([l.interpolate(max(0,u-2)),l.interpolate(u+2)])
            if A.length>1 and B.length>1 and between(ang(A),ang(B))>math.radians(35):add('junction',p)
    ground=d['ground'];shape=lambda K:union_all([Polygon(p[0],p[1:]).buffer(0).buffer(.2,quad_segs=2) for k in K for p in ground.get(k,[]) if len(p[0])>2])
    V=[(v[0],v[5] if len(v)>5 else [1,1,1,4],v[3]) for v in d['viaducts'] if not v[1] and len(v[3])>1];TU=d['tunnels']
    road=shape(('7','6','2'));hard=road.buffer(.2)
    inside=box(x0+2,y0+2,x1-2,y1-2)      # у границы клетки асфальт и линии лежат в соседней
    for l in L:
        l=l.intersection(inside)
        if l.is_empty:continue
        q=l.difference(hard) if not hard.contains(l) else None
        if q and q.length>1.5:add('off',q.centroid,q.length)
    for w,n,g in R:
        if n>1 and w/n<2.7:add('lane',g.centroid,w/n)
        if n>1 and g.length>60:      # поперечник посреди квартала: между полосами ровно n−1 линия
            C=[];thin=[]
            for t in(.25,.35,.42,.5,.58,.65,.75):
                m=g.length*t;a,b=g.interpolate(m-1),g.interpolate(m+1);k=math.hypot(b.x-a.x,b.y-a.y) or 1;nx,ny=-(b.y-a.y)/k*(w/2-.9),(b.x-a.x)/k*(w/2-.9);p=g.interpolate(m)
                X=LineString([(p.x-nx,p.y-ny),(p.x+nx,p.y+ny)])
                if not inside.contains(X):continue
                Q=sorted((X.project(L[q].intersection(X).centroid)-X.length/2,K[q]) for q in T.query(X,predicate='intersects') if L[q].crosses(X))
                for (u,_),(v,_) in zip(Q,Q[1:]):thin.append((v-u,p))
                if single(p):      # за общей двойной сплошной — уже встречная половина той же улицы
                    if any(c==2 for _,c in Q):o=min((u for u,c in Q if c==2),key=abs);Q=[(u,c) for u,c in Q if (u<o-.1 if o>0 else u>o+.1)]
                C.append(len(Q))
            if sum(v<2.3 for v,_ in thin)>1:v,p=min(thin,key=lambda q:q[0]);add('thin',p,v)
            if not C or not max(C) and len(oneway()[1].query(g.interpolate(g.length/2),predicate='dwithin',distance=.3)):continue      # в OSM сказано: разметки нет
            if max(C)==0 and tuple(g.coords[0])+tuple(g.coords[-1]) in big or max(C) and all(c!=n-1 for c in C):add('count' if max(C) else 'bare',g.centroid,abs(max(C)-n+1))
    seen=lambda p:x0<=p[0]<x1 and y0<=p[1]<y1
    for q in d['kerbs']:
        k=LineString(q) if len(q)>1 else None
        if k is None:continue
        for m in RT.query(k,predicate='intersects'):
            w,n,g=R[m]
            if w<5:continue
            c=k.intersection(g.buffer(w/2-1.2,cap_style=2))
            if c.length>2:add('kerb',c.centroid,c.length)
    decks=union_all([LineString([c[:2] for c in v[3]]).buffer(v[0]/2+1) for v in d['viaducts'] if len(v[3])>1 and len({tuple(c[:2]) for c in v[3]})>1])
    under=lambda p:decks.contains(Point(p[:2]))      # над концом рампы ещё полотно эстакады: стык не на улице
    def meets(p,q,w):   # за концом p (идёт из q) асфальт во всю ширину
        l=math.dist(p[:2],q[:2]) or 1;c,s=(p[0]-q[0])/l,(p[1]-q[1])/l;P=[Point(p[0]+c*1.5-s*v,p[1]+s*1.5+c*v) for v in np.linspace(-w/2+.8,w/2-.8,5)];return sum(road.contains(a) or edge(a) for a in P)
    for w,n,P in V:
        if n[0]>1 and w/n[0]<2.7 and seen(P[0]):add('lane',Point(P[0][:2]),w/n[0])
        for p,q in((P[0],P[1]),(P[-1],P[-2])):
            if p[2]<.1 and seen(p) and math.dist(p[:2],q[:2])>.3 and meets(p,q,w)<4:add('deck',Point(p[:2]),w)
    for t in TU:
        if t[5][0]>1 and t[0]/t[5][0]<2.7 and seen(t[2][0]):add('lane',Point(t[2][0]),t[0]/t[5][0])
        for P,w in((t[2],t[7][0]),(t[4],t[7][1])):
            if seen(P[-1]) and not under(P[-1]) and meets(P[-1],P[-2],w)<4:add('ramp',Point(P[-1]),w)
    # на одной улице подряд 2–4–2 полосы
    ends=collections.defaultdict(list)
    for w,n,g in R:
        for c in(g.coords[0],g.coords[-1]):ends[round(c[0],1),round(c[1],1)].append((n,w,g.interpolate(4 if c==g.coords[0] else max(0,g.length-4))))
    for p,q in ends.items():
        if len(q)!=2 or not q[0][0] or not q[1][0] or not seen(p) or abs(q[0][0]-q[1][0])<2:continue
        P=Point(p);v=[(o[2].x-p[0],o[2].y-p[1]) for o in q];turn=(v[0][0]*v[1][0]+v[0][1]*v[1][1])/(math.hypot(*v[0])*math.hypot(*v[1]) or 1)
        if turn>-.8:continue      # это примыкание, а не продолжение
        near=[R[m] for m in RT.query(P,predicate='dwithin',distance=18)];f=lambda r:r[2].project(P);cross=[r for r in near if r[0]>=5 and min(math.dist(p,c) for c in(r[2].coords[0],r[2].coords[-1]))>.5 or r[0]>=5 and between(ang(LineString([r[2].interpolate(max(0,f(r)-3)),r[2].interpolate(f(r)+3)])) if r[2].length>3 else 0,math.atan2(v[0][1],v[0][0]))>.6]
        if cross or abs(q[0][0]-q[1][0])==2 and not single(P):continue      # перекрёсток или по полосе с каждой стороны
        add('jump',P,abs(q[0][0]-q[1][0]))
    return E
def main(want=()):
    A=[];B=[]
    for f in glob.glob('data/roads/*.pkl'):
        with open(f,'rb') as h:V=pickle.load(h)['lines'].values()
        A+=[v['g'] for v in V if v['lanes'][2]];B+=[v['g'] for v in V if v['t'].get('lane_markings')=='no']
    with open(ONE,'wb') as f:pickle.dump((A,B),f)
    with cf.ProcessPoolExecutor(8) as ex:E=[e for q in ex.map(one,sorted(glob.glob('web/public/cells/*.gzbin')),chunksize=40) for e in q]
    N=collections.Counter(e[0] for e in E);print('ошибок',len(E))
    for k,t in KINDS.items():print(f'{k:9}{N[k]:6}  {t}')
    for k in want:
        print(k)
        for e in sorted((e for e in E if e[0]==k),key=lambda e:-e[3] if k not in('lane','stub') else e[3])[:12]:print('   ',*e[1:])
    os.makedirs('data/roads',exist_ok=True)
    with open('data/roads/check.json','w') as f:json.dump(E,f)
    return N
if __name__=='__main__':main(sys.argv[1:])
