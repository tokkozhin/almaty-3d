"""Итог измерений: высота, сдвиг контура, надстройки и пониженные части каждого здания -> data/final.json"""
import boot
from bheights import *;from level import gl;from shapely.geometry.polygon import orient;from scipy import ndimage as nd;import shapely
K=1.25
OV={'1192378705':64,'250274799':52,'250274811':49.9,'1576777741':14,'6375938':13.4,'1165307927':25,'1165307928':36,'1576777743':41.6,'1576777744':41.6,'1576777745':41.6,'1576777750':41.6}
Z=np.load('data/dsm.npz');DS,CF=Z['h'],Z['c'];Bh=json.load(open('data/bh.json'));FL=json.load(open('data/floors.json'));res={};cnt={};dis=[]
def axis(p):
    c=np.array(p.minimum_rotated_rectangle.exterior.coords);a,b=c[1]-c[0],c[2]-c[1];a=a if np.hypot(*a)>np.hypot(*b) else b;return a/np.hypot(*a)
def comps(p,mask,rel,mn,mx,x0,y1):
    out=[];lab,n=nd.label(nd.binary_opening(mask,np.ones((3,3))));ax=axis(p);ay=np.array([-ax[1],ax[0]])
    for k in range(1,n+1):
        i,j=np.where(lab==k);A=len(i)*.16
        if not mn<=A<=mx:continue
        P=np.c_[x0+(j+.5)*.4,y1-(i+.5)*.4];u,v=P@ax,P@ay;u0,u1=np.percentile(u,[4,96]);v0,v1=np.percentile(v,[4,96]);A2=(u1-u0+.4)*(v1-v0+.4)
        if A<.55*A2 or min(u1-u0,v1-v0)<1.6:continue
        out.append(([(ax*a+ay*b).round(2).tolist() for a,b in((u0,v0),(u1,v0),(u1,v1),(u0,v1))],float(np.median(rel[lab==k])*K)))
    return out
for e in OSM:
    t=e.get('tags',{});i=str(e['id'])
    if not('building' in t or 'building:part' in t) or i not in Bh:continue
    p=polys(e)
    if p.geom_type!='Polygon':p=max(p.geoms,key=lambda q:q.area)
    q=p.centroid;r=Bh[i];m=K*(r['h']-gl(q.x,q.y));L=lv(t);E_=L*3.15+1 if L else None;ty=t.get('building');A=p.area;src='стерео'
    if L:
        ra=m/E_;fq=FL.get(i,{}).get('q',0)
        if r['margin']>.8 and .62<ra<1.55:h=m
        elif r['margin']>1.5 and A>300 and .5<ra<1.9:h=m
        else:h=E_;src='этажность'
        if src=='стерео' and not .8<ra<1.25:dis.append((i,L,round(m,1),round(FL.get(i,{}).get('h',0)/FL.get(i,{}).get('p',1),1),round(fq,1),int(q.x),int(q.y)))
    else:
        lo,hi=(2.6,9.5) if A<130 or ty=='house' else (3,90)
        if r['margin']>(.8 if A>130 else .5) and lo<=m<=hi:h=m
        else:h={'house':5,'garages':2.8,'garage':2.8,'service':3}.get(ty,3.4 if A<45 else 4.8);src='типовая'
    if not L and r['margin']>3 and m<lo:h=max(m,1.);src='стерео'
    if i in OV and src!='стерео' or i in('1165307927','1576777743'):h=OV[i];src='вручную'
    rec=dict(h=round(float(h),1),src=src,dx=r['dx'] if src=='стерео' else 0,dy=r['dy'] if src=='стерео' else 0,m=round(r['margin'],2))
    if src=='стерео' and A>200 and h>8:
        P=shapely.affinity.translate(p,r['dx'],r['dy']).buffer(-1.2)
        if not P.is_empty:
            x0,y0,x1,y1=P.bounds;j0,j1=int((x0+565)/.4),int((x1+565)/.4)+1;i0,i1=int((565-y1)/.4),int((565-y0)/.4)+1
            if i0>=0 and j0>=0 and i1<2824 and j1<2824:
                X,Y=np.meshgrid(-565+(np.arange(j0,j1)+.5)*.4,565-(np.arange(i0,i1)+.5)*.4);ins=shapely.contains_xy(P,X,Y);rel=DS[i0:i1,j0:j1]-r['h'];cf_=CF[i0:i1,j0:j1]
                bx=-565+j0*.4;by=565-i0*.4;near=(cf_>.18)&ins
                rec['up']=comps(p,near&(rel>1.5)&(rel<8),rel,7,A*.4,bx,by);rec['lo']=[c for c in comps(p,near&(rel<-2.6)&(rel>-r['h']+3),rel,max(60,.08*A),A*.6,bx,by)]
    cnt[src]=cnt.get(src,0)+1;res[i]=rec
json.dump(res,open('data/final.json','w'))
print(cnt,'надстроек',sum(len(r.get('up',[])) for r in res.values()),'пониженных',sum(len(r.get('lo',[])) for r in res.values()))
print('расхождения с OSM: (id, OSM эт, м, этажей по фасаду, сила, x, y)');[print(' ',d) for d in dis]
print('крупные без этажности:')
for e in OSM:
    i=str(e['id'])
    if i in res and not lv(e['tags']):
        p=polys(e)
        if p.area>600:print(' ',i,res[i]['h'],res[i]['src'],res[i]['m'],'A',int(p.area),(int(p.centroid.x),int(p.centroid.y)),e['tags'].get('name','')[:25])
# MEGA: части крыши отдельно, в системе снимка 2026-09-24
