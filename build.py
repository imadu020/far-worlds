#!/usr/bin/env python3
"""FarWorlds — exoplanet explorer over the complete NASA Exoplanet Archive
Planetary Systems Composite Data. Static build, fleet pattern.
Colour #00E5FF (hard cyan) on white. Data: tools/build_data.py bakes
assets/data/planets.json from the fetched archive CSV (see README.md).
Every figure on every page comes from an archive row; missing values are
shown as "not measured", never filled in."""
import json, math, os, re
from collections import Counter, defaultdict

BASE = "https://far-worlds.pages.dev"
ROOT = os.path.dirname(os.path.abspath(__file__))
SIM_LABEL = "a rough size-and-temperature similarity estimate, not a habitability verdict"
LY_PER_PC = 3.26156  # exact conversion: 1 parsec = 3.26156 light-years

with open(os.path.join(ROOT, "assets", "data", "planets.json"), encoding="utf-8") as _f:
    PLANETS = json.load(_f)
with open(os.path.join(ROOT, "assets", "data", "meta.json"), encoding="utf-8") as _f:
    META = json.load(_f)
COUNT = len(PLANETS)
COUNT_FMT = f"{COUNT:,}"
FETCH_DATE = META["fetch_date"]
BY_SLUG = {p["slug"]: p for p in PLANETS}


def similarity(p):
    """Mirror of assets/js/explorer.js similarity(): radius + eqt only."""
    if p.get("r") is None or p.get("eqt") is None or not p["r"] > 0:
        return None
    r_comp = 1 / (1 + abs(math.log(p["r"])))
    e = p["eqt"]
    if 255 <= e <= 290:
        t_comp = 1.0
    else:
        d = 255 - e if e < 255 else e - 290
        t_comp = max(0.0, 1 - d / 150)
    return min(1.0, max(0.0, math.sqrt(r_comp * t_comp)))


# Detail pages: EVERY planet in the dataset gets its own page (8 Dec 2026
# deep review: explorer cards linked to /planet/<slug>/ for all 6,476 planets
# while only 1,500 pages existed — the Largest top-5 and the planet of the
# day 404'd. The cap was removed; a page with unmeasured fields simply shows
# "not measured", like everywhere else on the site.)
DETAIL = list(PLANETS)
DETAIL_SLUGS = {p["slug"] for p in DETAIL}


def ly(dist):
    """Light-years for a parsec distance (unit conversion, not a measurement)."""
    if dist is None:
        return None
    return round(dist * LY_PER_PC, 2)

NAV = [("Explorer", "/"), ("Lists", "/lists/"), ("Compare", "/compare/"),
       ("How Many?", "/how-many-exoplanets/"), ("Travel Time", "/travel-time-calculator/"),
       ("Random Planet", "/random-exoplanet/"), ("Size vs Earth", "/size-comparison/"),
       ("Saved", "/saved/")]

DISCLAIMER = ("FarWorlds is an astronomy site. Every planet figure here comes from the NASA "
              "Exoplanet Archive's Planetary Systems Composite Data, fetched " + FETCH_DATE +
              "; values the archive has not measured are shown as \u201cnot measured\u201d and are "
              "never estimated or filled in. The Earth-similarity figure is " + SIM_LABEL + ".")


def esc(s):
    return str(s if s is not None else "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fmt(v, unit=""):
    if v is None:
        return "not measured"
    if isinstance(v, float):
        v = round(v, 3)
    return f"{v}{unit}"


def head(title, desc, path, ld_extra="", noindex=False):
    url = BASE + path
    ld = ('{"@context":"https://schema.org","@type":"WebSite","name":"FarWorlds","url":"' + BASE + '/"}')
    robots = '<meta name="robots" content="noindex, follow">' if noindex else ''
    canon = '' if noindex else f'<link rel="canonical" href="{url}">'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="4cG-Xgdo_r61ClE7yeh8MrbAPYSqcxFUXi9z2Y-alfo">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}{canon}
<meta property="og:type" content="website">
<meta property="og:site_name" content="FarWorlds">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/og.png">
<meta property="og:image:alt" content="FarWorlds — exoplanet explorer over the NASA Exoplanet Archive">
<meta name="theme-color" content="#006064">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<link rel="icon" href="/assets/img/favicon.ico" sizes="any">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" type="image/png" sizes="48x48" href="/assets/img/favicon-48.png">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/assets/img/favicon-16.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/css/style.css?v=rounded18">
<link rel="stylesheet" href="/assets/cine3d.css?v=scene19"><script src="/assets/cine3d.js?v=scene19" defer></script>
<script type="application/ld+json">{ld}</script>
{ld_extra}
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>
<header class="site-head">
  <div class="head-in">
    <a class="brand" href="/"><span class="logo-mark"><img src="/assets/img/logo.svg" alt="" width="38" height="38"></span>Far<span>Worlds</span></a>
    <nav>{''.join(f'<a href="{h}">{t}</a>' for t, h in NAV)}</nav>
  </div>
</header>
<main id="main" tabindex="-1">
"""


SISTERS = [
    ("Dreamland", "D", "#FF6A00", "https://dreamlandhd.pages.dev", "Free legal movies & anime"),
    ("AniMint", "A", "#7C4DFF", "https://animint.pages.dev", "Anime charts, seasons & manga"),
    ("ETA Atlas", "E", "#008080", "https://eta-atlas.pages.dev", "ETA, ESTA & ETIAS checker"),
]


def sisters():
    cards = "".join(
        f'<a class="sister-card" style="--sc:{c}" href="{u}">'
        f'<span class="sister-mark">{m}</span><span class="sister-body"><strong>{n}</strong>'
        f'<span>{d}</span></span><span class="sister-go">Open →</span></a>'
        for n, m, c, u, d in SISTERS)
    return f"""<section class="sisters">
  <h2>Related sites</h2>
  <div class="sister-grid">{cards}</div>
</section>
"""


def foot():
    # Smartlink: when this site's Adsterra Smartlink key exists, add the labelled
    # "Sponsored" footer link here (fleet pattern — see assets/js/ads.js config).
    return f"""</main>
{sisters()}
<footer class="site-foot">
  <div class="site-foot-in">
  <p><strong>FarWorlds</strong> — every confirmed exoplanet in the NASA Exoplanet Archive, made explorable. Data fetched {FETCH_DATE}.</p>
  <p class="foot-note">{DISCLAIMER}</p>
  <p class="small"><a href="/what-is-an-exoplanet/">What is an exoplanet?</a> · <a href="/proxima-centauri-b/">Proxima Centauri b</a> · <a href="/how-many-exoplanets/">How many exoplanets?</a> · <a href="/how-exoplanets-are-found/">How exoplanets are found</a> · <a href="/travel-time-calculator/">Travel time calculator</a> · <a href="/random-exoplanet/">Random exoplanet</a> · <a href="/size-comparison/">Size vs Earth</a></p>
  <p class="small"><a href="/about/">About</a> · <a href="/data-sources/">Data sources</a> · <a href="/faq/">FAQ</a> · <a href="/privacy/">Privacy</a> · <a href="https://webmintpk.pages.dev">WebMint hub — all our websites</a></p>
  </div>
