#!/bin/zsh
# Пересборка всей карты из скачанных данных, около 4 минут, из них 2,5 — сжатие.
# Исходники (один раз): data/all/kz.osm.pbf (Geofabrik) -> pipeline/fetch/all/: extract.py (~6 мин), adm.py (границы города и районов), ov.py (Overture), fab_get.py (рельеф FABDEM)
# Замеры центра 5 км уже лежат в data/big: ширина дорог w.json (widths.py, widths2.py), высоты h.json (mheights.py, fuse.py)
set -eo pipefail
export PYTHONPATH=pipeline
cd "$(dirname "$0")"
.venv/bin/python pipeline/terrain.py | tail -2
[ -f data/all/s2.npz ] || .venv/bin/python pipeline/sentinel_get.py | tail -1   # снимок Sentinel-2, один раз, 140 МБ
.venv/bin/python pipeline/relief.py   # подробная земля режима «Фотореализм»
node web/metro.build.mjs | head -1   # глубина метро считается от нового рельефа
.venv/bin/python -W ignore pipeline/heights_all.py | tail -2 &
p1=$!
.venv/bin/python pipeline/graph_all.py &
p2=$!
{ .venv/bin/python pipeline/landmarks.py | tail -1; .venv/bin/python district.py models | tail -1; } &
p3=$!
wait $p1; wait $p2; wait $p3
.venv/bin/python pipeline/icesat_heights.py | tail -1   # поправка высот по лазеру
.venv/bin/python pipeline/build_all.py geo | tail -3
.venv/bin/python -W ignore pipeline/looks.py | tail -1   # вид домов: порядок домов в файле тот же, что в map.gzbin
.venv/bin/python pipeline/squeeze.py
# эстакады и тоннели — один раз на город, потом земля всех листов, по пять одновременно, и раскладка по клеткам
.venv/bin/python pipeline/levels.py
.venv/bin/python pipeline/life.py   # дороги, дорожки и парковки для слоёв «Машины» и «Люди»
.venv/bin/python -c 'import boot,zoneinfo;print(*zoneinfo.every(),sep="\n")' | xargs -P 5 -I{} sh -c '.venv/bin/python district.py ground {} | tail -1'
.venv/bin/python district.py series   # пятиэтажки: форма крыш и дворы
.venv/bin/python district.py cells
cd web; node tile.bench.mjs &
t1=$!
node router.test.mjs &
t2=$!
wait $t1; wait $t2; cd ..
npm --prefix web run build 2>&1 | tail -1
