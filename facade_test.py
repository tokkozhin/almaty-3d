from views import *
Bh=json.load(open('data/bh.json'));RGB={d:cv2.imread(f'data/wb/{d}.jpg') for d in {c['d'] for c in cams}}
OB={str(e['id']):e for e in OSM if 'building' in e.get('tags',{})}
def wall(a,b,h0,h1,c,ppm=6):
    L=np.hypot(*(b-a));w=int(L*ppm);k=int((h1-h0)*ppm);s=(np.arange(w)+.5)/w;x=a[0]+(b[0]-a[0])*s;y=a[1]+(b[1]-a[1])*s;h=h1-(np.arange(k)+.5)/ppm
    u,v=proj(c,np.tile(x,(k,1)),np.tile(y,(k,1)),np.tile(h[:,None],(1,w)));return cv2.remap(RGB[c['d']],u,v,cv2.INTER_CUBIC)
def vis(a,b,c):
    d=(b-a)/np.hypot(*(b-a));n=np.array([d[1],-d[0]]);return float(-(c['L']@n))   # стена видна, если наклон уводит крышу от нормали
if __name__=='__main__':
    import sys
    from shapely.geometry.polygon import orient
    rows=[]
    for i in sys.argv[1:]:
        p=orient(polys(OB[i]).simplify(.4));r=Bh[i];c=np.array(p.exterior.coords);E=sorted([(np.hypot(*(b-a)),k) for k,(a,b) in enumerate(zip(c[:-1],c[1:]))],reverse=True)[:4]
        for L,k in E:
            a,b=c[k]+[r['dx'],r['dy']],c[k+1]+[r['dx'],r['dy']];x=(a[0]+b[0])/2;cs=sorted([(vis(a,b,q),j) for j,q in enumerate(cams) if q['seam'][0]<x<q['seam'][1]],reverse=True)[:3]
            ims=[]
            for v,j in cs:
                if v<.12:continue
                m=wall(a,b,-8,r['h']+3,cams[j]);cv2.putText(m,f"{i[-5:]} e{k} {cams[j]['d'][2:7]} v{v:.2f}",(3,12),0,.4,(0,0,255),1)
                for hh in range(-5,int(r['h'])+3,5):cv2.line(m,(0,int((r['h']+3-hh)*6)),(6,int((r['h']+3-hh)*6)),(0,255,255),1)
                ims.append(m)
            if ims:rows.append(np.hstack(ims))
    W=1900;out=[];cur=[];x=0
    cv=np.zeros((6000,W,3),'u1');x=y=mh=0
    for r in rows:
        r=r[:,:W]
        if x+r.shape[1]>W:x=0;y+=mh+4;mh=0
        cv[y:y+r.shape[0],x:x+r.shape[1]]=r;x+=r.shape[1]+6;mh=max(mh,r.shape[0])
    cv2.imwrite('data/fac.png',cv[:min(y+mh,2600)])
