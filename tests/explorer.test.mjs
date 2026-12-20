// FarWorlds verification — run AFTER `python3 tools/build_data.py` + `python3 build.py`:
//   node tests/explorer.test.mjs
import { readFileSync, readdirSync } from "node:fs";
import vm from "node:vm";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { similarity, filterPlanets, planetOfDay, toggleSaved, loadSaved, fmt, ly, travelTime, betaFromKms, sizeVsEarth, randomPlanet, randomPool, savedCsv } = require("../assets/js/explorer.js");

let pass = 0, fail = 0;
function check(name, cond) {
  if (cond) { pass++; console.log("  PASS", name); }
  else { fail++; console.log("  FAIL", name); }
}
const read = (rel) => readFileSync(new URL("../" + rel, import.meta.url), "utf8");
const planets = JSON.parse(read("assets/data/planets.json"));
const meta = JSON.parse(read("assets/data/meta.json"));

/* ---------- dataset integrity ---------- */
check("baked JSON row count equals fetched CSV row count (meta)", planets.length === meta.rows_csv);
check("meta rows_baked matches baked JSON", meta.rows_baked === planets.length);
check("dataset is the full archive (over 6,000 planets)", planets.length > 6000);
check("no missing/NaN/undefined pl_name or hostname in any row",
  planets.every((p) => typeof p.n === "string" && p.n.length > 0 && typeof p.h === "string" && p.h.length > 0));
check("slugs are unique", new Set(planets.map((p) => p.slug)).size === planets.length);
check("every numeric field is null or a finite number",
  planets.every((p) => ["snum", "pnum", "y", "per", "r", "mass", "eqt", "dist"].every(
    (k) => p[k] === null || (typeof p[k] === "number" && Number.isFinite(p[k])))));
check("no 'NaN' or 'undefined' strings anywhere in the baked JSON",
  !read("assets/data/planets.json").includes("NaN") && !read("assets/data/planets.json").includes("undefined"));

/* ---------- filter logic on a fixture subset ---------- */
const fixture = [
  { n: "A b", slug: "a-b", h: "A", m: "Transit", y: 2020, r: 1.1, mass: 1, dist: 10, eqt: 270, per: 5, sp: "G", snum: 1, pnum: 1, fac: "X" },
  { n: "B b", slug: "b-b", h: "B", m: "Radial Velocity", y: 2010, r: 5, mass: 50, dist: 100, eqt: 900, per: 300, sp: "K", snum: 1, pnum: 1, fac: "Y" },
  { n: "C b", slug: "c-b", h: "C", m: "Transit", y: 2005, r: null, mass: null, dist: 40, eqt: null, per: 9, sp: "M", snum: 1, pnum: 1, fac: "Z" },
];
const onlyTransit = filterPlanets(fixture, { method: "Transit" });
check("method filter returns only that method",
  onlyTransit.length === 2 && onlyTransit.every((p) => p.m === "Transit"));
check("measured filter requires radius AND mass",
  filterPlanets(fixture, { measured: true }).map((p) => p.n).join() === "A b,B b");
check("distance filter excludes farther and unmeasured-distance rows",
  filterPlanets(fixture, { distMax: 50 }).map((p) => p.n).join() === "A b,C b");
check("year range filter works", filterPlanets(fixture, { yearMin: 2015 }).map((p) => p.n).join() === "A b");
check("search matches planet and host names",
  filterPlanets(fixture, { q: "c" }).map((p) => p.n).join() === "C b");

/* ---------- similarity index ---------- */
check("similarity is 0–1 bounded for every planet in the dataset",
  planets.every((p) => { const s = similarity(p); return s === null || (s >= 0 && s <= 1); }));
check("similarity is null when radius or temperature is not measured",
  similarity(fixture[2]) === null);
check("an exact Earth twin (1 R⊕, 270 K) scores 1",
  similarity({ r: 1, eqt: 270 }) === 1);
