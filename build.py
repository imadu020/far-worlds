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
       ("Saved", "/saved/"), ("How Planets Are Found", "/how-exoplanets-are-found/"),
       ("Data Sources", "/data-sources/"), ("About", "/about/")]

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
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}{canon}
<meta property="og:type" content="website">
<meta property="og:site_name" content="FarWorlds">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<link rel="icon" href="/assets/img/favicon.ico" sizes="any">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" type="image/png" sizes="48x48" href="/assets/img/favicon-48.png">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/assets/img/favicon-16.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/css/style.css">
<script type="application/ld+json">{ld}</script>
{ld_extra}
</head>
<body>
<header class="site-head">
  <div class="head-in">
    <a class="brand" href="/"><span class="logo-mark"><img src="/assets/img/logo.svg" alt="" width="38" height="38"></span>Far<span>Worlds</span></a>
    <nav>{''.join(f'<a href="{h}">{t}</a>' for t, h in NAV)}</nav>
  </div>
</header>
<main>
<div class="ad-slot leader-slot" data-slot="page-top"></div>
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
    return f"""<div class="ad-slot" data-slot="page-bottom"></div>
</main>
{sisters()}
<footer class="site-foot">
  <div class="site-foot-in">
  <p><strong>FarWorlds</strong> — every confirmed exoplanet in the NASA Exoplanet Archive, made explorable. Data fetched {FETCH_DATE}.</p>
  <p class="foot-note">{DISCLAIMER}</p>
  <p class="small"><a href="/about/">About</a> · <a href="/data-sources/">Data sources</a> · <a href="/faq/">FAQ</a> · <a href="/privacy/">Privacy</a> · <a href="https://webmintpk.pages.dev">WebMint hub — all our websites</a></p>
  </div>
</footer>
<script src="/assets/js/ads.js" defer></script>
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


def page(title, desc, path, body, ld_extra=""):
    if path != "/":
        ld_extra = ld_extra + breadcrumb_ld(title, path)
    return head(title, desc, path, ld_extra) + body + foot()


def faq_ld(faqs):
    data = {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    return '<script type="application/ld+json">' + json.dumps(data) + '</script>'


def faq_html(faqs):
    return "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faqs)


def planet_link(p):
    if p["slug"] in DETAIL_SLUGS:
        return f'<a href="/planet/{p["slug"]}/">{esc(p["n"])}</a>'
    return esc(p["n"])


def planet_table(planets, cols):
    heads = "".join(f"<th>{h}</th>" for h, _ in cols)
    rows = ""
    for p in planets:
        cells = ""
        for _, key in cols:
            if key == "name":
                cells += f"<td>{planet_link(p)}</td>"
            elif key == "sim":
                s = similarity(p)
                cells += f"<td>{'not measured' if s is None else round(s, 2)}</td>"
            else:
                cells += f"<td>{esc(fmt(p.get(key)))}</td>"
        rows += f"<tr>{cells}</tr>"
    return f'<div class="tbl-wrap"><table class="data"><thead><tr>{heads}</tr></thead><tbody>{rows}</tbody></table></div>'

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

LIST_COLS = [("Planet", "name"), ("Host star", "h"), ("Distance (pc)", "dist"),
             ("Radius (R⊕)", "r"), ("Mass (M⊕)", "mass"), ("Discovered", "y")]

LISTS = [
    ("nearest", "Nearest Exoplanets", "The closest confirmed exoplanets to Earth, by the archive's distance to their star system.", NEAREST),
    ("largest", "Largest Exoplanets", "The biggest confirmed exoplanets by measured radius, in Earth radii.", LARGEST),
    ("smallest", "Smallest Exoplanets", "The smallest confirmed exoplanets by measured radius, in Earth radii.", SMALLEST),
    ("hottest", "Hottest Exoplanets", "The hottest confirmed exoplanets by equilibrium temperature, in kelvin.", HOTTEST),
    ("most-recent", "Most Recent Discoveries", "The most recently discovered confirmed exoplanets in the archive.", RECENT),
    ("most-earth-like", "Most Earth-Like (Estimate)", "Ranked by our Earth-similarity estimate (radius + temperature only — not a habitability verdict).", MOST_SIMILAR),
]

METHOD_COUNTS = Counter(p["m"] for p in PLANETS if p.get("m"))
YEAR_MIN = min(p["y"] for p in PLANETS if p.get("y") is not None)
YEAR_MAX = max(p["y"] for p in PLANETS if p.get("y") is not None)
SYSTEMS = len(_systems)

FAQS = [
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
PAGES["index.html"] = page(
    f"FarWorlds — Explore All {COUNT_FMT} Confirmed Exoplanets",
    f"Search and filter all {COUNT_FMT} confirmed exoplanets from the NASA Exoplanet Archive — by method, year, distance and size. Compare and save, no sign-up.",
    "/", f"""