</footer>
<script src="/assets/js/ads.js?v=native20dec" defer></script>
<script src="/assets/js/explorer.js" defer></script>
</body>
</html>
"""


def breadcrumb_ld(title, path):
    label = title.split(" — ")[0].split(" | ")[0]
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "FarWorlds", "item": BASE + "/"},
                {"@type": "ListItem", "position": 2, "name": label, "item": BASE + path}]}
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'


AD_FREE_PATHS = {"/about/", "/privacy/"}

def page(title, desc, path, body, ld_extra=""):
    if path != "/":
        ld_extra = ld_extra + breadcrumb_ld(title, path)
    # ChatGPT ads order (20 Dec): exactly ONE Native slot per content page,
    # near the tool/result; no banner/in-content/page-bottom slots anywhere.
    body = re.sub(r'<div class="ad-slot[^"]*" data-slot="[^"]+"></div>\n?', "", body)
    if path not in AD_FREE_PATHS:
        native = '<div class="ad-slot" data-slot="native"></div>\n'
        if "<div data-potd>" in body:  # homepage: right after explorer/results
            body = body.replace("<div data-potd>", native + "<div data-potd>", 1)
        elif "</section>" in body:  # after hero, before tool/list/result
            body = body.replace("</section>", "</section>\n" + native, 1)
        else:
            body = native + body
    return head(title, desc, path, ld_extra) + body + foot()


def faq_ld(faqs):
    data = {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'


def faq_html(faqs, level=3):
    cls = ' class="faq-q"' if level == 2 else ""
    return "".join(f"<h{level}{cls}>{q}</h{level}><p>{a}</p>" for q, a in faqs)


def planet_link(p):
    if p["slug"] in DETAIL_SLUGS:
        return f'<a href="/planet/{p["slug"]}/">{esc(p["n"])}</a>'
    return esc(p["n"])


def planet_table(planets, cols):
    heads = "".join(f"<th>{h}</th>" for h, _ in cols)
    rows = ""
    for i, p in enumerate(planets, 1):
        cells = ""
        for _, key in cols:
            if key == "rank":
                cells += f"<td>{i}</td>"
            elif key == "name":
                cells += f"<td>{planet_link(p)}</td>"
            elif key == "sim":
                s = similarity(p)
                cells += f"<td>{'not measured' if s is None else round(s, 2)}</td>"
            elif key == "distly":
                cells += f"<td>{esc(fmt(ly(p.get('dist'))))}</td>"
            elif key == "eqtc":
                e = p.get("eqt")
                cells += f"<td>{'not measured' if e is None else round(e - 273.15)}</td>"
            else:
                cells += f"<td>{esc(fmt(p.get(key)))}</td>"
        rows += f"<tr>{cells}</tr>"
    return f'<div class="tbl-wrap"><table class="data"><thead><tr>{heads}</tr></thead><tbody>{rows}</tbody></table></div>'


def itemlist_ld(planets, path):
    data = {"@context": "https://schema.org", "@type": "ItemList",
            "itemListElement": [{"@type": "ListItem", "position": i,
                                 "name": p["n"], "url": BASE + "/planet/" + p["slug"] + "/"}
                                for i, p in enumerate(planets[:10], 1)]}
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'

# ------------------------------------------------------------ curated lists (computed from the data)
def _by(key, reverse=False, need=None):
    xs = [p for p in PLANETS if p.get(key) is not None and (need is None or p.get(need) is not None)]
    return sorted(xs, key=lambda p: p[key], reverse=reverse)

NEAREST = _by("dist")[:50]
LARGEST = _by("r", reverse=True)[:50]
SMALLEST = _by("r")[:50]
HOTTEST = _by("eqt", reverse=True)[:50]
RECENT = sorted([p for p in PLANETS if p.get("y") is not None], key=lambda p: (-p["y"], p["n"]))[:50]
_systems = defaultdict(list)
for _p in PLANETS:
    _systems[_p["h"]].append(_p)
MULTI = sorted(((h, ps) for h, ps in _systems.items() if len(ps) >= 2),
               key=lambda t: (-len(t[1]), t[0]))[:50]
MOST_SIMILAR = sorted((p for p in PLANETS if similarity(p) is not None),
                      key=lambda p: -similarity(p))[:50]

LIST_COLS = [("#", "rank"), ("Planet", "name"), ("Host star", "h"), ("Distance (pc)", "dist"),
             ("Distance (ly)", "distly"), ("Radius (R⊕)", "r"), ("Mass (M⊕)", "mass"), ("Discovered", "y")]

# Query-led titles/descriptions (11 Dec 2026 SEO pass): each list answers the
# plain question people type — "closest exoplanet to Earth", "largest
# exoplanet", "hottest exoplanet" — with the archive's own #1 named up front.
YEAR_MAX_EARLY = max(p["y"] for p in PLANETS if p.get("y") is not None)
_near1, _near2, _large1, _small1, _hot1 = NEAREST[0], NEAREST[1], LARGEST[0], SMALLEST[0], HOTTEST[0]
LISTS = [
    ("nearest", "Closest Exoplanets to Earth",
     f"The closest confirmed exoplanets to Earth are {_near1['n']} and {_near2['n']}, about {ly(_near1['dist'])} light-years away. Top 50 nearest, from NASA archive data.",
     NEAREST, LIST_COLS),
    ("largest", "Largest Exoplanets Ever Found",
     f"The largest confirmed exoplanet by measured radius is {_large1['n']} at {fmt(_large1['r'])} Earth radii. Top 50 biggest exoplanets, from NASA archive data.",
     LARGEST, LIST_COLS),
    ("smallest", "Smallest Exoplanets Ever Found",
     f"The smallest confirmed exoplanet by measured radius is {_small1['n']} at {fmt(_small1['r'])} Earth radii. Top 50 smallest exoplanets, from NASA archive data.",
     SMALLEST, LIST_COLS),
    ("hottest", "Hottest Exoplanets Ever Found",
     f"The hottest confirmed exoplanet by equilibrium temperature is {_hot1['n']} at {fmt(_hot1['eqt'])} K. Top 50 hottest exoplanets, from NASA archive data.",
     HOTTEST, [("#", "rank"), ("Planet", "name"), ("Host star", "h"), ("Temp (K)", "eqt"),
               ("Temp (°C)", "eqtc"), ("Radius (R⊕)", "r"), ("Discovered", "y"), ("Method", "m")]),
    ("most-recent", "Newest Exoplanets Discovered",
     "The most recently discovered confirmed exoplanets in the NASA Exoplanet Archive, newest first — with host star, distance, size and discovery year.",
     RECENT, LIST_COLS),
    ("most-earth-like", "Most Earth-Like Exoplanets (Estimate)",
     "Exoplanets ranked by our Earth-similarity estimate — radius and equilibrium temperature only, not a habitability verdict. Top 50 from NASA archive data.",
     MOST_SIMILAR, LIST_COLS + [("Similarity estimate", "sim")]),
]
LIST_INTRO = {
    "nearest": f"The closest known exoplanets are <strong>{esc(_near1['n'])}</strong> and <strong>{esc(_near2['n'])}</strong>, both orbiting {esc(_near1['h'])} about {ly(_near1['dist'])} light-years from Earth — no confirmed planet is nearer. <a href='/proxima-centauri-b/'>Proxima Centauri b guide: habitable? travel time?</a> The full top 50, nearest first:",
    "largest": f"The largest confirmed exoplanet by measured radius is <strong>{esc(_large1['n'])}</strong> at {fmt(_large1['r'])} Earth radii (Earth = 1). The full top 50, biggest first:",
    "smallest": f"The smallest confirmed exoplanet by measured radius is <strong>{esc(_small1['n'])}</strong> at {fmt(_small1['r'])} Earth radii — smaller than Mercury. The full top 50, smallest first:",
    "hottest": f"The hottest confirmed exoplanet by equilibrium temperature is <strong>{esc(_hot1['n'])}</strong> at {fmt(_hot1['eqt'])} K. Equilibrium temperature is calculated from the star's heat and the planet's orbit, not a surface measurement. The full top 50:",
    "most-recent": f"The archive grows every year — {sum(1 for p in PLANETS if p.get("y") == YEAR_MAX_EARLY):,} of its {COUNT_FMT} planets carry a {YEAR_MAX_EARLY} discovery year. The 50 most recent:",
    "most-earth-like": "Ranked by our Earth-similarity estimate (0–1, from radius and equilibrium temperature only — " + SIM_LABEL + "). The top 50:",
}

METHOD_COUNTS = Counter(p["m"] for p in PLANETS if p.get("m"))
YEAR_MIN = min(p["y"] for p in PLANETS if p.get("y") is not None)
YEAR_MAX = max(p["y"] for p in PLANETS if p.get("y") is not None)
SYSTEMS = len(_systems)
YEAR_COUNTS = Counter(p["y"] for p in PLANETS if p.get("y") is not None)
FACILITY_COUNTS = Counter(p["fac"] for p in PLANETS if p.get("fac"))
MULTI_SYSTEMS = sum(1 for ps in _systems.values() if len(ps) >= 2)
# Running total by discovery year (the archive's own year field; a planet is
# counted in the year its discovery was published, so late confirmations can
# still move recent years — stated on the How Many page).
YEAR_RUNNING = []
_run = 0
for _y in range(YEAR_MIN, YEAR_MAX + 1):
    _run += YEAR_COUNTS.get(_y, 0)
    YEAR_RUNNING.append((_y, YEAR_COUNTS.get(_y, 0), _run))

FAQS = [
    ("How many exoplanets have been discovered?",
     f"The NASA Exoplanet Archive lists {COUNT_FMT} confirmed exoplanets in {SYSTEMS:,} star systems "
     f"(fetched {FETCH_DATE}), with {YEAR_COUNTS[YEAR_MAX]:,} carrying a {YEAR_MAX} discovery year. "
     "The full count by year, method and telescope is on our How Many Exoplanets page."),
    ("What is the closest exoplanet to Earth?",
     f"Proxima Cen b and Proxima Cen d, orbiting Proxima Centauri about {ly(NEAREST[0]['dist'])} "
     "light-years away. No confirmed planet is closer — see the Closest Exoplanets list."),
    ("How long would it take to travel to the nearest exoplanet?",
     f"Light itself takes about {ly(NEAREST[0]['dist'])} years. At 10% of the speed of light — far "
     f"beyond any spacecraft built — the cruise alone would take about {ly(NEAREST[0]['dist']) / 0.1:.0f} "
     "years. Try any planet and speed in the Travel Time Calculator."),
    ("Where does FarWorlds get its data?",
     f"Every planet here comes from the NASA Exoplanet Archive's Planetary Systems Composite Data, "
     f"fetched on {FETCH_DATE}: {COUNT_FMT} confirmed planets in {SYSTEMS:,} star systems. The full "
     "credit and the exact source are on the Data Sources page."),
    ("What does \u201cnot measured\u201d mean?",
     "The archive has no measured value for that field for that planet. We show \u201cnot measured\u201d "
     "rather than guessing — many planets, for example, have a known size but no measured mass."),
    ("What is the Earth-similarity estimate?",
     "A simple score from 0 to 1 computed only from a planet's radius and equilibrium temperature: "
     "how close its size is to Earth's, and how close its temperature is to the 255\u2013290 K band. "
     "It is " + SIM_LABEL + " — it says nothing about atmosphere, water, or whether anything could live there."),
    ("Is FarWorlds about astrology?",
     "No. FarWorlds is an astronomy site: real planets, real measurements, published by NASA's "
     "Exoplanet Archive. Astrology is not part of this site in any way."),
    ("Does every planet have its own page?",
     f"Yes. Every one of the {COUNT_FMT} planets in the dataset has its own page with all of its "
     "archive fields — the fields the archive has not measured for that planet are shown as "
     "\u201cnot measured\u201d on its page, exactly as in the explorer."),
    ("Is it free? Do I need an account?",
     "Completely free, no account, no sign-up. Searching, comparing and saving all happen in your browser."),
]

PAGES = {}

# ------------------------------------------------------------ homepage / explorer
_method_opts = "".join(f'<option value="{esc(m)}">{esc(m)} ({c:,})</option>' for m, c in METHOD_COUNTS.most_common())
_search_ld = ('<script type="application/ld+json">' + json.dumps({
    "@context": "https://schema.org", "@type": "WebSite", "name": "FarWorlds",
    "url": BASE + "/",
    "potentialAction": {"@type": "SearchAction",
                        "target": {"@type": "EntryPoint", "urlTemplate": BASE + "/?q={search_term_string}"},
                        "query-input": "required name=search_term_string"}}) + '</script>')
PAGES["index.html"] = page(
    f"Exoplanet Explorer — All {COUNT_FMT} Confirmed Planets | FarWorlds",
    f"Free exoplanet explorer: search all {COUNT_FMT} confirmed exoplanets from the NASA archive by name, method, year, distance and size. Compare, save, no sign-up.",
    "/", f"""
<section class="hero hero-home">
  <h1>Every confirmed exoplanet — <span>{COUNT_FMT} worlds, one explorer</span></h1>
  <p class="lede">Search all {COUNT_FMT} confirmed exoplanets from NASA's archive — by name, distance, size or discovery year. Every planet has its own page. Free, no account.</p>
  <p class="small">NASA Exoplanet Archive snapshot fetched {FETCH_DATE} · {COUNT_FMT} confirmed planets · astronomy, not astrology.</p>
  <div class="proof">
    <div class="stat"><span class="num">{COUNT_FMT}</span><span class="lbl">confirmed exoplanets</span></div>
    <div class="stat"><span class="num">{SYSTEMS:,}</span><span class="lbl">star systems</span></div>
    <div class="stat"><span class="num">{YEAR_COUNTS[YEAR_MAX]:,}</span><span class="lbl">discovered in {YEAR_MAX}</span></div>
    <div class="stat"><span class="num">{ly(NEAREST[0]['dist'])} ly</span><span class="lbl">to the closest planet</span></div>
  </div>
  <p class="hero-links"><a class="btn" href="#explorer">Search the planets</a>
  <a class="btn ghost" href="/how-many-exoplanets/">How many exoplanets are there?</a>
  <a class="btn ghost" href="/random-exoplanet/">Show me a random planet</a></p>
