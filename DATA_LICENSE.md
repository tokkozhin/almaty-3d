# Data licences

`LICENSE` (MIT) covers the code only. The map data (`web/public/`, `web/src/*.json`, `pipeline/tables/roads_*.csv` and everything built from them, including `almaty.html`) comes from third-party sources and is subject to their terms.

**Use the map data non-commercially only:** it contains FABDEM and GlobalBuildingAtlas.

| Source | What is used | Terms |
|---|---|---|
| © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors | buildings, roads, water, greenery, boundaries | ODbL 1.0 |
| [Overture Maps](https://docs.overturemaps.org/guides/buildings), Microsoft footprints | buildings | ODbL 1.0 |
| [FABDEM](https://data.bris.ac.uk/data/dataset/s5hqmjcdj8yo2ibzi9b4ew3sn) (based on Copernicus DEM) | terrain | CC BY-NC-SA 4.0 |
| [GlobalBuildingAtlas](https://github.com/zhu-xlab/GlobalBuildingAtlas) LoD1 | building height estimates | CC BY-NC 4.0 |
| Copernicus DEM, Sentinel-2, Sentinel-1 (LiCSAR) | terrain, mountain colours, cross-checks | free with attribution; contains modified Copernicus Sentinel data 2026 |
| ICESat-2 (NASA) | height cross-checks | free |
| Esri World Imagery (Esri, Maxar and other providers) | measurements: tree crowns, lawns, roofs, roads | [Esri terms](https://www.esri.com/en-us/legal/terms/web-site-service); the images themselves are not stored in the repository |
| Yandex panoramas, photos from public sources | visual reference and measurements for models only | rights belong to their authors and services; the images are not stored in the repository |
| Wikipedia | metro depth and layout | CC BY-SA |
| `web/src/film/almaty-dawn.aac` | film music | generated with ChatGPT by the project author |

ODbL requirements and "non-commercial only" restrictions are poorly compatible with each other. This is not legal advice: if you need the data for your own product, rebuild it from suitable sources or consult a lawyer.
