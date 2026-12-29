"""Ширина крупных дорог по спутниковым снимкам листов: python roads_sat.py → roads_sat.csv (полминуты);
после district.py roads — python roads_sat.py median → roads_median.csv (газон между половинами).
Поперечный профиль снимка усредняется вдоль улицы, кромка — скачок цвета от асфальта к бордюру или газону (приём widths.py).
Меряем дороги, которых нет в roads_width.csv или где там только норма; поправки руками — roads_fix.csv."""
import boot
import collections,concurrent.futures as cf,csv,glob,json,math,os,pickle,sys
import numpy as np
import cv2
from PIL import Image
from shapely.geometry import LineString
import roads,zone_sat as Z
from zoneinfo import Zone
Image.MAX_IMAGE_PIXELS=None
U=np.arange(-20,20.01,.25);PR=dict(motorway=15,trunk=15,primary=11,secondary=11,tertiary=8,primary_link=6,secondary_link=5.5,tertiary_link=5.5,trunk_link=7,motorway_link=7)
def edges(S,w0):
    m=np.median(S,0);sat=m.max(1)-m.min(1);F=cv2.GaussianBlur(np.c_[m.mean(1),sat*1.5,(2*m[:,1]-m[:,0]-m[:,2])*1.5].astype('f4'),(1,5),1.);c0=len(U)//2;out=[]
    for sg in(1,-1):
        f=F[::sg];best=[]
        for k in range(int(max(1.4,w0*.29)/.25),int(min(17.5,w0*.80+1.6)/.25)):
            i=c0+k;a=f[max(c0-2,i-7):i-1].mean(0);b=f[i+1:i+7].mean(0);best.append((np.abs(a-b).sum()/(6+f[c0:i].std(0).sum()/3)-.2*abs(math.log((k*.25)/(w0/2))),k*.25))
        s=max(best);out.append((s[1],s[0]-float(np.median([b[0] for b in best]))))
    return out
def sheet(q):
    id,P=q;z=Zone(id)
    try:g,path=Z.photo(z)
    except Exception:return []
    Q=g.get('z',19);im=np.asarray(Image.open(path).convert('RGB'));R=[]
    for i,s,p,n in P:
        X=p[0]+U*n[0];Y=p[1]+U*n[1];a,b=Z.tile(*p,Q);k=Z.tile(p[0]+10,p[1],Q)[0]-a,Z.tile(p[0],p[1]+10,Q)[1]-b
        u=((a+(X-p[0])/10*k[0]-g['x0'])*256).astype('f4')[None];v=((b+(Y-p[1])/10*k[1]-g['y0'])*256).astype('f4')[None]
        if u.min()<1 or v.min()<1 or u.max()>im.shape[1]-2 or v.max()>im.shape[0]-2:continue
        x0,y0=int(u.min())-1,int(v.min())-1;c=cv2.remap(im[y0:int(v.max())+3,x0:int(u.max())+3],u-x0,v-y0,cv2.INTER_LINEAR)[0];m=c[72:89].astype(int);R.append((i,s,c,float((2*m[:,1]-m[:,0]-m[:,2]).mean())))
    return R
def main():
    W={}
    for f in glob.glob('data/roads/*.pkl'):
        with open(f,'rb') as h:W.update(pickle.load(h)['lines'])
    with open('pipeline/tables/roads_width.csv') as f:have={int(r[0]) for r in list(csv.reader(f))[1:] if r[6] not in('полосы x норма','типовая')}
    D=[(f.split('/')[-2],Zone(f.split('/')[-2])) for f in sorted(glob.glob('data/zones/*/sat.json'))];J=collections.defaultdict(list);V={}
    for i,v in W.items():
        t=v['t']
        if i in have or v['dirt'] or roads.RANK[t['highway']]<5 or v['g'].length<20 or t.get('tunnel') not in(None,'no'):continue
        g=v['g'];m=min(12,g.length*.18);S=np.arange(m,g.length-m,1.5);S=S if len(S)<=240 else np.linspace(m,g.length-m,240);V[i]=v
        for s in S:
            a,b=g.interpolate(max(0,s-1.5)),g.interpolate(min(g.length,s+1.5));p=g.interpolate(s);k=math.hypot(b.x-a.x,b.y-a.y) or 1
            for id,z in D:
                x0,y0,x1,y1=z.box
                if x0<=p.x<x1 and y0<=p.y<y1:J[id].append((i,s,(p.x,p.y),((b.y-a.y)/k,-(b.x-a.x)/k)));break
    P=collections.defaultdict(list)
    with cf.ProcessPoolExecutor(5) as ex:
        for R in ex.map(sheet,J.items()):
            for i,s,c,e in R:P[i].append((s,c,e))
    raw={}
    for i,C in P.items():
        if len(C)<10:continue
        v=V[i];t=v['t'];h=t['highway'];one=v['lanes'][2];L=roads.digit(t.get('lanes'));w0=L*(3.75 if h in('motorway','trunk') else 3.5) if L else PR[h]*(.7 if one and not h.endswith('_link') else 1)
        S=np.array([c for _,c,_ in sorted(C,key=lambda q:q[0])],'f4');A=edges(S,w0);q=np.arange(len(S))//5%2==0;B,E=edges(S[q],w0),edges(S[~q],w0)
        raw[i]=dict(crown=float(np.mean([e>14 for *_,e in C])),w=A[0][0]+A[1][0],d=abs(B[0][0]+B[1][0]-E[0][0]-E[1][0]),cf=min(A[0][1],A[1][1]),L=L,len=v['g'].length,h=h,key=(t.get('name') or t.get('ref'),one,L,h))
    def ok(v):
        q=v['L']*3.5+1 if v['L'] else None
        return v['crown']<.5 and v['d']<=1.1 and v['cf']>=.35 and v['len']>=40 and (5<v['w']<26 if q is None else .75*q<v['w']<(1.35 if v['L']<5 else 1.15)*q)
    G=collections.defaultdict(list);out={}
    for v in raw.values():
        if v['key'][0] and ok(v):G[v['key']].append((v['w'],v['len']))
    def med(q):
        q=sorted(q);n=sum(b for _,b in q)/2
        for a,b in q:
            n-=b
            if n<=0:return a
    for i,v in raw.items():
        g=G.get(v['key'],())
        if ok(v) and v['len']>90 and v['d']<=.6:out[i]=(v['w'],'снимок')
        elif sum(b for _,b in g)>80:out[i]=(med(g),'снимок, улица')
        elif ok(v) and v['d']<=.6:out[i]=(v['w'],'снимок')
    lanes={}
    for i,v in raw.items():   # снимок уверенно спорит с числом полос в OSM: верим снимку
        if i in out or not v['L'] or v['crown']>.3 or v['d']>.6 or v['cf']<.5 or v['len']<60:continue
        q=v['L']*3.5+1
        if v['w']<=.75*q and v['w']>=4:lanes[i]=max(1,round((v['w']-.6)/3.4));out[i]=(v['w'],'снимок против OSM')
        elif v['w']>1.35*q and v['L']<5:out[i]=(1.35*q,'снимок, шире нормы')
    with open('pipeline/tables/roads_sat.csv','w') as f:
        w=csv.writer(f);w.writerow(['osm_id','ширина_м','источник','полос_osm','полос_снимок','класс','длина_м'])
        for i,(a,s) in sorted(out.items()):w.writerow([i,round(a,2),s,raw[i]['L'],lanes.get(i,''),raw[i]['h'],round(raw[i]['len'])])
    pickle.dump(raw,open('data/roads/sat.pickle','wb'));print('дорог',len(V),'с профилем',len(raw),'измерено',len(out),'полосы со снимка',len(lanes))
