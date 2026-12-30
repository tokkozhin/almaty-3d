# How the map works

**Data → build → viewing.** Open the finished result: `almaty.html`. Development: `npm --prefix web run dev`.

Python modules named below without a path (`roads.py`, `zone_ground.py`…) are in `pipeline/`; the measurement chain is in `pipeline/measure/`. `district.py` is in the repository root. Names of interface items are given in English with the Russian label where it helps.

## Objects
Every building is a record with a permanent id (`w…`/`r…` are OSM ids, `m…` a Microsoft footprint, `.2` a second block):
`id, name, street, house, kind, height, levels, confidence, sources, area, lon/lat`.
A full copy with outlines is `dataset/buildings.geojsonl` (opens in QGIS, loads into PostGIS). Roads with widths: `pipeline/tables/roads_width.csv`.

## Edits without rebuilding data
`web/public/overrides.json`: the key is a building id, fields `height, name, address, color, hidden, props` (any properties of your own). Cell ground uses the same heights and hidden houses (`zoneinfo.buildings`): after editing a house inside a prepared sheet you need `district.py ground <sheet>`. `towers.py` builds models of houses with corrected height.
For the single HTML file, run `npm --prefix web run build` after editing.

## Layers
There is one list, `LAYERS` in `web/src/main.js`: city boundary, city districts, roads, streets, sidewalks, parking, greenery, water, sports grounds, trees, buildings, railway, detailed buildings, three kinds of labels (off by default).

Interface icons are in `web/src/icons.js`; `data-i="name"` gives a button in `index.html` its icon. An object card is `card(title, {icon, sub, main, more}, point)` in `main.js`: `main` is the key facts as tiles, `more` small details. The panel background is the `--glass` variable in `style.css`.

The Layers panel is a tree "section → group → item" (`makeLayers` in `main.js`, drawing and shared toggles in `web/src/layers.js`). A new layer: an entry in `LAYERS`, an icon in `LI` and its id in the right `lay(...)` group. Building type groups are `KG`; a type not listed there appears as its own row. Filtering by type and height applies only to ordinary houses; detailed models have their own group.

## Interface languages
Russian, Kazakh and English. Russian is the source: code keeps Russian strings, and `web/src/i18n.js` replaces them on screen (DOM text and attributes by a `MutationObserver`; canvas text and input values call `t()`). A new string needs one line in both `i18n.en.js` and `i18n.kk.js` (`Russian|translation`), a string with numbers or names inside needs a pattern there. Names from the data with no line (buildings, streets) go through `i18n.names.js`: generic words are translated, English also transliterates. The language is `?lang=`, then the choice saved by the `#lang` switch, then the browser languages; changing it reloads the page. `film.mjs` renders in Russian.

## Camera and controls
Everything is in `web/src/main.js`. Trackpad: drag to pan, two fingers to rotate and tilt, pinch to zoom. A switch in the View tab (`pad2`, remembered in `localStorage`) gives two fingers panning; Alt swaps the roles for the duration of a gesture. The mouse wheel zooms: `notched` tells it from a trackpad. Gesture rotation and tilt go around the point under the cursor (`pivot`, `orbit`), which stays at the same place on screen; if the cursor is over the sky or something very far, around the view centre. `anchor` keeps the look-at point on the terrain, so the compass, sliders and mouse rotate around the ground in the centre. The compass can be dragged both ways; Shift with arrows rotates.

Perspective is the lens angle `lens`: from `ISO` = 2° (like a drawing) to `LENS` = 60°. The scale at the look-at point does not change. With perspective, `settle` moves the look-at point along the terrain, and `setView` keeps the camera above ground.

Viewing without the interface is `city.setBare(true)`: the bottom button of the right panel or the H key; leave with the same button, H or Esc.

## Metro
Layer "Underground → Metro": tunnels and tracks, stations, entrances, dimming of the city. Off by default. Clicking a station opens a card; the panel has a station list with depths.
It is drawn in a second pass over the city with its own depth (`metro.render`), so it is visible through the ground but stands at the true place and elevation.
```js
city.setLayer('metro', true); city.showStation('Абая')
```
Data: `web/metro.build.mjs` builds `web/src/metro.json` from `data/metro/osm.json` (Overpass, the query is next to it in `query.txt`) and the station table at the top of the script. Run it again after replacing the terrain (already in `run.sh`).

| What | Source |
|---|---|
| Track axes, station points, entrance positions, sidings | OpenStreetMap; the axis is smoothed, up to 5.2 m off OSM |
| Depth, type, platform length and width, height of four escalators | station articles in Russian Wikipedia |
| Tunnel diameter | 5.1 m inside (Wikipedia), 5.6 m outside from the KT-5.6 shield model |

Estimates, not measurements: the profile between stations (one gradient, at most 36.5 ‰), vaults, pylons and columns, vestibules and passages from platform to entrances, escalator rise at "Baikonyr" and "Saryarka", the depot exit.
Source disagreements. "Abai": 55 m in the station list and 78 m in the article; 55 taken, which agrees with the 46 m escalator rise and the underground vestibule. "Zhibek Zholy": 30 and 35 m, 30 taken. "Alatau": 5 m is taken as the vault depth, otherwise the station would break the surface. At pylon stations a 25 m track spacing does not fit a 19.8 m platform; the platform width was kept, track spacing 22.7 m. Not checked against drawings.
The Shugyla station under construction is not on the map: its axes are not drawn in OSM.

## Boundaries
The city and 8 districts come from OSM (`pipeline/fetch/all/adm.py`) and are stored in `db.adm`. Lines, district colours (`DCOL`) and fill are in `web/src/borders.js`, labels in `overlay.js`. Both boundaries are off by default.
```js
city.setLayer('city', true); city.setLayer('districts', true)
```

## Detail separate from the ordinary map
Two independent layers: `buildings` (all houses as simple volumes) and `landmarks` (detailed models). The model list is `web/public/detail/index.json`; each model's geometry is a separate file next to it. A model loads when it is in view and larger than 5 pixels; up to 80 models are kept in memory (`SHOW`, `MAX` in `landmarks.js`). An ordinary house is hidden only where its detailed model is currently visible.

