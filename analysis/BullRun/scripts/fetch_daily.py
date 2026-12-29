"""USGS daily mean discharge for Bull Run (14140000) and Little Sandy (14141500).

usage: python3 -I scripts/fetch_daily.py data/daily.json
Writes JSON {rows: [{site, date, cfs, qual}], meta}. Negative / no-data values are dropped."""
import json, sys, urllib.request
from datetime import datetime, timezone

OUT = sys.argv[1]
SITES = {
    "14140000": "Bull Run River near Bull Run, OR",
    "14141500": "Little Sandy River near Bull Run, OR",
}
BASE = ("https://waterservices.usgs.gov/nwis/dv/?format=json&parameterCd=00060&statCd=00003"
        "&startDT=1900-01-01&siteStatus=all&sites=")

rows = []
for site in SITES:
    with urllib.request.urlopen(BASE + site, timeout=300) as r:
        ts = json.load(r)["value"]["timeSeries"]
    n = 0
    for t in ts:
        nodata = t["variable"].get("noDataValue")
        for v in t["values"][0]["value"]:
            x = float(v["value"])
            if x < 0 or (nodata is not None and x == nodata):
                continue
            rows.append({"site": site, "date": v["dateTime"][:10], "cfs": x,
                         "qual": ",".join(v.get("qualifiers", []))})
            n += 1
    print(site, SITES[site], n, "series", len(ts))

meta = [
    {"label": "fetch_daily.py", "value": open(__file__).read(), "type": "code", "lang": "python"},
    {"label": "Input", "value": BASE + ",".join(SITES)},
    {"label": "Fetched", "value": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
]
json.dump({"rows": rows, "meta": meta}, open(OUT, "w"), separators=(",", ":"))
