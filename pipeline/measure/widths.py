"""Ширина проезжей части: поперечный профиль снимка, усреднённый вдоль улицы. Сверка с числом полос и нормой 3,5 м."""
import boot
from common import *;import cv2,time,shapely,collections,sys;T0=time.time()
J=json.load(open('data/big/z18.json'));IM=np.load('data/big/z18.npy',mmap_mode='r');n=2.**18
def pix(x,y):
    lat=LAT0+y/KY;lon=LON0+x/KX;r=np.radians(lat);return((lon+180)/360*n-J['x0'])*256-.5,((1-np.arcsinh(np.tan(r))/np.pi)/2*n-J['y0'])*256-.5
MAIN=('motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street','primary_link','secondary_link','tertiary_link','trunk_link','service')
PR=dict(motorway=15,trunk=15,primary=11,secondary=11,tertiary=8,residential=6,unclassified=6,living_street=5,service=4,primary_link=6,secondary_link=5.5,tertiary_link=5.5,trunk_link=7);U=np.arange(-20,20.01,.25)
R=[e for e in json.load(open('data/big/r.json'))['elements'] if e['type']=='way' and e['tags'].get('highway') in MAIN and len(e.get('geometry',[]))>1 and not e['tags'].get('tunnel')]
def num(s):
    try:return float(str(s).split(';')[0].replace(',','.').split()[0])
    except:return None
def prior(t):
    L=num(t.get('lanes'));k=t['highway'];lw=3.75 if k in('motorway','trunk') else 3.5 if k in('primary','secondary','tertiary') else 3.25
    if L:return L*lw,True
    return PR[k]*(.7 if t.get('oneway')=='yes' and k in('primary','secondary','tertiary') else 1),False
def prof(l,s):
    P=np.array([l.interpolate(a).coords[0] for a in s]);Q=np.array([l.interpolate(min(a+1.5,l.length)).coords[0] for a in s])-np.array([l.interpolate(max(a-1.5,0)).coords[0] for a in s]);Q/=np.hypot(*Q.T)[:,None]+1e-9
    X=P[:,0,None]+U*Q[:,1,None]*1;Y=P[:,1,None]-U*Q[:,0,None];u,v=pix(X,Y);a,b=int(u.min())-2,int(v.min())-2;c,d=int(u.max())+3,int(v.max())+3
    if a<0 or b<0 or c>=IM.shape[1] or d>=IM.shape[0] or (c-a)*(d-b)>2.5e7:return None
    return cv2.remap(np.asarray(IM[b:d,a:c]),(u-a).astype('f4'),(v-b).astype('f4'),cv2.INTER_LINEAR).astype('f4')
def edges(S,w0):
    """кромки по медианному профилю: скачок цвета от асфальта к бордюру, газону, тротуару"""
    m=np.median(S,0);sat=m.max(1)-m.min(1);F=np.c_[m.mean(1),sat*1.5,(2*m[:,1]-m[:,0]-m[:,2])*1.5];F=cv2.GaussianBlur(F.astype('f4'),(1,5),1.)
    q25,q75=np.percentile(S.mean(2),[25,75],0);c0=len(U)//2;out=[]
    for sg in(1,-1):
        f=F[::sg];best=[]
        for k in range(int(max(1.4,w0*.29)/.25),int(min(17.5,w0*.80+1.6)/.25)):
            i=c0+k;a=f[max(c0-2,i-7):i-1].mean(0);b=f[i+1:i+7].mean(0);inn=f[c0:i].std(0).sum()/3;g=np.abs(a-b).sum();best.append((g/(6+inn)-.10*abs(np.log((k*.25)/(w0/2)))*2.,k*.25))
        s=max(best);v=np.array([b[0] for b in best]);out.append((s[1],s[0],s[0]-np.median(v)))
    return out
if __name__=='__main__':
    res={};L_=[]
    for e in R:
        l=LineString(line(e['geometry']));c=l.interpolate(.5,normalized=True)
        if np.hypot(c.x,c.y)>5150 or l.length<14:continue
        t=e['tags'];w0,lk=prior(t);m=min(12,l.length*.18);s=np.arange(m,l.length-m,1.5)
        if len(s)>240:s=np.linspace(m,l.length-m,240)
        if len(s)<8:continue
        S=prof(l,s)
        if S is None:continue
        A=edges(S,w0);h=np.arange(len(s))//5%2==0;B,C=edges(S[h],w0),edges(S[~h],w0);W=A[0][0]+A[1][0];d=abs(B[0][0]+B[1][0]-C[0][0]-C[1][0]);cf=min(A[0][2],A[1][2])
        res[e['id']]=dict(w=W,d=d,cf=cf,w0=w0,lk=lk,r=A[0][0],l=A[1][0],len=l.length,k=t['highway'],n=t.get('name'),L=num(t.get('lanes')),tw=num(t.get('width')),ow=t.get('oneway')=='yes')
    json.dump(res,open('data/big/w_raw.json','w'));V=list(res.values());print(len(V),'участков',round(time.time()-T0),'s')
    g=[v for v in V if v['d']<1.1 and v['cf']>.35 and v['len']>50];print('надёжных',len(g))
    for k in('primary','secondary','tertiary','residential','service'):
        for ow in(True,False):
            q=[v for v in g if v['k']==k and v['ow']==ow]
            if len(q)<6:continue
            a=[v['w'] for v in q];print(k,'одност.' if ow else 'двуст.',len(q),'медиана',np.median(a),'IQR',np.percentile(a,[25,75]),'| м на полосу:',{int(L):(len(z),round(float(np.median(z)/L),2)) for L in(1,2,3,4,5,6) for z in[[v['w'] for v in q if v['L']==L]] if len(z)>4})
    print('против тега width:',[(v['tw'],v['w']) for v in V if v['tw'] and v['k']!='footway'])
