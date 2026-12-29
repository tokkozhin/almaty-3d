# 3D map of Almaty

Three.js + Vite in `web/`; Python scripts in `pipeline/` prepare the data (`district.py` in the root is the main command). The result is a single file, `almaty.html`. How it all works: `docs/ARCHITECTURE.md`. Talk to the user in Russian. Write documentation, instructions and new code comments in English.

## Layout

Sources are organised by city district, map data by 352 m cells. The whole city is already covered; new models are added to a district.

```bash
.venv/bin/python district.py list       # districts: cells, models, places
.venv/bin/python district.py            # all commands
.venv/bin/python district.py at x y     # sheet, cell and district of a point
```

| Folder | Contents |
|---|---|
| `districts/<district>/district.json` | title, camera `views`, `places` |
| `districts/<district>/models/<place>.py` | exact building models; the file name is the place name |
| `districts/<district>/site/<sheet>.py` | exceptions for the ground generator (tunnels, extra tree crowns, lawns) |
| `districts/<district>/extra/<place>.js` | one-off details (benches, bollards, canopies); `rect` is the cells they stand in |
| `districts/kits/` | technique kits from the first places |
| `districts/sheets.json` | survey sheets: rectangles for which imagery was downloaded (`data/zones/<sheet>/`) |
| `web/public/models/<district>/`, `web/public/cells/`, `web/public/trees/` | generator output: do not edit by hand, but do commit |

Districts: `alatau`, `almaly`, `auezov`, `bostandyk`, `zhetysu`, `medeu`, `nauryzbay`, `turksib`, `outside` (beyond the city).

A session that makes buildings changes only its district folder and that district's models in `web/public/models/`. If shared code needs a change (`district.py`, `pipeline/roads.py`, `pipeline/cells.py`, `pipeline/zone*.py`, `pipeline/levels.py`, `pipeline/meshkit.py`, `web/src/*.js`, `web/pack.mjs`), tell the user and make it a separate commit.

Work directly in `main` in the main folder. Create a branch or worktree only if the user explicitly asks. Two sessions in one folder overwrite each other's edits, so do not run them at the same time. Before starting: `git status`; do not revert or commit other people's uncommitted changes.

## Modelling: where to start

For any modelling request ("do some modelling", "make a house, a residential complex, a block", "improve the facades", "continue the buildings"), first open `.claude/skills/modeling/SKILL.md` and follow it. In short: one command makes a card → similar houses as a group → satellite image and Yandex panorama together, day and night → list of light sources → one template per group → check by day and by night. Only unique buildings are done one by one.

```bash
.venv/bin/python pipeline/brief.py <id>…         # building card: size, floors, existing models, similar houses, image, panorama link
.venv/bin/python pipeline/pano.py -h             # Yandex panorama: link, camera position, coordinates and heights of objects
```

## Adding a model

If the user asked for a separate worktree, run `python3 district.py setup` in it first: it links `data`, `dataset`, `.venv` and `node_modules` from the main folder (they are not in git). `data` is shared: write only to `data/zones/<sheet>/`.

1. `district.py find <district> [word]` gives ids, coordinates and cells of buildings; `pipeline/brief.py <id>…` gives the card and image. Take the position from the satellite image and the look from the Yandex panorama; the procedure is section 2 of `.claude/skills/modeling/SKILL.md`.
2. `districts/<district>/models/<place>.py`: the first line is `import zonekit;zonekit.footprints((x0,y0,x1,y1))` (a frame with the buildings you need), then `from zonetools import *`. Examples: `districts/bostandyk/models/kaznu_campus.py` (blocks, domes, arches, stadium), `esentai_tower.py` (glass and sloped faces). Build: `district.py models <district>/<place>` (seconds), or all at once with `district.py models` (about 30 s).
3. Place on the map: a line in `places` of `district.json`: `id: [azimuth, tilt, zoom, label, icon]`. A view linked as `#<id>` is an entry in `views` (`span` is how many metres are visible).
4. Check (below) and commit to `main`.

Road rules changed (`pipeline/roads.py`, `pipeline/levels.py`, `pipeline/tables/roads_*.csv`): repeat only `district.py roads` (36 s) and `.venv/bin/python pipeline/roads_check.py [view …]` (3 s) until the errors are gone; the check does not need the ground. Once at the end, run `district.py ground` and `district.py cells` without names: unchanged sheets are skipped, the whole city takes about 4 minutes, run it in the background. `roads_check.py` lists marking and junction errors across the city with coordinates; `dup`, `cross`, `zebra`, `zline`, `lane` should stay near zero.

