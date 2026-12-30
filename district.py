"""Районы города. Порядок работы — в CLAUDE.md.
  district.py list                       районы: клетки, модели, места, исключения
  district.py setup                      подключить data, dataset, .venv и node_modules в отдельной рабочей копии git
  district.py models [район[/имя]]…      точные модели из districts/<район>/models/; без имён — все районы разом
  district.py find <район|лист> [слово]  дома с именами: id, высота, середина, клетка
  district.py cells [лист…]              разложить землю листов по клеткам карты (web/public/cells)
  district.py series                     серийные пятиэтажки города: этажи, форма крыши по снимку, сторона двора; потом cells
  district.py looks [лист]…              цвета крыш и стен для слоя «Цвета» (looks.py); запускать без имён: весь город, 30 с. С именами файл останется только с ними
  district.py check                      листы не пересекаются, файлы на месте
Листы съёмки (districts/sheets.json) — технические прямоугольники, по которым качаются снимки и считается земля:
  district.py sat <лист> [дата]          летний снимок (4–5 мин)
  district.py season <лист>…             весенний и осенний кадры (10–20 с на лист)
  district.py trees <лист>               кроны и породы (нужны sat и season)
  district.py view <лист> x y полуразмер файл.jpg [trees]
  district.py roads                      оси, ширины и разметка дорог всего города, эстакады и тоннели (минута); потом ground и cells
  district.py ground [лист…] [--force]   земля, дороги, дома, деревья; без имён весь город, неизменившиеся листы пропускаются; потом cells
  district.py at x y                     в каком листе, клетке и районе лежит точка"""
import sys,os,json,glob,subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.abspath('pipeline'))
def setup():
    main=subprocess.run(['git','worktree','list','--porcelain'],capture_output=True,text=True,check=True).stdout.split('\n')[0].split(' ',1)[1]
    if os.path.samefile(main,'.'):return print('это основная копия, подключать нечего')
    for p in('data','dataset','.venv','web/node_modules'):
        if os.path.lexists(p):continue
        os.symlink(os.path.join(main,p),p);print('подключено',p)
import zoneinfo as zi
D=zi.districts();OUT='web/public/models/'
cellmap=lambda:json.load(open('web/src/cells.json'))
def cell(x,y):
    from math import floor
    return floor((x-zi.GX)/zi.CELL),floor((y-zi.GY)/zi.CELL)
def owner(M,i,j):
    r=M['rows'][j-M['j']] if 0<=j-M['j']<len(M['rows']) else '';k=i-M['i'];return M['districts'][int(r[k])] if 0<=k<len(r) and r[k]!='.' else None
def near(M,i,j,k=8):   # горные станции стоят за краем подробных клеток: допустимо до 2,8 км от него
    return any(owner(M,a,b) for a in range(i-k,i+k+1) for b in range(j-k,j+k+1))
items=lambda d:json.load(open(OUT+d+'/index.json'))['items'] if os.path.exists(OUT+d+'/index.json') else []
def ls():
    M=cellmap();n=''.join(M['rows'])
    for k,d in enumerate(D):
        q=json.load(open(f'districts/{d}/district.json'));print(f"{d:11}{q['title']:22}клеток {n.count(str(M['districts'].index(d))):4}  моделей {len(items(d)):4}  мест {len(q['places']):3}  исключения:",', '.join(os.path.basename(p)[:-3] for p in sorted(glob.glob(f'districts/{d}/site/*.py')) if os.path.basename(p)[:-3] in zi.SHEETS) or 'нет')
def colorless(seen):
    """модели без своего дома, у которых есть поверхности «сам» или ACCENT, а цвет не задан: в «Фотореализме» они белые"""
    import gzip,struct,looks,numpy as np
    house=set(looks.houses()[0]);known=looks.objects();raw=gzip.open(looks.OUT).read();packed=json.loads(raw[4:4+struct.unpack_from('<I',raw)[0]]).get('objects',{});o=[]
    for i,d in seen.items():
        p=f'{OUT}{d}/{i}.gzbin'
        if i in house or i in known and i in packed or not os.path.exists(p):continue
        b=gzip.open(p).read();k,n=struct.unpack_from('<fI',b)
        if k>0 or np.isin(np.frombuffer(b,np.uint8,n,12+n*9),(0,5)).any():o.append(i)
    return o
