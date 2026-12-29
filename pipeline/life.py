"""Дорожная и пешеходная сеть для слоёв «Машины» и «Люди» → web/public/life.gzbin. Читает её web/src/life/net.js.
Запуск: python life.py (около минуты) после district.py roads. Оси, ширины и полосы — из data/roads (roads.py), высоты эстакад и тоннелей — из data/levels.json.
Файл: длина заголовка (uint32), JSON {имя: [тип, начало, число]}, потом массивы подряд: сначала младшие байты всех чисел, потом следующие (так лучше сжимается).
nx, ny         узлы, см; nf — 1 светофор, 2 переход, 4 остановка
ea, eb         узлы ребра; ec — точек внутри; ew — ширина, дм; el — полос вперёд, em — назад; ek — вид (KINDS); eg — вес для расстановки
px, py, ph     внутренние точки: смещение от предыдущей и высота над землёй, см. ha, hb — высоты концов
sx, sy, sa, sf стоянки: место, поворот (256 долей круга), 1 — на обочине, 0 — на парковке; какие заняты, решает карта
"""
import boot
import collections,glob,gzip,json,math,pickle,random,struct
import numpy as np
from shapely import transform,prepare,STRtree
from shapely.geometry import LineString,MultiPoint,Point,Polygon,box
from shapely.ops import substring
from zoneinfo import xy,buildings,SHEETS,bounds
import corridor
OUT='web/public/life.gzbin'
KINDS=['motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street','service','foot','steps','crossing','side']
FOOT={'footway':9,'path':9,'pedestrian':9,'steps':10}
DELTA={'nx','ny','ea','eb','sx','sy'}   # эти массивы лежат разностями
RUSH={0:9,1:9,2:9,3:7.5,4:5,5:2.5,6:1.6,7:1.1,8:.7}   # машин на километр полосы при обычной плотности
BUSY={'Торговля','Коммерция','Офисы','Гостиница','Транспорт','Вуз','Школа','Достопримечательность','Медицина','Колледж','Общественное'}
rnd=random.Random(7)
def heights(lines):
    """высота полотна над землёй по линиям: id → [(от, до, f(путь))]. Кусок без эстакады — под землёй"""
    J=json.load(open('data/levels.json'));key=lambda p:(round(p[0],1),round(p[1],1));at=collections.defaultdict(list);H={}
    for v in J['viaducts']:at[key(v[3][0])].append(v[3])
    e=.24;k=1/(1-e);dip=lambda t:k*t*t/(2*e) if t<e else 1-k*(1-t)**2/(2*e) if t>1-e else k*(t-e/2)   # то же, что dip в underpasses.js
    T=[]
    for t in J['tunnels']:
        for q,(i,cover) in enumerate(((2,0),(3,1),(4,0))):
            g=LineString(t[i]);T.append((g,t[1],cover))
    TT=STRtree([t[0] for t in T])
    def deep(g):
        def f(s):
            p=g.interpolate(s);j=TT.nearest(p);l,d,c=T[j]
            if l.distance(p)>4:return -8.
            return -d if c else -d*dip(min(1,max(0,1-l.project(p)/l.length)))
        return f
    for i,C in J['cut'].items():
        g=lines.get(int(i))
        if g is None:continue
        if i in J['profiles']:
            S,Z=zip(*J['profiles'][i]);H[int(i)]=[(a,b,lambda s,S=S,Z=Z:float(np.interp(s,S,Z))) for a,b in C];continue
        for a,b in C:
            p,q=g.interpolate(a),g.interpolate(b);v=next((v for v in at[key((p.x,p.y))] if math.dist(v[-1][:2],(q.x,q.y))<.3),None)
            if v:
                S=np.r_[0,np.cumsum([math.dist(m[:2],n[:2]) for m,n in zip(v,v[1:])])]+a;Z=[m[2] for m in v];H.setdefault(int(i),[]).append((a,b,lambda s,S=S,Z=Z:float(np.interp(s,S,Z))))
            else:H.setdefault(int(i),[]).append((a,b,deep(g)))
    return H