**From photographs.** The Ascension Cathedral was made like this: `sobor_cal.py` finds camera positions and tier heights from the OSM plan and four photos, and `sobor_check.py 41|42|43|14` overlays the model on the photos (`data/photos/sobor/_cmp_*.jpg`). Authors and licences of the images are in `data/photos/sobor/sources.json`.

A new model: a block with `done('building id', 'Name', x, y)` in `landmarks.py` (the file and list entry are created automatically), a view in `GOOD` in `main.js`. This way the city can be replaced house by house.
```js
city.detail.set(false)                      // turn the whole layer off
city.detail.setItem('w51826333', false)     // turn one model off
city.setLayer('buildings', false)           // keep detail only
```

## One ground for city and mountains
`terrain.py` builds one mesh (FABDEM, 30 m, without buildings and trees): a tree of right triangles, finer on slopes, coarser on the plain, without seams. The map is a plain rectangle: all of Almaty with a 1.8 km margin (`MARGIN`) and the ridges visible from the city (`skyline.py`).
Roads, water and greenery are stored as flat outlines. The browser cuts them to the triangles of this ground in a background thread (`web/src/tile.js`), so nothing needs adjusting after the terrain is replaced.
The map is split into 1664 m tiles. Large buildings, main roads, water and greenery are always present; private houses are shown as simple boxes from afar, while exact outlines, driveways and sidewalks are built near the camera and unloaded later. Trees do not depend on tiles, see "Trees".
One shadow map computes shadows, terrain included.

## Smooth appearance and disappearance
`web/src/fade.js`. Any mesh is shown and hidden through `fader.aim(mesh, true/false)`, not `visible`: houses, trees, roads and greenery appear softly by dithered dissolve; nothing grows out of the ground. The shader computes the visible fraction from the start time (attribute `aF`), so a new mesh needs one `fader.add` call.
Boxes and exact houses, an ordinary house and its model swap with overlap: the new one appears over the old, then the old one leaves. What is out of view changes without animation. Every mesh has two materials, the normal one and one for the dissolve (`SOFT`), because discarding pixels is noticeably more expensive. The loading screen stays until everything in view is ready; then smoothing turns on (`reveal` in `city.js`). Durations are `D` and `STATE` in `fade.js`; with the system "reduce motion" setting everything changes at once.
Labels fade in `overlay.js` (`flush`).

## Speed: smooth level of detail
The measure of everything is metres per pixel (m/px). It decides what to draw:
- Objects in a tile are sorted from large to small. Small ones are cut off by a single number (`range` in `city.js`), so the GPU never receives them.
- Houses, trees and roads fade in and out in the shader without jumps. Thresholds are `FADE` and `PX` in `tile.js`.
- Details and shadows update during movement (`follow` in `main.js`).
- All geometry is computed in background threads; finished meshes reach the map in portions, up to 3 ms per frame (`frame` in `city.js`).
- If frames fall behind while the camera moves, quality is given up in steps and returns at rest. With modes on ("Photorealism"), sharpness drops by a quarter first, then small things dissolve earlier, then sharpness drops to one pixel per CSS pixel. Only the texture the city is drawn into shrinks (`stage.scale`): resizing the canvas is a jolt. Without modes the canvas itself has to be resized, so small things go first.
- Groups that never move are marked with `still()` (`web/src/still.js`): their matrices are computed once, not on every frame. Do not move such a group; anything moving goes in as a child with its own `matrixAutoUpdate`.

A new kind of detail (windows, fences, lamps) is one entry in the `DETAIL` table in `city.js`: `at` (needed up to what m/px), `job` (what to compute in the background), `make` (the mesh), `vis` (when to show). Make identical objects instances, like the private-house boxes (`boxes` in `city.js`).

**Far copies of the models** (`web/far.mjs` → `web/public/far/`). Below 25 CSS pixels (`FAR` in `web/src/landmarks.js`) a detailed model is replaced by a simplified copy, dot by dot; films and stills always take the full models. The script draws the model and each candidate from six sides at the size of the switch and keeps the lightest copy that still looks the same (`LIMIT`); if there is none, the model stays as it is. `district.py models` updates the copies of changed models, `node web/far.mjs --force` recomputes all (under a minute). The gain is mostly in motion over the whole city: without copies the models in view did not fit into the memory limit (`MAX`) and were loaded again and again. On a standing camera it is only 1–2 ms.

**What stands behind houses is not drawn** (`web/src/cull.js`). The worker gives every mesh of the ordinary map, every cell and every model a coarse shape: a grid of columns (`web/src/hull.js`). After the city is drawn, the GPU counts visible pixels of these columns against its depth; two empty answers in a row and the mesh is skipped. Answers come a few frames late, so any doubt means "draw it": columns are widened by the way the camera can travel meanwhile, an answer is void after a longer way, and a mesh that crossed the frame edge is drawn again after every turn. In fast movement (`FAST`) nothing is hidden: there the wide columns cost more than they save, so the gain is for a standing or slowly moving camera near the ground. A hidden mesh still casts a shadow. Stills, films and 2D are drawn whole. Water behind houses does not keep the map redrawing. A new kind of mesh: `city.cull?.add([mesh], hull)`; a hull smaller than its geometry makes things vanish. `city.cull.on` turns the check off for one frame only, `city.cull.stats()` shows how much is hidden. Trees and the terrain are not checked.

Check the load with `city.stats()` in the console: frame time, draw calls, triangles, queue. Aim for up to 3 million triangles and 500 calls per frame.

## Buildings made of parts
If OSM describes a building's parts with their own heights, each part is a separate volume (`p…`), but selection, colour and hiding work on the whole building (`store.par`, `store.kids`).

