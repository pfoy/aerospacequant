#!/usr/bin/env python3
"""
Reproducible Launch Library 2 sync pipeline for AerospaceQuant (Milestone 1).

Pulls live data from the free Launch Library 2 API (ll.thespacedevs.com/2.2.0/)
within the free-tier rate budget (5 requests total) and merges with the
existing 2024-2026 annual orbital archives in src/data/annual/*.json.

Outputs:
- src/data/launches.json (backward-compatible upcoming 100+ & recent 50+)
- src/data/launch_archive.json (full 2024-2026 orbital archive + spaceport/provider rollups)
- src/data/starship.json (dedicated Starship / Super Heavy flight log & upcoming)
- src/data/artemis.json (dedicated NASA Artemis & CLPS lunar mission tracker)
- public/api/v1/{launches,spaceports,providers,starship,artemis}.json
"""
import json
import math
import pathlib
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "src" / "data"
API_DIR = ROOT / "public" / "api" / "v1"
DATA_DIR.mkdir(parents=True, exist_ok=True)
API_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "AerospaceQuant/2.0 (editorial@aerospacequant.com)"}

SPACEPORTS = [
    {
        "slug": "cape-canaveral",
        "name": "Cape Canaveral Space Force Station",
        "shortName": "Cape Canaveral SFS",
        "country": "United States",
        "countryCode": "USA",
        "region": "Florida, USA",
        "lat": 28.4889,
        "lon": -80.5778,
        "operator": "U.S. Space Force (Space Launch Delta 45)",
        "activePads": ["SLC-40 (SpaceX Falcon 9)", "SLC-41 (ULA Vulcan / Atlas V)", "LC-36 (Blue Origin New Glenn)", "SLC-37 (Starship planned)"],
        "matchTerms": ["cape canaveral"],
        "orbitsSupported": "LEO (28.5-57 deg), GTO, GEO, Polar corridor, Interplanetary",
        "notes": "Busiest orbital spaceport in the Western Hemisphere, hosting SpaceX Falcon 9, ULA Vulcan Centaur, and Blue Origin New Glenn.",
    },
    {
        "slug": "kennedy-space-center",
        "name": "Kennedy Space Center",
        "shortName": "Kennedy Space Center",
        "country": "United States",
        "countryCode": "USA",
        "region": "Florida, USA",
        "lat": 28.6084,
        "lon": -80.6043,
        "operator": "NASA",
        "activePads": ["LC-39A (SpaceX Falcon 9, Falcon Heavy, Crew Dragon, Starship)", "LC-39B (NASA SLS / Artemis)"],
        "matchTerms": ["kennedy space center"],
        "orbitsSupported": "ISS (51.6 deg), LEO, GTO, Direct-GEO, Translunar Injection (TLI)",
        "notes": "Historic Apollo and Space Shuttle launch complex now serving as America's premier human spaceflight and super heavy-lift port.",
    },
    {
        "slug": "vandenberg",
        "name": "Vandenberg Space Force Base",
        "shortName": "Vandenberg SFB",
        "country": "United States",
        "countryCode": "USA",
        "region": "California, USA",
        "lat": 34.7420,
        "lon": -120.5724,
        "operator": "U.S. Space Force (Space Launch Delta 30)",
        "activePads": ["SLC-4E (SpaceX Falcon 9)", "SLC-6 (SpaceX Falcon 9/Heavy planned)", "SLC-2W (Firefly Alpha)", "SLC-3E (ULA Vulcan)"],
        "matchTerms": ["vandenberg"],
        "orbitsSupported": "Sun-Synchronous Orbit (SSO), Polar LEO (70-104 deg), High-inclination Starlink",
        "notes": "Primary U.S. West Coast polar and Sun-Synchronous Orbit spaceport with unobstructed southward over-ocean launch corridors.",
    },
    {
        "slug": "starbase",
        "name": "SpaceX Starbase (Boca Chica)",
        "shortName": "Starbase, Texas",
        "country": "United States",
        "countryCode": "USA",
        "region": "Texas, USA",
        "lat": 25.9972,
        "lon": -97.1566,
        "operator": "SpaceX",
        "activePads": ["Orbital Launch Mount A (Pad 1)", "Orbital Launch Mount B (Pad 2)"],
        "matchTerms": ["boca chica", "starbase"],
        "orbitsSupported": "Low-inclination LEO (26-33 deg), Starlink V3, Deep Space / Mars",
        "notes": "Vertically integrated Starship factory and orbital launch site featuring Mechazilla tower-arm booster catch infrastructure.",
    },
    {
        "slug": "wallops",
        "name": "Wallops Flight Facility / MARS",
        "shortName": "Wallops Island, VA",
        "country": "United States",
        "countryCode": "USA",
        "region": "Virginia, USA",
        "lat": 37.8433,
        "lon": -75.4781,
        "operator": "NASA / Virginia Spaceport Authority (MARS)",
        "activePads": ["LP-0A (Antares / Eclipse)", "LC-2 (Rocket Lab Electron / HASTE)", "LC-3 (Rocket Lab Neutron)"],
        "matchTerms": ["wallops"],
        "orbitsSupported": "ISS (51.6 deg), Mid-inclination LEO (38-60 deg), Hypersonic HASTE test",
        "notes": "Mid-Atlantic Regional Spaceport supporting Rocket Lab Electron, Neutron medium-lift pad LC-3, and ISS cargo missions.",
    },
    {
        "slug": "mahia",
        "name": "Rocket Lab Launch Complex 1 (Mahia)",
        "shortName": "Mahia Peninsula, NZ",
        "country": "New Zealand",
        "countryCode": "NZL",
        "region": "Hawke's Bay, New Zealand",
        "lat": -39.2615,
        "lon": 177.8649,
        "operator": "Rocket Lab USA",
        "activePads": ["Pad A (Electron)", "Pad B (Electron)"],
        "matchTerms": ["mahia", "onemana", "onenu"],
        "orbitsSupported": "Sun-Synchronous Orbit (SSO), Mid-inclination LEO (39-120 deg), Lunar/Interplanetary",
        "notes": "World's first private orbital launch site and highest-cadence dedicated small-satellite spaceport, licensed for 120 launches/year.",
    },
    {
        "slug": "kourou",
        "name": "Guiana Space Centre (Kourou)",
        "shortName": "Kourou, French Guiana",
        "country": "French Guiana (France / ESA)",
        "countryCode": "GUF",
        "region": "South America",
        "lat": 5.2360,
        "lon": -52.7686,
        "operator": "CNES / ESA / Arianespace",
        "activePads": ["ELA-4 (Ariane 6)", "ELV (Vega-C)", "ELM (Future European reusable)"],
        "matchTerms": ["kourou", "guiana space centre"],
        "orbitsSupported": "Equatorial GTO (+463 m/s Earth boost), GEO, Polar / SSO, Galileo MEO",
        "notes": "Europe's sovereign equatorial spaceport at 5.2 degrees north latitude, delivering maximum Earth-rotation velocity assist to GTO.",
    },
    {
        "slug": "baikonur",
        "name": "Baikonur Cosmodrome",
        "shortName": "Baikonur Cosmodrome",
        "country": "Kazakhstan (Leased by Russia)",
        "countryCode": "KAZ",
        "region": "Kyzylorda, Kazakhstan",
        "lat": 45.9646,
        "lon": 63.3052,
        "operator": "Roscosmos",
        "activePads": ["Site 31/6 (Soyuz-2 ISS Crew & Progress)", "Site 200/39 (Proton-M)"],
        "matchTerms": ["baikonur"],
        "orbitsSupported": "ISS (51.6 deg), LEO, GTO, GEO, Deep Space",
        "notes": "World's oldest operational orbital launch facility (Sputnik 1, Vostok 1) and Russia's sole human-rated ISS launch site.",
    },
    {
        "slug": "plesetsk",
        "name": "Plesetsk Cosmodrome",
        "shortName": "Plesetsk Cosmodrome",
        "country": "Russia",
        "countryCode": "RUS",
        "region": "Arkhangelsk Oblast, Russia",
        "lat": 62.9256,
        "lon": 40.5778,
        "operator": "Russian Aerospace Forces",
        "activePads": ["Site 43/3 & 43/4 (Soyuz-2)", "Site 35/1 (Angara 1.2 / Angara A5)"],
        "matchTerms": ["plesetsk"],
        "orbitsSupported": "High-inclination LEO (62.8-98 deg), GLONASS MEO, Molniya HEO",
        "notes": "High-latitude Russian military spaceport handling GLONASS navigation, reconnaissance, and Angara heavy-lift launches.",
    },
    {
        "slug": "wenchang",
        "name": "Wenchang Space Launch Site",
        "shortName": "Wenchang, Hainan",
        "country": "China",
        "countryCode": "CHN",
        "region": "Hainan Island, China",
        "lat": 19.6145,
        "lon": 110.9510,
        "operator": "CASC / Hainan Commercial Spaceport",
        "activePads": ["LC-101 (Long March 5)", "LC-201 (Long March 7/8)", "Commercial LC-1 & LC-2 (Long March 8/12)"],
        "matchTerms": ["wenchang"],
        "orbitsSupported": "Tiangong Station (41.5 deg), LEO SatNet, GTO, Lunar & Mars",
        "notes": "China's coastal low-latitude heavy-lift and commercial megaconstellation spaceport launching Long March 5, 7, 8, and 12.",
    },
    {
        "slug": "jiuquan",
        "name": "Jiuquan Satellite Launch Center",
        "shortName": "Jiuquan (Gobi Desert)",
        "country": "China",
        "countryCode": "CHN",
        "region": "Inner Mongolia / Gansu, China",
        "lat": 40.9606,
        "lon": 100.2983,
        "operator": "CASC / Commercial Launch Operators",
        "activePads": ["SLS-1 (Shenzhou Crewed Long March 2F)", "SLS-2 (Long March 2D/4C)", "Commercial Pads (Zhuque-2, Ceres-1, Kinetica-1)"],
        "matchTerms": ["jiuquan"],
        "orbitsSupported": "Tiangong Crewed LEO (41.5 deg), Sun-Synchronous Orbit (SSO), Commercial LEO",
        "notes": "China's human spaceflight launch port (Shenzhou) and primary hub for private Chinese commercial rocket startups.",
    },
    {
        "slug": "xichang",
        "name": "Xichang Satellite Launch Center",
        "shortName": "Xichang, Sichuan",
        "country": "China",
        "countryCode": "CHN",
        "region": "Sichuan Province, China",
        "lat": 28.2460,
        "lon": 102.0266,
        "operator": "CASC",
        "activePads": ["LC-2 (Long March 3B/E)", "LC-3 (Long March 2C / 3B)"],
        "matchTerms": ["xichang"],
        "orbitsSupported": "GTO, BeiDou MEO/IGSO, LEO constellations",
        "notes": "High-volume Chinese inland launch base specializing in Long March 3B GTO and BeiDou navigation launches.",
    },
    {
        "slug": "taiyuan",
        "name": "Taiyuan Satellite Launch Center",
        "shortName": "Taiyuan, Shanxi",
        "country": "China",
        "countryCode": "CHN",
        "region": "Shanxi Province, China",
        "lat": 38.8491,
        "lon": 111.6080,
        "operator": "CASC",
        "activePads": ["LC-9 & LC-9A (Long March 6 / 6A)", "LC-16 (Long March 4B/C)"],
        "matchTerms": ["taiyuan"],
        "orbitsSupported": "Sun-Synchronous Orbit (SSO), Polar LEO, Qianfan megaconstellation",
        "notes": "China's primary polar and Sun-Synchronous Orbit launch center for meteorological, Earth-observation, and Qianfan batches.",
    },
    {
        "slug": "satish-dhawan",
        "name": "Satish Dhawan Space Centre (Sriharikota)",
        "shortName": "Sriharikota, India",
        "country": "India",
        "countryCode": "IND",
        "region": "Andhra Pradesh, India",
        "lat": 13.7199,
        "lon": 80.2304,
        "operator": "ISRO",
        "activePads": ["First Launch Pad (PSLV / SSLV)", "Second Launch Pad (LVM3 / GSLV / Gaganyaan)"],
        "matchTerms": ["satish dhawan", "sriharikota"],
        "orbitsSupported": "Equatorial LEO, SSO, GTO, Lunar (Chandrayaan) & Deep Space",
        "notes": "India's primary coastal orbital spaceport operated by ISRO, hosting PSLV, LVM3, SSLV, and the upcoming Gaganyaan crew program.",
    },
    {
        "slug": "tanegashima",
        "name": "Tanegashima Space Center",
        "shortName": "Tanegashima, Japan",
        "country": "Japan",
        "countryCode": "JPN",
        "region": "Kagoshima Prefecture, Japan",
        "lat": 30.3910,
        "lon": 130.9681,
        "operator": "JAXA / Mitsubishi Heavy Industries",
        "activePads": ["Yoshinobu LP-1 (H-IIA legacy)", "Yoshinobu LP-2 (H3)"],
        "matchTerms": ["tanegashima"],
        "orbitsSupported": "ISS HTV-X (51.6 deg), SSO, QZSS IGSO, GTO, Lunar",
        "notes": "Japan's flagship island orbital spaceport launching the new H3 medium-lift rocket for JAXA, defense IGS, and commercial missions.",
    },
]

