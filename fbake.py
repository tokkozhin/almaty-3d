"""Реальные фасады: развёртка каждой стены из лучшего ракурса -> атлас web/public/walls.webp + data/walls.json"""
from views import *;from level import gl;from shapely.geometry.polygon import orient;import shapely,time,concurrent.futures as cf
cv2.setNumThreads(1);T0=time.time();K=1.25;PPM=4;F=json.load(open('data/final.json'));FL=json.load(open('data/floors.json'));s0=np.array(json.load(open('data/s0.json')))
HM=np.load('data/hm.npy');IMG={d:cv2.imread(f'data/wb/{d}.jpg',0).astype('f4') for d in {c['d'] for c in cams}};RES={'2018-03-28':.6,'2019-12-12':1.,'2020-07-01':.6,'2021-02-24':.45,'2021-11-30':.75,'2022-11-02':.95,'2023-08-10':.75,'2024-12-12':.85,'2025-10-23':.8,'2026-04-30':1.,'2026-09-24':1.15}
R=1100/1024
def hm(x,y):
    i=np.clip(((550+s0[1]-y)/R).astype(int),0,1023);j=np.clip(((x+550-s0[0])/R).astype(int),0,1023);return HM[i,j]
def footprint(e,r):
    p=polys(e)
    if p.geom_type!='Polygon':p=max(p.geoms,key=lambda q:q.area)
    d=(r['dx'],r['dy']) if r['src']=='стерео' else s0;return orient(shapely.affinity.translate(p,*d).simplify(.35))
def wall(a,b,h,z,per):
    L=np.hypot(*(b-a));w=max(2,int(round(L*PPM)));k=max(4,int(round(h*PPM)));d=(b-a)/L;n=np.array([d[1],-d[0]]);u=(np.arange(w)+.5)*L/w;ht=h-(np.arange(k)+.5)*h/k;hh=np.repeat((z+ht/K)[:,None],w,1);x=np.tile(a[0]+d[0]*u,(k,1));y=np.tile(a[1]+d[1]*u,(k,1));C_=[]
    for c in cams:
        v=-(c['L']@n)
        if v<.17 or not c['seam'][0]<x.mean()<c['seam'][1]:continue
        ok=np.ones((k,w),bool)
        for dh in(1.2,2.5,4.5,7,10,14,19,25,32,40,50):    # перекрытие соседними домами и деревьями
            ok&=~(hm(x+n[0]*.8-c['L'][0]*dh,y+n[1]*.8-c['L'][1]*dh)>ht[:,None]+dh*K+1.)
        m=cv2.remap(IMG[c['d']],*proj(c,x+n[0]*.05,y+n[1]*.05,hh),cv2.INTER_CUBIC);mu=cv2.blur(m,(33,41));sd=np.sqrt(np.maximum(cv2.blur((m-mu)**2,(33,41)),0));q=np.clip((m-mu)/(sd+5),-2.6,2.6);snr=np.median(sd/(mu+25));C_.append((ok.mean()*min(v,.62)*RES[c['d']]*min(snr*4,1.2)*(.25 if mu.mean()<42 else 1),q,ok))
    if not C_:return None
    C_.sort(key=lambda t:-t[0]);out=np.full((k,w),np.nan,'f4')
    for sc,q,ok in C_[:4]:
        m=np.isnan(out)&ok;out[m]=q[m]
    if np.isnan(out).mean()>.8:return None
    return out,float(C_[0][0])
def runs(m,mn,gap):
    r=[];k=0
    while k<len(m):
        if m[k]:
            e=k
            while e<len(m) and (m[e] or m[e:e+gap+1].any()):e+=1
            if e-k>=mn:r.append((k,e))
            k=e
        k+=1
    return r
def layout(raw,h,per):
    """измеренная раскладка: столбцы окон (u0,u1), фаза этажа, высота окна; сила — насколько этажность видна над шумом"""
    k,w=raw.shape;nf=max(1,int(round((h-.8)/per)));p=(h-.8)/nf*PPM;S=8;rows=[]
    im=np.nan_to_num(raw)
    im=im-im.mean(0,keepdims=True)*0
    fo=np.zeros((int(round(p)),w));A=[]
    for f in range(nf):
        y0=k-(f+1)*p;ys=y0+np.arange(len(fo));yy=np.clip(ys.round().astype(int),0,k-1);A.append(im[yy])
    A=np.stack(A);fo=np.median(A,0) if nf>4 else A.mean(0);col=im.mean(0);r=fo-fo.mean(0,keepdims=True)
    noise=(A-fo).var(0).mean()/max(nf,1)+1e-3;st=float(r.var()/noise)
    prof=r.mean(1);mod=np.abs(np.fft.fft(r,axis=0)[1]);wp=(np.fft.fft(r,axis=0)[1]*np.maximum(mod-np.median(mod)*.3,0)).sum();ph=(np.angle(wp)+np.pi)/(2*np.pi)*-1  # строка минимума
    ymin=int(round((-np.angle(wp)+np.pi)/(2*np.pi)*len(fo)))%len(fo)
    hb=max(2,int(len(fo)*.22));band=fo[np.arange(ymin-hb,ymin+hb+1)%len(fo)].mean(0);band=cv2.GaussianBlur(band[None].astype('f4'),(0,0),.8)[0]
    a,b=np.percentile(band,[12,88]);cs=float((b-a)/np.sqrt(noise+.02));th=(a+b)/2;ru=runs(band<th,3,1)
    out=[]
    for u0,u1 in ru:
        m=mod[u0:u1].mean()/len(fo)*2;d=float(np.clip((th-band[u0:u1].mean())/(b-a+1e-3)+.45,.3,1));wd=(u1-u0)/PPM
        if wd<.7 or (u0<1 and wd<1) :continue
        out.append((u0,u1,'band' if m<.16 and wd>1.2 else 'win',d))
    return dict(nf=nf,p=p,y=ymin/len(fo),st=st,cs=cs,c=out,w=w)
