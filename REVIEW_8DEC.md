# FarWorlds — Deep Review + Masterpiece Pass, 8 Dec 2026

Programme #32 (owner's deep-review standard: inventory → stranger walk →
"your own result" test → competitor comparison → six-axis build).
Method: four parallel review workers (data audit, real-Chromium stranger
probe, competitor research, SEO/live-parity audit) + coordinator fixes and
an independent post-fix Chromium re-probe (24/24 pass). Repo tests: 36/36.

## Phase 1 — Deep review

### Inventory (all counts verified against the data)
- 6,476 planets / 4,868 systems — homepage and FAQ claims reconcile exactly.
- Data pipeline is **byte-faithful**: an independent re-implementation of
  `tools/build_data.py` reproduced `planets.json` field-by-field for all
  6,476 rows × 14 fields with **zero mismatches** (incl. the pl_bmasse →
  pl_masse fallback order, proven on 263 rows where the columns differ).
- All 7 computed lists (nearest, largest, smallest, hottest, most-recent,
  most-earth-like, multi-planet systems) match independent recomputation —
  membership, order and every cell, 50/50 rows each.
- 29 sampled detail pages: 348/348 fields match the data.
- Live site was byte-identical to the local build (no drift).

### Your-own-result test (headless Chromium, real UI)
- Filters (Transit × 2015–2020 × ≤20 pc × measured-only) returned **21** —
  exactly the independently recomputed set, name for name.
- Sorts verified against the data: Largest top-5 and Most-Earth-like #1
  (Teegarden's Star b, 0.98) are the data's true tops.
- Compare numerics exact (incl. similarity to 2dp); saved flow + persistence
  exact; zero console errors anywhere.

### Release-blocking defects found
1. **Explorer cards and the Planet of the Day linked to pages that don't
   exist.** Only 1,500 of 6,476 planets had detail pages, but every card
   linked to `/planet/<slug>/`. Probe: 7 of 20 sampled card links 404'd —
   including the **entire Largest top-5** and that day's Planet of the Day
   (Kepler-1182 b).
2. **Compare table showed "NaN"** for Host star, Discovery method and Star
   type on every planet — the display formatter rounded strings.
3. **Mobile: list pages scrolled sideways** — the 572px data tables had no
   scroll treatment (document width 596px at a 360px viewport).
4. **Touch targets under 44px:** nav links 39.9px, Save buttons 31px,
   card Compare links 19px, compare remove (×) 20×13.8px.

### Other defects found
- Discovery-method dropdown listed **every method twice** (static options
  with counts + the same methods appended again by JS).
- Adding a 4th compare planet was **refused silently** — no message.
- Detail-page Save button had **no `aria-pressed`** until first clicked.
- Link colour #00E5FF on white measures **1.54:1** contrast (fails WCAG AA
  at any size); `.btn` white-on-cyan the same. No `:focus-visible` styling;
  **no `prefers-reduced-motion` rule** anywhere.
- SEO lengths: 1,289/1,517 titles >60 chars, 884 descriptions >160
  (all titles/descriptions present and unique; canonicals and JSON-LD
  valid on every page; sitemap 1:1 with built pages).
- Privacy page said "This site shows ads served by Adsterra" while the ad
  setup is unactivated and slots stand empty — reworded to the truth.
- Flagged, **not confirmed**: a post-search first click on a card's Save
  button was swallowed 5× in headless Chromium (second click worked;
  clicks not preceded by typing always worked first try). Possibly a
  synthetic-input artefact — **one confirm tap in the owner's real Chrome
  is owed** before treating it as a shipped bug.

### Competitor comparison (pages opened live; full table in the work log)
NASA Exoplanet Archive (authoritative, scientist-grade, multi-solution),
NASA Science Catalog (per-planet page for every planet + plain-English
intros + 3D models), Eyes on Exoplanets (3D, habitable-zone toggle, travel
times), exoplanet.eu (8,000+ objects incl. candidates, plots tool, query
syntax), PHL-EC (ESI + HZ flags, but 2019 file, modelled values mixed in),
Open Exoplanet Catalogue (5,288 — ~1,200 behind), iOS Exoplanet app
(daily updates, AR sky map, discovery push alerts), vallis.info
(same table, daily, 14 languages).
**FarWorlds genuinely wins on:** the complete confirmed set in a
zero-syntax lay interface, compare + save with no account (no rival showed
either), computed entry-point lists, and honesty ("not measured" is never
back-filled; the similarity score is fenced as size+temperature only).
**Ranked gaps:** ① a page for every planet → **closed this pass**;
② visual system view (needs semi-major axis + stellar mass — not in this
dataset; cannot be drawn truthfully, deferred, not faked);
③ freshness (snapshot is honestly dated; refresh = re-run the documented
pipeline `tools/build_data.py` + `build.py` against a fresh TAP fetch);
④ plain-English framing → light-years added this pass (unit conversion,
labelled); per-planet narrative sentences not adopted (they would be
templated text, not data); ⑤ discovery alerts (needs a backend);
⑥ population charts; ⑦ habitable-zone membership (needs stellar
luminosity — not in the snapshot; the similarity score stays explicitly
*not* a habitability verdict); ⑧ sky location; ⑨ languages;
⑩ candidates/uncertainties (out of scope by design — confirmed only).

