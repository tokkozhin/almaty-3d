"""Дороги города одним источником: плавные оси, ширины, разметка, износ → data/roads/<лист>.pkl. Его читают levels.py (эстакады, тоннели) и zone_ground.py (земля листа).
Запуск: python district.py roads (около минуты: оси → levels.py → разметка), потом ground и cells нужных листов.
Оси: линия проходит через узлы OSM по дуге, а не ломаной; съезд отходит от дороги по касательной; ширина меняется клином, а не ступенькой.
lines:  id → dict(t теги, n узлы, g ось, w ширина посередине, e (ширина в начале, в конце), dirt без асфальта, lanes (всего, вперёд, односторонняя))
marks:  [код линии, путь от начала, ось линии]; коды — таблица LINES в web/src/marking.js
wear:   [вид, ширина в начале, в конце, номер покрытия, возраст 0–9, полос, путь, край 1 | 2, ось] — полотно, на котором лежат колеи, заплатки и трещины
zebra:  [x, y, ширина дороги, угол, 1 — бело-жёлтая]; stop — стоп-линии; arrows — [x, y, угол, стрелки: 1 прямо, 2 налево, 4 направо]"""
import boot
import collections,concurrent.futures as cf,csv,json,math,multiprocessing as mp,os,pickle,sys,time,zlib
import numpy as np
from shapely import transform
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import substring,unary_union
from shapely.strtree import STRtree
from zoneinfo import SHEETS,bounds,xy
DIR='data/roads';LITE='data/all/osm_ground.pkl';FULL='data/all/osm.pkl'
TYPICAL=dict(motorway=14,trunk=13,primary=11,secondary=9,tertiary=7,unclassified=5.5,residential=5,living_street=4.5,service=4,track=3,motorway_link=6,trunk_link=6,primary_link=5.5,secondary_link=5.5,tertiary_link=5)
MAJOR=('motorway','trunk','primary','secondary','tertiary','motorway_link','trunk_link','primary_link','secondary_link','tertiary_link')
RANK={h:k for k,h in enumerate(('track','service','living_street','residential','unclassified','tertiary_link','secondary_link','primary_link','trunk_link','motorway_link','tertiary','secondary','primary','trunk','motorway'))}
DIRT={'unpaved','ground','dirt','gravel','fine_gravel','compacted','earth','mud','sand','grass','pebblestone','rock'}
def osm():
    """снимок OSM без зданий: читается в несколько раз быстрее, обновляется сам"""
    if not os.path.exists(LITE) or os.path.getmtime(LITE)<os.path.getmtime(FULL):
        with open(FULL,'rb') as f:q=pickle.load(f)
        q=dict(node=[n for n in q['node'] if n[1]],way=[w for w in q['way'] if w[1] and not('building' in w[1] and len(w[1])<12 and not w[1].get('highway'))],area=[a for a in q['area'] if not a[2].get('building')])
        with open(f'{LITE}.{os.getpid()}','wb') as f:pickle.dump(q,f,protocol=5)
        os.replace(f'{LITE}.{os.getpid()}',LITE)
    with open(LITE,'rb') as f:return pickle.load(f)
def csv_widths():
    # ширина: поправки глазами (roads_fix.csv) > замер по снимку > норма; число полос — тоже, когда снимок спорит с OSM
    W={};L={}
    with open('pipeline/tables/roads_width.csv') as f:
        for r in list(csv.reader(f))[1:]:
            if r[5]:W[int(r[0])]=float(r[5])
    if os.path.exists('pipeline/tables/roads_sat.csv'):
        with open('pipeline/tables/roads_sat.csv') as f:
            for r in list(csv.reader(f))[1:]:
                W[int(r[0])]=float(r[1])
                if r[4]:L[int(r[0])]=int(r[4])
    if os.path.exists('pipeline/tables/roads_median.csv'):   # между половинами на снимке газон: они не смыкаются
        with open('pipeline/tables/roads_median.csv') as f:W.update((int(r[0]),float(r[1])) for r in list(csv.reader(f))[1:])
    with open('pipeline/tables/roads_fix.csv') as f:
        for r in list(csv.reader(f))[1:]:W[int(r[0])]=float(r[2]);L[int(r[0])]=int(r[1])
    return W,L
