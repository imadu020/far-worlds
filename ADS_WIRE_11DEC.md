# Adsterra wiring — 11 Dec 2026

Adsterra website **6270517** (far-worlds.pages.dev, Approved, registered
11 Dec 2026). Keys wired into `assets/js/ads.js` `ADS_CONFIG`:

- `page-top` → Banner 728×90, placement 32792765, bauval.org
- `in-content` → Banner 300×250, placement 32792764, bauval.org
  (homepage + compare page, per the site's existing slot design)
- `page-bottom` → Banner 300×250, placement 32792764, bauval.org
- `page-bottom` → Native Banner, placement 32792762, bauval.org

Smartlink (placement 32792763) **left unwired on purpose**: FarWorlds has no
genuine download/export (the saved collection is localStorage-only), so there
is no honest download hook for it, and no footer "Sponsored" link was added.
`ADS_CONFIG.smartlink` stays empty and `noteGenuineDownload()` stays inert.
Wire it only if a real export/download feature is ever added.

NO Popunder, NO Social Bar (fleet rule). Site rebuilt with `python3 build.py`
(6,493 pages); the rebuild produced no page diffs — only `assets/js/ads.js`,
the ads checks in `tests/explorer.test.mjs`, README and this record changed.

Tests: `node tests/explorer.test.mjs` — 36 passed, 0 failed (incl. wired-slot,
own-invoke-key, empty-smartlink and inert-hook checks).