<section class="hero">
  <p class="kicker">Free · No sign-up · Real NASA data</p>
  <h1>Every confirmed exoplanet — <span>{COUNT_FMT} worlds, one explorer</span></h1>
  <p class="lede">The complete NASA Exoplanet Archive ({COUNT_FMT} planets in {SYSTEMS:,} systems,
  fetched {FETCH_DATE}) with the scientist-grade interface stripped away. Filter by how a planet was
  found, when, how far away it is and how big it is — results update as you type.</p>
</section>
<div data-potd></div>
<div class="tool" data-explorer>
  <form class="tool-form" autocomplete="off" onsubmit="return false">
    <label class="fld fld-big">Search planets or host stars
      <input type="text" data-f-q autocomplete="off" placeholder="e.g. TRAPPIST-1, Kepler, Proxima">
    </label>
    <div class="filters">
      <label class="fld">Discovery method
        <select data-f-method><option value="">All methods</option>{_method_opts}</select></label>
      <label class="fld">Discovered from <input type="number" data-f-yearMin min="{YEAR_MIN}" max="{YEAR_MAX}" placeholder="{YEAR_MIN}"></label>
      <label class="fld">Discovered to <input type="number" data-f-yearMax min="{YEAR_MIN}" max="{YEAR_MAX}" placeholder="{YEAR_MAX}"></label>
      <label class="fld">Max distance (pc) <input type="number" data-f-distMax min="0" step="any" placeholder="any"></label>
      <label class="fld">Min radius (R⊕) <input type="number" data-f-rMin min="0" step="any" placeholder="any"></label>
      <label class="fld">Max radius (R⊕) <input type="number" data-f-rMax min="0" step="any" placeholder="any"></label>
      <label class="fld">Sort by
        <select data-f-sort>
          <option value="n:asc">Name A–Z</option><option value="dist:asc">Nearest first</option>
          <option value="dist:desc">Farthest first</option><option value="r:desc">Largest first</option>
          <option value="r:asc">Smallest first</option><option value="y:desc">Newest first</option>
          <option value="sim:desc">Most Earth-like (estimate)</option>
        </select></label>
      <label class="fld fld-inline"><input type="checkbox" data-f-measured> Has measured radius &amp; mass</label>
    </div>
    <p class="result-count" data-f-count role="status"></p>
    <div class="cards" data-f-results></div>
  </form>
</div>
<div class="ad-slot" data-slot="in-content"></div>
<section>
  <h2>Start with a list — every one computed from the data</h2>
  <div class="cards">
    {''.join(f'<a class="card" href="/lists/{s}/"><span class="card-title">{t}</span><span class="card-ex">{d}</span><span class="card-go">Open the list →</span></a>' for s, t, d, _ in LISTS)}
    <a class="card" href="/lists/multi-planet-systems/"><span class="card-title">Multi-Planet Systems</span><span class="card-ex">Star systems with the most confirmed planets — TRAPPIST-1 and its rivals, counted from the archive itself.</span><span class="card-go">Open the list →</span></a>
  </div>
</section>
<section>
  <h2>Honest about what the numbers mean</h2>
  <div class="steps">
    <div class="step"><strong>Nothing is filled in</strong>If the archive has not measured a planet's mass, this site says \u201cnot measured\u201d. No invented figures, ever.</div>
    <div class="step"><strong>The similarity score is labelled</strong>Our Earth-similarity figure uses only radius and equilibrium temperature. It is {SIM_LABEL}.</div>
    <div class="step"><strong>This is astronomy</strong>Real planets and real measurements from NASA's archive — not astrology.</div>
    <div class="step"><strong>Private by design</strong>Search, compare and your saved collection all run in your browser. Saved planets live only in this browser's local storage.</div>
  </div>
</section>
<section><h2>Questions, answered honestly</h2>{faq_html(FAQS)}</section>""",
    faq_ld(FAQS))

# ------------------------------------------------------------ list pages
PAGES["lists/index.html"] = page(
    "Exoplanet Lists — Nearest, Largest, Hottest & More | FarWorlds",
    "Curated exoplanet lists computed from the NASA Exoplanet Archive: nearest, largest, smallest, hottest, most recent, most Earth-like, multi-planet systems.",
    "/lists/", f"""
