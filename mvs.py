"""Плотное многоракурсное стерео: перебор высот + полуглобальная оптимизация. mvs.py <tx> <ty> — четверть участка."""
import sys,time;from common import *
import cv2,concurrent.futures as cf
cv2.setNumThreads(1);T0=time.time();tx,ty=int(sys.argv[1]),int(sys.argv[2])
C=json.load(open('data/calib.json'));G=json.load(open('data/wb/grid.json'));mpp=C['mpp'];cams=C['cams'];c0=px(0.,0.);ox=(G['x0']-S['x0'])*256-c0[0];oy=(G['y0']-S['y0'])*256-c0[1]
RES=.4;PAD=14;H0=-565+565*tx;Y1=565-565*ty;n=int((565+2*PAD)/RES);X0=H0-PAD;YT=Y1+PAD
HS=np.arange(-13,83,.6)
def seam(c):
    if c['d']=='2021-02-24':return (330,999) if c['L'][0]<-.1 and c['L'][1]<.2 else(-999,170)
    if c['d']=='2026-04-30':return (225,999) if c['L'][0]>0 else(-999,175)
    return(-999,999)
xs=X0+(np.arange(n)+.5)*RES;W=[]
IM={}
for c in cams:
    if c['d'] not in IM:
        g=cv2.imread(f"data/wb/{c['d']}.jpg",0).astype('f4');IM[c['d']]=cv2.GaussianBlur(g,(0,0),.7)
def warp(c,h):
    s=RES/mpp;tx_=(X0+RES/2+c['L'][0]*h+c['O'][0])/mpp-ox-.5;ty_=-(YT-RES/2+c['L'][1]*h+c['O'][1])/mpp-oy-.5
    return cv2.warpAffine(IM[c['d']],np.array([[s,0,tx_],[0,s,ty_]],'f4'),(n,n),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
K=(9,9);bf=lambda a:cv2.boxFilter(a,-1,K)
mask=[((xs>a)&(xs<b)).astype('f4')[None] for a,b in map(seam,cams)]
def cost(h):
    N=[]
    for c,m in zip(cams,mask):
        g=warp(c,h);mu=bf(g);sd=np.sqrt(np.maximum(bf(g*g)-mu*mu,0));N.append((g-mu)/(sd+3.)*m)
    SM=sum(N);c=np.stack([bf(a*(SM-a)) for a in N]);cnt=sum(m for m in mask)
    # пять самых согласованных видов: заслонённые отбрасываем
    th=np.partition(c,-5,0)[-5];SK=np.zeros_like(SM);sq=np.zeros_like(SM)
    for a,q in zip(N,c):k=(q>=th);a=a*k;SK+=a;sq+=a*a
    v=(bf(SK*SK)-bf(sq))/20.;return np.clip((1-v)*200,0,255).astype('u1')
with cf.ThreadPoolExecutor(4) as ex:vol=np.stack(list(ex.map(cost,HS)),2)
print(tx,ty,'объём',vol.shape,round(time.time()-T0),flush=True)
P1,P2=6,46
S_=np.zeros(vol.shape,'u2')
def agg(v,o):
    L=v[0].astype('f4');o[0]+=L.astype('u2')
    for i in range(1,len(v)):
        m=L.min(1,keepdims=True);a=np.minimum(L,m+P2);a[:,1:]=np.minimum(a[:,1:],L[:,:-1]+P1);a[:,:-1]=np.minimum(a[:,:-1],L[:,1:]+P1);L=v[i]+a-m;o[i]+=L.astype('u2')
agg(vol,S_);agg(vol[::-1],S_[::-1]);vt,st=vol.transpose(1,0,2),S_.transpose(1,0,2);agg(vt,st);agg(vt[:,:][::-1],st[::-1])
k=S_.argmin(2);kk=np.clip(k,1,len(HS)-2);t=lambda d:np.take_along_axis(S_,(kk+d)[...,None],2)[...,0].astype('f4');a,b,c=t(-1),t(0),t(1);h=HS[kk]+.6*np.clip((a-c)/(2*(a-2*b+c)+1e-3),-.5,.5)
conf=1-np.take_along_axis(vol,k[...,None],2)[...,0]/200.
h=cv2.medianBlur(h.astype('f4'),5);p=int(PAD/RES);np.savez_compressed(f'data/mvs_{tx}{ty}.npz',h=h[p:-p,p:-p].astype('f4'),c=conf[p:-p,p:-p].astype('f2'),x0=X0+p*RES,y1=YT-p*RES);print(tx,ty,'готово',round(time.time()-T0))
