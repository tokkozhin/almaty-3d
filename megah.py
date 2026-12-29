from bheights import *;from level import gl
K=1.25;o0=px(*loc(43.2038,76.8898));sc=1752/1736
def X(u,v):return ((int(o0[0])+u*sc-c0_[0])*mpp,-(int(o0[1])+v*sc-c0_[1])*mpp)
P=dict(vault=(560,560,820,735),vault_end=(410,580,540,700),N1=(630,145,938,300),N2=(630,308,1095,480),N3=(945,145,1095,300),cin_blue=(630,15,935,98),cin_red=(957,0,1107,132),S1=(443,812,598,1085),S2=(600,745,812,930),S3=(600,938,812,1078),S4=(930,745,1040,1005),S5=(1044,745,1133,950),Sx=(822,745,928,1088),
 M2south=(655,1650,1225,1985),M2west=(640,1100,712,1580),M2east=(1100,1100,1200,1640),M2ter=(726,1190,790,1630),M2north=(762,1122,1043,1180),skyHalf=(800,1740,1080,1850),skyN=(800,1185,1060,1262),centr=(890,1282,970,1600),skW=(797,1285,838,1500),skE=(1018,1285,1060,1500),pav=(1457,1025,1575,1190),pavL=(1387,1040,1450,1245))
r=cams[0];out={}
for n,(a,b,c,d) in P.items():
    p=Polygon([X(a,b),X(c,b),X(c,d),X(a,d)]);A,E,N=pts(p);x=p.centroid.x;cs=[q for q in cams if q['seam'][0]<x<q['seam'][1] and q['d'] not in(['2018-03-28','2019-12-12'] if n[:3]=='cin' else [])]
    if n[0]=='S' and n!='Sx':cs=[q for q in cs if q['d']>='2026-04' ]+[cams[0]] if 0 else [q for q in cs if q['d']!='2026-09-24']+[cams[0]]
    H=np.arange(-6,35,.25).astype('f4');t,e=score(A,E,N,H,-(r['L'][0]*H+r['O'][0]).astype('f4'),-(r['L'][1]*H+r['O'][1]).astype('f4'),cs);s=t+5*e;k=s.argmax();hm=H[k];xy=p.centroid.x-r['L'][0]*hm-r['O'][0],p.centroid.y-r['L'][1]*hm-r['O'][1]
    out[n]=round(float(K*(hm-gl(*xy))),1);o=s[abs(H-hm)>3].max();print(n,out[n],'уверенность',round(float((s[k]-o)/s.std()),1))
json.dump(out,open('data/megah.json','w'))