def check():
    S=zi.SHEETS;I=sorted(S);bad=[f'листы пересекаются: {a}, {b}' for k,a in enumerate(I) for b in I[k+1:] if zi.overlap(S[a]['rect'],S[b]['rect'])];M=cellmap()
    for s in S.values():
        c,r,w,h=s['rect'];bad+=[f'нет клетки {i}_{j}' for i in range(c,c+w) for j in range(r,r+h) if not os.path.exists(f'web/public/cells/{i}_{j}.gzbin') or not owner(M,i,j)]
    seen={}
    for d in D:
        L=items(d);src={os.path.basename(p)[:-3] for p in glob.glob(f'districts/{d}/models/*.py')};has={l['id'] for l in L}
        for l in L:
            if l['id'] in seen:bad.append(f"модель {l['id']} есть в районах {seen[l['id']]} и {d}")
            seen[l['id']]=d
            if not os.path.exists(f"{OUT}{d}/{l['id']}.gzbin"):bad.append(f"нет файла модели {d}/{l['id']}")
            if l['src'] not in src:bad.append(f"модель {l['id']} без исходника {d}/models/{l['src']}.py")
        bad+=[f'место без модели: {d}/{i}' for i in json.load(open(f'districts/{d}/district.json'))['places'] if i not in has]
    bad+=[f'модель {i} без цвета: добавьте строку в districts/{seen[i]}/objects.json и запустите looks.py' for i in colorless(seen)]
    for b in bad:print(b)
    print('районов',len(D),'листов',len(S),'моделей',len(seen),'—',f'ошибок {len(bad)}' if bad else 'всё в порядке');return bool(bad)
def models(want):
    """исходники собираются параллельно; район без имени исходника пересобирается целиком и лишние файлы убираются"""
    import meshkit,concurrent.futures as cf
    M=cellmap();job={}
    for q in want or D:
        d,_,one=q.partition('/');F=sorted(glob.glob(f'districts/{d}/models/{one or "*"}.py'))
        if d not in D:sys.exit(f'нет района {d}, есть: '+', '.join(D))
        if one and not F:sys.exit(f'нет districts/{d}/models/{one}.py')
        job.setdefault(d,{})[one]=F
    L=[f for q in job.values() for F in q.values() for f in F];L=sorted(set(L),key=lambda f:-os.path.getsize(f))
    with cf.ProcessPoolExecutor(6) as ex:R=dict(zip(L,ex.map(meshkit.build,L)))
    for d,q in job.items():
        o=OUT+d;os.makedirs(o,exist_ok=True);full='' in q;src={os.path.basename(f)[:-3]:R[f] for F in q.values() for f in F};meshkit.RES.clear()
        for s in sorted(src):
            for r in src[s]:
                if not near(M,*cell(r[2],r[3])):sys.exit(f'{d}/{s}: модель «{r[1]}» вне карты')
                r[5]['src']=s;meshkit.RES.append(r)
        ids=[r[0] for r in meshkit.RES];old=[] if full else [l for l in items(d) if l['src'] not in src or l['id'] in ids]
        twice={i for i in ids if ids.count(i)>1}|{l['id'] for e in D for l in(items(e) if e!=d else old) if l['id'] in ids and (e!=d or l['src'] not in src)}
        if twice:sys.exit(f'одна модель описана дважды: {twice}')
        if not full:json.dump({'items':old},open(o+'/index.json','w'),ensure_ascii=False)
        meshkit.write(o,'index.json',full);keep={l['id'] for l in items(d)}
        for f in glob.glob(o+'/*.gzbin'):
            if os.path.basename(f)[:-6] not in keep:os.remove(f)
        for s in sorted(src):print(f'{d}/{s}:',*[f'{r[1]} {len(r[4])//3} треуг. {r[4][:,2].max():.1f} м;' for r in src[s]] if want else [len(src[s]),'моделей'])
    meshkit.far_copies()
def find(id,w=''):
    from shapely.geometry import Polygon
    M=cellmap() if id in D else None
    if id not in D and id not in zi.SHEETS:sys.exit('нет такого района или листа')
    for i,C,p in zi.buildings((-1e6,-1e6,1e6,1e6) if M else zi.Zone(id).box):
        n=(p.get('name') or '')
        if (w.lower() in n.lower() or w==i) and (n or w):
            c=Polygon(C[0]).representative_point();k=cell(c.x,c.y)
            if not M or owner(M,*k)==id:print(i,f'({c.x:.0f}, {c.y:.0f})',p.get('height'),'м',p.get('kind'),'| клетка %d_%d |'%k,n)
def at(x,y):
    i,j=cell(x,y);S=[s for s,v in zi.SHEETS.items() if v['rect'][0]<=i<v['rect'][0]+v['rect'][2] and v['rect'][1]<=j<v['rect'][1]+v['rect'][3]];print('лист',*S or ['—'],f'клетка {i}_{j}','район',owner(cellmap(),i,j) or '—')
if __name__=='__main__':   # процессы сборки загружают этот файл как модуль
    A=sys.argv[1:];cmd=A[0] if A else 'help'
    if cmd=='list':ls()
    elif cmd=='setup':setup()
    elif cmd=='check':sys.exit(check())
    elif cmd=='models':models(A[1:])
    elif cmd=='find':find(*A[1:3])
    elif cmd=='at':at(*map(float,A[1:3]))
    elif cmd=='series':import series;series.main()
    elif cmd=='looks':import looks;looks.main(A[1:] or list(zi.SHEETS))
    elif cmd=='roads':import roads;roads.main()
    elif cmd=='cells':import cells;cells.main(A[1:])
    elif cmd=='ground':import zone_build;sys.exit(zone_build.main(A[1:]))
    elif cmd in('sat','season','trees','view'):sys.exit(subprocess.run([sys.executable,f'pipeline/zone_{cmd}.py',*A[1:]]).returncode)
    else:sys.exit(__doc__)
