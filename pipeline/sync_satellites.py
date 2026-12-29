#!/usr/bin/env python3
"""
Reproducible Milestone 2 Orbital Catalog, ISS Crew & NASA JPL NEO sync pipeline.

Pulls free primary-source feeds:
1. CelesTrak NORAD GP Catalog (celestrak.org/NORAD/elements/gp.php?GROUP=...&FORMAT=json)
   across 9 groups: starlink, oneweb, kuiper, gps-ops, galileo, glo-ops, iridium/iridium-NEXT,
   planet, and stations.
2. Current Humans in Space roster + ISS (NORAD 25544) & Tiangong (NORAD 48274) telemetry.
3. NASA JPL CNEOS Close-Approach Data API (ssd-api.jpl.nasa.gov/cad.api) for upcoming
   Near-Earth Objects within 0.05 AU (~19.5 Lunar Distances) over the next 60 days.

Outputs:
- src/data/satellites.json (backward-compatible station objects + full constellations catalog)
- src/data/iss.json (ISS telemetry + humans in space + visiting vehicles)
- src/data/asteroids.json (NASA JPL NEO close-approach catalog)
- public/api/v1/{constellations,iss,asteroids}.json
"""
import json
import math
import pathlib
import statistics
import sys
import time
import urllib.request
from collections import Counter
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "src" / "data"
API_DIR = ROOT / "public" / "api" / "v1"
DATA_DIR.mkdir(parents=True, exist_ok=True)
API_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "AerospaceQuant/2.0 (editorial@aerospacequant.com)"}
MU = 398600.4418  # WGS 84 km^3/s^2
RE = 6378.137     # WGS 84 km
AU_KM = 149597870.7
LD_KM = 384400.0

CONSTELLATION_GROUPS = [
    {
        "slug": "starlink",
        "name": "SpaceX Starlink",
        "operator": "SpaceX",
        "mission": "LEO Broadband & Direct-to-Cell",
        "regime": "LEO",
        "groups": ["starlink"],
        "shellStepKm": 50,
    },
    {
        "slug": "oneweb",
        "name": "Eutelsat OneWeb",
        "operator": "Eutelsat Group",
        "mission": "Polar LEO Broadband",
        "regime": "LEO",
        "groups": ["oneweb"],
        "shellStepKm": 50,
    },
    {
        "slug": "kuiper",
        "name": "Amazon Project Kuiper",
        "operator": "Amazon",
        "mission": "LEO Broadband Constellation",
        "regime": "LEO",
        "groups": ["kuiper"],
        "shellStepKm": 50,
    },
    {
        "slug": "planet",
        "name": "Planet Labs (Flock / SkySat / Pelican)",
        "operator": "Planet Labs PBC (NYSE: PL)",
        "mission": "Daily Earth Observation & Imaging",
        "regime": "LEO / SSO",
        "groups": ["planet"],
        "shellStepKm": 50,
    },
    {
        "slug": "iridium",
        "name": "Iridium / Iridium NEXT",
        "operator": "Iridium Communications (NASDAQ: IRDM)",
        "mission": "Global L-Band Voice, IoT & Defense",
        "regime": "LEO",
        "groups": ["iridium-NEXT", "iridium"],
        "shellStepKm": 50,
    },
    {
        "slug": "gps",
        "name": "GPS Operational (Navstar)",
        "operator": "U.S. Space Force",
        "mission": "Global PNT Navigation (MEO)",
        "regime": "MEO",
        "groups": ["gps-ops"],
        "shellStepKm": 200,
    },
    {
        "slug": "galileo",
        "name": "Galileo GNSS",
        "operator": "European Union / ESA",
        "mission": "Global PNT Navigation (MEO)",
        "regime": "MEO",
        "groups": ["galileo"],
        "shellStepKm": 200,
    },
    {
        "slug": "glonass",
        "name": "GLONASS Operational",
        "operator": "Roscosmos",
        "mission": "Global PNT Navigation (MEO)",
        "regime": "MEO",
        "groups": ["glo-ops"],
        "shellStepKm": 200,
    },
    {
        "slug": "stations",
        "name": "Active Space Stations",
        "operator": "NASA / Roscosmos / CMSA / Partners",
        "mission": "Crewed Orbital Research Stations",
        "regime": "LEO",
        "groups": ["stations"],
        "shellStepKm": 25,
    },
]


def fetch_json(url, timeout=25):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def write_json(path, payload):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def parse_gp_item(item):
    mm = float(item["MEAN_MOTION"])
    ecc = float(item["ECCENTRICITY"])
    inc = float(item["INCLINATION"])
    n_rad_s = (mm * 2.0 * math.pi) / 86400.0
    sma = (MU / (n_rad_s ** 2)) ** (1.0 / 3.0)
    perigee = round(sma * (1.0 - ecc) - RE, 1)
    apogee = round(sma * (1.0 + ecc) - RE, 1)
    mean_alt = round(sma - RE, 1)
    period_min = round(1440.0 / mm, 2)
    vel_kms = round(math.sqrt(MU / sma), 2)
    return {
        "noradId": int(item["NORAD_CAT_ID"]),
        "name": str(item.get("OBJECT_NAME") or "").strip(),
        "objectId": str(item.get("OBJECT_ID") or "").strip(),
        "epoch": str(item.get("EPOCH") or "")[:19],
        "inclinationDeg": round(inc, 2),
        "meanMotion": round(mm, 4),
        "periodMin": period_min,
        "perigeeKm": perigee,
        "apogeeKm": apogee,
        "meanAltKm": mean_alt,
        "velocityKms": vel_kms,
        "eccentricity": round(ecc, 5),
    }


