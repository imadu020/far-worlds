# FarWorlds — Enhancement + SEO/Query Pass, 11 Dec 2026

Merged enhancement + SEO/query pass (owner's deep-review + six-axis standard).
Live GSC/Bing query data is **parked** (websites-account login unavailable), so
this pass used keyword/competitor research instead — stated honestly, no
Search Console figures are claimed anywhere below. Rank #1 is the aim, never
promised. All completions are agent-claimed awaiting Imad's rendered-eye verdict.

## Deep review (before building)
- Live site verified first: https://far-worlds.pages.dev/ → HTTP 200, matching
  the repo build (6,476 planets / 4,868 systems, NASA archive fetched
  7 Dec 2026). Prior deep review: REVIEW_8DEC.md; ads wired 11 Dec
  (ADS_WIRE_11DEC.md, website 6270517).
- Stranger test gaps found: explorer results dead-ended at "first 120" with no
  way to see more; compare picker was a 6,476-option `<select>` (unusable on
  mobile); no quick-start presets; no shareable filter URLs; planet pages
  gave raw units only (parsecs, kelvin) with no plain-terms context and no
  route into compare/travel/size; privacy page still said ads "may appear
  empty while setup is completed" after ads went live (fixed to the truth).
- SEO audit of all 6,493 pages: 0 duplicate titles/descriptions, canonicals +
  JSON-LD everywhere, sitemap 1:1 — but 3 titles >60 chars, list titles were
  label-style ("Nearest Exoplanets") instead of query-style ("Closest
  Exoplanets to Earth"), and the highest-intent queries in the niche had no
  page at all (below).

## Keyword / competitor evidence (web research, 11 Dec 2026)
Queries with clear search intent and ranking competitors, none of which
FarWorlds answered with a dedicated page:
- **"how many exoplanets have been discovered"** — orbitalradar.com,
  nasaspacenews.com, spaceosmosis.com, chart.ly all rank with count-by-year
  pages (same 6,476 figure). FarWorlds had the data but no count page.
- **"how long would it take to travel to Proxima Centauri b / exoplanet
  travel time calculator"** — onlycalculators.com, calcbee.com,
  calculator-cloud.com rank with calculators over a handful of preset
  planets. FarWorlds can do it for **all 6,476** with archive distances.
- **"exoplanet size comparison vs Earth / exoplanet calculator"** —
  calcbee.com, toolsrail.com, galaxyoftools.com (small preset sets).
- **"random exoplanet generator"**, **"closest/largest/hottest exoplanet"**
  (space.com listicles, Wikipedia extremes), **"most Earth-like exoplanet"**.
- Competitor gaps closed: full-archive coverage on every tool (rivals use
  presets/samples), honesty labelling (not measured / derived / estimate),
  compare + save with no account (already a FarWorlds win, kept).

## What was built / changed
New pages (genuine utility, SEO-complete, standard ad slots page-top 728 /
in-content 300 / page-bottom 300+Native, in sitemap):
1. `/how-many-exoplanets/` — the count answered up front (6,476 / 4,868
   systems), CSS bar chart + full table by discovery year with running
   total, by method, top-10 facilities, FAQ + Dataset schema. All computed
   from the archive snapshot at build time.
2. `/travel-time-calculator/` — any of 6,476 planets (type-to-search) or a
   custom distance; speed presets (Voyager 1 ~17 km/s, Parker Solar Probe
   ~192 km/s, 1%/10%/50% of c) + custom %c; Earth-frame, ship-frame
   (relativistic gamma), light-signal time; nearest-10 travel table;
   cruise-only caveat stated. `?planet=<slug>` deep links from planet pages.
3. `/random-exoplanet/` — uniform random pick from the full archive or a
   filtered pool (within 50 ly = 226; Earth-sized = 943; similarity ≥0.8 =
   38; recent), pool size shown before picking. No invented planets.
4. `/size-comparison/` — any planet drawn to scale beside Earth (SVG, true
   relative radii, 3px-minimum clamp disclosed), radius km, volume ratio,
   derived gravity/escape/density (null → "not measured").

Enhancements:
- Explorer: quick-filter presets (Nearest / Earth-sized / Most Earth-like /
  Hot giants / Newest / Clear), min-temperature filter, hottest sort,
  **Show more** pagination (120 at a time), no-results guidance,
  shareable `?q=` / `?method=` / `?sort=` URLs (+ WebSite SearchAction
  schema; method pages now link into the filtered explorer).
- Compare: type-to-search picker replaces the 6,476-option select; Earth
  reference column always shown; starter comparison links.
- Saved: **genuine CSV download** of the saved collection (own-result:
  file content = the saved planets, test-pinned). Smartlink stays UNWIRED:
  the URL is not in this repo (only placement 32792763) and keys/URLs are
  never invented — wire it only when the owner supplies the URL.
- Every planet page: rank badges (e.g. "#2 — Closest Exoplanets to Earth"),
  plain-terms context (size vs Earth, light-travel/travel time, orbit in
  years/hours), derived surface gravity row, °C conversion, travel-time row,
  and Compare / Size / Travel deep links. Sibling lookup now uses the
  system index instead of a full scan.
- Lists: query-led titles/descriptions with the archive's #1 named in the
  meta description and intro, rank numbers, light-year column, hottest list
  gains °C + method columns, ItemList schema.
- Homepage: query-led title ("Exoplanet Explorer — All 6,476 Confirmed
  Planets"), proof stats, tool cards, FAQ expanded (how many / closest /
  travel time). Design: pastel hero tint removed — white canvas, hard cyan
  #00E5FF rule/fills, deep teal #006064 text (cyan-on-white fails contrast),
  cyan top-border cards, 44px preset pills, reduced-motion kept.
- Head: theme-color, og:image:alt. Privacy page corrected (ads are live).
- Ads: `assets/js/ads.js` **byte-untouched** (git diff = 0 lines); no
  Popunder/Social Bar; one Native per page via the existing page-bottom slot.

## Verification (own-result)
- `python3 build.py` → 6,497 pages (incl. 404), sitemap 6,496 URLs.
- `node tests/explorer.test.mjs` → **57/57 pass** (21 new: travel maths
  Proxima 42.4 yr at 10% c, gamma, speed ≥c rejected, Voyager ~75k yr;
  size/gravity/volume; random pool counts; CSV content; new pages'
  canonical/slots/sitemap; presets; compare picker; rank badges).
- Independent Python recomputation matched the shipped JS exactly:
  nearest ≤15.33 pc = 226, Earth-sized = 943, hot giants = 761, 2026 = 386,
  Transit = 4,801, TRAPPIST-1 search = 7.
- Full-site audit after build: 6,497 pages, 0 duplicate titles/descriptions,
  0 titles >60 chars, 0 descriptions >160, 1 H1 per page, all JSON-LD parses,
  0 broken internal links.
- Local serve: homepage + 4 new pages + compare/saved/list/planet/sitemap/
  robots all HTTP 200. No live-browser/device pass was available in this
  lane — rendered-eye verdict and a real-device tap remain owner-owed.
- Halal scan: astronomy only; the only "astrology" mentions are the explicit
  "not astrology" statements. Random pick is a discovery shuffle — no
  stakes, no prediction, no dice/gambling framing.

## Top how-to queries for the tutorial-video lane
1. "how many exoplanets have been discovered" → /how-many-exoplanets/
2. "how long would it take to travel to Proxima Centauri b" → /travel-time-calculator/
3. "how to find the closest exoplanet to Earth" → /lists/nearest/ + explorer preset
4. "how big is TRAPPIST-1 e compared to Earth" → /size-comparison/?planet=trappist-1-e
5. "how to compare exoplanets with Earth online free" → /compare/

## Deferrals / owed
- GSC/Bing query data: parked until the websites login is available; then
  re-target titles from real queries.
- Smartlink: unwired until the owner supplies the URL (genuine CSV download
  now exists to hook it to, standard pattern only).
- Data freshness: snapshot dated 7 Dec 2026 everywhere; refresh = re-run
  `tools/build_data.py` + `build.py` (CHAIN_OWED #10).
- Habitable-zone/orbit diagrams: still impossible truthfully from this
  snapshot (no stellar luminosity / semi-major axis) — not faked.
- Owner-owed: rendered-eye verdict, physical-device pass, post-search
  first-click Save confirm (from REVIEW_8DEC.md), GSC/Bing/GA4 chain.

Commit / live URLs / IndexNow: recorded below after push.

## Shipped
- Commit `f84e4eff` on `main` (push verified: ls-remote == local HEAD).
- Live-verified HTTP 200 with new titles/content: `/`,
  `/how-many-exoplanets/`, `/travel-time-calculator/`, `/random-exoplanet/`,
  `/size-comparison/`, `/compare/`, `/saved/`, `/lists/nearest/`,
  `/planet/proxima-cen-b/`, `/sitemap.xml` (6,496 URLs).
- IndexNow: all 6,496 sitemap URLs submitted to api.indexnow.org in 7
  batches — HTTP 200 on every batch (first single-request attempt dropped
  the connection; batched retry succeeded).
