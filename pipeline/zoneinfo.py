"""Общая сетка города, районы и листы съёмки.
Район — папка districts/<id>/: модели, исключения генератора, места и ракурсы. Лист — технический прямоугольник из districts/sheets.json,
по которому скачаны снимки (data/zones/<лист>/) и считается земля; границ районов листы не знают. Карта получает клетки 352 м, см. cells.py."""
import boot
import json,math,os,glob
CELL,GX,GY=352,1506,476            # шаг и начало общей сетки; те же числа в web/src/zones.js
LON0,LAT0=76.892,43.2016;KX,KY=111320*math.cos(math.radians(LAT0)),111100
xy=lambda lon,lat:((lon-LON0)*KX,(lat-LAT0)*KY)
lonlat=lambda x,y:(LON0+x/KX,LAT0+y/KY)
bounds=lambda r:(GX+r[0]*CELL,GY+r[1]*CELL,GX+(r[0]+r[2])*CELL,GY+(r[1]+r[3])*CELL)
overlap=lambda a,b:a[0]<b[0]+b[2] and b[0]<a[0]+a[2] and a[1]<b[1]+b[3] and b[1]<a[1]+a[3]
with open('districts/sheets.json') as f:SHEETS=json.load(f)
class Zone:   # лист съёмки
    def __init__(s,id):
        if id not in SHEETS:raise SystemExit(f'нет листа {id}: см. districts/sheets.json')
        s.id=id;s.data=f'data/zones/{id}';s.meta=SHEETS[id];s.rect=s.meta['rect'];s.box=s.x0,s.y0,s.x1,s.y1=bounds(s.rect);s.center=(s.x0+s.x1)/2,(s.y0+s.y1)/2
        p=glob.glob(f'districts/*/site/{id}.py');s.exc=p[0] if p else None;s.code=os.path.dirname(p[0]) if p else 'districts';os.makedirs(s.data,exist_ok=True)
    def site(s):
        """districts/<район>/site/<лист>.py — исключения этого места; файла может не быть"""
        import runpy
        return runpy.run_path(s.exc) if s.exc else {}
def every():return sorted(SHEETS)
def districts():return sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob('districts/*/district.json'))
DATA,INDEX='dataset/buildings.geojsonl','data/all/buildings_index.npy'
def lines(box,margin):
    """строки dataset, у которых первая точка дома в пределах box±margin. Указатель (x, y, начало, длина) обновляется сам, поэтому весь файл читается один раз"""
    import numpy as np
    if not os.path.exists(INDEX) or os.path.getmtime(INDEX)<os.path.getmtime(DATA):
        R=[];o=0
        with open(DATA,'rb') as f:
            for l in f:
                g=json.loads(l)['geometry'];C=g['coordinates'] if g['type']=='Polygon' else g['coordinates'][0];R.append((*xy(*C[0][0][:2]),o,len(l)));o+=len(l)
        q=f'{INDEX}.{os.getpid()}.npy';np.save(q,np.array(R));os.replace(q,INDEX)
    q=np.load(INDEX);x0,y0,x1,y1=box;q=q[(q[:,0]>x0-margin)&(q[:,0]<x1+margin)&(q[:,1]>y0-margin)&(q[:,1]<y1+margin)]
    with open(DATA,'rb') as f:
        for _,_,o,n in q:f.seek(int(o));yield f.read(int(n))
def buildings(box,margin=0):
    """дома из dataset у рамки box±margin: (id карты, кольца в метрах, свойства). Ручные высоты и скрытые дома — из overrides.json"""
    with open('web/public/overrides.json') as f:fix=json.load(f)['buildings']
    for l in lines(box,margin):
        q=json.loads(l);g=q['geometry'];C=g['coordinates'] if g['type']=='Polygon' else g['coordinates'][0]
        i=q.get('id') or q['properties'].get('id');i=i[:13] if i.startswith('m') else i;m=fix.get(i,{})   # build_all.py хранит 48 бит
        if m.get('hidden'):continue
        if m.get('height') is not None:q['properties'].update(height=m['height'],levels=m.get('props',{}).get('levels'))
        yield i,[[xy(*p[:2]) for p in r] for r in C],q['properties']
