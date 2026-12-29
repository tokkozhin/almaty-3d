"""Афинные камеры съёмок. Смещение точки = сдвиг + h*(L_i-L_ref). Склеенные снимки делятся на части."""
import boot
from common import *
import time
from scipy.optimize import least_squares
T0=time.time();V=[d for d,_ in json.load(open('data/wb/versions.json'))];R=V.index('2026-09-24')
z=np.load('data/match.npz');M,P,mpp=z['M'],z['ref'],float(z['mpp']);n=len(V)
AN=np.radians(np.arange(0,360,1.))
def peak(d):
    H,a,b=np.histogram2d(d[:,0],d[:,1],bins=[np.arange(-8,8.1,.8)]*2);from scipy.ndimage import gaussian_filter as gf
    H=gf(H,.8);k=np.unravel_index(H.argmax(),H.shape);m=np.array([a[k[0]]+.4,b[k[1]]+.4])
    for _ in range(5):m=np.median(d[np.hypot(*(d-m).T)<1.6],0)
    return m
def ray(d):
    s=[]
    for t in AN:
        u=np.array([np.cos(t),np.sin(t)]);al=d@u;pe=np.abs(d@[-u[1],u[0]]);m=(al>4)&(al<62)
        s.append((m&(pe<.9)).sum()-(m&(pe>2)&(pe<3.8)).sum()*.5)
    return np.array(s)
cams=[]
for i in range(n):
    if i==R:continue
    ok=~np.isnan(M[:,i,0]);d=M[ok,i];o=peak(d);s=ray(d-o);k=[int(s.argmax())]
    s2=s.copy();
    for j in range(360):
        if min((j-k[0])%360,(k[0]-j)%360)<14:s2[j]=0
    if s2.max()>.22*s.max() and s2.max()>25:k.append(int(s2.argmax()))
    for a in k:cams.append(dict(i=i,o=o,u=np.array([np.cos(AN[a]),np.sin(AN[a])]),deg=a,sc=s[a]))
for c in cams:
    d=M[:,c['i']]-c['o'];al=d@c['u'];pe=np.abs(d@[-c['u'][1],c['u'][0]]);c['in']=(al>3)&(al<62)&(pe<1.2);q=P[c['in']];print(V[c['i']],'луч',c['deg'],'очки',round(c['sc']),'точек',c['in'].sum(),'x',np.percentile(q[:,0],[5,50,95]).round(),'y',np.percentile(q[:,1],[5,50,95]).round());c['al']=np.where(c['in'],al,np.nan)
N=len(cams);A=np.stack([c['al'] for c in cams],1);b=int(np.argmax((~np.isnan(A)).sum(0)));g=np.full(N,np.nan);g[b]=1
def ratio(i,j):
    m=~np.isnan(A[:,i])&~np.isnan(A[:,j])
    if m.sum()<8:return None
    r=np.log(A[m,i]/A[m,j]);h,e=np.histogram(r,np.arange(-3,3.01,.08));h=np.convolve(h,[1,2,1],'same');c=e[h.argmax()]+.04;q=abs(r-c)<.12;return np.median(r[q]),q.sum()
for _ in range(N):
    for i in range(N):
        if np.isnan(g[i]):
            c=[(r[1],np.exp(r[0])*g[j]) for j in range(N) if not np.isnan(g[j]) for r in[ratio(i,j)] if r]
            if c and max(c)[0]>=7:g[i]=max(c)[1]
print('масштабы',g.round(2))
D=np.stack([c['u'] for c in cams])*g[:,None];OF=np.stack([c['o'] for c in cams])
X=np.stack([M[:,c['i']] for c in cams],1);ok=~np.isnan(X[...,0])&~np.isnan(g)[None];X=np.nan_to_num(X);D=np.nan_to_num(D)
# начальные h голосованием, затем чередование
hs=np.arange(-3,130,.5)/np.nanmax(g)
E_=np.stack([np.where(ok,np.exp(-(np.hypot(*np.moveaxis(X-OF-h*D,-1,0))/1.2)**2),0).sum(1) for h in hs],1);h=hs[E_.argmax(1)]
for it in range(60):
    r=np.hypot(*np.moveaxis(X-OF-h[:,None,None]*D,-1,0));w=ok/(1+(r/.6)**2)**2
    h=(w[...,None]*(X-OF)*D).sum((1,2))/np.maximum((w*(D**2).sum(1)).sum(1),1e-9)
    for i in range(N):
        q=np.sqrt(w[:,i:i+1])
        if q.sum()<20:continue
        s=np.linalg.lstsq(np.c_[h,np.ones(len(h))]*q,X[:,i]*q,rcond=None)[0];D[i],OF[i]=s
