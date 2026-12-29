---
name: modeling
description: An economical algorithm for 3D modelling of Almaty buildings. Use for any modelling request — "do some modelling", "make a house, residential complex, block, district", "improve the facades", "add detailed models", "continue the buildings", "run the pilot" (in any language). Sources are the satellite image together with the Yandex panorama. One command prepares a card, similar houses are made by one generator, only unique buildings are done one by one.
---

# Modelling buildings and places

The unit of work is a group of similar houses and one generator for it. A separate file for one building is only for unique architecture. No paid APIs and no new dependencies. Geometry rules, `done()`, places and views are in `CLAUDE.md`.

## What to do on request

- An ordinary five-storey block is already drawn by a shared template (`web/src/series.js`, list `districts/series.json`): do not model it individually, improve the template.
- A place is named: work on it by the steps below.
- No place is named: take the next one from [docs/LANDMARKS.md](../../../docs/LANDMARKS.md) or suggest a block.
- Do not take a large volume at once: one group → measurements and a before/after comparison → stop. The next block comes after the user has seen the result.

One executor works. Subagents only if the user asked, no more than two: they study references and look at renders. One of them changes files, builds and indexes.

## 1. Preparation

1. `git status -sb`. If another session is still working in this folder, wait for it: model builds and indexes are shared. Do not touch other people's changes.
2. Find ids: `district.py find <district> [word]` searches by building name; by address: `grep '"street": "Жетысу 1-й' dataset/buildings.geojsonl | grep '"house": "36"' | cut -c1-600`.
3. Cards for all the houses you need, in one command:

```bash
.venv/bin/python pipeline/brief.py <id> <id> …
```

The result is in `previews/brief/<id>/`: `card.json` and `view.jpg` (image with outlines). The folder is not in git and cards are cheap, so just regenerate them. Do not collect this information by hand.

| In the card | What to do |
|---|---|
| `status: ok` | continue |
| `status: modeled` | a model exists (`covered_by`). Keep it; note any height mismatch with the database in the report |
| `status: hidden`, `geometry`, `missing` | skip, put the reason in the report |
| `decision` | already decided: do not search for photos again, do not overwrite the entry. If the house is taken into work and the entry has no `night` field, look only at the night view and add it |
| `candidates` | houses of similar size without a model. Only candidates |
| `satellite_status` not `ok` | no image: do not invent the roof shape |

## 2. Sources: satellite and panorama together

For any place (building, courtyard, square) always look at **both** surveys first. The satellite gives the position: outline, roof, lawns, shadows, layout. The Yandex panorama gives the look: facade, materials, floors, windows, shape of trees and small objects. Either one alone goes wrong: the Esentai pilot made from satellite and night photos did not look alike and was fixed in one pass from the panorama.

### How to view a panorama

1. The link is in the card (`panorama`) or from `pipeline/pano.py link <id>` (`pano.py link X Y heading pitch` for a point). Open it in the built-in browser, wait about 5 seconds, take a screenshot. The panorama turns to the point by itself.
2. Check that it is the right building: the blue number on it, a plaque on the wall, the position on the map below. The year is shown in the top right corner, where it can also be switched. Record it.
3. Walk around the building by changing `panorama[direction]=heading,pitch` and `panorama[point]=longitude,latitude`. See each visible side from at least one point, important ones from two. Points of one place may be from different years, some at night: take a recent daytime one for the look and note the night ones for the light list (below).
4. If an ordinary map opens without a panorama, there is none nearby (some courtyards and outskirts). Do not retry; go to the fallback sources.
5. Before modelling, write a list: what stands there, how many, made of what, what colour, how it differs from the current model. Do not carry over temporary things (cars, people, umbrellas, decorations).

### Freshness: when to also search Google Images

The goal is to model from the most current data. Treat a survey as old if at least one holds:

- the Yandex panorama is more than two years old or there is none nearby;
- the year of the Esri image is unknown or disagrees with the panorama: construction, a different roof, a new or demolished block, a remade courtyard;
- another source (developer page, news, photo) mentions renovation or construction later than the survey date.

