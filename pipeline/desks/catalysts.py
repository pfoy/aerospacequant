#!/usr/bin/env python3
"""AerospaceQuant catalysts: scheduled events due/out in the next N days (calendar.json) plus open carryover.txt items.
Adapted from DollarQuant's pipeline/desks/catalysts.py (read only). Launch NETs come live from LL2 in desk_scan.py;
this file holds the rest (DoD contract days, FCC meetings, hearings, earnings, rollouts, big NETs worth a preview).
Usage: python3 pipeline/desks/catalysts.py [--days 7]"""
import json, sys, datetime as dt
from pathlib import Path
from zoneinfo import ZoneInfo

D = Path(__file__).resolve().parent
ET = ZoneInfo("America/New_York")
days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 7
now = dt.datetime.now(ET)
cal = json.loads((D / "calendar.json").read_text())
rows = []
for it in cal.get("items", []):
    d = dt.date.fromisoformat(it["date"])
    if -1 <= (d - now.date()).days <= days:
        rows.append((d, it))
for it in cal.get("recurring", []):
    wds = it["weekday"] if isinstance(it["weekday"], list) else [it["weekday"]]
    for k in range(-1, 2):  # recurring: yesterday..tomorrow only
        d = now.date() + dt.timedelta(days=k)
        if d.weekday() in wds:
            rows.append((d, it))
rows.sort(key=lambda r: (r[0], r[1].get("time_et", "")))
print(f"== now {now:%Y-%m-%d %H:%M} ET")
for d, it in rows:
    t = dt.datetime.combine(d, dt.time.fromisoformat(it.get("time_et", "00:00")), ET)
    age = (now - t).total_seconds()
    if age >= 36 * 3600: continue
    state = "OUT (cover now)" if age >= 0 else ("TODAY" if d == now.date() else "upcoming")
    print(f"  [{state:15}] {d} {it.get('time_et','')} ET | {it['desk']:8} | {it['event']} | {it.get('angle','')}")
co = D / "carryover.txt"
if co.exists() and co.read_text().strip():
    print("== carryover (assign in the first slot after the event is out; delete the line once written):")
    print(co.read_text().rstrip())
