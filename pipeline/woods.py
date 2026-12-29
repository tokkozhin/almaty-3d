"""Деревья карты: web/public/trees/<a>_<b>.gzbin, по 8×8 клеток в файле. Одни и те же деревья рисуются на любом расстоянии (web/src/forest.js).
В клетках города — кроны, найденные по снимкам (zone_trees.py), за их пределами — деревья из OSM (data/all/trees.npy, пишет build_all.py), их одних обновляет `python woods.py`.
Файл: длина заголовка u32, JSON {cells:[[i,j,сколько деревьев],…]}, затем потоки по всем клеткам подряд: число деревьев на каждую породу и кусок 44 м
(9×64 чисел u16, сначала младшие байты, потом старшие), x и y внутри куска (шаг 44/256 м), высота (0,1 м), радиус кроны (0,025 м).
Внутри породы и куска деревья идут от высоких к низким."""
import boot
import numpy as np,gzip,zlib,json,os,glob,struct
import concurrent.futures as cf
from zoneinfo import CELL,GX,GY
OUT='web/public/trees';SIDE=8;P=8;PATCH=CELL/P;KINDS=9;OTHER=4   # OTHER — порода деревьев OSM: округлое лиственное
def pack(cells):   # {(i,j): массив [x, y, высота, радиус, порода]}
    head=[];cnt=[];S=[[],[],[],[]]
    for (i,j),t in sorted(cells.items()):
        x,y=t[:,0]-GX-i*CELL,t[:,1]-GY-j*CELL;e=CELL-1e-6;x=np.clip(x,0,e);y=np.clip(y,0,e);p=(y//PATCH*P+x//PATCH).astype(int);k=t[:,4].astype(int)
        o=np.lexsort((-t[:,2],p,k));cnt.append(np.bincount(k*P*P+p,minlength=KINDS*P*P));head.append([i,j,len(t)])
        for s,v in zip(S,((x%PATCH)/PATCH*256,(y%PATCH)/PATCH*256,np.round(t[:,2]*10),np.round(t[:,3]*40))):s.append(np.clip(v[o],0,255).astype(np.uint8))
    c=np.concatenate(cnt).astype('<u2');h=json.dumps({'cells':head},separators=(',',':')).encode()
    return struct.pack('<I',len(h))+h+(c&255).astype('u1').tobytes()+(c>>8).astype('u1').tobytes()+b''.join(np.concatenate(s).tobytes() for s in S)
def unpack(raw):
    n=struct.unpack('<I',raw[:4])[0];H=json.loads(raw[4:4+n])['cells'];o=4+n;m=len(H)*KINDS*P*P;a=np.frombuffer(raw,np.uint8)
    c=(a[o:o+m].astype(int)|a[o+m:o+2*m].astype(int)<<8).reshape(len(H),-1);o+=2*m;N=sum(q[2] for q in H);X,Y,Z,R=(a[o+i*N:o+(i+1)*N].astype(float) for i in range(4));out={};s=0
    for (i,j,q),k in zip(H,c):
        g=np.repeat(np.arange(KINDS*P*P),k);p=g%(P*P);w=slice(s,s+q);s+=q
        out[i,j]=np.c_[GX+i*CELL+(p%P+(X[w]+.5)/256)*PATCH,GY+j*CELL+(p//P+(Y[w]+.5)/256)*PATCH,Z[w]/10,R[w]/40,g//(P*P)]
    return out
def one(q):
    p,cells,partial=q
    if partial and os.path.exists(p):cells={**unpack(gzip.open(p).read()),**cells}
    b=pack({k:t for k,t in cells.items() if len(t)})
    if os.path.exists(p):
        with open(p,'rb') as f:q=f.read()
        try:
            if gzip.decompress(q)==b:return 0
        except(OSError,EOFError,zlib.error):pass
    with open(p,'wb') as f:f.write(gzip.compress(b,9,mtime=0))
    return 1
def alpine(T):
    """высоко в горах лиственных нет: выше 1950–2150 м всё, что снимок принял за них, — ель"""
    from terrain import Land
    L=Land()
    for k,t in T.items():
        if len(t)==0 or L.H(GX+(k[0]+.5)*CELL,GY+(k[1]+.5)*CELL).item()+L.Z0<1700:continue
        z=L.H(t[:,0],t[:,1])+L.Z0;m=(t[:,4]!=0)&(z>1950+200*(np.abs(np.sin(t[:,0]*7.13+t[:,1]*3.77)*9871.3)%1))
        t[m,4]=0;t[m,3]=np.minimum(t[m,3],t[m,2]*.24+.6)
    return T
def wild(city):
    """деревья OSM вне клеток города → {(i,j): массив}. В горах порода и предел леса — по высоте: ель Шренка примерно с 1700 до 2850 м, ниже лиственные. Трассы и просеки канаток пусты"""
    import shapely;from shapely.geometry import LineString;from terrain import Land
    a=np.load('data/all/trees.npy').astype(float);L=Land();z=L.H(a[:,0],a[:,1])+L.Z0;r=np.abs(np.sin(a[:,0]*12.9898+a[:,1]*78.233)*43758.5453)%1
    fir=r<np.clip((z-1550)/350,0,1);r2=(r*97.31)%1;a=np.c_[a[:,:3],a[:,2]*.36,np.where(fir,0,OTHER)];a[fir,2]=7+11*r2[fir];a[fir,3]=a[fir,2]*(.15+.05*r2[fir]);low=np.clip((2950-z)/350,.35,1);a[fir,2]*=low[fir]
    gone=r2>np.clip((2960-z)/220,0,1);clear=[]
    for f in glob.glob('districts/*/pistes.json'):clear+=[LineString(q['pts']).buffer(q['w']/2+2) for q in json.load(open(f))['runs']]
    for f in glob.glob('districts/*/district.json'):clear+=[LineString([q['a'][:2],q['b'][:2]]).buffer(q.get('gauge',2.8)+3.5) for q in json.load(open(f)).get('ropeways',[])]
    if clear:gone|=shapely.contains_xy(shapely.union_all(clear),a[:,0],a[:,1])
    a=a[~gone];i=np.floor((a[:,0]-GX)/CELL).astype(int);j=np.floor((a[:,1]-GY)/CELL).astype(int);o=np.lexsort((j,i));at,s=np.unique(np.c_[i,j][o],axis=0,return_index=True)
    return {k:q for k,q in zip(map(tuple,at.tolist()),np.split(a[o],s[1:])) if k not in city}
def save(trees,city,partial):
    """trees — деревья пересобранных клеток, city — все клетки города. partial — остальные клетки взять из готовых файлов"""
    os.makedirs(OUT,exist_ok=True);T={k:np.array(t,float).reshape(-1,5) for k,t in trees.items()}
    if os.path.exists('data/all/trees.npy') and not partial:
        T.update(wild(city))
    alpine(T);F={}
    for (i,j),t in T.items():F.setdefault((i//SIDE,j//SIDE),{})[i,j]=t
    with cf.ProcessPoolExecutor(6) as ex:n=sum(ex.map(one,[(f'{OUT}/{a}_{b}.gzbin',c,partial) for (a,b),c in F.items()]))
    if not partial:
        for p in glob.glob(OUT+'/*.gzbin'):
            if tuple(map(int,os.path.basename(p)[:-6].split('_'))) not in F:os.remove(p)
    L=sorted(tuple(map(int,os.path.basename(p)[:-6].split('_'))) for p in glob.glob(OUT+'/*.gzbin'))
    with open('web/src/woods.json','w') as f:f.write(json.dumps(L,separators=(',',':'))+'\n')
    print('деревьев',sum(map(len,T.values())),'файлов',len(F),'изменилось',n)
if __name__=='__main__':   # только деревья за пределами клеток: после смены pistes.json, канаток или высотных поясов
    import cells;keep=cells.index();T=wild(keep)
    for p in glob.glob(OUT+'/*.gzbin'):
        if int(os.path.basename(p)[:-6].split('_')[1])<0:T.update({k:t for k,t in unpack(gzip.open(p).read()).items() if k in keep})   # породы в горных клетках
    save(T,keep,True)
