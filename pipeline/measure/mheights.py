"""Независимые замеры высоты каждого крупного здания: (1) стерео по 11+ съёмкам, (2) длина тени при известной дате. data/big/meas.json"""
import boot
from common import *;import cv2,time,pickle,shapely,concurrent.futures as cf,sys;from shapely.geometry import shape,Point as Pt;from shapely.geometry.polygon import orient;from scipy import ndimage as nd
from shadow import sun
cv2.setNumThreads(1);T0=time.time();K=1.25;rg=np.random.default_rng(1);G=json.load(open('data/big/wb/grid.json'));n17=2.**17;log=lambda *a:print(f'{time.time()-T0:5.0f}s',*a,flush=True)
def pix(x,y):
    lat=LAT0+y/KY;lon=LON0+x/KX;r=np.radians(lat);return((lon+180)/360*n17-G['x0'])*256-.5,((1-np.arcsinh(np.tan(r))/np.pi)/2*n17-G['y0'])*256-.5
MPP=100/(pix(100.,0.)[0]-pix(0.,0.)[0]);C=json.load(open('data/calib.json'))['cams'];F=json.load(open('data/big/foot.json'));inv=lambda x,y:Pt(LON0+x/KX,LAT0+y/KY)
def loc_poly(g):return shapely.transform(g,lambda a:np.c_[(a[:,0]-LON0)*KX,(a[:,1]-LAT0)*KY])
cams=[]
for c in C:
    d=c['d'];L=np.array(c['L']);x=-100
    if d=='2021-02-24':x=430 if L[0]>-.35 and L[1]<.2 else -100
    if d=='2026-04-30':x=430 if L[0]>.2 else -100
    for k,g in F[d].items():
        g=shape(g).buffer(0)
        if g.contains(inv(x,200)):
            s=[int(v) for v in k.split('|')[0].split('-')];reg_=loc_poly(g).buffer(-25)
            if d=='2026-04-30':reg_=reg_.intersection(box(225,-700,900,700) if L[0]>.2 else box(-900,-700,175,700))
            cams.append(dict(d=d,L=L,O=np.array(c['O']),reg=reg_,date=tuple(s),src=k));break
ref=cams[0];log('ракурсы',[(c['src'],round(c['reg'].area/1e8,2)) for c in cams])
IM={};RAW={}
def prep(d):
    g=np.load(f'data/big/wb/{d}.npy').astype('f4');RAW[d]=np.clip(cv2.GaussianBlur(g,(0,0),.6),0,255).astype('u1');g=cv2.GaussianBlur(g,(0,0),.7);mu=cv2.blur(g,(21,21));sd=np.sqrt(np.maximum(cv2.blur((g-mu)**2,(21,21)),0))+6;z=(g-mu)/sd;IM[d]=(np.clip(z*4096,-32000,32000).astype('i2'),)
