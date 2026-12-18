/* FarWorlds — explorer engine. Pure logic (exported for Node tests) plus the
   browser UI. Every figure shown comes from the baked NASA Exoplanet Archive
   data in /assets/data/planets.json — nothing is estimated except the
   clearly-labelled similarity estimate below. */
"use strict";

/* Earth-similarity ESTIMATE: a rough size-and-temperature similarity
   estimate, NOT a habitability verdict. Computed only from radius and
   equilibrium temperature: radius closeness to 1 Earth radius, and
   equilibrium-temperature closeness to the 255–290 K band. Returns a
   number in [0,1], or null when radius or temperature is not measured. */
function similarity(p) {
  if (!p || p.r == null || p.eqt == null || !(p.r > 0)) return null;
  var rComp = 1 / (1 + Math.abs(Math.log(p.r)));
  var tComp;
  if (p.eqt >= 255 && p.eqt <= 290) tComp = 1;
  else {
    var d = p.eqt < 255 ? 255 - p.eqt : p.eqt - 290;
    tComp = Math.max(0, 1 - d / 150);
  }
  var v = Math.sqrt(rComp * tComp);
  return Math.min(1, Math.max(0, v));
}

/* Display formatter: numbers round to 3dp; strings pass through untouched
   (the compare table's Host star / Method / Star type rows showed "NaN"
   when this rounded strings — fixed in the 8 Dec 2026 deep review). */
function fmt(v, unit) {
  if (v == null) return "not measured";
  if (typeof v === "number") return (Math.round(v * 1000) / 1000) + (unit || "");
  return String(v);
}

/* Light-years for a parsec distance (unit conversion, not a measurement). */
function ly(pc) { return pc == null ? null : Math.round(pc * 3.26156 * 100) / 100; }

function filterPlanets(list, o) {
  o = o || {};
  var q = (o.q || "").toLowerCase();
  return list.filter(function (p) {
    if (q && p.n.toLowerCase().indexOf(q) === -1 && p.h.toLowerCase().indexOf(q) === -1) return false;
    if (o.method && p.m !== o.method) return false;
    if (o.yearMin != null && (p.y == null || p.y < o.yearMin)) return false;
    if (o.yearMax != null && (p.y == null || p.y > o.yearMax)) return false;
    if (o.distMax != null && (p.dist == null || p.dist > o.distMax)) return false;
    if (o.rMin != null && (p.r == null || p.r < o.rMin)) return false;
    if (o.rMax != null && (p.r == null || p.r > o.rMax)) return false;
    if (o.eqtMin != null && (p.eqt == null || p.eqt < o.eqtMin)) return false;
    if (o.measured && (p.r == null || p.mass == null)) return false;
    return true;
  });
}

function sortPlanets(list, key, dir) {
  dir = dir === "desc" ? -1 : 1;
  return list.slice().sort(function (a, b) {
    var av = key === "sim" ? similarity(a) : a[key];
    var bv = key === "sim" ? similarity(b) : b[key];
    if (av == null && bv == null) return a.n.localeCompare(b.n);
    if (av == null) return 1;
    if (bv == null) return -1;
    if (typeof av === "string") return dir * av.localeCompare(bv);
    return dir * (av - bv);
  });
}

