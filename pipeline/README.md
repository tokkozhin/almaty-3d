# Загрузка исходных данных

Скрипты скачивают исходники в `data/` (не в git). Запускать из корня проекта, например `.venv/bin/python pipeline/fetch/all/adm.py`.

| Папка | Что качает |
|---|---|
| `fetch/all/` | весь город: выгрузка OSM (нужен `data/all/kz.osm.pbf` с Geofabrik), границы, Overture, рельеф |
| `fetch/big/` | замеры центра: Overpass, Overture, Copernicus DEM, снимки Esri, фото Wikimedia Commons |
| `fetch/icesat/` | ICESat-2, для сверки высот |
| `fetch/insar/` | интерферограммы LiCSAR |

Это рабочие скрипты автора в исходном виде. Полная пересборка с нуля не проверялась: часть входов получена старыми ручными шагами. Порядок основной сборки — `run.sh`. Условия источников — `DATA_LICENSE.md`.
