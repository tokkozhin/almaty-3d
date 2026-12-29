---
name: filming
description: Shooting films and flyovers over the city. Use for any request to make a video, clip, flyover, orbit, cinematic, advertising frame, day-to-night transition, or to finish a script from films/. A script is JSON; a frame-by-frame 4K render is one command.
---

# Filming

The script language and commands are in `films/README.md`. Read it first.

## Procedure

1. Open `films/<name>.json` if it exists: do not change anything under `lock`; carry out the user's `notes` and remove the completed ones. The user assembles the film in the "Filming" ("Съёмка") panel and sees file edits at once: re-read the file from disk before writing. Start a new film from `films/almaty-утро.json` as an example.
2. Building coordinates and ids: `district.py find <district> [word]`.
3. `check`: there must be no remarks.
4. `sheet` with 9 frames and look at them. Edit until every frame is good on its own.
5. `draft --from … --to …` on a difficult stretch: turns, light changes, details appearing.
6. `render` in the background: 4K at 16 samples takes a little over a second per frame (M3 Pro). Faster: `"memory": true` and `"samples": 2`. Do not run two renders at once: there is one GPU.

## What makes a good shot

- One movement per shot. An orbit with a push-in is already two; a third is too many.
- Height 60–250 m, lens 24–50 mm. Below 24 mm buildings lean.
- Turn up to 10° per second, shot of 6–12 seconds.
- Light: sun to the side of or behind the camera, 2–10° above the horizon. Sunset time depends on `date`: in June the sun sets around 19:35 and city lights come on right after.
- With keys on `photo.ev`, set `photo.auto: 0`, otherwise auto exposure fights them. Towards night raise `ev` to 1–1.5.
- Do not cut off the top of the main building: use `lift` or a larger `radius`.
- Run the time of day as one smooth segment. More than 10 minutes per second makes shadows visibly race.

## Transitions

- Day → night: keys `time`, `photo.ev`, `photo.wlit`.
- Model → reality: `photo` from 0 to 100 within one shot.
- The city grows: `grow` from 0 to 1.
- From isometric to flight in one shot: `iso` from 1 to 0, `photo` from 0 to 100 over the same stretch and a `bright` flash in the middle to hide the moment colours switch on.
- Roll towards the turn, up to 12°, level out by the end of the shot.
- Rack focus: `dof` 40–70 and `focus` keys.
- Overexposure at a cut: `photo.ev` up to 3 at the end of a shot and down from 3 at the start of the next.
