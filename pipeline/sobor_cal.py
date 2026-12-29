"""Вознесенский собор: положение камер и высоты ярусов по четырём фотографиям (план — из OSM). Итог: data/photos/sobor/cams.json"""
import boot
import json,numpy as np;from scipy.optimize import least_squares
C=np.array([4968.6,6353.3]);D=dict(NW=(4958.6,6362.4),SW=(4960.,6342.6),SE=(4978.8,6344.2),NE=(4977.1,6364.),T=(4947.4,6351.4))
ax=C-np.array(D['T']);TX=-np.hypot(*ax);ax=ax/np.hypot(*ax);ay=np.array([-ax[1],ax[0]]);L={k:(float((np.array(v)-C)@ax),float((np.array(v)-C)@ay)) for k,v in D.items()};L['M']=(0.,0.)
S={ # фото: [(точка плана, уровень, u, v)]
41:[('T','ct',653,95),('T','ball',651,200),('T','onb',651,395),('NW','dc',367,647),('SW','dc',910,640),('NW','dt',367,868),('SW','dt',910,865),((-37.4,7.7),'0',383,1555),((-37.4,-7.7),'0',960,1550),((-38,8.3),'pe',362,1298),((-38,-8.3),'pe',985,1292),((-30.1,8.2),'ne',380,1090),((-30.1,-8.2),'ne',940,1085),(('tw',-1,1),'tc',524,755),(('tw',-1,-1),'tc',794,755)],
43:[('T','ct',642,68),('T','ball',641,168),('T','onb',641,357),('NW','dc',419,500),('SW','dc',858,497),('NW','dt',420,703),('SW','dt',857,700),('NE','dc',470,553),('SE','dc',812,550),((-38,8.3),'pe',365,1345),((-38,-8.3),'pe',908,1342),((-30.1,8.2),'ne',405,1065),((-30.1,-8.2),'ne',873,1055),(('tw',-1,1),'tc',532,715),(('tw',-1,-1),'tc',752,715),((-37.4,7.7),'0',398,1560),((-37.4,-7.7),'0',876,1555)],
42:[('T','ct',390,68),('T','ball',391,122),('T','onb',393,228),('M','mc',728,157),('M','mb',727,265),('M','mt',728,300),('SW','dc',569,258),('SE','dc',916,258),('SW','dt',569,418),('SE','dt',914,418),('NW','dc',587,293),('NE','dc',839,295),((-14.9,-14.6),'be',488,645),((14.,-14.6),'be',1010,640),((-14.4,-14.1),'0',500,872),(('tw',1,-1),'tc',452,428),(('tw',-1,-1),'tc',330,428)],
14:[('T','ct',397,40),('T','ball',397,98),('T','onb',392,210),('M','mc',795,127),('M','mb',797,243),('M','mt',798,290),('SW','dc',594,200),('SE','dc',1008,187),('SW','dt',594,375),('SE','dt',1016,365),('NW','dc',630,322),('NE','dc',955,322),((-14.9,-14.6),'be',483,635),((-14.4,-14.1),'0',488,940)]}
SZ={41:(1280,1639),43:(1280,1709),42:(1280,959),14:(1280,1011)};LV=['ct','ball','onb','dc','dt','pe','ne','tc','mc','mb','mt','be'];Z0=[45,42,36,30,23,6.5,13,24,38,34,32,13]
def proj(c,P):
    x,y,z,yaw,pit,rol,f,cx,cy=c;f*=1000;q=np.asarray(P,float)-[x,y,z];F=np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]);R=np.array([np.sin(yaw),-np.cos(yaw),0]);U=np.cross(R,F);R,U=R*np.cos(rol)+U*np.sin(rol),U*np.cos(rol)-R*np.sin(rol);w=q@F;return np.c_[cx*100+f*(q@R)/w,cy*100-f*(q@U)/w]
K=list(S)
def pts(k,h,tw):
    o=[]
    for p,l,u,v in S[k]:
        xy=L[p] if isinstance(p,str) else (TX+p[1]*tw,p[2]*tw) if p[0]=='tw' else p;o.append((*xy,0 if l=='0' else h[LV.index(l)]))
    return np.array(o)
def res(X):
    h=X[:len(LV)];tw=X[len(LV)];r=[(h[1]-43.3)*12]   # опубликовано 41,4 м до подкрестного шара, пол выше земли на 1,5 м
    for i,k in enumerate(K):
        c=X[len(LV)+1+9*i:][:9];r+=list((proj(c,pts(k,h,tw))-np.array([q[2:] for q in S[k]])).ravel());r+=[(c[7]*100-SZ[k][0]/2)/40,(c[8]*100-SZ[k][1]/2)/(400 if k==41 else 40),c[5]*300]
    return np.array(r)
if __name__=='__main__':
    c0={41:(-114,0,2,0,.1,0,2.8,6.4,8.2),43:(-90,0,25,0,-.1,0,1.4,6.4,8.5),42:(0,-70,24,1.57,-.1,0,1.0,6.4,4.8),14:(5,-75,2,1.6,.15,0,1.2,6.4,5.)}
    X=np.r_[Z0,4.,np.concatenate([c0[k] for k in K])];s=least_squares(res,X,loss='soft_l1',f_scale=4,x_scale='jac',max_nfev=600);X=s.x;h=dict(zip(LV,X.round(2)))
    print({k:float(round(v,2)) for k,v in h.items()});print('план',{k:np.round(v,1).tolist() for k,v in L.items()},'TX',round(TX,1));print('высоты',h,'полуширина карниза башни',X[len(LV)].round(2))
    cams={}
    for i,k in enumerate(K):
        c=X[len(LV)+1+9*i:][:9];e=np.hypot(*(proj(c,pts(k,X[:len(LV)],X[len(LV)]))-np.array([q[2:] for q in S[k]])).T);cams[k]=c.tolist();print(k,'ошибка px медиана',np.median(e).round(1),'макс',e.max().round(1),S[k][int(e.argmax())][:2],'камера',c.round(2))
    json.dump(dict(cams=cams,h={k:float(v) for k,v in h.items()},size=SZ),open('data/photos/sobor/cams.json','w'))
