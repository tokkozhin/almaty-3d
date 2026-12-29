"""Местный уровень земли в системе стерео: согласие ракурсов на участках дорог, парковок, спортплощадок."""
import time;from bheights import *
import shapely
RW={'primary':14,'secondary':11,'tertiary':9,'residential':6.5,'service':4.5,'unclassified':6,'footway':2.5,'pedestrian':5}
bu=unary_union([p for p in(polys(e) for e in OSM if 'building' in e.get('tags',{})) if p is not None]).buffer(1.5);PCH=[]
for e in OSM:
    t=e.get('tags',{});k=t.get('highway')
    if k in RW and e['type']=='way' and t.get('bridge') in(None,'no') and not t.get('tunnel'):
        l=LineString(line(e['geometry']));n=max(1,round(l.length/45))
        for i in range(n):
            q=shapely.ops.substring(l,i/n,(i+1)/n,normalized=True)
            if q.geom_type=='LineString' and q.length>18:PCH.append((k,q.buffer(RW[k]/2,cap_style=2)))
    elif t.get('leisure')=='pitch' or (t.get('amenity')=='parking' and t.get('parking') not in('underground','multi-storey')):
        p=polys(e)
        if p is not None and p.geom_type=='Polygon' and p.area>100:PCH.append(('area',p))
def f(a):
    k,p=a;p=p.difference(bu)
    if p.geom_type!='Polygon' or p.area<60 or abs(p.centroid.x)>555 or abs(p.centroid.y)>555:return
    A,E,N=pts(p);x=p.centroid.x;cs=[c for c in cams if c['seam'][0]<x<c['seam'][1]]
    if len(A)<12:return
    H,DX,DY=[a.ravel().astype('f4') for a in np.meshgrid(np.arange(-13,14,.5),(-1,0,1),(-1,0,1),indexing='ij')];t,e=score(A,E,N,H,DX,DY,cs);s=(t+5*e).reshape(-1,9).max(1);hs=np.arange(-13,14,.5);j=s.argmax()
    return x,p.centroid.y,hs[j],(s[j]-s[abs(hs-hs[j])>3].max())/(s.std()+1e-6),p.area,k
if __name__=='__main__':
    with cf.ThreadPoolExecutor(8) as ex:P=[r for r in ex.map(f,PCH) if r]
    g=[r for r in P if r[3]>.5 and abs(r[2])<12];print(len(P),'участков, уверенных',len(g))
    T=[[[] for _ in range(9)] for _ in range(9)]
    for x,y,h,m,a,k in g:T[min(8,int((560-y)/125))][min(8,int((x+560)/125))].append(h)
    for r in T:print('  '.join(f'{np.median(c):5.1f}/{len(c):<2d}' if c else '   -    ' for c in r))
    Q=np.array([(x,y,h,min(m,3)) for x,y,h,m,*_ in g]);u,v=Q[:,0]/500,Q[:,1]/500;A=np.c_[np.ones(len(u)),u,v,u*u,u*v,v*v,u**3,u*u*v,u*v*v,v**3];w=Q[:,3].copy()
    s=np.r_[np.median(Q[:,2]),np.zeros(9)]
    for i in range(60):
        r=Q[:,2]-A@s;w=Q[:,3]/(1+(r/1.)**2)**2;Wt=A*w[:,None];s=np.linalg.solve(A.T@Wt+np.diag([1e-6]+[1.5]*9),Wt.T@Q[:,2])
    print('коэф',s.round(2),'в пределах 1.5 м',(abs(r)<1.5).mean().round(2));json.dump(s.tolist(),open('data/ground.json','w'))
    Bh=json.load(open('data/bh.json'));R_={}
    def gl(x,y):u,v=x/500,y/500;return np.array([1,u,v,u*u,u*v,v*v,u**3,u*u*v,u*v*v,v**3])@s
    for e in OSM:
        t=e.get('tags',{});i=str(e['id'])
        if i in Bh and lv(t) and Bh[i]['margin']>1:
            p=polys(e)
            if p.area>130:q=p.centroid;R_.setdefault(int(lv(t)),[]).append((round(float(Bh[i]['h']-gl(q.x,q.y)),1),int(q.x),int(q.y)))
    for l in sorted(R_):print(l,'эт медиана',np.median([a[0] for a in R_[l]]).round(1),sorted(R_[l],key=lambda k:k[1]) if l in(5,9,12,16) else sorted(a[0] for a in R_[l]))
