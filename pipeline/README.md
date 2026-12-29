# Data pipeline

Run everything from the repository root, for example `.venv/bin/python pipeline/brief.py <id>`. Each script imports `boot.py` first, which sets the working directory and import paths.

| Path | Contents |
|---|---|
| `*.py` | the current pipeline and tools |
| `measure/` | the old measurement chain whose results (`data/big/`) the current pipeline still reads |
| `tables/` | road width and lane tables |
| `fetch/all/` | the whole city: OSM extract (needs `data/all/kz.osm.pbf` from Geofabrik), boundaries, Overture, terrain |
| `fetch/big/` | central-area measurements: Overpass, Overture, Copernicus DEM, Esri imagery, Wikimedia Commons photos |
| `fetch/icesat/` | ICESat-2, for height cross-checks |
| `fetch/insar/` | LiCSAR interferograms |

The `fetch/` scripts download sources into `data/` (not in git). They are the author's working scripts as they were. A full rebuild from scratch has not been verified: some inputs were produced by old manual steps. The main build order is in `run.sh`. Source terms are in `DATA_LICENSE.md`.
