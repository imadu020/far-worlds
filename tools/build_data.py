#!/usr/bin/env python3
"""Convert the fetched NASA Exoplanet Archive pscomppars CSV into the
compact baked JSON the site ships. Run once per data refresh:
  python3 tools/build_data.py
Source CSV: tools/pscomppars.csv (fetched from the archive TAP service —
see README.md for the exact URL, row count and fetch date). The raw CSV is
kept out of git (80 MB); this script + the baked JSON are the record."""
import csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tools", "pscomppars.csv")
OUT = os.path.join(ROOT, "assets", "data", "planets.json")
META = os.path.join(ROOT, "assets", "data", "meta.json")
FETCH_DATE = "18 December 2026"
SOURCE_URL = ("https://exoplanetarchive.ipac.caltech.edu/TAP/sync?"
              "query=select+*+from+pscomppars&format=csv")


def num(v):
    if v is None or v == "":
        return None
    try:
        f = float(v)
    except ValueError:
        return None
    return int(f) if f == int(f) and abs(f) < 1e15 else f


def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s or "planet"


def main():
    if not os.path.exists(SRC):
        sys.exit(f"missing {SRC} — fetch the archive CSV first (see README)")
    with open(SRC, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    planets, seen = [], {}
    for r in rows:
        name = (r.get("pl_name") or "").strip()
        host = (r.get("hostname") or "").strip()
        if not name or not host:
            continue
        slug = slugify(name)
        if slug in seen:  # archive names are unique; guard anyway
            seen[slug] += 1
            slug = f"{slug}-{seen[slug]}"
        else:
            seen[slug] = 1
        mass = num(r.get("pl_bmasse"))
        if mass is None:
            mass = num(r.get("pl_masse"))
        planets.append({
            "n": name, "slug": slug, "h": host,
            "snum": num(r.get("sy_snum")), "pnum": num(r.get("sy_pnum")),
            "y": num(r.get("disc_year")), "m": (r.get("discoverymethod") or "").strip() or None,
            "fac": (r.get("disc_facility") or "").strip() or None,
            "per": num(r.get("pl_orbper")), "r": num(r.get("pl_rade")),
            "mass": mass, "eqt": num(r.get("pl_eqt")),
            "dist": num(r.get("sy_dist")), "sp": (r.get("st_spectype") or "").strip() or None,
        })
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(planets, f, separators=(",", ":"), ensure_ascii=False)
    meta = {"rows_csv": len(rows), "rows_baked": len(planets),
            "fetch_date": FETCH_DATE, "source": SOURCE_URL,
            "table": "pscomppars (Planetary Systems Composite Data)",
            "provider": "NASA Exoplanet Archive / Caltech-IPAC"}
    with open(META, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1)
    print(f"baked {len(planets)} planets from {len(rows)} CSV rows -> {OUT}")


if __name__ == "__main__":
    main()