## Measurements from space
**Height cross-check (ICESat-2).** `icesat_ground.py` compares the terrain, `icesat_buildings.py` the houses; results are in `data/icesat`. Download: `pipeline/fetch/icesat/get_ground.py`, `get_photons.py` (the open OpenAltimetry API, no login). This found a half-pixel terrain shift (about 19 m): FABDEM and Copernicus values sit on grid nodes, so the raster edge is `W-r/2`, `N+r/2`.

**Building height correction.** `icesat_heights.py` runs after `heights_all.py`: measured houses get the laser height, and similar ones get the missing roof added (about 2 m). Original heights stay in `H0`; a dry run is `icesat_heights.py check`. Houses smaller than 60 m², garages, canopies, heights from OSM tags and manual edits are not changed.

**Ground motion (Sentinel-1).** `pipeline/fetch/insar/get.py` takes the city window from LiCSAR interferograms (CEDA archive), `insar.py` computes velocity from two viewing directions, `insar_pack.py` writes `web/public/motion.json`, and `web/src/motion.js` draws the layer.
```js
city.setLayer('motion', true)
```
The velocity is relative: the overall tilt and the correlation with elevation are subtracted, so slow uplift of the mountains and subsidence of a whole outskirt are not visible. Only built-up areas are shown: on fields soil moisture gives false subsidence.

## Object state
A building's appearance (colour, hidden, highlighted, filtered) is stored separately from geometry in `FeatureStore` and changes smoothly over 0.45 s for any number of houses.

## Programmatic access (`window.city`)
```js
city.store.get('w207798752')                                   // properties
const tall = city.store.query(b => b.height > 60)              // selection
city.store.setState(tall, {color:'#c33'})                      // colour; also highlight, hidden
city.store.setFilter(i => city.store.get(i).kind === 'Школа')  // show schools only; null shows all
city.setLayer('trees', false); city.setTheme('white'); city.colorBy('h'); city.setFlat(true)
city.setHeight('w250274801', 52)
city.find('Розыбакиева 247'); city.route({x,y,label}, {x,y,label}, 'foot')
```

## Files
| What | Where |
|---|---|
| Object store | `web/src/store.js` |
| Tiles, themes, what to show | `web/src/city.js` |
| Smooth appearance | `web/src/fade.js` |
| Far copies of the models | `web/far.mjs`, `web/src/landmarks.js`, check `node --test web/far.test.mjs` |
| Skipping what is behind houses | `web/src/cull.js`, shapes `web/src/hull.js`, check `node --test web/hull.test.mjs` |
| Ground | `web/src/land.js`, data from `terrain.py` |
| Tile cutting | `web/src/tile.js` (background: `worker.js`), check `node web/tile.bench.mjs` |
| Routes | `web/src/router.js`, check `node web/router.test.mjs` |
| Search | `web/src/search.js` |
| Labels, route line | `web/src/overlay.js` |
| Sun | `web/src/sun.js` |
| Cableways | `web/src/lifts.js` |
| Cableway with real towers and moving cabins | `web/src/ropeway.js`, data `ropeways` in `districts/<district>/district.json` |
| Chairlifts, drag lifts and conveyors: fields `chair`, `tow`, `carpet`, `fixed`, `every` of the same `ropeways` entry | `web/src/ropeway.js` |
| Ski runs: masts, their light, skiers | `web/src/pistes.js`, data `districts/<district>/pistes.json` written by `pistes.py` from OSM |
| Snow on ground, roofs and crowns | `web/src/snow.js`, numbers set by the Snow mode (`web/src/modes/winter/`) |
| Kok-Tobe TV tower screen: scenes, LEDs, floodlight colour | `web/src/ledtower.js` |
| Metro | `web/src/metro.js`, data from `web/metro.build.mjs` |
| Detailed buildings | `meshkit.py`, `zonekit.py`, `landmarks.py`, `districts/<district>/models/*.py`, shown by `web/src/landmarks.js` |
| 3D route, A/B markers, geolocation | `web/src/route3d.js` |
| Interface look | `web/src/style.css` (colours in `:root`), markup `web/index.html` |
| Height measurement | `mheights.py`, source reconciliation `fuse.py` |
| Heights of all houses | `heights_all.py` |
| Road graph | `graph_all.py` |
| Cars and people | `web/src/life/`, data from `life.py` |
| Packing | `build_all.py`, everything together `run.sh` |

## The "Detailed" layer

One layer with id `detailed`, with two parts inside: "Places" (landmarks of the city) and "Detailed districts" (`district`), the whole city. The old ids `landmarks`, `esentai`, `detailColor`, `esentaiColor` are aliases of `detailed`. The Places section at the bottom of the screen remains a navigator and turns the layer on itself. Links: `#<view>` (`#esentai`) from a district's `views`, and the old area names (`#alatau-14`) from `cells.json`.

The layer has no textures. Ground, roads, water and greenery are coloured by the same shader and palette as the ordinary map (`city.site`, `city.leaf`), so a district boundary is invisible in either theme, and layer switches apply to it too.

