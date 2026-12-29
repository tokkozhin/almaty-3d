"""Земля листов (data/zones/<лист>/ground.gzbin) → клетки карты web/public/cells/<i>_<j>.gzbin и общий список web/src/cells.json.
Деревья лежат отдельно: woods.py.
Клетка самодостаточна: кроме своей земли в ней лежат дороги соседей у края (around) и целые эстакады, тоннели и въезды в паркинги, которые её задевают.
Каждую такую постройку рисует по частям та клетка, где часть стоит, поэтому двойников на стыках нет.
Запуск: python district.py cells [лист…]; без имён — все листы и список клеток."""
import boot
import json,gzip,zlib,os,glob,math,sys,collections
import concurrent.futures as cf,woods
import series as serial
from zoneinfo import CELL,GX,GY,SHEETS,Zone,bounds,districts
OUT='web/public/cells';EDGE=14.   # метров дорог соседа, которые клетка держит у себя
SITE=('tunnels','viaducts','garages','cuttings')
def read(p):
    with open(p,'rb') as f:return json.loads(gzip.decompress(f.read()))
def write(p,o):
    b=json.dumps(o,separators=(',',':'),ensure_ascii=False).encode()
    if os.path.exists(p):   # распаковать готовый файл в разы быстрее, чем сжать новый
        with open(p,'rb') as f:q=f.read()
        try:
            if gzip.decompress(q)==b:return 0
        except(OSError,EOFError,zlib.error):pass   # битый файл запишем заново
    with open(p,'wb') as f:f.write(gzip.compress(b,9,mtime=0))
    return 1
def read_series():   # серийные пятиэтажки: series.py
    with open(serial.OUT) as f:return json.load(f)
def put(q):return write(*q)
name=lambda i,j:f'{OUT}/{i}_{j}.gzbin'
frame=lambda i,j,m=0:(GX+i*CELL-m,GY+j*CELL-m,GX+(i+1)*CELL+m,GY+(j+1)*CELL+m)
def clip(p,b):   # куски ломаной внутри рамки
    out=[];cur=[]
    for (x0,y0),(x1,y1) in zip(p[:-1],p[1:]):
        t0,t1,dx,dy=0.,1.,x1-x0,y1-y0;ok=True
        for d,q in((-dx,x0-b[0]),(dx,b[2]-x0),(-dy,y0-b[1]),(dy,b[3]-y0)):
            if d==0:ok=ok and q>=0
            elif d<0:t0=max(t0,q/d)
            else:t1=min(t1,q/d)
        if not ok or t0>=t1:
            if cur:out.append(cur);cur=[]
            continue
        a,e=[round(x0+dx*t0,2),round(y0+dy*t0,2)],[round(x0+dx*t1,2),round(y0+dy*t1,2)]
        if cur and t0==0:cur.append(e)
        else:
            if cur:out.append(cur)
            cur=[a,e]
        if t1<1:out.append(cur);cur=[]
    return out+([cur] if cur else [])
bbox=lambda p,m=0:(min(q[0] for q in p)-m,min(q[1] for q in p)-m,max(q[0] for q in p)+m,max(q[1] for q in p)+m)
hit=lambda a,b:a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
class Roads:   # быстрый ответ, лежит ли точка на дороге: то же, что roadIndex в web/src/zonemap.js
    C=12
    def __init__(s):s.g=collections.defaultdict(list);s.seen=set()
    def add(s,roads):
        for w,_,_,p in roads:
            for a,b in zip(p[:-1],p[1:]):
                l=math.dist(a,b)
                if l<=.01:continue
                r=w/2+3;e=(a[0],a[1],(b[0]-a[0])/l,(b[1]-a[1])/l,l,w/2)
                for i in range(math.floor((min(a[0],b[0])-r)/s.C),math.floor((max(a[0],b[0])+r)/s.C)+1):
                    for j in range(math.floor((min(a[1],b[1])-r)/s.C),math.floor((max(a[1],b[1])+r)/s.C)+1):s.g[i,j].append(e)
    def on(s,x,y,m):
        for a,b,c,d,l,w in s.g.get((math.floor(x/s.C),math.floor(y/s.C)),()):
            u,v=x-a,y-b;t=min(l,max(0,u*c+v*d))
            if (u-t*c)**2+(v-t*d)**2<(w+m)**2:return True
        return False