def draw(raw,q,h,small):
    k,w=raw.shape;SS=4;M=np.zeros((k*SS,w*SS),'f4');p=q['p']
    for u0,u1,t,d in q['c']:
        x0,x1=u0/q['w']*w,u1/q['w']*w;x0+=.4;x1-=.4
        for f in range(q['nf']):
            yb=k-f*p;hh=(.80 if t=='band' else .47)*p;cy=k-(f+1)*p+q['y']*p;cy=np.clip(cy,yb-p+hh/2+p*.1,yb-hh/2-p*.12);y0,y1=cy-hh/2,cy+hh/2
            Y=slice(max(0,int(y0)),max(1,int(y1)));X=slice(max(0,int(x0)),max(int(x0)+1,int(x1)));v=np.nan_to_num(raw[Y,X]).mean() if raw[Y,X].size else 0
            if v>1.15 and q['st']>6 :continue            # на снимке в этой ячейке глухая светлая стена
            M[int(y0*SS):int(y1*SS),int(x0*SS):int(x1*SS)]=d*float(np.clip(1-.22*v,.65,1.))
    return cv2.resize(M,(w,k),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    J=[]
    for e in OSM:
        i=str(e['id'])
        if i in F and F[i]['h']>4 and e['tags'].get('shop')!='mall' and e['tags'].get('building')!='roof':
            r=F[i];p=footprint(e,r)
            if p.geom_type!='Polygon' or not p.intersects(box(-551,-551,551,551)):continue
            z=gl(p.centroid.x,p.centroid.y);per=FL[i]['p']*K if FL.get(i,{}).get('q',0)>2.2 else 3.1;c=np.array(p.exterior.coords)
            for k,(a,b) in enumerate(zip(c[:-1],c[1:])):
                if np.hypot(*(b-a))>2.2:J.append((i,k,a,b,r['h'],z,per))
    with cf.ThreadPoolExecutor(8) as ex:W=list(ex.map(lambda j:wall(*j[2:]),J))
    byB={}
    for n,(j,w) in enumerate(zip(J,W)):
        L=np.hypot(*(j[3]-j[2]))
        q=layout(w[0],j[4],j[6]) if w else None;byB.setdefault(j[0],[]).append([n,L,q,w])
    st=dict(своя=0,глухая=0,**{'с той же стены-близнеца':0},слабая=0);ar=dict.fromkeys(st,0.);ok=[]
    for i,v in byB.items():
        good=[x for x in v if x[2] and x[2]['st']>2.6 and x[2]['cs']>1.6 and x[2]['c']]
        for n,L,q,w in v:
            j=J[n];k_,w_=max(4,int(round(j[4]*PPM))),max(2,int(round(L*PPM)));raw=w[0] if w else np.zeros((k_,w_),'f4')
            if q and q['st']>2.6 and q['cs']>1.6:t='своя' if q['c'] else 'глухая'
            elif good and L>5:
                g=min(good,key=lambda x:abs(np.log(x[1]/L)));r_=g[1]/L
                if .8<r_<1.25:q=g[2];t='с той же стены-близнеца'
                else:
                    c=[(a_,b_,s_,d_) for a_,b_,s_,d_ in g[2]['c'] if b_<=w_-1];q=dict(g[2],c=c,w=w_) if r_>=1 else dict(g[2],c=[(a_+m_*g[2]['w'],b_+m_*g[2]['w'],s_,d_) for m_ in range(int(np.ceil(1/r_))) for a_,b_,s_,d_ in g[2]['c'] if b_+m_*g[2]['w']<=w_-1],w=w_);t='с той же стены-близнеца'
            else:t='слабая' if q and q['c'] else 'глухая'
            st[t]+=1;ar[t]+=L*j[4]
            M=draw(raw,q,j[4],0) if q and q['c'] else np.zeros(raw.shape,'f4')
            tone=cv2.GaussianBlur(np.nan_to_num(raw),(0,0),1.0);ok.append((j,(np.dstack([(M*255).astype('u1'),np.clip(128+tone*38,0,255).astype('u1'),np.zeros(raw.shape,'u1')]),0)))
    T_=sum(ar.values());print('стен',len(J),st,'доля площади',{k:round(v/T_,2) for k,v in ar.items()},round(time.time()-T0))
    ok.sort(key=lambda t:-t[1][0].shape[0]);AW=4096;AT=np.zeros((8192,AW,3),'u1');AT[...,1]=128;x=y=mh=0;M={}
    for j,(t,s) in ok:
        h,w=t.shape[:2]
        if w>AW-2:t=cv2.resize(t,(AW-2,h));w=AW-2
        if x+w+2>AW:x=0;y+=mh+2;mh=0
        AT[y:y+h,x:x+w]=t;AT[y:y+h,x+w]=t[:,-1];AT[y+h,x:x+w]=t[-1]
        M.setdefault(j[0],{})[j[1]]=[x,y,w,h];x+=w+2;mh=max(mh,h)
    H_=int(np.ceil((y+mh+2)/256)*256);AT=AT[:H_];json.dump(dict(w=AW,h=H_,m=M),open('data/walls.json','w'));pass
    from PIL import Image;Image.fromarray(AT).save('web/public/walls.webp',quality=72,method=5);import os;print('атлас',AW,H_,'МБ',os.path.getsize('web/public/walls.webp')/1e6,round(time.time()-T0));cv2.imwrite('data/chk2.png',np.hstack([255-AT[:1000,:950,0],AT[:1000,:950,1]]))
