"""Проверка собора: модель с точек съёмки рядом с фотографиями -> data/photos/sobor/_cmp_*.jpg"""
import boot
import sys,gzip,struct,json,cv2,numpy as np;from sobor_cal import proj
b=gzip.open('web/public/detail/w50648292.gzbin').read();k,nv,ni=struct.unpack('<fII',b[:12]);o=12;P=np.frombuffer(b,'<i2',nv*3,o).reshape(3,-1).T/k;o+=nv*9;o+=-o%4;I=np.cumsum(np.frombuffer(b,'<i4',ni,o)).reshape(-1,3)
c0,s0=np.array([21.2,1.9])/np.hypot(21.2,1.9);d=P[:,:2]+[4960-4968.6,6352-6353.3];P=np.c_[d[:,0]*c0+d[:,1]*s0,-d[:,0]*s0+d[:,1]*c0,P[:,2]]
J=json.load(open('data/photos/sobor/cams.json'));V=P[I];N=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
def render(c,w,h,s=2):
    c=np.array(c);eye=c[:3];vis=((eye-V[:,0])*N).sum(1)>0;v,n=V[vis],N[vis];uv=proj(c,v.reshape(-1,3)).reshape(-1,3,2)*s;F=np.array([np.cos(c[3])*np.cos(c[4]),np.sin(c[3])*np.cos(c[4]),np.sin(c[4])]);z=1/((v-eye)@F)
    im=np.full((h*s,w*s),235,'u1');zb=np.zeros((h*s,w*s),'f4');sun=F*[-1,-1,0]+[.5,-.4,.9];sun/=np.linalg.norm(sun);sh=(95+155*np.clip(n@sun,0,1)).astype(int)
    for t,q,g in zip(uv,z,sh):
        x0,y0=np.maximum(np.floor(t.min(0)).astype(int),0);x1,y1=np.minimum(np.ceil(t.max(0)).astype(int)+1,[w*s,h*s])
        if x1<=x0 or y1<=y0:continue
        a,b_,c_=t;D=(b_[1]-c_[1])*(a[0]-c_[0])+(c_[0]-b_[0])*(a[1]-c_[1])
        if abs(D)<1e-9:continue
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5);A=((b_[1]-c_[1])*(X-c_[0])+(c_[0]-b_[0])*(Y-c_[1]))/D;B=((c_[1]-a[1])*(X-c_[0])+(a[0]-c_[0])*(Y-c_[1]))/D;G=1-A-B;Z=A*q[0]+B*q[1]+G*q[2];zz=zb[y0:y1,x0:x1];m=(A>=0)&(B>=0)&(G>=0)&(Z>zz);zz[m]=Z[m];im[y0:y1,x0:x1][m]=g
    return cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA),cv2.resize((zb>0).astype('u1')*255,(w,h))
k=sys.argv[1];w,h=J['size'][k];ph=cv2.imread(f'data/photos/sobor/{k}.jpg');im,m=render(J['cams'][k],w,h);cs,_=cv2.findContours((m>127).astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(ph,cs,-1,(255,0,255),2);cv2.imwrite(f'data/photos/sobor/_cmp_{k}.jpg',np.hstack([ph,cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)]))