## Phase 2 — Six-axis build

1. **Interface** — brand deep teal #006064 / cyan #00E5FF identity
   unchanged. The hero already opens with the working product (Planet of
   the Day + the live explorer); now **every card in it leads somewhere
   real**: detail pages are generated for **all 6,476 planets** (cap
   removed at the generator). Distances gained a light-year conversion
   (≈, 1 pc = 3.26156 ly) on cards, detail pages and compare.
2. **Animation** — one easing token `--ease: cubic-bezier(.2,.7,.2,1)`
   now drives all transitions (transform/opacity only), and a
   `prefers-reduced-motion` kill rule covers the whole sheet.
3. **Working** — every Phase-1 failure fixed at source: `fmt()` passes
   strings through (compare NaN gone, regression-tested); duplicate
   method options removed; 4th-pick refusal now explains itself in a
   `role="status"` line; detail Save starts `aria-pressed="false"`;
   FAQ and Data Sources copy updated to the uncapped truth.
4. **Mobile (release-blocking)** — wide tables scroll inside `.tbl-wrap`
   (page never scrolls sideways; verified scrollWidth 360 at 360px);
   nav 47.9px, Save 44px, Compare links 44px, × 44×44 (all probe-measured
   in Chromium after the fix); inputs were already ≥16px (16.8px measured).
5. **SEO** — planet title template shortened ("— Exoplanet Facts |
   FarWorlds"), homepage title/description trimmed, list descriptions
   trimmed; uniqueness preserved (0 duplicate titles/descriptions across
   6,493 pages); final length audit of the shipped build: **0 descriptions
   over 160 chars, only 3 titles over 60** (three planets whose names alone
   exceed the budget with any suffix — kept honest and unique rather than
   truncated); sitemap now 6,492 URLs, still 1:1 with built pages.
   Text-link colour moved to the deep brand teal (≈7:1 on white, AA pass);
   the cyan remains the fill/mark colour. `:focus-visible` outlines added.
6. **Ads** — settled formats untouched; **no keys exist yet**
   (CHAIN_OWED #7 — Adsterra registration is an owner-Chrome chain item;
   none invented, `ADS_CONFIG` still empty and the Smartlink hook inert,
   test-pinned). CLS reserves added for when keys land: a slot that
   carries content now holds 270px (118px leader) so a filling ad cannot
   shift the page; empty slots still remove themselves, so nothing is
   reserved for a slot that never fills. No popunder/social bar, ever.

## Verification after the build
- `python3 build.py` → 6,493 pages (6,476 planet pages), reproducible.
- `node tests/explorer.test.mjs` → **36/36 pass** (incl. new tests:
  every dataset slug has a built page; fmt string pass-through; exact
  light-year factor; sitemap = 6,492).
- Independent Chromium re-probe of the fixed build: **24/24 pass** —
  method select 12 unique options; filter combo still exactly 21;
  Largest top-5 links all HTTP 200; Planet of the Day link 200;
  Kepler-257 d / V2376 Ori b / 1RXS J160929.1-210524 b pages exist;
  compare shows real strings, no NaN, light-years, cap message;
  mobile scroll + all target sizes as above; zero page errors.

## Honest deferrals / owner-owed
- Post-search first-click Save swallow: unconfirmed headless artefact —
  one tap in the owner's Chrome settles it.
- Data freshness: the snapshot is dated 7 Dec 2026 everywhere it is
  claimed; a refresh is a pipeline re-run, not part of this pass.
- Habitable-zone flags and orbit diagrams need fields the snapshot does
  not carry (stellar luminosity, semi-major axis, stellar mass) — not
  estimated, per the site's honesty rule.
- Adsterra/GSC/Bing/GA4 chain remains CHAIN_OWED (owner's signed-in
  Chrome); no keys invented.
- A rendered physical-device pass remains owner-owed, as with sibling
  sites. The owner's rendered-eye verdict is the final acceptance test.