digit=lambda v:int(v) if v and v.split(';')[0].isdigit() and (v:=v.split(';')[0]) else 0
unit=lambda v:v/(math.hypot(*v) or 1)
wrap=lambda a:(a+math.pi)%(2*math.pi)-math.pi
# ---- оси
def curve(P,pin,Ta,Tb,R):
    """ломаная → плавная линия. P — точки, pin — через эту точку линия обязана пройти, Ta и Tb — направления на концах (или None), R — радиус скругления угла.
    Возвращает точки и для каждой — номер исходного узла или −1"""
    keep=[0]   # дрожь съёмки: между обязательными точками линия спрямляется с точностью 15 см
    F=[0,*(k for k in range(1,len(P)-1) if pin[k]),len(P)-1]
    for a,b in zip(F,F[1:]):
        if b-a>1:
            M=P[a:b+1];todo=[(0,b-a)];hold=set()
            while todo:
                i,j=todo.pop()
                if j-i<2:continue
                d=M[j]-M[i];l=math.hypot(*d);q=M[i+1:j]-M[i];h=np.abs(d[0]*q[:,1]-d[1]*q[:,0])/l if l>.01 else np.hypot(*q.T);k=int(h.argmax())
                if h[k]>.15:k+=i+1;hold.add(k);todo+=[(i,k),(k,j)]
            for k in sorted(hold):
                if math.dist(P[a+k],P[keep[-1]])>1.2 and math.dist(P[a+k],P[b])>1.2:keep.append(a+k)
        keep.append(b)
    Q=P[keep];n=len(Q)
    D=np.diff(Q,axis=0);L=np.hypot(D[:,0],D[:,1])
    if n<2 or L.min()<.05:return P,list(range(len(P)))
    U=D/L[:,None];th=np.zeros(n);A=np.arctan2(U[:,1],U[:,0])
    for k in range(1,n-1):th[k]=wrap(A[k]-A[k-1])
    I=[None]*n;Oo=[None]*n;soft=[None]*n   # входящее и исходящее направление; soft — угол срезается дугой
    for k in range(1,n-1):
        t=abs(th[k]);near=max((abs(th[j]) for j in(k-1,k+1) if 0<j<n-1 and th[j]*th[k]>0),default=0);arc=near>t*.3
        if t>math.radians(62) or t>math.radians(10) and not arc:
            if not pin[keep[k]] and t<math.radians(165):
                c=1/math.cos(t/2)-1;r=min(R,2.2/c if c>0 else R);soft[k]=min(r*math.tan(t/2),.45*L[k-1],.45*L[k]);continue
            if t>math.radians(62):continue
        a,b=min(L[k-1],3*L[k]),min(L[k],3*L[k-1]);I[k]=Oo[k]=unit(U[k-1]*b+U[k]*a)
    if Ta is not None:Oo[0]=Ta
    if Tb is not None:I[-1]=Tb
    out=[Q[0]];ids=[0]
    for k in range(n-1):
        a=Q[k]+U[k]*(soft[k] or 0);b=Q[k+1]-U[k]*(soft[k+1] or 0);l=math.dist(a,b);t0,t1=Oo[k],I[k+1]
        d0=0 if t0 is None else wrap(math.atan2(t0[1],t0[0])-A[k]);d1=0 if t1 is None else wrap(A[k]-math.atan2(t1[1],t1[0]))
        if max(abs(d0),abs(d1))>math.radians(.6) and l>.8:
            lim=lambda d,o:min(l/3,(1.8/.75 if d*o>0 and abs(o)>abs(d)*.35 else .2/.44)/max(.02,abs(math.sin(d))))
            edge=lambda d:min(l*.45,2.4/(.44*max(.06,abs(math.sin(d)))),16)   # у съезда касательная длиннее: он плавно отходит от дороги
            h0=edge(d0) if not k and Ta is not None and abs(d0)>.1 else lim(d0,d1);h1=edge(d1) if k==n-2 and Tb is not None and abs(d1)>.1 else lim(d1,d0)
            c0=a+(t0 if t0 is not None else U[k])*h0;c1=b-(t1 if t1 is not None else U[k])*h1;m=max(3,min(20,int(math.degrees(abs(d0)+abs(d1))/6)+3))
            for s in np.arange(1,m)/m:out.append(a*(1-s)**3+c0*3*s*(1-s)**2+c1*3*s*s*(1-s)+b*s**3);ids.append(-1)
        if soft[k+1]:
            c=Q[k+1];e=c+U[k+1]*soft[k+1];m=max(3,int(math.degrees(abs(th[k+1]))/8))
            for s in np.arange(0,m+1)/m:out.append(b*(1-s)**2+c*2*s*(1-s)+e*s*s);ids.append(-1)
        else:out.append(Q[k+1]);ids.append(keep[k+1])
    o=[out[0]];oi=[0]
    for p,i in zip(out[1:],ids[1:]):   # совпавшие точки
        if math.dist(p,o[-1])<.02:
            if i>=0:
                if oi[-1]>=0:o.append(p);oi.append(i)
                else:o[-1]=p;oi[-1]=i
            continue
        o.append(p);oi.append(i)
    return np.array(o),oi
def thin(P,ids):   # точки дуг, без которых линия та же с точностью 4 см; узлы OSM остаются
    o=[0]
    for k in range(1,len(P)-1):
        if ids[k]>=0:o.append(k);continue
        a,b=P[o[-1]],P[k+1];M=P[o[-1]+1:k+1]-a;d=b-a;l=math.hypot(*d) or 1
        if np.abs(d[0]*M[:,1]-d[1]*M[:,0]).max()/l>.04:o.append(k)
    o.append(len(P)-1);return P[o],[ids[k] for k in o]
def line_(q):return thin(*curve(*q))
def fit(n,f,one,w):   # полос не больше, чем входит по ширине: уже 2,7 м полос не бывает
    m=max(1,min(n,int((w-.3)/2.7)))
    if one:return m,m,True
    if m<n and m>2 and m%2 and n%2==0:m-=1
    return m,max(1,min(m-1,round(f*m/n))) if m>1 else 1,False