| What | Where |
|---|---|
| Geometry builder | `meshkit.py` |
| Models of other places | `landmarks.py` |
| Models of houses with corrected height | `towers.py` |
| Command for working with districts; procedure in `CLAUDE.md` | `district.py` |
| Grid, survey sheets, fast house lookup | `zoneinfo.py`, `districts/sheets.json` |
| Sheet ground → cell files, lists of cells and districts | `cells.py` → `web/public/cells/<i>_<j>.gzbin`, `web/src/cells.json` |
| Modelling tools | `zonekit.py`, `zonetools.py`, kits of the first places in `districts/kits/` |
| Esentai models: at the tower; KazNU, "Sunkar", Nur-Mubarak | `districts/bostandyk/models/esentai_tower.py`, `kaznu_campus.py` |
| Axes, widths, markings and wear of all city roads | `roads.py` → `data/roads/<sheet>.pkl`, `data/levels.json` |
| Roads, grounds, water, tunnels, houses, pitched roofs | `zone_ground.py` → `data/zones/<sheet>/ground.gzbin`; place exceptions in `districts/<district>/site/<sheet>.py` |
| Esri Wayback image z19 (summer, 2025-10-23) | `zone_sat.py` → `data/zones/<sheet>/` |
| The same places in spring and autumn (Esri Wayback, z18) | `zone_season.py` → `data/zones/<sheet>/spring.jpg`, `autumn.jpg`; limits of the March survey in `data/wb/bare.json` |
| Crowns and species from three seasons; positions at the Esentai tower checked by hand | `zone_trees.py` → `data/zones/<sheet>/trees.json`, `districts/bostandyk/site/esentai.trees_manual.json` |
| Viewing an image with house outlines and crowns | `zone_view.py` |
| Districts, places and views for the map, collected from folders automatically | `web/src/cells.js`, `districts/<district>/district.json`, `extra/*.js` |
| Cell assembly in a background thread: lamps, stairs, cut-outs for water and ramps | `web/src/cellbuild.js`, `web/src/worker.js` |
| Cell queue, memory, display, mask | `web/src/cellmap.js` |
| Ground, kerbs, markings, river, bridges | `web/src/groundwork.js`, `web/src/mesher.js` |
| Markings: lines, zebras, arrows | `web/src/marking.js` |
| Surface wear: street tone, ruts, patches, cracks, worn paint | `web/src/wear.js` |
| Tunnels and ramps | `web/src/underpasses.js` |
| Neighbouring houses with openings | `web/src/frontage.js` |
| Series five-storey blocks: shared template and house list | `web/src/series.js`, `series.py` → `districts/series.json` |
| All city trees as one set | `woods.py` → `web/public/trees/<a>_<b>.gzbin`, `web/src/woods.json` |
| Trees: species shapes, levels of detail, display | `web/src/trees.js` (parsed in the background), `web/src/forest.js` |
| "Photorealism" crowns: leaf and needle drawing, species, colour, translucency | `web/src/crowns.js` |

Sources are organised by city district, `districts/<district>/`; everything beyond the city boundary is `outside`. A model file lives where most of its buildings are. Built models are in `web/public/models/<district>/` (`index.json` and `*.gzbin` files), city-wide ones in `detail/`. The `also` field lists other houses the model replaces, `src` the source name.

The map knows nothing about districts: it takes 352 m cells on a common grid with origin (1506, 476), each a separate file of about 20 KB. A cell on a boundary belongs to the district that got the larger part of it. The file is self-contained: ground, houses, neighbours' roads at the edge (`around`), and flyovers, tunnels and ramps in full if they touch it. A cell draws only the segments that stand in it, so there are no duplicates at seams. `cells.py` places flyover piers: it needs the roads of the whole city.

A cell is built when it is closer than 1.5 m/px and disappears beyond 1.75 m/px and in 2D. A finished cell sets a point in the `uSite` mask, and the ordinary map stops drawing roads under it. The mask value is the `uWet` layer number with terrain cut-outs for water and ramps. A background thread assembles the cell; it goes to the GPU in portions and appears only when complete. Cells are prepared in advance: around the view, along the movement and where the camera is flying. Wall openings and small things are visible closer than 1.1 m/px, window frames and sills closer than 0.7. The memory limit is 640 MB (160 on a phone); the farthest cells go first.

A house belongs to the cell containing its middle, so it is built once at a boundary. `run.sh` rebuilds models and ground; imagery and crowns are separate commands.

### Modes

A mode is a plug-in module: a folder `web/src/modes/<name>/index.js` with a description. The Modes section finds such folders by itself; no other code needs changing. The description format is at the top of `modes/registry.js`, an example is `modes/photo/index.js`.

