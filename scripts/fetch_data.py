#!/usr/bin/env python3
"""
Fetch live primary-source aerospace, orbital launch, satellite & defense prime data for AerospaceQuant:
1. Launch Library 2 Upcoming & Recent Orbital Launches (ll.thespacedevs.com)
2. CelesTrak NORAD General Perturbations (GP) Active Space Stations (celestrak.org)
3. SEC EDGAR 10-K Financials for 12 Aerospace, Defense & Space Primes (data.sec.gov)
"""
import json
import math
import os
import time
import urllib.request
from collections import Counter
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "src", "data")
os.makedirs(DATA_DIR, exist_ok=True)

HEADERS = {"User-Agent": "AerospaceQuant/1.0 (editorial@aerospacequant.com)"}


def fetch_json(url, timeout=20):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def clean(s):
    if not s:
        return ""
    return s.replace("\u2014", " - ").replace("\u2013", "-").replace("\r\n", " ").replace("\n", " ").strip()


def parse_launch(item):
    lsp = item.get("launch_service_provider") or {}
    rocket = (item.get("rocket") or {}).get("configuration") or {}
    mission = item.get("mission") or {}
    orbit = (mission.get("orbit") or {}) if isinstance(mission, dict) else {}
    pad = item.get("pad") or {}
    loc = pad.get("location") or {}
    status = item.get("status") or {}
    return {
        "id": item.get("id") or "",
        "name": clean(item.get("name") or "Orbital Launch"),
        "net": item.get("net") or "",
        "status": clean(status.get("abbrev") or status.get("name") or "TBD"),
        "provider": clean(lsp.get("name") or "Launch Provider"),
        "vehicle": clean(rocket.get("name") or rocket.get("full_name") or "Orbital Vehicle"),
        "missionType": clean(mission.get("type") or "Payload") if isinstance(mission, dict) else "Payload",
        "orbit": clean(orbit.get("abbrev") or orbit.get("name") or "LEO"),
        "pad": clean(pad.get("name") or "Launch Complex"),
        "location": clean(loc.get("name") or "Global Spaceport"),
        "country": clean(loc.get("country_code") or "INTL"),
        "description": clean((mission.get("description") or "")[:240]) if isinstance(mission, dict) else "",
    }


FLOWN_STATUSES = {"Success", "Failure", "Partial Failure", "Launch Successful", "Launch Failure",
                  "Launch was a Partial Failure"}


def has_flown(launch):
    """True once LL2 reports an outcome. In-flight launches also count as flown."""
    return launch["status"] in FLOWN_STATUSES or launch["status"] in {"In Flight", "Launch in Flight"}


def pull_launches():
    print("Fetching Launch Library 2 upcoming & recent orbital launches...")
    # LL2's /upcoming/ endpoint keeps a launch for a while after liftoff (status Success/Failure), so we ask
    # for extra rows and move anything that has already flown into "recent". /launches/ and the homepage
    # must never list a flown launch as upcoming.
    up_raw = fetch_json("https://ll.thespacedevs.com/2.2.0/launch/upcoming/?limit=30", timeout=20)
    prev_raw = fetch_json("https://ll.thespacedevs.com/2.2.0/launch/previous/?limit=15", timeout=20)

    upcoming_all = [parse_launch(x) for x in (up_raw.get("results") or [])]
    previous = [parse_launch(x) for x in (prev_raw.get("results") or [])]
    flown = [x for x in upcoming_all if has_flown(x)]
    upcoming = [x for x in upcoming_all if not has_flown(x)][:20]
    seen = {x["id"] for x in previous}
    previous = sorted(previous + [x for x in flown if x["id"] not in seen], key=lambda x: x["net"], reverse=True)[:15]
    if flown:
        print(f"  moved {len(flown)} already-flown launch(es) from upcoming to recent")

    prov_counts = Counter(x["provider"] for x in upcoming + previous)
    orbit_counts = Counter(x["orbit"] for x in upcoming + previous)

    out = {
        "fetchedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "The Space Devs Launch Library 2 (ll.thespacedevs.com)",
        "totalScheduledGlobal": max(int(up_raw.get("count") or len(upcoming)) - len(flown), len(upcoming)),
        "totalHistoricalGlobal": int(prev_raw.get("count") or len(previous)),
        "topProviders": [{"provider": k, "count": v} for k, v in prov_counts.most_common(8)],
        "topOrbits": [{"orbit": k, "count": v} for k, v in orbit_counts.most_common(6)],
        "upcoming": upcoming,
        "recent": previous,
    }
    with open(os.path.join(DATA_DIR, "launches.json"), "w") as fp:
        json.dump(out, fp, indent=2)
    print(f"Saved {len(upcoming)} upcoming + {len(previous)} recent launches (total scheduled: {out['totalScheduledGlobal']})")
    return out