Wrong width or lane count: check against the satellite image and add a line to `pipeline/tables/roads_fix.csv` (`osm_id, lanes, width, source`); it takes priority over OSM and measurements. Measurements from imagery: `pipeline/roads_sat.py` → `roads_sat.csv`; lawns between carriageways: `pipeline/roads_sat.py median` → `roads_median.csv` (after `district.py roads`, then run `roads` again).

Ground changed (`site/<sheet>.py`): `district.py ground <sheet>` (15–20 s; `--force` recomputes without the change check), then `district.py cells <sheet>` (also updates tree files). Imagery and crowns rarely need redoing: `sat` (4–5 minutes, in the background), `season`, `trees`, then check by eye with `district.py view <sheet> x y 110 file.jpg trees`. Thresholds in `pipeline/zone_trees.py` are city-wide; if crowns do not fit, fix it with `NO_TREES` in `site/<sheet>.py`.

Facade photos and panoramas are only for looking and measuring. Outlines come from OSM, imagery is downloaded from Esri; do not copy found photos or other people's material into the project. Check that a photo shows this very building, not a developer's render or the view before renovation; if sources disagree, trust the newer one.

## Model rules

- Coordinates: metres, x east, y north, origin at (76.892, 43.2016). `z` in a model is measured from the ground at its centre. `gz(x, y)` is the terrain height.
- A model defines geometry and material; colour comes from the map mode or theme. No textures and no colours of its own. Glazing: `glazing(p, z0, z1)` instead of `side`, `f.pane(o)` is a window wall, `f.pane(m=AUTO)` a blank plane; any other details go in `with made(PANE): …` (`GLASS`, `PANE`, `METAL`, `STONE`, `ACCENT`). Unmarked surfaces count as wall or roof. If a panorama shows distinct cladding, use a material from `pipeline/meshkit.py`: `WHITE`, `SILVER`, `GOLD`, `TIMBER`, `BLACK`, `TRAVERTINE`, `CONCRETE`, `GRAPHITE`, glass `CLEAR`, `TEAL`, `SHOP` (shop window, lit in the evening), signs and light lines `SIGN_W/O/B/R`, `LIGHT`. Colours are the `SKIN` table in `web/src/looks.js`, visible only in "Photorealism". Lettering: `from zone_signs import sign,on`. Lamps and accent lighting in `extra/<place>.js` are placed with `light(x, y, z, radius, r, g, b, lamp size)`.
- `done(id, 'Name', cx, cy, also=[...])`: `id` is the OSM building the model replaces, `also` the adjacent ones. A structure without an outline may use any name of its own.
- Walls face to the right of the a→b direction; `loop(ccw(...))` and `edges(...)` give the correct order.
- An opening `wall(..., depth=d)` is not visible if the inner wall is closer than `d`: make the `side(p.buffer(-…))` inset larger than the depth.
- Aim for 2–20 thousand triangles per building.
- City-wide landmarks already exist in `pipeline/landmarks.py` (`web/public/detail/index.json`); do not repeat them in districts.

## Checking

```bash
.venv/bin/python district.py check
node --test web/cells.test.mjs web/router.test.mjs
```

View through a dev server (`map-dev`, `map-dev-2`, `map-dev-3` in `.claude/launch.json`, ports 5201–5203: take a free one), address `/#<id>`. Note: port 5199 on the user's machine usually serves an old `dist` build rather than the sources; do not stop it. Changing only the `#` part of the address does not reload the page.

Check: likeness to the panorama from the same point (`web/bench/run.mjs … pano`); the night view in "Photorealism" from the same point: where the light sources are, what they light, what stays dark (command and procedure in section 2 of `SKILL.md`); no console errors; both themes (`city.setTheme('white')`, `'map'`); cell seams; `city.stats()` and `city.detailStats()`.

## Filming

For any request to shoot a clip, flyover or advertising frame, first read `.claude/skills/filming/SKILL.md`. Scripts are `films/*.json`, their language is in `films/README.md`, and `node web/film.mjs` renders them.

## Build

After any change to the map, interface, data or scripts, always rebuild `almaty.html` and check that the build succeeds before finishing the task.

`npm --prefix web run build` writes `almaty.html`. It is not in git. Build in the main folder from `main`. If there are separate branches, merge them only when the user asks.
