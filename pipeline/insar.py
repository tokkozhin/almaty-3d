"""Движение грунта по Sentinel-1: интерферограммы LiCSAR (COMET, архив CEDA) двух направлений -> скорость вверх и на восток, мм/год.
Скорость относительная: ноль — медиана устойчивой застройки города. Наклон и связь с высотой (атмосфера) вычтены, поэтому общий подъём гор не виден.
python insar.py ПАПКА_С_ОКНАМИ КАДР — скорость одного направления (два кадра можно считать одновременно)
python insar.py — сложить оба направления -> data/insar/vel.npz"""
import boot
import sys,glob,os,datetime as D;from common import *;import rasterio;from rasterio.windows import from_bounds;from scipy import ndimage as nd;from concurrent.futures import ProcessPoolExecutor
SRC=sys.argv[1] if len(sys.argv)>1 else '';MM=-55.465763/(4*np.pi);BB=(76.62,43.02,77.18,43.44);NX,NY=560,420   # рад -> мм к спутнику
FR={'034D_04714_131313':'34','056A_04661_131313':'56'};yr=lambda s:(D.datetime.strptime(s,'%Y%m%d')-D.datetime(2016,1,1)).days/365.25
lon=BB[0]+(np.arange(NX)+.5)*1e-3;lat=BB[3]-(np.arange(NY)+.5)*1e-3;LO,LA=np.meshgrid(lon,lat)
f_=np.load('data/all/fab.npz');Z=nd.map_coordinates(nd.gaussian_filter(f_['a'].astype(float),1.2),[(LA-f_['t'][5])/f_['t'][4]-.5,(LO-f_['t'][2])/f_['t'][0]-.5],order=1)
def enu(n):
    p=f'data/insar/{n}_enu.npy'
    if not os.path.exists(p):
        r=[]
        for e in'ENU':
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR'),rasterio.open(f'/vsicurl/https://dap.ceda.ac.uk/neodc/comet/data/licsar_products/{FR[n]}/{n}/metadata/{n}.geo.{e}.tif') as s:r.append(s.read(1,window=from_bounds(*BB,s.transform).round_offsets().round_lengths())[:NY,:NX])
        np.save(p,np.array(r))
    return np.load(p)
def fit(a):
    """по пикселям: сдвиг пары = скорость*dt + сезонность; выбросы развёртки фазы отбрасываются (Тьюки)"""
    Y,A=a;ok=np.isfinite(Y);W=ok.astype(float);Y0=np.where(ok,Y,0);n=A.shape[1]
    for it in range(12):
        M=np.einsum('kp,ki,kj->pij',W,A,A)+np.eye(n)*1e-6;b=np.einsum('kp,ki,kp->pi',W,A,Y0);x=np.linalg.solve(M,b[...,None])[...,0];r=Y-A@x.T
        s=1.4826*np.nanmedian(abs(r),0)+.5;u=np.clip(abs(np.where(ok,r,0))/(4.7*s),0,1);W=ok*(1-u**2)**2
    return x[:,0],s,np.hypot(x[:,1],x[:,2]),(W>0).sum(0)/np.maximum(ok.sum(0),1)