def summarize_shells(parsed_items, step_km):
    buckets = Counter()
    for o in parsed_items:
        alt = o["meanAltKm"]
        if alt < 100 or alt > 50000:
            continue
        low = int(alt // step_km) * step_km
        label = f"{low}-{low + step_km} km"
        buckets[label] += 1
    return [{"shell": k, "count": v} for k, v in buckets.most_common(5)]


def fetch_constellations():
    results = []
    stations_objects = []
    total_unique_ids = set()

    for cfg in CONSTELLATION_GROUPS:
        dedup = {}
        for g in cfg["groups"]:
            url = f"https://celestrak.org/NORAD/elements/gp.php?GROUP={g}&FORMAT=json"
            try:
                print(f"  GET CelesTrak GROUP={g}")
                raw = fetch_json(url)
                if isinstance(raw, list):
                    for item in raw:
                        nid = item.get("NORAD_CAT_ID")
                        if nid is not None:
                            dedup[int(nid)] = parse_gp_item(item)
                time.sleep(0.3)
            except Exception as exc:
                print(f"  WARN CelesTrak GROUP={g} failed: {exc}", file=sys.stderr)

        parsed = list(dedup.values())
        for o in parsed:
            total_unique_ids.add(o["noradId"])

        if cfg["slug"] == "stations":
            stations_objects = sorted(parsed, key=lambda x: x["noradId"])

        alts = [o["meanAltKm"] for o in parsed if 100 <= o["meanAltKm"] <= 50000]
        incs = [o["inclinationDeg"] for o in parsed]
        periods = [o["periodMin"] for o in parsed]
        vels = [o["velocityKms"] for o in parsed]
        latest_epoch = max((o["epoch"] for o in parsed), default="")

        results.append({
            "slug": cfg["slug"],
            "name": cfg["name"],
            "operator": cfg["operator"],
            "mission": cfg["mission"],
            "regime": cfg["regime"],
            "celestrakGroups": cfg["groups"],
            "activeCount": len(parsed),
            "medianAltKm": round(statistics.median(alts), 1) if alts else 0.0,
            "minAltKm": round(min(alts), 1) if alts else 0.0,
            "maxAltKm": round(max(alts), 1) if alts else 0.0,
            "medianInclinationDeg": round(statistics.median(incs), 2) if incs else 0.0,
            "medianPeriodMin": round(statistics.median(periods), 2) if periods else 0.0,
            "medianVelocityKms": round(statistics.median(vels), 2) if vels else 0.0,
            "latestEpoch": latest_epoch,
            "altitudeShells": summarize_shells(parsed, cfg["shellStepKm"]),
        })
        print(f"    -> {cfg['name']}: {len(parsed)} active objects (median {results[-1]['medianAltKm']} km)")

    return results, stations_objects, len(total_unique_ids)


def fetch_people_in_space():
    sources = [
        ("corquaid/people-in-space", "https://corquaid.github.io/international-space-station-APIs/JSON/people-in-space.json"),
        ("Open Notify", "http://api.open-notify.org/astros.json"),
    ]
    for label, url in sources:
        try:
            print(f"  GET Humans in Space ({label}): {url}")
            data = fetch_json(url, timeout=15)
            people = data.get("people") or []
            if people:
                cleaned = []
                for p in people:
                    cleaned.append({
                        "name": str(p.get("name") or "").strip(),
                        "craft": str(p.get("spacecraft") or p.get("craft") or "ISS").strip(),
                        "agency": str(p.get("agency") or "").strip(),
                        "country": str(p.get("country") or "").strip(),
                        "position": str(p.get("position") or "Crew").strip(),
                        "launched": str(p.get("launched") or "").strip()[:10],
                    })
                return cleaned, label
        except Exception as exc:
            print(f"  WARN {label} failed: {exc}", file=sys.stderr)
    return [], "Unavailable"


def fetch_jpl_asteroids():
    url = "https://ssd-api.jpl.nasa.gov/cad.api?date-min=now&date-max=%2B60&dist-max=0.05&diameter=true&fullname=true&sort=date"
    print(f"  GET NASA JPL CNEOS CAD API: {url}")
    raw = fetch_json(url, timeout=25)
    fields = raw.get("fields") or []
    idx = {name: i for i, name in enumerate(fields)}
    rows = []
    for rec in raw.get("data") or []:
        des = str(rec[idx["des"]]).strip()
        fullname = str(rec[idx["fullname"]]).strip() if "fullname" in idx and rec[idx["fullname"]] else des
        cd = str(rec[idx["cd"]]).strip()
        dist_au = float(rec[idx["dist"]])
        dist_km = round(dist_au * AU_KM)
        dist_ld = round(dist_km / LD_KM, 2)
        v_rel = round(float(rec[idx["v_rel"]]), 2)
        h_mag = float(rec[idx["h"]]) if rec[idx["h"]] is not None else None
        diam_km = float(rec[idx["diameter"]]) if "diameter" in idx and rec[idx["diameter"]] is not None else None

        # Standard NASA CNEOS H-magnitude diameter estimate (albedo 0.25 to 0.05) when measured diameter is absent
        if diam_km is not None:
            min_m = round(diam_km * 1000)
            max_m = round(diam_km * 1000)
        elif h_mag is not None:
            min_m = round((1329.0 / math.sqrt(0.25)) * (10.0 ** (-0.2 * h_mag)) * 1000)
            max_m = round((1329.0 / math.sqrt(0.05)) * (10.0 ** (-0.2 * h_mag)) * 1000)
        else:
            min_m, max_m = None, None

        rows.append({
            "des": des,
            "fullname": fullname,
            "closeApproachDate": cd,
            "distAu": round(dist_au, 5),
            "distKm": dist_km,
            "distLd": dist_ld,
            "vRelKms": v_rel,
            "hMag": round(h_mag, 2) if h_mag is not None else None,
            "estDiameterMinM": min_m,
            "estDiameterMaxM": max_m,
            "within5Ld": dist_ld <= 5.0,
        })
    print(f"    -> NASA JPL CNEOS returned {len(rows)} close approaches (next 60 days, <= 0.05 AU)")
    return rows


def main():
    now_iso = datetime.now(timezone.utc).isoformat()
    print(f"[{now_iso}] Running AerospaceQuant Milestone 2 sync...")

    constellations, stations_objects, total_unique = fetch_constellations()
    if not stations_objects:
        # Preserve existing station objects if CelesTrak stations momentarily fails
        existing = json.loads((DATA_DIR / "satellites.json").read_text(encoding="utf-8"))
        stations_objects = existing.get("objects", [])

    # Backward-compatible satellites.json + full constellation catalog
    compat_stations = [
        {k: v for k, v in o.items() if k != "meanAltKm"}
        for o in stations_objects
    ]
    sat_payload = {
        "fetchedAt": now_iso,
        "source": "CelesTrak NORAD General Perturbations Catalog (celestrak.org)",
        "objectCount": len(compat_stations),
        "totalTrackedCatalogObjects": total_unique,
        "constellationCount": len(constellations),
        "constellations": constellations,
        "objects": compat_stations,
    }
    write_json(DATA_DIR / "satellites.json", sat_payload)
    write_json(API_DIR / "constellations.json", {
        "fetchedAt": now_iso,
        "source": "CelesTrak NORAD General Perturbations Catalog (celestrak.org)",
        "totalTrackedCatalogObjects": total_unique,
        "constellationCount": len(constellations),
        "constellations": constellations,
    })

    # ISS & Humans in Space
    people, people_source = fetch_people_in_space()
    iss_obj = next((o for o in compat_stations if o["noradId"] == 25544), None)
    css_obj = next((o for o in compat_stations if o["noradId"] == 48274), None)
    iss_payload = {
        "fetchedAt": now_iso,
        "telemetrySource": "CelesTrak NORAD GP (NORAD 25544)",
        "crewSource": people_source,
        "iss": iss_obj,
        "tiangong": css_obj,
        "humansInSpaceCount": len(people),
        "people": people,
        "stationObjects": compat_stations,
    }
    write_json(DATA_DIR / "iss.json", iss_payload)
    write_json(API_DIR / "iss.json", iss_payload)

    # NASA JPL Near-Earth Asteroids
    asteroids = fetch_jpl_asteroids()
    closest = min(asteroids, key=lambda x: x["distLd"]) if asteroids else None
    fastest = max(asteroids, key=lambda x: x["vRelKms"]) if asteroids else None
    largest = max((a for a in asteroids if a["estDiameterMaxM"]), key=lambda x: x["estDiameterMaxM"], default=None)
    ast_payload = {
        "fetchedAt": now_iso,
        "source": "NASA JPL Center for Near-Earth Object Studies (ssd-api.jpl.nasa.gov/cad.api)",
        "windowDays": 60,
        "maxDistAu": 0.05,
        "approachCount": len(asteroids),
        "within5LdCount": sum(1 for a in asteroids if a["within5Ld"]),
        "closest": closest,
        "fastest": fastest,
        "largest": largest,
        "approaches": asteroids,
    }
    write_json(DATA_DIR / "asteroids.json", ast_payload)
    write_json(API_DIR / "asteroids.json", ast_payload)

    print("\n=== MILESTONE 2 SYNC SUMMARY ===")
    print(f"  Total unique CelesTrak GP satellites tracked: {total_unique:,}")
    print(f"  Constellation groups:                         {len(constellations)}")
    print(f"  Active space station objects:                 {len(compat_stations)}")
    print(f"  Humans in space tracked:                      {len(people)} (via {people_source})")
    print(f"  NASA JPL NEO close approaches (60d):          {len(asteroids)}")


if __name__ == "__main__":
    main()
