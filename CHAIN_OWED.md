# Launch chain owed — FarWorlds (built 7 Dec 2026; LIVE 8 Dec 2026)

The site is complete and verified locally (tests 32/32). Repo, Pages and
IndexNow are DONE (8 Dec 2026); the remaining steps below still need the
owner's signed-in Chrome / fleet accounts, per the standard fleet chain.

1. ✅ **DONE 8 Dec 2026 — GitHub repo** `imadu020/far-worlds` created and
   this repo pushed (branch `main`; initial push commit `785f6f4`,
   ls-remote verified remote main == local HEAD).
2. ✅ **DONE 8 Dec 2026 — Cloudflare Pages** project `far-worlds`
   (production branch `main`) live at https://far-worlds.pages.dev
   (NOT suffixed — `BASE` in build.py already matched, no change needed).
   Live-verified: homepage, an inner planet page and sitemap.xml (1,516
   URLs) all serve HTTP 200.
3. ✅ **DONE 8 Dec 2026 — IndexNow** — all 1,516 sitemap URLs submitted
   to https://api.indexnow.org/indexnow, HTTP 200. Note: the key file at
   repo root was EMPTY as built, so verification first failed (HTTP 403
   SiteVerificationNotCompleted); the key was written into
   `0e161d367e5cb0478f8d455e7de99ad5.txt` (commit `1060fe3`), pushed, and
   the resubmission succeeded after verification propagated.
4. **GSC** — create property, verify, submit sitemap. (No verification meta
   is in the heads yet — add the account token to `head()` in build.py when
   the property is created, rebuild, push.)
5. **Bing** — add + verify, submit sitemap. (Same: add the msvalidate meta
   to `head()` when issued.)
6. **GA4** — create a property in account "Imad's Websites" (417567704),
   then add the gtag block to `head()` in build.py, rebuild, push.
7. ✅ **DONE 11 Dec 2026 — Adsterra** website 6270517 (Approved) wired; see `ADS_WIRE_11DEC.md`. Smartlink placement 32792763 deliberately left unwired (no genuine download on this site; no footer link). Original step: register the site under its real live domain (step 2's
   confirmed URL; adult OFF; NO popunder/social bar) and collect:
   - 728×90 banner invoke key → `page-top` slot
   - 300×250 banner invoke key → `page-bottom` slot and the `in-content`
     slot (homepage + compare page) — they may share the key or use their own
   - Native banner invoke key + container id → `page-bottom` slot
   - Smartlink (direct link) URL → paste into the ONE constant
     `ADS_CONFIG.smartlink` in `assets/js/ads.js`, and add the labelled
     footer "Sponsored" link in build.py `foot()` with the same URL.
   Paste the invoke snippets into the matching commented placeholders in
   `assets/js/ads.js` `ADS_CONFIG.slots`, rebuild, push. NEVER invent keys.
   `noteGenuineDownload()` in ads.js is inert until the real Smartlink URL
   is pasted into that one constant.
8. **WebMint hub card** — add FarWorlds to webmintpk.pages.dev (colour
   #00E5FF) and bump the hub service worker version.
9. **Sibling directories** — sibling sites add FarWorlds to their fleet
   directories on their next rebuild (its own footer already links the
   WebMint hub plus Dreamland, AniMint and ETA Atlas).
10. **Data refresh cadence** — the archive grows continuously; re-fetch the
    pscomppars CSV (URL in README.md), re-run `python3 tools/build_data.py`
    then `python3 build.py`, update the fetch date + row count in README.md,
    `tools/build_data.py` (FETCH_DATE) and the tests' expectations if the
    cap-rule inputs change, re-run tests, push.