const prox = planets.find((p) => p.n === "Proxima Cen b");
const trapE = planets.find((p) => p.n === "TRAPPIST-1 e");
if (prox) check("Proxima Cen b present and scores sensibly (>= 0.75)", similarity(prox) >= 0.75);
if (trapE) check("TRAPPIST-1 e present and scores sensibly (>= 0.75)", similarity(trapE) >= 0.75);
if (prox && trapE) check("TRAPPIST-1 e (in the temperature band) ranks at least Proxima Cen b",
  similarity(trapE) >= similarity(prox));

/* ---------- planet of the day ---------- */
check("planet of the day is deterministic for a fixed date",
  planetOfDay(planets, "2026-12-07").slug === planetOfDay(planets, "2026-12-07").slug);
check("planet of the day comes from the dataset",
  planets.includes(planetOfDay(planets, "2026-12-07")));

/* ---------- saved collection ---------- */
const mem = { _v: null, getItem() { return this._v; }, setItem(k, v) { this._v = v; } };
toggleSaved("a-b", mem);
check("saved collection round-trips through storage", loadSaved(mem).join() === "a-b");
toggleSaved("a-b", mem);
check("toggling again removes the planet", loadSaved(mem).length === 0);

/* ---------- detail pages cover EVERY planet (8 Dec 2026 deep review) ----------
   The old 1,500-page cap left explorer cards and the planet of the day
   linking to unbuilt pages (the Largest top-5 all 404'd). The cap is gone:
   every planet in the dataset must have a built page. */
const builtDirs = new Set(readdirSync(new URL("../planet/", import.meta.url)));
check(`detail pages (${builtDirs.size}) cover every planet in the dataset (${planets.length})`,
  builtDirs.size === planets.length && planets.every((p) => builtDirs.has(p.slug)));

/* ---------- display formatter: strings must not become NaN ---------- */
check("fmt passes strings through untouched (compare Host/Method/Star rows)",
  fmt("Transit") === "Transit" && fmt("Radial Velocity") === "Radial Velocity" && fmt("M5.5 V") === "M5.5 V");
check("fmt rounds numbers to 3dp", fmt(1.30119) === "1.301" && fmt(11.18465) === "11.185");
check("fmt shows unmeasured values honestly", fmt(null) === "not measured" && fmt(undefined) === "not measured");
check("light-year conversion is the exact parsec factor (1 pc = 3.26156 ly)",
  ly(1.30119) === 4.24 && ly(null) === null);

/* ---------- ads: wired config (website 6270517) + inert hook + slots in built pages ---------- */
const adsSrc = read("assets/js/ads.js");
function memStorage() {
  const m = new Map();
  return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)), removeItem: (k) => m.delete(k) };
}
const opened = [];
const sandbox = {
  console, setTimeout, setInterval: () => 0, clearInterval: () => {}, location: { pathname: "/" }, getComputedStyle: () => ({ display: "block" }), sessionStorage: memStorage(),
  document: { readyState: "complete", addEventListener: () => {}, querySelector: () => null, querySelectorAll: () => [],
    createElement: () => ({ appendChild: () => {}, setAttribute: () => {}, querySelectorAll: () => [], classList: { add: () => {} } }) },
  open: (url, target) => { opened.push({ url, target }); return null; },
};
sandbox.window = sandbox;
vm.createContext(sandbox);
vm.runInContext(adsSrc, sandbox);
check("ADS_CONFIG: exactly one Native slot, no other formats",
  Object.keys(sandbox.ADS_CONFIG.slots).join() === "native" && !("smartlink" in sandbox.ADS_CONFIG));
check("ads.js carries this site's own invoke keys (6270517)",
  !adsSrc.includes("ba9fb72e4c0f34d0d2b3d0c38fe09c00") &&
  !adsSrc.includes("3f5629145818378332074f806c61b144") &&
  adsSrc.includes("https://bauval.org/21/646e6c20a68ab63a744da9b5482ea151/invoke.js") &&
  adsSrc.includes('id=\\"container-646e6c20a68ab63a744da9b5482ea151\\"'));