Then, before modelling, search for the building in Google Images (by name or address) in the built-in browser and pick the most recent photos. Check that they show this very building, not a developer's render or the view before renovation. Record the year of each source used where it is shown. If sources disagree, trust the newer one rather than the familiar one: take the look, materials and courtyard from it. An old image is good only for what has not changed. If freshness is not proven by a date, say so ("year unknown"). If Google does not open, has no suitable photos or asks for verification, do not work around it: note it in the report and move on.

Photos from search, like Yandex panoramas, are only for looking and measuring: do not save, download or overlay them. Outlines still come from OSM, project imagery from Esri.

### Night view: where the light sources are

Do this for every place together with the day view, before modelling. By day you see where the lamps stand, by night which of them are on and what they light.

1. Find night or evening imagery: other years and neighbouring points of the Yandex panorama, then photos from the fallback sources. Check that it is the same building and not a render; record the year. Holiday illumination is temporary, do not carry it over.
2. On the daytime panorama mark the fixtures themselves: poles, wall lamps, floodlights on the roof and in the lawn, strips under the cornice, lamps under canopies, signs.
3. Write the light list separately from the object list:

| What to record | Example |
|---|---|
| source and position | floodlight in the lawn, 1 m from the wall; 4 m lamp post at the entrance |
| where it shines and what it lights | up a column; a 5 m patch on the paving; a tree crown from below |
| colour and strength | warm, cold, coloured; brighter or weaker than nearby street lamps |
| what glows itself | shop window, sign, cornice line, glass from inside |
| what stays dark | upper floors, side facade, roof |

4. Carry it into the map with the right tool:

| On site | Made with |
|---|---|
| sign, light line, shop window | model material: `SIGN_W/O/B/R`, `LIGHT`, `SHOP` |
| lamp, floodlight, lighting of a wall, column or crown | `light(x, y, z, radius, r, g, b, lamp size)` in `extra/<place>.js`; `z` includes the terrain (`gz(x, y) + …`), size `0` shows only the light without the lamp. Example: `districts/bostandyk/extra/esentai.js` |
| ordinary street lamp, lamp at an entrance | nothing: the general rules place them (`streetlights.js`, `nightlights.js`). Do not add a second one |

Lamps cast no shadows and do not light surfaces above themselves: to light a wall, place them along its height, not one at the ground. The general rules guess from the building type; if they clearly differ from the night view, note it in the report instead of changing shared code for one place.

If there is no night imagery, keep the general rules, add only what is visible by day (signs, shop windows, fixtures) and mark it "night: estimate". Do not add invented lighting.

### How to measure

Yandex camera positions are off by several metres, so first refine the position using 3–5 objects visible both there and on the satellite (bench, lawn corner, building corner), in different directions:

```bash
.venv/bin/python pipeline/pano.py fix 76.928610,43.219184 340/-8:260,440=2966.2,1954 …
.venv/bin/python pipeline/pano.py at 2971,1950.1,1.66,0.9 340/-8:628,383
.venv/bin/python pipeline/pano.py high 2971,1950.1,1.66,0.9 305/5:838,207=2954.4,1981
```

`fix` gives where the camera stood and the remaining error, `at` the position of an object on the ground, `high` the height of a top above a known place. `--size` is the size of the panorama itself in the screenshot. At 5–15 m from the camera the error is 1–2 m, further and on slopes it is larger; if `fix` reports more than 3 m, pick other reference points. Check repeating sizes (spacing of windows, frames, poles) against the facade length from OSM.

### Checking likeness

Shoot the model from the same point and compare it with the panorama screenshot using the list from step 5:

```bash
node web/bench/run.mjs http://localhost:5201/ <name> pano X,Y,h,correction 126.7/13 340/-8
```

Frames are `previews/bench/<name>-1.png` and onwards. `pano` mode shoots day only. Day and night from one point (1260 is 21:00 in minutes; `X,Y,h` and the corrected heading come from `pano.py fix`):

```bash
node web/bench/run.mjs http://localhost:5201/ <name> eval "await b.prepare();for(const [n,t] of [['day',780],['night',1260]]){b.sun('2026-12-26',t);await b.eye('<name>-'+n,X,Y,h,heading,pitch)}"
```

