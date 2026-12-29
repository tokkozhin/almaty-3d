"""Сверка высот домов с фотонами ICESat-2 (ATL03). Крыша — фотоны внутри контура, земля — фотоны того же луча рядом с домом.
python icesat_buildings.py ПАПКА_С_JSON -> data/icesat/buildings.json"""
import boot
import sys,glob,os,json,pickle;from common import *;from terrain import Land;import shapely;from shapely.strtree import STRtree;from scipy import ndimage as nd;from multiprocessing import Pool
AMIN=60;G=Land();g=np.load('data/icesat/egm08.npz')
def N(la,lo):t=g['t'];return nd.map_coordinates(g['a'],[(la-t[5])/t[4]-.5,(lo-t[2])/t[0]-.5],order=1,mode='nearest')
def init():
    global B,T,E;B=pickle.load(open('data/all/bld.pkl','rb'));B['P']=np.array(B['P'],object);T=STRtree(B['P']);E=shapely.area(B['P'])
def one(p):
    out=[]
    try:J=json.load(open(p))
    except Exception:return out
    for b,s in enumerate(J):
        a=[q for v in s['series'] if v['name'] in('High','Medium') for q in v['data']]
        if len(a)<200:continue
        a=np.array(a);la,lo=a[:,0],a[:,1];x,y=(lo-LON0)*KX,(la-LAT0)*KY;k=shapely.contains_xy(G.zone,x,y);x,y,z=x[k],y[k],(a[:,2]-N(la,lo))[k]
        if len(x)<200:continue
        r=z-(G.H(x,y)+G.Z0);k=abs(r)<200;x,y,r=x[k],y[k],r[k];o=np.argsort(y);x,y,r=x[o],y[o],r[o];pt=shapely.points(x,y);i,j=T.query(pt,predicate='intersects');inb=np.zeros(len(x),bool);inb[i]=True
        near=np.zeros(len(x),bool);near[np.unique(T.query(pt,predicate='dwithin',distance=4)[0])]=True
        for f in np.unique(j[E[j]>AMIN]):
            m=i[j==f];q=B['P'][f].buffer(-3 if E[f]>250 else -1.5)
            if q.is_empty:continue
            m=m[shapely.contains_xy(q,x[m],y[m])]
            if len(m)<(20 if E[f]>250 else 8):continue
            c=y[m].mean();u=slice(*np.searchsorted(y,[c-90,c+90]));e=r[u][~near[u]];d=np.hypot(x[u][~near[u]]-x[m].mean(),y[u][~near[u]]-c);e=e[d<90]
            if len(e)<25:continue
            gr=np.percentile(e,20);w=r[m]-gr;up=w[w>2.2]
            if len(up)<.6*len(m):continue
            h=np.percentile(up,70);spread=np.percentile(up,85)-np.percentile(up,40)
            out.append((int(f),float(h),float(spread),len(m),float(np.ptp(y[m])),os.path.basename(p)[:10]))
    return out
if __name__=='__main__':
    init();fs=sorted(glob.glob(sys.argv[1]+'/*.json'),key=os.path.getsize)
    with Pool(4,init) as p:R=[q for v in p.imap_unordered(one,fs) for q in v]
    D={}
    for f,h,s,n,l,d in R:
        if s<4:D.setdefault(f,[]).append(h)
    F=np.array(list(D));h=np.array([np.median(D[f]) for f in F]);H=B['H'][F];Q=B['Q'][F];nn=np.array([len(D[f]) for f in F]);print('файлов',len(fs),'замеров',len(R),'домов',len(F))
    def st(n,q):
        e=(H-h)[q]
        if len(e)<8:return
        print(f'{n:28} n={len(e):4} смещение={np.median(e):+.1f} медиана|ош|={np.median(abs(e)):.1f} 90%={np.percentile(abs(e),90):.1f} в 3 м={np.mean(abs(e)<=3):.0%}')
    st('все',H>0);st('площадь 60-120',E[F]<=120);st('площадь 120-250',(E[F]>120)&(E[F]<=250));st('площадь от 250',E[F]>250)
    for k,n in enumerate(('оценка','один источник','подтверждена','вручную','спор')):st(n,Q==k)
    for a,b in((0,6),(6,12),(12,20),(20,35),(35,400)):st(f'лазер {a}-{b} м',(h>=a)&(h<b))
    q=nn>=2;sp=[np.ptp(D[f]) for f in F[q]];print('повторные замеры одного дома: домов',q.sum(),'разброс медиана',np.round(np.median(sp),2) if len(sp) else '')
    json.dump([dict(id=B['id'][f],laser=round(float(a),1),map=round(float(b),1),q=int(c),n=int(m),area=round(float(E[f]))) for f,a,b,c,m in zip(F,h,H,Q,nn)],open('data/icesat/buildings.json','w'),ensure_ascii=False)
    o=np.argsort(-abs(H-h))[:12];print([(B['id'][F[k]],B['name'][F[k]],float(H[k].round(1)),float(h[k].round(1)),int(Q[k]),int(nn[k])) for k in o])
