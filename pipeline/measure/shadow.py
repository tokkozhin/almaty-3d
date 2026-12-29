"""Абсолютный масштаб высот: контур тени высоких домов при известной дате съёмки."""
import boot
from views import *;import shapely
from level import gl

DT={'2026-09-24':(2026,3,20),'2018-03-28':(2017,8,6),'2019-12-12':(2018,5,31),'2020-07-01':(2019,8,1),'2021-02-24':(2020,5,1),'2021-11-30':(2021,5,26),'2022-11-02':(2022,7,16),'2023-08-10':(2023,3,7),'2024-12-12':(2024,7,27),'2025-10-23':(2025,5,6),'2026-04-30':(2025,9,20)}
import datetime
def sun(date,H):   # H — часы солнечного времени от полудня
    n=datetime.date(*date).timetuple().tm_yday;g=2*np.pi/365*(n-1);de=.006918-.399912*np.cos(g)+.070257*np.sin(g)-.006758*np.cos(2*g)+.000907*np.sin(2*g);la=np.radians(LAT0);t=np.radians(15*H)
    return np.array([-np.cos(de)*np.sin(t),np.cos(la)*np.sin(de)-np.sin(la)*np.cos(de)*np.cos(t),np.sin(la)*np.sin(de)+np.cos(la)*np.cos(de)*np.cos(t)])   # восток, север, вверх
if __name__=='__main__':
    Bh=json.load(open('data/bh.json'));T=[];ALL=[]
    for e in OSM:
        t=e.get('tags',{});i=str(e['id'])
        if 'building' not in t:continue
        p=polys(e)
        if p is None or p.is_empty:continue
        ALL.append(p)
        if i in Bh and Bh[i]['margin']>1.2 and p.geom_type=='Polygon' and p.area>200 and Bh[i]['h']>30:
            q=p.centroid;T.append((affinity_t(p,Bh[i]) if 0 else shapely.affinity.translate(p.simplify(.4),Bh[i]['dx'],Bh[i]['dy']),Bh[i]['h'],gl(q.x,q.y)))
    U=unary_union(ALL).buffer(2);shapely.prepare(U);print('домов',len(T))
    def outline(p,S):
        q=shapely.affinity.translate(p,*S);c=np.array(p.exterior.coords);R=[p,q]+[Polygon([c[k],c[k+1],c[k+1]+S,c[k]+S]).buffer(0) for k in range(len(c)-1)];return unary_union(R)
    KS=np.arange(.84,1.36,.04);rs=[]
    for c in cams:
        g=cv2.GaussianBlur(cv2.imread(f"data/wb/{c['d']}.jpg",0).astype('f4'),(0,0),1.5);sd=[]
        lean=[]
        for p,h,z in T:
            S=c['L']*(h-z);lean.append(outline(shapely.affinity.translate(p,*(c['L']*z)),S))
        LU=unary_union(lean).buffer(2);TS=np.arange(-2.6,2.7,.1);SC=np.zeros((len(TS),len(KS)));N=SC+1e-6
        for a,H in enumerate(TS):
            v=sun(DT[c['d']],H)
            for b,k in enumerate(KS):
                for p,h,z in T:
                    x=p.centroid.x
                    if not c['seam'][0]<x<c['seam'][1]:continue
                    S=-v[:2]/v[2]*k*(h-z);o=outline(p,S);d=np.array(o.exterior.segmentize(3).coords)[:-1];n=np.roll(d,-1,0)-d;l=np.hypot(*n.T)+1e-6;n=np.c_[n[:,1],-n[:,0]]/l[:,None]*(1 if o.exterior.is_ccw else -1)
                    far=((d-[p.centroid.x,p.centroid.y])@S)/np.hypot(*S)>.55*np.hypot(*S);d,n=d[far],n[far]
                    if len(d)<4:continue
                    im=d+c['L']*z;ok=~shapely.contains_xy(U,*d.T)&~shapely.contains_xy(LU,*im.T);d,n=d[ok],n[ok]
                    if len(d)<4:continue
                    f=lambda w:cv2.remap(g,*[q[None] for q in proj(c,w[:,0],w[:,1],z)],cv2.INTER_LINEAR)[0]
                    SC[a,b]+=np.clip(f(d+n*1.6)-f(d-n*1.6),-25,45).sum();N[a,b]+=len(d)
        M_=SC/N;M_[N<40]=-9;a,b=np.unravel_index(M_.argmax(),M_.shape);v=sun(DT[c['d']],TS[a]);rs.append((KS[b],M_[a,b]));print(c['d'],DT[c['d']],'солн. время %.1f'%(12+TS[a]),'высота солнца %.0f'%np.degrees(np.arcsin(v[2])),'k=%.2f'%KS[b],'контраст %.1f'%M_[a,b],'медиана %.1f'%np.median(M_[M_>-9]),'профиль k',M_[a].round(1).tolist())