<section class="hero"><p class="kicker">Lists</p><h1>Exoplanet lists, <span>computed — not hand-picked</span></h1>
<p class="lede">Every list below is generated by the build from the archive data itself. When the archive grows, the lists change.</p></section>
<section><div class="cards">
{''.join(f'<a class="card" href="/lists/{s}/"><span class="card-title">{t}</span><span class="card-ex">{d}</span><span class="card-go">Open →</span></a>' for s, t, d, _ in LISTS)}
<a class="card" href="/lists/multi-planet-systems/"><span class="card-title">Multi-Planet Systems</span><span class="card-ex">Systems ranked by how many confirmed planets they hold.</span><span class="card-go">Open →</span></a>
</div></section>""")

for _slug, _title, _desc, _items in LISTS:
    _cols = LIST_COLS + ([("Similarity estimate", "sim")] if _slug == "most-earth-like" else [])
    PAGES[f"lists/{_slug}/index.html"] = page(
        f"{_title} — Top {len(_items)} | FarWorlds",
        _desc + f" Top {len(_items)} from NASA Exoplanet Archive data.",
        f"/lists/{_slug}/", f"""
<section class="hero"><p class="kicker">Lists</p><h1>{_title}</h1>
<p class="lede">{_desc}</p>
<p class="small">Computed from the NASA Exoplanet Archive (Planetary Systems Composite Data), fetched {FETCH_DATE}. Membership is decided by the data, not by hand.</p></section>
<section>{planet_table(_items, _cols)}</section>""")

_multi_rows = ""
for _h, _ps in MULTI:
    _names = ", ".join(planet_link(p) for p in sorted(_ps, key=lambda p: p["n"]))
    _multi_rows += f'<tr><th>{esc(_h)}</th><td>{len(_ps)}</td><td>{_names}</td></tr>'
PAGES["lists/multi-planet-systems/index.html"] = page(
    "Multi-Planet Systems — Systems With the Most Confirmed Planets | FarWorlds",
    f"The star systems with the most confirmed exoplanets, counted from the archive: {len(_systems):,} systems hold {COUNT_FMT} planets, and these hold the most each.",
    "/lists/multi-planet-systems/", f"""
<section class="hero"><p class="kicker">Lists</p><h1>Multi-planet systems</h1>
<p class="lede">Ranked by the number of confirmed planets per host star, counted directly from the
archive data fetched {FETCH_DATE}. Single-planet systems are not listed.</p></section>
<section><div class="tbl-wrap"><table class="data"><thead><tr><th>Host star</th><th>Planets</th><th>Planets in the system</th></tr></thead>
<tbody>{_multi_rows}</tbody></table></div></section>""")

# ------------------------------------------------------------ compare + saved
PAGES["compare/index.html"] = page(
    "Compare Exoplanets Side by Side | FarWorlds",
    "Compare up to 3 exoplanets side by side — radius, mass, distance, temperature, discovery method — every figure straight from the NASA Exoplanet Archive.",
    "/compare/", f"""
<section class="hero"><p class="kicker">Compare</p><h1>Compare up to 3 planets, <span>side by side</span></h1>
<p class="lede">Pick planets from the full archive list and see their measured figures in one table.
Anything the archive has not measured shows as \u201cnot measured\u201d — on every planet, equally.</p></section>
<div data-compare>
  <div class="filters"><label class="fld">Add a planet
    <select data-cmp-select></select></label>
    <p><button class="btn" type="button" data-cmp-add>Add to comparison</button></p></div>
  <p class="small" data-cmp-note role="status"></p>
  <div data-cmp-table></div>
</div>
<div class="ad-slot" data-slot="in-content"></div>""")

PAGES["saved/index.html"] = page(
    "Your Saved Planets | FarWorlds",
    "The exoplanets you saved in this browser, kept in local storage — no account, nothing uploaded.",
    "/saved/", """