</section>
<div class="tool" data-explorer id="explorer">
  <form class="tool-form" autocomplete="off" onsubmit="return false">
    <label class="fld fld-big">Search planets or host stars
      <input type="text" data-f-q id="filter-search" aria-label="Search planets or host stars" autocomplete="off" placeholder="e.g. TRAPPIST-1, Kepler, Proxima">
    </label>
    <div class="preset-row" role="group" aria-label="Quick filters">
      <button type="button" class="preset" data-preset="nearest">Nearest to Earth</button>
      <button type="button" class="preset" data-preset="earth-sized">Earth-sized</button>
      <button type="button" class="preset" data-preset="earth-like">Most Earth-like (estimate)</button>
      <button type="button" class="preset" data-preset="hot-giants">Hot giants</button>
      <button type="button" class="preset" data-preset="newest">Newest discoveries</button>
      <button type="button" class="preset preset-clear" data-preset="clear">Clear all filters</button>
    </div>
    <div class="filters">
      <label class="fld">Discovery method
        <select data-f-method id="filter-method" aria-label="Discovery method"><option value="">All methods</option>{_method_opts}</select></label>
      <label class="fld">Discovered from <input type="number" data-f-yearMin id="filter-year-from" aria-label="Discovered from year" min="{YEAR_MIN}" max="{YEAR_MAX}" placeholder="{YEAR_MIN}"></label>
      <label class="fld">Discovered to <input type="number" data-f-yearMax id="filter-year-to" aria-label="Discovered to year" min="{YEAR_MIN}" max="{YEAR_MAX}" placeholder="{YEAR_MAX}"></label>
      <label class="fld">Max distance (parsecs) <input type="number" data-f-distMax id="filter-distance-max" aria-label="Maximum distance in parsecs" min="0" step="any" placeholder="any"></label>
      <label class="fld">Min radius (Earth radii) <input type="number" data-f-rMin id="filter-radius-min" aria-label="Minimum radius in Earth radii" min="0" step="any" placeholder="any"></label>
      <label class="fld">Max radius (Earth radii) <input type="number" data-f-rMax id="filter-radius-max" aria-label="Maximum radius in Earth radii" min="0" step="any" placeholder="any"></label>
      <label class="fld">Min temperature (K) <input type="number" data-f-eqtMin id="filter-temperature-min" aria-label="Minimum temperature in kelvin" min="0" step="any" placeholder="any"></label>
      <label class="fld">Sort by
        <select data-f-sort id="filter-sort" aria-label="Sort planets by">
          <option value="n:asc">Name A–Z</option><option value="dist:asc">Nearest first</option>
          <option value="dist:desc">Farthest first</option><option value="r:desc">Largest first</option>
          <option value="r:asc">Smallest first</option><option value="y:desc">Newest first</option>
          <option value="eqt:desc">Hottest first</option>
          <option value="sim:desc">Most Earth-like (estimate)</option>
        </select></label>
      <label class="fld fld-inline"><input type="checkbox" data-f-measured id="filter-measured" aria-label="Has measured radius and mass"> Has measured radius &amp; mass</label>
    </div>
    <p class="result-count" data-f-count role="status"></p>
    <div class="cards" data-f-results></div>
    <p><button type="button" class="btn ghost" data-f-more hidden>Show more planets</button></p>
  </form>
</div>
<div class="ad-slot" data-slot="native"></div>
<div data-potd></div>
<section>
  <div class="ad-slot leader-slot" data-slot="page-top"></div>
<h2>Tools built on the same archive</h2>
  <div class="cards">
    <a class="card" href="/how-many-exoplanets/"><span class="card-title">How Many Exoplanets?</span><span class="card-ex">The full count — by discovery year, method and telescope — computed from the archive itself.</span><span class="card-go">See the count →</span></a>
    <a class="card" href="/travel-time-calculator/"><span class="card-title">Travel Time Calculator</span><span class="card-ex">How long to reach any of the {COUNT_FMT} planets — at Voyager speed, 10% of light speed, or your own.</span><span class="card-go">Plan the trip →</span></a>
    <a class="card" href="/size-comparison/"><span class="card-title">Size vs Earth</span><span class="card-ex">Any exoplanet drawn to scale beside Earth, with radius, volume and gravity compared honestly.</span><span class="card-go">Compare sizes →</span></a>
    <a class="card" href="/random-exoplanet/"><span class="card-title">Random Exoplanet</span><span class="card-ex">One real confirmed planet, picked at random from the full archive. Filter first if you like.</span><span class="card-go">Pick a world →</span></a>
    <a class="card" href="/compare/"><span class="card-title">Compare Planets</span><span class="card-ex">Up to 3 planets side by side against Earth — radius, mass, distance, temperature, method.</span><span class="card-go">Compare →</span></a>
    <a class="card" href="/how-exoplanets-are-found/"><span class="card-title">How Exoplanets Are Found</span><span class="card-ex">Every discovery method explained, with the archive's own counts for each.</span><span class="card-go">Learn the methods →</span></a>
    <a class="card" href="/proxima-centauri-b/"><span class="card-title">Proxima Centauri b — Closest Exoplanet</span><span class="card-ex">Is it habitable? How long would the trip take at Voyager speed, 10% of light speed, or a light sail? Pick a speed and see.</span><span class="card-go">Meet the neighbour →</span></a>
    <a class="card" href="/what-is-an-exoplanet/"><span class="card-title">What Is an Exoplanet?</span><span class="card-ex">The plain-English guide: how planets around other stars are found, and what “Earth-like” really means.</span><span class="card-go">Start here →</span></a>
  </div>
</section>
<section>
  <h2>Start with a list — every one computed from the data</h2>
  <div class="cards">
    {''.join(f'<a class="card" href="/lists/{s}/"><span class="card-title">{t}</span><span class="card-ex">{d}</span><span class="card-go">Open the list →</span></a>' for s, t, d, _, _c in LISTS)}
    <a class="card" href="/lists/multi-planet-systems/"><span class="card-title">Multi-Planet Systems</span><span class="card-ex">Star systems with the most confirmed planets — TRAPPIST-1 and its rivals, counted from the archive itself.</span><span class="card-go">Open the list →</span></a>
  </div>
</section>
<section>
  <div class="ad-slot" data-slot="in-content"></div>
<h2>Honest about what the numbers mean</h2>
  <div class="steps">
    <div class="step"><strong>Nothing is filled in</strong>If the archive has not measured a planet's mass, this site says \u201cnot measured\u201d. No invented figures, ever.</div>
    <div class="step"><strong>The similarity score is labelled</strong>Our Earth-similarity figure uses only radius and equilibrium temperature. It is {SIM_LABEL}.</div>
    <div class="step"><strong>This is astronomy</strong>Real planets and real measurements from NASA's archive — not astrology.</div>
    <div class="step"><strong>Private by design</strong>Search, compare and your saved collection all run in your browser. Saved planets live only in this browser's local storage.</div>
  </div>
</section>
<section><h2>Questions, answered honestly</h2>{faq_html(FAQS)}</section>""",
    faq_ld(FAQS) + _search_ld)

# ------------------------------------------------------------ list pages
PAGES["lists/index.html"] = page(
    "Exoplanet Lists — Closest, Largest, Hottest | FarWorlds",
    "Curated exoplanet lists computed from the NASA Exoplanet Archive: nearest, largest, smallest, hottest, most recent, most Earth-like, multi-planet systems.",
    "/lists/", f"""
<section class="hero"><p class="kicker">Lists</p><h1>Exoplanet lists, <span>computed — not hand-picked</span></h1>
<p class="lede">Every list below is generated by the build from the archive data itself. When the archive grows, the lists change.</p></section>
<section><div class="cards">
{''.join(f'<a class="card" href="/lists/{s}/"><span class="card-title">{t}</span><span class="card-ex">{d}</span><span class="card-go">Open →</span></a>' for s, t, d, _, _c in LISTS)}
<a class="card" href="/lists/multi-planet-systems/"><span class="card-title">Multi-Planet Systems</span><span class="card-ex">Systems ranked by how many confirmed planets they hold.</span><span class="card-go">Open →</span></a>
</div></section>""")

for _slug, _title, _desc, _items, _cols in LISTS:
    PAGES[f"lists/{_slug}/index.html"] = page(
        f"{_title} — Top {len(_items)} | FarWorlds",
        _desc,
        f"/lists/{_slug}/", f"""
<section class="hero"><p class="kicker">Lists</p><h1>{_title}</h1>
<p class="lede">{LIST_INTRO[_slug]}</p>
<p class="small">Computed from the NASA Exoplanet Archive (Planetary Systems Composite Data), fetched {FETCH_DATE}. Membership is decided by the data, not by hand. <a href="/lists/">All lists</a> · <a href="/">Search all {COUNT_FMT} planets</a></p></section>
<section>{planet_table(_items, _cols)}</section>""",
        itemlist_ld(_items, f"/lists/{_slug}/"))

_multi_rows = ""
for _h, _ps in MULTI:
    _names = ", ".join(planet_link(p) for p in sorted(_ps, key=lambda p: p["n"]))
    _multi_rows += f'<tr><th>{esc(_h)}</th><td>{len(_ps)}</td><td>{_names}</td></tr>'
PAGES["lists/multi-planet-systems/index.html"] = page(
    "Multi-Planet Systems — Most Planets per Star | FarWorlds",
    f"The star systems with the most confirmed exoplanets, counted from the archive: {len(_systems):,} systems hold {COUNT_FMT} planets, and these hold the most each.",
    "/lists/multi-planet-systems/", f"""
<section class="hero"><p class="kicker">Lists</p><h1>Multi-planet systems</h1>
<p class="lede">Ranked by the number of confirmed planets per host star, counted directly from the
archive data fetched {FETCH_DATE}. Single-planet systems are not listed.</p></section>
<section><div class="tbl-wrap"><table class="data"><thead><tr><th>Host star</th><th>Planets</th><th>Planets in the system</th></tr></thead>
<tbody>{_multi_rows}</tbody></table></div></section>""")

# ------------------------------------------------------------ compare + saved
PAGES["compare/index.html"] = page(
    "Compare Exoplanets vs Earth, Side by Side | FarWorlds",
    "Compare up to 3 exoplanets side by side against Earth — radius, mass, distance, temperature and discovery method, straight from the NASA Exoplanet Archive.",
    "/compare/", f"""
<section class="hero"><p class="kicker">Compare</p><h1>Compare exoplanets <span>vs Earth</span></h1>
<p class="lede">Type any planet name from the full archive, add up to 3, and see their measured figures
in one table with Earth as the reference column. Anything the archive has not measured shows as
\u201cnot measured\u201d — on every planet, equally.</p></section>
<div data-compare>
  <div class="filters"><label class="fld">Add a planet — type to search all {COUNT_FMT}
    <input type="text" data-cmp-input id="compare-planet" aria-label="Add a planet to compare" list="cmp-planets" autocomplete="off" placeholder="e.g. TRAPPIST-1 e">
    <datalist id="cmp-planets"></datalist></label>
    <p><button class="btn" type="button" data-cmp-add>Add to comparison</button></p></div>
  <p class="small" data-cmp-note role="status"></p>
  <div data-cmp-table></div>
