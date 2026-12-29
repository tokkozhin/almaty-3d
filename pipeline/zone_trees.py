"""Кроны и породы по снимкам трёх сезонов → data/zones/<id>/trees.json: [x, y, высота, радиус, порода].
Запуск: python district.py trees <id>; проверка глазами: python district.py view <id> x y полуразмер файл.jpg trees [spring|autumn].
Место и размер кроны берутся с летнего снимка, хвойные — с мартовского (листвы нет, зелены только они), порода лиственных — по цвету весной, летом
и осенью и по размеру. Порода — это тип силуэта, а не ботанический вид: надёжно отличаются только хвойные."""
import boot
import json,math,os,sys,numpy as np,cv2
from scipy.spatial import cKDTree
import zone_sat as S
from zoneinfo import Zone
cv2.setNumThreads(2);cv2.setRNGSeed(1)
KINDS=['ель','сосна','туя','широкая','округлая','тополь','берёза','ива','плодовое']   # тот же порядок в web/src/planting.js
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def green(I):   # чем зеленее соседей красный и синий; яркость
    b,g,r=cv2.split(I);return (2*g-r-b)/(b+g+r+1),(b+g+r)/3
haze=lambda I:np.percentile(I[::7,::7].reshape(-1,3),.7,axis=0).astype(np.float32)   # дымка красит тени в синий и зелёный: самое тёмное в каждом цвете — ноль
def align(A,B,m):   # сдвиг снимка B относительно A по кускам 220 м: у съёмок разный наклон
    n=int(220/m);H,W=A.shape;ny,nx=max(1,round(H/n)),max(1,round(W/n));F=np.zeros((ny,nx,2),np.float32);P=np.zeros((ny,nx),np.float32)
    e=lambda a:cv2.magnitude(cv2.Sobel(a,cv2.CV_32F,1,0),cv2.Sobel(a,cv2.CV_32F,0,1));A,B=(np.minimum(e(G(a,1)),90) for a in(A,B));k=min(n,H,W);w=cv2.createHanningWindow((k,k),cv2.CV_32F)
    for j in range(ny):
        for i in range(nx):
            y=min(H-k,j*H//ny);x=min(W-k,i*W//nx);(dx,dy),p=cv2.phaseCorrelate(A[y:y+k,x:x+k],B[y:y+k,x:x+k],w)
            if math.hypot(dx,dy)*m<9:F[j,i]=dx,dy;P[j,i]=p
    ok=P>.04;mid=np.median(F[ok],0) if ok.any() else np.zeros(2);bad=~ok|(np.hypot(*(F-mid).transpose(2,0,1))*m>5);F[bad]=mid
    return cv2.resize(F,(W,H),interpolation=cv2.INTER_LINEAR) if min(ny,nx)>1 else np.full((H,W,2),mid,np.float32)
def warp(I,F):
    H,W=F.shape[:2];y,x=np.mgrid[:H,:W].astype(np.float32);return cv2.remap(I,x+F[...,0],y+F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def blobs(f,m,R,low,gap):
    """пятна разных размеров: максимум разности размытий по месту и по радиусу. f — яркость кроны на нулевом фоне, R — радиусы в метрах"""
    L=[G(f,r/m/1.6) for r in [R[0]/1.25,*R]];D=[(a-b)*2.2 for a,b in zip(L,L[1:])];X=[]
    for k,d in enumerate(D):
        q=int(max(3,R[k]*.8/m))|1;p=(d>=cv2.dilate(d,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(q,q))))&(d>low)
        for o in D[max(0,k-1):k]+D[k+1:k+2]:p&=d>=o*.97
        y,x=np.nonzero(p);X.append(np.c_[x,y,np.full(len(x),R[k]/1.12),d[y,x]])
    X=np.concatenate(X);return thin(X[np.argsort(-X[:,3]*X[:,2])],m,gap)
def thin(X,m,gap):   # сильные первыми; ближе gap от суммы радиусов двух крон не бывает
    if not len(X):return X
    keep=np.ones(len(X),bool);t=cKDTree(X[:,:2]);r=X[:,2]/m
    N=t.query_ball_point(X[:,:2],gap*(r+r.max()))
    for i,n in enumerate(N):
        if keep[i]:
            n=np.array(n);n=n[n>i];keep[n[np.hypot(*(X[n,:2]-X[i,:2]).T)<gap*(r[n]+r[i])]]=False
    return X[keep]
def mean(a,X,m,k=.7):   # среднее по кругу кроны
    x,y=X[:,0].astype(int),X[:,1].astype(int);v=np.zeros((len(X),)+a.shape[2:],np.float32);q=np.digitize(X[:,2],[1.6,2.6,3.8,5.2])
    for i,r in enumerate([1.2,2.1,3.2,4.5,6]):
        s=q==i
        if s.any():v[s]=G(a,r*k/m)[y[s],x[s]]
    return v
def load(z):
    g,path=S.photo(z);I=cv2.imread(path);Q=2 if g.get('z',19)==19 else 1
    if Q==2:I=cv2.resize(I,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    m=2*.2979*math.cos(math.radians(S.LAT0+z.center[1]/S.KY));H,W=I.shape[:2];out=[I];g=dict(g,Q=Q)
    with open(z.data+'/season.json') as f:q=json.load(f)
    for n in('spring','autumn'):
        B=cv2.imread(f'{z.data}/{n}.jpg');dx=(g['x0']/Q-q['x0'])*256;dy=(g['y0']/Q-q['y0'])*256
        out.append(cv2.warpAffine(B,np.float32([[1,0,-dx],[0,1,-dy]]),(W,H),borderMode=cv2.BORDER_REPLICATE))
    return out,m,g
def lonlat(g,X):
    q=lambda a:(a+.5)*g['Q']/256;N=2**g.get('z',19);lon=(q(X[:,0])+g['x0'])/N*360-180;lat=np.degrees(np.arctan(np.sinh((1-2*(q(X[:,1])+g['y0'])/N)*math.pi)));return (lon-S.LON0)*S.KX,(lat-S.LAT0)*111100
def leafless(z,g,shape):   # где весенний кадр снят в марте (zone_season.py, bare.json)
    from shapely.geometry import shape as geom,box
    with open('data/wb/bare.json') as f:q=geom(json.load(f)).intersection(box(z.x0-80,z.y0-80,z.x1+80,z.y1+80))
    B=np.zeros(shape,np.uint8);k=256/g['Q']
    for p in getattr(q,'geoms',[q]):
        if p.geom_type!='Polygon' or p.is_empty:continue
        for n,c in enumerate([p.exterior,*p.interiors]):
            e=[S.tile(x,y,g.get('z',19)) for x,y in c.coords];cv2.fillPoly(B,[np.int32([[(u-g['x0'])*k,(v-g['y0'])*k] for u,v in e])],0 if n else 1)
    return B
def kinds(LD,F,X,C,bare,m,g,M,at,inner):
    """порода каждой кроны → [x, y, высота, радиус, порода]"""
    out=[];rnd=lambda x,y,k:np.abs(np.sin(x*12.9+y*78.2+k)*43758.5)%1;solid=M.astype(np.float32);I,V,A=(F[n] for n in'IVA')
    dense=lambda f,Q:mean(f,np.c_[Q[:,:2],np.full(len(Q),4.)],m,1)
    if len(X):
        x,y=lonlat(g,X+at);w=X[:,2].copy();H=LD.H(x,y)+LD.Z0;n=len(X);c,a=mean(I,X,m),mean(A,X,m);s,q=c.sum(1)+6,a.sum(1)+6
        fresh=(c[:,1]-c[:,2])/s;yellow=(a[:,2]-a[:,1])/q;lit=a.sum(1)>70;dark=c[:,1];t=cKDTree(np.c_[x,y]);k=min(6,n);d,i=t.query(np.c_[x,y],k=k);d,i=d.reshape(n,k),i.reshape(n,k);W=(d<11)[...,None]*np.r_[2.5,np.ones(k-1)][:,None]   # соседи в аллее и роще обычно одной породы
        fresh,yellow=((v[i][...,None]*W).sum((1,2))/W.sum((1,2)) for v in(fresh,yellow));full=dense(solid,X);u=rnd(x,y,0)
        # ряд: соседи вытянуты в линию
        P=np.c_[x,y][i]-np.c_[x,y][:,None];w2=(d<13)[...,None];cov=np.einsum('nki,nkj->nij',P*w2,P*w2);e=np.linalg.eigvalsh(cov+np.eye(2)*1e-3);row=(e[:,0]<.06*e[:,1])&((d<13).sum(1)>=4)
        on=bare[X[:,1].astype(int),X[:,0].astype(int)]>0;K=np.full(n,4)
        K[w>=4.1]=3;K[(w<2.5)&(full<.62)]=8
        K[on&(fresh>.125)&(w>2.3)&(yellow<.0)]=7
        K[on&lit&(yellow>.05)&(w>1.6)&(w<4.2)]=6
        K[row&(w>1.5)&(w<3.3)&(full<.8)&(yellow<.03)]=5
        # в горах без весеннего кадра: от 1850 м почти сплошь тянь-шаньская ель, ниже — в сомкнутом лесу не на южных склонах; остальное яблоня, осина, рябина
        up=~on&(H>1600);north=LD.H(x,y+40)-LD.H(x,y-40)<4;K[up&np.where(H>1850,(fresh<.15)|(dark<45),((full>.4)&north&(H>1650))|(dark<44)&(fresh<.12))]=0;w[K==0]=np.clip(w[K==0]*.85,1.3,3.4)
        d2,_=t.query(np.c_[x,y],k=min(2,n));shade=up&(dark<13)&(d2[:,-1]<5);out.append(np.c_[x,y,w,K][~shade&inner(X)])   # чёрное рядом с кроной — её тень
    if C is not None and len(C):
        x,y=lonlat(g,C+at);w=C[:,2];c=mean(V,C,m,.6);s=c.sum(1)+6;warm=(c[:,1]-c[:,0])/s;near=dense(F['ev'],C);ok=bare[C[:,1].astype(int),C[:,0].astype(int)]>0
        K=np.zeros(len(C),int);K[(warm>.13)&(w>1.9)|(w>3.3)]=1;K[(w<1.7)&(near<.42)]=2;e=(K==0)&(w>=1.7)
        if e.any():K[(K==2)&(cKDTree(np.c_[x,y][e]).query(np.c_[x,y])[0]<6)]=0   # мелкая рядом с елями — тоже ель
        out.append(np.c_[x,y,w,K][ok&inner(C)])
    T=np.concatenate(out) if out else np.zeros((0,4));x,y,w,K=T.T;K=K.astype(int);u=rnd(x,y,1)
    #        ель  сосна туя  широк округ тополь берёза ива плодовое : высота = радиус·a + b
    a=np.array([4.3,2.6,2.6,2.1,2.5,5.4,3.5,2.2,1.7])[K];b=np.array([2.5,4.,1.,3.5,2.,4.,3.,2.5,1.2])[K];top=np.array([24,19,6,19,16,24,17,15,6])[K]
    w=np.where(K==5,w*.72,w);h=np.clip((w*a+b)*(.86+.28*u),1.8,top*(.9+.1*u));return np.round(np.c_[x,y,h,w,K],2)
def run(z,debug=None):
    """лист обрабатывается кусками с запасом по краям: так хватает памяти на несколько листов сразу"""
    from terrain import Land
    P,m,g=load(z);H,W=P[0].shape[:2];bare=leafless(z,g,(H,W));LD=Land();D=[haze(p) for p in P];N=1500;E=int(45/m);T=[]
    for j in range(0,H,N):
        for i in range(0,W,N):
            y0,x0=max(0,j-E),max(0,i-E);q=np.s_[y0:min(H,j+N+E),x0:min(W,i+N+E)]
            if min(H-j,W-i)<40:continue
            T.append(part([p[q].astype(np.float32) for p in P],D,bare[q],m,g,LD,np.array([x0,y0,0,0]),(i-x0,j-y0,min(N,W-i),min(N,H-j))))
    T=np.concatenate(T)
    if debug is not None:debug.update(dict(zip('IVA',P)),m=m,g=g)
    return T[(T[:,0]>z.x0-5)&(T[:,0]<z.x1+5)&(T[:,1]>z.y0-5)&(T[:,1]<z.y1+5)]
def part(P,D,bare,m,g,LD,at,core):
    I,V,A=P;ex,l=green(I);same=not bare.any();H,W=l.shape
    if not same:   # в предгорьях в марте местами снег: по такому кадру хвою не узнать
        j,i=np.mgrid[0:H:60,0:W:60];x,y=lonlat(g,np.c_[i.ravel(),j.ravel()]+at[:2]);Z=(LD.H(x,y)+LD.Z0).reshape(j.shape).astype(np.float32)
        if Z.max()>1050:
            white=((V.min(2)>150)&(V.max(2)-V.min(2)<45)).astype(np.float32);bare=(bare*~((G(cv2.resize(white,None,fx=.1,fy=.1,interpolation=cv2.INTER_AREA),70/m/10)>.02).astype(bool)[np.minimum(np.arange(H)//10,round(H*.1)-1)][:,np.minimum(np.arange(W)//10,round(W*.1)-1)]&(cv2.resize(Z,(W,H))>1050))).astype(np.uint8);same=not bare.any()
    if not same:V,A=(warp(B,align(l,green(B)[1],m)) for B in(V,A))
    CI,CV,CA=(np.maximum(p-d,0) for p,d in zip((I,V,A),D));inner=lambda X:(X[:,0]>=core[0])&(X[:,0]<core[0]+core[2])&(X[:,1]>=core[1])&(X[:,1]<core[1]+core[3])   # запас по краям отбросить
    # летом: зелёное, темнее и неровнее газона
    b,gr,r=cv2.split(I);lum=G(l,.5/m);dark=G(l,2/m);var=np.sqrt(np.maximum(G(l*l,2/m)-dark**2,0));veg=G(ex,.6/m);fine=np.sqrt(G((G(l,.5/m)-G(l,1.8/m))**2,3/m))
    tree=(veg>.06)&(dark<60)&(fine>4.4)&(var>9)&(gr>b*1.02)
    tree|=(veg>.055)&(lum<66)&(lum+9<G(l,4/m))&(gr>b*1.02)
    tree&=G(gr-(r+b)/2,.8/m)>3.5
    cb,cg,cr=(G(q,.6/m) for q in cv2.split(CI));tree&=(cg>cb*1.04)&(cg+4>cr)&(cg>5)   # в тени дома синий не слабее зелёного
    M=cv2.morphologyEx(cv2.morphologyEx(tree.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8)),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    # освещённая верхушка яркая, просветы между кронами тёмные: вне зелени ноль
    top=np.clip(lum/np.maximum(G(l*M,6/m)/np.maximum(G(M.astype(np.float32),6/m),.05),12),0,1.8);R=[1.3,1.7,2.2,2.8,3.5,4.3,5.2,6.2]
    X=blobs(G((M*(.4+.6*top)).astype(np.float32),.6/m),m,R,.06,.74);X=X[M[X[:,1].astype(int),X[:,0].astype(int)]>0]
    full=mean(M.astype(np.float32),np.c_[X[:,:2],np.full(len(X),4.)],m,1);X=X[(X[:,2]>1.9)|(full<.55)]   # мелочь внутри массива — листва соседней кроны
    for _ in range(2):   # пустоты внутри сплошной листвы: верхушки там не выделяются, ставим крону по размеру просвета
        free=M.copy()
        for a in X:cv2.circle(free,(int(a[0]),int(a[1])),max(1,int(a[2]/m*.95)),0,-1)
        d=G(cv2.distanceTransform(free,cv2.DIST_L2,5),.4/m)*m;k=int(3.4/m)|1;y,x=np.nonzero((d>1.15)&(d>=cv2.dilate(d,np.ones((k,k),np.uint8))));X=np.concatenate([X,thin(np.c_[x,y,np.clip(d[y,x]*1.25,1.5,4.5),np.zeros(len(x))][np.argsort(-d[y,x])],m,.74)])
    # хвойные: весной тёмные и зелёные, летом тоже зелёные
    if same:ev=C=None
    else:
        b2,g2,r2=(G(c,.45/m) for c in cv2.split(CV));sv=b2+g2+r2+6;hue=(g2-r2)/sv
        # у съёмок разный оттенок: хвоя зеленее обычных голых крон этого же куска
        q=hue[(M>0)&(bare>0)][::5];tint=float(np.clip(min(np.percentile(q,75)+.05,np.median(q)+.16),.013,.3)) if len(q)>50 else .013
        if tint>.09:tint=9   # зеленит весь снимок — такому кадру не верим
        E=((hue>tint)&((g2-b2)/sv>.045)&(g2>11)&(g2<62)&((cv2.dilate(M,np.ones((7,7),np.uint8))>0)|(g2<50)&(sv<.8*G(sv,5/m)))).astype(np.uint8);E=cv2.morphologyEx(E,cv2.MORPH_OPEN,np.ones((2,2),np.uint8));ev=E.astype(np.float32)
        C=blobs(G(ev,.3/m),m,[1.2,1.6,2.1,2.7,3.4,4.2],.10,.62);C=C[mean(ev,C,m,.5)>.45] if len(C) else C
        ev*=bare;big=mean(ev,X,m,.8);X=X[big<.38];C=C[bare[C[:,1].astype(int),C[:,0].astype(int)]>0]
        if len(C) and len(X):   # лиственная крона внутри хвойной — это она же
            d,i=cKDTree(C[:,:2]).query(X[:,:2]);X=X[d*m>.6*(X[:,2]+C[i,2])]
    return kinds(LD,dict(I=CI,V=CV,A=CA,ev=ev),X,C,bare,m,g,M,at,inner)
if __name__=='__main__':
    z=Zone(sys.argv[1]);T=run(z);n=np.bincount(T[:,4].astype(int),minlength=len(KINDS))
    with open(z.data+'/trees.json','w') as f:json.dump(dict(trees=[[*q[:4],int(q[4])] for q in T.tolist()]),f,separators=(',',':'))
    print(z.id,'крон',len(T),'радиус',np.percentile(T[:,3],[10,50,90]) if len(T) else '—',{k:int(v) for k,v in zip(KINDS,n)})
