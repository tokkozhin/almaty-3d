# Лицензии данных

`LICENSE` (MIT) относится только к коду. Данные карты — `web/public/`, `web/src/*.json`, `roads_*.csv` и всё собранное из них, включая `almaty.html`, — получены из сторонних источников, и на них действуют условия этих источников.

**Используйте данные карты только некоммерчески:** в них есть FABDEM и GlobalBuildingAtlas.

| Источник | Что взято | Условия |
|---|---|---|
| © участники [OpenStreetMap](https://www.openstreetmap.org/copyright) | здания, дороги, вода, зелень, границы | ODbL 1.0 |
| [Overture Maps](https://docs.overturemaps.org/guides/buildings), контуры Microsoft | здания | ODbL 1.0 |
| [FABDEM](https://data.bris.ac.uk/data/dataset/s5hqmjcdj8yo2ibzi9b4ew3sn) (на основе Copernicus DEM) | рельеф | CC BY-NC-SA 4.0 |
| [GlobalBuildingAtlas](https://github.com/zhu-xlab/GlobalBuildingAtlas) LoD1 | оценка высот домов | CC BY-NC 4.0 |
| Copernicus DEM, Sentinel-2, Sentinel-1 (LiCSAR) | рельеф, цвет гор, сверки | свободно с указанием источника; contains modified Copernicus Sentinel data 2026 |
| ICESat-2 (NASA) | сверка высот | свободно |
| Снимки Esri World Imagery (Esri, Maxar и другие поставщики) | замеры: кроны, газоны, крыши, дороги | [условия Esri](https://www.esri.com/en-us/legal/terms/web-site-service); сами снимки в репозитории не хранятся |
| Панорамы Яндекса, фотографии из открытых источников | только визуальный ориентир и замеры для моделей | права у авторов и сервисов; сами изображения в репозитории не хранятся |
| Википедия | глубина и устройство метро | CC BY-SA |
| `web/src/film/almaty-dawn.aac` | музыка для ролика | сгенерирована в ChatGPT автором проекта |

Требования ODbL и ограничения «только некоммерчески» плохо совместимы между собой. Это не юридическое заключение: если данные нужны для своего продукта, соберите их заново из подходящих источников или обратитесь к юристу.