def main():
    L={}
    for f in sorted(glob.glob('data/roads/*.pkl')):
        with open(f,'rb') as q:L.update(pickle.load(q)['lines'])
    L={i:v for i,v in L.items() if v['t'].get('highway','').replace('_link','') in KINDS[:9]}
    O=pickle.load(open('data/all/osm_ground.pkl','rb'));tag={n[0]:n[1] for n in O['node']};spot={n[0]:xy(n[2],n[3]) for n in O['node']}
    B=[bounds(s['rect']) for s in SHEETS.values()];sheets=STRtree([box(*b) for b in B]);inside=lambda p:len(sheets.query(Point(p),predicate='intersects'))>0
    foot={}
    for i,t,p in O['way']:
        h=t.get('highway')
        if h not in FOOT or len(p)<2 or t.get('area')=='yes' or t.get('access') in('no','private') or t.get('foot')=='no' or t.get('tunnel')=='yes' and i not in corridor.WALKS:continue
        c=[xy(a,b) for _,a,b in p]
        if not inside(c[0]):continue
        k=11 if t.get('footway')=='crossing' else FOOT[h];q=[(n[0],a) for j,(n,a) in enumerate(zip(p,c)) if not j or math.dist(a,c[j-1])>.05]
        if len(q)>1:foot[i]=(k,[a for a,_ in q],LineString([a for _,a in q]))
    print('дорог',len(L),'дорожек',len(foot))
    H=heights({**{i:v['g'] for i,v in L.items()},**{i:v[2] for i,v in foot.items()}})
    use=collections.Counter()
    for n in [v['n'] for v in L.values()]+[v[1] for v in foot.values()]:
        use.update(set(n));use[n[0]]+=1;use[n[-1]]+=1
    road=STRtree(RG:=[v['g'] for v in L.values()]);RW=[v['w'] for v in L.values()];RI=list(L)
    # дома: рядом с людными — больше прохожих, стоянки в дома не заходят
    x0,y0=min(b[0] for b in B),min(b[1] for b in B);x1,y1=max(b[2] for b in B),max(b[3] for b in B);HG=[];HK=[];HH=[]
    for i,r,p in buildings((x0,y0,x1,y1)):
        if len(r[0])>3:HG.append(Polygon(r[0]));HK.append(p.get('kind') in BUSY);HH.append(p.get('height') or 3)
    house=STRtree(HG);busy=STRtree(BG:=[g.centroid for g,k in zip(HG,HK) if k]);stops=[spot[k] for k,t in tag.items() if t.get('highway')=='bus_stop' or t.get('railway')=='subway_entrance'];near=STRtree([Point(p) for p in stops])
    tall=STRtree([g.centroid for g,h in zip(HG,HH) if h>11]);print('домов',len(HG))
    # ---- рёбра
    ids={};nx=[];ny=[];nf=[];E=dict(a=[],b=[],c=[],w=[],l=[],m=[],k=[],g=[],ha=[],hb=[]);px=[];py=[];ph=[];SEG=[]
    def node(k,p):
        if k not in ids:
            ids[k]=len(nx);nx.append(round(p[0]*100));ny.append(round(p[1]*100));t=tag.get(k,{}).get('highway') if isinstance(k,int) else None;nf.append({'traffic_signals':1,'crossing':2}.get(t,0)|(1 if tag.get(k,{}).get('crossing')=='traffic_signals' and t=='crossing' else 0))
        return ids[k]
    def edge(ka,kb,g,hs,w,l,m,k,weight):
        P=list(g.simplify(.15 if k>8 else .06).coords)
        if any(p for p in hs):   # на пандусе точки чаще: высота меняется плавно
            S=sorted({0.,g.length,*np.arange(0,g.length,5.),*(g.project(Point(p)) for p in P)});P=[g.interpolate(s).coords[0] for s in S]
        Q=[P[0]]
        for p in P[1:]:
            n=math.ceil(math.dist(p,Q[-1])/300);a=Q[-1];Q+=[(a[0]+(p[0]-a[0])*j/n,a[1]+(p[1]-a[1])*j/n) for j in range(1,n+1)] if n>1 else [p]
        z=(lambda p:np.interp(g.project(Point(p)),*hs[1])) if hs[0] else lambda p:0.
        a,b=node(ka,Q[0]),node(kb,Q[-1])
        for t,v in(('a',a),('b',b),('c',len(Q)-2),('w',min(255,round(w*10))),('l',l),('m',m),('k',k),('g',min(255,max(1,round(weight*10)))),('ha',round(z(Q[0])*100)),('hb',round(z(Q[-1])*100))):E[t].append(v)
        x,y=nx[a],ny[a]
        for p in Q[1:-1]:u,v=round(p[0]*100),round(p[1]*100);px.append(u-x);py.append(v-y);ph.append(round(z(p)*100));x,y=u,v
    def lift(i,g,a,b):   # высоты куска [a, b] линии i: (есть ли, (путь куска, высота))
        C=H.get(i)
        if not C or not any(p<b and q>a for p,q,_ in C):return False,None
        S=np.unique(np.r_[np.arange(a,b,3.),b]);Z=[next((f(s) for p,q,f in C if p-1e-6<=s<=q+1e-6),0.) for s in S];return True,(S-a,Z)
    def split(i,n,g,cut):   # куски линии между узлами: (узел, узел, от, до)
        c=np.array(g.coords);S=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];s=0
        for k in range(1,len(n)):
            if k==len(n)-1 or cut(n[k]):
                if S[k]-S[s]>.3:yield n[s],n[k],S[s],S[k]
                elif k<len(n)-1:continue
                s=k
    for i,v in L.items():
        h=v['t']['highway'].replace('_link','');k=KINDS.index(h);n,f,one=v['lanes'];back=one and v['t'].get('oneway')=='-1'
        if v['t'].get('access') in('no','private') and k<8:continue
        l,m=(0,n) if back else (n,0) if one else (1,1) if n<2 else (f,n-f)
        for a,b,s,e in split(i,v['n'],v['g'],lambda q:use[q]>1 or q in tag and tag[q].get('highway') in('traffic_signals','crossing')):
            edge(a,b,substring(v['g'],s,e),lift(i,v['g'],s,e),v['w'],l,m,k,RUSH[k]*(.35 if v['dirt'] else 1))
    cars=len(E['a'])
    crowd=lambda g:.6+min(5,len(busy.query(g,predicate='dwithin',distance=55))*.7)+min(3,len(near.query(g,predicate='dwithin',distance=40))*1.2)
    # в OSM дорожка иногда проведена вдоль проезжей части: по ней люди шли бы между машинами. Переход поперёк короче полутора ширин дороги — он остаётся
    def onroad(q):return any(RI[j] not in H and L[RI[j]]['t']['highway']!='service' and (l:=q.intersection(RG[j].buffer(max(.5,RW[j]/2-.6))).length)>.5*q.length and l>max(12,RW[j]*1.5) for j in road.query(q,predicate='dwithin',distance=9))
    lost=0
    FL=[]
    for i,(k,n,g) in foot.items():
        FL.append(g)
        for a,b,s,e in split(i,n,g,lambda q:use[q]>1):
            q=substring(g,s,e);z=lift(i,g,s,e)
            if k==9 and not z[0] and onroad(q):lost+=1;continue
            edge(a,b,q,z,2.4,0,0,k,crowd(q))
    print('дорожек по проезжей части убрано',lost)
    FT=STRtree(FL);walk=[];n=0
    # улицы без нарисованного тротуара: люди идут по обочине
    for i,v in L.items():
        k=KINDS.index(v['t']['highway'].replace('_link',''))
        if k in(0,1,8) or i in H or v['g'].length<25:continue
        for s in(-1,1):
            for o in(2.6,.6):
                g=v['g'].offset_curve(s*(v['w']/2+o))
                if g.is_empty or g.geom_type!='LineString' or g.length<20:continue
                m=g.interpolate(.5,normalized=True)
                if len(FT.query(m,predicate='dwithin',distance=9)):break
                for j in house.query(g,predicate='dwithin',distance=.5):g=g.difference(HG[j].buffer(.5))
                for j in road.query(g,predicate='dwithin',distance=9):
                    if g.distance(RG[j])<RW[j]/2+.3:g=g.difference(RG[j].buffer(RW[j]/2+.3))
                P=[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>18]
                if sum(q.length for q in P)<.6*v['g'].length and o>1:continue
                for q in P:n+=1;edge(('s',n,0),('s',n,1),q,(False,None),1.2,0,0,12,crowd(q)*(.35 if k>5 else .7));walk.append(q)
                break
    WT=STRtree(FL+walk)
    # ---- стоянки: ряды на парковках и машины вдоль дворовых проездов и тихих улиц
    trees=[]
    for f in glob.glob('data/zones/*/trees.json'):trees+=[Point(t[0],t[1]) for t in json.load(open(f))['trees']]
    TR=STRtree(trees);done=collections.defaultdict(list);S=[]
    def stall(x,y,a,side,l=4.9,w=2.05):
        c,s=math.cos(a),math.sin(a);R=Polygon([(x+c*u-s*v,y+s*u+c*v) for u,v in((-l/2,-w/2),(l/2,-w/2),(l/2,w/2),(-l/2,w/2))]);k=(int(x//8),int(y//8))
        if exact and len(OWN.query(R,predicate='intersects')):return False
        if any(R.intersects(q) for i in(-1,0,1) for j in(-1,0,1) for q in done[k[0]+i,k[1]+j]):return False
        if len(house.query(R,predicate='dwithin',distance=.35)) or len(TR.query(R,predicate='dwithin',distance=.7)) or side and len(WT.query(R,predicate='dwithin',distance=.6)):return False
        if any(RG[j].distance(R)<RW[j]/2-.02 for j in road.query(R,predicate='dwithin',distance=9)):return False
        done[k].append(R);S.append((x,y,a+(math.pi if rnd.random()<.4 and not side else 0),int(side),None));return True
    # точные места: ряды с разметкой из моделей и снимков (districts/<район>/stalls.json) — [начало, конец, сколько мест, высоты концов, если это плита]. Рядом с ними свои места не придумываются
    own=[]
    for f in sorted(glob.glob('districts/*/stalls.json')):
        for g in json.load(open(f)):
            own.append(MultiPoint([p for r in g['rows'] for p in r[:2]]).convex_hull.buffer(3))
            for p,q,n,*z in g['rows']:
                a=math.atan2(q[0]-p[0],-(q[1]-p[1]))
                for i in range(n):k=(i+.5)/n;S.append((p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k,a+(math.pi if rnd.random()<.5 else 0),0,z[0]+(z[1]-z[0])*k if z else None))
    exact=len(S);OWN=STRtree(own)
    lots=0
    for q in O['area']:
        t=q[2]
        if t.get('amenity')!='parking' or t.get('parking') in('underground','multi-storey','rooftop'):continue
        for g in getattr(q[3],'geoms',[q[3]]):
            g=transform(g,lambda c:np.c_[xy(c[:,0],c[:,1])]);
            if g.area<60 or not inside(g.centroid.coords[0]) or not g.is_valid:continue
            lots+=1;inn=g.buffer(.25);prepare(inn);fits=lambda x,y,a:inn.covers(Polygon([(x+math.cos(a)*u-math.sin(a)*v,y+math.sin(a)*u+math.cos(a)*v) for u,v in((-2.4,-1),(2.4,-1),(2.4,1),(-2.4,1))]))
            for j in road.query(g,predicate='intersects'):   # вдоль проездов стоят поперёк
                r=RG[j]
                for s in np.arange(1.5,r.length,2.65):
                    p,e=r.interpolate(s),r.interpolate(min(r.length,s+.5));a=math.atan2(e.y-p.y,e.x-p.x)
                    for k in(-1,1):
                        d=k*(RW[j]/2+2.7);x,y=p.x-math.sin(a)*d,p.y+math.cos(a)*d
                        if fits(x,y,a+math.pi/2):stall(x,y,a+math.pi/2,False)
            R=np.array(g.minimum_rotated_rectangle.exterior.coords);d=np.diff(R,axis=0);l=np.hypot(*d.T);k=int(l[:2].argmax());u=d[k]/l[k];v=np.array([-u[1],u[0]]);O0=R[k] if (R.mean(0)-R[k])@v>0 else R[k+1];
            if (R[:4].mean(0)-O0)@u<0:u=-u
            a=math.atan2(v[1],v[0]);D=l[1-k];rows=[];z=2.75
            while z<D-2.2:rows.append(z);z+=11.2 if len(rows)%2 else 5.2
            for z in rows:
                for s in np.arange(1.5,l[k]-1,2.65):
                    p=O0+u*s+v*z
                    if fits(*p,a):stall(*p,a,False)
    many=len(S)
    for i,v in L.items():
        k=KINDS.index(v['t']['highway'].replace('_link',''))
        if k not in(4,5,6,7,8) or i in H or v['g'].length<24:continue
        g=v['g'];j=[g.project(Point(spot[q])) if q in spot else None for q in v['n']];c=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(g.coords),axis=0).T))];X=[c[m] for m,q in enumerate(v['n']) if use[q]>1 or m in(0,len(v['n'])-1) or q in tag]
        for side in(-1,1):
            s=rnd.uniform(9,14)
            while s<g.length-9:
                p,e=g.interpolate(s),g.interpolate(s+.5);yard=len(tall.query(p,predicate='dwithin',distance=60))>0
                if rnd.random()<((.62 if k>6 else .4) if yard else .1 if k<7 else .05) and all(abs(s-x)>9 for x in X):
                    a=math.atan2(e.y-p.y,e.x-p.x);d=side*(v['w']/2+1.13);stall(p.x-math.sin(a)*d,p.y+math.cos(a)*d,a+(math.pi if side>0 else 0),True)
                s+=rnd.uniform(5.7,6.6)
    S.sort(key=lambda q:(q[0]//352,q[1]//352,q[0]//24,q[1]));print('рёбер',cars,'+',len(E['a'])-cars,'узлов',len(nx),'точек',len(px),'стоянок',many,'на',lots,'парковках, у обочин',len(S)-many)
    A=dict(nx=('i4',nx),ny=('i4',ny),nf=('u1',nf),ea=('u4',E['a']),eb=('u4',E['b']),ec=('u2',E['c']),ew=('u1',E['w']),el=('u1',E['l']),em=('u1',E['m']),ek=('u1',E['k']),eg=('u1',E['g']),ha=('i2',E['ha']),hb=('i2',E['hb']),px=('i2',px),py=('i2',py),ph=('i2',ph),
        sx=('i4',[round(q[0]*20) for q in S]),sy=('i4',[round(q[1]*20) for q in S]),sa=('u1',[round(q[2]/math.tau*256)%256 for q in S]),sf=('u1',[q[3] for q in S]),sh=('i2',[-32768 if q[4] is None else round(q[4]*20) for q in S]))
    o=0;head={};body=b''
    for k,(t,v) in A.items():
        a=np.array(v,'<'+t)
        if k in DELTA:a=np.diff(a.astype('i4'),prepend=0).astype('<i4')
        b=a.view('u1').reshape(len(v),-1).T.tobytes();b+=b'\0'*(-len(b)%4);head[k]=[t,o,len(v)];o+=len(b);body+=b
    j=json.dumps(head).encode();j+=b' '*(-len(j)%4)
    with open(OUT,'wb') as f:f.write(z:=gzip.compress(struct.pack('<I',len(j))+j+body,9,mtime=0))
    print(OUT,round(len(z)/1e6,2),'МБ')
if __name__=='__main__':main()
