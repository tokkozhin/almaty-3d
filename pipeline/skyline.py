"""Граница горной части: по каждому азимуту — самая дальняя линия горизонта, видимая из города"""
import boot
from common import *;from scipy import ndimage as nd
z=np.load('data/big/dem_m.npz');A=nd.gaussian_filter(z['a'].astype('f4'),1.);t=z['t'];s=lambda x,y:nd.map_coordinates(A,[((LAT0+np.asarray(y)/KY)-t[5])/t[4]-.5,((LON0+np.asarray(x)/KX)-t[2])/t[0]-.5],order=1,mode='nearest')
AZ=np.arange(57,246,1.);R=np.arange(5200,33000,60.);B=np.zeros(len(AZ));P=[(0,0),(-3000,0),(3000,1500),(0,3500),(0,-2500),(3500,-1500),(-3000,-2500),(2000,4000),(0,9000)]
for i,a in enumerate(AZ):
    u,v=np.sin(np.radians(a)),np.cos(np.radians(a));X,Y=R*u,R*v;H=s(X,Y);far=5200
    for px_,py_ in P:
        for eye in(30,90):
            h0=s([px_],[py_])[0]+eye;d=np.hypot(X-px_,Y-py_);e=(H-h0-d*d/1.47e7)/d;m=np.maximum.accumulate(e);vis=e>=m-1e-9;k=np.where(vis&(e>.004))[0]
            if len(k):far=max(far,R[k[-1]])
    B[i]=far
b=nd.gaussian_filter1d(nd.maximum_filter1d(nd.median_filter(B,5),5),2)+500;b=np.minimum(b,np.interp(AZ,[57,100,120],[11500,14500,40000]));ed=np.minimum((AZ-AZ[0])/9,(AZ[-1]-AZ)/9);b=np.where(ed<1,5000+(b-5000)*np.clip(ed,0,1)**.6,b)
P_=np.c_[b*np.sin(np.radians(AZ)),b*np.cos(np.radians(AZ))];p=Polygon([(0,0)]+[tuple(q) for q in P_]).buffer(0);np.savez('data/big/skyline.npz',az=AZ,r=b,p=np.array(p.exterior.coords))
print('дальность по азимутам',{int(a):int(q/100)/10 for a,q in zip(AZ[::13],b[::13])});print('площадь км2',round(p.difference(Point(0,0).buffer(5000)).area/1e6),'границы',np.round(p.bounds));x0,y0,x1,y1=p.bounds;print('bbox',round(LAT0+y0/KY,4),round(LON0+x0/KX,4),round(LAT0+y1/KY,4),round(LON0+x1/KX,4))
