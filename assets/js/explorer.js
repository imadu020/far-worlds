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

if (typeof module !== "undefined" && module.exports) {
  module.exports = { similarity, filterPlanets, sortPlanets, planetOfDay, todayStr, loadSaved, toggleSaved, SAVE_KEY, fmt, ly };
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

  function initExplorer() {
    var root = document.querySelector("[data-explorer]");
    if (!root) return;
    var els = {};
    ["q", "method", "yearMin", "yearMax", "distMax", "rMin", "rMax", "measured", "sort", "count", "results"].forEach(function (k) {
      els[k] = root.querySelector("[data-f-" + k + "]");
    });
    load().then(function (list) {
      /* Method options are rendered statically by build.py (with counts).
         A JS append loop here used to add every method a second time —
         removed in the 8 Dec 2026 deep review. */
      function num(el) { var v = parseFloat(el.value); return isNaN(v) ? null : v; }
      function run() {
        var out = filterPlanets(list, {
          q: els.q.value, method: els.method.value || null,
          yearMin: num(els.yearMin), yearMax: num(els.yearMax), distMax: num(els.distMax),
          rMin: num(els.rMin), rMax: num(els.rMax), measured: els.measured.checked,
        });
        var parts = (els.sort.value || "n:asc").split(":");
        out = sortPlanets(out, parts[0], parts[1]);
        els.count.textContent = out.length.toLocaleString() + " of " + list.length.toLocaleString() + " planets match";
        els.results.innerHTML = out.slice(0, 120).map(card).join("") +
          (out.length > 120 ? '<p class="small">Showing the first 120 — narrow the filters to see more.</p>' : "");
      }
      root.addEventListener("input", run);
      root.addEventListener("change", run);
      run();
    });
  }

  function initPotd() {
    var box = document.querySelector("[data-potd]");
    if (!box) return;
    load().then(function (list) {
      var p = planetOfDay(list, todayStr());
      box.innerHTML = "<h2>Planet of the day — " + esc(p.n) + "</h2>" + card(p) +
        '<p class="small">Picked deterministically from the full dataset by today\'s date — everyone sees the same planet today.</p>';
    });
  }

  function initCompare() {
    var root = document.querySelector("[data-compare]");
    if (!root) return;
    var picks = [];
    var params = new URLSearchParams(location.search);
    load().then(function (list) {
      var bySlug = {}; list.forEach(function (p) { bySlug[p.slug] = p; });
      var sel = root.querySelector("[data-cmp-select]");
      list.slice().sort(function (a, b) { return a.n.localeCompare(b.n); }).forEach(function (p) {
        var op = document.createElement("option"); op.value = p.slug; op.textContent = p.n; sel.appendChild(op);
      });
      function render() {
        var rows = [["Host star", "h"], ["Distance", "dist"], ["Radius (R⊕)", "r"], ["Mass (M⊕)", "mass"],
          ["Orbital period (days)", "per"], ["Equilibrium temp (K)", "eqt"], ["Discovered", "y"], ["Method", "m"], ["Star type", "sp"]];
        var html = '<table class="data"><thead><tr><th></th>' + picks.map(function (s) {
          return "<th>" + esc(bySlug[s].n) + ' <button type="button" class="chip-remove" data-unpick="' + esc(s) + '" aria-label="Remove">×</button></th>';
        }).join("") + "</tr></thead><tbody>";
        rows.forEach(function (r) {
          html += "<tr><th>" + r[0] + "</th>" + picks.map(function (s) {
            var v = bySlug[s][r[1]];
            var cell = fmt(v);
            if (r[1] === "dist" && v != null) cell = fmt(v, " pc") + " (≈ " + fmt(ly(v)) + " ly)";
            return "<td>" + esc(cell) + "</td>";
          }).join("") + "</tr>";
        });
        html += "<tr><th>Earth-similarity estimate</th>" + picks.map(function (s) {
          var v = similarity(bySlug[s]); return "<td>" + (v == null ? "not measured" : v.toFixed(2)) + "</td>";
        }).join("") + "</tr></tbody></table>" +
          '<p class="small">The similarity figure is a rough size-and-temperature similarity estimate, not a habitability verdict.</p>';
        root.querySelector("[data-cmp-table]").innerHTML = picks.length ? html : '<p class="small">Pick up to 3 planets to compare them side by side.</p>';
      }
      var note = root.querySelector("[data-cmp-note]");
      root.addEventListener("click", function (e) {
        var u = e.target.closest ? e.target.closest("[data-unpick]") : null;
        if (u) { picks = picks.filter(function (s) { return s !== u.getAttribute("data-unpick"); }); if (note) note.textContent = ""; render(); }
      });
      root.querySelector("[data-cmp-add]").addEventListener("click", function () {
        if (sel.value && picks.indexOf(sel.value) === -1 && picks.length < 3) {
          picks.push(sel.value);
          if (note) note.textContent = "";
        } else if (sel.value && picks.indexOf(sel.value) === -1 && picks.length >= 3) {
          /* Was a silent refusal — a first-time user got no feedback at all. */
          if (note) note.textContent = "You can compare up to 3 planets — remove one (×) to add another.";
        }
        render();
      });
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
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initExplorer(); initPotd(); initCompare(); renderSaved();
  });
}