PROVIDERS = [
    {
        "slug": "spacex",
        "name": "SpaceX",
        "fullName": "Space Exploration Technologies Corp.",
        "country": "United States",
        "headquarters": "Starbase, Texas / Hawthorne, California",
        "founded": 2002,
        "matchTerms": ["spacex"],
        "vehicleSlugs": ["falcon-9", "falcon-heavy", "starship"],
        "spaceportSlugs": ["cape-canaveral", "kennedy-space-center", "vandenberg", "starbase"],
        "summary": "Global orbital launch leader operating reusable Falcon 9 and Falcon Heavy fleets alongside the fully reusable Starship / Super Heavy system and Starlink broadband constellation.",
    },
    {
        "slug": "rocket-lab",
        "name": "Rocket Lab",
        "fullName": "Rocket Lab USA, Inc. (NASDAQ: RKLB)",
        "country": "United States / New Zealand",
        "headquarters": "Long Beach, California",
        "founded": 2006,
        "ticker": "RKLB",
        "matchTerms": ["rocket lab"],
        "vehicleSlugs": ["electron", "neutron"],
        "spaceportSlugs": ["mahia", "wallops"],
        "summary": "End-to-end launch and space-systems company operating the Electron dedicated small-lift rocket, HASTE hypersonic testbed, and upcoming reusable Neutron medium-lift vehicle.",
    },
    {
        "slug": "blue-origin",
        "name": "Blue Origin",
        "fullName": "Blue Origin Enterprises, L.P.",
        "country": "United States",
        "headquarters": "Kent, Washington",
        "founded": 2000,
        "matchTerms": ["blue origin"],
        "vehicleSlugs": ["new-glenn"],
        "spaceportSlugs": ["cape-canaveral"],
        "summary": "Heavy-lift reusable orbital launch provider operating New Glenn (powered by seven BE-4 methalox engines), Blue Moon lunar landers, and merchant BE-4 propulsion for ULA Vulcan.",
    },
    {
        "slug": "ula",
        "name": "United Launch Alliance (ULA)",
        "fullName": "United Launch Alliance, LLC (Boeing / Lockheed Martin JV)",
        "country": "United States",
        "headquarters": "Centennial, Colorado",
        "founded": 2006,
        "ticker": "LMT",
        "matchTerms": ["united launch alliance", "ula"],
        "vehicleSlugs": ["vulcan-centaur"],
        "spaceportSlugs": ["cape-canaveral", "vandenberg"],
        "summary": "National security and high-energy launch joint venture of Lockheed Martin and Boeing, transitioning from Atlas V to the BE-4 and Centaur V powered Vulcan Centaur heavy-lift fleet.",
    },
]