def piers(v,roads):
    """опоры эстакады: [номер отрезка, доля отрезка]. Не ближе 22 м (переход — 16), не посреди нижней дороги, не под низким пандусом"""
    w,walk,steps,raw=v[:4];P=[p for i,p in enumerate(raw) if not i or math.dist(p[:2],raw[i-1][:2])>.05];step=16 if walk else 22;run=6 if walk else 12;out=[]
    for i in range(1,len(P)):
        a,b=P[i-1],P[i];l=math.dist(a[:2],b[:2]);run+=l
        while run>step:
            t=1-(run-step)/l
            if t<0 or t>1:run-=step;continue
            x,y,h=(a[k]+(b[k]-a[k])*t for k in range(3))
            if h<2.4 or steps and h<3:run-=step;continue
            if roads.on(x,y,.8):
                run-=1.5
                if run<=step:break
                continue
            run-=step;out.append([i,round(t,4)])
    return out
def spans(v):   # середины и рамки отрезков эстакады
    P=v[3];return [((a[0]+b[0])/2,(a[1]+b[1])/2,bbox((a,b),v[0]/2+20)) for a,b in zip(P[:-1],P[1:])]
def split(sheet):
    """клетки листа без соседей; постройки листа отдаются отдельно"""
    d=read(f'data/zones/{sheet}/ground.gzbin');big=SHEETS[sheet].get('stadiums',[]);C={}
    for k,c in d['cells'].items():
        for q in c['courts']:
            if q[0]=='soccer' and any(math.dist(q[1],s)<3 for s in big):q[5:]=[True]   # большой стадион: своя разметка, ворота и мачты
        C[tuple(map(int,k.split(',')))]=c
    return C,{k:d.get(k,[]) for k in SITE}
def district_rows():
    """какой клеткой владеет какой район: тот, которому принадлежит большая часть клетки"""
    from shapely.geometry import Polygon,box
    from shapely.ops import unary_union
    def ring(a):
        n=len(a)//2;x=y=0;o=[]
        for i in range(n):x+=a[i];y+=a[n+i];o.append((x/2,y/2))
        return o
    names={json.load(open(f'districts/{d}/district.json'))['title'].split()[0]:d for d in districts()}
    A={next(v for k,v in names.items() if q['name'].startswith(k)):unary_union([Polygon(ring(r)).buffer(0) for r in q['rings'] if len(r)>7]) for q in read('web/public/db.gzbin')['adm']['items']}
    own={}
    for s in SHEETS.values():
        c,r,w,h=s['rect']
        for i in range(c,c+w):
            for j in range(r,r+h):
                b=box(*frame(i,j));S={d:g.intersection(b).area for d,g in A.items() if g.intersects(b)};own[i,j]=max(S,key=S.get) if sum(S.values())>CELL*CELL*.02 else 'outside'
    return own
def index():
    own=district_rows();I=[k[0] for k in own];J=[k[1] for k in own];i0,j0=min(I),min(J);D=districts();views={v['id'] for d in D for v in json.load(open(f'districts/{d}/district.json'))['views']}
    rows=[''.join(str(D.index(own[i,j])) if (i,j) in own else '.' for i in range(i0,max(I)+1)) for j in range(j0,max(J)+1)]
    links={k:[round((b[0]+b[2])/2),round((b[1]+b[3])/2)] for k,v in SHEETS.items() if k not in views for b in[bounds(v['rect'])]}   # старые ссылки #<участок>
    q=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
    with open('web/src/cells.json','w') as f:f.write('{"i":%d,"j":%d,"districts":%s,\n"links":%s,\n"rows":[\n%s]}\n'%(i0,j0,q(D),q(links),',\n'.join(map(q,rows))))
    return own