def axes(O):
    W={};use=collections.Counter();X=[bounds(s['rect']) for s in SHEETS.values()];F=(min(b[0] for b in X)-3000,min(b[1] for b in X)-3000,max(b[2] for b in X)+3000,max(b[3] for b in X)+3000);(wide,seen)=csv_widths()
    for i,t,p in O['way']:
        if len(p)<2 or 'highway' not in t:continue
        for q in p:use[q[0]]+=1
        h=t['highway']
        if h not in TYPICAL or t.get('area')=='yes':continue
        c=np.array([xy(a,b) for _,a,b in p])
        if not(F[0]<c[0][0]<F[2] and F[1]<c[0][1]<F[3]):continue
        d=np.r_[True,np.hypot(*np.diff(c,axis=0).T)>.02];n=[q[0] for q,k in zip(p,d) if k];c=c[d]
        if n[-1]!=p[-1][0] and len(n)>1:n[-1]=p[-1][0]
        if len(n)<2:continue
        tag=digit(t.get('lanes'));lanes=seen.get(i,tag);w=wide.get(i,TYPICAL[h]);one=t.get('oneway') in('yes','1','-1') or t.get('junction') in('roundabout','circular') or h in('motorway','motorway_link')
        dirt=t.get('surface') in DIRT or 'surface' not in t and (h=='track' or t.get('tracktype') in('grade2','grade3','grade4','grade5'))
        if not lanes:lanes=1 if dirt or RANK[h]<4 else max(1,round(w/3.6)) if one else 2*max(1,round(w/7.2)) if w>5.8 else 1
        f=digit(t.get('lanes:forward')) or (lanes-digit(t.get('lanes:backward')) if digit(t.get('lanes:backward')) else (lanes+1)//2)
        if i in seen and seen[i]!=tag:f=(lanes+1)//2
        if i not in wide and not dirt and tag and RANK[h]>=5:w={1:4.75,2:8,3:11,4:13.5,5:17.25}.get(lanes,lanes*3.3+.5)   # ширину не измерить, а полосы известны: медианы замеров города
        W[i]=dict(t=t,n=n,c=c,w=w,dirt=dirt,lanes=fit(lanes,min(lanes,max(0,f)),one,w))
    tagged={n[0] for n in O['node'] if n[1].get('highway')};at=collections.defaultdict(list)
    for i,v in W.items():
        for k in set(v['n']):at[k].append(i)
    # продолжение дороги за каждым концом: самое прямое, взаимное
    def away(i,e):   # направление от узла внутрь линии
        c=W[i]['c'];a=c[-1] if e else c[0];j=-2 if e else 1;b=c[j]
        while math.dist(a,b)<4 and abs(j)<len(c)-1:j+=-1 if e else 1;b=c[j]
        return unit(b-a)
    legs=collections.defaultdict(list)
    for i,v in W.items():
        if v['n'][0]!=v['n'][-1]:
            for e in(0,1):legs[v['n'][-1 if e else 0]].append((i,e))
        else:legs[v['n'][0]]+=[(i,0),(i,1)]
    mate={};tang={}
    for k,L in legs.items():
        inner=[i for i in at[k] if k in W[i]['n'][1:-1]]
        S=sorted((math.acos(max(-1,min(1,-float(away(*a)@away(*b)))))+.12*abs(RANK[W[a[0]]['t']['highway']]-RANK[W[b[0]]['t']['highway']])*.3,x,y) for x,a in enumerate(L) for y,b in enumerate(L) if x<y);done=set()
        # двусторонняя улица расходится на две односторонние: ствол идёт прямо, ветви отходят от него
        one=[W[i]['lanes'][2] for i,_ in L];split=len(L)==3 and sum(one)==2 and not inner
        for s,x,y in S:
            if s>math.radians(58) or x in done or y in done or split and one[x] and one[y]:continue
            done|={x,y};a,b=L[x],L[y];mate[a]=b;mate[b]=a
            if split:
                q=x if not one[x] else y;d=away(*L[q])
                for z in range(3):
                    if z!=q and float(-away(*L[z])@d)>.6:tang[L[z]]=-d
                    elif z==q:tang[L[z]]=d
            else:
                u,v=away(*a),away(*b);la,lb=(min(40,math.dist(W[i]['c'][-1 if e else 0],W[i]['c'][-2 if e else 1])) for i,e in(a,b));t=unit(u*min(lb,3*la)-v*min(la,3*lb));tang[a]=t;tang[b]=-t
        for x,a in enumerate(L):   # съезд или ветка, которая отходит от проходящей дороги под острым углом
            if a in tang:continue
            d=away(*a);C=[]
            for i in inner:
                c=W[i]['c'];j=W[i]['n'].index(k,1);C.append(unit(c[j+1]-c[j-1]))
            C+=[tang[b] for b in L if b in tang and b!=a]
            for c in C:
                s=float(c@d)
                if abs(s)>.72 and (W[a[0]]['t']['highway'].endswith('_link') or W[a[0]]['lanes'][2]):tang[a]=c*(1 if s>0 else -1);break
    for _ in range(2):   # короткая вставка с другим числом полос между одинаковыми — ошибка карты, а не сужение
        for i,v in W.items():
            a,b=mate.get((i,0)),mate.get((i,1))
            if not a or not b or a[0]==b[0] or v['dirt'] or np.hypot(*np.diff(v['c'],axis=0).T).sum()>70:continue
            p,q=W[a[0]]['lanes'],W[b[0]]['lanes'];n,f,one=v['lanes']
            if p[2]==q[2]==one and p[0]==q[0]!=n and p[0]*2.7+.3<=max(v['w'],min(W[a[0]]['w'],W[b[0]]['w'])):v['w']=max(min(v['w'],max(W[a[0]]['w'],W[b[0]]['w'])),min(W[a[0]]['w'],W[b[0]]['w']));v['lanes']=(p[0],p[0] if one else p[1] if a[1]==1 else p[0]-p[1],one)
    fresh=-1;job=[]
    for i,v in W.items():
        n=v['n'];pin=[k in(0,len(n)-1) or use[q]>1 or q in tagged for k,q in enumerate(n)];Ta,Tb=tang.get((i,0)),tang.get((i,1));h=v['t']['highway']
        job.append((v['c'],pin,Ta,None if Tb is None else -Tb,24 if h in MAJOR else 9))
    with cf.ProcessPoolExecutor(8) as ex:lines=list(ex.map(line_,job,chunksize=600))
    for (i,v),(P,ids) in zip(W.items(),lines):
        n=v['n'];N=[]
        for q in ids:
            if q<0:N.append(fresh);fresh-=1
            else:N.append(n[q])
        v['n']=N;v['g']=LineString(P);del v['c']
        e=[]
        for k in(0,1):
            m=mate.get((i,k));o=W[m[0]] if m else None;e.append(max(v['w'],o['w']) if o and abs(o['w']-v['w'])<14 and v['w']>4.6 else v['w'])
        v['e']=e;v['mate']=[mate.get((i,k)) for k in(0,1)]
    return W
TAPER=lambda l:min(22.,l*.45)
def width_at(v,s):
    l=v['g'].length;t=TAPER(l) or 1;w=v['w'];ez=lambda u:u*u*(3-2*u)
    return w+(v['e'][0]-w)*ez(max(0,1-s/t))+(v['e'][1]-w)*ez(max(0,1-(l-s)/t))
def body(v,p=None,s0=0.,quad=6):
    """полотно куска оси p, который начинается на пути s0: ширина меняется клином"""
    p=v['g'] if p is None else p;w=v['w']
    if max(v['e'])-w<.25:return p.buffer(w/2,quad_segs=quad)
    l=p.length;n=max(2,math.ceil(min(l,2*TAPER(v['g'].length))/3));S=sorted({0.,l,*(s for s in np.linspace(0,TAPER(v['g'].length),n)-s0 if 0<s<l),*(s for s in v['g'].length-np.linspace(0,TAPER(v['g'].length),n)-s0 if 0<s<l),*(p.project(Point(c)) for c in p.coords[1:-1])})
    D=[p.interpolate(s).buffer(width_at(v,s0+s)/2,quad_segs=5) for s in S]
    return unary_union([unary_union([a,b]).convex_hull for a,b in zip(D,D[1:])])
# ---- цепочки: одна улица с одинаковыми полосами — одна линия, поэтому штрихи и сплошные не рвутся на границах отрезков OSM
def chains(W):
    sign=lambda i:(W[i]['lanes'][0],W[i]['lanes'][2],W[i]['dirt'],W[i]['t'].get('busway:right'),W[i]['t']['highway'].endswith('_link'),W[i]['t'].get('lane_markings')=='no')
    used=set();out=[]
    def step(i,e):   # следующая линия за концом e
        m=W[i]['mate'][e]
        if not m or m[0] in used or sign(m[0])!=sign(i) or W[i]['n'][0]==W[i]['n'][-1]:return None
        same=m[1]!=e;f,l=W[i]['lanes'][1],W[i]['lanes'][0]
        if W[i]['lanes'][2]:return m if same else None
        return m if W[m[0]]['lanes'][1]==(f if same else l-f) or l<2 else None
    for i in W:
        if i in used:continue
        used.add(i);F=[(i,1)];B=[]
        while q:=step(*F[-1]):used.add(q[0]);F.append((q[0],1-q[1]))
        if W[i]['n'][0]!=W[i]['n'][-1]:
            a=(i,0)
            while q:=step(*a):used.add(q[0]);a=(q[0],1-q[1]);B.append((q[0],q[1]))   # (линия, конец, которым она смотрит вперёд)
        out.append(B[::-1]+F)
    return out
class Way:   # цепочка с путём: место на оси, ширина, поперечник
    def __init__(s,W,C,cut):
        s.C=C;s.W=W;v=W[C[-1][0]] if len(C)==1 else W[max((c[0] for c in C),key=lambda i:W[i]['g'].length)];s.v=v;P=[];s.at={};s.span=[];s.off=[];l=0.
        for i,e in C:
            g=W[i]['g'];c=np.array(g.coords);n=W[i]['n'];c,n=(c,n) if e else (c[::-1],n[::-1]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
            for k,q in enumerate(n):s.at.setdefault(q,l+d[k])
            for a,b in cut.get(i,()):a,b=(a,b) if e else (g.length-b,g.length-a);s.off.append((l+a,l+b))
            s.span.append((i,e,l,l+g.length));P+=list(c) if not P else list(c[1:]);l+=g.length
        s.g=LineString(P);s.l=s.g.length;s.P=np.array(P);s.S=np.r_[0,np.cumsum(np.hypot(*np.diff(s.P,axis=0).T))];d=np.diff(s.P,axis=0);d/=np.hypot(*d.T)[:,None]+1e-9
        t=np.vstack([d[:1],d[:-1]+d[1:],d[-1:]]);t/=np.hypot(*t.T)[:,None]+1e-9;s.N=np.c_[-t[:,1],t[:,0]];s.D=d
        K=sorted({0.,s.l,*(q for i,e,a,b in s.span for q in(a,b,*(a+TAPER(b-a)*k/4 for k in range(1,5)),*(b-TAPER(b-a)*k/4 for k in range(1,5))))});s.K=np.array(K);s.V=np.array([s._w(k) for k in K])
        # направление по ходу движения и число полос вперёд — для цепочки, а не для линии
        n,f,one=v['lanes'];e=dict(C)[next(i for i in dict(C) if W[i] is v)];s.n,s.one=n,one;s.f=f if e or one else n-f;s.back=one and (not e)!=(v['t'].get('oneway')=='-1')
    def _w(s,k):
        for i,e,a,b in s.span:
            if a<=k<=b+1e-6:return width_at(s.W[i],k-a if e else b-k)
        return s.v['w']
    def w(s,k):return np.interp(k,s.K,s.V)
    def frame(s):
        """где красить: k — путь через 4 м, lo и hi — края своего асфальта (влево — плюс), a и b — ровная рамка полос. Сужения не круче 1:10"""
        s.k=np.unique(np.r_[np.arange(0,s.l,4.),s.l,s.K]);v=np.interp(s.k,s.K,s.V)
        for r in(range(1,len(v)),range(len(v)-2,-1,-1)):
            for j in r:
                i=j-1 if r.step>0 else j+1;v[j]=min(v[j],v[i]+abs(s.k[j]-s.k[i])*.2)
        s.hi=v/2;s.lo=-v/2;s.a=s.lo;s.b=s.hi
    def pos(s,k):p=s.g.interpolate(k);return p.x,p.y
    def dir(s,k):j=min(len(s.D)-1,max(0,int(np.searchsorted(s.S,k,'right'))-1));return s.D[j]
    def side(s,f,a=0.,b=None):
        """линия вдоль оси на расстоянии f(край справа, край слева), от a до b: точки и путь"""
        b=s.l if b is None else b;K=np.array(sorted({a,b,*s.S[(s.S>a)&(s.S<b)],*(s.k[(s.k>a)&(s.k<b)] if np.ptp(s.b)>.1 or np.ptp(s.a)>.1 else ())}))
        K=K[np.r_[True,np.diff(K)>.05]] if len(K)>2 else K
        N=np.c_[np.interp(K,s.S,s.N[:,0]),np.interp(K,s.S,s.N[:,1])];N/=np.hypot(*N.T)[:,None]+1e-9
        return np.c_[np.interp(K,s.S,s.P[:,0]),np.interp(K,s.S,s.P[:,1])]+N*(f(np.interp(K,s.k,s.a),np.interp(K,s.k,s.b))*np.ones(len(K)))[:,None],K
def spans(l,off):   # что осталось от [0, l] без кусков off
    o=[];s=0.
    for a,b in sorted(off):
        if a-s>.05:o.append((s,a))
        s=max(s,b)
    if l-s>.05:o.append((s,l))
    return o
def straight(l):   # линия с изломом круче 18° рвётся в этом месте
    c=np.array(l.coords)
    if len(c)<3:return [l]
    v=np.diff(c,axis=0);a=np.arctan2(v[:,1],v[:,0]);t=np.abs((np.diff(a)+np.pi)%(2*np.pi)-np.pi);K=[0,*(np.nonzero(t>math.radians(18))[0]+1),len(c)-1]
    return [l] if len(K)<3 else [LineString(c[i:j+1]) for i,j in zip(K,K[1:]) if j>i]
def tidy(M,ZG,ZT):
    """последний проход по всему городу: линия не идёт вплотную к другой, не пересекает её и не лежит на переходе"""
    first={2:0,7:1,4:2,5:3,6:4,0:5,1:6,3:7};O=sorted(range(len(M)),key=lambda k:(first.get(M[k][0],9),-M[k][2].length));L=[m[2] for m in M];T=STRtree(L);done={};out=[]
    for k in O:
        code,s0,l=M[k];g=l
        for j in ZT.query(l,predicate='intersects'):g=g.difference(ZG[j])
        for j in T.query(l,predicate='dwithin',distance=1.7):
            if j==k or j not in done or code==7 or M[j][0]==7:continue
            for o in done[j]:
                b=o.buffer(1.7,cap_style=2)
                if g.intersection(b).length>3 and o.intersection(l.buffer(1.7,cap_style=2)).length>3:g=g.difference(b)
                elif g.crosses(o):g=g.difference(g.intersection(o).buffer(3))
        P=[p for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' for p in(straight(q) if code<7 else [q]) if p.length>=5 or code==7 and p.length>2];done[k]=P
        for p in P:out.append((code,s0 if p is l else round(s0+l.project(Point(p.coords[0])),1),p))
    return out
SEED=lambda s:zlib.crc32(str(s).encode())
_job={}
def _part(q):return _job['one'](q)
def marking(O,W,cut):
    at=collections.defaultdict(list)
    for i,v in W.items():
        for k in set(v['n']):
            if k>0:at[k].append(i)
    ways=[Way(W,c,cut) for c in chains(W)];of={i:w for w in ways for i,_ in w.C};node={q[0]:q[1] for q in O['node'] if q[1].get('highway') in('crossing','traffic_signals')};spot={q[0]:xy(*q[2:4]) if len(q)>3 else xy(*q[2]) for q in O['node'] if q[0] in node}
    ground={i:unary_union([substring(v['g'],a,b) for a,b in spans(v['g'].length,cut.get(i,()))] or [LineString()]) for i,v in W.items()}
    I=list(W);G=[body(W[i]) if max(W[i]['e'])-W[i]['w']>.25 else W[i]['g'].buffer(W[i]['w']/2,quad_segs=3) for i in I];B=dict(zip(I,G));low=[i for i in I if not ground[i].is_empty];T=STRtree([ground[i] for i in low])
    marks=[];wear=[];zebra=[];stop=[];arrows=[];stat=collections.Counter()
    school=[Point(*xy(*a[3].centroid.coords[0])) for a in O['area'] if a[2].get('amenity') in('school','kindergarten')];ST=STRtree(school)
    rank=lambda i:RANK[W[i]['t']['highway']]
    painted=lambda w:not w.v['dirt'] and w.v['t'].get('lane_markings')!='no' and w.n>=2 and (rank(w.C[0][0])>=5 or w.v['t'].get('lane_markings')=='yes' or digit(w.v['t'].get('lanes'))>=2)
    put=lambda code,P,s0:marks.append((code,round(float(s0),1),LineString(P))) if len(P)>1 else None
    # какая часть асфальта своя: рядом идущие полотна делят его, поэтому каждая линия рисуется один раз
    for w in ways:w.frame();w.mid=[];w.has=painted(w) or any(k in node for k in w.at)
    J=[of[i] for i in low]
    def border(q):
        R=[]
        for x in range(q,len(ways),PARTS):
            w=ways[x]
            if not w.has or w.v['dirt']:continue
            hi,lo=w.hi.copy(),w.lo.copy();run=[];mid=[];r0=max(rank(i) for i,_ in w.C)
            def flush():
                if len(run)>3:mid.append((run[0][0],run[-1][0],[r[1] for r in run],run[0][2]))
                run.clear()
            for m,k in enumerate(w.k):
                if any(a<k<b for a,b in w.off):flush();continue
                d=w.dir(k);n=np.array([-d[1],d[0]]);c=np.array(w.pos(k));p=Point(c);wd=hi[m]-lo[m];hit=None;seen=set()
                for j in T.query(p,predicate='dwithin',distance=wd/2+10):
                    o=J[j]
                    if o is w or id(o) in seen or o.v['dirt']:continue
                    seen.add(id(o));r=o.g.project(p);u=o.dir(r);cs=float(u@d)
                    if abs(cs)<.9 or not .3<r<o.l-.3 or any(a<r<b for a,b in o.off):continue
                    e=np.array(o.pos(r))-c;D=float(e@n);wo=float(np.interp(r,o.k,o.hi-o.lo));gap=abs(D)-(wd+wo)/2;ro=rank(low[j])
                    if abs(D)<.8*math.hypot(*e):continue
                    away=cs*(-1 if w.back else 1)*(-1 if o.back else 1)<0;s=1 if D>0 else -1
                    if w.one and o.one and away and (D>0)!=w.back and min(r0,ro)>=9 and gap<2.2:   # встречная половина той же улицы
                        z=abs(D)*wd/(wd+wo) if gap<0 else wd/2+gap/2
                        if s>0:hi[m]=min(hi[m],z)
                        else:lo[m]=max(lo[m],-z)
                        hit=(k,tuple(c+n*s*z),w.C[0][0]<o.C[0][0]);continue
                    if gap>-.4:continue
                    if abs(ro-r0)<3 and abs(D)>2.6:z=abs(D)*wd/(wd+wo)
                    elif (ro,wo,-o.C[0][0])>(r0,wd,-w.C[0][0]):z=abs(D)-wo/2
                    else:continue
                    if s>0:hi[m]=min(hi[m],z)
                    else:lo[m]=max(lo[m],-z)
                if hit:run.append(hit)
                else:flush()
            flush();R.append((x,hi,lo,mid))
        return R
    PARTS=16;_job['one']=border
    with mp.get_context('fork').Pool(8) as pool:
        for q in pool.map(_part,range(PARTS),chunksize=1):
            for x,hi,lo,mid in q:
                w=ways[x];f=(w.k>6)&(w.k<w.l-6);f=f if f.any() else np.ones(len(w.k),bool);half=w.hi.copy()
                # рамка полос сдвигается целиком, если сосед занимает край почти всю дорогу; местное сужение полосы только обрывает
                a,b=float(np.percentile((lo+half)[f],35)),float(np.percentile((half-hi)[f],35));w.hi,w.lo,w.mid=hi,lo,mid
                if half[f].min()*2-a-b>2.6:w.a=-half+a;w.b=half-b
                w.nn=min(w.n,max(1,int((float(np.median((w.b-w.a)[f]))+.1)/2.7)))
                if w.nn<w.n:
                    if w.one:w.n=w.f=w.nn
                    else:w.f=max(1,min(w.nn-1,round(w.f*w.nn/w.n))) if w.nn>1 else 1;w.n=w.nn
    # переходы по узлам
    band=collections.defaultdict(list);cand=[]
    for k,t in node.items():
        if t['highway']!='crossing' or t.get('crossing')=='unmarked' or t.get('crossing:markings')=='no':continue
        for w in {id(of[i]):of[i] for i in at.get(k,())}.values():
            s=w.at[k];v=next(W[i] for i,_,a,b in w.span if a-1e-6<=s<=b+1e-6);h=v['t']['highway']
            known=t.get('crossing') in('traffic_signals','uncontrolled','zebra','marked') or 'crossing:markings' in t
            if v['dirt'] or h in('service','track') and not known or any(a-2<s<b+2 for a,b in w.off):continue
            p=Point(spot[k]);two='bicolour' in t.get('crossing:markings','') or t.get('crossing')!='traffic_signals' and any(school[j].distance(p)<150 for j in ST.query(p.buffer(150)))
            cand.append((w,s,t.get('crossing')=='traffic_signals',int(two)))
    def stripe(w,s):   # переход занимает только свой асфальт
        lo,hi=float(np.interp(s,w.k,w.lo)),float(np.interp(s,w.k,w.hi))
        if hi-lo<2.4:return None
        d=w.dir(s);c=np.array(w.pos(s))+np.array([-d[1],d[0]])*(lo+hi)/2;return c[0],c[1],hi-lo,math.atan2(d[1],d[0])
    def plate(q,m=0.):x,y,wd,a=q;c,s=math.cos(a),math.sin(a);return Polygon([(x+c*u-s*v,y+s*u+c*v) for u in(1,) for u,v in((-2-m,-wd/2),(2+m,-wd/2),(2+m,wd/2),(-2-m,wd/2))])
    kept=collections.defaultdict(list);cell=lambda q:(int(q[0]//40),int(q[1]//40));cand.sort(key=lambda q:(-rank(q[0].C[0][0]),-q[0].v['w'],q[0].C[0][0],q[1]))
    for w,s,sig,two in cand:
        for step in(0,2.5,-2.5,4.5,-4.5):   # на углу два перехода расходятся, каждый вдоль своей улицы
            q=stripe(w,s+step) if 2<s+step<w.l-2 or not step else None
            if not q:continue
            i,j=cell(q);near=[z for a in(-1,0,1) for b in(-1,0,1) for z in kept[i+a,j+b]];g=plate(q,.3);hit=[z for z in near if z[1].intersection(g).area>.05];same=False
            for z in hit:   # тот же переход, записанный на соседней дороге: один общий
                x,y,wd,a=z[0];c,n=math.cos(a),math.sin(a);da=abs(wrap(a-q[3]));da=min(da,math.pi-da);u=(q[0]-x)*c+(q[1]-y)*n;v=-(q[0]-x)*n+(q[1]-y)*c
                if da<math.radians(30) and abs(u)<4.5:
                    lo,hi=min(-wd/2,v-q[2]/2),max(wd/2,v+q[2]/2)
                    if hi-lo<wd+q[2]+1:z[0]=(x-n*(lo+hi)/2,y+c*(lo+hi)/2,hi-lo,a);z[1]=plate(z[0])
                    same=True
            if same:band[id(w)].append((s,sig));break
            if not hit:
                if any(abs(s-z[0])<5 for z in band[id(w)]):break
                kept[i,j].append([q,plate(q),two]);band[id(w)].append((s+step,sig));stat['переходов']+=1;break
    allz=[z for L in kept.values() for z in L]
    # общий переход после расширения мог задеть другой
    ZT=STRtree([z[1] for z in allz]);bad=set()
    for n,z in enumerate(allz):
        for m in ZT.query(z[1],predicate='intersects'):
            if m!=n and n not in bad and m not in bad and z[1].intersection(allz[m][1]).area>.3:bad.add(n if z[0][2]<allz[m][0][2] else m)
    allz=[z for n,z in enumerate(allz) if n not in bad];ZG=[plate(z[0],.9).buffer(.05) for z in allz];ZT=STRtree(ZG)
    for q,_,two in allz:zebra.append((round(q[0],2),round(q[1],2),round(q[2],2),round(q[3],4),two))
    def one(q):   # улицы независимы: считаются в несколько процессов
      marks.clear();wear.clear();arrows.clear();stat.clear()
      for w in ways[q::PARTS]:
        hard=[];heavy=[];own={i for i,_ in w.C};r0=max(rank(i) for i in own);mine=collections.defaultdict(list)
        for k,s in w.at.items():
            if k<0:continue
            for j in at[k]:
                if j in own:continue
                g=W[j]['g'];n=W[j]['n'];m=n.index(k);c=g.coords;d=w.dir(s);turn=1.
                for a in(m-1,m+1):
                    if 0<=a<len(c):
                        u=np.array(c[a])-np.array(c[m]);u/=math.hypot(*u) or 1;turn=min(turn,1-abs(float(u@d)))
                end=m in(0,len(n)-1);cont=end and s<.1 or end and s>w.l-.1
                if cont and turn<.12 and len(at[k])==2:continue     # та же улица, только полос другое число
                mine[j].append((s,turn,end))
        cutE=[];cutL=[];cutA=[]   # чем рвутся: край; полосы и середина; полотно износа
        for j,Q in mine.items():
            b=B[j];near=unary_union([Point(w.pos(s)).buffer(70) for s,_,_ in Q]);rj=rank(j);slip=all(t<.30 for _,t,_ in Q)
            if W[j]['dirt'] or rj<=1:cutE.append(b.buffer(.8).intersection(near));
            elif slip and rj<r0+1 and not(rj>=10 and r0<10):cutE.append(b.buffer(.2).intersection(near))
            else:
                q=b.buffer(1.6 if rj>=10 else .8).intersection(near);cutE.append(q);cutL.append(q)
                if rj>=10 or r0<=rj:hard+=[s for s,_,_ in Q]
                heavy+=[(s,rj) for s,_,_ in Q]
            if (rj,j)>(r0,min(own)) or any(e and not(s<.1 or s>w.l-.1) for s,_,e in Q) and rj>r0:cutA.append(b.intersection(near))
        U=lambda L:unary_union(L) if L else Polygon()
        z=[]
        for s,_ in band[id(w)]:
            d=w.dir(s);x,y=w.pos(s);h=float(w.w(s))/2+1;u,n=d*2.9,np.array([-d[1],d[0]])*h;c=np.array([x,y]);z.append(Polygon([c+u+n,c+u-n,c-u-n,c-u+n]))
        CE,CL,CA=U(cutE+z),U(cutL+z),U(cutA);free=spans(w.l,w.off);H_=sorted(set(hard));gap=[(a,b) for a,b in zip(H_,H_[1:]) if b-a<36]   # внутри перекрёстка краски нет
        for s,_ in band[id(w)]:
            for q in H_:
                if .1<abs(q-s)<20:gap.append((min(q,s),max(q,s)))
        Zs=sorted(q for q,_ in band[id(w)])      # большой перекрёсток: между двумя переходами с поперечной улицей посередине краски нет
        for a,b in zip(Zs,Zs[1:]):
            if b-a<75 and any(a<q<b and rj_>=min(r0,10) for q,rj_ in heavy):gap.append((a,b))
        paint=spans(w.l,[*w.off,*gap])
        def lay(f,cutter,fn,least=5.,room=2.3):   # линия вдоль дороги, разрезанная перекрёстками, переходами и соседним полотном
            o=f(w.a,w.b)*np.ones(len(w.k));ok=(o<w.hi-room)&(o>w.lo+room);stop=[]
            if not ok.all():
                m=0
                while m<len(ok):
                    if ok[m]:m+=1;continue
                    n=m
                    while n<len(ok) and not ok[n]:n+=1
                    stop.append((w.k[max(0,m-1)],w.k[min(len(ok)-1,n)]));m=n
            for a,b in paint if not stop else spans(w.l,[*w.off,*gap,*stop]):
                if b-a<least:continue
                P,_=w.side(f,a,b);g=LineString(P)
                q=g.difference(cutter) if not cutter.is_empty and g.intersects(cutter) else g
                for p in getattr(q,'geoms',[q]):
                    if p.length<least:continue
                    c=p.coords;s0,s1=w.g.project(Point(c[0])),w.g.project(Point(c[-1]));fn(p,s0,s1,s0>a+1 or a>.1 and not any(abs(a-y)<.2 for _,y in stop) or s0<.6 and a<.1 and w.W[w.C[0][0]]['mate'][1-w.C[0][1]] is None,s1<b-1 or b<w.l-.1 and not any(abs(b-x)<.2 for x,_ in stop) or s1>w.l-.6 and w.W[w.C[-1][0]]['mate'][w.C[-1][1]] is None)
        h=w.v['t']['highway'];fast=h in('motorway','trunk');dash=0 if fast else 1 if r0>=11 else 3
        near_=lambda s:any(abs(s-q)<26 for q in hard) or any(abs(s-q)<7 for q,_ in band[id(w)])
        if painted(w) and w.l>9:
            m=.25;V=lambda k:(lambda a,b:a+m+(b-a-2*m)*k/w.n);bus=w.v['t'].get('busway:right')=='lane'
            for k in range(1,w.n):
                two=not w.one and k==w.f;fwd=(k<w.f) if not w.one else not w.back
                if two and w.n>=3:lay(V(k),CL,lambda p,a,b,x,y:put(2,p.coords,a));continue
                buslane=bus and w.one and k==(w.n-1 if w.back else 1)
                def line(p,a,b,x,y,two=two,fwd=fwd,buslane=buslane):
                    l=p.length
                    if buslane:put(4,p.coords,a);return
                    A=min(22.,l*.4) if x and near_(a) and (two or not fwd) else 0;Z=min(22.,l*.4) if y and near_(b) and (two or fwd) else 0
                    if A>5:put(5,substring(p,0,A).coords,a)
                    else:A=0
                    if Z>5:put(5,substring(p,l-Z,l).coords,b-Z)
                    else:Z=0
                    # перед сплошной — линия приближения 1.6: штрих втрое длиннее просвета
                    a2,b2=A,l-Z
                    if two and b2-a2>40:
                        if A:put(6,substring(p,a2,a2+18).coords,a+a2);a2+=18
                        if Z:put(6,substring(p,b2-18,b2).coords,a+b2-18);b2-=18
                    if b2-a2>5:put(dash,substring(p,a2,b2).coords,a+a2)
                    elif b2-a2>.1:put(5,substring(p,a2,b2).coords,a+a2)
                lay(V(k),CL,line)
        for k0,k1,Q,mine_ in w.mid:   # середина между встречными половинами: двойная сплошная, рисует её одна из них
            if not mine_ or not painted(w):continue
            for a,b in spans(w.l,[*w.off,*gap,(0,k0),(k1,w.l)]):
                P=[q for q,k in zip(Q,np.linspace(k0,k1,len(Q))) if a<=k<=b]
                if len(P)<3:continue
                g=LineString(P).simplify(.12);g=g.difference(CL) if g.intersects(CL) else g
                for p in getattr(g,'geoms',[g]):
                    if p.length>6:put(2,p.coords,0)
        if not w.v['dirt'] and w.v['t'].get('lane_markings')!='no' and (fast or h in('motorway_link','trunk_link')) and w.l>9:   # край проезжей части — только на магистралях, где нет бордюра
            for s in(1,-1):
                lay(lambda a,b,s=s:(b-.32 if s>0 else a+.32),CE,lambda p,a,b,x,y:put(4,p.coords,a),6,.3)
        # стоп-линии и стрелки
        for s,sig in band[id(w)]:
            if not sig or not painted(w) and w.n<2 and r0<10:continue
            n,f=w.n,w.f
            for fwd in((True,False) if not w.one else (not w.back,)):
                q=s-4 if fwd else s+4;ahead=[abs(k-s) for k in hard if (k-s)*(1 if fwd else -1)>0 and abs(k-s)<45];behind=[abs(k-s) for k in hard if (k-s)*(1 if fwd else -1)<=0 and abs(k-s)<45]
                if behind and (not ahead or min(behind)<min(ahead)) or not 2<q<w.l-2 or any(a-3<q<b+3 for a,b in w.off):continue
                a,b=float(np.interp(q,w.k,np.maximum(w.a,w.lo))),float(np.interp(q,w.k,np.minimum(w.b,w.hi)));wd=b-a
                lo,hi=(a+.3,b-.3) if w.one else (a+.3,a+wd*f/n-.2) if fwd else (a+wd*f/n+.2,b-.3)
                if hi-lo<2 or CL.contains(Point(w.pos(q))):continue
                d=w.dir(q);nn=np.array([-d[1],d[0]]);c=np.array(w.pos(q));put(7,[c+nn*lo,c+nn*hi],0);stat['стоп-линий']+=1
        turn=w.v['t'].get('turn:lanes') if w.one else None
        if turn and painted(w) and len(turn.split('|'))==w.n:
            q=(w.l if not w.back else 0)+(-1 if not w.back else 1)*14
            while 6<q<w.l-6 and (CL.intersects(Point(w.pos(q)).buffer(4)) or any(a-6<q<b+6 for a,b in w.off)):q+=-4 if not w.back else 4
            d=w.dir(min(max(q,0),w.l))*(1 if not w.back else -1);nn=np.array([-d[1],d[0]]);wa,wb=float(np.interp(q,w.k,w.a)),float(np.interp(q,w.k,w.b));wd=wb-wa
            for k,x in enumerate(turn.split('|')):
                m=(1 if 'through' in x else 0)|(2 if 'left' in x.replace('merge_to_left','') else 0)|(4 if 'right' in x.replace('merge_to_right','') else 0)
                for back in(0,38):
                    r=q-back*(1 if not w.back else -1)
                    if m and 5<r<w.l-5 and not CL.intersects(Point(w.pos(r)).buffer(3)) and not any(a-6<r<b+6 for a,b in w.off):c=np.array(w.pos(r))+np.array([-w.dir(r)[1],w.dir(r)[0]])*((wb-wd*(k+.5)/w.n) if not w.back else (wa+wd*(k+.5)/w.n));arrows.append((round(c[0],2),round(c[1],2),round(math.atan2(d[1],d[0]),4),m))
        # износ: возраст покрытия — по состоянию из OSM, иначе свой у каждой улицы
        sm=w.v['t'].get('smoothness');name=w.v['t'].get('name');sd=SEED(name or min(own));base={'excellent':1,'good':3,'intermediate':6,'bad':8,'very_bad':9,'horrible':9,'very_horrible':9}.get(sm);age=base if base is not None else [2,3,4,5,6][sd%5] if r0>=10 else [3,4,5,6,7,8][sd%6]
        kind=1 if w.v['dirt'] else 2 if w.v['t'].get('surface') in('concrete','concrete:plates') else 0
        if w.l>7:
            for a,b in free:
                K2=[a,*(q for q in w.K if a+1<q<b-1 and np.ptp(w.V)>.4),b]
                for c,d in zip(K2,K2[1:]):
                    if d-c<1:continue
                    g=substring(w.g,c,d);q=g.difference(CA) if not CA.is_empty and g.intersects(CA) else g
                    for p in getattr(q,'geoms',[q]):
                        if p.length<3:continue
                        s0=w.g.project(Point(p.coords[0]));s1=s0+p.length
                        wear.append((kind,round(float(w.w(s0)),2),round(float(w.w(s1)),2),sd%256,age,w.n if painted(w) or w.n>1 else 1,round(s0,1),(s0>a+.5 or c==a)+2*(s1<b-.5 or d==b),p))
      return list(marks),list(wear),list(arrows),dict(stat)
    keep=dict(stat);_job['one']=one
    with mp.get_context('fork').Pool(8) as pool:R=pool.map(_part,range(PARTS),chunksize=1)
    marks[:]=[m for q in R for m in q[0]];wear[:]=[m for q in R for m in q[1]];arrows[:]=[m for q in R for m in q[2]];stat.clear();stat.update(keep)
    for q in R:stat.update(q[3])
    marks[:]=tidy(marks,ZG,ZT)
    # автобусные остановки: жёлтый зигзаг 1.17 у бордюра
    M=[w for w in ways if painted(w) and rank(w.C[0][0])>=10];MT=STRtree([w.g for w in M])
    for q in O['node']:
        if q[1].get('highway')!='bus_stop':continue
        p=Point(*(xy(*q[2:4]) if len(q)>3 else xy(*q[2])));j=MT.nearest(p);w=M[j]
        if w.g.distance(p)>w.v['w']/2+9:continue
        s=w.g.project(p);d=w.dir(s);c=np.array(w.pos(s));side=1 if float((np.array(p.coords[0])-c)@np.array([-d[1],d[0]]))>0 else -1
        if w.one and side==(1 if not w.back else -1) or s<14 or s>w.l-14 or any(a-14<s<b+14 for a,b in w.off) or any(abs(s-z)<16 for z,_ in band[id(w)]):continue
        K=np.linspace(s-10,s+10,11);P=[]
        for n,k in enumerate(K):e=w.dir(k);o=side*(float(w.w(k))/2-(.45 if n%2 else 1.75));P.append(np.array(w.pos(k))+np.array([-e[1],e[0]])*o)
        g=LineString(P)
        if not any(i not in dict(w.C) and B[i].intersects(g) for i in(low[k] for k in T.query(g.buffer(12)))):put(8,P,0);stat['остановок']+=1
    print('цепочек',len(ways),'линий',len(marks),'полотен',len(wear),'стрелок',len(arrows),dict(stat));return dict(marks=marks,wear=wear,zebra=zebra,arrows=arrows)
def fresh():return os.path.exists(DIR+'/ready') and os.path.getmtime(DIR+'/ready')>max(map(os.path.getmtime,(FULL,'pipeline/tables/roads_width.csv','pipeline/tables/roads_sat.csv','pipeline/tables/roads_median.csv','pipeline/tables/roads_fix.csv')))
def load(sheet):
    """дороги листа с запасом 80 м"""
    if not fresh():main()
    with open(f'{DIR}/{sheet}.pkl','rb') as f:return pickle.load(f)
def save(d):
    """каждому листу свой файл: иначе каждый запуск ground читал бы весь город"""
    os.makedirs(DIR,exist_ok=True);I=list(d['lines']);L=[v['g'] for v in d['lines'].values()];TL=STRtree(L);TM,TW=(STRtree([q[-1] for q in d[k]]) for k in('marks','wear'))
    for s,v in SHEETS.items():
        x0,y0,x1,y1=bounds(v['rect']);b=box(x0-80,y0-80,x1+80,y1+80);on=lambda q:x0<=q[0]<x1 and y0<=q[1]<y1
        o=dict(lines={I[k]:d['lines'][I[k]] for k in sorted(TL.query(b))},marks=[d['marks'][k] for k in sorted(TM.query(b))],wear=[d['wear'][k] for k in sorted(TW.query(b))],zebra=[q for q in d['zebra'] if on(q)],arrows=[q for q in d['arrows'] if on(q)])
        with open(f'{DIR}/{s}.pkl','wb') as f:pickle.dump(o,f,protocol=5)
    open(DIR+'/ready','w').close()
def main():
    import levels
    t=time.time();O=osm();W=axes(O);print('оси',len(W),round(time.time()-t),'с')
    levels.main(W);print('эстакады и тоннели',round(time.time()-t),'с')
    with open('data/levels.json') as f:cut={int(k):v for k,v in json.load(f)['cut'].items()}
    d=dict(lines=W,**marking(O,W,cut))
    save(d);print('готово за',round(time.time()-t),'с')
if __name__=='__main__':main()
