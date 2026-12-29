"""Дожимает готовые данные тем же форматом gzip, без потерь. Запускать последним, перед сборкой HTML"""
import boot
import gzip,os,sys,time;from multiprocessing import Pool
def f(p):
    import zopfli.gzip as z
    raw=gzip.open(p).read();a=os.path.getsize(p);b=z.compress(raw,numiterations=2)
    if len(b)<a and gzip.decompress(b)==raw:open(p,'wb').write(b)
    return p,a,len(b)
if __name__=='__main__':
    t=time.time()
    with Pool(3) as q:print(q.map(f,['web/public/map.gzbin','web/public/db.gzbin','web/public/land.gzbin'],1),round(time.time()-t),'с')