check("noteGenuineDownload inert (no smartlink)",
  sandbox.noteGenuineDownload() === false && opened.length === 0);
const count = (html, slot) => html.split(`data-slot="${slot}"`).length - 1;
for (const rel of ["index.html", "compare/index.html", "planet/proxima-cen-b/index.html", "lists/index.html", "lists/nearest/index.html"]) {
  const html = read(rel);
  check(`${rel}: exactly one Native slot, no other slots`,
    count(html, "native") === 1 && count(html, "page-top") === 0 &&
    count(html, "page-bottom") === 0 && count(html, "in-content") === 0);
}
for (const rel of ["about/index.html", "privacy/index.html", "404.html"]) {
  check(`${rel}: ad-free`, !read(rel).includes('class="ad-slot'));
}
check("nearest copy: Proxima Cen b and d, no duplicate name",
  read("lists/nearest/index.html").includes("Proxima Cen b</strong> and <strong>Proxima Cen d") &&
  !read("index.html").includes("Proxima Cen b and Proxima Cen b") &&
  !read("lists/index.html").includes("Proxima Cen b and Proxima Cen b"));
check("homepage: snapshot date + count + astronomy-not-astrology, all filter controls labelled",
  read("index.html").includes("NASA Exoplanet Archive snapshot fetched 18 December 2026") &&
  read("index.html").includes("6,488 confirmed planets") &&
  read("index.html").includes("astronomy, not astrology") &&
  ["filter-search","filter-method","filter-year-from","filter-year-to","filter-distance-max","filter-radius-min","filter-radius-max","filter-temperature-min","filter-sort","filter-measured"].every((id) => read("index.html").includes(`id="${id}" aria-label="`)));
check("sitemap URL count matches built pages (minus 404)",
  (read("sitemap.xml").match(/<loc>/g) || []).length === planets.length + 22);


/* ---------- 11 Dec 2026 enhancement: travel / size / random / CSV ---------- */
const proxTrip = travelTime(ly(prox.dist), 0.1);
check("Proxima Cen b at 10% c: ~42.4 Earth years", Math.abs(proxTrip.earthYears - 42.44) < 0.1);
check("ship time is shorter than Earth time at 10% c (gamma > 1)",
  proxTrip.shipYears < proxTrip.earthYears && proxTrip.gamma > 1.005 && proxTrip.gamma < 1.006);
check("travelTime rejects speed >= c and missing distance",
  travelTime(4.24, 1) === null && travelTime(4.24, 1.5) === null && travelTime(null, 0.1) === null && travelTime(4.24, 0) === null);
check("Voyager-speed trip to Proxima is ~75,000 years",
  Math.abs(travelTime(ly(prox.dist), betaFromKms(17)).earthYears - 74800) < 1500);
const trapSize = sizeVsEarth(trapE);
check("TRAPPIST-1 e radius in km = 0.92 x 6371", Math.abs(trapSize.radiusKm - 5861.32) < 0.01);
check("TRAPPIST-1 e gravity ratio = M/R^2", Math.abs(trapSize.gravityRatio - 0.692 / 0.92 ** 2) < 1e-9);
check("sizeVsEarth: unmeasured radius -> null; unmeasured mass -> gravity null",
  sizeVsEarth({ r: null, mass: 1 }) === null && sizeVsEarth({ r: 2, mass: null }).gravityRatio === null);
check("Earth twin volume ratio is 1, double-radius is 8",
  sizeVsEarth({ r: 1, mass: 1 }).volumeRatio === 1 && sizeVsEarth({ r: 2, mass: 8 }).volumeRatio === 8);
check("randomPlanet is uniform-pool pick with injectable rand",
  randomPlanet(planets, () => 0).slug === planets[0].slug &&
  randomPlanet(planets, () => 0.999999).slug === planets[planets.length - 1].slug &&
  randomPlanet([], () => 0.5) === null);
