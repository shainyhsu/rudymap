# Rudy Map file for 步程試算 (Hike Time Estimator)

An unmodified copy of `MOI_OSM_Taiwan_TOPO_Rudy.pmtiles`, the Rudy Map (魯地圖, https://rudymap.tw) vector map of Taiwan, published on GitHub Pages for one use: "下載離線地圖" (Download offline map) in [步程試算](https://shainyhsu.github.io/class-hiking-calculator/) reads from it, by byte range, only the tiles around a route, so any route in Taiwan can be stored for offline use.

- Page: https://shainyhsu.github.io/rudymap/
- Version, size and SHA-256: https://shainyhsu.github.io/rudymap/manifest.json
- Map licence: [LICENSE.txt](LICENSE.txt) (Rudy Map licence, © 2016–2026 Rudy Chung)

Other apps and sites: please download Rudy Map from https://rudymap.tw, as its terms for apps ask (https://github.com/alpha-rudy/taiwan-topo#readme).

## How the copy is kept up to date

`.github/workflows/publish.yml` runs every Wednesday at 02:41 Taiwan time, on a push to main that changes the page, the licence or the workflow, and by hand (Actions → Publish the Rudy Map file → Run workflow).

1. HEAD on https://rudymap.tw/v1/MOI_OSM_Taiwan_TOPO_Rudy.pmtiles, with this tool named in the User-Agent, as the Rudy Map terms for apps ask.
2. If the size matches the published manifest.json, a weekly run stops here. rudymap.tw sends the file from several mirrors, and each gives the same file its own ETag and date, so the size is what tells a new version (a new version of the same size would be missed until the size changes).
3. A new version is fetched with one GET from rudymap.tw and kept in the Actions cache before anything else, so a failed deploy does not fetch it again. A republish of the same version takes the file from the cache, or from the published copy once the cache has expired (checked against its SHA-256).
4. The file is checked (PMTiles v3, every section inside the file, size as HEAD said), manifest.json is written (version, size, SHA-256, zoom levels, bounds, the official headers) and the site is deployed to GitHub Pages.

The .pmtiles file is never committed to the repository; it lives only in the Pages deployment. GitHub stops the weekly run in a public repository after 60 days without activity; then run it by hand or push a commit.

## Version history

Newest first. Times are Taiwan time (UTC+8). Also kept in [CHANGELOG.md](CHANGELOG.md).

- V1 | 2026-12-17 07:15 | First version: weekly copy of the official Rudy Map file with manifest.json, a short page and the map licence; a new version is told by its size, as the official mirrors give the same file different ETags.

## Licence

- `MOI_OSM_Taiwan_TOPO_Rudy.pmtiles`: Rudy Map licence (BSD style), see [LICENSE.txt](LICENSE.txt).
- Everything else (workflow, script, page): Copyright (c) 2026 Shainy Hsu. All rights reserved. See [LICENSE](LICENSE).