def main(names):
    os.makedirs(OUT,exist_ok=True);want=names or list(SHEETS)
    for s in want:Zone(s)
    mine={s:SHEETS[s]['rect'] for s in want}
    # соседние листы нужны ради дорог у края и общих эстакад; если их земли нет в data, берём готовые клетки
    around=[s for s in SHEETS if s in mine or any(hit(bounds(SHEETS[s]['rect']),tuple(v+m for v,m in zip(bounds(r),(-900,-900,900,900)))) for r in mine.values())]
    cells={};site={k:{} for k in SITE};roads=Roads()
    with cf.ProcessPoolExecutor(8) as ex:
        ready=[s for s in around if os.path.exists(f'data/zones/{s}/ground.gzbin')]
        if miss:=[s for s in want if s not in ready]:sys.exit('нет земли, сначала district.py ground: '+', '.join(miss))
        for s,(C,T) in zip(ready,ex.map(split,ready)):
            cells.update({k:(c if s in mine else dict(roads=c['roads'])) for k,c in C.items()})
            for k in SITE:site[k].update({json.dumps(o):o for o in T[k]})
    for s in set(around)-set(ready):
        c,r,w,h=SHEETS[s]['rect']
        for i in range(c,c+w):
            for j in range(r,r+h):
                if os.path.exists(name(i,j)):
                    o=read(name(i,j));cells[i,j]=dict(roads=o['roads'])
                    for k in SITE:site[k].update({json.dumps(v):v for q in o.get(k,()) for v in[[*q[:4],*q[5:]] if k=='viaducts' else q]})
    for c in cells.values():roads.add(c['roads'])
    V=[[*v[:4],piers(v,roads),*v[4:]] for v in site['viaducts'].values() if len(v[3])>1];VB=[bbox(v[3],v[0]/2+20) for v in V];VS=[spans(v) for v in V];VC=collections.defaultdict(dict)   # клетка → её эстакады
    for n,S in enumerate(VS):
        for x,y,f in S:VC[math.floor((x-GX)/CELL),math.floor((y-GY)/CELL)].setdefault(n,[]).append(f)
    TU=[(t,[bbox(q,t[0]) for q in t[2:5]]) for t in site['tunnels'].values()];GA=[(p,bbox(p,5)) for p in site['garages'].values()];CU=[(q,bbox(q[0],20)) for q in site['cuttings'].values()]
    def above(i,j):
        F=[f for L in VC.get((i,j),{}).values() for f in L]
        return [v for n,(v,x) in enumerate(zip(V,VB)) if n in VC[i,j] or any(hit(x,f) for f in F) and any(hit(q[2],f) for q in VS[n] for f in F)] if F else []
    n=0;total=0;jobs=[];trees={};SR=read_series()
    for s in want:
        c0,r0,w,h=SHEETS[s]['rect']
        for i in range(c0,c0+w):
            for j in range(r0,r0+h):
                c=cells[i,j];trees[i,j]=c.pop('trees');b=frame(i,j);e=frame(i,j,EDGE)
                near=[[w_,q] for a in range(i-1,i+2) for d in range(j-1,j+2) if (a,d)!=(i,j) and (a,d) in cells for w_,_,_,p in cells[a,d]['roads'] if hit(bbox(p,w_/2),e) for q in clip(p,tuple(v+m*w_/2 for v,m in zip(e,(-1,-1,1,1))))]
                jobs.append((name(i,j),dict(c,**({'series':q} if(q:={k:SR[k] for k in c['buildings'] if k in SR}) else {}),around=near,viaducts=above(i,j),tunnels=[t for t,X in TU if any(hit(x,b) for x in X)],garages=[p for p,x in GA if hit(x,b)],**({'cuttings':q} if(q:=[p for p,x in CU if hit(x,b)]) else {}))));total+=1
    with cf.ProcessPoolExecutor(8) as ex:n=sum(ex.map(put,jobs,chunksize=12))
    keep=index();woods.save(trees,keep,bool(names))
    for p in glob.glob(OUT+'/*.gzbin'):
        i,j=map(int,os.path.basename(p)[:-6].split('_'))
        if (i,j) not in keep:os.remove(p)
    print('клеток',total,'изменилось',n,'эстакад',len(V),'тоннелей',len(TU),'въездов',len(GA))
if __name__=='__main__':main(sys.argv[1:])