def frame(n):
    fs=sorted(glob.glob(f'{SRC}/{n}_*.npz'));al_=len(fs);fs=[f for f in fs if (lambda d:d['u'].shape==d['c'].shape and min(d['u'].shape)>=NY and d['u'].shape[1]>=NX and abs(d['t'][2]-BB[0])<1.1e-3 and abs(d['t'][5]-BB[3])<1.1e-3)(np.load(f))];print(n,'пропущено с другим охватом',al_-len(fs));P=[f[:-4].split('_')[-2:] for f in fs];U=np.empty((len(fs),NY,NX),'f4');C=np.zeros((NY,NX));cl=[]
    for i,f in enumerate(fs):
        d=np.load(f);u=d['u'][:NY,:NX];c=d['c'][:NY,:NX];U[i]=np.where(np.isfinite(u)&(u!=0)&(c>38),u*MM,np.nan);C+=c/255/len(fs)
    core=C>.38;print(n,'пар',len(fs),P[0],P[-1],'устойчивых пикселей',core.sum(),flush=True);g=np.stack([np.ones_like(Z),(LO-76.9)*10,(LA-43.25)*10,Z/1000],-1)
    keep=[]
    for i in range(len(fs)):      # орбита и атмосфера: наклон и высота, устойчиво к выбросам
        k=core&np.isfinite(U[i])
        if k.sum()<.6*core.sum():keep.append(False);continue
        q=g[k];y=U[i][k];w=np.ones(len(y))
        for _ in range(6):x=np.linalg.lstsq(q*w[:,None],y*w,rcond=None)[0];r=y-q@x;s=1.4826*np.median(abs(r-np.median(r)));w=np.sqrt(np.clip(1-(r/(4.7*s))**2,0,1)**2)
        U[i]-=g@x;keep.append(s<14)
    keep=np.array(keep);U=U[keep];P=[p for p,k in zip(P,keep) if k];t=np.array([[yr(a),yr(b)] for a,b in P]);w=2*np.pi;A=np.c_[t[:,1]-t[:,0],np.sin(w*t[:,1])-np.sin(w*t[:,0]),np.cos(w*t[:,1])-np.cos(w*t[:,0])];print(n,'оставлено пар',keep.sum(),flush=True)
    cov=np.isfinite(U).mean(0);m=(cov>.55)&(C>.2);Y=U[:,m].astype(float);out={}
    def run(k):
        y=Y[k];ch=np.array_split(np.arange(y.shape[1]),32)
        with ProcessPoolExecutor(3) as ex:r=list(ex.map(fit,[(y[:,c],A[k]) for c in ch]))
        return[np.concatenate(z) for z in zip(*r)]
    al=np.ones(len(A),bool);v,s,se,gd=run(al);mid=np.median(t.mean(1));h1,h2=t.mean(1)<mid,t.mean(1)>=mid;va,vb=run(h1)[0],run(h2)[0]
    F=lambda a:(lambda q:(q.__setitem__(m,a),q)[1])(np.full((NY,NX),np.nan));print(n,'разброс половин периода, мм/год',np.round(1.4826*np.median(abs(va-vb-np.median(va-vb))),2),'граница',round(2016+mid,1),flush=True)
    return dict(v=F(v),s=F(s),sea=F(se),good=F(gd),va=F(va),vb=F(vb),C=C,P=P)
if __name__=='__main__':
    os.makedirs('data/insar',exist_ok=True)
    if SRC:
        n=next(k for k in FR if k.startswith(sys.argv[2]));np.savez(f'data/insar/{n}.npz',**frame(n));sys.exit()
    R={n:dict(np.load(f'data/insar/{n}.npz')) for n in FR};a,b=[R[n] for n in FR];ea,eb=[enu(n) for n in FR]
    core=(a['C']>.38)&(b['C']>.38);cor=lambda q:q-np.nanmedian(q[core])
    def dec(x,y):   # вектор на спутник: E*вост + U*верх (север почти не виден)
        x,y=cor(x),cor(y);d=ea[0]*eb[2]-eb[0]*ea[2];return (ea[0]*y-eb[0]*x)/d,(x*eb[2]-y*ea[2])/d
    up,east=dec(a['v'],b['v']);u1,_=dec(a['va'],b['va']);u2,_=dec(a['vb'],b['vb'])
    k=np.isfinite(up)&core;print('векторы ENU',[np.round(np.nanmean(e.reshape(3,-1),1),2) for e in(ea,eb)]);print('два направления: корреляция LOS',np.round(np.corrcoef(a['v'][k],b['v'][k])[0,1],2),'| верх: перцентили 1,5,50,95,99',np.percentile(up[k],[1,5,50,95,99]).round(1),'| восток',np.percentile(east[k],[1,5,50,95,99]).round(1))
    k2=k&np.isfinite(u1+u2);print('половины периода: корреляция верха',np.round(np.corrcoef(u1[k2],u2[k2])[0,1],2),'NMAD разности',np.round(1.4826*np.median(abs(u1-u2)[k2]),2))
    np.savez_compressed('data/insar/vel.npz',up=up,east=east,u1=u1,u2=u2,la=a['v'],lb=b['v'],ca=a['C'],cb=b['C'],sa=a['s'],sb=b['s'],sea=a['sea'],seb=b['sea'],lon=lon,lat=lat,z=Z,per=np.array([min(x[0][0] for x in(a['P'],b['P'])),max(max(p[1] for p in x['P']) for x in(a,b))]))
