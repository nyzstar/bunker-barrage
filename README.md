# Bunker Barrage

3D turret-defence browser game (three.js, single HTML file). Hold the bunker against waves of trucks, tanks, helicopters and bosses.

Live: [bunker-barrage.vercel.app](https://bunker-barrage.vercel.app) · [itch.io](https://sophiegame.itch.io/bunker-barrage) · CrazyGames

## Layout

| Path | What |
| --- | --- |
| `src/index.html` | The whole game. Open it in a browser to play locally (no SDK). |
| `src/three.min.js` | three.js, served locally |
| `assets/web/` | Share image and favicon for the plain-web build |
| `tools/build.py` | Builds `dist/crazygames`, `dist/poki`, `dist/web` plus a zip each |
| `tests/smoke.py` | Boots a build headless on desktop and phone sizes, starts the campaign, fails on any page error |

## Build and test

```
python3 tools/build.py            # all three targets
python3 tests/smoke.py web crazygames poki
```

Targets differ only in the `<!-- portal:head -->` line: which SDK loads (CrazyGames, Poki or none) and the page meta tags. The game detects the SDK at runtime. Upload `dist/<target>/` files (not the zip) to CrazyGames; the zips are for Poki and itch.io.

Vercel builds `web` on every push to `main`. Other branches get preview deployments.

Dev panel and test hooks: add `#dev` to the URL.

## History

Commits up to `v12.2` were backfilled on 10 Dec 2026 from the release builds that were kept, one commit per release, tagged `v1`–`v12.2`. Edits between releases were not kept, `v7` is missing, and the three Arc Defense prototype commits have approximate dates. From here on, every change is a normal commit.