<section class="hero"><p class="kicker">Saved Collection</p><h1>Your saved planets</h1>
<p class="lede">Planets you starred in the explorer wait for you here. The collection is stored only
in this browser (localStorage): clear this site's data and it is gone, and it does not follow you to
another device. We say so up front.</p></section>
<div class="cards" data-saved-list></div>""")

# ------------------------------------------------------------ planet detail pages
for _p in DETAIL:
    _sim = similarity(_p)
    _sim_html = (f"<tr><th>Earth-similarity estimate</th><td>{round(_sim, 2)} "
                 f"<span class='small'>({SIM_LABEL})</span></td></tr>") if _sim is not None else \
                "<tr><th>Earth-similarity estimate</th><td>not measured (needs both radius and equilibrium temperature)</td></tr>"
    _siblings = sorted((q for q in PLANETS if q["h"] == _p["h"] and q["slug"] != _p["slug"]), key=lambda q: q["n"])
    _sib_html = ""
    if _siblings:
        _sib_html = ("<section><h2>Other planets around " + esc(_p["h"]) + "</h2><p>" +
                     ", ".join(planet_link(q) for q in _siblings) + "</p></section>")
    PAGES[f"planet/{_p['slug']}/index.html"] = page(
        f"{esc(_p['n'])} — Exoplanet Facts | FarWorlds",
        f"{esc(_p['n'])}: radius {fmt(_p['r'], ' Earth radii')}, distance {fmt(_p['dist'], ' pc')}, discovered {fmt(_p['y'])}"
        f" by {esc(fmt(_p['m']))}. NASA Exoplanet Archive data.",
        f"/planet/{_p['slug']}/", f"""
<section class="hero"><p class="kicker">Exoplanet</p><h1>{esc(_p['n'])}</h1>
<p class="lede">A confirmed exoplanet orbiting {esc(_p['h'])}. Every figure below is the archive's
own value; anything not measured is labelled exactly that.</p>
<p><button type="button" class="save-btn" data-save="{esc(_p['slug'])}" aria-pressed="false">☆ Save</button>
<a class="cmp-add" href="/compare/?add={esc(_p['slug'])}">Compare this planet</a></p></section>
<section><table class="data"><tbody>
<tr><th>Host star</th><td>{esc(_p['h'])}</td></tr>
<tr><th>Star spectral type</th><td>{esc(fmt(_p['sp']))}</td></tr>
<tr><th>Stars in system</th><td>{esc(fmt(_p['snum']))}</td></tr>
<tr><th>Distance from Earth</th><td>{fmt(_p['dist'], ' parsecs')}{'' if _p['dist'] is None else f" (≈ {fmt(ly(_p['dist']))} light-years)"}</td></tr>
<tr><th>Radius</th><td>{fmt(_p['r'], ' Earth radii (R⊕)')}</td></tr>
<tr><th>Mass</th><td>{fmt(_p['mass'], ' Earth masses (M⊕)')}</td></tr>
<tr><th>Orbital period</th><td>{fmt(_p['per'], ' days')}</td></tr>
<tr><th>Equilibrium temperature</th><td>{fmt(_p['eqt'], ' K')}</td></tr>
{_sim_html}
<tr><th>Discovered</th><td>{fmt(_p['y'])}</td></tr>
<tr><th>Discovery method</th><td>{esc(fmt(_p['m']))}</td></tr>
<tr><th>Discovery facility</th><td>{esc(fmt(_p['fac']))}</td></tr>
</tbody></table>
<p class="small">Source: NASA Exoplanet Archive, Planetary Systems Composite Data, fetched {FETCH_DATE}.
See <a href="/data-sources/">Data Sources</a>.</p></section>
{_sib_html}""")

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
_blurb_html = "".join(f"<h3>{esc(m)} — {c:,} planets</h3><p>{METHOD_BLURBS.get(m, '')}</p>"
                      for m, c in METHOD_COUNTS.most_common())
PAGES["how-exoplanets-are-found/index.html"] = page(
    "How Exoplanets Are Found — Every Discovery Method, Counted | FarWorlds",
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
    "FAQ — FarWorlds",
    "FarWorlds questions answered: where the data comes from, what \u201cnot measured\u201d means, what the Earth-similarity estimate is — astronomy, not astrology.",
    "/faq/", f"""
<section class="hero"><h1>Frequently asked questions</h1></section>
<section>{faq_html(FAQS)}</section>""", faq_ld(FAQS))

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
we ask for no personal details. Advertising slots on this site are reserved for Adsterra; while the
ad setup is being completed the slots may appear empty, and once ads are active, ad partners may use
cookies to show and measure ads.</p>
</section>""")

PAGES["404.html"] = head("Page not found — FarWorlds", "That page is not here.", "/404.html", noindex=True) + """
<section class="hero"><h1>404 — <span>no such world</span></h1>
<p class="lede">That page does not exist. The explorer does:</p>
<p><a class="btn" href="/">Open FarWorlds</a></p></section>""" + foot()


def build():
    import shutil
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