</div>
<div class="ad-slot" data-slot="in-content"></div>
<section><h2>Good comparisons to start with</h2>
<p><a href="/compare/?add=trappist-1-e">TRAPPIST-1 e vs Earth</a> ·
<a href="/compare/?add=proxima-cen-b">Proxima Cen b vs Earth</a> ·
<a href="/compare/?add=kepler-442-b">Kepler-442 b vs Earth</a> ·
<a href="/size-comparison/">Or see any planet drawn to scale beside Earth</a></p></section>""")

PAGES["saved/index.html"] = page(
    "Your Saved Exoplanets | FarWorlds",
    "The exoplanets you saved in this browser, kept in local storage — no account, nothing uploaded. Export your collection as a CSV file any time.",
    "/saved/", """
<section class="hero"><p class="kicker">Saved Collection</p><h1>Your saved planets</h1>
<p class="lede">Planets you starred in the explorer wait for you here. The collection is stored only
in this browser (localStorage): clear this site's data and it is gone, and it does not follow you to
another device. We say so up front — and you can download it as a CSV to keep.</p>
<p><button type="button" class="btn" data-saved-export>Download saved planets (CSV)</button>
<span class="small" data-saved-note role="status"></span></p></section>
<div class="cards" data-saved-list></div>""")

# ------------------------------------------------------------ planet detail pages
_RANKS = {}
for _slug, _t, _d, _items, _c in LISTS:
    for _i, _q in enumerate(_items, 1):
        _RANKS.setdefault(_q["slug"], []).append((_i, _t, _slug))
for _p in DETAIL:
    _sim = similarity(_p)
    _sim_html = (f"<tr><th>Earth-similarity estimate</th><td>{round(_sim, 2)} "
                 f"<span class='small'>({SIM_LABEL})</span></td></tr>") if _sim is not None else \
                "<tr><th>Earth-similarity estimate</th><td>not measured (needs both radius and equilibrium temperature)</td></tr>"
    _siblings = sorted((q for q in _systems[_p["h"]] if q["slug"] != _p["slug"]), key=lambda q: q["n"])
    _sib_html = ""
    if _siblings:
        _sib_html = ("<section><h2>Other planets around " + esc(_p["h"]) + "</h2><p>" +
                     ", ".join(planet_link(q) for q in _siblings) + "</p></section>")
    _badges = "".join(f'<a class="rank-badge" href="/lists/{sl}/">#{i} — {esc(t)}</a>'
                      for i, t, sl in _RANKS.get(_p["slug"], []))
    _badge_html = f'<p class="rank-badges">{_badges}</p>' if _badges else ""
    # Honest derived context: unit conversions and arithmetic on archive
    # values only, each labelled as such — never new "measurements".
    _ctx = []
    if _p["r"] is not None:
        _ctx.append(f"Its radius is {fmt(_p['r'])}× Earth's (about {round(_p['r'] * 6371):,} km, "
                    "using Earth's mean radius of 6,371 km).")
    if _p["dist"] is not None:
        _ctx.append(f"It sits about {fmt(ly(_p['dist']))} light-years away, so its light takes "
                    f"{fmt(ly(_p['dist']))} years to reach us; even at 10% of light speed the cruise "
                    f"alone would take about {ly(_p['dist']) / 0.1:,.0f} years.")
    if _p["per"] is not None and _p["per"] >= 730:
        _ctx.append(f"One orbit takes about {_p['per'] / 365.25:,.1f} Earth years.")
    elif _p["per"] is not None and _p["per"] < 1:
        _ctx.append(f"One orbit takes only about {_p['per'] * 24:.1f} hours.")
    _ctx_html = ("<section><h2>" + esc(_p["n"]) + " in plain terms</h2><p>" + " ".join(_ctx) + "</p></section>") if _ctx else ""
    _grav = (f"{_p['mass'] / _p['r'] ** 2:.2f}× Earth's <span class='small'>(derived from the archive mass and radius: g = M/R²)</span>"
             if _p["mass"] is not None and _p["r"] else "not measured (needs both mass and radius)")
    _eqtc = "" if _p["eqt"] is None else f" (≈ {round(_p['eqt'] - 273.15)} °C)"
    _travel = ("not measured (no archive distance)" if _p["dist"] is None else
               f"about {ly(_p['dist']) / 0.1:,.0f} years at 10% of light speed, cruise only — "
               f'<a href="/travel-time-calculator/?planet={esc(_p["slug"])}">try other speeds</a>')
    PAGES[f"planet/{_p['slug']}/index.html"] = page(
        f"{esc(_p['n'])} — Exoplanet Facts | FarWorlds",
        f"{esc(_p['n'])}: radius {fmt(_p['r'], ' Earth radii')}, distance {fmt(_p['dist'], ' pc')}, discovered {fmt(_p['y'])}"
        f" by {esc(fmt(_p['m']))}. NASA Exoplanet Archive data.",
        f"/planet/{_p['slug']}/", f"""
<section class="hero"><p class="kicker">Exoplanet</p><h1>{esc(_p['n'])}</h1>
<p class="lede">A confirmed exoplanet orbiting {esc(_p['h'])}. Every figure below is the archive's
own value; anything not measured is labelled exactly that.</p>
{_badge_html}
<p><button type="button" class="save-btn" data-save="{esc(_p['slug'])}" aria-pressed="false">☆ Save</button>
<a class="cmp-add" href="/compare/?add={esc(_p['slug'])}">Compare vs Earth</a>
<a class="cmp-add" href="/size-comparison/?planet={esc(_p['slug'])}">Size vs Earth</a>
<a class="cmp-add" href="/travel-time-calculator/?planet={esc(_p['slug'])}">Travel time</a></p></section>
<section><table class="data"><tbody>
<tr><th>Host star</th><td>{esc(_p['h'])}</td></tr>
<tr><th>Star spectral type</th><td>{esc(fmt(_p['sp']))}</td></tr>
<tr><th>Stars in system</th><td>{esc(fmt(_p['snum']))}</td></tr>
<tr><th>Distance from Earth</th><td>{fmt(_p['dist'], ' parsecs')}{'' if _p['dist'] is None else f" (≈ {fmt(ly(_p['dist']))} light-years)"}</td></tr>
<tr><th>Radius</th><td>{fmt(_p['r'], ' Earth radii (R⊕)')}</td></tr>
<tr><th>Mass</th><td>{fmt(_p['mass'], ' Earth masses (M⊕)')}</td></tr>
<tr><th>Surface gravity</th><td>{_grav}</td></tr>
<tr><th>Orbital period</th><td>{fmt(_p['per'], ' days')}</td></tr>
<tr><th>Equilibrium temperature</th><td>{fmt(_p['eqt'], ' K')}{_eqtc}</td></tr>
{_sim_html}
<tr><th>Travel time</th><td>{_travel}</td></tr>
<tr><th>Discovered</th><td>{fmt(_p['y'])}</td></tr>
<tr><th>Discovery method</th><td>{esc(fmt(_p['m']))}</td></tr>
<tr><th>Discovery facility</th><td>{esc(fmt(_p['fac']))}</td></tr>
</tbody></table>
<p class="small">Source: NASA Exoplanet Archive, Planetary Systems Composite Data, fetched {FETCH_DATE}.
See <a href="/data-sources/">Data Sources</a>.</p></section>
{_ctx_html}
{_sib_html}""")

# ------------------------------------------------------------ how many exoplanets (query page, 11 Dec 2026)
_year_max_count = max(c for _, c, _ in YEAR_RUNNING)
_year_bars = "".join(
    f'<div class="year-bar" title="{y}: {c:,} planets, running total {r:,}">'
    f'<span class="year-bar-fill" style="height:{max(1, round(c / _year_max_count * 100))}%"></span>'
    f'<span class="year-bar-lbl">{str(y)[2:]}</span></div>'
    for y, c, r in YEAR_RUNNING)
_year_rows = "".join(f"<tr><td>{y}</td><td>{c:,}</td><td>{r:,}</td></tr>"
                     for y, c, r in reversed(YEAR_RUNNING))
_fac_rows = "".join(f"<tr><th>{esc(f)}</th><td>{c:,}</td><td>{c / COUNT * 100:.1f}%</td></tr>"
                    for f, c in FACILITY_COUNTS.most_common(10))
_meth_rows_hm = "".join(f"<tr><th>{esc(m)}</th><td>{c:,}</td><td>{c / COUNT * 100:.1f}%</td></tr>"
                        for m, c in METHOD_COUNTS.most_common())
_best_year = max(YEAR_COUNTS.items(), key=lambda kv: kv[1])
_hm_faqs = [
    ("How many exoplanets have been discovered?",
     f"{COUNT_FMT} confirmed exoplanets are in the NASA Exoplanet Archive snapshot FarWorlds uses "
     f"(fetched {FETCH_DATE}), orbiting in {SYSTEMS:,} star systems. {MULTI_SYSTEMS:,} of those systems "
     "hold more than one known planet."),
    ("How many exoplanets are discovered each year?",
     f"Recent years added a few hundred each: {YEAR_COUNTS[YEAR_MAX]:,} carry a {YEAR_MAX} discovery year. "
     f"The biggest year on record is {_best_year[0]} with {_best_year[1]:,}, when Kepler confirmed planets "
     "in huge batches — the tall years are publication batches, not years the sky changed."),
    ("What was the first exoplanet discovered?",
     "The first confirmed exoplanets were two planets around the pulsar PSR B1257+12, announced in 1992. "
     "The first around a Sun-like star was 51 Pegasi b in 1995, found by the radial-velocity method."),
    ("Are there more exoplanets still to find?",
     "Almost certainly very many — this count is only confirmed planets. Thousands of candidates are "
     "still awaiting confirmation, and most planets in the galaxy have never been observed at all. "
     "FarWorlds counts confirmed planets only, exactly as the archive lists them."),
]
_dataset_ld = ('<script type="application/ld+json">' + json.dumps({
    "@context": "https://schema.org", "@type": "Dataset",
    "name": "FarWorlds exoplanet dataset (NASA Exoplanet Archive snapshot)",
    "description": f"All {COUNT_FMT} confirmed exoplanets from the NASA Exoplanet Archive Planetary Systems Composite Data, fetched {FETCH_DATE}.",
    "url": BASE + "/how-many-exoplanets/",
    "creator": {"@type": "Organization", "name": "NASA Exoplanet Archive / Caltech-IPAC"},
    "license": "https://exoplanetarchive.ipac.caltech.edu/"}) + '</script>')
PAGES["how-many-exoplanets/index.html"] = page(
    f"How Many Exoplanets Have Been Discovered? {COUNT_FMT} | FarWorlds",
    f"There are {COUNT_FMT} confirmed exoplanets in {SYSTEMS:,} star systems (NASA archive, {FETCH_DATE}). Count by year, method and telescope, computed from the data.",
    "/how-many-exoplanets/", f"""