with cf.ThreadPoolExecutor(2) as ex:list(ex.map(prep,{c['d'] for c in cams}))
log('снимки')
def smp(a,u,v):
    s=u.shape;return cv2.remap(a,u.reshape(s[0],-1).astype('f4'),v.reshape(s[0],-1).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(s).astype('f4')*(1/4096. if a.dtype==np.int16 else 1.)
# --- местные сдвиги: по участкам дорог относительно опорного снимка; земля становится h=0
CELL=1000;NC=11;RD=[e for e in json.load(open('data/big/r.json'))['elements'] if e['type']=='way' and e['tags'].get('highway') in('primary','secondary','tertiary','residential','service','unclassified') and not e['tags'].get('bridge') and not e['tags'].get('tunnel')];P=[]
for e in RD:
    l=LineString(line(e['geometry']))
    for s in np.arange(20,l.length-10,60):P.append(l.interpolate(s).coords[0])
P=np.array(P);P=P[np.hypot(*P.T)<5050];rg.shuffle(P);cn=np.c_[(P+5500)//CELL].astype(int);keep=[]
cc={}
for i,(a,b) in enumerate(cn):
    if cc.setdefault((a,b),0)<140:cc[(a,b)]+=1;keep.append(i)
P=P[keep];cn=cn[keep];log('участков дорог',len(P))
W=13;SR=11
def off(i):
    c=cams[i];o=np.full((len(P),2),np.nan);A,B=IM[ref['d']][0],IM[c['d']][0];ins=shapely.contains_xy(c['reg'],*P.T)&shapely.contains_xy(ref['reg'],*P.T)
    ua,va=pix(*(P+ref['O']).T);ub,vb=pix(*(P+c['O']).T);g=np.arange(-W,W+1.);gx,gy=np.meshgrid(g,g);h=np.arange(-W-SR,W+SR+1.);hx,hy=np.meshgrid(h,h)
    for k in np.where(ins)[0]:
        t=cv2.remap(A,(ua[k]+gx).astype('f4'),(va[k]+gy).astype('f4'),cv2.INTER_LINEAR);q=cv2.remap(B,(ub[k]+hx).astype('f4'),(vb[k]+hy).astype('f4'),cv2.INTER_LINEAR);r=cv2.matchTemplate(q.astype('f4'),t.astype('f4'),cv2.TM_CCOEFF_NORMED);_,v,_,m=cv2.minMaxLoc(r)
        if v<.45:continue
        x,y=m
        if 0<x<2*SR and 0<y<2*SR:f=lambda a,b,c_:np.clip((a-c_)/(2*(a-2*b+c_)-1e-9),-.5,.5);o[k]=(x+f(r[y,x-1],v,r[y,x+1])-SR)*MPP,-(y+f(r[y-1,x],v,r[y+1,x])-SR)*MPP
    return o
with cf.ThreadPoolExecutor(9) as ex:OF=list(ex.map(off,range(len(cams))))
for i,c in enumerate(cams):
    T=np.full((NC,NC,2),np.nan);o=OF[i];ok=~np.isnan(o[:,0])
    for a in range(NC):
        for b in range(NC):
            k=ok&(abs(cn[:,0]-a)<=1)&(abs(cn[:,1]-b)<=1);w=o[k]
            if len(w)<12:continue
            m=np.median(w,0)
            for _ in range(8):
                s=np.hypot(*(w-m).T)<2.2
                if s.sum()<5:break
                m=w[s].mean(0)
            # мода надёжнее среднего
            d=np.hypot(*(w[:,None]-w[None]).transpose(2,0,1));j=(d<1.1).sum(1).argmax();T[b,a]=np.median(w[d[j]<1.1],0)
    ce=T[4:7,4:7].reshape(-1,2);bad=np.isnan(T[...,0])
    if bad.all():T[:]=0
    else:
        ix=nd.distance_transform_edt(bad,return_distances=False,return_indices=True);T=T[tuple(ix)]
        T=np.stack([nd.gaussian_filter(nd.median_filter(T[...,q],3),.6) for q in(0,1)],-1)
    c['T']=T;print(c['src'],'совпадений',ok.sum(),'сдвиг центр',np.nanmedian(ce,0).round(1),'размах',(T.reshape(-1,2).max(0)-T.reshape(-1,2).min(0)).round(1))
def offs(c,x,y):
    u,v=(x+5500)/CELL-.5,(y+5500)/CELL-.5;return c['O']+np.array([nd.map_coordinates(c['T'][...,q],[[v],[u]],order=1,mode='nearest')[0] for q in(0,1)])
B=pickle.load(open('data/big/bld.pkl','rb'))
SUN=[-1.1,-1.1,-.5,-1.1,-1.2,-1.2,-1.,-.8,-1.2,-1.4,-1.1,-1.6,-1.6];TMD={'2026-09-24':-1.1,'2018-03-28':-1.1,'2019-12-12':-.5,'2020-07-01':-1.1,'2021-02-24':-1.2,'2021-11-30':-1.,'2022-11-02':-.8,'2023-08-10':-1.2,'2024-12-12':-1.4,'2025-10-23':-1.1,'2026-04-30':-1.6}
for c in cams:v=sun(c['date'],TMD[c['d']]);c['S']=-v[:2]/v[2]
def pts(p):
    q=p.buffer(-.8);q=p if q.is_empty or q.area<p.area*.3 else q;x0,y0,x1,y1=q.bounds;A=np.random.default_rng(int(p.area*10)).uniform([x0,y0],[x1,y1],(700,2));A=A[shapely.contains_xy(q,*A.T)][:110];c=np.array(p.exterior.coords)[:,:2];E=[];N=[]
    for a,b in zip(c[:-1],c[1:]):
        L=np.hypot(*(b-a))
        if L<2:continue
        k=max(1,int(L/1.6));s=(np.arange(k)+.5)/k;E.append(a+(b-a)*s[:,None]);N.append(np.tile([(b-a)[1]/L,-(b-a)[0]/L],(k,1)))
    if not E:return None
    E,N=np.vstack(E),np.vstack(N)
    if len(E)>130:i=np.linspace(0,len(E)-1,130).astype(int);E,N=E[i],N[i]
    return A,E,N
def measure(j):
    p=orient(B['P'][j].simplify(.4))
    if p.geom_type!='Polygon':return None
    g=pts(p)
    if g is None or len(g[0])<12:return None
    A,E,N=g;ce=p.centroid;cs=[c for c in cams if c['reg'].contains(ce)]
    if len(cs)<4:return None
    of=[offs(c,ce.x,ce.y) for c in cs]
    def score(H,DX,DY):
        R=[];Ed=[]
        for c,o in zip(cs,of):
            z=IM[c['d']][0];l=c['L']*H[:,None]+o+np.c_[DX,DY];u,v=pix(A[None,:,0]+l[:,:1],A[None,:,1]+l[:,1:]);a=smp(z,u,v);a=a-a.mean(1,keepdims=True);R.append(a/(np.sqrt((a*a).mean(1,keepdims=True))+.15));u,v=pix(E[None,:,0]+l[:,:1],E[None,:,1]+l[:,1:]);Ed.append(np.minimum(abs(smp(z,u+N[:,0],v-N[:,1])-smp(z,u-N[:,0],v+N[:,1]))*.5,.5).mean(1))
        R=np.stack(R);S1=R.sum(0);q=(R*(S1-R)).mean(2)/(len(cs)-1);Ed=np.stack(Ed);k=min(6,len(cs));m=min(8,len(cs));return np.partition(q,-k,0)[-k:].mean(0)+5*np.partition(Ed,-m,0)[-m:].mean(0)-.012*np.hypot(DX,DY)
    big=p.area>280;hs=np.arange(1,84 if big else 34,1.1);sh=(-6,-3.5,-1.7,0,1.7,3.5,6) if big else(-2.4,-1.2,0,1.2,2.4);H,X,Y=[a.ravel() for a in np.meshgrid(hs,sh,sh,indexing='ij')];s=score(H,X,Y);k=s.argmax();pr=s.reshape(len(hs),-1).max(1);o=pr[abs(hs-H[k])>4.5];m1=(s[k]-o.max())/(pr.std()+1e-6)
    h0,x0,y0=H[k],X[k],Y[k];H,X,Y=[a.ravel() for a in np.meshgrid(h0+np.arange(-1.1,1.2,.37),x0+np.array([-.8,0,.8]),y0+np.array([-.8,0,.8]),indexing='ij')];s=score(H,X,Y);k=s.argmax()
    # тень: дальняя кромка — контур крыши, сдвинутый вдоль тени
    ht=np.arange(3,104 if big else 42,1.2);SC=[]
    for c,o in zip(cs,of):
        sv=c['S'];m=(N@sv)>.35*np.hypot(*sv)
        if m.sum()<4:continue
        e=E[m]+[X[k],Y[k]];nn=N[m];l=sv*ht[:,None]+o;I=RAW[c['d']]
        def at(w):u,v=pix(e[None,:,0]+nn[None,:,0]*w+l[:,:1],e[None,:,1]+nn[None,:,1]*w+l[:,1:]);return smp(I,u,v)
        i_,o_=at(-1.8),at(1.8);SC.append((np.clip(o_-i_,-20,35)-.25*np.clip(i_-70,0,60)).mean(1))
    hsn,msn=0,0
    if len(SC)>=3:
        S=np.stack(SC);S=(S-S.mean(1,keepdims=True))/(S.std(1,keepdims=True)+1);q=np.partition(S,-min(5,len(S)),0)[-min(5,len(S)):].mean(0);q=nd.gaussian_filter1d(q,.7);t=q.argmax();hsn=ht[t];r=q[abs(ht-hsn)>5];msn=(q[t]-r.max())/(q.std()+1e-6) if len(r) else 0
    return [round(float(K*H[k]),1),round(float(m1),2),round(float(hsn),1),round(float(msn),2),len(cs),round(float(X[k]),1),round(float(Y[k]),1)]
if __name__=='__main__':
    J=[j for j,p in enumerate(B['P']) if p.area>=140 and p.area<40000];J=J[::int(sys.argv[1])] if len(sys.argv)>1 else J;log('зданий к замеру',len(J));out={}
    with cf.ThreadPoolExecutor(10) as ex:
        for n,(j,r) in enumerate(zip(J,ex.map(measure,J,chunksize=1))):
            if r:out[j]=r
            if n%3000==2999:log(n+1)
    json.dump(out,open('data/big/meas_test.json' if len(sys.argv)>1 else 'data/big/meas.json','w'));log('готово',len(out))
    M=B['M'];fl=[(M[j]['f'],*r) for j,r in out.items() if M[j]['f']]
    for a,b in((2,2),(3,4),(5,5),(9,9),(10,13),(14,40)):
        q=[f for f in fl if a<=f[0]<=b];s=[f for f in q if f[2]>1.];t=[f for f in q if f[4]>1.]
        if s:print(a,b,'n',len(q),'| стерео увер.',len(s),'м/этаж',np.percentile([f[1]/f[0] for f in s],[25,50,75]).round(2),'| тень увер.',len(t),np.percentile([f[3]/f[0] for f in t],[25,50,75]).round(2) if t else '')