inl=(r<1.1)&ok;nv=inl.sum(1);good=(nv>=3)&(nv>=.5*ok.sum(1));print('точек',good.sum(),'в >=5 видах',(nv>=5).sum(),'невязка м',np.sqrt((r[inl&good[:,None]]**2).mean()).round(2))
# масштаб и наклон опорного: крыши зданий с известной этажностью обязаны лечь в свои контуры
from rasterio.features import rasterize;from rasterio.transform import from_origin
B=[(polys(x),lv(x['tags'])) for x in OSM if 'building' in x.get('tags',{}) and (lv(x['tags']) or 0)>=4]
B=[(p,l) for p,l in B if p is not None and abs(p.centroid.x)<600 and abs(p.centroid.y)<600]
from scipy import ndimage as nd
F=rasterize([(p,l*3.+1) for p,l in B],out_shape=(1300,1300),transform=from_origin(-650,650,1,1),fill=0,dtype='float32')
hh,xy=h[good],P[good];sg=np.sign(np.sort(hh)[-30:].mean()+np.sort(hh)[:30].mean());hh=hh*sg;D=D*sg;top=np.sort(hh)[-15:].mean()
def sc(s,lx,ly,dx=0,dy=0,w=4.):
    z=hh*s;u=xy-np.c_[lx*z+dx,ly*z+dy];i=np.clip((650-u[:,1]).astype(int),0,1299);j=np.clip((u[:,0]+650).astype(int),0,1299);f=F[i,j];m=z>8
    return (np.exp(-((z-f)/w)**2)*(f>0))[m].sum()/np.sqrt(m.sum()+30)
be=max((sc(H/top,a,b),H/top,a,b) for H in np.arange(40,96,3) for a in np.arange(-.3,.5,.05) for b in np.arange(.1,.8,.05));v=np.array([*be[1:],0,0]);bs=0;rg=np.random.default_rng(0);st=np.array([be[1]*.05,.03,.03,1,1])
for k in range(5000):
    q=v+rg.normal(size=5)*st*(1-k/6000);s=sc(*q,w=3.)
    if s>bs:bs,v=s,q
s,lx,ly,dx,dy=v;print('score',be[0].round(2),bs.round(2),'top',(top*s).round(1),'L_ref',np.round([lx,ly],3),'сдвиг контуров',np.round([dx,dy],2))
out=[dict(d=V[R],L=[lx,ly],O=[dx,dy],q=None)]
for c,d,o in zip(cams,D,OF):
    L=d/s+[lx,ly];q=P[c['in']];out.append(dict(d=V[c['i']],L=L.tolist(),O=(o+[dx,dy]).tolist(),n=int(c['in'].sum())))
for c in out:print(c['d'],'L',np.round(c['L'],3),'надир',round(np.degrees(np.arctan(np.hypot(*c['L']))),1),'O',np.round(c['O'],2))
json.dump(dict(cams=out,mpp=mpp),open('data/calib.json','w'));z=hh*s;np.savez('data/tracks.npz',h=z,xy=xy-np.c_[lx*z+dx,ly*z+dy]);print(round(time.time()-T0),'s')
# высоты по этажности
pt=xy-np.c_[lx*z+dx,ly*z+dy];res={}
for p,l in B:
    m=np.array([p.buffer(-1).contains(Point(q)) for q in pt])
    if m.sum()>=2:res.setdefault(int(l),[]).append(np.percentile(z[m],60).round(1))
for l in sorted(res):print(l,'эт:',sorted(float(x) for x in res[l]))
