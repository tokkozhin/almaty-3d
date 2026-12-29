# Films

A film is a `films/<name>.json` file. `web/film.mjs` renders it; output goes to `previews/films/<name>/` (not in git). Names of interface buttons below are given with their Russian labels.

```bash
node web/film.mjs check  films/almaty-утро.json        # jerks, fast turns, flights through buildings
node web/film.mjs sheet  films/almaty-утро.json 9      # contact sheet of 9 frames, seconds
node web/film.mjs still  films/almaty-утро.json 7.5    # one frame at full quality
node web/film.mjs draft  films/almaty-утро.json        # draft at 1280, 30 fps
node web/film.mjs render films/almaty-утро.json        # final H.265 10-bit; --prores for editing, --x265 halves the file size but is slower
```

`--from 3 --to 5` renders only that stretch, `--samples 32` changes the sample count. `render` and `draft` write the film in 2-second chunks and render only the missing ones: after an interruption rendering resumes, and editing the script re-renders only the chunks whose picture changed. Changing code or map data re-renders everything.

## The "Filming" (Съёмка) panel

The same file can be assembled on the map: start `map-dev` and open the "Съёмка" section (on a computer, not a phone). The panel saves `films/<name>.json` itself and picks up changes from disk every two seconds, so a person and an agent work with one file. If both changed it at once, the panel asks whose version to keep.

- Go to a second on the timeline, find a view, "Точка" (Point, P). "Записать пролёт" (Record flight) records your hand movement of the map and smooths it.
- The diamond next to a slider sets a key at this second; pressing again removes it. A red halo means the value is changed but not saved. "Записать всё изменённое" (Save all changes, K) sets all keys at once; "Автоключ" (Auto key) sets one on every change.
- Points, keys and the end of a shot can be dragged. Dragging the end with Shift stretches the shot together with its keys.
- Space plays, `,` and `.` step a frame back and forward, Delete removes the selection, ⌘Z undoes.
- "Кадр" (Frame), "Лист" (Sheet), "Черновик" (Draft), "Снять финал" (Render final) run `web/film.mjs`. Background blur and soft shadows are visible only there.

In the built `almaty.html` the film is stored in the browser. In "Экспорт в браузере" (Export in browser) choose Full HD (1920×1080) or TikTok (1080×1920). Both set 30 fps. Check the framing, press "Экспорт MP4", wait for it to finish and download the video. Keep the tab open. You need a browser that encodes H.264 through WebCodecs. JSON is downloaded separately.

In "Движение камеры" (Camera movement) set the braking at the end of a shot in seconds (`camera.brake`). "Очень плавно" (Very smooth) takes the last 6 seconds. At the start of that interval the camera picks up speed, then stops with zero acceleration. Total duration and light keys are kept. 0 disables the effect.

## Script

| Field | Meaning |
|---|---|
| `size`, `fps` | frame size and rate. `[3840,2160]`, `[2160,3840]` for vertical, `[3840,1608]` for wide |
| `samples` | samples per frame: 16 normally, 32 for fast motion and strong blur |
| `memory` | `true`: the frame is anti-aliased using previous ones, so `"samples": 2` is enough (use an even number, otherwise the picture shakes): 1.5 times faster than 4 ordinary samples, without shimmer or ghosting. Fine detail is slightly softer. With strong `dof` and in 4K check a stretch first |
| `shutter` | shutter angle: 180 as in cinema, 0 no motion blur |
| `date` | day of the shoot; determines the sun's path |
| `detail` | how many times earlier details appear, usually 1.4 |
| `theme` | `white`, a white model (default), or `map`; can also be set per shot |
| `set` | parameter values for the whole film |
| `shots` | shots in order: `name`, `sec`, `camera`, `set`, `keys`. Shots are joined by cuts |
| `title` | title |
| shot `notes` | requests to the agent: `[{"sec": 4, "text": "slower here"}]`, seconds from the start of the shot |
| shot `lock` | what must not change: `true` for the whole shot, `["camera", "photo.ev"]` for only these |

### Camera

Heights are metres above ground. A target is a building id (`"w250274801"`, middle of its height), a district view (`"esentai"`) or a point `[x, y, height]`.

- `{"move":"orbit","target":…,"radius":[620,380],"height":[230,120],"angle":[20,85],"lift":[10,80]}`: orbit, push-in, rise. `angle` is the side the camera stands on: 0 north, 90 east. `lift` raises the look-at point above the target.
- `{"move":"path","points":[{"at":[x,y,h]},…]}`: flight through points. Look direction: `"target"` always at the target; `"look"` on each point moves smoothly from one to the next; with neither, forward along the path (`ahead` is how many metres, `drop` how much lower). `"sec"` on each point sets the timing, otherwise speed is constant. Points with `at`, `look` and `sec` (as the panel writes them) may stand still; a single point is a static camera.
- `ease`: `soft`, `gentle`, `in`, `out`, `linear` or `[acceleration, braking]` as fractions of the duration.
- `"zoom":"dolly"`: dolly zoom; the target keeps its size while the background closes in.

### Parameters and keys

Any parameter is a number or keys `[[second, value, transition], …]`. Transition to the next key: `smooth` (default, no overshoot), `linear`, `hold`.

| Parameter | Changes |
|---|---|
| `lens` | lens, full-frame mm |
| `roll`, `shake` | roll in degrees; hand shake, 0…5 |
| `dof`, `focus` | blur, %; focus distance in m (default: the look-at point) |
| `time` | time of day, `"19:30"` |
| `sunAlt`, `sunAz` | manual sun: altitude and azimuth, degrees |
| `shadow` | shadow softness, degrees (0.27 in nature) |
| `photo` | strength of "Photorealism", 0…100: 0 is the white model |
| `photo.<key>` | any "Photorealism" setting: `ev`, `contrast`, `sat`, `warm`, `bloom`, `vig`, `gold`, `cover`, `wind`, `see`, `wlit`, `nlamp`, `snow`… The full list with limits is in `web/src/modes/photo/index.js` |
| `grow` | buildings growing out of a flat map, 0…1 |
| `iso` | isometry, 0…1: 1 is a view from far away without perspective, as in the normal map view. The size of the place in the middle of the frame does not change |
| `bright` | exposure of the whole frame, EV: also works on the white model, where `photo.ev` does not. For fades and flashes |
| `layer.<layer>` | layer on: `true` or `false`. Cars, people, cyclists and scooter riders (`layer.cars`, `layer.people`, `layer.riders`) are on by default in films. Density is set by `life.cars` and `life.people` (100 % by default) |

A wrong name or out-of-range value stops the render with a clear message.

### Text in space

In the "3D-текст" (3D text) panel, each text layer of a shot is added at the look-at point. Mountains and buildings closer to the camera cover its plane. Time is counted from the start of the shot. Example of the shot field:

```json
"texts": [{"text":"ALMATY","start":0,"end":3,"fade":0.7,"x":3100,"y":-30400,"z":5950,"angle":5,"width":24400,"weight":100,"spacing":14,"rise":1500,"color":"#26323e"}]
```

X and Y set the centre in map metres, Z the height of the centre in terrain coordinates. At zero angle the text faces north. Width and rise are in metres. During the first `fade` seconds the text rises and appears; during the last it disappears. `hidden` hides the layer. `whiteSky` keys from 0 to 100 control the white background behind the terrain.