- A mode does not touch the scene. Every frame the map fills the state `env` (`stage/env.js`: light, sky, clouds, haze, ambient occlusion, colour grading) with its own values, modes change numbers in it in turn (`order`), and `stage/stage.js` draws the result. So modes add up and do not know about each other. A new scene capability is a new entry in `env.js` and its handling in `stage.js`.
- Settings are described as data (`params`, `presets`, `actions`); `modes/panel.js` builds the panel. Values and the user's presets are stored in the browser (`almaty.modes`); the modes themselves are off after loading.
- When there are no modes, `stage.js` is not called and the picture is the plain one. On the flat map modes are hidden.
- One air model (`stage/scatter.js`) computes the sky, sun colour and ambient light, so they agree. Haze is built into the fog of all materials through the shared `uAir` array.
- Brightness goes through the AgX curve (`stage/stage.js`), its richness is `env.punch`. Auto exposure (`env.auto`) measures the finished frame with a 64×64 grid on the GPU: the sky weighs less than the city, at night the adjustment fades out, manual exposure is not cancelled. There is no memory between frames, so the same view is always equally bright.
- Clouds are volumetric (`stage/clouds.js`, `env.clouds`): a ray passes through a layer, density comes from 128³ noise that the GPU draws on first use. They are computed at a third of the resolution and composited with depth, so mountains can be both in front of a cloud and inside it. When the camera is above the layer, clouds in front of the ground are hidden (`over`) so they do not cover the city.
- Cloud shadow is a 30×30 km map around the middle of the screen from the same density. `cloudSun()` reads it in the common three.js light code (`lights_fragment_begin`), so it falls on all materials with fog.
- Light in shadow (`stage/skylight.js`, `env.skylight`): from the house height map (`heightRT`, drawn by `shade` in `city.js`) it computes how much sky is visible from a point and how much light surrounding lit walls return. It is built into three.js ambient light (`lights_fragment_maps`) and affects all materials with fog. Trees do not block the sky; from afar, where a map pixel is larger than 5–12 m, the effect fades.
- "Living ground" (`wild` in `surface.js`): dry grass, dust, paths, sun-burnt lawns, patches and cracks. It is a noise pattern, not imagery: it does not repeat real paths.
- Smog (`stage/smog.js`, `env.smog`, settings and presets in `modes/photo/smog.js`) is a flat layer with a clean cut at the top, given in metres above sea level: mountains and tall hills stand out of it. The amount of dirt along a ray has a closed-form integral, so there is no ray marching. It runs in every pixel of every material: keep it cheap (the patch pattern is a few sines, no texture: facade materials have one free texture slot). Drifting smog asks for slow redraws through `env.crawl`, not `env.alive`. One function `smogAt` works in the fog of all materials, the sky dome, clouds and lamp dots through its own shared array `uSmog`; it also dims direct sun (`smogSun` in `cloudSun`) and the sky reflected in glass and water (`uMrS`). Ambient occlusion and lamp light fade in it in the final pass.
- A settings group may have its own `presets` (`modes/panel.js`): they change only the sliders of that group. Films use `photo.smog`, `photo.smsee` and so on; the path of moving smog is `drift.smog`.
- Reflections (`stage/mirror.js`, `env.mirror`): glass and water look up colour along a ray in the previous frame (half resolution, distance to camera in alpha). What is not in the frame is replaced by a silhouette from the height map (`houseAt`). Clouds are a 640×192 panorama from `clouds.js`, used by `clearSky`; matte surfaces use `skyAt` without clouds. Beyond 3.5–8 km from the camera frame reflections fade out: depth there is too coarse.
- Mode water is drawn by `web/src/water.js` (`env.water`): ripples, sky reflection, sun path. Houses not in the frame reflect as silhouettes from the `uAO` height map. The light bed near the shore is a guess from the distance to the water edge (`uWet`), present only in detailed cells.
- Rivers flow downhill. `flow.py` takes channel axes from OSM, direction from the terrain (on flat ground, the OSM point order), speed from Manning's formula using slope and typical depth, which is an estimate; lakes are cut out of the axes. `flow.js` reads the result `web/src/flow.json` in a background thread, and `tile.js` puts direction × speed into the `aFlow` attribute. If rivers or terrain change, run `flow.py` again. The "Flow and ripples" slider (`wrun`); while water is in view the map redraws up to 30 times a second (`streams` in `main.js`).
- Water in winter (`ICE_COLOR` in `water.js`, `uIce`): where there is current, a dry channel; where water stands, ice with cracks and snow patches; small basins are empty, fountains have no jets. The Snow mode turns this on across the whole city, regardless of the snow line.
- The Snow mode (`modes/winter/`, `snow.js`, `env.snow`): snow lies above a set height (`line`, metres above sea level) on ground, roofs and crowns; deciduous trees stand bare. Roads are clear, above the resort base paths are under snow, on slopes over 50–65° snow does not stay. Drag lifts and conveyors run and skiers appear only with snow; at night they ski only on lit runs (`lit`).
- The Still mode (`modes/shot/`, `stage/shot.js`, `env.shot`): while the view stands still, frames accumulate, each with a slightly shifted pixel grid, sun on its disc and point on the lens. This gives smooth edges, soft shadows and depth of field. Any redraw restarts accumulation; clouds and ripples freeze for the duration. The number of frames is set in advance; a new one means a new point distribution. "Save PNG" shoots larger than the screen; from code, `await city.shoot()` (a Blob without downloading).
- From code: `city.mode('photo', true, {cover: 60})`, `city.modes.preset('photo', 'Открытка')`.

### Filming

A film is shot frame by frame, not in real time: `web/film.mjs` opens the map in a hidden browser, requests frame after frame and passes pixels to ffmpeg. The script language is in `films/README.md`.

- `film/path.js`: all the maths without a browser: parameter keys, easing, splines, jerk check. Test: `web/film.test.mjs`.
- `film/rig.js`: puts the map into the frame state: camera, sun, "Photorealism" settings (`modes.pose`, without writing to the browser), layers. Waits for everything in view to load and prepares cells where the camera will be in a second and a half.
- `film/edit.js`: script editing without a browser: points, keys, locks, notes, shots, flight recording, presets. Test: `web/film.edit.test.mjs`.
- `film/studio.js`: the Filming panel and timeline. `rig.live` sets the values at a second; `mark` from `modes/panel.js` creates the diamonds next to sliders. While the panel holds the camera (`D.drive`), map gestures release it.
- `web/studio.mjs`: part of the dev server: reading and writing `films/*.json` with protection against simultaneous edits, launching `film.mjs`. Local machine only. Test: `web/studio.test.mjs`.
- `stage/shot.js` composes a frame. Samples are spread over the open-shutter time, so motion blurs. From 16 samples (`LEAN` in `rig.js`) anti-aliasing within a sample is off: edges are smooth from accumulation.
- `memory` in a script: `recall` in `shot.js` finds a point in the previous frame by depth, clamps its colour to the neighbours in the new frame and mixes the new one in; motion blur is computed along the point's path, not from samples. Samples come in mirrored pairs (`shift`) so that in-frame offsets cancel. After a cut the first frame is composed from 16 samples.
- Film chunks are named by a fingerprint: `trace` in `rig.js` collects everything the frame depends on, and `film.mjs` adds size, encoder, code and map data. Anything new that affects the picture other than through the script must be added there, otherwise an old chunk will be reused.
- `time.js` is the shared clock. During filming it advances by frames, so dissolves, clouds and water do not depend on render speed. New animation must take time from here, not from `performance.now()`.
- While filming, the ordinary render loop is stopped (`shooting` in `main.js`) and load-based quality adjustment is off.

### Detailed ground

The "Mountains and ground" group of the "Photorealism" mode (`env.relief`). Display is `web/src/relief.js`, data is made by `relief.py` from a Sentinel-2 image (`sentinel_get.py`) and the full FABDEM terrain. Files in `web/public/relief/` load when the mode is first turned on.

- `color.webp`: surface colour, 10–13 m per pixel. `kind.webp`: where it may be used (outside built-up areas), conifer forest, rock. `z.gzbin`: heights without mesh simplification. On meadows from `districts/<district>/site/*.grass.json` the image colour is not used: map grass shows. After editing such a file run `relief.py`.
- The mesh shape does not change: only the normal is computed from the heights, so houses and roads stay where they were. The ridge silhouette is also unchanged.
- Real: colour, forest limits, glaciers and relief coarser than 30 m. Finer crowns, stones and bumps are drawn in the shader. The snow line is a setting.
- The finished ground is drawn after the houses (`LATE` in `city.js`): covered pixels are not computed. This also sped up the ordinary map.

