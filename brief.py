"""Карточка дома перед моделированием: только локальные данные, ничего не скачивает и карту не меняет.
  brief.py <id>… [--out папка]     id из OSM (w…, r…) или m…; несколько домов — за один проход
На каждый дом: previews/brief/<id>/card.json (адрес, размеры, этажность, район, клетка, лист, готовые модели, похожие дома) и view.jpg (снимок с контурами).
Поле status: ok | modeled (дом уже закрыт моделью, см. covered_by) | hidden (скрыт в overrides.json) | geometry (MultiPolygon или битый контур) | missing (нет в dataset).
Поле satellite_status: ok | no_sheet (дом вне листов съёмки) | no_photo (лист есть, снимок не скачан).
decision — прошлое решение по дому из districts/<район>/models/<группа>.sources.json: фото для него заново не искать.
candidates — похожие по габаритам жилые дома без модели. Это только кандидаты: одинаковый фасад нужно подтвердить. Порядок работы — .claude/skills/modeling/SKILL.md"""
import sys,os,json,math,time,argparse
from pathlib import Path
from collections import defaultdict
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import district as d,zoneinfo as zi,pano
from shapely.geometry import Polygon
from zone_view import crop
NEAR,DL,DW,FILL=300,1.5,1.,.9   # похожие: не дальше 300 м, длина ±1,5 м, ширина ±1 м, контур заполняет прямоугольник от 90%
KIND='Жилой дом'
read=lambda p:json.loads(Path(p).read_text(encoding='utf8'))
norm=lambda i:i[:13] if i.startswith('m') else i   # как в zoneinfo.buildings
def occupied():
    """id дома → модели, которые его закрывают (и сам id, и also)"""
    R=defaultdict(list)
    for f in [*sorted(Path('web/public/models').glob('*/index.json')),Path('web/public/detail/index.json')]:
        for q in read(f)['items']:
            for k in {q['id'],*q.get('also',[])}:R[k].append(dict(name=q.get('name'),src=q.get('src','landmarks'),index=str(f),h=q.get('h')))
    return R
def decisions():
    """id дома → решение, записанное при прошлой работе с группой"""
    return {k:dict(v,file=str(f)) for f in sorted(Path('districts').glob('*/models/*.sources.json')) for k,v in read(f).get('houses',{}).items()}
def locate(want):
    """первая точка и тип геометрии каждого дома, один проход по dataset"""
    T=[k.encode() for k in want];R={}
    with open(zi.DATA,'rb') as f:
        for l in f:
            if not any(t in l for t in T):continue
            q=json.loads(l);k=norm(q.get('id') or q['properties'].get('id'));g=q['geometry']
            if k in want:C=g['coordinates'] if g['type']=='Polygon' else g['coordinates'][0];R[k]=(*zi.xy(*C[0][0][:2]),g['type'])
            if len(R)==len(want):break
    return R
def measure(rings,p):
    """контур, свойства, длина, ширина и заполнение повёрнутого прямоугольника; None — контур негодный"""
    g=Polygon(rings[0],rings[1:]);r=g.minimum_rotated_rectangle
    if not g.is_valid or r.area<=0:return None
    a,b,c=list(r.exterior.coords)[:3];w,l=sorted([math.dist(a,b),math.dist(b,c)]);return g,p,l,w,g.area/r.area
def card(k,at,busy,cells,out):
    if k not in at:return dict(id=k,status='missing')
    x,y,kind=at[k]
    if kind!='Polygon':return dict(id=k,status='geometry',note=kind,covered_by=busy.get(k,[]))
    pool={i:(C,p) for i,C,p in zi.buildings((x-NEAR-100,y-NEAR-100,x+NEAR+100,y+NEAR+100),120) if i==k or p.get('kind')==KIND}
    if k not in pool:return dict(id=k,status='hidden',covered_by=busy.get(k,[]))
    pool={i:m for i,m in((i,measure(*v)) for i,v in pool.items()) if m}
    if k not in pool:return dict(id=k,status='geometry',note='битый контур',covered_by=busy.get(k,[]))
    g,p,l,w,fill=pool[k];pt=g.representative_point();x,y=pt.x,pt.y;i,j=d.cell(x,y);near=[]
    if k not in busy and p.get('kind')==KIND and p.get('levels') and fill>=FILL:
        for o,(G,q,L,W,F) in pool.items():
            m=pt.distance(G.representative_point())
            if o!=k and o not in busy and q.get('levels')==p['levels'] and F>=FILL and m<=NEAR and abs(L-l)<=DL and abs(W-w)<=DW:near.append(dict(id=o,street=q.get('street'),house=q.get('house'),m=round(m),size=[round(L,1),round(W,1)]))
    sheet=next((s for s,v in zi.SHEETS.items() if zi.overlap(v['rect'],(i,j,1,1))),None)
    R=dict(id=k,status='modeled' if k in busy else 'ok',properties=p,district=d.owner(cells,i,j),cell=[i,j],sheet=sheet,xy=[round(x,2),round(y,2)],lonlat=[round(v,6) for v in zi.lonlat(x,y)],panorama=pano.url(x,y),
        size=[round(l,1),round(w,1)],fill=round(fill,2),covered_by=busy.get(k,[]),candidates=sorted(near,key=lambda q:(q['m'],q['id'])),satellite=None,satellite_status='no_photo' if sheet else 'no_sheet')
    s=Path('data/zones')/(sheet or '')/'sat.json'
    if sheet and s.is_file():
        q=read(s)
        if (s.parent/(q['date']+'.jpg')).is_file():crop(sheet,x,y,max(85,round(l)),str(out/'view.jpg'));R.update(satellite=dict(file='view.jpg',release=q['date'],version=q['version']),satellite_status='ok')
    return R
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('ids',nargs='+');a.add_argument('--out',type=Path,default=Path('previews/brief'));a=a.parse_args()
    t=time.monotonic();ids=[*dict.fromkeys(map(norm,a.ids))];at=locate(set(ids));busy=dict(occupied());done=decisions();cells=d.cellmap();bad=0
    for k in ids:
        o=a.out/k;o.mkdir(parents=True,exist_ok=True);(o/'view.jpg').unlink(missing_ok=True);R=card(k,at,busy,cells,o);bad+=R['status'] in('missing','geometry','hidden');R['decision']=done.get(k)
        for q in R.get('candidates',[]):
            if q['id'] in done:q['decision']=done[q['id']].get('status')
        (o/'card.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        p=R.get('properties',{});print(k,R['status'],p.get('street') or '',p.get('house') or '',f"{p.get('levels') or '?'} эт. {R['size'][0]}×{R['size'][1]} м, район {R['district']}, клетка {R['cell'][0]}_{R['cell'][1]}, снимок {R['satellite_status']}, похожих {len(R['candidates'])}" if p else '')
        for q in R.get('covered_by',[]):print('   уже есть модель:',q['name'],q['src'],q['h'],'м, в базе',p.get('height'),'м')
        if k in done:print('   решение уже есть:',done[k].get('status'),done[k]['file'])
    print(f'{time.monotonic()-t:.2f} с → {a.out}');return bool(bad)
if __name__=='__main__':sys.exit(main())