<section class="hero"><p class="kicker">The count</p>
<h1>How many exoplanets have been discovered? <span>{COUNT_FMT}</span></h1>
<p class="lede">The NASA Exoplanet Archive lists <strong>{COUNT_FMT} confirmed exoplanets</strong> in
<strong>{SYSTEMS:,} star systems</strong> — the snapshot FarWorlds fetched on {FETCH_DATE}.
{MULTI_SYSTEMS:,} systems hold more than one known planet, and {YEAR_COUNTS[YEAR_MAX]:,} planets carry a
{YEAR_MAX} discovery year. Every number below is computed from that same archive data, not copied from an article.</p>
<div class="proof">
  <div class="stat"><span class="num">{COUNT_FMT}</span><span class="lbl">confirmed exoplanets</span></div>
  <div class="stat"><span class="num">{SYSTEMS:,}</span><span class="lbl">star systems</span></div>
  <div class="stat"><span class="num">{MULTI_SYSTEMS:,}</span><span class="lbl">multi-planet systems</span></div>
  <div class="stat"><span class="num">{YEAR_MIN}</span><span class="lbl">first discovery year</span></div>
</div>
<p class="hero-links"><a class="btn" href="/">Search all {COUNT_FMT} planets</a>
<a class="btn ghost" href="/lists/most-recent/">Newest discoveries</a></p></section>
<section><h2>Exoplanets discovered each year</h2>
<p>The two giant spikes are Kepler batch confirmations: {YEAR_COUNTS[2014]:,} planets credited to 2014 and
{YEAR_COUNTS[2016]:,} to 2016. A planet is counted in the year its discovery was published, so recent
years can still rise as late confirmations are added.</p>
<div class="year-chart" role="img" aria-label="Bar chart of exoplanets discovered per year from {YEAR_MIN} to {YEAR_MAX}; the tallest bar is {_best_year[0]} with {_best_year[1]:,} planets">{_year_bars}</div>
<div class="tbl-wrap"><table class="data"><thead><tr><th>Discovery year</th><th>Planets</th><th>Running total</th></tr></thead>
<tbody>{_year_rows}</tbody></table></div></section>
<div class="ad-slot" data-slot="in-content"></div>
<section><h2>How they were found</h2>
<p>Most exoplanets are never seen directly — they are inferred from what they do to their star.
<a href="/how-exoplanets-are-found/">Every method explained</a>.</p>
<div class="tbl-wrap"><table class="data"><thead><tr><th>Discovery method</th><th>Planets</th><th>Share</th></tr></thead>
<tbody>{_meth_rows_hm}</tbody></table></div></section>
<section><h2>Which telescopes found the most?</h2>
<div class="tbl-wrap"><table class="data"><thead><tr><th>Discovery facility</th><th>Planets</th><th>Share</th></tr></thead>
<tbody>{_fac_rows}</tbody></table></div>
<p class="small">Facility is the archive's own discovery-facility field; follow-up work by other
observatories is not counted here.</p></section>
<section><h2>Questions about the count</h2>{faq_html(_hm_faqs)}</section>""",
    faq_ld(_hm_faqs) + _dataset_ld)

# ------------------------------------------------------------ travel time calculator (11 Dec 2026)
_prox = BY_SLUG["proxima-cen-b"]
_prox_ly = ly(_prox["dist"])
_nearest10 = [p for p in NEAREST if p["dist"] is not None][:10]
_travel_rows = "".join(
    f"<tr><td>{planet_link(p)}</td><td>{fmt(ly(p['dist']))}</td>"
    f"<td>{ly(p['dist']) / 0.1:,.0f} years</td>"
    f"<td>{ly(p['dist']) * 299792.458 / 17:,.0f} years</td></tr>" for p in _nearest10)
_travel_faqs = [
    ("How long would it take to travel to the nearest exoplanet?",
     f"The nearest exoplanets, Proxima Cen b and d, are about {_prox_ly} light-years away. Light takes "
     f"{_prox_ly} years; at 10% of light speed the cruise alone takes about {_prox_ly / 0.1:.0f} years, "
     "and at Voyager 1's speed (about 17 km/s) roughly 75,000 years."),
    ("How is the travel time calculated?",
     "Earth-frame cruise time is distance in light-years divided by speed as a fraction of light speed. "
     "Ship-frame time divides that by the Lorentz factor gamma = 1/sqrt(1 - v²/c²), because a fast "
     "traveller's clock runs slow. Acceleration, braking and fuel are not included — this is the "
     "constant-speed cruise only, and it says so wherever the number appears."),
    ("Can we travel at 10% of the speed of light?",
     "Not today. The fastest human-made objects move at well under 0.1% of light speed. Speeds like 10% "
     "of c are shown because they are the scale at which interstellar trips fit inside a human lifetime, "
     "not because a ship exists that can do it."),
]
PAGES["travel-time-calculator/index.html"] = page(
    "Exoplanet Travel Time Calculator | FarWorlds",
    f"How long to travel to any of the {COUNT_FMT} confirmed exoplanets? Pick a planet and a speed — Voyager, 1% or 10% of light speed — and get Earth and ship time.",
    "/travel-time-calculator/", f"""
<section class="hero"><p class="kicker">Travel time calculator</p>
<h1>How long would it take to <span>reach an exoplanet?</span></h1>
<p class="lede">Pick any of the {COUNT_FMT} confirmed planets and a cruise speed. The nearest,
Proxima Cen b, is about {_prox_ly} light-years away: roughly {_prox_ly / 0.1:.0f} years at 10% of light
speed, and about 75,000 years at Voyager 1's speed. Distances are the archive's own.</p></section>
<div class="tool" data-travel>
  <div class="filters">
    <label class="fld">Destination planet — type to search
      <input type="text" data-t-planet id="travel-planet" aria-label="Destination planet" list="travel-planets" autocomplete="off" value="{esc(_prox['n'])}">
      <datalist id="travel-planets"></datalist></label>
    <label class="fld">Or distance (light-years)
      <input type="number" data-t-dist id="travel-distance" aria-label="Distance in light-years" min="0" step="any" value="{_prox_ly}"></label>
    <label class="fld">Cruise speed (% of light speed)
      <input type="number" data-t-speed id="travel-speed" aria-label="Cruise speed as percent of light speed" min="0" max="99.9" step="any" value="10"></label>
  </div>
  <div class="preset-row" role="group" aria-label="Speed presets">
    <button type="button" class="preset" data-t-preset="voyager">Voyager 1 · ~17 km/s</button>
    <button type="button" class="preset" data-t-preset="parker">Parker Solar Probe · ~192 km/s</button>
    <button type="button" class="preset" data-t-preset="1">1% of light speed</button>
    <button type="button" class="preset" data-t-preset="10">10% of light speed</button>
    <button type="button" class="preset" data-t-preset="50">50% of light speed</button>
  </div>
  <div class="calc-result" data-t-result role="status"></div>
  <p class="small">Constant-speed cruise only: acceleration, braking, fuel and shielding are not
  included. Ship time uses special relativity (time dilation); at everyday speeds it matches Earth time.</p>
</div>
<div class="ad-slot" data-slot="in-content"></div>
<section><h2>The 10 nearest exoplanets — travel times</h2>
<div class="tbl-wrap"><table class="data"><thead><tr><th>Planet</th><th>Distance (light-years)</th>
<th>At 10% of light speed</th><th>At Voyager 1 speed (~17 km/s)</th></tr></thead>
<tbody>{_travel_rows}</tbody></table></div>
<p class="small">Cruise time only, computed from the archive distance (1 parsec = 3.26156 light-years).</p></section>
<section><h2>Questions</h2>{faq_html(_travel_faqs)}</section>""",
    faq_ld(_travel_faqs))

# ------------------------------------------------------------ Proxima Centauri b guide (18 Dec 2026, fleet slot 37)
# Query-led: closest exoplanet / Proxima b habitable / how long to travel /
# can we see it. Every figure from the archive rows for b and d; travel times
# are labelled arithmetic (distance / speed, cruise only) matching explorer.js.
_proxd = BY_SLUG["proxima-cen-d"]
_prox_ly_exact = _prox["dist"] * LY_PER_PC
_C_KMS = 299792.458
_speed_rows_data = [
    ("Light / radio signal", "299,792 km/s (speed of light)", _prox_ly_exact,
     "The one-way radio delay. Nothing with mass can travel this fast."),
    ("Breakthrough Starshot light sail (concept)", "20% of light speed", _prox_ly_exact / 0.20,
     "A proposed gram-scale probe pushed by lasers — not built, no people, no braking: a flyby."),
    ("10% of light speed", "29,979 km/s", _prox_ly_exact / 0.10,
     "Far beyond any spacecraft built; the scale where the trip fits a human lifetime."),
    ("1% of light speed", "2,998 km/s", _prox_ly_exact / 0.01,
     "Still about 15x faster than the fastest object humans have made."),
    ("Parker Solar Probe (fastest human-made object)", "~192 km/s", _prox_ly_exact * _C_KMS / 192,
     "Its record speed happens diving past the Sun; it is not heading to Proxima and could not cruise there."),
    ("Voyager 1 (leaving the Solar System)", "~17 km/s", _prox_ly_exact * _C_KMS / 17,
     "The fastest probe actually travelling away from the Sun toward interstellar space."),
]
_speed_rows = "".join(
    f"<tr><th>{n}</th><td>{sp}</td><td>{y:,.1f} years</td><td>{note}</td></tr>" if y < 100 else
    f"<tr><th>{n}</th><td>{sp}</td><td>{y:,.0f} years</td><td>{note}</td></tr>"
    for n, sp, y, note in _speed_rows_data)
_voy_years = _prox_ly_exact * _C_KMS / 17
_prox_faqs = [
    ("What is the closest exoplanet to Earth?",
     f"Proxima Cen b (also written Proxima Centauri b), orbiting Proxima Centauri, the nearest star to the Sun, "
     f"about {_prox_ly} light-years away. Its smaller sibling Proxima Cen d orbits the same star, so both share "
     "that distance; b is the famous one because it sits in the star's habitable zone."),
    ("Is Proxima Centauri b habitable?",
     "Nobody knows. It orbits in its star's habitable zone — the distance where a suitable atmosphere could allow "
     "liquid water on the surface — but habitable zone does not mean habitable. Proxima Centauri is a flare star: "
     "its ultraviolet and X-ray outbursts could have stripped any atmosphere away, and no atmosphere has been "
     "measured. Until one is, habitability is an open question, not a yes."),
    ("How long would it take to travel to Proxima Centauri b?",
     f"At Voyager 1's speed (about 17 km/s) roughly {_voy_years:,.0f} years. At 10% of light speed — far beyond "
     f"any spacecraft built — about {_prox_ly_exact / 0.1:.0f} years of cruise. The proposed Breakthrough Starshot "
     f"light sail, at 20% of light speed, would take about {_prox_ly_exact / 0.2:.0f} years, but it is a concept "
     "for a gram-scale probe, not a ship. Light itself takes about 4.24 years."),
    ("Can we see Proxima Centauri b through a telescope?",
     f"No. It has never been photographed. It was found in 2016 by the radial-velocity method — the star's tiny "
     f"wobble — and no transit of the planet across its star has been observed, so even its radius is not measured "
     f"the way transiting planets' radii are. Direct imaging has captured only {METHOD_COUNTS['Imaging']} of the "
     f"{COUNT_FMT} confirmed exoplanets, almost all large young giants far from their stars."),
    ("What is the difference between Proxima Centauri b and d?",
     f"Same star, same distance ({_prox_ly} light-years). b: {_prox['per']} day year, archive mass "
     f"{_prox['mass']} Earth masses, equilibrium temperature {_prox['eqt']} K, in the habitable zone. "
     f"d: {_proxd['per']} day year, {_proxd['mass']} Earth masses, {_proxd['eqt']} K, orbiting closer in. "
     "Both were found by radial velocity; there is no confirmed Proxima Centauri c in the archive."),
    ("How long is a year on Proxima Centauri b?",
     f"About {_prox['per']} Earth days — it orbits very close to a dim red dwarf, so its habitable zone is "
     "tight against the star. At that distance it is probably tidally locked: one side always facing the star."),
]
PAGES["proxima-centauri-b/index.html"] = page(
    "Proxima Centauri b — Closest Exoplanet, Habitable? Travel Time | FarWorlds",
    f"Proxima Centauri b is the closest exoplanet to Earth ({_prox_ly} light-years). Is it habitable? How long "
    f"to get there — {_voy_years:,.0f} years at Voyager speed? Pick a speed and see, from NASA archive data.",
    "/proxima-centauri-b/", f"""
