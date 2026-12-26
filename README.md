# hollowmoon.io

Static site for Hollow Moon. No build step: the files here are what gets served (GitHub Pages, like halftab-site).

- `index.html`, `privacy/`, `support/`, `404.html`, `styles.css`
- `app-ads.txt` is required by AdMob and must stay at the site root.
- `CNAME` sets the primary domain. hollowmoon.space should redirect to it at the registrar.
- `assets/` is generated from the game's art pack:
  `python tools/build_assets.py <HollowMoon>/Assets/Resources/Art .` (needs `pip install fonttools`).
- `assets/shots/` are captures from the game's `MarketingShotsTest` (kept in `hollow-moon-planning/store-assets/raw`): `outpost` and `storm` are upright, `dive` and `levelup` are sideways because dives play in landscape.

At launch: swap the "Coming soon to iPhone and Android" text in `index.html` for the App Store and Google Play links.