def pull_celestrak_stations():
    print("Fetching CelesTrak NORAD active space stations GP telemetry...")
    raw = fetch_json("https://celestrak.org/NORAD/elements/gp.php?GROUP=stations&FORMAT=json", timeout=15)
    MU = 398600.4418  # Earth gravitational parameter km^3/s^2
    RE = 6378.137     # Earth equatorial radius km
    rows = []
    for item in raw:
        mm = float(item.get("MEAN_MOTION") or 15.5)  # rev/day
        ecc = float(item.get("ECCENTRICITY") or 0.0)
        inc = float(item.get("INCLINATION") or 0.0)
        n_rad_s = (mm * 2 * math.pi) / 86400.0
        sma = (MU / (n_rad_s ** 2)) ** (1 / 3)
        perigee = round(sma * (1 - ecc) - RE, 1)
        apogee = round(sma * (1 + ecc) - RE, 1)
        period_min = round(1440.0 / mm, 2)
        vel_kms = round(math.sqrt(MU / sma), 2)
        rows.append({
            "noradId": item.get("NORAD_CAT_ID"),
            "name": clean(item.get("OBJECT_NAME") or "Orbital Object"),
            "objectId": clean(item.get("OBJECT_ID") or ""),
            "epoch": clean(item.get("EPOCH") or "")[:19],
            "inclinationDeg": round(inc, 2),
            "meanMotion": round(mm, 3),
            "periodMin": period_min,
            "perigeeKm": perigee,
            "apogeeKm": apogee,
            "velocityKms": vel_kms,
            "eccentricity": round(ecc, 5),
        })

    out = {
        "fetchedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "CelesTrak NORAD General Perturbations Telemetry (celestrak.org)",
        "objectCount": len(rows),
        "objects": rows,
    }
    with open(os.path.join(DATA_DIR, "satellites.json"), "w") as fp:
        json.dump(out, fp, indent=2)
    print(f"Saved {len(rows)} NORAD orbital station objects!")
    return out


