# 3D map of Almaty

All of Almaty and the surrounding mountains in the browser: terrain, buildings, roads, trees, metro, cars and people, day and night views. Three.js + Vite; Python scripts prepare the data. The build produces a single HTML file that opens without a server.

**Live map: https://almaty-3d.tokkozhin.workers.dev**

![Kok-Tobe TV tower](docs/screenshots/koktobe.jpg)

| ![Ascension Cathedral and Park of 28 Panfilov Guardsmen](docs/screenshots/hero.jpg) | ![Rozybakiyev Street](docs/screenshots/street.jpg) |
|---|---|

The interface of the map is currently in Russian.

## Running

Requires Node.js 20.19+ or 22.12+.

```bash
npm --prefix web ci
```

```bash
npm --prefix web run dev
```

Open http://localhost:5199. To build `almaty.html` (about 200 MB):

```bash
npm --prefix web run build
```

Tests:

```bash
npm --prefix web test
```

## What is inside

| Folder | Contents |
|---|---|
| `web/src/` | the viewer: city by cells, modes, metro, routes, film studio |
| `web/public/` | prepared map data (generator output, do not edit by hand) |
| `districts/` | city districts: building models in Python and one-off details |
| `pipeline/` | data preparation: build steps, source downloads, road tables |
| `films/` | film scripts |

The full design is in [ARCHITECTURE.md](docs/ARCHITECTURE.md). The queue of buildings to detail is in [LANDMARKS.md](docs/LANDMARKS.md).

## What does not work yet

A clean clone can view, build and test the map. **Models and ground cannot be regenerated:** that needs the data in `data/` and `dataset/` (several gigabytes), which is not in the repository. The download scripts are in `pipeline/`, but a full build from scratch has not been verified.

## Contributing

Report problems and send fixes through Issues and Pull Requests. Useful help: inaccuracies on the map (with an address and a source link), interface bugs, a reproducible data download. Do not add photos or other people's material to the repository.

## Licences

Code: [MIT](LICENSE). Map data: [terms of the sources](DATA_LICENSE.md), non-commercial use only.
