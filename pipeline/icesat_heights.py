"""Поправка высот домов по лазеру ICESat-2: data/all/bld.pkl -> он же. Исходные высоты хранятся в H0, шаг можно повторять.
Дом измерен лазером — берётся замер; остальным добавляется то, чего не хватало похожим домам (крыша, около 2 м).
python icesat_heights.py; с ключом check — только проверка на отложенных домах"""
import boot
import sys,json,pickle,numpy as np,shapely
B=pickle.load(open('data/all/bld.pkl','rb'));H0=np.array(B.setdefault('H0',np.array(B['H'],float)));Q0=np.array(B.setdefault('Q0',np.array(B['Q'])));S0=B.setdefault('S0',list(B['S']))
A=shapely.area(np.array(B['P'],object));cl=np.array(B['cl'],object);n=len(H0);ix={k:i for i,k in enumerate(B['id'])}
src=np.where(Q0==0,0,[1 if s.startswith('OSM этаж') else 2 if s.startswith('OSM') else 3 for s in S0])   # оценка, этажность OSM, высота OSM, замер центра
# группы, где недостача замерена; высоты из тега, замеры выше 8 м, ручные, навесы, гаражи и всё мельче 60 м² не трогаем
g=np.full(n,-1);ok=(A>=60)&(Q0!=3)&~np.isin(cl,['roof','garage','garages','carport'])
for k,q in enumerate(((src==0)&(H0<5),(src==0)&(H0>=5)&(H0<8)&(A>250),(src==0)&(H0>=8)&(H0<12),(src==1)&(H0<5),(src==1)&(H0>=5)&(H0<12),(src==1)&(H0>=12),(src==3)&(H0<8))):g[ok&q]=k
L=[a for a in json.load(open('data/icesat/buildings.json')) if a['id'] in ix];I=np.array([ix[a['id']] for a in L]);h=np.array([a['laser'] for a in L]);N=np.array([a['n'] for a in L]);d=h-H0[I]
def table(tr):return np.array([np.clip(np.median(d[tr][g[I[tr]]==k]),0,4) if (g[I[tr]]==k).sum()>=8 else 0. for k in range(7)]+[0.])
if __name__=='__main__':
    rng=np.random.default_rng(0);R=[]
    for _ in range(20):
        p=rng.permutation(len(I));te,tr=p[:len(p)//5],p[len(p)//5:];a=d[te];b=a-table(tr)[g[I[te]]];R.append([f(x) for x in(a,b) for f in(lambda e:np.median(abs(e)),lambda e:np.mean(abs(e)<=3)*100,lambda e:-np.median(e))])
    print('отложенные дома: |ошибка|, % в 3 м, смещение: было',np.mean(R,0)[:3].round(2),'стало',np.mean(R,0)[3:].round(2))
    t=table(np.arange(len(I)));print('добавка по группам, м',t[:7].round(1),'домов',[int((g==k).sum()) for k in range(7)])
    if 'check' in sys.argv:sys.exit()
    H=H0+t[g];Q=Q0.copy();S=list(S0)
    # прямой замер: оценку заменяет всегда, источник — если расходится не сильнее 8 м (иначе луч мог попасть в подиум или кран)
    use=(Q0[I]!=3)&(A[I]>=60)&((Q0[I]==0)|(abs(h-H[I])<=8))&((abs(h-H[I])<=15)|(N>=2));k=I[use];near=abs(h[use]-H[k])<=3
    H[k]=h[use];Q[k]=np.where((Q0[k]==0)|~near,1,2)
    for i,v in zip(k,h[use]):S[i]=(S0[i]+'; ' if S0[i] else '')+f'лазер: {v:g} м'
    print('измерено лазером и заменено',use.sum(),'не принято',(~use).sum(),[(L[j]['id'],float(H0[I[j]].round(1)),float(h[j])) for j in np.where(~use)[0][:12]])
    print('высота изменилась у',int((abs(H-H0)>.05).sum()),'из',n);B.update(H=H,Q=Q,S=S);pickle.dump(B,open('data/all/bld.pkl','wb'))