### Real building colours

Turned on by the mode (`env.real`).

- The layer share is `uReal`, 0…1. At zero the picture is the plain one.
- A house's look is in the `uLook` table (`looks.js`): roof colour number, wall colour number, hue shift by id and a "wall → glass" step. House state (highlight, manual colour, `colorBy`) overrides the look. One function, `paint()`, computes colour for ordinary houses, models and openings.
- The wall palette is the last row of the same texture, read by `wallAt()`; roofs are the `uRoofs` uniform. A house's second colour (`accent` in `walls.json`, material `ACCENT`) sits in the palette right after the first.
- `looks.py` (`district.py looks`) prepares the colour numbers → `looks.gzbin`: roof colour from images of all 105 sheets (285 thousand houses), walls by house type. For each house the source is stored: image or a guess by type. House order is the same as in `map.gzbin`; if the map was rebuilt and this file was not, there is a console warning and houses are white.
- A model without its own house in the database (monument, arch, fountain) takes colour from `districts/<district>/objects.json`: `wall`, `roof`, `accent` or `like` (id of a house to copy colours from). Its `uLook` row comes after the houses (`extra` in `looks.js`), both paints from the wall palette. After editing run `looks.py`; `district.py check` names missing models.
- An ordinary house wall turns to glass only when the openings in front of it are shown in full, and back to wall before they leave (`fine` in `cellmap.js`, `glass` in `looks.js`).
- Mode facades are drawn by `web/src/facade.js`: joints, brick, cladding, streaks, windows of distant houses, glass reflecting the sky, lit windows. Settings are `env.facade`; with the mode off the shader does not go there. The facade type (`STYLE` in `looks.js`, channel B of `uLook`) is a guess from use, height and floor count.
- Roughness is `web/src/grain.js` (`env.facade.rough`, the Roughness slider): volumetric noise by position slightly changes tone and normal. Tables by facade type, model material and roof kind set grain strength and size; glass, metal, composite, timber and signs have none. An octave finer than a screen pixel is not computed.
- Position on a wall (along, up, spacing of axes and floors) is stored in the `wal` attribute: `Mesher.quad` writes it if `frontage.js` or `series.js` set `M.w`.
- An exact model file `*.gzbin`: grid step (negative if there are materials), vertex and index counts, int16 coordinates, int8 normals, uint8 material per vertex, alignment to 4 bytes, index deltas. Materials are in `meshkit.py`; they reach the shader as the fractional part of the house number: 0.25 + material/32.
- The material of a wall quad (`MAT` in `mesher.js`: roof, frame, glass, corner) is the fractional part of the house number, step 1/32. "Corner" closes the gap between new walls and is drawn only with real colours.
- The material of small objects is the two high bits next to the layer: `METAL`, `WOOD`, `PLAY`, otherwise concrete and stone. Paint and greenery do not change their colour.
- Ground and foliage move to the `THEMES.real` palette (`blend` in `city.js`).

### Cars and people

Two layers under Detail, off by default; all code is in `web/src/life/`, nothing loads until they are turned on. Settings (density, parked, speed, movement, headlights, fewer at night) are the `TUNE` and `FLAGS` tables in `index.js`, stored in the browser under `almaty.life`.

- `life.py` → `web/public/life.gzbin`: roads with lanes, paths, crossings, traffic lights, parking spots. Repeat after `district.py roads` or `levels.py`, about a minute.
- `net.js`: lanes, turns, traffic lights; `drive.js`: cars (distance keeping, red light, pedestrians, occupied junction); `walk.js`: passers-by. Only a circle in front of the camera is simulated. Traffic lights and their phases are invented: the data has no real timing; density is also an estimate by road type.
- `cars.js`, `folk.js`: shapes: one smooth surface, three levels of detail, glass and headlights as a mask. A new car is an entry in `TYPES` and a row in `FLEET` (`drive.js`).
- `draw.js`: drawing: up to about twenty calls for everything. Shadow and headlight patch are one quad per object; cars are not in the city shadow map.
- `plate.js`: economy: when the camera is still, the city is a finished image with depth and only moving things are drawn. If the map changes on its own (clouds, water, metro), the frame is full. With movement off there are no frames.
- Films: `layer.cars` and `layer.people` in the script. Movement is computed from the start of a shot (`replay`), so a frame is the same wherever you start.

Check: `node --test web/life.test.mjs`; `city.life.stats()`.

### Series five-storey blocks

Khrushchev-era and similar 4–5 storey houses (about 3900) are drawn by one template, `web/src/series.js`; they have no model files of their own. `series.py` picks houses by size and floor count and writes `id: [floors, pitched roof or not, courtyard angle]` to `districts/series.json`; `cells.py` distributes it into cells. After editing: `district.py series`, then `district.py cells`. The template does not touch a house with an exact model.

18 m sections, entrance and stairwell from the courtyard, stacked balconies from the second floor, blank ends, shallow pitch, vent shafts. The pattern was taken from photos of Almaty panel houses (informburo.kz, 20.03.2023) and houses in Cheryomushki, Boralday (Wikimedia Commons). Roof shape is per house: on the image the two halves of a pitched roof differ in brightness; on a sample of 28 houses about 25 are right. The courtyard side is estimated from roads, balcony glazing is random, window positions are typical. New houses of the same size (Sayaly, Zerdeli) also get into the list: the database has no construction year. Houses whose height is understated in the database down to three floors are skipped.

### Survey sheets

Imagery was downloaded in 2–3 km rectangles: `districts/sheets.json`, 105 sheets, names left over from the earlier division into zones. A sheet matters only for the build: imagery is downloaded, crowns found and ground computed by sheet. The first 14 sheets have a z19 image, the rest a coarser one (z18). Uninhabited mountains and distant gorges stay as the ordinary map.