<section class="hero"><p class="kicker">Closest exoplanet</p>
<h1>Proxima Centauri b — <span>the closest exoplanet to Earth</span></h1>
<p class="lede"><strong>Answer in 10 seconds:</strong> Proxima Cen b orbits Proxima Centauri, the nearest star
to the Sun, about <strong>{_prox_ly} light-years</strong> away. Its year lasts <strong>{_prox['per']} days</strong>,
its archive mass is <strong>{_prox['mass']} Earth masses</strong>, and it sits in its star's
<strong>habitable zone</strong> — which does <em>not</em> mean habitable: its flare-star sun may have stripped
any atmosphere, and none has been measured. Getting there at Voyager 1's speed would take about
<strong>{_voy_years:,.0f} years</strong>. Pick a speed below and check for yourself.</p>
<div class="proof">
  <div class="stat"><span class="num">{_prox_ly} ly</span><span class="lbl">distance from Earth</span></div>
  <div class="stat"><span class="num">{_prox['per']} days</span><span class="lbl">one year on Proxima Cen b</span></div>
  <div class="stat"><span class="num">{_prox['mass']} M⊕</span><span class="lbl">archive mass (Earth = 1)</span></div>
  <div class="stat"><span class="num">{_prox['eqt']} K</span><span class="lbl">equilibrium temperature (≈ {round(_prox['eqt'] - 273.15)} °C)</span></div>
</div>
<p class="small">Free · No sign-up · Runs on your device · Figures from the NASA Exoplanet Archive, fetched {FETCH_DATE}</p>
</section>
<div class="tool" data-proxima data-dist-ly="{_prox_ly_exact:.4f}">
  <h2>How long would it take to get to Proxima Centauri b?</h2>
  <p>Pick a speed. Cruise time only — constant speed, no acceleration, braking or fuel.</p>
  <div class="preset-row" role="group" aria-label="Speed picker">
    <button type="button" class="preset" data-p-preset data-kms="17">Voyager 1 · ~17 km/s</button>
    <button type="button" class="preset" data-p-preset data-kms="192">Parker Solar Probe · ~192 km/s</button>
    <button type="button" class="preset" data-p-preset data-pct="1">1% of light speed</button>
    <button type="button" class="preset" data-p-preset data-pct="10">10% of light speed</button>
    <button type="button" class="preset" data-p-preset data-pct="20">Starshot light sail (concept) · 20% of light speed</button>
  </div>
  <label class="fld">Or your own speed (% of light speed)
    <input type="number" data-p-speed id="proxima-speed" aria-label="Your own speed as percent of light speed" min="0" max="99.9" step="any" placeholder="e.g. 5"></label>
  <div class="calc-result" data-p-result role="status"><p>At Voyager 1's speed (~17 km/s), the cruise to
  Proxima Centauri b ({_prox_ly} light-years) takes about <strong>{_voy_years:,.0f} years</strong> —
  roughly {_voy_years / 80:,.0f} human lifetimes of 80 years. Light itself takes {_prox_ly} years.</p></div>
  <p><button type="button" class="btn ghost" data-p-copy>Copy this result</button>
  <span class="small" data-p-copy-note role="status"></span></p>
  <p class="small">Worked out as distance ÷ speed, the same maths as our
  <a href="/travel-time-calculator/?planet=proxima-cen-b">travel time calculator</a> — try any of the
  {COUNT_FMT} planets there.</p>
</div>
<div class="ad-slot" data-slot="native"></div>
<section><h2>Every speed, side by side</h2>
<div class="tbl-wrap"><table class="data"><thead><tr><th>Way of travelling</th><th>Speed</th>
<th>Cruise time to Proxima Cen b</th><th>Honest note</th></tr></thead>
<tbody>{_speed_rows}</tbody></table></div>
<p class="small">Distance {_prox['dist']} parsecs = {_prox_ly} light-years (archive distance, unit-converted).
Cruise only; a real mission must also accelerate and, to stay, brake.</p></section>
<section><h2>Proxima Centauri b vs d vs Earth</h2>
<p>Two confirmed planets share the nearest star. Earth is included as the reference — its figures are
definitions (1 Earth mass, 1 Earth radius), not archive rows.</p>
<div class="tbl-wrap"><table class="data"><thead><tr><th></th><th><a href="/planet/proxima-cen-b/">Proxima Cen b</a></th>
<th><a href="/planet/proxima-cen-d/">Proxima Cen d</a></th><th>Earth</th></tr></thead><tbody>
<tr><th>Distance from Earth</th><td>{_prox_ly} light-years</td><td>{_prox_ly} light-years</td><td>—</td></tr>
<tr><th>Year length</th><td>{_prox['per']} days</td><td>{_proxd['per']} days</td><td>365.25 days</td></tr>
<tr><th>Mass (archive)</th><td>{_prox['mass']} Earth masses</td><td>{_proxd['mass']} Earth masses</td><td>1 Earth mass</td></tr>
<tr><th>Radius (archive)</th><td>{_prox['r']} Earth radii*</td><td>{_proxd['r']} Earth radii*</td><td>1 Earth radius</td></tr>
<tr><th>Equilibrium temperature</th><td>{_prox['eqt']} K (≈ {round(_prox['eqt'] - 273.15)} °C)</td>
<td>{_proxd['eqt']} K (≈ {round(_proxd['eqt'] - 273.15)} °C)</td><td>255 K (≈ −18 °C, before greenhouse warming)</td></tr>
<tr><th>Discovered</th><td>{_prox['y']}, {_prox['m']}</td><td>{_proxd['y']}, {_proxd['m']}</td><td>—</td></tr>
<tr><th>Habitable zone?</th><td>Yes — in the zone, habitability unknown</td><td>Orbits closer in; not the habitable-zone planet</td><td>Yes, and inhabited</td></tr>
</tbody></table></div>
<p class="small">*Honesty note: neither planet has been seen transiting its star, so these radii are not
direct measurements the way a transiting planet's radius is. We show the archive's values and say so.
Radial velocity likewise gives a minimum mass. Equilibrium temperature is calculated from starlight and
orbit, not measured on a surface. Source: NASA Exoplanet Archive rows for both planets, fetched {FETCH_DATE}.</p></section>
<div class="ad-slot" data-slot="in-content"></div>
<section><h2>“Habitable zone” does not mean habitable</h2>
<p>The habitable zone is only a distance range: where a planet <em>with a suitable atmosphere</em> could keep
liquid water on its surface. Proxima Cen b is in that range because its star is a dim red dwarf
(spectral type {_prox['sp']}), so the zone hugs the star — hence the {_prox['per']}-day year.</p>
<p>Three problems stand between “in the zone” and “habitable”. First, Proxima Centauri flares: bursts of
ultraviolet and X-ray radiation far stronger than Earth's share from the Sun could strip an atmosphere and
water away over time. Second, at that closeness the planet is probably tidally locked, one face in permanent
daylight, the other in permanent night — an atmosphere or ocean would have to move the heat around. Third,
and simplest: <strong>no atmosphere has been measured at all</strong>. Without air, there is no surface liquid
water whatever the orbit. Anyone who tells you Proxima Cen b is habitable — or inhabited — is ahead of the data.</p>
<p>Our <a href="/lists/most-earth-like/">most Earth-like list</a> ranks planets by a labelled size-and-temperature
estimate ({SIM_LABEL}); Proxima Cen b's score there comes with the same warning.</p></section>
<section><h2>Can we see it through a telescope?</h2>
<p>No photograph of Proxima Cen b exists. It was detected in {_prox['y']} by the radial-velocity method:
the planet's gravity tugs Proxima Centauri in a small repeating wobble, read from the star's spectrum at
{_prox['fac']}. That is how {METHOD_COUNTS['Radial Velocity']:,} of the {COUNT_FMT} confirmed exoplanets were found.
Direct imaging — actually photographing the planet — accounts for only {METHOD_COUNTS['Imaging']}, nearly all
large, young, self-glowing giants orbiting far from their stars, where the glare problem is survivable.
A roughly Earth-mass planet hugging a red dwarf is the opposite of that. <a href="/how-exoplanets-are-found/">How
exoplanets are found, method by method</a>.</p></section>
<section><h2>Questions, answered honestly</h2>{faq_html(_prox_faqs)}
<p><a href="/lists/nearest/">The 50 closest exoplanets</a> · <a href="/compare/?add=proxima-cen-b">Compare
Proxima Cen b vs Earth</a> · <a href="/size-comparison/?planet=proxima-cen-b">Size vs Earth, to scale</a> ·
<a href="/what-is-an-exoplanet/">What is an exoplanet?</a></p></section>""",
    faq_ld(_prox_faqs))

# ------------------------------------------------------------ what is an exoplanet (orphan integrated 18 Dec 2026, slot 37)
# Was a hand-written page outside the generator (0 ad slots, stale counts a
# rebuild would drop from the sitemap). Now generated like every other page.
_what_faqs = [
    ("What is an exoplanet?",
     f"A planet that orbits a star other than our Sun. The NASA Exoplanet Archive snapshot FarWorlds uses "
     f"(fetched {FETCH_DATE}) lists {COUNT_FMT} confirmed exoplanets in {SYSTEMS:,} star systems — every one "
     "has its own page here."),
    ("What is the closest exoplanet to Earth?",
     f"Proxima Cen b, about {_prox_ly} light-years away around Proxima Centauri, the nearest star to the Sun. "
     "Its sibling Proxima Cen d shares the same star and distance."),
    ("How are exoplanets discovered?",
     f"Mostly without being seen. Of the {COUNT_FMT} confirmed planets, {METHOD_COUNTS['Transit']:,} were found "
     f"by transit (starlight dimming as the planet crosses) and {METHOD_COUNTS['Radial Velocity']:,} by radial "
     f"velocity (the star's wobble). Direct imaging accounts for only {METHOD_COUNTS['Imaging']}."),
    ("Can we see an exoplanet through a telescope?",
     f"Only a handful: {METHOD_COUNTS['Imaging']} of {COUNT_FMT} confirmed exoplanets were found by direct "
     "imaging, almost all large young giants far from their stars. The rest are detected by their effect on "
     "their star's light or motion."),
    ("What does “Earth-like” or “habitable zone” mean?",
     "Habitable zone is a distance range where liquid water could exist on a surface with a suitable "
     "atmosphere — it does not mean habitable, and never means inhabited. Our Earth-similarity figure is " +
     SIM_LABEL + "."),
    ("How many exoplanets are there?",
     f"{COUNT_FMT} confirmed in the archive snapshot fetched {FETCH_DATE}, with {YEAR_COUNTS[YEAR_MAX]:,} "
     f"carrying a {YEAR_MAX} discovery year. Thousands more candidates await confirmation, and the true "
     "number in the galaxy is far larger than any confirmed list."),
]
PAGES["what-is-an-exoplanet/index.html"] = page(
    "What Is an Exoplanet? Plain-English Guide + Closest Worlds | FarWorlds",
    f"An exoplanet is a planet orbiting another star. How {COUNT_FMT} were found, the closest one "
    f"({_prox_ly} light-years), and what “Earth-like” really means — from NASA archive data.",
    "/what-is-an-exoplanet/", f"""