def clean(s):
    if not s:
        return ""
    return (
        str(s)
        .replace("\u2014", " - ")
        .replace("\u2013", "-")
        .replace("\r\n", " ")
        .replace("\n", " ")
        .strip()
    )


def fetch_json(url, timeout=25):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def parse_ll2_launch(item):
    lsp = item.get("launch_service_provider") or {}
    rocket_obj = item.get("rocket") or {}
    rocket = rocket_obj.get("configuration") or {}
    mission = item.get("mission") or {}
    orbit = (mission.get("orbit") or {}) if isinstance(mission, dict) else {}
    pad = item.get("pad") or {}
    loc = pad.get("location") or {}
    status = item.get("status") or {}

    # Extract first-stage booster reuse info when present in detailed payloads
    stages = rocket_obj.get("launcher_stage") or []
    booster_serial = None
    booster_flights = None
    landing_attempt = None
    landing_success = None
    if stages and isinstance(stages, list):
        s0 = stages[0] or {}
        launcher = s0.get("launcher") or {}
        booster_serial = launcher.get("serial_number")
        booster_flights = s0.get("launcher_flight_number") or launcher.get("flights")
        landing = s0.get("landing") or {}
        if isinstance(landing, dict):
            landing_attempt = landing.get("attempt")
            landing_success = landing.get("success")

    return {
        "id": item.get("id") or "",
        "name": clean(item.get("name") or "Orbital Launch"),
        "precision": (item.get("net_precision") or {}).get("name"),
        "updatedAt": item.get("last_updated"),
        "net": item.get("net") or "",
        "status": clean(status.get("abbrev") or status.get("name") or "Unknown"),
        "provider": clean(lsp.get("name") or "Launch Provider"),
        "vehicle": clean(rocket.get("name") or rocket.get("full_name") or "Orbital Vehicle"),
        "missionType": clean(mission.get("type") or "Payload") if isinstance(mission, dict) else "Payload",
        "orbit": clean(orbit.get("abbrev") or orbit.get("name") or "Unknown"),
        "pad": clean(pad.get("name") or "Launch Complex"),
        "location": clean(loc.get("name") or "Global Spaceport"),
        "country": clean(loc.get("country_code") or "INTL"),
        "description": clean((mission.get("description") or "")[:240]) if isinstance(mission, dict) else "",
        "orbital": not bool(item.get("suborbital")),
        "boosterSerial": booster_serial,
        "boosterFlights": booster_flights,
        "landingAttempt": landing_attempt,
        "landingSuccess": landing_success,
    }


