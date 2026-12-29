"""Соответствия между съёмками: нормированная корреляция участков ~14 м на градиентах+яркости."""
import boot
from common import *
import cv2,concurrent.futures as cf,time
cv2.setNumThreads(1);T0=time.time()
V=[d for d,_ in json.load(open('data/wb/versions.json'))];G=json.load(open('data/wb/grid.json'));R=V.index('2026-09-24')
mpp=100/(px(100.,0.)[0]-px(0.,0.)[0]);ox=(G['x0']-S['x0'])*256;oy=(G['y0']-S['y0'])*256;c0=px(0.,0.)
def load(d):
    g=cv2.imread(f'data/wb/{d}.jpg',0);g=cv2.resize(g,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).astype('f4')
    m=cv2.GaussianBlur(g,(0,0),12);s=np.sqrt(cv2.GaussianBlur((g-m)**2,(0,0),12))+6;return np.clip((g-m)/s,-2.5,2.5)
I=[load(d) for d in V];ref=I[R];W=16;SR=112
p=cv2.goodFeaturesToTrack(cv2.GaussianBlur(ref,(0,0),1.2),14000,.004,7).reshape(-1,2).round().astype(int)
h,w=ref.shape;p=p[(p>W+SR+2).all(1)&(p[:,0]<w-W-SR-2)&(p[:,1]<h-W-SR-2)]
def nc(A,B,x,y,r):
    t=A[y-W:y+W+1,x-W:x+W+1];q=B[y-W-r:y+W+r+1,x-W-r:x+W+r+1];c=cv2.matchTemplate(q,t,cv2.TM_CCOEFF_NORMED);_,v,_,l=cv2.minMaxLoc(c);d=c.copy();cv2.circle(d,l,5,-1.,-1);v2=d.max()
    a,b=l;sx=sy=0.
    if 0<a<2*r and 0<b<2*r:
        f=lambda m,z,n:(m-n)/(2*(m-2*z+n)-1e-9);sx,sy=f(c[b,a-1],v,c[b,a+1]),f(c[b-1,a],v,c[b+1,a])
    return a-r+np.clip(sx,-.5,.5),b-r+np.clip(sy,-.5,.5),v,v2
def one(k):
    x,y=p[k];o=np.full((len(V),2),np.nan)
    for i in range(len(V)):
        if i==R:continue
        a,b,v,v2=nc(ref,I[i],x,y,SR)
        if v>.52 and v-v2>.07:
            X,Y=int(round(x+a)),int(round(y+b))
            if W+14<X<w-W-14 and W+14<Y<h-W-14:
                x0=int(round(-a));y0=int(round(-b));t=I[i][Y-W:Y+W+1,X-W:X+W+1];q=ref[y-W-6:y+W+7,x-W-6:x+W+7];c=cv2.matchTemplate(q,t,cv2.TM_CCOEFF_NORMED);l=cv2.minMaxLoc(c)[3]
                if abs(l[0]-6)<=1 and abs(l[1]-6)<=1:o[i]=a*2*mpp,-b*2*mpp
    return o
with cf.ThreadPoolExecutor(9) as ex:M=np.array(list(ex.map(one,range(len(p)),chunksize=50)))
P=np.c_[(p[:,0]*2+.5+ox-c0[0])*mpp,-(p[:,1]*2+.5+oy-c0[1])*mpp]
np.savez('data/match.npz',M=M,ref=P,mpp=mpp);ok=~np.isnan(M[...,0]);print('matches',ok.sum(0),'точек с >=4',(ok.sum(1)>=4).sum(),round(time.time()-T0))
import PIL.Image as PI
fig=PI.new('RGB',(4*360,3*360))
for i in range(len(V)):
    H,_,_=np.histogram2d(-M[ok[:,i],i,1],M[ok[:,i],i,0],bins=[np.arange(-45,45.1,1)]*2);fig.paste(PI.fromarray((np.clip(np.log1p(H)/4,0,1)*255).astype('u1')).resize((350,350),0),(i%4*360,i//4*360))
fig.save('data/wb/disp.png')
