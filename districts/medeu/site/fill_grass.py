"""Луга открытых склонов Кок-Тобе: OSM их не знает, и карта красит склоны сухой землёй, а на снимке Esri там трава. Берёт зелёное без крон, убирает грунт и мелочь.
Запуск из корня: .venv/bin/python districts/medeu/site/fill_grass.py → kok-tobe-hill.grass.json (его читает site/kok-tobe-hill.py)."""
import sys,json,math;sys.path[:0]=['pipeline','.']
import numpy as np,cv2
from shapely.geometry import Polygon
import zone_sat as S;from zoneinfo import Zone
z=Zone('kok-tobe-hill');g,path=S.photo(z);I=cv2.imread(path);N=g.get('z',19)
BOX=(6330,2830,6960,4050);px=lambda x,y:np.array([(S.tile(x,y)[0]-g['x0'])*256,(S.tile(x,y)[1]-g['y0'])*256])
a,b=px(BOX[0],BOX[3]),px(BOX[2],BOX[1]);x0,y0=np.floor(a).astype(int);x1,y1=np.ceil(b).astype(int);I=I[y0:y1,x0:x1].astype(np.float32)
W=700;k=W/I.shape[1];I=cv2.resize(I,(W,round(I.shape[0]*k)),interpolation=cv2.INTER_AREA);m=(BOX[2]-BOX[0])/W
B,G,R=cv2.split(cv2.GaussianBlur(I,(0,0),1.6/m));v=(2*G-R-B)/(B+G+R+1)
ok=((v>.035)&(G>=R*.97)).astype(np.uint8);r=round(3/m);E=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1));ok=cv2.morphologyEx(cv2.morphologyEx(ok,cv2.MORPH_CLOSE,E),cv2.MORPH_OPEN,E)
H=ok.shape[0];xy=lambda c:[(BOX[0]+(u+.5)*m,BOX[3]-(w+.5)*(BOX[3]-BOX[1])/H) for u,w in c.reshape(-1,2)]
C,T=cv2.findContours(ok,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);out=[]
for i,c in enumerate(C):
    if T[0][i][3]>=0 or len(c)<8:continue
    h=[];j=T[0][i][2]
    while j>=0:
        if len(C[j])>7 and Polygon(xy(C[j])).area>40:h.append(xy(C[j]))
        j=T[0][j][0]
    p=Polygon(xy(c),h).buffer(0).simplify(1.2)
    for p in getattr(p,'geoms',[p]):
        if p.area>200:out.append([[[round(u,1),round(w,1)] for u,w in q.coords] for q in[p.exterior,*p.interiors]])
json.dump(out,open(z.code+'/kok-tobe-hill.grass.json','w'),separators=(',',':'));print('лугов',len(out),'га',round(sum(Polygon(q[0],q[1:]).area for q in out)/1e4,1),'из',round((BOX[2]-BOX[0])*(BOX[3]-BOX[1])/1e4,1))
if len(sys.argv)>1:cv2.imwrite(sys.argv[1],np.hstack([I.astype(np.uint8),cv2.merge([ok*90,ok*200,ok*90])]))