<section class="hero"><p class="kicker">Start here</p>
<h1>What is an exoplanet?</h1>
<p class="lede"><strong>Answer in 10 seconds:</strong> an exoplanet is a planet orbiting a star other than our
Sun. <strong>{COUNT_FMT}</strong> are confirmed in the NASA Exoplanet Archive snapshot used here
(fetched {FETCH_DATE}), in {SYSTEMS:,} star systems. The closest, Proxima Cen b, is {_prox_ly} light-years
away. Almost none have been photographed — they are found by what they do to their star's light and motion.</p>
<p class="hero-links"><a class="btn" href="/">Search all {COUNT_FMT} planets</a>
<a class="btn ghost" href="/proxima-centauri-b/">Meet the closest one</a></p>
<p class="small">Free · No sign-up · Runs on your device · Astronomy, not astrology</p></section>
<section><h2>How do we find exoplanets?</h2>
<p>Almost never by photographing them. The two workhorse methods, with the archive's own counts:</p>
<div class="steps">
<div class="step"><strong>Transit — {METHOD_COUNTS['Transit']:,} planets</strong>A planet crossing its star dims
the light by a tiny, regular amount. The dip's size gives the planet's radius.</div>
<div class="step"><strong>Radial velocity — {METHOD_COUNTS['Radial Velocity']:,} planets</strong>The planet's
gravity makes its star wobble; spectrographs read the wobble and infer the planet's mass.</div>
<div class="step"><strong>Direct imaging — {METHOD_COUNTS['Imaging']} planets</strong>The planet is photographed,
its light separated from the far brighter star. Rare, and only for large young giants far from their stars.</div>
</div>
<p><a href="/how-exoplanets-are-found/">Every method explained, with counts</a> ·
<a href="/how-many-exoplanets/">How many exoplanets have been discovered? {COUNT_FMT}</a></p></section>
<div class="ad-slot" data-slot="native"></div>
<section><h2>The closest exoplanet</h2>
<p><a href="/proxima-centauri-b/">Proxima Centauri b</a>, about {_prox_ly} light-years away, orbiting the nearest
star to the Sun, with a year of {_prox['per']} days. Even at Voyager 1's speed the trip would take about
{_voy_years:,.0f} years — <a href="/proxima-centauri-b/">pick your own speed</a> or use the
<a href="/travel-time-calculator/">travel time calculator</a> for any planet. The full
<a href="/lists/nearest/">50 closest exoplanets</a> are computed from the archive data.</p></section>
<div class="ad-slot" data-slot="in-content"></div>
<section><h2>“Earth-like” and “habitable” — handle with care</h2>
<p>“Habitable zone” only means liquid water <em>could</em> exist on the surface with a suitable atmosphere.
It does not mean habitable, and it certainly does not mean inhabited. Our
<a href="/lists/most-earth-like/">most Earth-like list</a> is labelled an estimate ({SIM_LABEL}) for exactly
this reason, and unmeasured values everywhere on this site say “not measured” rather than guessing.</p></section>
<section><h2>Questions, answered</h2>{faq_html(_what_faqs)}
<p><a href="/lists/">Closest, largest, hottest lists</a> · <a href="/random-exoplanet/">Pick a random real planet</a> ·
<a href="/compare/">Compare planets vs Earth</a></p></section>""",
    faq_ld(_what_faqs))

# ------------------------------------------------------------ random exoplanet (11 Dec 2026)
_within50 = sum(1 for p in PLANETS if p["dist"] is not None and ly(p["dist"]) <= 50)
_earth_sized = sum(1 for p in PLANETS if p["r"] is not None and 0.8 <= p["r"] <= 1.5)
_sim08 = sum(1 for p in PLANETS if (similarity(p) or 0) >= 0.8)
PAGES["random-exoplanet/index.html"] = page(
    "Random Exoplanet Generator | FarWorlds",
    f"Pick a random confirmed exoplanet from all {COUNT_FMT} in the NASA archive. Filter by distance, Earth size or similarity first — every result is a real planet.",
    "/random-exoplanet/", f"""
<section class="hero"><p class="kicker">Random exoplanet</p>
<h1>A random exoplanet, <span>picked from the real archive</span></h1>
<p class="lede">Every pick is a real confirmed planet drawn evenly from the full NASA Exoplanet Archive
snapshot ({COUNT_FMT} worlds, fetched {FETCH_DATE}) — or from a filtered pool if you tick a box.
No invented planets, ever.</p></section>
<div class="tool" data-random>
  <div class="preset-row">
    <label class="fld fld-inline"><input type="checkbox" data-r-near id="random-near" aria-label="Within 50 light-years"> Within 50 light-years ({_within50:,} planets)</label>
    <label class="fld fld-inline"><input type="checkbox" data-r-earth id="random-earth-sized" aria-label="Earth-sized, 0.8 to 1.5 Earth radii"> Earth-sized, 0.8–1.5 Earth radii ({_earth_sized:,})</label>
    <label class="fld fld-inline"><input type="checkbox" data-r-sim id="random-similar" aria-label="Earth-similarity estimate at least 0.8"> Earth-similarity estimate ≥ 0.8 ({_sim08:,})</label>
    <label class="fld fld-inline"><input type="checkbox" data-r-recent id="random-recent" aria-label="Discovered recently"> Discovered {YEAR_MAX - 5} or later</label>
  </div>
  <p><button type="button" class="btn" data-r-pick>Pick another random planet</button>
  <span class="small" data-r-pool role="status"></span></p>
  <div data-r-result></div>
</div>
<div class="ad-slot" data-slot="in-content"></div>
<section><h2>How the pick works</h2>
<p>The planet is chosen uniformly at random in your browser from the pool you selected — the pool size
is shown next to the button before you pick, so the odds are never a mystery. The Earth-similarity
filter uses our labelled estimate (radius and equilibrium temperature only; {SIM_LABEL}).
Prefer a guided tour? Start with the <a href="/lists/nearest/">closest exoplanets</a> or the
<a href="/lists/most-earth-like/">most Earth-like list</a>.</p></section>""")

# ------------------------------------------------------------ size comparison vs Earth (11 Dec 2026)
_trap_e = BY_SLUG["trappist-1-e"]
_size_faqs = [
    ("How big is an exoplanet compared to Earth?",
     "Exoplanet sizes here are the archive's radius in Earth radii (Earth = 1). TRAPPIST-1 e, for "
     f"example, is {_trap_e['r']} Earth radii — slightly smaller than Earth — while the largest measured "
     f"planet, {_large1['n']}, is {fmt(_large1['r'])} Earth radii across in radius alone."),
    ("How are volume and gravity worked out?",
     "Volume scales with radius cubed, so a planet twice Earth's radius has eight times the volume. "
     "Surface gravity relative to Earth is mass divided by radius squared (g = M/R²), computed only "
     "when the archive has measured both mass and radius — otherwise it is shown as not measured."),
]
PAGES["size-comparison/index.html"] = page(
    "Exoplanet Size Comparison vs Earth | FarWorlds",
    f"Compare any of the {COUNT_FMT} confirmed exoplanets with Earth, drawn to scale: radius in km, volume, mass and surface gravity from NASA archive data.",
    "/size-comparison/", f"""
<section class="hero"><p class="kicker">Size comparison</p>
<h1>Exoplanet size <span>vs Earth, to scale</span></h1>
<p class="lede">Pick any confirmed planet and see it drawn beside Earth at true relative size, with the
archive's radius, mass and a derived surface gravity. Earth is 1 Earth radius (6,371 km) by definition;
everything else is the archive's measurement or labelled arithmetic on it.</p></section>
<div class="tool" data-size>
  <div class="filters"><label class="fld">Planet — type to search all {COUNT_FMT}
    <input type="text" data-s-planet id="size-planet" aria-label="Planet to compare with Earth" list="size-planets" autocomplete="off" value="{esc(_trap_e['n'])}">
    <datalist id="size-planets"></datalist></label></div>
  <div class="preset-row" role="group" aria-label="Famous planets">
    <button type="button" class="preset" data-s-preset="trappist-1-e">TRAPPIST-1 e</button>
    <button type="button" class="preset" data-s-preset="proxima-cen-b">Proxima Cen b</button>
    <button type="button" class="preset" data-s-preset="kepler-442-b">Kepler-442 b</button>
    <button type="button" class="preset" data-s-preset="51-peg-b">51 Peg b (hot Jupiter)</button>
    <button type="button" class="preset" data-s-preset="kelt-9-b">KELT-9 b (hottest-class giant)</button>
  </div>
  <div data-s-result role="status"></div>