### Road surface and markings

There is one source, `roads.py` (`district.py roads`, about a minute for the city); both `levels.py` and `zone_ground.py` take geometry from it. Afterwards `ground` and `cells` are needed: `zone_build.py` computes sheets in parallel and skips those whose input data did not change (fingerprint in `data/zones/<sheet>/ground.key`). A new input file for `zone_ground.py` must be added to `stamps()`.

- **Axes.** A line passes through OSM nodes along an arc. Nodes with a junction or crossing do not move; an exit leaves the road on a tangent; width changes between segments with a taper of up to 22 m.
- **Corners.** `corners()` in `zone_ground.py` fits into a kerb corner the largest arc that goes there (from 9 down to 2 m). The arc does not touch narrow lawns or houses.
- **Markings.** Adjacent segments of one street form a chain, so dashes stay in phase. Lines break at junctions and crossings, before a junction the dashed line becomes solid, between opposing carriageways without a lawn there is a double solid. Lane count is the `lanes` tag, otherwise by width. Width is a measurement from imagery: `roads_width.csv` (centre, 5 km radius) and `roads_sat.csv` (rest of the city), without one, the median of roads with the same lane count. Where the image confidently contradicts OSM, the lane count comes from the image; what was checked by eye is in `roads_fix.csv`, which overrides everything. Stop lines only at signalled crossings, arrows only from the `turn:lanes` tag. Yellow: zigzag at stops and zebra stripes (by the `zebra:bicolour` tag and within 150 m of schools, which is an assumption).
- **Dirt roads.** A road without asphalt is layer 11 in the cell file, on the map layer 6 with a fraction: 6 is asphalt, 5.55 dirt. The transition takes 12 m and the kerb fades out over it. A road counts as dirt if it has a surface tag or is a `track`; others without a tag are asphalt.
- **Wear.** The `wear.js` film lies over asphalt and paint and multiplies their colour. Age comes from `smoothness`; without the tag each street has its own invented one. Sliders: "Photorealism → Roads and ground".

### Two-level roads

`levels.py` parses OSM bridges and tunnels once for the city and writes `data/levels.json`; `zone_ground.py` removes raised and underground pieces from the ground, and `web/src/viaducts.js` and `web/src/underpasses.js` draw them.

Height is computed on the road graph: each node has one height, so a bridge, its ramps and streets meet without steps. 6 m over a lower road, 7.2 m over rails; if a bridge passes over another bridge, heights add up. The share of height at a point is the distance to ground divided by the distance to ground plus the distance to the top; ground is a lower road, an at-grade junction, a dead end or the end of a descent. The gradient limit is 8 %, up to 16 % for the lowest road. A sidewalk along a flyover takes its height; a separate footbridge gets stairs: from OSM, on the continuation of a path, or added. A street under a railway bridge dips down. Check: `python pipeline/levels.py -v` prints clearances under 5 m and crossings without clearance. If a flyover in OSM passes over nothing (the airport departures approach), its id is listed in `FORCE`. Clearances, gradients and depth are estimates. From afar, on the ordinary map, interchanges are flat. The exception is the airport departures flyover (`DECK`): its profile is set explicitly, and the parking and drives around it (`LEVEL0`) stay on the ground.

**A structure with its own profile** is `corridor.py`: Al-Farabi → the Eastern Bypass (VOAD) from Dostyk to the bridge over the Zharbulak. The bridge over Luganskaya, the tunnel under Kerey and Zhanibek Street and the second bridge follow one longitudinal profile given in metres, not relative to ground. `terrain.py` and `relief.py` adjust the surrounding terrain to it, `levels.py` writes `cuttings` (cross-sections) and `profiles` (line heights, used by `life.py`), and `web/src/cuttings.js` draws walls, a two-opening portal, barriers, sidewalks, markings, red-and-white islands and light. Heights were taken from 2024 Yandex panoramas, accurate to about a metre. If the profile changes: `terrain.py`, `relief.py`, `district.py roads`, `life.py`, `district.py ground`, `district.py cells`. `roads_check.py` does not know this structure: the `deck` mark at (5856, 3045) is false.

### Water and parks

A channel follows the bank outline from OSM; where there is none, the axis and width: the `width` tag, then the `RIVER` table in `zone_ground.py` (measured on the Esri image of 20 March 2026), then a typical value. A concrete channel with railings only for wide rivers in the city; higher up the gorges and along irrigation ditches the banks are low. Intermittent streams are not drawn.

Paths without the common lamps are set by `dark(tags,line)` in `districts/<district>/site/<sheet>.py`: dirt trails or a path with its own lamps in `extra/`. Distant city lights are built from the route graph and do not know this flag.

Benches, bins, tables, canopies, monuments, fountains, playgrounds, hedges, single trees and alleys come from OSM and are drawn by `web/src/furniture.js`. The playground equipment set is typical. Specific places are refined in `site.py`: `SQUARES`, `WALKS` (width, points), `PLAY`, `FIELDS`, `BASINS`, `PROPS`, `LAWNS`, `NO_TREES`; an example is Flow Park in `districts/bostandyk/site/alfarabi-west.py`.

The ground generator itself draws runways, taxiways, aprons and railway tracks; at stations the tracks are more detailed, in `extra/` (`NO_RAILS` in `site.py`).

### Trees

`zone_trees.py` combines three images of one sheet: summer (6 May 2025), spring (20–21 March 2026, no leaves yet) and autumn (September–October 2025). The surveys are shifted to each other in 220 m pieces. A crown is a blob for which both position and radius (1.2 to 5.5 m) are fitted; gaps inside continuous foliage are filled by gap size. Conifers are found directly on the spring frame. A tree on a sheet is `[x, y, height, radius, species]`; species is a number in `KINDS` (`zone_trees.py` and `web/src/forest.js`, same order): spruce, pine, thuja, broad, round, poplar, birch, willow, fruit. Height is computed from radius and species.