Check the night frame against the light list: every source in place, patch of the right size and colour, dark stays dark, light does not pass through walls, no double lamps. Light depends on "Photorealism": `b.prepare()` turns it on; by hand, enable the mode and set a time after sunset.

Fix large things first: silhouette, facade material and colour, ground surface, then objects and light. Then check the same spot from 20 m height by day and night.

### Rules

- Panorama frames are only for looking and measuring: do not save them into the project, download in bulk or overlay them on the model. Before commercial use, check Yandex's terms.
- What is visible in no survey is an "estimate", not a fact. An old panorama confirms the building but not signs, colour after renovation or courtyard furniture: check against a recent satellite image.
- If something could not be opened (login, "I am not a robot" check), tell the user; do not work around it.

### Fallback sources

When there is no panorama, it is old, or trees block a side:

| Building | Where to look |
|---|---|
| Modern residential complex | [Korter](https://korter.kz): construction photos, floors by block. Check address, block and date; do not apply one block's floor count to the whole complex |
| Landmark | [Wikimedia Commons](https://commons.wikimedia.org): search by name and category, not coordinates |
| Standard-series building | one photo search by address and a check of a second block of the same group |

If a site does not open or asks for login, do not retry; move on. Do not use 2GIS. Krisha and Kn gave no results when checked on 25.12.2026. For old imagery also search Google Images (section "Freshness").

Do not shift an outline to match the roof: on the image it is displaced by the shooting angle. The mosaic version date is not the date of the shot.

**If a facade is not confirmed by a view tied to the address, the building stays with generic generation.** Record the reason and move on. Do not present guesses about balconies and windows as facts; do not make an exact model from a match of dimensions alone.

## 3. One template per group

1. From `candidates` pick houses whose entrance orientation, open ends, window axes and loggias match. Keep one house aside to check the template independently.
2. Look at existing techniques: `districts/kits/` (for example `abay.py`: `house`, `bays`), `pipeline/zonetools.py`; example of a group: `districts/bostandyk/models/alfarabi_housing.py`.
3. One file `districts/<district>/models/<group>.py`: a function and a list of parameters by id. Each house has its own outline, rotation and height. No copied code, textures or own colours; mark glass and metal with materials (`glazing`, `made`, the rule in `CLAUDE.md`).
   Colour is the basis of the look, so do not force a house into the nearest existing one; add a new one: `districts/<district>/walls.json`, `colour: {source, accent, ids}`; `accent` is the second colour of the house, `with made(ACCENT)` in the model. Then run `pipeline/looks.py` and compare with the panorama: in sunlight paint looks brighter than in the table. The wall palette is limited (see `pipeline/looks.py`).
4. Move a function to `districts/kits/` only when a second district needs it. That is shared code: a separate commit.
5. Record decisions next to the code in `districts/<district>/models/<group>.sources.json`. Also record skipped houses so they are not searched again (`brief.py` reads this file):

```json
{"template": "house9", "houses": {
  "w47427218": {"status": "confirmed", "source": "https://yandex.kz/maps/…", "year": 2024, "date": "2026-12-25", "seen": "what is visible and from which side", "night": "light sources and what they light; link and year, or \"estimate\"", "orientation": "entrances face north", "note": ""},
  "w47427239": {"status": "skipped", "source": "", "date": "2026-12-25", "seen": "", "note": "no photo tied to the address"}
}}
```

## 4. Acceptance

1. `.venv/bin/python district.py models <district>/<group>`, then `district.py check` and `node --test web/cells.test.mjs web/router.test.mjs`.
2. A frame from the panorama point next to the panorama itself: what matches, what does not. The same at night against the light list. Identical views before and after in the `white` and `map` themes, cell seams, no console errors, `city.stats()` and `city.detailStats()`. Aim for 2–20 thousand triangles per building, closer to the lower bound for series houses.
3. Report: how many candidates, how many confirmed and skipped and why, where the night light came from (imagery with year, or estimate), time for preparation and manual checking, triangles and size of models, what needed exceptions.
