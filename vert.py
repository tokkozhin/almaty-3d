"""Уточнение вертикали: на развёртках высоких фасадов вертикальные линии должны стоять вертикально."""
import sys;from views import *;from shapely.geometry.polygon import orient
Bh=json.load(open('data/bh.json'));IMG={}
for d in {c['d'] for c in cams}:
    g=cv2.imread(f'data/wb/{d}.jpg',0).astype('f4');IMG[d]=g
rows=[];ppm=4
for e in OSM:
    i=str(e['id']);t=e.get('tags',{})
    if i not in Bh or Bh[i]['margin']<1 or Bh[i]['h']<24 or (lv(t) or 9)<9:continue
    p=polys(e)
    if p.geom_type!='Polygon' or p.area<150:continue
    p=orient(p.simplify(.4));c=np.array(p.exterior.coords);r=Bh[i];H=r['h']
    for a,b in zip(c[:-1],c[1:]):
        L=np.hypot(*(b-a))
        if L<12:continue
        d=(b-a)/L;a=a+[r['dx'],r['dy']];n=np.array([d[1],-d[0]])
        for q in cams:
            if not q['seam'][0]<a[0]<q['seam'][1] or -(q['L']@n)<.2:continue
            w=int(L*ppm);hs=np.arange(H-3,max(H-45,6),-.25);best=[]
            for al in np.arange(-.4,.41,.02):
                # опорная высота — крыша: там контур уже совмещён
                u=(np.arange(w)+.5)/ppm;x=a[0]+d[0]*(u[None]+al*(hs[:,None]-H));y=a[1]+d[1]*(u[None]+al*(hs[:,None]-H));U,V=proj(q,x,y,np.repeat(hs[:,None],w,1));m=cv2.remap(IMG[q['d']],U,V,cv2.INTER_LINEAR)
                g=np.diff(cv2.GaussianBlur(m,(0,0),.8),axis=1);g=np.clip(g,-12,12);best.append((g.mean(0)**2).mean()/((g**2).mean()+1.))
            best=np.array(best);k=best.argmax();al=-.4+.02*k;sh=(best[k]-np.median(best))/(np.median(best)+.02)
            if 0<k<40:rows.append((d[0],d[1],q['L'][0],q['L'][1],al,sh))
R=np.array(rows);R=R[R[:,5]>np.percentile(R[:,5],40)];cr=lambda a,b:a[0]*b[1]-a[1]*b[0];d=R[:,:2].T;L=R[:,2:4].T;cd=cr(d,L);A=np.c_[L[1]/cd,-L[0]/cd];y=R[:,4];w=R[:,5].copy();s=np.zeros(2)
# устойчивое решение: сетка, затем IRLS
G=np.arange(-.3,.301,.02);sc=[(np.sum(R[:,5]*np.exp(-((A@[a,b]-y)/.05)**2)),a,b) for a in G for b in G];s=np.array(max(sc)[1:])
for _ in range(40):r=y-A@s;w=R[:,5]/(1+(r/.03)**2)**2;s=np.linalg.solve(A.T@(A*w[:,None]),A.T@(w*y))
r=y-A@s;print('стен×видов',len(R),'dL',s.round(3),'в пределах 0.05:',(abs(r)<.05).mean().round(2),'медиана|r|',np.median(abs(r)).round(3))
if '-w' in sys.argv:
    for c in C['cams']:c['L']=(np.array(c['L'])+s).tolist();c.pop('seam',0);c['O']=list(c['O'])
    json.dump(C,open('data/calib.json','w'))