const nearPool = randomPool(planets, { near: true });
check("random pool 'within 50 ly' matches independent count and contains Proxima Cen b",
  nearPool.length === planets.filter((p) => p.dist != null && ly(p.dist) <= 50).length &&
  nearPool.some((p) => p.slug === "proxima-cen-b"));
check("temperature filter (hot giants preset basis) works",
  filterPlanets(fixture, { eqtMin: 500 }).map((p) => p.n).join() === "B b");
const csv = savedCsv([prox, trapE]);
check("saved CSV: header + one row per planet, own-result content matches",
  csv.startsWith("planet,host_star,") && csv.trim().split("\n").length === 3 &&
  csv.includes("Proxima Cen b") && csv.includes("https://far-worlds.pages.dev/planet/trappist-1-e/"));
for (const rel of ["how-many-exoplanets/index.html", "travel-time-calculator/index.html",
                   "random-exoplanet/index.html", "size-comparison/index.html",
                   "proxima-centauri-b/index.html", "what-is-an-exoplanet/index.html"]) {
  const html = read(rel);
  check(`${rel}: built, canonical, exactly one Native slot, in sitemap`,
    html.includes('rel="canonical"') && count(html, "native") === 1 &&
    count(html, "page-top") === 0 && count(html, "page-bottom") === 0 && count(html, "in-content") === 0 &&
    read("sitemap.xml").includes(rel.replace("index.html", "")));
}
check("homepage: presets, show-more, SearchAction, query-led title",
  read("index.html").includes('data-preset="nearest"') && read("index.html").includes("data-f-more") &&
  read("index.html").includes("SearchAction") && read("index.html").includes("Exoplanet Explorer"));
check("compare: search picker (no 6,476-option select), Earth reference in JS",
  read("compare/index.html").includes("data-cmp-input") && !read("compare/index.html").includes("data-cmp-select"));
check("saved page: genuine CSV download button", read("saved/index.html").includes("data-saved-export"));
check("planet page: derived gravity + travel + tool links, rank badge on Proxima Cen b",
  read("planet/proxima-cen-b/index.html").includes("Surface gravity") &&
  read("planet/proxima-cen-b/index.html").includes("/travel-time-calculator/?planet=proxima-cen-b") &&
  read("planet/proxima-cen-b/index.html").includes("rank-badge"));
check("how-many page: computed count + year table + Dataset schema",
  read("how-many-exoplanets/index.html").includes(planets.length.toLocaleString("en-US")) &&
  read("how-many-exoplanets/index.html").includes('"@type": "Dataset"') ||
  read("how-many-exoplanets/index.html").includes('"@type":"Dataset"'));

check("proxima guide: speed picker, b-vs-d table, habitable-zone honesty, native slot, FAQ schema",
  read("proxima-centauri-b/index.html").includes("data-proxima") &&
  read("proxima-centauri-b/index.html").includes("data-p-copy") &&
  read("proxima-centauri-b/index.html").includes("Proxima Cen d") &&
  read("proxima-centauri-b/index.html").includes("does not mean habitable") &&
  count(read("proxima-centauri-b/index.html"), "native") === 1 &&
  read("proxima-centauri-b/index.html").includes("FAQPage"));
check("what-is page: generated (native slot, current count, no stale 6,476)",
  count(read("what-is-an-exoplanet/index.html"), "native") === 1 &&
  read("what-is-an-exoplanet/index.html").includes(planets.length.toLocaleString("en-US")) &&
  !read("what-is-an-exoplanet/index.html").includes("6,476"));
check("homepage: current count everywhere (no hardcoded stale count), proxima + what-is cards",
  !read("index.html").includes("6,476") &&
  read("index.html").includes("/proxima-centauri-b/") &&
  read("index.html").includes("/what-is-an-exoplanet/"));
check("travelTime proxima voyager ~74,800 years (picker maths)",
  Math.abs(travelTime(1.30119 * 3.26156, betaFromKms(17)).earthYears - 74800) < 300);

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
