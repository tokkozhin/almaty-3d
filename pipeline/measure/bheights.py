import boot
import time,concurrent.futures as cf;from views import *
cv2.setNumThreads(1);T0=time.time();IM={};GX={}
for d in {c['d'] for c in cams}:
    g=cv2.GaussianBlur(cv2.imread(f'data/wb/{d}.jpg',0).astype('f4'),(0,0),1.3);mu=cv2.blur(g,(41,41));sd=np.sqrt(cv2.blur((g-mu)**2,(41,41)))+7;z=(g-mu)/sd;IM[d]=z;GX[d]=(cv2.Sobel(z,cv2.CV_32F,1,0)/8,cv2.Sobel(z,cv2.CV_32F,0,1)/8)
def smp(a,u,v):
    s=u.shape;return cv2.remap(a,u.reshape(s[0],-1),v.reshape(s[0],-1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(s)
rg=np.random.default_rng(1)
def pts(p):
    q=p.buffer(-.6);q=p if q.is_empty or q.area<p.area*.3 else q;x0,y0,x1,y1=q.bounds;A=rg.uniform([x0,y0],[x1,y1],(900,2));import shapely;m=shapely.contains_xy(q,A[:,0],A[:,1]);A=A[m][:170]
    c=np.array(p.exterior.coords)[:,:2];E=[];N=[]
    for a,b in zip(c[:-1],c[1:]):
        L=np.hypot(*(b-a))
        if L<1.5:continue
        k=max(1,int(L/1.));s=(np.arange(k)+.5)/k;E.append(a+(b-a)*s[:,None]);N.append(np.tile([(b-a)[1]/L,-(b-a)[0]/L],(k,1)))
    E,N=np.vstack(E),np.vstack(N)
    if len(E)>220:i=rg.choice(len(E),220,False);E,N=E[i],N[i]
    return A,E,N
def score(A,E,N,H,DX,DY,cs):
    """H,DX,DY — одномерные списки гипотез; возвращает согласие крыши и силу кромки"""
    h=H[:,None];R_=[];Ed=[]
    for c in cs:
        a=smp(IM[c['d']],*proj(c,A[None,:,0]+DX[:,None],A[None,:,1]+DY[:,None],h));a=a-a.mean(1,keepdims=True);R_.append(a/(np.sqrt((a*a).mean(1,keepdims=True))+.12))
        u,v=proj(c,E[None,:,0]+DX[:,None],E[None,:,1]+DY[:,None],h);gx,gy=GX[c['d']];Ed.append(np.minimum(np.abs(smp(gx,u,v)*N[:,0]-smp(gy,u,v)*N[:,1]),.45).mean(1))
    R_=np.stack(R_);S1=R_.sum(0);q=(R_*(S1-R_)).mean(2)/(len(cs)-1);Ed=np.stack(Ed)
    k=min(6,len(cs));t=np.partition(q,-k,0)[-k:].mean(0);e=np.partition(Ed,-min(8,len(cs)),0)[-min(8,len(cs)):].mean(0);return t,e
def fit(p,hmax=88,sh=(-3,-1.5,0,1.5,3)):
    A,E,N=pts(p);x=p.centroid.x;cs=[c for c in cams if c['seam'][0]<x<c['seam'][1]]
    if len(A)<12:return None
    def tot(t,e):return t+e*5.
    H,DX,DY=[a.ravel().astype('f4') for a in np.meshgrid(np.arange(1.5,hmax,1.),sh,sh,indexing='ij')];t,e=score(A,E,N,H,DX,DY,cs);s=tot(t,e)-.012*np.hypot(DX,DY);k=s.argmax();h0,x0,y0=H[k],DX[k],DY[k]
    pr=s.reshape(-1,len(sh)**2).max(1);hs=np.arange(1.5,hmax,1.);o=pr[abs(hs-h0)>4]
    H,DX,DY=[a.ravel().astype('f4') for a in np.meshgrid(h0+np.arange(-1.2,1.21,.3),x0+np.arange(-1.2,1.21,.6),y0+np.arange(-1.2,1.21,.6),indexing='ij')];t,e=score(A,E,N,H,DX,DY,cs);s=tot(t,e)-.012*np.hypot(DX,DY);k=s.argmax()
    return dict(h=float(H[k]),dx=float(DX[k]),dy=float(DY[k]),ph=float(t[k]),ed=float(e[k]),margin=float((s[k]-o.max())/ (pr.std()+1e-6)))
if __name__=='__main__':
    B=[]
    for e in OSM:
        t=e.get('tags',{})
        if 'building' in t or 'building:part' in t:
            p=polys(e)
            if p is None or p.is_empty or not p.intersects(box(-552,-552,552,552)):continue
            if p.geom_type!='Polygon':p=max(p.geoms,key=lambda q:q.area)
            if p.area>18:B.append((str(e['id']),t,p))
    with cf.ThreadPoolExecutor(8) as ex:r=list(ex.map(lambda b:fit(b[2].simplify(.2),88,tuple(np.arange(-7.5,7.6,1.5))) if b[2].area>130 else fit(b[2].simplify(.2),14),B))
    out={i:x for (i,_,_),x in zip(B,r) if x};json.dump(out,open('data/bh.json','w'));print(len(out),'зданий',round(time.time()-T0),'s')
    R={}
    for (i,t,p),x in zip(B,r):
        if x and lv(t) and p.area>130:R.setdefault(int(lv(t)),[]).append((round(x['h'],1),round(x['margin'],1)))
    for l in sorted(R):v=R[l];print(l,'эт n',len(v),'медиана',np.median([a for a,_ in v]),'уверенные',sorted(a for a,m in v if m>1),'слабые',sorted(a for a,m in v if m<=1))
    S_=np.array([(x['dx'],x['dy']) for x in r if x and x['margin']>1]);print('сдвиг контуров медиана',np.median(S_,0))