def pull_sec_defense():
    print("Fetching SEC EDGAR 10-K filings for 12 aerospace & defense primes...")
    companies = [
        ("RTX", "0000101829", "RTX Corporation", "Aerospace & Missiles"),
        ("BA", "0000012927", "The Boeing Company", "Aircraft & Space"),
        ("LMT", "0000936468", "Lockheed Martin", "Defense Prime"),
        ("GD", "0000040533", "General Dynamics", "Defense & Gulfstream"),
        ("NOC", "0001133421", "Northrop Grumman", "Stealth & Space"),
        ("GE", "0000040545", "GE Aerospace", "Jet Propulsion"),
        ("LHX", "0000202058", "L3Harris Technologies", "Defense Electronics"),
        ("HII", "0001501585", "Huntington Ingalls", "Naval Defense"),
        ("TDG", "0001260221", "TransDigm Group", "Aero Components"),
        ("PLTR", "0001321655", "Palantir Technologies", "Defense AI Software"),
        ("KTOS", "0001069258", "Kratos Defense", "Unmanned Drones"),
        ("RKLB", "0001819994", "Rocket Lab USA", "Orbital Launch & Space"),
    ]

    rev_tags = [
        "Revenues",
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "RevenueFromContractWithCustomerIncludingAssessedTax",
        "SalesRevenueNet",
    ]
    ni_tags = ["NetIncomeLoss", "ProfitLoss"]
    rd_tags = ["ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"]
    ocf_tags = ["NetCashProvidedByUsedInOperatingActivities"]

    def latest_10k(us_gaap, tags, end=None):
        """Latest full-year 10-K value across tags; with end=YYYY-MM-DD, only that fiscal year."""
        best = None
        for tag in tags:
            node = us_gaap.get(tag)
            if not node:
                continue
            for item in (node.get("units") or {}).get("USD") or []:
                if item.get("form") != "10-K":
                    continue
                if item.get("start") and item.get("end"):
                    try:
                        d1 = datetime.strptime(item["start"], "%Y-%m-%d")
                        d2 = datetime.strptime(item["end"], "%Y-%m-%d")
                        if (d2 - d1).days < 300:
                            continue
                    except Exception:
                        continue
                end_dt = item.get("end") or ""
                if end and end_dt != end:
                    continue
                filed = item.get("filed") or ""
                val = item.get("val")
                if val is None:
                    continue
                cand = (end_dt, filed, float(val))
                if best is None or cand[:2] > best[:2]:
                    best = cand
        return (best[2], best[0]) if best else (None, None)

    results = []
    for ticker, cik, name, segment in companies:
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
        try:
            data = fetch_json(url, timeout=20)
            us_gaap = (data.get("facts") or {}).get("us-gaap") or {}
            rev, rev_end = latest_10k(us_gaap, rev_tags)
            # Every metric must come from the same fiscal year as revenue. (L3Harris tags its FY2025 net income
            # but not FY2025 annual revenue, which used to pair FY2024 revenue with FY2025 net income.)
            ni, _ = latest_10k(us_gaap, ni_tags, rev_end)
            rd, _ = latest_10k(us_gaap, rd_tags, rev_end)
            ocf, _ = latest_10k(us_gaap, ocf_tags, rev_end)
            margin = round((ni / rev) * 100, 1) if rev and ni is not None and rev != 0 else None
            results.append({
                "ticker": ticker,
                "cik": cik,
                "name": name,
                "segment": segment,
                "fiscalYearEnd": rev_end or "2025-12-31",
                "revenueB": round((rev or 0) / 1e9, 2),
                "netIncomeB": round((ni or 0) / 1e9, 2),
                "rdB": round((rd or 0) / 1e9, 2) if rd else None,
                "operatingCashFlowB": round((ocf or 0) / 1e9, 2),
                "netMarginPct": margin,
            })
            print(f"  {ticker}: Rev ${round((rev or 0)/1e9, 2)}B | NI ${round((ni or 0)/1e9, 2)}B | FY {rev_end}")
            time.sleep(0.15)
        except Exception as e:
            print(f"  SEC error {ticker}: {e}")

    results.sort(key=lambda r: r["revenueB"], reverse=True)
    total_rev = round(sum(r["revenueB"] for r in results), 1)
    total_ni = round(sum(r["netIncomeB"] for r in results), 1)
    out = {
        "fetchedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "SEC EDGAR XBRL CompanyFacts 10-K Filings (data.sec.gov)",
        "companyCount": len(results),
        "combinedRevenueB": total_rev,
        "combinedNetIncomeB": total_ni,
        "companies": results,
    }
    with open(os.path.join(DATA_DIR, "defense_primes.json"), "w") as fp:
        json.dump(out, fp, indent=2)
    print(f"Saved {len(results)} defense/space primes! Combined Rev: ${total_rev}B")
    return out


if __name__ == "__main__":
    pull_launches()
    pull_celestrak_stations()
    pull_sec_defense()
    print("ALL AEROSPACEQUANT LIVE DATA FETCHED SUCCESSFULLY.")
