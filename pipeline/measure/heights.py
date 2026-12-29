import boot
from common import *
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
g=np.asarray(Image.open('data/sat.jpg').convert('L')).astype('f4')
gs=nd.gaussian_filter(g,2.5);gy,gx=np.gradient(gs);dk=nd.gaussian_filter((g<48).astype('f4'),2)
B=[]
for e in OSM:
    t=e.get('tags',{})
    if 'building' in t or 'building:part' in t:
        p=polys(e)
        if p is None or p.is_empty or p.area<60:continue
        if p.geom_type!='Polygon':p=max(p.geoms,key=lambda q:q.area)
        B.append((e['id'],t,p))
def smp(a,x,y):
    u,v=px(x,y);u=np.clip(u,0,a.shape[1]-1).astype(int);v=np.clip(v,0,a.shape[0]-1).astype(int);return a[v,u]
def outline(p):
    c=np.array(p.exterior.coords);pts=[];nr=[]
    for a,b in zip(c[:-1],c[1:]):
        d=b-a;L=np.hypot(*d)
        if L<2:continue
        n=max(2,int(L/.6));s=(np.arange(n)+.5)/n;pts.append(a+d*s[:,None]);nr.append(np.tile([d[1]/L,-d[0]/L],(n,1)))
    return np.vstack(pts),np.vstack(nr)
H=np.arange(3,90,1.)
def edge(p,lx,ly):
    P,N=outline(p);X=P[:,0][None]+H[:,None]*lx;Y=P[:,1][None]+H[:,None]*ly
    G=np.abs(smp(gx,X,Y)*N[:,0]-smp(gy,X,Y)*N[:,1]);return np.minimum(G,8).mean(1)
def shade(p,sx,sy):
    P,N=outline(p);m=(N[:,0]*sx+N[:,1]*sy)>.25*np.hypot(sx,sy)
    if not p.exterior.is_ccw:m=(-(N[:,0]*sx+N[:,1]*sy))>.25*np.hypot(sx,sy)
    Q=P[m]
    if len(Q)<4:return np.zeros(len(H))
    D=smp(dk,Q[:,0][None]+H[:,None]*sx,Q[:,1][None]+H[:,None]*sy).mean(1)-.45
    return np.cumsum(D)/12
known=[(i,t,p,lv(t)*3+1.5) for i,t,p in B if (lv(t) or 0)>=5 and abs(p.centroid.x)<650 and abs(p.centroid.y)<650]
idx=[int(np.argmin(abs(H-h))) for *_,h in known];print('known',len(known))
def z(a):return(a-a.mean())/(a.std()+1e-6)
best=max(((np.mean([z(edge(p,lx,ly))[max(0,k-2):k+3].max() for (_,_,p,_),k in zip(known,idx)]),lx,ly) for lx in np.arange(0,.4,.05) for ly in np.arange(.2,.8,.05)))
print('lean',best);_,lx,ly=best
sb=max((np.mean([z(shade(p,sx,sy))[k] for (_,_,p,_),k in zip(known,idx)]),sx,sy) for sx in np.arange(-.9,.1,.1) for sy in np.arange(.5,1.7,.1))
print('shadow',sb);_,sx,sy=sb
def est(p,w):
    s=z(edge(p,lx,ly))+w*z(shade(p,sx,sy));return H[int(np.argmax(s))]
for w in(0,.5,1,2,4):
    er=np.array([est(p,w)-h for _,_,p,h in known]);print('w',w,'median abs err m',np.median(abs(er)),'within 6m',round(np.mean(abs(er)<=6),2))
W=2
for f in(5,9,12,16,25):
    print(f,[est(p,W) for _,t,p,h in known if lv(t)==f][:14])
out={}
for i,t,p in B:
    if lv(t) is None and p.area>150 and abs(p.centroid.x)<650 and abs(p.centroid.y)<650:
        out[i]=float(est(p,W))
        if p.area>450:print(i,t.get('name',t['building'] if 'building' in t else ''),'xy',int(p.centroid.x),int(p.centroid.y),'A',int(p.area),'h',out[i])
json.dump(dict(lean=[float(lx),float(ly)],h=out),open('data/heights.json','w'))