def match_spaceport(location_text):
    low = (location_text or "").lower()
    for sp in SPACEPORTS:
        if any(term in low for term in sp["matchTerms"]):
            return sp["slug"]
    return None


def match_provider(provider_text):
    low = (provider_text or "").lower()
    for pr in PROVIDERS:
        if any(term in low for term in pr["matchTerms"]):
            return pr["slug"]
    return None


def normalize_outcome(status):
    s = (status or "").lower()
    if "partial" in s:
        return "Partial Failure"
    if "fail" in s:
        return "Failure"
    if "success" in s:
        return "Success"
    return status or "Unknown"


def load_annual_archive():
    """Merge existing src/data/annual/2025.json + 2026.json deduplicated by launch ID."""
    by_id = {}
    for fname in ("2025.json", "2026.json"):
        p = DATA_DIR / "annual" / fname
        if not p.exists():
            continue
        doc = json.loads(p.read_text(encoding="utf-8"))
        for row in doc.get("rows", []):
            lid = row.get("id")
            if not lid:
                continue
            by_id[lid] = {
                "id": lid,
                "name": clean(f"{row.get('vehicle', '')} | {row.get('provider', '')}"),
                "net": row.get("net") or "",
                "year": int((row.get("net") or "2024")[:4]),
                "provider": clean(row.get("provider") or "Unknown"),
                "vehicle": clean(row.get("vehicle") or "Unknown"),
                "location": clean(row.get("site") or "Unknown"),
                "country": clean(row.get("country") or "Unknown"),
                "status": normalize_outcome(row.get("status") or row.get("raw")),
                "orbital": bool(row.get("orbital", True)),
                "orbit": "Orbital",
            }
    return by_id