def green(q):   # где под двойной сплошной между половинами на снимке растёт газон
    id,P=q;z=Zone(id)
    try:g,path=Z.photo(z)
    except Exception:return []
    im=np.asarray(Image.open(path).convert('RGB')).astype(int);Q=g.get('z',19);R=[]
    for n,x,y in P:
        best=0
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                a,b=Z.tile(x+dx,y+dy,Q);v,u=int((b-g['y0'])*256),int((a-g['x0'])*256)
                if 0<=v<im.shape[0] and 0<=u<im.shape[1]:c=im[v,u];best=max(best,2*c[1]-c[0]-c[2])
        R.append((n,best>20))
    return R
def medians():
    """после district.py roads: половины, которые сомкнулись поверх настоящего газона, ужимаются → roads_median.csv"""
    from shapely.strtree import STRtree
    W={};M={}
    for f in glob.glob('data/roads/*.pkl'):
        with open(f,'rb') as h:d=pickle.load(h)
        W.update(d['lines']);M.update((m[2].wkb,m[2]) for m in d['marks'] if m[0]==2)
    I=[i for i in W if W[i]['lanes'][2]];T=STRtree([W[i]['g'] for i in I]);two=STRtree([v['g'] for v in W.values() if not v['lanes'][2] and v['w']>6]);M=list(M.values())
    D=[(f.split('/')[-2],Zone(f.split('/')[-2])) for f in sorted(glob.glob('data/zones/*/sat.json'))];J=collections.defaultdict(list)
    for n,l in enumerate(M):
        if len(two.query(l.interpolate(l.length/2),predicate='dwithin',distance=2.5)):continue
        for s in np.arange(2,l.length-1,4):
            p=l.interpolate(s)
            for id,z in D:
                x0,y0,x1,y1=z.box
                if x0<=p.x<x1 and y0<=p.y<y1:J[id].append(((n,s),p.x,p.y));break
    A=collections.defaultdict(list)
    with cf.ProcessPoolExecutor(5) as ex:
        for R in ex.map(green,J.items()):
            for (n,s),g in R:
                p=M[n].interpolate(s);q=sorted((W[I[j]]['g'].distance(p),I[j]) for j in T.query(p.buffer(14),predicate='intersects'))[:2]
                if len(q)==2:A[tuple(sorted(i for _,i in q))].append((g,q[0][0]+q[1][0]))
    old={}
    if os.path.exists('pipeline/tables/roads_median.csv'):
        with open('pipeline/tables/roads_median.csv') as f:old={int(r[0]):float(r[1]) for r in list(csv.reader(f))[1:]}
    out=dict(old);km=0
    for (i,j),v in A.items():
        if len(v)<8 or sum(g for g,_ in v)<.4*len(v):continue
        k=2*(float(np.median([d for _,d in v]))-2.6)/(W[i]['w']+W[j]['w']);km+=len(v)*4/1000
        if .6<k<1:
            for a in(i,j):out[a]=min(out.get(a,99),round(W[a]['w']*k,2))
    with open('pipeline/tables/roads_median.csv','w') as f:
        w=csv.writer(f);w.writerow(['osm_id','ширина_м']);w.writerows(sorted(out.items()))
    print('половин с газоном между ними',len(out),'км',round(km,1))
if __name__=='__main__':medians() if sys.argv[1:]==['median'] else main()
