"""USGS daily mean discharge for South Santiam at Cascadia and its gauged neighbours.

usage: python3 -I scripts/fetch_daily.py data/daily.json
Writes JSON {rows: [{site, date, cfs}], meta}. Negative / no-data values are dropped."""
import json, sys, urllib.request
from datetime import datetime, timezone

OUT = sys.argv[1]
SITES = {
    "14185000": "South Santiam below Cascadia",
    "14184300": "South Santiam at Upper Soda",
    "14187000": "Wiley Creek near Foster",
    "14185900": "Quartzville Creek near Cascadia",
    "14185865": "Quartzville Creek below Galena Creek",
    "14185800": "Middle Santiam near Cascadia",
    "14185700": "Middle Santiam near Upper Soda",
    "14185600": "Middle Santiam near Santiam Junction",
}
BASE = ("https://waterservices.usgs.gov/nwis/dv/?format=json&parameterCd=00060&statCd=00003"
        "&startDT=1935-01-01&siteStatus=all&sites=")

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
    print(site, SITES[site], n)

meta = [
    {"label": "fetch_daily.py", "value": open(__file__).read(), "type": "code", "lang": "python"},
    {"label": "Input", "value": BASE + ",".join(SITES)},
    {"label": "Fetched", "value": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
]
json.dump({"rows": rows, "meta": meta}, open(OUT, "w"), separators=(",", ":"))
