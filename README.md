# Wave Breathing

A static guided practice: an Introduction, then six parts (Posture, Breath, Mantra, Visualization, Integration, and Compassion and Thanks), with a choice of environment and avatar.

## Working copy and local preview

- **Working directory:** `~/Desktop/kriya1_wb`
- **Start:** `python3 launch.py`, or `python3 launch.py --no-open` for agents. Running the command again reuses the same server.
- **App:** http://127.0.0.1:8766/app/
- **Tests:** `node --test tests/*.test.js`

## Entry point and source of truth

`public/index.html` is the app and is edited by hand. It loads `chooser.js`, `chooser.css`, `practice.css` and `environment.js` from the same folder. Keep those files, plus `environment-layouts.js`, at the top of `public/`. Details are in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Active assets

- Avatars: `public/assets/avatars/` (Man, Woman, Boy and Girl stills and frames as WebP, and their PNG thumbnails). `index.html` names figure art by `female-*` slot, and `chooser.js` resolves each slot to the chosen avatar's file. The `female-*.svg` files are never downloaded.
- Environments: `public/assets/environments/<scene>/` (`day.webp`, `night.webp` and JPEG thumbnails)
- Other practice art: `public/assets/grove-v1.webp`, `babaji-mountain-v1.webp`, `mantra-arrow.png`, `share-preview-v1.png` (link preview)
- Full-size originals of every re-exported image: `source/asset-originals/` (same paths as under `public/assets/`). `python3 source/asset-tools/export_runtime_webp.py` rewrites the deployed WebP copies from them.
- Runtime and fonts: `public/assets/preview-bundle/`

Every file's size, transparency and roles: [docs/ASSETS.md](docs/ASSETS.md). How to add or replace an avatar or environment: [docs/EDITING.md](docs/EDITING.md).

## Do not regenerate

`public/index.html`, `public/assets/figures/`, and the other files the legacy pipeline wrote must **not** be regenerated. The Python scripts in `source/legacy-generators/` built the September 2026 page and would overwrite the current app with it. They are locked by a guard. See `source/legacy-generators/README.md`.

## How the folders relate

| Folder | Role |
| --- | --- |
| `public/` | The app as served locally and published by Netlify (publish directory `public`, no build). Also holds `figure-review.html`, an artwork review page for the registered figures. |
| `source/legacy-generators/` | Inactive generator pipeline. It produced earlier versions of `public/`. |
| `reference/` | Original exports and supplied artwork the generators read from. Not served. |
| `archive/` | Superseded pages (the last generated page and three early variants) kept for recovery |
| `docs/` | Architecture, asset manifest, editing guide, the 2 Nov 2026 audit with screenshots, and historical deployment notes |
| `tests/` | Checks of `environment.js` and the practice's progress rules, run against the shipped files |

## Loading

The opening screen loads only what it shows: the place thumbnails, the avatar icons, and the chosen scene and figure. Every image and video in the practice template carries `data-lazy-src`, `data-lazy-href` or `data-lazy-poster` instead of a real source, because the browser parses `<x-dc>` as live HTML before the runtime renders it. After Begin, `mediaFor(i)` in `index.html` lists what step `i` shows (for the chosen avatar only) and `window.waveLoadMedia` in `chooser.js` sets the sources: the current step first, then every other step in order. Picking a figure on the opening screen prefetches its first posture step.

Caching (`netlify.toml`): `assets/preview-bundle/*.js` and `*.woff2` are cached for a year as immutable, because each file has a unique ID name and is never edited in place. Other assets keep their names when they change, so they are cached for an hour. Give a changed asset a new file name or `?v=` anyway, so the change shows up immediately.

## Publish

Netlify deploys GitHub branch `main` with publish directory `public`. Experiments stay on branches. Don't overwrite the production baseline with an unverified export. `docs/DEPLOYMENT.md` records the 15 Sep 2026 release and is historical. Don't commit credentials or local caches.