There is one forest on the map for all distances: 5.4 million trees, in the city crowns from imagery, outside it trees from OSM. `woods.py` puts them into `web/public/trees/`, 8×8 cells per file; `district.py cells` runs it. So when zooming in trees do not jump, only their shape changes.

In the mountains `woods.py` itself plants forest where imagery and OSM have none: a belt of Tian Shan spruce from 1550–1900 to 2850 m above sea level, with cuttings under ski runs and cableways. Run it again after `district.py cells`.

`trees.js` parses a file in a background thread; `forest.js` keeps all trees in one GPU table (`uTrees`) and gives meshes only indices. Up close selection is by 44 m pieces, farther by whole cells. There are six levels of detail (`LODS`; the first two are identical in ordinary themes), from leaf bunches to a tiny volume. The farthest is drawn in batches of 64 trees from tall to short: the farther, the fewer short trees remain (`THIN`, `END`). On a phone the table is smaller and the farthest files are evicted. The theme gives leaf colour; `tone` makes a species darker or lighter. A new species: a row in `KINDS` in both files, a rule in `kinds()` and the species count in `woods.py` and `trees.js`.

In "Photorealism" with "Foliage up close" on, shapes are replaced by crowns from `crowns.js`: cards with bunches of leaves or needles around an opaque core; the drawing (brightness, leaf tilt, opacity) is created on a canvas on first use. Up close (hero up to 0.028 m/px, near up to 0.115) deciduous trees are built on a skeleton: `skeleton` draws branches from the trunk to points inside the crown outline, `limbwood` turns them into wood, `canopy` hangs twigs with leaves on the ends; a spruce is assembled from boughs along branches (`spruce`). Each leaf's tilt breaks up light (`leafTilt`), bark is volumetric noise (`BARK_FRAG`), both fade out with distance. The core is visible only in gaps: without it everything behind the crown is shaded and a dense park costs noticeably more. Near pieces go first in the list. Downscaled copies of the drawing keep the leaf share, otherwise a distant crown thins out. For speed, cards on the far side of a crown are not drawn, and the shadow map gets the core (up close also half the cards). Settings are `env.foliage`.

### Accuracy

- Building outlines, road and bridge axes: OpenStreetMap (© contributors, ODbL). The mall, tower, residences and podium were checked by overlay on aerial imagery.
- Second-ring models: outlines from OSM, checked against the Esri image. Floor counts, window rhythm, arches and domes were judged by eye from photos on open maps; the photos were not copied into the project. Heights of the KazNU arch, masts and ski-jump in-runs are estimates: the in-run is computed from the terrain with a 34–35° slope.
- Crowns are found automatically: single bushes and shadows may end up as trees; in dense forest the split into trees is arbitrary.
- Species is a silhouette type, not a botanical species. Only conifers are reliably distinguished (green on the 20–21 March 2026 image). Spruce, pine and thuja are separated by size and shade, deciduous trees by size, summer brightness and autumn yellowness. Poplar is placed where narrow crowns stand in a row. In the mountains and where snow lay in March the spring image cannot be trusted: above 1850 m almost all trees count as Tian Shan spruce, from 1650 to 1850 m closed forest on non-south slopes, below that all are deciduous. Conifers are also not placed where the survey is strongly green-tinted (part of Turksib district at the city edge); the summer image in those groves is very dark and some trees are missed.
- The height of DENIZ PARK is approximate: about 53 m from aerial imagery, about 44 m from lean on satellite; the model roof is at 47 m.
- Tunnel depth and gradients, ramp cross-sections, channel depth and tree heights are estimates.
- Windows and balconies of neighbouring houses are typical: spacing and floor count follow the house data, not photos. Lamps, benches and fences are placed by rules.
- Tests: `node --test web/cells.test.mjs web/router.test.mjs`.

## Night light

`web/src/stage/lamps.js` lights the finished frame by depth: lamp light falls on ground, crowns and walls without three.js light sources. `cellbuild.js` supplies lamp positions with the cell (street lamps are placed automatically, one-off ones by `light()` from `extra`); strength and radius are `env.lamps`, settings are the "Night light" group in `modes/photo`. Which lamps light a frame is decided by scale (`NEAR`, `FAR` in `lamps.js`, m/px) and being in view, not by metres to the camera: with weak perspective the camera is kilometres away even up close. City-wide lights do not depend on cell loading: `streetlights.js` places them once, in the background over the road graph, the first time night is turned on. Lamp spacing, height and colour are there too, in the `LAMP` table shared with `cellbuild.js`. Where a cell has appeared (the `uSite` mask), city lights smoothly give way to its lamps; how lamps dim with distance is `DIM` in `lamps.js`. Signs, shop windows and light lines are model materials (`looks.js: SKIN`, `facade.js`), their strength set by `env.facade.signs`.

Cell lamps are visible only where there are detailed cells. There are none above the Shymbulak base, so mast light goes as a separate set, `stage.lamps.set`; a negative lamp size means "visible outside cells too". Building models may stand up to 8 cells beyond the edge of the detailed map (`near` in `district.py`).

Exterior building light is placed by `web/src/nightlights.js` during cell assembly: the `RULES` table sets spacing, strength, radius, colour and wall lighting by house use and area. The numbers were checked against night photos of Dostyk Plaza, MEGA and Esentai: mall walls are barely lit, the glass glows from inside (the "retail" flag is bit 8 in channel A of `uLook`, colour in `facade.js`), plus model signs and lines; a residential house has lit entrances, a private one a rare lamp. The same file varies street lamps (`vary`, `tint`): some are dimmer, a few are out, 650 m stretches are sometimes sodium (`amber`); where those really are is unknown. The sum of lamps is compressed in `stage.js`, so surfaces do not blow out. Randomness comes from coordinates, so lights do not change when a cell is rebuilt. This is a guess by house type; exact lights are set by `light()` in `extra`. Building light is marked by adding `HOUSE` to the lamp size and has its own slider (`env.lamps.house`). Lamps have no shadows, so a lamp does not light surfaces above itself, otherwise light would pass through walls onto roofs.