/* Deterministic planet of the day: FNV-1a hash of the YYYY-MM-DD string. */
function planetOfDay(list, dateStr) {
  if (!list.length) return null;
  var h = 2166136261;
  for (var i = 0; i < dateStr.length; i++) {
    h ^= dateStr.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return list[Math.abs(h) % list.length];
}

function todayStr(d) {
  d = d || new Date();
  function z(n) { return (n < 10 ? "0" : "") + n; }
  return d.getFullYear() + "-" + z(d.getMonth() + 1) + "-" + z(d.getDate());
}

/* Saved collection (localStorage) */
var SAVE_KEY = "farworlds-saved";
function loadSaved(store) {
  try { return JSON.parse((store || localStorage).getItem(SAVE_KEY) || "[]"); }
  catch (e) { return []; }
}
function toggleSaved(slug, store) {
  store = store || localStorage;
  var s = loadSaved(store);
  var i = s.indexOf(slug);
  if (i >= 0) s.splice(i, 1); else s.push(slug);
  try { store.setItem(SAVE_KEY, JSON.stringify(s)); } catch (e) {}
  return s;
}


/* ---------------- travel time (11 Dec 2026) ----------------
   Constant-speed cruise only. Earth-frame time = distance (ly) / beta,
   where beta is speed as a fraction of light speed (light covers 1 ly
   per year). Ship-frame time divides by the Lorentz factor gamma.
   Returns null for impossible inputs (no distance, speed <= 0 or >= c). */
var C_KMS = 299792.458;
function travelTime(distLy, beta) {
  if (distLy == null || !(distLy > 0) || beta == null || !(beta > 0) || beta >= 1) return null;
  var gamma = 1 / Math.sqrt(1 - beta * beta);
  var earthYears = distLy / beta;
  return { distLy: distLy, beta: beta, kms: beta * C_KMS, gamma: gamma,
           earthYears: earthYears, shipYears: earthYears / gamma,
           lightYears: distLy };
}
function betaFromKms(kms) { return kms == null || !(kms > 0) ? null : kms / C_KMS; }

/* ---------------- size vs Earth (11 Dec 2026) ----------------
   Derived arithmetic on archive values only. Earth mean radius 6,371 km.
   Gravity/escape/density need measured mass AND radius, else null. */
var EARTH_RADIUS_KM = 6371;
function sizeVsEarth(p) {
  if (!p || p.r == null || !(p.r > 0)) return null;
  var out = { radiusEarth: p.r, radiusKm: p.r * EARTH_RADIUS_KM,
              diameterKm: 2 * p.r * EARTH_RADIUS_KM,
              volumeRatio: Math.pow(p.r, 3), massEarth: p.mass == null ? null : p.mass,
              gravityRatio: null, escapeRatio: null, densityRatio: null };
  if (p.mass != null && p.mass > 0) {
    out.gravityRatio = p.mass / (p.r * p.r);
    out.escapeRatio = Math.sqrt(p.mass / p.r);
    out.densityRatio = p.mass / Math.pow(p.r, 3);
  }
  return out;
}

/* ---------------- random planet (11 Dec 2026) ----------------
   Uniform pick from a pool; rand is injectable for tests. */
function randomPlanet(list, rand) {
  if (!list || !list.length) return null;
  var r = (rand || Math.random)();
  if (!(r >= 0)) r = 0;
  if (r >= 1) r = 0.999999999;
  return list[Math.floor(r * list.length)];
}
function randomPool(list, o) {
  o = o || {};
  return list.filter(function (p) {
    if (o.near && (p.dist == null || ly(p.dist) > 50)) return false;
    if (o.earthSized && (p.r == null || p.r < 0.8 || p.r > 1.5)) return false;
    if (o.sim08) { var s = similarity(p); if (s == null || s < 0.8) return false; }
    if (o.recentFrom != null && (p.y == null || p.y < o.recentFrom)) return false;
    return true;
  });
}

/* Saved-collection CSV (genuine download on the Saved page). */
function savedCsv(planets) {
  function cell(v) {
    if (v == null) return "";
    var t = String(v);
    return /[",\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t;
  }
  var head = "planet,host_star,distance_parsecs,distance_light_years,radius_earth_radii,mass_earth_masses,orbital_period_days,equilibrium_temp_k,discovery_year,discovery_method,discovery_facility,farworlds_url";
  var rows = planets.map(function (p) {
    return [p.n, p.h, p.dist, ly(p.dist), p.r, p.mass, p.per, p.eqt, p.y, p.m, p.fac,
            "https://far-worlds.pages.dev/planet/" + p.slug + "/"].map(cell).join(",");
  });
  return [head].concat(rows).join("\n") + "\n";
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { similarity, filterPlanets, sortPlanets, planetOfDay, todayStr, loadSaved, toggleSaved, SAVE_KEY, fmt, ly, travelTime, betaFromKms, sizeVsEarth, randomPlanet, randomPool, savedCsv, C_KMS };
}

/* ---------------- browser UI ---------------- */
if (typeof document !== "undefined") {
  var PLANETS = null;
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function load() {
    if (PLANETS) return Promise.resolve(PLANETS);
    return fetch("/assets/data/planets.json").then(function (r) { return r.json(); })
      .then(function (d) { PLANETS = d; return d; });
  }
  function saveBtn(p) {
    var saved = loadSaved().indexOf(p.slug) >= 0;
    return '<button type="button" class="save-btn" data-save="' + esc(p.slug) + '" aria-pressed="' + saved + '">' + (saved ? "★ Saved" : "☆ Save") + "</button>";
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest ? e.target.closest("[data-save]") : null;
    if (!b) return;
    var s = toggleSaved(b.getAttribute("data-save"));
    var on = s.indexOf(b.getAttribute("data-save")) >= 0;
    b.textContent = on ? "★ Saved" : "☆ Save";
    b.setAttribute("aria-pressed", on);
    if (document.querySelector("[data-saved-list]")) renderSaved();
  });

  function card(p) {
    var sim = similarity(p);
    return '<article class="card planet-card"><h3><a href="/planet/' + esc(p.slug) + '/">' + esc(p.n) + "</a></h3>" +
      '<p class="small">Host star: ' + esc(p.h) + (p.sp ? " (" + esc(p.sp) + ")" : "") + "</p>" +
      "<p>Radius: <strong>" + fmt(p.r, " R⊕") + "</strong> · Distance: <strong>" + fmt(p.dist, " pc") + (p.dist == null ? "" : " (≈ " + fmt(ly(p.dist)) + " ly)") + "</strong><br>" +
      "Discovered: " + (p.y == null ? "not recorded" : p.y) + (p.m ? " · " + esc(p.m) : "") +
      (sim == null ? "" : '<br><span class="sim">Earth-similarity estimate: ' + sim.toFixed(2) + "</span>") + "</p>" +
      saveBtn(p) + ' <a class="cmp-add" href="/compare/?add=' + esc(p.slug) + '">Compare</a></article>';
  }

  function fillDatalist(id, list) {
    var dl = document.getElementById(id);
    if (!dl || dl.children.length) return;
    var frag = document.createDocumentFragment();
    list.slice().sort(function (a, b) { return a.n.localeCompare(b.n); }).forEach(function (p) {
      var op = document.createElement("option"); op.value = p.n; frag.appendChild(op);
    });
    dl.appendChild(frag);
  }
  function findPlanet(list, text) {
    if (!text) return null;
    var t = String(text).trim().toLowerCase();
    return list.find(function (p) { return p.n.toLowerCase() === t || p.slug === t; }) ||
           list.find(function (p) { return p.n.toLowerCase().indexOf(t) === 0; }) || null;
  }
  function fmtYears(y) {
    if (y == null || !isFinite(y)) return "—";
    if (y < 1) return Math.round(y * 365.25) + " days";
    if (y < 100) return (Math.round(y * 10) / 10).toLocaleString() + " years";
    return Math.round(y).toLocaleString() + " years";
  }

  function initExplorer() {
    var root = document.querySelector("[data-explorer]");
    if (!root) return;
    var els = {};
    ["q", "method", "yearMin", "yearMax", "distMax", "rMin", "rMax", "eqtMin", "measured", "sort", "count", "results", "more"].forEach(function (k) {
      els[k] = root.querySelector("[data-f-" + k + "]");
    });
    var shown = 120, lastOut = [];
    load().then(function (list) {
      /* Shareable filters: /?q=TRAPPIST-1, /?method=Transit (SearchAction + method links). */
      var params = new URLSearchParams(location.search);
      if (params.get("q")) els.q.value = params.get("q");
      if (params.get("method")) els.method.value = params.get("method");
      if (params.get("sort")) els.sort.value = params.get("sort");
      function num(el) { var v = parseFloat(el.value); return isNaN(v) ? null : v; }
      function render() {
        els.results.innerHTML = lastOut.slice(0, shown).map(card).join("") ||
          '<p class="no-results">No planets match those filters. Try widening the distance or clearing a filter — the archive has ' + list.length.toLocaleString() + ' planets in total.</p>';
        if (els.more) {
          els.more.hidden = lastOut.length <= shown;
          els.more.textContent = "Show more planets (" + Math.min(shown, lastOut.length).toLocaleString() +
            " of " + lastOut.length.toLocaleString() + " shown)";
        }
      }
      function run() {
        shown = 120;
        lastOut = filterPlanets(list, {
          q: els.q.value, method: els.method.value || null,
          yearMin: num(els.yearMin), yearMax: num(els.yearMax), distMax: num(els.distMax),
          rMin: num(els.rMin), rMax: num(els.rMax), eqtMin: num(els.eqtMin), measured: els.measured.checked,
        });
        var parts = (els.sort.value || "n:asc").split(":");
        lastOut = sortPlanets(lastOut, parts[0], parts[1]);
        els.count.textContent = lastOut.length.toLocaleString() + " of " + list.length.toLocaleString() + " planets match";
        render();
      }
      function clearAll() {
        ["q", "yearMin", "yearMax", "distMax", "rMin", "rMax", "eqtMin"].forEach(function (k) { els[k].value = ""; });
        els.method.value = ""; els.measured.checked = false; els.sort.value = "n:asc";
      }
      root.addEventListener("input", run);
      root.addEventListener("change", run);
      if (els.more) els.more.addEventListener("click", function () { shown += 120; render(); });
      root.querySelectorAll("[data-preset]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var preset = btn.getAttribute("data-preset");
          clearAll();
          if (preset === "nearest") { els.distMax.value = "15.33"; els.sort.value = "dist:asc"; }
          else if (preset === "earth-sized") { els.rMin.value = "0.8"; els.rMax.value = "1.5"; els.sort.value = "sim:desc"; }
          else if (preset === "earth-like") { els.measured.checked = true; els.sort.value = "sim:desc"; }
          else if (preset === "hot-giants") { els.rMin.value = "8"; els.eqtMin.value = "1000"; els.sort.value = "eqt:desc"; }
          else if (preset === "newest") {
            els.yearMin.value = String(Math.max.apply(null, list.map(function (p) { return p.y || 0; })));
            els.sort.value = "y:desc";
          }
          run();
        });
      });
      run();
    });
  }

  function initPotd() {
    var box = document.querySelector("[data-potd]");
    if (!box) return;
    load().then(function (list) {
      var p = planetOfDay(list, todayStr());
      box.innerHTML = "<h2>Planet of the day — " + esc(p.n) + "</h2>" + card(p) +
        '<p class="small">Picked deterministically from the full dataset by today\'s date — everyone sees the same planet today. <a href="/random-exoplanet/">Or pick a random planet</a>.</p>';
    });
  }

  function initCompare() {
    var root = document.querySelector("[data-compare]");
    if (!root) return;
    var picks = [];
    var params = new URLSearchParams(location.search);
    load().then(function (list) {
      var bySlug = {}; list.forEach(function (p) { bySlug[p.slug] = p; });
      fillDatalist("cmp-planets", list);
      var input = root.querySelector("[data-cmp-input]");
      var note = root.querySelector("[data-cmp-note]");
      var EARTH = { n: "Earth (reference)", h: "Sun", dist: null, r: 1, mass: 1, per: 365.25, eqt: 255, y: null, m: "—", sp: "G2 V" };
      function render() {
        var cols = [EARTH].concat(picks.map(function (s) { return bySlug[s]; }));
        var rows = [["Host star", "h"], ["Distance", "dist"], ["Radius (R⊕)", "r"], ["Mass (M⊕)", "mass"],
          ["Orbital period (days)", "per"], ["Equilibrium temp (K)", "eqt"], ["Discovered", "y"], ["Method", "m"], ["Star type", "sp"]];
        var html = '<table class="data"><thead><tr><th></th>' + cols.map(function (p, i) {
          return "<th>" + esc(p.n) + (i === 0 ? "" :
            ' <button type="button" class="chip-remove" data-unpick="' + esc(p.slug) + '" aria-label="Remove ' + esc(p.n) + '">×</button>') + "</th>";
        }).join("") + "</tr></thead><tbody>";
        rows.forEach(function (r) {
          html += "<tr><th>" + r[0] + "</th>" + cols.map(function (p) {
            var v = p[r[1]];
            var cell = r[1] === "dist" && p === EARTH ? "— (home)" : fmt(v);
            if (r[1] === "dist" && v != null) cell = fmt(v, " pc") + " (≈ " + fmt(ly(v)) + " ly)";
            return "<td>" + esc(cell) + "</td>";
          }).join("") + "</tr>";
        });
        html += "<tr><th>Earth-similarity estimate</th>" + cols.map(function (p) {
          if (p === EARTH) return "<td>1.00 (itself)</td>";
          var v = similarity(p); return "<td>" + (v == null ? "not measured" : v.toFixed(2)) + "</td>";
        }).join("") + "</tr></tbody></table>" +
          '<p class="small">Earth\'s equilibrium temperature (255 K) excludes the greenhouse effect. ' +
          'The similarity figure is a rough size-and-temperature similarity estimate, not a habitability verdict.</p>';
        root.querySelector("[data-cmp-table]").innerHTML = picks.length ? html :
          '<p class="small">Type a planet name above and add up to 3 to compare them against Earth.</p>';
      }
      root.addEventListener("click", function (e) {
        var u = e.target.closest ? e.target.closest("[data-unpick]") : null;
        if (u) { picks = picks.filter(function (s) { return s !== u.getAttribute("data-unpick"); }); if (note) note.textContent = ""; render(); }
      });
      function add() {
        var p = findPlanet(list, input.value);
        if (!p) { if (note) note.textContent = "No planet with that name in the archive — check the spelling, e.g. TRAPPIST-1 e."; return; }
        if (picks.indexOf(p.slug) >= 0) { if (note) note.textContent = p.n + " is already in the comparison."; return; }
        if (picks.length >= 3) { if (note) note.textContent = "You can compare up to 3 planets — remove one (×) to add another."; return; }
        picks.push(p.slug); input.value = "";
        if (note) note.textContent = "";
        render();
      }
      root.querySelector("[data-cmp-add]").addEventListener("click", add);
      input.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); add(); } });
      if (params.get("add") && bySlug[params.get("add")]) picks.push(params.get("add"));
      render();
    });
  }

  function renderSaved() {
    var box = document.querySelector("[data-saved-list]");
    if (!box) return;
    load().then(function (list) {
      var bySlug = {}; list.forEach(function (p) { bySlug[p.slug] = p; });
      var saved = loadSaved().map(function (s) { return bySlug[s]; }).filter(Boolean);
      box.innerHTML = saved.length ? saved.map(card).join("") :
        '<p>No saved planets yet. Tap ☆ Save on any planet in the <a href="/">explorer</a> and it will wait for you here — in this browser only.</p>';
      var btn = document.querySelector("[data-saved-export]");
      if (btn && !btn.dataset.wired) {
        btn.dataset.wired = "1";
        btn.addEventListener("click", function () {
          var note = document.querySelector("[data-saved-note]");
          var current = loadSaved().map(function (s) { return bySlug[s]; }).filter(Boolean);
          if (!current.length) { if (note) note.textContent = " Save a planet first — there is nothing to download yet."; return; }
          var blob = new Blob([savedCsv(current)], { type: "text/csv" });
          var a = document.createElement("a");
          a.href = URL.createObjectURL(blob);
          a.download = "farworlds-saved-planets.csv";
          document.body.appendChild(a); a.click(); a.remove();
          setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
          if (note) note.textContent = " Downloaded " + current.length + " saved planet" + (current.length === 1 ? "" : "s") + " as CSV.";
        });
      }
    });
  }

  function initTravel() {
    var root = document.querySelector("[data-travel]");
    if (!root) return;
    load().then(function (list) {
      fillDatalist("travel-planets", list);
      var planetEl = root.querySelector("[data-t-planet]");
      var distEl = root.querySelector("[data-t-dist]");
      var speedEl = root.querySelector("[data-t-speed]");
      var out = root.querySelector("[data-t-result]");
      var params = new URLSearchParams(location.search);
      if (params.get("planet")) {
        var p0 = findPlanet(list, params.get("planet"));
        if (p0) { planetEl.value = p0.n; if (p0.dist != null) distEl.value = ly(p0.dist); }
      }
      function run(fromPlanet) {
        var p = findPlanet(list, planetEl.value);
        if (fromPlanet && p) {
          if (p.dist == null) {
            out.innerHTML = '<p class="no-results">' + esc(p.n) + ' has no measured distance in the archive, so no travel time can be worked out. Enter a distance yourself, or pick another planet.</p>';
            return;
          }
          distEl.value = ly(p.dist);
        }
        var dist = parseFloat(distEl.value);
        var pct = parseFloat(speedEl.value);
        var t = travelTime(dist, pct / 100);
        if (!t) {
          out.innerHTML = '<p class="no-results">Enter a distance above zero and a speed between 0 and 100% of light speed (nothing with mass reaches 100%).</p>';
          return;
        }
        var name = p && Math.abs(ly(p.dist || 0) - dist) < 0.01 ? p.n : dist.toLocaleString() + " light-years";
        out.innerHTML =
          '<div class="proof">' +
          '<div class="stat"><span class="num">' + fmtYears(t.earthYears) + '</span><span class="lbl">Earth-frame cruise to ' + esc(name) + '</span></div>' +
          '<div class="stat"><span class="num">' + fmtYears(t.shipYears) + '</span><span class="lbl">time experienced on the ship</span></div>' +
          '<div class="stat"><span class="num">' + fmtYears(t.lightYears) + '</span><span class="lbl">for light itself (the radio delay, one way)</span></div>' +
          '<div class="stat"><span class="num">' + Math.round(t.kms).toLocaleString() + ' km/s</span><span class="lbl">cruise speed (' + pct + '% of light speed)</span></div>' +
          '</div>' +
          '<p class="small">Worked out as distance ÷ speed, with ship time divided by gamma = ' +
          t.gamma.toFixed(4) + ' (special relativity). Cruise only — no acceleration or braking.</p>';
      }
      planetEl.addEventListener("change", function () { run(true); });
      planetEl.addEventListener("input", function () { if (findPlanet(list, planetEl.value)) run(true); });
      distEl.addEventListener("input", function () { run(false); });
      speedEl.addEventListener("input", function () { run(false); });
      root.querySelectorAll("[data-t-preset]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var v = btn.getAttribute("data-t-preset");
          if (v === "voyager") speedEl.value = (betaFromKms(17) * 100).toPrecision(3);
          else if (v === "parker") speedEl.value = (betaFromKms(192) * 100).toPrecision(3);
          else speedEl.value = v;
          run(false);
        });
      });
      run(false);
    });
  }

  function initRandom() {
    var root = document.querySelector("[data-random]");
    if (!root) return;
    load().then(function (list) {
      var poolEl = root.querySelector("[data-r-pool]");
      var out = root.querySelector("[data-r-result]");
      var maxYear = Math.max.apply(null, list.map(function (p) { return p.y || 0; }));
      function pool() {
        return randomPool(list, {
          near: root.querySelector("[data-r-near]").checked,
          earthSized: root.querySelector("[data-r-earth]").checked,
          sim08: root.querySelector("[data-r-sim]").checked,
          recentFrom: root.querySelector("[data-r-recent]").checked ? maxYear - 5 : null,
        });
      }
      function pick() {
        var poolNow = pool();
        poolEl.textContent = " Pool: " + poolNow.length.toLocaleString() + " of " + list.length.toLocaleString() + " planets.";
        var p = randomPlanet(poolNow);
        if (!p) {
          out.innerHTML = '<p class="no-results">No planet matches all those filters together — untick one and pick again.</p>';
          return;
        }
        out.innerHTML = card(p) +
          '<p class="small"><a href="/planet/' + esc(p.slug) + '/">Full facts for ' + esc(p.n) + '</a> · ' +
          '<a href="/travel-time-calculator/?planet=' + esc(p.slug) + '">Travel time</a> · ' +
          '<a href="/size-comparison/?planet=' + esc(p.slug) + '">Size vs Earth</a> · ' +
          '<a href="/compare/?add=' + esc(p.slug) + '">Compare vs Earth</a></p>';
      }
      root.querySelector("[data-r-pick]").addEventListener("click", pick);
      root.querySelectorAll("input[type=checkbox]").forEach(function (c) {
        c.addEventListener("change", function () {
          poolEl.textContent = " Pool: " + pool().length.toLocaleString() + " of " + list.length.toLocaleString() + " planets.";
        });
      });
      pick();
    });
  }

  function initSize() {
    var root = document.querySelector("[data-size]");
    if (!root) return;
    load().then(function (list) {
      fillDatalist("size-planets", list);
      var input = root.querySelector("[data-s-planet]");
      var out = root.querySelector("[data-s-result]");
      var params = new URLSearchParams(location.search);
      if (params.get("planet")) {
        var p0 = findPlanet(list, params.get("planet"));
        if (p0) input.value = p0.n;
      }
      function render() {
        var p = findPlanet(list, input.value);
        if (!p) { out.innerHTML = '<p class="no-results">Type a planet name from the archive, e.g. TRAPPIST-1 e.</p>'; return; }
        var s = sizeVsEarth(p);
        if (!s) {
          out.innerHTML = '<p class="no-results">' + esc(p.n) + ' has no measured radius in the archive, so it cannot be drawn to scale honestly. <a href="/planet/' + esc(p.slug) + '/">See what is measured</a>.</p>';
          return;
        }
        var maxR = Math.max(1, s.radiusEarth);
        var scale = 150 / maxR;
        var earthPx = Math.max(3, scale), planetPx = Math.max(3, s.radiusEarth * scale);
        var clamped = earthPx !== scale || planetPx !== s.radiusEarth * scale;
        var svg = '<svg class="size-svg" viewBox="0 0 640 360" role="img" aria-label="' +
          esc(p.n) + ' drawn to scale beside Earth: radius ' + s.radiusEarth + ' Earth radii">' +
          '<circle cx="160" cy="170" r="' + earthPx.toFixed(1) + '" class="size-earth"></circle>' +
          '<circle cx="470" cy="170" r="' + planetPx.toFixed(1) + '" class="size-planet"></circle>' +
          '<text x="160" y="345" text-anchor="middle">Earth · 1 R⊕</text>' +
          '<text x="470" y="345" text-anchor="middle">' + esc(p.n) + ' · ' + fmt(s.radiusEarth) + ' R⊕</text></svg>';
        function row(label, val) { return "<tr><th>" + label + "</th><td>" + val + "</td></tr>"; }
        out.innerHTML = svg +
          (clamped ? '<p class="small">The smaller circle is drawn at a 3-pixel minimum so it stays visible — the true scale difference is even bigger.</p>' : '') +
          '<div class="tbl-wrap"><table class="data"><tbody>' +
          row("Radius", fmt(s.radiusEarth) + " Earth radii ≈ " + Math.round(s.radiusKm).toLocaleString() + " km (Earth: 6,371 km)") +
          row("Volume", (Math.round(s.volumeRatio * 100) / 100).toLocaleString() + "× Earth's") +
          row("Mass", s.massEarth == null ? "not measured" : fmt(s.massEarth) + " Earth masses") +
          row("Surface gravity", s.gravityRatio == null ? "not measured (needs mass and radius)" :
              (Math.round(s.gravityRatio * 100) / 100) + "× Earth's (derived: g = M/R²)") +
          row("Escape velocity", s.escapeRatio == null ? "not measured (needs mass and radius)" :
              (Math.round(s.escapeRatio * 100) / 100) + "× Earth's (derived)") +
          row("Mean density", s.densityRatio == null ? "not measured (needs mass and radius)" :
              (Math.round(s.densityRatio * 100) / 100) + "× Earth's (derived)") +
          "</tbody></table></div>" +
          '<p class="small"><a href="/planet/' + esc(p.slug) + '/">Full facts for ' + esc(p.n) + '</a> · ' +
          '<a href="/compare/?add=' + esc(p.slug) + '">Compare vs Earth in a table</a></p>';
      }
      input.addEventListener("change", render);
      input.addEventListener("input", function () { if (findPlanet(list, input.value)) render(); });
      root.querySelectorAll("[data-s-preset]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var p = list.find(function (q) { return q.slug === btn.getAttribute("data-s-preset"); });
          if (p) { input.value = p.n; render(); }
        });
      });
      render();
    });
  }


  /* Proxima Centauri b speed picker (18 Dec 2026): same travelTime maths as
     the travel calculator; distance baked into the page from the archive row,
     so it works without loading the dataset. Copy = exactly what is shown. */
  function initProxima() {
    var root = document.querySelector("[data-proxima]");
    if (!root) return;
    var dist = parseFloat(root.getAttribute("data-dist-ly"));
    var out = root.querySelector("[data-p-result]");
    var speedEl = root.querySelector("[data-p-speed]");
    var copyNote = root.querySelector("[data-p-copy-note]");
    var currentText = "";
    function run(beta, label) {
      var t = travelTime(dist, beta);
      if (!t) {
        out.innerHTML = '<p class="no-results">Enter a speed above zero and below 100% of light speed (nothing with mass reaches 100%).</p>';
        currentText = "";
        return;
      }
      var lifetimes = t.earthYears / 80;
      currentText = "Proxima Centauri b is " + (Math.round(dist * 100) / 100) +
        " light-years away. At " + label + ", the cruise takes about " + fmtYears(t.earthYears) +
        " (about " + (lifetimes < 10 ? (Math.round(lifetimes * 10) / 10) : Math.round(lifetimes).toLocaleString()) +
        " human lifetimes of 80 years). Light itself takes " + fmtYears(t.lightYears) +
        ". Cruise only, constant speed. Source: far-worlds.pages.dev/proxima-centauri-b/";
      out.innerHTML = '<div class="proof">' +
        '<div class="stat"><span class="num">' + fmtYears(t.earthYears) + '</span><span class="lbl">cruise to Proxima Centauri b at ' + esc(label) + '</span></div>' +
        '<div class="stat"><span class="num">' + fmtYears(t.shipYears) + '</span><span class="lbl">time experienced on the ship</span></div>' +
        '<div class="stat"><span class="num">' + fmtYears(t.lightYears) + '</span><span class="lbl">for light itself (one-way radio delay)</span></div>' +
        '</div><p class="small">' + esc(currentText) + '</p>';
    }
    root.querySelectorAll("[data-p-preset]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        if (speedEl) speedEl.value = "";
        if (btn.getAttribute("data-kms")) run(betaFromKms(parseFloat(btn.getAttribute("data-kms"))), btn.textContent.trim());
        else run(parseFloat(btn.getAttribute("data-pct")) / 100, btn.textContent.trim());
      });
    });
    if (speedEl) speedEl.addEventListener("input", function () {
      var pct = parseFloat(speedEl.value);
      if (pct > 0) run(pct / 100, pct + "% of light speed");
    });
    var copyBtn = root.querySelector("[data-p-copy]");
    if (copyBtn) copyBtn.addEventListener("click", function () {
      if (!currentText) { if (copyNote) copyNote.textContent = "Pick a speed first."; return; }
      function done() { if (copyNote) copyNote.textContent = "Copied — exactly the result shown above."; }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(currentText).then(done, function () {
          if (copyNote) copyNote.textContent = "Copy blocked by the browser — select the result text instead.";
        });
      } else if (copyNote) copyNote.textContent = "Copy not available here — select the result text instead.";
    });
    run(betaFromKms(17), "Voyager 1 · ~17 km/s");
  }

  document.addEventListener("DOMContentLoaded", function () {
    initExplorer(); initPotd(); initCompare(); renderSaved(); initTravel(); initRandom(); initSize(); initProxima();
  });
}
