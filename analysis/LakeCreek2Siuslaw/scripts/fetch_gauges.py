"""Fetch USGS instantaneous values for Lake Creek at Swisshome (14307605, discharge)
and Siuslaw River near Mapleton (14307620, discharge + gage height), last 30 days,
and join them on timestamp into one JSON file {rows, meta}."""
import json, sys, urllib.request
from datetime import datetime, timezone

OUT = sys.argv[1]
URL = ("https://waterservices.usgs.gov/nwis/iv/?format=json"
       "&sites=14307605,14307620&parameterCd=00060,00065&period=P30D&siteStatus=all")

with urllib.request.urlopen(URL, timeout=120) as r:
    d = json.load(r)

cols = {("14307605", "00060"): "lake_cfs",
        ("14307620", "00060"): "siuslaw_cfs",
        ("14307620", "00065"): "siuslaw_ft"}
by_t = {}
for ts in d["value"]["timeSeries"]:
    site = ts["sourceInfo"]["siteCode"][0]["value"]
    par = ts["variable"]["variableCode"][0]["value"]
    name = cols.get((site, par))
    if not name:
        continue
    nodata = ts["variable"].get("noDataValue")
    for v in ts["values"][0]["value"]:
        x = float(v["value"])
        if nodata is not None and x == nodata:
            continue
        t = datetime.fromisoformat(v["dateTime"]).astimezone(timezone.utc)
        by_t.setdefault(t, {})[name] = x

rows = [{"time": t.strftime("%Y-%m-%dT%H:%M:%SZ"),
         "lake_cfs": r.get("lake_cfs"),
         "siuslaw_cfs": r.get("siuslaw_cfs"),
         "siuslaw_ft": r.get("siuslaw_ft")} for t, r in sorted(by_t.items())]

meta = [
    {"label": "fetch_gauges.py", "value": open(__file__).read(), "type": "code", "lang": "python"},
    {"label": "Input", "value": URL},
    {"label": "Fetched", "value": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
    {"label": "Note", "value": "USGS provisional data (qualifier P), subject to revision."},
]
json.dump({"rows": rows, "meta": meta}, open(OUT, "w"), separators=(",", ":"))
print(len(rows), rows[0]["time"], rows[-1])
