#!/usr/bin/env python3
"""
Fetch live primary-source aerospace, orbital launch, satellite & defense prime data for AerospaceQuant:
1. Launch Library 2 Upcoming & Recent Orbital Launches (ll.thespacedevs.com)
2. CelesTrak NORAD General Perturbations (GP) Active Space Stations (celestrak.org)
3. SEC EDGAR 10-K Financials for 12 Aerospace, Defense & Space Primes (data.sec.gov)
"""
import json
import math
import ll2_budget
import os
import time
import urllib.request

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
    }


LAUNCH_URLS = ("https://ll.thespacedevs.com/2.2.0/launch/upcoming/?limit=30",
               "https://ll.thespacedevs.com/2.2.0/launch/previous/?limit=15")


def launch_pages():
    with ll2_budget.batch('evergreen') as get:
        return [get(url) for url in LAUNCH_URLS]


def manifest(pages, stamp):
    up_raw, prev_raw = pages
    out = {"fetchedAt": stamp,
           "source": "Launch Library 2", "upcoming": list(map(parse_launch, up_raw["results"])),
           "recent": list(map(parse_launch, prev_raw["results"]))}
    for key,source,limit in (("upcoming",up_raw,30),("recent",prev_raw,15)):
        rows=out[key]
        count=source.get("count")
        if (type(count) is not int or count<1 or len(rows)!=min(count,limit)
                or len({row["id"] for row in rows})!=len(rows)
                or any(not row["id"] for row in rows)):
            raise ValueError("Incomplete or duplicate manifest slice")
    return out


def pull_launches():
    out = manifest(launch_pages(), datetime.now(timezone.utc).isoformat())
    path = os.path.join(DATA_DIR, "launches.json")
    with open(path + ".tmp", "w") as fp:
        json.dump(out, fp, indent=2)
    os.replace(path + ".tmp", path)
    return out


def pull_celestrak_stations():
    print("Fetching CelesTrak NORAD active space stations GP telemetry...")
    from stage_daily import evergreen
    return evergreen('stations')


def station_snapshot(raw, checked):
    if not raw or len({r["NORAD_CAT_ID"] for r in raw})!=len(raw):
        raise ValueError("Missing or duplicate station feed")
    MU = 398600.4418  # Earth gravitational parameter km^3/s^2
    RE = 6378.137     # Earth equatorial radius km
    rows = []
    for item in raw:
        mm = float(item["MEAN_MOTION"])  # rev/day
        ecc = float(item["ECCENTRICITY"])
        inc = float(item["INCLINATION"])
        if not (0 < mm < 20 and 0 <= ecc < 1 and 0 <= inc <= 180):
            raise ValueError("Invalid elements")
        datetime.fromisoformat(item["EPOCH"].rstrip("Z"))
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
        "fetchedAt": checked,
        "source": "CelesTrak NORAD General Perturbations Telemetry (celestrak.org)",
        "objectCount": len(rows),
        "objects": rows,
    }
    return out


def save_stations(raw, checked):
    out = station_snapshot(raw, checked)
    from orbit_history import record
    record(out)
    path = os.path.join(DATA_DIR, "satellites.json")
    with open(path + ".tmp", "w") as fp:
        json.dump(out, fp, indent=2)
    os.replace(path + ".tmp", path)
    print(f"Saved {out['objectCount']} NORAD orbital station objects!")
    return out


def pull_sec_defense(cache=None):
    from sec_periods import annual_filing
    from pathlib import Path
    checked=[]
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

    results = []
    for ticker, cik, name, segment in companies:
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
        try:
            if cache:
                file=Path(cache)/(cik+'.json')
                data=json.loads(file.read_text())
                stamp=datetime.fromtimestamp(file.stat().st_mtime,timezone.utc)
            else:
                data=fetch_json(url, timeout=20)
                stamp=datetime.now(timezone.utc)
            checked.append(stamp)
            filing=annual_filing(data,ticker,cik)
            rev,ni,rd,ocf=(filing[k] for k in ('revenue','income','rd','cash'))
            rev_end=filing['fiscalYearEnd']
            margin = round((ni / rev) * 100, 1) if rev and ni is not None and rev != 0 else None
            results.append({
                "ticker": ticker,
                "cik": cik,
                "name": name,
                "segment": segment,
                **filing,
                "checked":stamp.isoformat(),
                "revenueB": round((rev or 0) / 1e9, 2),
                "netIncomeB": round((ni or 0) / 1e9, 2),
                "rdB": round(rd / 1e9, 2) if rd is not None else None,
                "operatingCashFlowB": round((ocf or 0) / 1e9, 2),
                "netMarginPct": margin,
            })
            print(f"  {ticker}: Rev ${round((rev or 0)/1e9, 2)}B | NI ${round((ni or 0)/1e9, 2)}B | FY {rev_end}")
            if not cache: time.sleep(0.15)
        except Exception as e:
            print(f"  SEC error {ticker}: {e}")

    if len(results)!=len(companies) or any(r["revenueB"]<=0 for r in results):
        raise ValueError("Incomplete annual SEC sample, keeping prior release")
    results.sort(key=lambda r: r["revenueB"], reverse=True)
    total_rev = round(sum(r["revenue"] for r in results)/1e9, 1)
    total_ni = round(sum(r["income"] for r in results)/1e9, 1)
    out = {
        "fetchedAt": max(checked).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "SEC EDGAR XBRL CompanyFacts 10-K Filings (data.sec.gov)",
        "companyCount": len(results),
        "combinedRevenueB": total_rev,
        "combinedNetIncomeB": total_ni,
        "companies": results,
    }
    path = os.path.join(DATA_DIR, "defense_primes.json")
    if os.path.exists(path):
        prior={r['ticker']:r for r in json.loads(Path(path).read_text())['companies']}
        for row in results:
            old=prior.get(row['ticker'],{})
            if (row['fiscalYearEnd'],row['filed'])<(old.get('fiscalYearEnd',''),old.get('filed','')):
                raise ValueError('Older annual filing, keeping prior release')
    with open(path + ".tmp", "w") as fp:
        json.dump(out, fp, indent=2)
    os.replace(path + ".tmp", path)
    print(f"Saved {len(results)} defense/space primes! Combined Rev: ${total_rev}B")
    return out


if __name__ == "__main__":
    from stage_daily import evergreen
    evergreen('manifest')
    pull_celestrak_stations()
    pull_sec_defense()
    print("ALL AEROSPACEQUANT LIVE DATA FETCHED SUCCESSFULLY.")