def write_json(path, payload):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def main():
    now_iso = datetime.now(timezone.utc).isoformat()
    print(f"[{now_iso}] Running AerospaceQuant Launch Library 2 Milestone 1 sync...")

    # 1. Fetch 5 targeted Launch Library 2.2.0 endpoints (fits cleanly inside free 15/hr tier)
    endpoints = {
        "upcoming_1": "https://ll.thespacedevs.com/2.2.0/launch/upcoming/?limit=100",
        "upcoming_2": "https://ll.thespacedevs.com/2.2.0/launch/upcoming/?limit=100&offset=100",
        "dec2026": "https://ll.thespacedevs.com/2.2.0/launch/previous/?limit=100&net__gte=2026-12-01T00:00:00Z",
        "starship": "https://ll.thespacedevs.com/2.2.0/launch/?search=Starship&limit=100",
        "artemis": "https://ll.thespacedevs.com/2.2.0/launch/?search=Artemis&limit=50",
    }

    fetched = {}
    for key, url in endpoints.items():
        try:
            print(f"  GET {key}: {url}")
            fetched[key] = fetch_json(url)
            print(f"    -> {len(fetched[key].get('results', []))} items (total count={fetched[key].get('count')})")
            time.sleep(0.4)
        except Exception as exc:
            print(f"  WARN {key} failed: {exc}", file=sys.stderr)
            fetched[key] = {"results": [], "count": 0}

    # Combine upcoming (dedup by id)
    up_map = {}
    for key in ("upcoming_1", "upcoming_2"):
        for item in fetched[key].get("results", []):
            row = parse_ll2_launch(item)
            if row["id"]:
                up_map[row["id"]] = row
    upcoming = sorted(up_map.values(), key=lambda r: r["net"] or "9999")

    # Parse Dec 2026 recent launches
    dec_recent = []
    seen_recent = set()
    for item in fetched["dec2026"].get("results", []):
        row = parse_ll2_launch(item)
        if row["id"] and row["id"] not in seen_recent:
            seen_recent.add(row["id"])
            dec_recent.append(row)
    dec_recent.sort(key=lambda r: r["net"] or "", reverse=True)

    # Preserve existing recent if dec2026 call failed
    if not upcoming or not dec_recent:
        existing = json.loads((DATA_DIR / "launches.json").read_text(encoding="utf-8"))
        if not upcoming:
            upcoming = existing.get("upcoming", [])
        if not dec_recent:
            dec_recent = existing.get("recent", [])

    # 2. Merge 2024-2026 orbital archive (annual JSONs + Dec 2026 completed orbital launches)
    archive_map = load_annual_archive()
    for row in dec_recent:
        if row["status"] in ("Success", "Failure", "Partial Failure") and row["net"].startswith(("2024", "2025", "2026")):
            archive_map[row["id"]] = {
                "id": row["id"],
                "name": row["name"],
                "net": row["net"],
                "year": int(row["net"][:4]),
                "provider": row["provider"],
                "vehicle": row["vehicle"],
                "location": row["location"],
                "country": row["country"],
                "status": normalize_outcome(row["status"]),
                "orbital": row.get("orbital", True),
                "orbit": row.get("orbit") or "Orbital",
            }

    archive_rows = sorted(
        [r for r in archive_map.values() if r["year"] in (2024, 2025, 2026)],
        key=lambda r: r["net"],
        reverse=True,
    )

    # Compute annual summary stats
    yearly_stats = {}
    for yr in (2024, 2025, 2026):
        yr_rows = [r for r in archive_rows if r["year"] == yr]
        succ = sum(1 for r in yr_rows if r["status"] == "Success")
        fail = sum(1 for r in yr_rows if r["status"] in ("Failure", "Partial Failure"))
        yearly_stats[str(yr)] = {
            "attempts": len(yr_rows),
            "success": succ,
            "failure": fail,
            "successRatePct": round((succ / len(yr_rows)) * 100, 1) if yr_rows else 0.0,
        }

    total_archive = len(archive_rows)
    total_succ = sum(1 for r in archive_rows if r["status"] == "Success")

    # 3. Write backward-compatible src/data/launches.json (100+ upcoming + 50+ recent)
    launches_payload = {
        "fetchedAt": now_iso,
        "source": "Launch Library 2 (ll.thespacedevs.com/2.2.0/)",
        "totalUpcomingGlobal": fetched["upcoming_1"].get("count") or len(upcoming),
        "upcomingCount": len(upcoming),
        "recentCount": len(dec_recent),
        "archive2024_2026Count": total_archive,
        "upcoming": upcoming,
        "recent": dec_recent[:50],
    }
    write_json(DATA_DIR / "launches.json", launches_payload)
    write_json(API_DIR / "launches.json", launches_payload)

    # 4. Build Spaceport Rollups (15 major world spaceports)
    spaceport_records = []
    for sp in SPACEPORTS:
        slug = sp["slug"]
        sp_archive = [r for r in archive_rows if match_spaceport(r["location"]) == slug]
        sp_upcoming = [r for r in upcoming if match_spaceport(r["location"]) == slug]
        sp_recent = [r for r in dec_recent if match_spaceport(r["location"]) == slug]

        by_year = {}
        for yr in (2024, 2025, 2026):
            yr_r = [r for r in sp_archive if r["year"] == yr]
            yr_s = sum(1 for r in yr_r if r["status"] == "Success")
            by_year[str(yr)] = {
                "attempts": len(yr_r),
                "success": yr_s,
                "successRatePct": round((yr_s / len(yr_r)) * 100, 1) if yr_r else 0.0,
            }

        succ = sum(1 for r in sp_archive if r["status"] == "Success")
        top_providers = [
            {"name": k, "launches": v}
            for k, v in Counter(r["provider"] for r in sp_archive).most_common(6)
        ]
        top_vehicles = [
            {"name": k, "launches": v}
            for k, v in Counter(r["vehicle"] for r in sp_archive).most_common(6)
        ]
        earth_boost_ms = round(465.1 * math.cos(math.radians(sp["lat"])), 1)

        spaceport_records.append({
            **sp,
            "earthRotationBoostMs": earth_boost_ms,
            "archive2024_2026": {
                "attempts": len(sp_archive),
                "success": succ,
                "failure": len(sp_archive) - succ,
                "successRatePct": round((succ / len(sp_archive)) * 100, 1) if sp_archive else 0.0,
                "byYear": by_year,
            },
            "upcomingCount": len(sp_upcoming),
            "topProviders": top_providers,
            "topVehicles": top_vehicles,
            "upcomingLaunches": sp_upcoming[:25],
            "recentLaunches": sp_recent[:15] if sp_recent else sp_archive[:15],
        })

    spaceports_payload = {
        "fetchedAt": now_iso,
        "source": "Launch Library 2 (2024-2026 Orbital Archive + Live Upcoming Manifest)",
        "spaceportCount": len(spaceport_records),
        "spaceports": spaceport_records,
    }
    write_json(API_DIR / "spaceports.json", spaceports_payload)

    # 5. Build Provider Rollups (SpaceX, Rocket Lab, Blue Origin, ULA)
    provider_records = []
    for pr in PROVIDERS:
        slug = pr["slug"]
        pr_archive = [r for r in archive_rows if match_provider(r["provider"]) == slug]
        pr_upcoming = [r for r in upcoming if match_provider(r["provider"]) == slug]
        pr_recent = [r for r in dec_recent if match_provider(r["provider"]) == slug]

        by_year = {}
        for yr in (2024, 2025, 2026):
            yr_r = [r for r in pr_archive if r["year"] == yr]
            yr_s = sum(1 for r in yr_r if r["status"] == "Success")
            by_year[str(yr)] = {
                "attempts": len(yr_r),
                "success": yr_s,
                "successRatePct": round((yr_s / len(yr_r)) * 100, 1) if yr_r else 0.0,
            }

        succ = sum(1 for r in pr_archive if r["status"] == "Success")
        vehicles_used = [
            {"name": k, "launches": v}
            for k, v in Counter(r["vehicle"] for r in pr_archive).most_common(8)
        ]
        sites_used = [
            {"name": k, "launches": v}
            for k, v in Counter(r["location"] for r in pr_archive).most_common(8)
        ]

        provider_records.append({
            **pr,
            "archive2024_2026": {
                "attempts": len(pr_archive),
                "success": succ,
                "failure": len(pr_archive) - succ,
                "successRatePct": round((succ / len(pr_archive)) * 100, 1) if pr_archive else 0.0,
                "byYear": by_year,
            },
            "upcomingCount": len(pr_upcoming),
            "vehiclesUsed": vehicles_used,
            "sitesUsed": sites_used,
            "upcomingLaunches": pr_upcoming[:30],
            "recentLaunches": pr_recent[:20] if pr_recent else pr_archive[:20],
        })

    providers_payload = {
        "fetchedAt": now_iso,
        "source": "Launch Library 2 (2024-2026 Orbital Archive + Live Upcoming Manifest)",
        "providerCount": len(provider_records),
        "providers": provider_records,
    }
    write_json(API_DIR / "providers.json", providers_payload)

    # 6. Build Starship & Artemis mission datasets from LL2 search endpoints
    starship_raw = [parse_ll2_launch(x) for x in fetched["starship"].get("results", [])]
    starship_missions = [
        r for r in starship_raw
        if "starship" in r["name"].lower() or "starship" in r["vehicle"].lower()
    ]
    starship_missions.sort(key=lambda r: r["net"] or "", reverse=True)
    starship_upcoming = [r for r in starship_missions if r["status"] not in ("Success", "Failure", "Partial Failure")]
    starship_completed = [r for r in starship_missions if r["status"] in ("Success", "Failure", "Partial Failure")]
    starship_payload = {
        "fetchedAt": now_iso,
        "source": "Launch Library 2 (ll.thespacedevs.com/2.2.0/launch/?search=Starship)",
        "totalMissions": len(starship_missions),
        "completedCount": len(starship_completed),
        "upcomingCount": len(starship_upcoming),
        "successCount": sum(1 for r in starship_completed if r["status"] == "Success"),
        "upcoming": sorted(starship_upcoming, key=lambda r: r["net"] or "9999"),
        "completed": starship_completed,
    }
    write_json(DATA_DIR / "starship.json", starship_payload)
    write_json(API_DIR / "starship.json", starship_payload)

    artemis_raw = [parse_ll2_launch(x) for x in fetched["artemis"].get("results", [])]
    artemis_missions = [
        r for r in artemis_raw
        if "artemis" in r["name"].lower() or "artemis" in r["description"].lower() or "sls" in r["vehicle"].lower()
    ]
    artemis_missions.sort(key=lambda r: r["net"] or "9999")
    artemis_completed = [r for r in artemis_missions if r["status"] in ("Success", "Failure", "Partial Failure")]
    artemis_upcoming = [r for r in artemis_missions if r["status"] not in ("Success", "Failure", "Partial Failure")]
    artemis_payload = {
        "fetchedAt": now_iso,
        "source": "Launch Library 2 (ll.thespacedevs.com/2.2.0/launch/?search=Artemis)",
        "totalMissions": len(artemis_missions),
        "completedCount": len(artemis_completed),
        "upcomingCount": len(artemis_upcoming),
        "completed": artemis_completed,
        "upcoming": artemis_upcoming,
    }
    write_json(DATA_DIR / "artemis.json", artemis_payload)
    write_json(API_DIR / "artemis.json", artemis_payload)

    # 7. Write unified src/data/launch_archive.json for Astro pages
    archive_payload = {
        "fetchedAt": now_iso,
        "source": "Launch Library 2 (2024-2026 Orbital Archive + Live Upcoming Manifest)",
        "totalArchiveLaunches": total_archive,
        "totalArchiveSuccess": total_succ,
        "archiveSuccessRatePct": round((total_succ / total_archive) * 100, 1) if total_archive else 0.0,
        "upcomingCount": len(upcoming),
        "recentCount": len(dec_recent),
        "yearlyStats": yearly_stats,
        "spaceports": spaceport_records,
        "providers": provider_records,
    }
    write_json(DATA_DIR / "launch_archive.json", archive_payload)

    print("\n=== MILESTONE 1 SYNC SUMMARY ===")
    print(f"  Upcoming launches in launches.json:  {len(upcoming)}")
    print(f"  Recent launches in launches.json:    {len(dec_recent[:50])}")
    print(f"  2024-2026 orbital archive total:     {total_archive} ({yearly_stats})")
    print(f"  Spaceports tracked:                  {len(spaceport_records)}")
    print(f"  Providers tracked:                   {len(provider_records)}")
    print(f"  Starship missions tracked:           {len(starship_missions)} ({len(starship_completed)} completed, {len(starship_upcoming)} upcoming)")
    print(f"  Artemis missions tracked:            {len(artemis_missions)} ({len(artemis_completed)} completed, {len(artemis_upcoming)} upcoming)")


if __name__ == "__main__":
    main()
