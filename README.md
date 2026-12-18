# FarWorlds

Free exoplanet explorer over the **complete NASA Exoplanet Archive**: search
and filter every confirmed exoplanet, open planet detail pages, use curated
lists computed from the data itself, compare up to 3 planets side by side,
keep a saved collection (with CSV export), get a deterministic planet of the day,
check how many exoplanets exist by year/method/telescope, calculate travel
time to any planet, draw any planet to scale beside Earth, pick a random
real exoplanet, and read plain-English guides: [What is an exoplanet?](https://far-worlds.pages.dev/what-is-an-exoplanet/)
and [Proxima Centauri b — closest exoplanet, habitable? travel time](https://far-worlds.pages.dev/proxima-centauri-b/)
with a speed picker (18 Dec 2026, fleet slot 37). Live: https://far-worlds.pages.dev

- Colour: **#00E5FF** (hard cyan) on pure white — FarWorlds' own fleet colour.
- **This is an astronomy site** (real planets, real measurements) — not astrology.

## Data — the moat, with its record

- Source: **NASA Exoplanet Archive** (operated by Caltech-IPAC), table
  **Planetary Systems Composite Data** (`pscomppars`).
- Fetched: **18 December 2026** via the archive TAP service:
  `https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+*+from+pscomppars&format=csv`
- **Rows fetched: 6,488** — all 6,488 rows were baked into the site dataset
  (`assets/data/planets.json`, ~1.3 MB; counts also recorded in
  `assets/data/meta.json` and on the site's Data Sources page). The 80 MB raw
  CSV (`tools/pscomppars.csv`) is kept out of git; re-fetch and re-run
  `python3 tools/build_data.py` to refresh.
- Fields used: `pl_name`, `hostname`, `sy_snum`, `sy_pnum`, `disc_year`,
  `discoverymethod`, `disc_facility`, `pl_orbper`, `pl_rade`,
  `pl_bmasse` (falling back to `pl_masse`), `pl_eqt`, `sy_dist`, `st_spectype`.
- Missing archive values are shown as **"not measured"** — never estimated or
  filled in. The single exception is the Earth-similarity estimate (radius +
  equilibrium temperature only), labelled everywhere as *a rough
  size-and-temperature similarity estimate, not a habitability verdict*.

## Pages & detail pages

- Build: `python3 build.py` → **6,511 pages** (incl. 404) + sitemap.xml (6,510 URLs) + robots.txt.
- **Detail pages: every planet has one.** Until 8 Dec 2026 a cap generated
  pages only for the 1,500 most complete records while the explorer linked to
  all 6,476 — the Largest top-5 and the planet of the day 404'd. The deep
  review that day (REVIEW_8DEC.md) removed the cap: all 6,488 planets get a
  page, with unmeasured fields shown as "not measured".
- Curated lists (nearest, largest, smallest, hottest, most recent, most
  Earth-like by the labelled estimate, multi-planet systems) are computed by
  the build from the data — never hand-picked.

## Engine & tests

- `assets/js/explorer.js` — filter/sort/similarity/planet-of-the-day/saved
  logic (pure core exported for Node) + browser UI. All searching, comparing
  and saving runs in the visitor's browser.
- Verify: `node tests/explorer.test.mjs` — **63/63 checks pass** (dataset
  integrity: baked count = fetched CSV count, no NaN/undefined names; filter
  logic on a fixture; similarity 0–1 bounded, Proxima Cen b = 0.86 and
  TRAPPIST-1 e = 0.94 rank sensibly; planet-of-the-day deterministic;
  detail-page count matches the cap rule; ads config wired to website
  6270517 and the genuine-download hook inert).

## Ads

Fleet Adsterra slot pattern (page-top 728×90, in-content 300×250, page-bottom
300×250 + Native). Wired 11 Dec 2026 to Adsterra website 6270517 — see
`ADS_WIRE_11DEC.md`. The Smartlink placement stays unwired: `ADS_CONFIG.smartlink`
is empty and `noteGenuineDownload()` is inert. (A genuine CSV export of the
saved collection was added 11 Dec 2026, but the Smartlink URL itself is not in
this repo — only placement 32792763 — so nothing was invented or wired.) **No popunder, no social bar — ever.**

- Assumed production URL: https://far-worlds.pages.dev (confirm at Pages
  creation; if the project name differs, update `BASE` in build.py and rebuild).
- IndexNow key: `0e161d367e5cb0478f8d455e7de99ad5` (key file at repo root).

Launch-chain steps still owed: see `CHAIN_OWED.md`.