</div>
<div class="ad-slot" data-slot="in-content"></div>
<section><h2>Questions</h2>{faq_html(_size_faqs)}
<p>Want the extremes? See the <a href="/lists/largest/">largest exoplanets</a> and
<a href="/lists/smallest/">smallest exoplanets</a>, or <a href="/compare/">compare up to 3 planets against Earth</a>.</p></section>""",
    faq_ld(_size_faqs))

# ------------------------------------------------------------ static SEO pages
_method_rows = "".join(
    f"<tr><th>{esc(m)}</th><td>{c:,}</td><td>{c / COUNT * 100:.1f}%</td></tr>"
    for m, c in METHOD_COUNTS.most_common())
METHOD_BLURBS = {
    "Transit": "A planet crosses its star and the starlight dips by a tiny, regular amount. The dip's size gives the planet's radius.",
    "Radial Velocity": "A planet's gravity tugs its star in a small wobble; spectrographs read the wobble and infer the planet's mass.",
    "Imaging": "The planet is photographed directly, its light separated from the far brighter star — rare and hard.",
    "Microlensing": "A passing star's gravity briefly magnifies a background star; a planet around the lens adds a tell-tale extra spike.",
    "Transit Timing Variations": "Planets in the same system tug each other, shifting transit times — the shifts reveal planets and masses.",
    "Astrometry": "The star's position on the sky wobbles measurably as a planet orbits it.",
    "Pulsar Timing": "Pulsars are exquisite clocks; orbiting planets shift their pulses. The very first exoplanets were found this way.",
    "Eclipse Timing Variations": "Eclipses in a binary system arrive early or late when a planet is present.",
    "Orbital Brightness Modulation": "The system's brightness rises and falls as a planet orbits and reflects more or less starlight.",
    "Disk Kinematics": "Wobbles and gaps in the gas disk around a young star betray a forming planet inside it.",
    "Pulsation Timing Variations": "A star's own pulsations act as a clock that an orbiting planet can shift.",
}
import urllib.parse as _up
_blurb_html = "".join(f"<h3>{esc(m)} — {c:,} planets</h3><p>{METHOD_BLURBS.get(m, '')} "
                      f'<a href="/?method={_up.quote(m)}">Browse the {c:,} {esc(m)} planets in the explorer →</a></p>'
                      for m, c in METHOD_COUNTS.most_common())
PAGES["how-exoplanets-are-found/index.html"] = page(
    "How Exoplanets Are Found — All Methods | FarWorlds",
    f"How exoplanets are discovered, with the archive's own counts: of {COUNT_FMT} confirmed planets, "
    f"{METHOD_COUNTS.most_common(1)[0][1]:,} were found by transit alone. Every method explained plainly.",
    "/how-exoplanets-are-found/", f"""
<section class="hero"><p class="kicker">Methods</p><h1>How exoplanets are found</h1>
<p class="lede">Nobody sees most of these planets directly. Astronomers infer them from what they do
to their star's light and motion — and the archive records which trick found each one. These counts
are the archive's own, from the data fetched {FETCH_DATE}.</p></section>
<section><div class="tbl-wrap"><table class="data"><thead><tr><th>Method</th><th>Planets</th><th>Share</th></tr></thead>
<tbody>{_method_rows}</tbody></table></div></section>
<section>{_blurb_html}</section>""")

PAGES["data-sources/index.html"] = page(
    "Data Sources — NASA Exoplanet Archive | FarWorlds",
    "FarWorlds' single data source: the NASA Exoplanet Archive (Caltech-IPAC) Planetary Systems Composite Data — what it is, when we fetched it, missing values.",
    "/data-sources/", f"""
<section class="hero"><h1>Data sources</h1></section>
<section>
<p>FarWorlds has exactly one data source: the <strong>NASA Exoplanet Archive</strong>, operated by
Caltech-IPAC under contract with NASA. The table used is the <strong>Planetary Systems Composite
Data</strong> (<code>pscomppars</code>), the archive's composite of the best available parameters
for every confirmed exoplanet.</p>
<ul class="notes">
<li><strong>Fetched:</strong> {FETCH_DATE}, via the archive's TAP service.</li>
<li><strong>Rows fetched:</strong> {META['rows_csv']:,} — every row was baked into this site's dataset; the explorer's counts come from that data.</li>
<li><strong>Fields used:</strong> planet name, host star, number of stars in the system, discovery year, discovery method, discovery facility, orbital period, radius, mass, equilibrium temperature, distance, and the star's spectral type.</li>
<li><strong>Missing values:</strong> shown as \u201cnot measured\u201d. They are never estimated, interpolated or filled in — the one exception is the clearly labelled Earth-similarity estimate, computed only from radius and equilibrium temperature and described everywhere as {SIM_LABEL}.</li>
<li><strong>Detail pages:</strong> every one of the {COUNT_FMT} planets has its own page, generated from its archive row; fields the archive has not measured show as \u201cnot measured\u201d there too. (Until 8 December 2026 only the 1,500 most complete records had pages while the explorer linked to all of them — the deep review that day removed the cap.)</li>
<li><strong>Light-years:</strong> distances are the archive's parsecs; where a light-year figure is shown it is a pure unit conversion (1 parsec = 3.26156 light-years), not a separate measurement.</li>
</ul>
<p>The archive is a living dataset — new planets are confirmed and values are revised. This site is a
snapshot dated {FETCH_DATE}; the live archive at exoplanetarchive.ipac.caltech.edu is always the
authoritative version.</p>
</section>""")

PAGES["about/index.html"] = page(
    "About FarWorlds — An Astronomy Explorer Over NASA's Archive",
    "FarWorlds turns the complete NASA Exoplanet Archive into a consumer explorer: search, filter, compare and save confirmed exoplanets. Astronomy, not astrology.",
    "/about/", f"""
<section class="hero"><h1>About <span>FarWorlds</span></h1></section>
<section>
<p><strong>FarWorlds is an astronomy site.</strong> It exists because the NASA Exoplanet Archive —
the real, complete catalogue of confirmed planets beyond our solar system — is built for
researchers, and its interface shows it. FarWorlds puts the same complete dataset behind a simple
explorer anyone can use: search, filter, compare up to three planets, keep a saved collection, and
come back to a new planet of the day.</p>
<h2>What it does differently</h2>
<ul class="notes">
<li><strong>The complete dataset is the point.</strong> All {COUNT_FMT} confirmed planets are in the explorer — not a hand-picked sample.</li>
<li><strong>Honest gaps.</strong> Unmeasured values say \u201cnot measured\u201d. The Earth-similarity figure is labelled everywhere as {SIM_LABEL}.</li>
<li><strong>Lists are computed, not curated.</strong> Nearest, largest, hottest, most recent — the build derives them from the data.</li>
<li><strong>No account, no upload.</strong> Everything runs in your browser; your saved planets never leave it.</li>
</ul>
<p class="small">Data: NASA Exoplanet Archive / Caltech-IPAC, fetched {FETCH_DATE}. See <a href="/data-sources/">Data Sources</a>.</p>
</section>""")

PAGES["faq/index.html"] = page(
    "Exoplanet FAQ — FarWorlds",
    "FarWorlds questions answered: where the data comes from, what \u201cnot measured\u201d means, what the Earth-similarity estimate is — astronomy, not astrology.",
    "/faq/", f"""
<section class="hero"><h1>Frequently asked questions</h1></section>
<section>{faq_html(FAQS, level=2)}</section>""", faq_ld(FAQS))

PAGES["privacy/index.html"] = page(
    "Privacy — FarWorlds",
    "Searching, comparing and saving on FarWorlds all run in your browser. There is no account and nothing is uploaded.",
    "/privacy/", """
<section class="hero"><h1>Privacy</h1></section>
<section>
<p>Every tool on FarWorlds runs entirely in your browser: the planet dataset is downloaded once as a
data file, and your searches, filters, comparisons and saved collection are handled on your own
device — they are never sent to a server, logged, or shared. Your saved planets are stored only in
your browser's local storage and are deleted if you clear this site's data. There is no account and
we ask for no personal details. Advertising on this site is served by Adsterra; ad partners may use cookies to show and measure ads.</p>
</section>""")

PAGES["404.html"] = head("Page not found — FarWorlds", "That page is not here.", "/404.html", noindex=True) + """
<section class="hero"><h1>404 — <span>no such world</span></h1>
<p class="lede">That page does not exist. The explorer does:</p>
<p><a class="btn" href="/">Open FarWorlds</a></p></section>""" + foot()


def _noscript_planet_index():
    """Static planet index for crawlers/no-JS (25 Dec 2026 fleet sweep:
    3,660 of 6,510 sitemap pages had zero static internal links — planet
    pages were reachable only via the JS explorer + sitemap). Invisible
    <noscript> chunks split across the 8 lists hubs, every planet exactly
    once, sorted by name. No visible design/text/ads change."""
    hubs = ["lists/index.html"] + [f"lists/{s}/index.html" for s, *_ in LISTS] + \
           ["lists/multi-planet-systems/index.html"]
    ordered = sorted(PLANETS, key=lambda p: p["n"].lower())
    per = -(-len(ordered) // len(hubs))
    for i, hub in enumerate(hubs):
        chunk = ordered[i * per:(i + 1) * per]
        links = " ".join(f'<a href="/planet/{p["slug"]}/">{esc(p["n"])}</a>' for p in chunk)
        PAGES[hub] = PAGES[hub].replace(
            "</body>", f"<noscript><nav aria-label=\"All planets index\">{links}</nav></noscript>\n</body>", 1)


def build():
    import shutil
    _noscript_planet_index()
    for _d in ("planet", "lists"):  # generated trees: clear stale pages from earlier builds
        _p = os.path.join(ROOT, _d)
        if os.path.isdir(_p):
            shutil.rmtree(_p)
    urls = []
    for rel, html in PAGES.items():
        path = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        if rel != "404.html":
            urls.append(BASE + ("/" if rel == "index.html" else "/" + rel.replace("index.html", "")))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{u}</loc></url>" for u in sorted(urls)]
    sm.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm) + "\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print(f"FarWorlds built: {len(PAGES)} pages (incl. 404), {len(DETAIL)} planet detail pages, dataset {COUNT_FMT} planets")


if __name__ == "__main__":
    build()
