import boot
from views import *;from shapely.geometry.polygon import orient
Bh=json.load(open('data/bh.json'));IMG={d:cv2.imread(f'data/wb/{d}.jpg',0).astype('f4') for d in {c['d'] for c in cams}}
s=np.array(json.load(open('data/ground.json')))
def gl(x,y):u,v=x/500,y/500;return float(np.array([1,u,v,u*u,u*v,v*v,u**3,u*u*v,u*v*v,v**3])@s)
PR=np.arange(2.2,4.2,.02);out={};allp=[]
for e in OSM:
    i=str(e['id']);t=e.get('tags',{})
    if i not in Bh or Bh[i]['margin']<.8 or Bh[i]['h']<9:continue
    p=polys(e)
    if p.geom_type!='Polygon' or p.area<150:continue
    r=Bh[i];H=r['h'];p=orient(p.simplify(.4));c=np.array(p.exterior.coords)+[r['dx'],r['dy']];hs=np.arange(H-1.5,max(-1,H-60),-.15);acc=np.zeros(len(PR));n=0
    if len(hs)<40:continue
    for a,b in zip(c[:-1],c[1:]):
        L=np.hypot(*(b-a))
        if L<9:continue
        d=(b-a)/L;nn=np.array([d[1],-d[0]]);u=np.arange(.3,L-.3,.25)
        for q in cams:
            if not q['seam'][0]<a[0]<q['seam'][1] or -(q['L']@nn)<.3:continue
            U,V=proj(q,a[0]+d[0]*np.tile(u,(len(hs),1)),a[1]+d[1]*np.tile(u,(len(hs),1)),np.repeat(hs[:,None],len(u),1));m=cv2.remap(IMG[q['d']],U,V,cv2.INTER_LINEAR);m=m-cv2.blur(m,(1,27));m/=m.std()+3
            f=np.exp(2j*np.pi*hs[None,:]/PR[:,None])@m   # спектр по столбцам: фаза может отличаться
            f=f.reshape(len(PR),-1);k=max(1,f.shape[1]//12);f=np.add.reduceat(f,np.arange(0,f.shape[1],k),1);P=(np.abs(f)**2).mean(1)/(k*len(hs));acc+=P*L;n+=L
    if n==0:continue
    P=acc/n;k=P.argmax();q_=P[k]/np.median(P);q=p.centroid;h=H-gl(q.x,q.y);out[i]=dict(p=float(PR[k]),q=float(q_),h=h)
    if q_>3 and 0<k<len(PR)-1:allp.append((float(PR[k]),q_,lv(t),round(h,1),round(h/PR[k],1),int(q.x),int(q.y)))
json.dump(out,open('data/floors.json','w'));allp.sort(key=lambda a:-a[1])
for a in allp[:45]:print('шаг %.2f  сила %.1f  OSM эт %s  h %.1f  h/шаг %.1f  (%d,%d)'%a)
print('медиана шага',np.median([a[0] for a in allp]))
